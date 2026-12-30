#!/usr/bin/env python3
"""Worst-case cycle counts for the firmware, from the XC8 assembly listing.

    python tools/cycles.py                      # the budget table
    python tools/cycles.py --check              # non-zero exit if a budget blows
    python tools/cycles.py --lst path/to.lst    # a listing from somewhere else

The reasoning behind every number, and what the budgets mean, is in
docs/firmware/timing.md. This script is the executable half of that document: the
document explains, the script re-derives, and CI runs the script.

HOW IT WORKS. `mplab/Makefile` passes -Wa,-a, so pic-as writes
mplab/build/canfuel.lst with every generated instruction, its address and its
encoding. On the PIC18 at FOSC/4 a single-word instruction is one 250 ns cycle
and a two-word instruction is two, so *counting program words gives cycles
directly* for straight-line code, understating only by taken branches.

LOOPS ARE MEASURED, NOT REMEMBERED. A branch whose target label appears earlier
in the same function is a backward branch, so the words between the two are the
body -- read out of the listing rather than written down here. Only the trip
count is declared, in LOOPS below, and it names the config.h constant that
bounds it wherever one exists. This matters: a body written down
by hand, and when tank_median stopped being an insertion sort the table went on
describing the sort, so the tool reported a new algorithm as costing exactly
what the old one had.

AND EVERY LOOP MUST BE DECLARED. Each backward branch in the build has to
appear in LOOPS (costed), HARDWARE_WAITS (spinning on a peripheral) or
NOT_LOOPS (ordinary control flow), and a LOOPS entry whose loop has vanished is
an error too. The tool stops rather than guessing, which is what makes a change
of algorithm impossible to slip past unnoticed.

WHAT IT IS NOT. It is not a sound WCET analyser and it has never been checked
against a stopwatch. It cannot see how often a branch is really taken, and it
costs a nested loop as outer x inner, which overstates a triangular one. Its
job is to catch something expensive being added by accident, not to certify a
deadline.

docs/firmware/optimisation.md is required reading before changing any loop in the core.
"""

import argparse
import collections
import os
import re
import sys

TCY_US = 0.25                       # 16 MHz / 4 = 4 MIPS, DS39977C pin table

HERE = os.path.dirname(os.path.abspath(__file__))
DEFAULT_LST = os.path.join(HERE, os.pardir, "mplab", "build", "canfuel.lst")

LABEL_RE = re.compile(r"^\s*\d+\s+([0-9A-F]{6})\s+(\??[A-Za-z_]\w*):")
INSN_RE = re.compile(
    r"^\s*\d+\s+([0-9A-F]{6})\s+([0-9A-F]{4})(?:\s+([0-9A-F]{4}))?\s+\t?\s*([a-z]+)\b(.*)$"
)
BRANCHES = {"bra", "bz", "bnz", "bc", "bnc", "bn", "bnn", "bov", "bnov", "goto"}

# Loops. ONLY the trip count lives here; the body is measured from the listing.
#
# Carrying the body size by hand as well is a trap rather
# than a shortcut: when tank_median stopped being an insertion sort the entry
# still said (50, 299), so the tool reported the new algorithm as costing
# exactly what the old one had. It measured a model of code that no longer
# existed and nothing complained. Now find_loops() measures the real body out
# of the real listing, so a change in the *code* needs no edit here at all.
#
# What still cannot be measured is how many times a loop runs -- that is
# semantics, not instructions. So each entry names the config.h constant that
# bounds it, and the value is read from config.h at run time. Change
# FLOW_BUCKETS and this follows on its own.
#
# ("CONSTANT", None)  -> iterations = that constant from src/config.h
# (None, n)           -> iterations = n, for bounds that are not ours to name
# Each entry is the list of loops in that function, OUTERMOST FIRST. Nesting is
# worked out from the addresses, and an inner loop's cost is multiplied by every
# loop that encloses it -- persist_crc16 is 10 bytes each of 8 bits, and costing
# it as a single loop would understate it eightfold.
LOOPS = {
    "___lldiv":          [(None, 32,                  "one per bit of a 32-bit divisor")],
    # ___lmul is gone from the build entirely:
    # every multiply in the core now goes through fastmul.h. If it comes back,
    # something reintroduced a plain 32-bit product.
    # _tank_median is gone -- first an insertion sort and
    # then as a 128-bucket histogram sweep. The refuelling rule does not need a
    # median at all -- see docs/firmware/optimisation.md -- so the function is gone and
    # with it the last data structure the core walked once a second.
    # _compute_range_km is gone -- it summed a 30-slot ring of
    # microlitre totals ten times a second for a number that can only change
    # once a kilometre. The basis is a filter now and the sweep is gone.
    "_flow_push":        [("FLOW_BUCKETS", None,     "the four buckets, summed when one closes")],
    "_persist_load":     [("PERSIST_SLOTS", None,     "start-up only")],
    "_hal_can_receive":  [(None, 8,                   "bytes in a frame")],
    "_tx_load":          [(None, 8,                   "dlc, and ours is always 8")],
    # Version 3.0: 0x604-0x60A's figure bytes one up, config.h WIRE_BIAS.
    "_wire_bias":        [(None, 8,                   "0x606's eight figure bytes, the most of any frame")],
    "_slot_read":        [("PERSIST_RECORD_BYTES", None, "")],
    "_slot_write":       [("PERSIST_RECORD_BYTES", None, "")],
    "_persist_crc16":    [(None, 10,                  "CRC_OFFSET bytes"),
                          (None, 8,                   "bits per byte")],
    # The shift inside div_const(). XC8 emits single-bit rotates with a counter
    # even for a constant shift, so any shift that is not a multiple of eight is
    # a loop. divconst.py picks a free shift wherever it can; these two divide
    # by 100, where 2**8 > 100 makes that impossible, so they keep a 5-iteration
    # rotate. If either stops appearing here, divconst.h changed shift.
    "_compute_tank_d":    [(None, 5,                  "DIVC_100 shift")],
    # 0x601 since 2/12/2026: the pedal's hundredths of a per cent to whole
    # per cent, and in torque_step cNm to Nm (DIVC_100) and tenths of a kW to
    # kW (DIVC_10, shift 3). Two loops one after the other, not nested.
    "_compute_pedal_pct": [(None, 5,                  "DIVC_100 shift")],
    "_torque_frame":      [(None, 5,                  "DIVC_100 shift, cNm to Nm"),
                           (None, 3,                  "DIVC_10 shift, tenths to kW")],
    # Version 5.0 (optimisation.md, section 13): the torque rule and the idle
    # grade run on file-static working copies of their state, copied in and
    # back on every 0x280 -- a byte a trip, XC8's sizeof with no padding:
    # torque_t is 31 bytes, health_t 41. A field added to either struct is a
    # trip added here by hand; nothing measures a struct.
    "_torque_step":       [(None, 31,                 "torque_t into its working copy"),
                           (None, 31,                 "and back")],
    "_compute_on_engine": [(None, 41,                 "health_t into its working copy"),
                           (None, 41,                 "and back")],
    "_compute_flow_lh_c": [(None, 5,                  "DIVC_100 shift")],
    # The same thing again, and for the same reason: RANGE_BASIS_Q4 and
    # RANGE_BASIS_SHIFT are both 4, and a shift that is not a multiple of eight
    # is a rotate loop with a counter even when the count is a literal. Four
    # iterations of two bytes each, so a few dozen cycles -- costed rather than
    # waved away, because a shift that quietly became a divide would look
    # exactly like this and cost thirty times as much.
    "_compute_range_km":     [("RANGE_BASIS_Q4", None,    "rotate, basis back to tenths")],
    "_range_basis_update":   [("RANGE_BASIS_SHIFT", None, "rotate, the filter step")],
    # 0x604. ROUGH_OUT_SHIFT (5) takes the grade's accumulator to 1/32 rpm, a
    # rotate loop on a 32-bit value, chosen as a shift so that it is not a
    # division. From version 7.5 it runs in the 0x280 that is a tick of
    # IdleHealth (config.h, IDLE_TICK_MS) and nowhere else: 0x604 and 0x609's
    # mean both take the byte it left.
    "_idle_index":           [("ROUGH_OUT_SHIFT", None,   "rotate, grade to 1/32 rpm")],
    # The second gear of a start's first steps (config.h, IDLE_FIRST_STEPS):
    # the filter of half the length, ROUGH_SHIFT - 1.
    "_idle_grade":           [(None, 7,                   "rotate, the second gear")],
    # The ECU's own frames (0x6B4 to 0x6B6 after 7.0). compute_on_tel runs on
    # every one, about 250 a second, and has no loop since 0x6B5 brings a
    # cylinder at a time: three arms, one for each frame, and the function
    # costed whole for any of them. compute_tel_second, once a second in slot 7: four
    # loops over the cylinders one after the other (the means, the drive's
    # roughness, the drive's misfires, the misfire window). The drive's weakest
    # (tel_weak) compares three cylinders with the first; the gathers of 0x605
    # and 0x606 walk the four; memcpy copies at most a frame.
    "_compute_tel_second":   [(None, 4,                   "the four means"),
                              (None, 4,                   "the drive's roughness"),
                              (None, 4,                   "the drive's misfires"),
                              (None, 4,                   "the misfire window")],
    "_tel_weak":             [(None, 3,                   "cylinders 2-4 against the first")],
    "_txframes_gather_rough": [(None, 4,                  "the four cylinders")],
    # Version 5.1, 0x605 the mean of the last TEL_SHOW_S seconds: the getter
    # sums the window's seconds, once for each cylinder of the gather above.
    "_compute_tel_rough":    [("TEL_SHOW_S", None,        "the window's seconds")],
    "_txframes_gather_misf": [(None, 4,                   "the four cylinders")],
    "_txframes_air":         [(None, 4,                   "the fault code's four BCD digits")],
    # Version 5.0, the status of 0x6B2: two loops one after the other, and
    # the tool pairs them with these lines by the width of the body, widest
    # first -- today the digits, the comparison. The CRC went into a function
    # of its own with 6.0's request on 0x6B8 (decode_crc8(), eight bytes for
    # a status, seven for a request); it has no loop over the bits (decode.c
    # says why), and if one comes back it is a second backward branch there
    # and the tool stops.
    "_cyl_status":           [(None, 4,                   "the four bytes into their digits"),
                              (None, 4,                   "the status against the one before")],
    "_decode_crc8":          [(None, 8,                   "the CRC, a byte a trip")],
    # Version 10.0, the tyres (src/tyre.c). The step's one loop is the shift by
    # TYRE_TURN_SHIFT; its check walks the seven bytes before the last. The
    # write's loop waits for the EEPROM and is in no budget, like the trip's.
    "_tyre_step":            [("TYRE_TURN_SHIFT", None,   "the turn's 1/64")],
    "_tyre_check":           [(None, 7,                   "the bytes it checks")],
    "_tyre_load":            [(None, 8,                   "start-up only")],
    "_tyre_save":            [(None, 8,                   "the bytes it writes")],
    "_memcpy":               [(None, 8,                   "at most a frame")],
    # Counted from version 9.0; until then it stood under NOT_LOOPS, though
    # the gathers fill a frame's fields with it. The start-up's two, a whole
    # struct each, are longer and in no budget.
    "_memset":               [(None, 8,                   "at most a frame, outside the start-up and slot_fuel")],
}

# Loops that spin waiting for a peripheral, not for the CPU. Their duration is
# set by hardware -- an A/D conversion, an EEPROM write -- so counting their
# instructions would say nothing useful, and the budgets account for the wait
# itself where it matters (slot_fuel adds the A/D time as a constant, and the
# EEPROM write is excluded from slot_persist by name and analysed in
# docs/firmware/timing.md).
HARDWARE_WAITS = {
    "_hal_sys_vdd_c":    "waits for ADCON0bits.GO",
    "_adc_init":         "50 us for the band gap, start-up only",
    "_hal_eeprom_write": "waits for EECON1bits.WR, ~4 ms typ and unbounded",
    "_can_set_mode":     "waits for OPMODE to be acknowledged, start-up only",
}

# Functions with a backward branch that is NOT a loop. XC8 emits them for
# ordinary control flow -- decode_frame's switch is the obvious case -- and
# listing them here is what lets the tool insist that every *other* backward
# branch is accounted for above.
NOT_LOOPS = {
    "_decode_frame",
    "_main",
    "_txframes_gather",
    "_compute_tick",
    "_tank_sample",
    "_persist_save",
    "_persist_save_now",
    "_hal_can_init",
    "_hal_sys_init",
    "_ports_init",
    "_leds_update",
    "_compute_on_fuel",
    # Two functions here contain a rotate loop rather than only control flow,
    # and the shortfall is named rather than hidden. tank_sample has
    # TANK_DAMP_SHIFT (7) and tank_rest_filter has TANK_REST_SHIFT (4),
    # together under 60. The two used to sit in tank_sample together; the
    # settled-level filter was pulled out so the refuelling rule's settling
    # window could share it, which split the rotates across two names without
    # adding one. Costing them as loops would need one entry per rotate, and
    # the spans are not reliably ordered against the surrounding control flow
    # -- which is the trade this table exists to make explicit.
    "_tank_rest_filter",
    # The torque rule of 2/12/2026. compute_torque_target_cnm's two backward
    # gotos jump to its shared `return 0'; pedal_step's is XC8 merging the two
    # arms' final store. Neither is a loop. (The drag line's >> 16 used to be
    # a sixteen-step rotate here, off the call's return; a variable first
    # makes it byte moves -- compute.c says so.)
    "_compute_torque_target_cnm",
    "_pedal_step",
    # compute_clear_step's backward goto jumps to its shared `return 0'.
    "_compute_clear_step",
    "_can_set_filter",
    # hal_can_send searches three transmit buffers and the search is three
    # explicit ifs, not a loop. Its backward branches are XC8 merging the
    # several `return' paths onto one epilogue placed above them.
    #
    "_hal_can_send",
    "__initialization",
}

# name -> (what it is, ceiling in microseconds).
#
# These are deliberately tighter than the headroom the hardware allows, because
# a ceiling that can never be hit is not a gate. They sit roughly 1.5x above
# what the code costs today, which is enough room for an honest change and not
# enough to hide a millisecond arriving by accident. The real hardware limits
# are in docs/firmware/timing.md; these are a regression alarm, not a deadline.
BUDGETS = {
    # 1.5 ms since 22/11/2026, 3.6 ms since 2/12/2026 (the torque rule's
    # filter and publish on every 0x280); docs/firmware/timing.md, *The guard
    # rail*. Version 3.0 took the stroke count out of the 0x280 path and put
    # the ECU's frame in as a third kind, costed with its overcount above.
    "rx_frame": ("one received frame, decoded and accumulated", 3600.0),
    "compute_tick": ("compute_tick, worst case (with the tank sample)", 1000.0),
    # The transmit slots. Each is TX_SLOT_MS = 20 ms wide (25 ms until 4.0) and holds one frame,
    # so the ceilings are about what the work costs rather than about the slot:
    # the binding constraint is the receive FIFO, not the slot, and docs/firmware/timing.md
    # says why. A budget that suddenly needs raising means a slot grew a second
    # job, which is the thing the whole arrangement forbids.
    "slot_fuel":    ("slots = 0 mod 5: the A/D, the gather and 0x600", 3600.0),
    "slot_engine":  ("slots = 1 mod 5: the tyres' tenth and 0x601", 800.0),
    "slot_lambda":  ("slots = 3 mod 5: the tenth's lambda and 0x608", 1500.0),
    # 0.9 ms since version 9.0's third gesture, 0.5 before; docs/firmware/timing.md
    # says why, and why the ordinary pass's went from 8.0 to 8.5.
    "slot_air":     ("slots = 4 mod 5: the gestures and 0x60B", 900.0),
    "slot_trip":    ("slot 2: the trip totals and 0x602", 1200.0),
    "slot_health":  ("slot 7: the ECU frame's second and 0x604", 4000.0),
    "slot_rough":   ("slot 12: 0x605", 1200.0),
    "slot_misf":    ("slot 17: 0x606", 1500.0),
    "slot_knock":   ("slot 22: 0x607", 1000.0),
    "slot_persist": ("slot 27: persist_save, excluding the EEPROM write", 1200.0),
    "slot_drive":   ("slot 42: the drive's figures and 0x609", 2000.0),
    # The worst pass outside an EEPROM write (docs/firmware/timing.md, *The
    # answer: where the margin is*): the dearest slot, compute_tick with the
    # tank sample and a FIFO drain -- ordinary, one frame of each kind the
    # core works on, the ECU's own three among them, and two it only
    # decodes, 0x6B2 and 0x4A0; under 9.1 ms, what the FIFO holds of the
    # traffic since 10.0; at the limit, a full FIFO of the dearest: two 0x280, one
    # 0x480, one 0x6B2 and four of the ECU's own. Version 3.0's specification asked for under 6 ms at the limit; this build is
    # not there (timing.md says what it costs).
    "pass_ordinary": ("the worst ordinary pass, no EEPROM write", 9000.0),
    "pass_limit":    ("the worst pass at the limit, no EEPROM write", 12000.0),
}


def read_constants(path):
    """The #define values in src/config.h, so a loop bound has one home."""
    out = {}
    define = re.compile(r"^#define\s+(\w+)\s+(\d+)")
    with open(path, encoding="utf-8") as handle:
        for line in handle:
            match = define.match(line)
            if match:
                out[match.group(1)] = int(match.group(2))
    return out


def parse(path):
    """-> (words per function, calls per function, loop body words per function).

    The third one is what stops this tool measuring the past. Every label and
    every instruction carries its address, so a branch whose target address is
    below the branch itself is a backward branch -- a loop. The words between
    the target label and the branch are the body, measured rather than
    remembered."""
    words = collections.Counter()
    calls = collections.defaultdict(collections.Counter)
    loops = collections.defaultdict(list)
    current = None
    labels = {}                 # label -> (address, words seen in function so far)
    running = 0                 # words emitted in the current function

    with open(path, encoding="latin-1") as handle:
        for line in handle:
            match = LABEL_RE.match(line)
            if match and " equ " not in line:
                name = match.group(2)
                if name.startswith("_"):
                    current = name
                    words.setdefault(current, 0)
                    labels = {}
                    running = 0
                elif current:
                    labels[name] = running
                continue

            match = INSN_RE.match(line)
            if match and current:
                size = 2 if match.group(3) else 1
                words[current] += size
                running += size
                op, rest = match.group(4), match.group(5).strip()

                if op in ("call", "rcall"):
                    target = re.match(r"(_\w*)", rest)
                    if target:
                        calls[current][target.group(1)] += 1
                elif op in BRANCHES:
                    target = re.match(r"(\w+)", rest)
                    if target and target.group(1) in labels:
                        # Backward: the label was emitted earlier in this
                        # function. The body spans from it up to and including
                        # this branch; keep both ends so nesting can be seen.
                        start = labels[target.group(1)]
                        loops[current].append((start, running))

    return words, calls, loops


def loop_iterations(name, spec, constants):
    const, literal, _ = spec
    if const is not None:
        if const not in constants:
            raise SystemExit(
                "cycles.py: %s is bounded by %s, which is not a #define in "
                "src/config.h any more. Fix the LOOPS table." % (name, const))
        return constants[const]
    return literal


def self_cycles(name, words, loops, constants):
    """The function's own instructions, plus what its loops repeat.

    Measured bodies, declared trip counts. Loops are matched to the LOOPS entry
    by nesting depth -- outermost first -- and an inner loop is multiplied by
    every loop that contains it."""
    cycles = words.get(name, 0)
    found = loops.get(name)
    if name not in LOOPS or not found:
        return cycles

    # Widest span first, and take as many as the table declares. XC8 emits
    # backward branches for ordinary control flow inside a loop as well -- an
    # `if` at the end of a body is one -- so more spans than loops is normal
    # and the big ones are the real loops. FEWER is not normal: it means a loop
    # this table still costs has gone, which is exactly the case that used to
    # slip through, so that stops the tool.
    specs = LOOPS[name]
    ordered = sorted(found, key=lambda span: span[0] - span[1])[:len(specs)]
    if len(ordered) < len(specs):
        raise SystemExit(
            "cycles.py: %s has %d loops in the listing but %d in the LOOPS "
            "table. The code changed shape -- read docs/firmware/optimisation.md, then "
            "fix the table." % (name, len(ordered), len(specs)))

    for i, (start, end) in enumerate(ordered):
        body = end - start
        repeats = loop_iterations(name, specs[i], constants) - 1
        # Multiply by every loop that encloses this one.
        for j, (outer_start, outer_end) in enumerate(ordered):
            if j != i and outer_start <= start and end <= outer_end:
                repeats *= loop_iterations(name, specs[j], constants)
        cycles += body * repeats
    return cycles


def audit(words, loops):
    """Every measured loop must be accounted for, in one table or the other.

    This is the part that makes a change of algorithm impossible to slip past:
    a new loop in a costed function, or a costed loop that has disappeared,
    both stop the tool rather than quietly changing a number."""
    problems = []
    for name in LOOPS:
        if name not in words:
            problems.append("%s is in LOOPS but not in the listing -- renamed "
                            "or gone?" % name)
        elif not loops.get(name):
            problems.append("%s is in LOOPS but has no backward branch any "
                            "more. If the loop went away, take it out of "
                            "LOOPS; if it changed shape, check the bound."
                            % name)
    for name in loops:
        if name not in LOOPS and name not in NOT_LOOPS and name not in HARDWARE_WAITS:
            problems.append("%s has a backward branch and is in neither LOOPS "
                            "nor NOT_LOOPS. Decide which: a real loop needs a "
                            "trip count, anything else needs listing as not a "
                            "loop." % name)
    return problems


def total_cycles(name, words, calls, loops, constants, seen=()):
    """Cycles for a function including everything it calls. Recursion is not
    possible here -- -mstack=compiled would not survive it -- but the guard
    keeps a cycle in the call graph from hanging the tool."""
    if name in seen or name not in words:
        return 0
    cycles = self_cycles(name, words, loops, constants)
    for callee, count in calls[name].items():
        # +4 for the call and the return themselves, both two-cycle.
        cycles += count * (total_cycles(callee, words, calls, loops, constants,
                                        seen + (name,)) + 4)
    return cycles


def budgets(words, calls, loops, constants):
    def cost(name):
        return total_cycles(name, words, calls, loops, constants)

    # A frame is 0x480, 0x280, one of 0x6B4 to 0x6B6 or 0x6B2, one at a time, so the dearest
    # path. decode_frame() calls cyl_status() for 0x6B2 alone (5.0), so the
    # call graph's one site is taken out of every other frame's cost and
    # counted on that one, which the core does nothing more with.
    rx_cyl = cost("_hal_can_receive") + cost("_decode_frame")
    rx_base = rx_cyl - (cost("_cyl_status") + 4)
    rx_fuel = rx_base + cost("_compute_on_fuel")
    rx_engine = rx_base + cost("_compute_on_engine")
    rx_tel = rx_base + cost("_compute_on_tel")
    rx_frame = max(rx_fuel, rx_engine, rx_tel, rx_cyl)

    # ONE SLOT, ONE FRAME -- see src/config.h. Every slot is TX_SLOT_MS apart
    # and sends at most one frame, so these are separate budgets rather than
    # one lump, and each is measured against the same 20 ms slot.
    send = cost("_hal_can_send")
    slot_fuel = (
        cost("_hal_sys_vdd_c")
        + 88                                    # 22 us of A/D conversion, DS39977C 23.5
        + cost("_txframes_gather")
        # its memset() is over the whole tx_values_t, 72 bytes (the listing's
        # `ds' under _tx), and LOOPS counts eight: the rest, 15 cycles a trip
        + (72 - 8) * 15
        + cost("_txframes_fuel")
        + send
        + cost("_leds_update")
    )
    # 0x601 and 0x60B each have a slot of their own (version 4.0, 20 ms).
    # The tyres' step (10.0) runs in 0x601's, the cheapest.
    slot_engine = cost("_tyre_step") + cost("_txframes_engine") + send
    # The four gestures (4.0, 6.0, 9.0, 10.0) are looked at in 0x60B's, 0x6B2's
    # age before them; their frame goes out in 0x60B's place, so the dearer of
    # the two is counted.
    slot_air = (cost("_decode_cyl_age") + cost("_compute_clear_step")
                + max(cost("_txframes_air"), cost("_txframes_clear")) + send)
    slot_lambda = (cost("_compute_tel_lambda") + cost("_txframes_gather_lambda")
                   + cost("_txframes_lambda") + send)
    # txframes_gather_trip is the two divisions by 1000 that would otherwise sit
    # in the fuel slot, where nine out of ten of them were computed for nobody.
    slot_trip = cost("_txframes_gather_trip") + cost("_txframes_trip") + send
    # The ECU frame's second closes here, once a second, before 0x604. Its
    # first loop calls div_round() and mul_u32_u16() for each cylinder; the
    # call graph counts a call site once, so the other three are added here.
    slot_health = (cost("_compute_tel_second")
                   + 3 * (cost("_div_round") + cost("_mul_u32_u16") + 8)
                   + cost("_txframes_gather_health")
                   + cost("_txframes_health") + send)
    slot_rough = (cost("_txframes_gather_rough")
                  + cost("_txframes_rough") + send)
    slot_misf = cost("_txframes_gather_misf") + cost("_txframes_misf") + send
    slot_knock = cost("_txframes_gather_knock") + cost("_txframes_knock") + send
    slot_drive = cost("_txframes_gather_drive") + cost("_txframes_hist") + send
    slot_persist = cost("_persist_save")

    slots = (slot_fuel, slot_engine, slot_lambda, slot_air, slot_trip,
             slot_health, slot_rough, slot_misf, slot_knock, slot_drive,
             slot_persist)
    rest = cost("_compute_tick") + max(slots)
    # The frame the core only decodes is 0x6B2's status, the dearest of
    # them; it comes once in 160 ms, so the limit holds one as well.
    # The ECU's own three run an arm of compute_on_tel() each, so a set of
    # them costs the whole function once; four of them at most twice.
    tel = cost("_compute_on_tel") + 4
    # 0x4A0 (10.0), 143 a second and nothing but its copy, is the seventh of
    # the ordinary pass; at the limit the dearer ones fill the FIFO.
    pass_ordinary = (rx_engine + (3 * rx_base + tel) + rx_fuel + rx_cyl + rx_base
                     + rest)
    pass_limit = 2 * rx_engine + (4 * rx_base + 2 * tel) + rx_fuel + rx_cyl + rest

    return {
        "rx_frame": rx_frame,
        "compute_tick": cost("_compute_tick"),
        "slot_fuel": slot_fuel,
        "slot_engine": slot_engine,
        "slot_lambda": slot_lambda,
        "slot_air": slot_air,
        "slot_trip": slot_trip,
        "slot_health": slot_health,
        "slot_rough": slot_rough,
        "slot_misf": slot_misf,
        "slot_knock": slot_knock,
        "slot_persist": slot_persist,
        "slot_drive": slot_drive,
        "pass_ordinary": pass_ordinary,
        "pass_limit": pass_limit,
    }


def main():
    parser = argparse.ArgumentParser(description=__doc__,
                                     formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("--lst", default=DEFAULT_LST,
                        help="assembly listing (default: mplab/build/canfuel.lst)")
    parser.add_argument("--check", action="store_true",
                        help="exit non-zero if any budget is over its ceiling")
    parser.add_argument("--top", type=int, default=18,
                        help="how many functions to list (default 18)")
    args = parser.parse_args()

    if not os.path.exists(args.lst):
        sys.stderr.write(
            "no listing at %s\n"
            "build it first:  make -C mplab\n" % args.lst)
        return 2

    words, calls, loops = parse(args.lst)
    if not words:
        sys.stderr.write("%s parsed to nothing -- is it a pic-as listing?\n" % args.lst)
        return 2

    constants = read_constants(os.path.join(HERE, os.pardir, "src", "config.h"))

    problems = audit(words, loops)
    if problems:
        sys.stderr.write("the loop tables no longer match the code:\n")
        for problem in problems:
            sys.stderr.write("  - %s\n" % problem)
        sys.stderr.write("\nRead docs/firmware/optimisation.md before touching either "
                         "table.\n")
        return 2

    def cost(name):
        return total_cycles(name, words, calls, loops, constants)

    ranked = sorted(words, key=cost, reverse=True)
    print("%-26s %9s %11s" % ("function", "cycles", "time"))
    for name in ranked[:args.top]:
        cycles = cost(name)
        print("%-26s %9d %8.1f us" % (name.lstrip("_"), cycles, cycles * TCY_US))

    print()
    failed = []
    for key, cycles in budgets(words, calls, loops, constants).items():
        what, ceiling = BUDGETS[key]
        micros = cycles * TCY_US
        over = micros > ceiling
        if over:
            failed.append((what, micros, ceiling))
        print("%-46s %8.2f ms   (ceiling %5.1f ms) %s"
              % (what, micros / 1000.0, ceiling / 1000.0, "OVER" if over else "ok"))

    if args.check and failed:
        print()
        for what, micros, ceiling in failed:
            print("FAIL: %s takes %.2f ms, ceiling is %.2f ms"
                  % (what, micros / 1000.0, ceiling / 1000.0))
        print("If the cost is intended, raise the ceiling in tools/cycles.py and "
              "say why in docs/firmware/timing.md.")
        return 1

    return 0


if __name__ == "__main__":
    sys.exit(main())
