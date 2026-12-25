#!/usr/bin/env python3
"""Count transient dips of engine speed against its own one-second median.

This is the measurement behind S1 and S3 in aqyecu's docs/engine-health/open.md. It
exists as a tool rather than as a number typed into prose because the first
pass at it was an ad-hoc script that was not kept, and a later reconstruction
of it disagreed with the published counts by two events -- small, but nobody
could tell which of the two was right, which is the whole failure mode the
"numbers in prose" rules in CLAUDE.md are about.

What it measures, and why it is this and not the maximum
--------------------------------------------------------

The symptom is a small event *repeating*, not one large excursion, so the
question is how often engine speed leaves its own recent baseline and by how
much. For every 0x280 frame the median of all samples within +/- 0.5 s is
taken as the baseline, and a sample sitting THRESHOLD rpm or more below it
opens a dip; the dip closes on the first sample that is not. One dip is one
event however many consecutive samples it spans, which is what makes the
counts comparable between logs of different length.

A rolling median rather than a mean or a fixed idle speed: the baseline has to
survive both the warm-up ramp, where idle falls from about 930 to 800 rpm over
five minutes, and the dips themselves. A median of roughly ninety samples does
both, and needs no sort to be defensible -- unlike the firmware, this runs on
a laptop.

Three instruments, and why there are three
------------------------------------------

`dips()` is the measurement. `dips_cheap()` asks the same question in a shape
a PIC18F25K80 could answer live -- a first-order baseline, a latch, an idle
gate -- and is the one whose numbers the before-repair prediction was written
against (12.1 and 11.6 a minute cold and at 85 C of oil, predicted ~0 after;
the repair did not reach it, aqyecu's docs/engine-health/refuted.md A1).

`roughness()` does not count at all. It GRADES the idle, because a count past
a threshold has no resolution below the threshold and a repaired engine reads
zero for ever -- `--roughness --bands` shows that the band carrying the
contrast is 10-20 rpm, just under TRIP_RPM. It is the instrument on the bus,
as the idle grade of frame 0x604 (docs/firmware/frames.md).

Both sets of constants are frozen; the comments above them say why, and they
are the only parts of this file that must not be re-tuned.

**The grade is in the firmware**, as IdleHealth on frame 0x604, and `IdleTrack`
is its oracle the way tools/replay.py is the oracle for the rest of the core:
`replay.py --host-build` diffs the C against it over every timestamped fixture,
exactly, second by second. `roughness()` reads a window of a log with it. The
count, `dips_cheap()`, stays here and not on the bus: a threshold has no
resolution below itself, and it is still the instrument that was correlated with
the ECU's own misfire counter. The bus carries the trend; a capture carries the
diagnosis.

Three things the firmware has to get right and all are easy to get wrong, and
all are tested on both sides: the grade steps once per CHANGE of the speed
field while the baseline steps once per FRAME; the settle timer restarts on an
excursion rather than merely elapsing (the docstring of `dips_cheap()` has the
measurement); and what the car does as it leaves never reaches the figure
(version 7.5, src/config.h, "THE SETTLED IDLE"). The count and the grade had one
gate and one settle rule until 7.5; the count's own is frozen where it was.

Usage
-----

    python idledips.py                       # the before-repair idle table
    python idledips.py FILE [FILE ...]       # one line per log
    python idledips.py --from 50 --to 360 FILE
    python idledips.py --thresholds 15,20,25 FILE
    python idledips.py --depths FILE          # how deep each dip was
    python idledips.py --segments             # the update rate of 0x280's rpm
    python idledips.py --degrees              # ...as crank angle. 180 deg
    python idledips.py --roughness            # grade the idle instead
    python idledips.py --cylinders           # per-cylinder structure, or none
    python idledips.py --roughness --hist     # ...the raw material, as a shape
    python idledips.py --roughness --bands    # ...where the grade comes from
    python idledips.py --roughness --deadbands  # ...the contrast against it
    python idledips.py --roughness --windows 60 FILE
"""

from __future__ import annotations

import argparse
import bisect
import collections
import math
import os
import statistics
import sys

import canlog

HERE = os.path.dirname(os.path.abspath(__file__))
FIXTURES = os.path.join(HERE, os.pardir, "test", "fixtures")

#: The logs the published table is built from, with the window each is read
#: over. None means the whole log. 18 starts after the cold-start flare has
#: settled -- the ramp from 300 to 1450 rpm is not idle and no baseline can
#: describe it.
#:
#: 17 is a drive and is in the table on purpose, as the control. The median
#: detector has no idle gate and reports 72 events a minute over it, which is
#: gearchanges and nothing else; the cheap detector finds 7.7 s of settled idle
#: in six minutes and counts none. Neither number is about combustion -- the
#: row is here so that the difference between "measures idle" and "measures
#: engine speed" stays visible in the output rather than only in this comment.
TABLE = (
    ("09_idle_60s_z1.txt", None, None),
    ("11_idle_noac_z1.txt", None, None),
    ("12_idle_ac_z1.txt", None, None),
    ("17_drive_property_z1.txt", None, None),
    ("18_coldstart_z1.txt", 50.0, 360.0),
)

WINDOW_S = 0.5  # half-width of the median window


def series(path: str):
    """Engine speed, oil and coolant against time in seconds.

    Also returns the samples the idle's rules need, (t, engine speed in
    quarter rpm, throttle byte, road speed, idle target): the same 0x280
    stream with the two gate inputs attached -- road speed carried forward
    from 0x1A0 through its validity rule -- and the ECU's own idle speed
    target of 0x288 b5, 10 rpm, IDLE_NO_TARGET before the first.
    """
    frames = canlog.parse_file(path)
    if not frames or frames[0].ts_ms is None:
        raise SystemExit(
            f"{path}: no adapter timestamps. Only the _z1 logs can be read "
            f"for this -- see test/fixtures/README.md."
        )
    t0 = frames[0].ts_ms
    rpm, oil, clt, gated = [], [], [], []
    speed_mmh = 0
    target = IDLE_NO_TARGET
    for f in frames:
        t = (f.ts_ms - t0) / 1000.0
        if f.can_id == 0x1A0 and len(f.data) >= 4:
            # docs/firmware/can-decoding.md trap 1: the gate is not an equality.
            if (f.data[1] & 0x40) != 0 and (f.data[1] & 0x03) == 0:
                speed_mmh = (f.data[2] | (f.data[3] << 8)) * 5
        elif f.can_id == 0x280 and len(f.data) >= 8:
            rpm_q4 = f.data[2] | (f.data[3] << 8)
            rpm.append((t, rpm_q4 / 4.0))
            gated.append((t, rpm_q4, f.data[5], speed_mmh, target))
        elif f.can_id == 0x420 and len(f.data) >= 4 and f.data[3] != 0xFF:
            oil.append((t, canlog.oil_c(f.data[3])))
        elif f.can_id == 0x288 and len(f.data) >= 6:
            clt.append((t, f.data[1] * 0.75 - 48.0))
            target = f.data[5]
    return rpm, oil, clt, gated


def dips(rpm, threshold, t_from=None, t_to=None):
    """Dip events: (time of the deepest sample, depth in rpm)."""
    seg = [
        (t, r)
        for t, r in rpm
        if (t_from is None or t >= t_from) and (t_to is None or t < t_to)
    ]
    times = [t for t, _ in seg]
    values = [r for _, r in seg]
    events = []
    inside, deepest, at = False, 0.0, 0.0
    for t, r in seg:
        lo = bisect.bisect_left(times, t - WINDOW_S)
        hi = bisect.bisect_right(times, t + WINDOW_S)
        depth = statistics.median(values[lo:hi]) - r
        if depth >= threshold:
            if not inside:
                inside, deepest, at = True, depth, t
            elif depth > deepest:
                deepest, at = depth, t
        elif inside:
            events.append((at, deepest))
            inside = False
    if inside:
        events.append((at, deepest))
    span = (seg[-1][0] - seg[0][0]) if len(seg) > 1 else 0.0
    return events, span


def depths(rpm, threshold, t_from=None, t_to=None):
    """The depth of every dip, deepest first. The counts say how often the
    engine stumbles; this says how hard, which is what the energy argument in
    aqyecu's docs/engine-health/open.md (S1) is written against."""
    ev, span = dips(rpm, threshold, t_from, t_to)
    return sorted((d for _, d in ev), reverse=True), span


#: Engine speed on 0x280 does not change every frame. These are the bands the
#: interval between changes is reported over, against the firing interval of a
#: four-stroke four at the middle of each -- see segments() below.
SEGMENT_BANDS = ((700, 900), (900, 1200), (1200, 1800), (1800, 2600), (2600, 4000))

#: Narrower bands for the crank-angle reading, which is the sharper one and
#: wants the resolution. The top band is above where the frame period stops
#: being able to carry 180 deg, and is in the table to show it breaking.
DEGREE_BANDS = ((600, 900), (900, 1200), (1200, 1500), (1500, 1800),
                (1800, 2200), (2200, 2600), (2600, 3200), (3200, 4500))

CYLINDERS = 4  # firing events per two revolutions


def firing_interval_s(rpm_value):
    """Seconds between power strokes of a four-stroke four at this speed."""
    return 120.0 / (rpm_value * CYLINDERS)


def segment_degrees(rpm, bands=DEGREE_BANDS, cap_s=0.5, min_rpm=400.0):
    """The same gaps, expressed as CRANK ANGLE instead of as time.

    This is the measurement that says what the ECU is really doing, and it is
    stronger than comparing the gap against a firing interval. A gap that is
    a constant number of crank DEGREES across the whole speed range is a
    statement about the engine's geometry; a gap that merely happens to sit
    near the firing interval at one speed is a coincidence waiting to be
    read as a mechanism.

    degrees = gap[s] x (rpm/60)[rev/s] x 360 = gap x rpm x 6.

    Returns (band, n, median gap, median degrees) per band. The scatter is
    the 10.4 ms frame grid quantising the gap, not the engine wandering: at
    800 rpm 180 deg is 37.5 ms and only multiples of the frame period can be
    observed, so the median lands on 39.
    """
    changes = [(t, r) for i, (t, r) in enumerate(rpm) if i and r != rpm[i - 1][1]]
    rows = []
    for i in range(len(changes) - 1):
        dt = changes[i + 1][0] - changes[i][0]
        r = changes[i][1]
        if 0.0 < dt < cap_s and r >= min_rpm:
            rows.append((r, dt, dt * r * 6.0))
    out = []
    for lo, hi in bands:
        g = [x for x in rows if lo <= x[0] < hi]
        if len(g) >= 30:
            out.append((lo, hi, len(g),
                        statistics.median(x[1] for x in g),
                        statistics.median(x[2] for x in g)))
    return out


def segments(rpm, bands=SEGMENT_BANDS, cap_s=0.5):
    """How often the engine-speed field actually changes, per rpm band.

    0x280 goes out every 10 ms but its speed field holds a value for several
    frames, and how long it holds tracks the firing interval rather than the
    frame period. Returns (band, n, median gap, firing interval at the band
    centre) so the two can be read side by side.

    Gaps longer than cap_s are dropped: they are the engine stopping or the
    log ending, not an update interval.
    """
    changes = [(t, r) for i, (t, r) in enumerate(rpm) if i and r != rpm[i - 1][1]]
    gaps = [(changes[i + 1][0] - changes[i][0], changes[i][1])
            for i in range(len(changes) - 1)]
    out = []
    for lo, hi in bands:
        g = sorted(d for d, r in gaps if lo <= r < hi and d < cap_s)
        if g:
            out.append((lo, hi, len(g), statistics.median(g),
                        firing_interval_s((lo + hi) / 2.0)))
    return out


# --- the cheap detector -----------------------------------------------------
#
# The median detector above is the measurement. This one is the same question
# asked in a shape a PIC18F25K80 could answer in real time, and it exists so
# that the numbers quoted for the next drive are the numbers a firmware would
# produce rather than ones only a laptop can.
#
# ⚠ THESE CONSTANTS ARE FROZEN, and the reason is not superstition. They were
# fitted against one rough engine (09 at 85 C, 18 from cold) and two smooth
# readings of the same engine (11 and 12 at 73 C). New injectors, plugs and
# leads are fitted the week after 18 was recorded, and if they cure the idle
# there will never again be a rough engine to fit anything against -- at which
# point ANY threshold reads zero and a detector tuned to read zero measures
# nothing at all. So they are fixed before the repair, and the reading
# afterwards is taken with them unchanged. The prediction they pinned down is
# in the module docstring; the idle was not cured, so they stay frozen to keep
# readings comparable across the repair.
#
# Every operation is one a PIC18 does cheaply: the shift is 8, which on this
# part is byte selection and therefore free, where a shift of 5 is a rotate
# loop (CLAUDE.md, and docs/firmware/optimisation.md). There is no division, no
# multiplication and no loop -- which also means no backward branch for
# tools/cycles.py to have to account for, if it ever does move into src/.

EWMA_SHIFT = 8       # baseline time constant 256/94 Hz = 2.7 s
TRIP_RPM = 20        # a dip opens this far below the baseline
REARM_RPM = 10       # ...and does not re-arm until it comes back this close
SETTLE_S = 3.0       # ignore this long after idle begins; see below
GATE_SPEED_MMH = 100  # STANDSTILL_MMH in src/config.h
GATE_THROTTLE = 38    # THROTTLE_REST in src/config.h


def dips_cheap(gated, t_from=None, t_to=None, shift=EWMA_SHIFT,
               trip_rpm=TRIP_RPM, rearm_rpm=REARM_RPM, settle_s=SETTLE_S):
    """Dip events and settled idle seconds, the way firmware would count them.

    The baseline is a first-order filter rather than a median -- the same
    substitution docs/firmware/optimisation.md section 8 made for the tank, and for the
    same reason: "is this sample well below where the signal has been" needs no
    sort. A filter can be dragged down by the dip itself, which a median
    cannot, so the excursion is latched and does not re-arm until engine speed
    has come back within REARM_RPM.

    SETTLE_S is not tidiness either. Coming to a stop, engine speed falls from
    driving speed to idle over a second or two and the lagging baseline reads
    the whole descent as one long dip: without the delay, 17_drive_property_z1
    reports thirteen events in its 25 s of standstill, and with it, none.

    ⚠ **The delay alone is not enough, and the fixtures hide that.** A fixed
    three seconds is shorter than the baseline needs to fall from where the
    gate opens to idle: seeded at the 1054 rpm that is the highest of the 24
    gate openings measured in 17_drive_property_z1, it is still 130 rpm high
    when the delay expires and books one spurious event. **17 does not show
    it only because its stops are too short to reach the delay at all** -- and
    the post-repair drive's idles were three to five minutes long, where every
    one of them would contribute a false count against a prediction of zero. So the
    timer is *restarted* by any excursion past the trip threshold that happens
    before counting has begun: counting starts after SETTLE_S of quiet, not
    SETTLE_S of elapsed time. It costs one comparison that is already computed.
    """
    trip = int(trip_rpm * 4)        # samples are in 0.25 rpm units, as on the bus
    rearm = int(rearm_rpm * 4)
    base = None
    armed = True
    idle_since = None
    prev_t = None
    idle_s = 0.0
    events = []
    for t, rpm_q4, throttle, speed_mmh, *_ in gated:
        if (t_from is not None and t < t_from) or (t_to is not None and t >= t_to):
            continue
        if speed_mmh > GATE_SPEED_MMH or throttle > GATE_THROTTLE or rpm_q4 == 0:
            base, armed, idle_since, prev_t = None, True, None, None
            continue
        if idle_since is None:
            idle_since = t
        if base is None:
            base = rpm_q4 << shift
        baseline = base >> shift
        below = baseline - rpm_q4
        settled = (t - idle_since) >= settle_s
        if not settled and below >= trip:
            idle_since = t              # not quiet yet -- start the delay again
        if settled:
            if prev_t is not None:
                idle_s += t - prev_t
            if armed and below >= trip:
                events.append((t, below / 4.0))
                armed = False
            elif not armed and below <= rearm:
                armed = True
        prev_t = t
        base += rpm_q4 - baseline
    return events, idle_s


# --- the roughness measure --------------------------------------------------
#
# The cheap detector above COUNTS events past a threshold. This one grades the
# idle instead, and it exists because the count has a floor it cannot see
# under: TRIP_RPM is 20 rpm, and `--roughness --bands` shows that on the rough
# fixtures only 2-3 % of the deviation lives at steps of 20 rpm or more while
# 26-29 % of it sits in the 10-20 rpm band the count throws away. A healthy
# engine that dips 5 rpm now and then reads exactly zero events for ever, and
# a channel that reads zero for ever cannot say whether anything is improving.
#
# What it measures, and what it does NOT measure
# ----------------------------------------------
#
# The step between one firing event and the next, dead-banded and averaged.
# ⚠ **It is not a sub-threshold dip counter and must not be sold as one.** At
# 26.5 firing events a second, one 5 rpm dip a minute contributes about 0.001
# rpm to an average of 0.78 -- invisible. What the number responds to is the
# ordinary cycle-to-cycle consistency of the whole idle, which is a different
# quantity from "how many stumbles were there" and happens to separate this
# engine's recorded states better.
#
# Why the step and not the deviation from a baseline
# --------------------------------------------------
#
# A first-order baseline lags, so during the warm-up ramp -- idle falling from
# about 930 to 800 rpm -- it sits permanently above the signal and manufactures
# a one-sided deviation of about 1.2 rpm out of nothing. Against dips of 20 rpm
# that is noise; against a healthy floor of a few rpm it is most of the answer.
# The step between consecutive values is immune: the same ramp is 0.004 rpm per
# 10 ms sample.
#
# ⚠ THE STEP IS TAKEN ONCE PER CHANGE OF THE FIELD, NOT ONCE PER FRAME
# (docs/firmware/can-decoding.md trap 6), and this is the opposite of what
# dips_cheap() does. The two are not inconsistent:
# dips_cheap()'s EWMA is a TIME constant and has to be stepped on the clock,
# while this one is an average PER FIRING EVENT and has to be stepped on the
# event. 0x280 holds its speed field for three to four frames at idle (see
# `--segments`), and the hold length moves with engine speed -- so stepping
# this one per frame makes the answer depend on idle speed through the hold
# ratio, which is an artefact and not combustion.
#
# ⚠ THESE CONSTANTS ARE FROZEN FOR THE SAME REASON THE ONES ABOVE ARE, and the
# reason is stronger here, not weaker: the anchor of the scale is the engine
# before the repair, and that engine no longer exists. test_idledips.py has a
# test whose only job is to fail if somebody changes them.
#
# The deadband is 3 rpm because the contrast between the recorded rough and
# smooth states climbs with it -- 1.58x at 0, 2.20x at 2, 2.72x at 3, 4.17x at
# 5 -- while the smooth reading falls toward zero and takes the resolution with
# it (0.05 rpm at a deadband of 8). 3 keeps 2.72x with the smooth state still
# at 0.78 rpm, well clear of the floor. `--roughness --deadbands` prints it.

ROUGH_DEADBAND_RPM = 3   # steps smaller than this are the idle's own noise
ROUGH_SHIFT = 8          # EWMA over 256 firing events = 9.7 s at a warm idle
ROUGH_OUT_SHIFT = 5      # accumulator >> 5 is the reported unit, 1/32 rpm

#: The 100 point of the 0-100 index, in ROUGH_OUT_SHIFT counts.
#:
#: MEASURED: `09_idle_60s_z1` at 85 C and the whole warm-up of
#: `18_coldstart_z1` both give 2.12 rpm -- two independent recordings of the
#: engine before the repair, agreeing to three figures. By the settled idle of
#: version 7.5 (IdleTrack, below) they give 2.14 and 2.10: the anchor stands.
#:
#: DECIDED: the anchor is 64 counts = 2.00 rpm rather than the measured 68 =
#: 2.12, because 100/64 is a multiply by 25 and a shift of 4 where 100/68 is a
#: division, and because the 6 % that costs is inside the 13 % spread the
#: anchor itself shows between 10 s windows of a steady idle. A scaling factor
#: we choose is one we may choose to be convenient; see CLAUDE.md and
#: docs/firmware/optimisation.md section 11.
IDLE_ROUGH_100 = 64
IDLE_INDEX_MAX = 200     # above 100 means worse than the engine was; clamp here
#: src/config.h, the same name: the grade starts as a plain sum of this many
#: steps, then the filter of half the length, then its own (the owner, 18/12)
IDLE_FIRST_STEPS = 128


def rough_step(acc, n, step, shift=ROUGH_SHIFT):
    """One step of the grade's accumulator, compute.c's gears: (acc, n)."""
    full = 1 << shift
    if n < full // 2:
        acc += step
    elif n < full:
        acc += step - (acc >> (shift - 1))
    else:
        acc += step - (acc >> shift)
    if n < full:
        n += 1
        if n == full:
            acc <<= 1
    return acc, n


def rough_scaled(acc, n, shift=ROUGH_SHIFT):
    """The accumulator on the scale of 2**shift steps."""
    return acc << 1 if n < (1 << shift) else acc


# --- the settled idle IdleHealth is taken over (version 7.5) ----------------
#
# compute.c's idle_grade() and start_watch(), line for line; src/config.h, "THE
# SETTLED IDLE", has every rule and the measurements behind it. The count above
# keeps the gate and the settle rule it was frozen with: the two were one until
# 24/12/2026, when the owner saw the car's arriving and leaving in IdleHealth
# and the grade got rules of its own. The scale did not move.

IDLE_TRIP_RPM = 20       # the settle delay restarts this far under the baseline
IDLE_OVER_RPM = 40       # ... and with the baseline this far over the ECU's target
IDLE_SETTLE_MS = 4000    # so long without either is settled
IDLE_STAND_MS = 20000    # ... and so long standing, whatever the engine does
IDLE_NO_TARGET = 0xFF    # no 0x288 yet: 2,550 rpm, which no idle hangs over
IDLE_TICK_MS = 2000      # the figure shown is what the grade was a tick ago
IDLE_DROP_RPM = 80       # so deep a fall in a settled idle is the clutch ...
IDLE_DROP_MS = 12000     # ... and the next tick waits this long


#: One idle as the figure took it in, IdleTrack.spans: when the car stood still
#: with the pedal up, from when to when its steps counted (ms), and which of
#: IdleTrack.steps they are, steps[first:last].
IdleSpan = collections.namedtuple("IdleSpan", "gate start end first last")


class IdleTrack:
    """IdleHealth, IdleSec, IdleNow and the drive's mean, as the converter has
    them: `frame()` once for every 0x280, in order, through every start.

    `shown` is IdleHealth as 0x604 carries it (255 not known), `acc` and `n`
    the running grade behind it, `idle_ms` the settled idle of this start,
    `warm_ms`, `hsum` and `hn` the drive's (0x609).

    For the tools, which need the raw material: with `keep`, `steps` is
    [(ms, |step| in quarter rpm)] of every firing event the figure shown has
    taken in, and `spans` the idles they are of (IdleSpan) -- without what was
    thrown away when the car left, which is why neither is final before the
    end."""

    def __init__(self, keep=False):
        self.keep = keep
        self.steps = []
        self.spans = []
        # (len(steps), ms) as this idle settled, at the last tick and at the
        # one before it: the last is as far as the figure shown has come.
        self._settled = self._tick1 = self._tick2 = (0, 0)
        self.base = 0
        self.gate = self.quiet = self.prev_ms = self.tick = self.prev_rpm = 0
        self.in_gate = self.idling = self.held = self.stopped = False
        self.warm_ms = self.hsum = self.hn = 0
        self._start()

    def _start(self):
        """A new engine start clears the grade."""
        self.shown = UNKNOWN
        self._from_shown()
        self.idle_ms = 0

    def _from_shown(self):
        """compute.c's idle_from_shown()."""
        self.next = self.shown
        self.acc = self.n = 0
        if self.shown != UNKNOWN:
            self.acc = ((self.shown * 41) >> 1) + 26
            self.n = 1 << ROUGH_SHIFT

    def index(self):
        """The running grade as IdleHealth, 255 before IDLE_FIRST_STEPS."""
        if self.n < IDLE_FIRST_STEPS:
            return UNKNOWN
        return idle_index(min(self.counts(), SAT))

    def counts(self):
        """The running grade in 1/32 rpm."""
        return rough_scaled(self.acc, self.n) >> ROUGH_OUT_SHIFT

    def leave(self):
        """The gate shuts: what the display has not shown is thrown away."""
        if self.in_gate:
            self._from_shown()
            if self.keep and self.idling:
                n, at = self._settled if self.shown == UNKNOWN else self._tick2
                del self.steps[n:]
                self._span(at)
        self.in_gate = self.idling = False

    def _span(self, at):
        n, start = self._settled
        if at > start:
            self.spans.append(IdleSpan(self.gate, start, at, n, len(self.steps)))

    def mean(self, ms_from=-math.inf, ms_to=math.inf,
             deadband_rpm=ROUGH_DEADBAND_RPM):
        """(rpm, how many): the exact mean past the dead band of the steps
        kept from ms_from to ms_to; x 50 is the scale of IdleHealth."""
        a = bisect.bisect_left(self.steps, (ms_from,))
        b = bisect.bisect_left(self.steps, (ms_to,))
        dead = deadband_rpm * 4          # samples are 0.25 rpm, as on the bus
        total = sum(max(d - dead, 0) for _, d in self.steps[a:b])
        return (total / (b - a) / 4.0 if b > a else 0.0), b - a

    def end(self):
        """The log ends in an idle: nothing left, so nothing is thrown away."""
        if self.keep and self.in_gate and self.idling:
            self._span(self.prev_ms)
        self.in_gate = self.idling = False
        return self

    def frame(self, ms, rq, throttle, speed_mmh, target=IDLE_NO_TARGET, warm=False):
        # start_watch()
        if rq == 0:
            self.stopped = True
        elif self.stopped:
            self.stopped = False
            self._start()
        # idle_grade()
        if speed_mmh > GATE_SPEED_MMH or throttle > GATE_THROTTLE or rq == 0:
            self.leave()
            return
        if not self.in_gate:
            self.in_gate = True
            self.gate = self.quiet = self.prev_ms = ms
            self.tick = IDLE_TICK_MS
            self.held = False
            self.prev_rpm = rq
            self.base = rq << EWMA_SHIFT
        baseline = self.base >> EWMA_SHIFT
        below = max(baseline - rq, 0)
        dt = (ms - self.prev_ms) & 0xFFFF
        if not self.idling:
            if ((ms - self.quiet) & 0xFFFF >= IDLE_SETTLE_MS
                    or (ms - self.gate) & 0xFFFF >= IDLE_STAND_MS):
                self.idling = True
                self._settled = self._tick1 = self._tick2 = (len(self.steps), ms)
            elif (below >= IDLE_TRIP_RPM * 4
                    or baseline >= target * 40 + IDLE_OVER_RPM * 4):
                self.quiet = ms
        if self.idling:
            self.idle_ms += dt
            if warm:
                self.warm_ms += dt
            if self.tick > dt:
                self.tick -= dt
            else:
                self.tick = IDLE_TICK_MS
                self.held = False
                self.shown, self.next = self.next, self.index()
                self._tick1, self._tick2 = (len(self.steps), ms), self._tick1
                if warm and self.shown != UNKNOWN and self.hn < 0xFFFF:
                    self.hsum += self.shown
                    self.hn += 1
            if below >= IDLE_DROP_RPM * 4 and not self.held:
                self.held = True
                self.tick = IDLE_DROP_MS
            if rq != self.prev_rpm:
                step = abs(rq - self.prev_rpm)
                if self.keep:
                    self.steps.append((ms, step))
                self.acc, self.n = rough_step(
                    self.acc, self.n, max(step - ROUGH_DEADBAND_RPM * 4, 0))
        self.prev_ms = ms
        self.prev_rpm = rq
        self.base += rq - baseline

    def health(self):
        """0x609's Health: the mean of the figure shown, a tick each."""
        return min((self.hsum + self.hn // 2) // self.hn, SAT) if self.hn else UNKNOWN


def idle_frames(frames, keep=False):
    """IdleTrack over a timestamped log's frames, first to last: the
    converter's own walk, through every engine start of it."""
    k = IdleTrack(keep=keep)
    speed = 0
    warm = False
    target = IDLE_NO_TARGET
    for f in frames:
        d = f.data
        if f.can_id == 0x280 and len(d) >= 8 and f.ts_ms is not None:
            k.frame(f.ts_ms, d[2] | (d[3] << 8), d[5], speed, target, warm)
        elif f.can_id == 0x1A0 and len(d) >= 4:
            if (d[1] & 0x40) != 0 and (d[1] & 0x03) == 0:
                speed = (d[2] | (d[3] << 8)) * 5
        elif f.can_id == 0x288 and len(d) >= 6:
            target = d[5]
        elif f.can_id == 0x420 and len(d) >= 4:
            warm = d[3] != 0xFF and d[3] - 60 >= HIST_WARM_OIL_C
    return k.end()


def idle_track(gated, t_from=None, t_to=None):
    """IdleTrack(keep=True) run over series()'s samples, or a stretch of them
    as though the log were no longer. Four values a sample will do: without the
    ECU's target the baseline is held to nothing."""
    k = IdleTrack(keep=True)
    for t, rpm_q4, throttle, speed_mmh, *target in gated:
        if (t_from is not None and t < t_from) or (t_to is not None and t >= t_to):
            continue
        k.frame(round(t * 1000.0), rpm_q4, throttle, speed_mmh,
                target[0] if target else IDLE_NO_TARGET)
    return k.end()


def roughness(gated, t_from=None, t_to=None, deadband_rpm=ROUGH_DEADBAND_RPM):
    """Grade the idle. Returns (mean_rpm, ewma_counts, n_events, idle_s).

    ``mean_rpm`` is the exact mean of the dead-banded step over the window and
    is what the tables are quoted from -- of the steps IdleHealth takes in:
    of a settled idle, and without the last seconds before the car left.
    ``ewma_counts`` is the same quantity the way firmware carries it -- an
    integer accumulator, stepped by shifts and adds only -- in units of 1/32
    rpm. The two agree to a few per cent on a steady idle, and
    test_idledips.py holds that. ``idle_s`` is all the settled idle, as IdleSec
    counts it, the thrown-away seconds with it.
    """
    k = idle_track(gated, t_from, t_to)
    mean_rpm, n = k.mean(deadband_rpm=deadband_rpm)
    return mean_rpm, k.counts(), n, k.idle_ms / 1000.0


# --- the misfire estimate ---------------------------------------------------
#
# `Misfires` and `MisfAvg` on 0x604 (docs/firmware/frames.md), added 4/11/2026
# at the owner's request: a number that reads ZERO whenever VCDS 014 has not
# counted in the last minute, so that he need not connect VCDS to know. It is
# dips_cheap() -- the same gate, settle rule, baseline, TRIP_RPM and REARM_RPM,
# frozen since before the repair -- counted into a sliding window of the last
# MISF_WINDOW_S seconds of settled idle, plus a total for the start.
#
# Why these and not a finer detector (docs/firmware/can-decoding.md question 11, *Misfires*):
# over every capture with a 014 log beside it, warm, at a standing idle, no
# moment had 014 counting in the previous minute with this window at zero
# (TRIP_RPM 20; 0.4 % at 22, 13 % at 25), and it read zero in about 28 % of
# the moments 014 was silent. Per single event it misses most of 014's
# counts -- the ECU times each cylinder off its own crank sensor, the bus
# carries one recomputed speed per 180 deg -- so it is a minute counter or
# nothing. ⚠ It is NOT 014 and is not sold as one: a misfire estimate, at a
# standing idle only. Driving, a missed stroke barely moves engine speed in
# gear, and 014's few road counts could not be told from noise.
#
# The window advances one bucket per whole second of settled idle, counted on
# the same millisecond idle clock the firmware keeps, so it holds still while
# the car moves and the display keeps the last minute of idle.

MISF_WINDOW_S = 60       # buckets of one second of settled idle
MISF_TOTAL_MAX = 65535   # the start's count saturates here (uint16)
MISF_AVG_SCALE = 600     # MisfAvg in 0.1 events per minute: total * 600 / s


def misfires(gated, t_from=None, t_to=None, trip_rpm=TRIP_RPM,
             rearm_rpm=REARM_RPM, settle_s=SETTLE_S):
    """The firmware's misfire estimate, line for line with compute.c.

    Returns (window_sum, total, idle_ms): the events in the last
    MISF_WINDOW_S seconds of settled idle, the events since t_from, and the
    settled idle in whole milliseconds as the firmware's clock counts it.
    """
    trip = int(trip_rpm * 4)
    rearm = int(rearm_rpm * 4)
    base = None
    idle_since = None
    prev_t = None
    idle_s = 0.0
    armed = True
    buckets = [0] * MISF_WINDOW_S
    idx = 0
    wsum = 0
    filled = 0
    next_ms = 1000
    total = 0
    for t, rpm_q4, throttle, speed_mmh, *_ in gated:
        if (t_from is not None and t < t_from) or (t_to is not None and t >= t_to):
            continue
        if speed_mmh > GATE_SPEED_MMH or throttle > GATE_THROTTLE or rpm_q4 == 0:
            base, idle_since, prev_t = None, None, None
            armed = True
            continue
        if idle_since is None:
            idle_since = t
        if base is None:
            base = rpm_q4 << EWMA_SHIFT
        baseline = base >> EWMA_SHIFT
        below = baseline - rpm_q4
        settled = (t - idle_since) >= settle_s
        if not settled and below >= trip:
            idle_since = t
        if settled:
            if prev_t is not None:
                idle_s += t - prev_t
            if round(idle_s * 1000.0) >= next_ms:
                next_ms += 1000
                idx = idx + 1 if idx + 1 < MISF_WINDOW_S else 0
                if filled >= MISF_WINDOW_S - 1:
                    wsum -= buckets[idx]
                else:
                    filled += 1
                buckets[idx] = 0
            if armed and below >= trip:
                armed = False
                if buckets[idx] < 255:
                    buckets[idx] += 1
                    wsum += 1
                if total < MISF_TOTAL_MAX:
                    total += 1
            elif not armed and below <= rearm:
                armed = True
            prev_t = t
        if not settled:
            prev_t = t
        base += rpm_q4 - baseline
    return wsum, total, round(idle_s * 1000.0)


# --- each cylinder's share, 0x605 --------------------------------------------
#
# Cyl1-Cyl4, CylWeak, CylBlocks and CylNamed on 0x605 (docs/firmware/frames.md):
# aqyecu's tools/cylscan.py's reading of each cylinder's share of an idle, cut
# down to what the firmware can carry and made causal. Rebuilt 18/12/2026 at
# the owner's word on the camshaft's mark (docs/firmware/can-decoding.md):
# the cylinders are NAMED, by the stroke whose 0x280 frames come late, and the
# figures follow every idling stroke -- the car standing or crawling -- as a
# running mean instead of a block of 512. src/config.h, 0x605, argues every
# constant; they are copied here, and aqyecu's tools/test_idledips_cylscan.py
# holds this against cylscan on the captures (cylscan.py is that repository's).
# This is the oracle replay.py --host-build diffs compute.c against.

CYL_STROKE_PH = 120000     # rpm_q4 x ms in one stroke
CYL_HALF_PH = 60000
CYL_PLL_SHIFT = 4
CYL_MAX_DT_MS = 200
CYL_MAX_SKIP = 3
CYL_STEP_CLAMP_Q4 = 400
CYL_LOCK_MIN_Q4 = 2000     # 500 rpm
CYL_LOCK_MAX_Q4 = 9600     # 2400 rpm
CYL_MARK_MAX_Q4 = 7200     # 1800 rpm
CYL_IDLE_MAX_Q4 = 4600     # 1150 rpm
CYL_QUIET_STROKES = 16
CYL_SUB_STROKES = 64
CYL_ACC_SUBS = 8
CYL_MARK_LOST_MS = 25
CYL_MARK_ROUND = 64
CYL_MARK_FLOOR_MS = 80
CYL_MARK_SLOPE_MS = 28
CYL_MARK_LIMIT = 32
CYL_WHEEL_Q16 = 142
CYL_K = (3943, -1178, 352, -105)
CYL_D_MAX = 380000
CYL_UNKNOWN = 255
CYL_NO_NAME = 255


def _cyl_finish(p, rpm_sum, late):
    """(bytes for cylinders 1-4, weak 1-4) from four slot sums on the scale
    of 512 strokes and the slot of the late stroke, cylinder 4's --
    cyl_finish() in compute.c."""
    s2 = (late + 1) & 3                   # 2, 1, 3, 4 from cylinder 2's slot
    tot = sum(p)
    w = ((rpm_sum >> 8) * CYL_WHEEL_Q16) >> 8
    d = []
    for o in range(4):
        q = 4 * p[(s2 + o) & 3] - tot
        v = q + w if o & 1 else q - w
        d.append(max(-CYL_D_MAX, min(CYL_D_MAX, v)))
    f = [d[1], d[2], d[3], d[0]]          # cylinders 1, 3, 4, 2

    def out(k):
        t = sum(CYL_K[j] * f[(k + j) & 3] for j in range(4))
        t += (128 << 20) + (1 << 19)
        return 0 if t < 0 else min(t >> 20, 254)

    dev = [out(0), out(3), out(1), out(2)]   # cylinders 1, 2, 3, 4
    weak = 0
    for q in (1, 2, 3):
        if dev[q] < dev[weak]:
            weak = q
    return dev, weak + 1


class CylTrack:
    """compute.c's cylinder tracker, line for line: `frame()` is
    cyl_track() on one 0x280 frame. `out` collects (ms, dev, weak, warm)
    for every figure published; `dev`, `weak`, `blocks` and `named` are
    what 0x605 would carry now."""

    def __init__(self):
        self.dev = [CYL_UNKNOWN] * 4
        self.weak = CYL_UNKNOWN
        self.blocks = 0
        self.out = []
        self.prev_ms = self.prev_rpm = None
        self.drop()

    @property
    def named(self):
        return self.name != CYL_NO_NAME

    def drop(self):
        """The lock, the name and everything summed under them, forgotten;
        the published figures stay."""
        self.lock = 0
        self.ph = self.rprev = self.rcur = self.slot = 0
        self.quiet = 0
        self.span_open = False
        self.span_t0 = self.span_frames = self.span_slot = 0
        self.name = CYL_NO_NAME
        self._mark_clear()
        self._acc_clear()

    def _mark_clear(self):
        self.cnt = [0, 0, 0, 0]
        self.full = 0
        self.total = [0, 0, 0, 0]
        self.rounds = 0

    def _acc_clear(self):
        self.sub = [0, 0, 0, 0]
        self.sub_rs = self.sub_n = 0
        self.acc = [0, 0, 0, 0]
        self.acc_rs = self.acc_n = 0

    def _mark_add(self, slot, d):
        # the first CYL_MARK_ROUND spans of a round count, per slot, so that
        # the four totals are always of as many spans
        if self.cnt[slot] >= CYL_MARK_ROUND:
            return
        self.total[slot] += d
        self.cnt[slot] += 1
        if self.cnt[slot] < CYL_MARK_ROUND:
            return
        self.full += 1
        if self.full < 4:
            return
        # a round is full: the decision
        self.rounds += 1
        self.cnt = [0, 0, 0, 0]
        self.full = 0
        top = 0
        for q in range(4):
            if self.total[q] > self.total[top]:
                top = q
        second = max(self.total[q] for q in range(4) if q != top)
        need = max(CYL_MARK_FLOOR_MS, CYL_MARK_SLOPE_MS * self.rounds)
        if self.total[top] - second >= need:
            if self.name != CYL_NO_NAME and self.name != top:
                # the count slipped: nothing summed under the old name holds
                self.name = CYL_NO_NAME
                self._acc_clear()
            else:
                self.name = top
            self._mark_clear()
        elif self.rounds >= CYL_MARK_LIMIT:
            self._mark_clear()

    def _commit(self, ms, slot, now_q4, before_q4, r_q4, warm):
        step = max(-CYL_STEP_CLAMP_Q4, min(CYL_STEP_CLAMP_Q4, now_q4 - before_q4))
        self.sub[slot & 3] += step + CYL_STEP_CLAMP_Q4
        self.sub_rs += r_q4
        self.sub_n += 1
        if self.sub_n < CYL_SUB_STROKES:
            return
        if self.acc_n < CYL_ACC_SUBS:
            self.acc = [a + x for a, x in zip(self.acc, self.sub)]
            self.acc_rs += self.sub_rs
            self.acc_n += 1
        else:
            self.acc = [a - (a >> 3) + x for a, x in zip(self.acc, self.sub)]
            self.acc_rs += self.sub_rs - (self.acc_rs >> 3)
        self.sub = [0, 0, 0, 0]
        self.sub_rs = self.sub_n = 0
        if self.name == CYL_NO_NAME or self.acc_n not in (1, 2, 4, 8):
            return
        sh = {1: 3, 2: 2, 4: 1, 8: 0}[self.acc_n]
        self.dev, self.weak = _cyl_finish([a << sh for a in self.acc],
                                          self.acc_rs << sh, self.name)
        if self.blocks < 254:
            self.blocks += 1
        self.out.append((ms, self.dev, self.weak, warm))

    def frame(self, ms, rq, throttle, warm=False):
        dt = ms - self.prev_ms if self.prev_ms is not None else 0
        changed = self.prev_rpm is not None and rq != self.prev_rpm
        self.prev_ms, self.prev_rpm = ms, rq
        if rq < CYL_LOCK_MIN_Q4 or rq > CYL_LOCK_MAX_Q4:
            self.drop()
            return
        if dt > CYL_MAX_DT_MS:
            self.drop()
        if self.span_open:
            self.span_frames += 1
            if self.span_frames >= 2:
                self.span_open = False
                d = ms - self.span_t0
                if d < CYL_MARK_LOST_MS:
                    self._mark_add(self.span_slot, d)
        if self.lock == 0:
            if changed:
                self.lock, self.ph, self.rcur, self.slot = 1, CYL_HALF_PH, rq, 0
            return
        self.ph += rq * dt
        if not changed:
            return
        m = 0
        while self.ph >= CYL_STROKE_PH and m <= CYL_MAX_SKIP:
            self.ph -= CYL_STROKE_PH
            m += 1
        if m > CYL_MAX_SKIP:
            self.drop()
            self.lock, self.ph, self.rcur, self.slot = 1, CYL_HALF_PH, rq, 0
            return
        if m == 0:
            self.rcur = rq
        else:
            if throttle <= GATE_THROTTLE and rq <= CYL_IDLE_MAX_Q4:
                if self.lock == 2 and self.quiet >= CYL_QUIET_STROKES:
                    self._commit(ms, self.slot, self.rcur, self.rprev, self.rcur, warm)
                    for j in range(1, m):
                        self._commit(ms, self.slot + j, self.rcur, self.rcur,
                                     self.rcur, warm)
                if self.quiet < CYL_QUIET_STROKES:
                    self.quiet += 1
            else:
                self.quiet = 0
            self.rprev, self.rcur = self.rcur, rq
            self.slot = (self.slot + m) & 3
            self.lock = 2
            self.span_open = rq <= CYL_MARK_MAX_Q4
            self.span_t0, self.span_frames, self.span_slot = ms, 0, self.slot
        if self.ph >= CYL_HALF_PH:
            e = self.ph - CYL_HALF_PH
            self.ph = CYL_HALF_PH + e - (e >> CYL_PLL_SHIFT)
        else:
            e = CYL_HALF_PH - self.ph
            self.ph = CYL_HALF_PH - (e - (e >> CYL_PLL_SHIFT))


def cylinders(gated, t_from=None, t_to=None):
    """The firmware's cylinder frame, line for line with compute.c.

    Returns (dev, weak, blocks, named): the bytes for cylinders 1-4 (0.5 %
    of a stroke, 128 the four's mean) and the weakest, as last published
    -- 255 before the first -- how many figures were published, and
    whether the count holds a name at the end. cylinder_blocks() gives the
    series."""
    c = _cylinders(gated, t_from, t_to)
    return c.dev, c.weak, c.blocks, c.named


def cylinder_blocks(gated, t_from=None, t_to=None):
    """[(t, dev, weak, named)] for every figure published, in order
    (named is True in each: nothing is published without a name)."""
    return [(ms / 1000.0, dev, weak, True)
            for ms, dev, weak, _ in _cylinders(gated, t_from, t_to).out]


def _cylinders(gated, t_from, t_to):
    c = CylTrack()
    for t, rpm_q4, throttle, speed_mmh, *_ in gated:
        if (t_from is not None and t < t_from) or (t_to is not None and t >= t_to):
            continue
        c.frame(round(t * 1000.0), rpm_q4, throttle)
    return c


def misf_avg(total, idle_ms):
    """MisfAvg, 0.1 events per minute of settled idle, as compute.c rounds it;
    None (the firmware's 255) with less than a second of idle."""
    s = idle_ms // 1000
    if s == 0:
        return None
    v = (total * MISF_AVG_SCALE + s // 2) // s
    return 254 if v > 254 else v


def idle_index(counts):
    """The 0-200 index from a roughness byte. 100 = the engine before the repair.

    One multiply by 25 and a shift of 4 -- a uint8 x uint8 product, which is
    the one multiplication this part does in a single cycle. No division.
    """
    idx = (counts * 25) >> 4
    return IDLE_INDEX_MAX if idx > IDLE_INDEX_MAX else idx


# --- the start ----------------------------------------------------------------
#
# The oracle for the start detector in src/compute.c, the way roughness() is
# the oracle for the grade: same integer arithmetic, same clock (the frames'
# own millisecond timestamps), so the two must agree EXACTLY and
# `replay.py --host-build` holds them to it over every timestamped fixture.
#
# Three raw components and no index -- docs/firmware/frames.md, 0x604, says why the
# index ships empty. Each is 255 when it is not known.
#
# ⚠ A START IS ONLY MEASURED IF IT WAS SEEN FROM STANDSTILL. The crank clock
# starts at the first 0x280 with engine speed above zero that FOLLOWS one at
# exactly zero. A converter that powers up with the crank already turning --
# the key turned straight through, or persist_load() still scanning -- would
# otherwise start its clock late and report a crank shorter than the real one,
# which reads as a GOOD start. That is the one wrong answer that is believed,
# so the rule is stricter than "first sample below START_FIRED_RPM": it wants
# to have seen the engine stopped.

START_FIRED_RPM = 400      # first firing; a decision, see src/config.h
START_DIP_MS = 2000        # the fall-back after first firing is looked for this long
START_CRANK_SHIFT = 5      # StartCrank unit: 2**5 ms = 32 ms, a shift and not a /50
START_INVALID = 255
START_SAT = 254            # 255 is "not known", so the fields saturate below it

_STOPPED, _CRANKING, _DIPWIN, _RUNNING, _UNKNOWN = range(5)


def start_fields(frames):
    """(crank, dip, clt) for the last start in a log, each 255 if not known.

    crank  crank to first firing, in units of 2**START_CRANK_SHIFT ms
    dip    first-firing rpm minus the lowest rpm in the START_DIP_MS after it
    clt    coolant at first firing, in C + 50 -- 255 if no 0x288 had arrived

    Engine speed in whole rpm is the quarter-rpm field shifted down by two,
    truncating, exactly as src/decode.c's decode_rpm() does.
    """
    phase = _UNKNOWN
    clt_raw = None
    t0 = fire_t = fire_rpm = low = 0
    crank = dip = clt = START_INVALID
    for f in frames:
        if f.can_id == 0x288 and len(f.data) >= 2:
            clt_raw = None if f.data[1] == 0xFF else f.data[1]
            continue
        if f.can_id != 0x280 or len(f.data) < 8 or f.ts_ms is None:
            continue
        t = f.ts_ms
        rpm_q4 = f.data[2] | (f.data[3] << 8)
        rpm = rpm_q4 >> 2
        if rpm_q4 == 0:
            if phase == _DIPWIN:
                dip = min(fire_rpm, START_SAT)      # stalled: fell all the way
            phase = _STOPPED
            continue
        if phase == _UNKNOWN:
            phase = _RUNNING                        # already turning: not seen
            continue
        if phase == _STOPPED:
            phase, t0 = _CRANKING, t
            crank = dip = clt = START_INVALID
        if phase == _CRANKING:
            if rpm >= START_FIRED_RPM:
                crank = min((t - t0) >> START_CRANK_SHIFT, START_SAT)
                clt = START_INVALID if clt_raw is None else (clt_raw * 75 + 200) // 100
                phase, fire_t, fire_rpm, low = _DIPWIN, t, rpm, rpm
            continue
        if phase == _DIPWIN:
            if t - fire_t >= START_DIP_MS:
                dip = min(fire_rpm - low, START_SAT)
                phase = _RUNNING
            elif rpm < low:
                low = rpm
    return crank, dip, clt


def last_start_s(frames):
    """Seconds from the first frame to the last start, or None if none seen.

    A start is what start_fields() and the firmware's start_watch() call one:
    the first non-zero 0x280 after a zero one, never the first frame of a log
    that opens with the engine already turning.
    """
    phase = _UNKNOWN
    t_start = None
    for f in frames:
        if f.can_id != 0x280 or len(f.data) < 8 or f.ts_ms is None:
            continue
        if (f.data[2] | (f.data[3] << 8)) == 0:
            phase = _STOPPED
        elif phase == _UNKNOWN:
            phase = _RUNNING
        elif phase == _STOPPED:
            phase, t_start = _RUNNING, f.ts_ms
    if t_start is None:
        return None
    return (t_start - frames[0].ts_ms) / 1000.0


# --- the drive's warm idles, 0x609 (0x606 to version 2.1) ------------------
#
# IdleMin and Health of 0x609 (docs/firmware/frames.md) are IdleTrack's. The
# misfires, the weak cylinder and its share are what 0x606 carried until version
# 3.0, by the count's own rule (misfires()) and the stroke count (CylTrack):
# kept for the captures' history, in the firmware no more. A drive is one
# power-up, so this runs over the WHOLE log, through every engine restart, as
# compute.c does: a restart clears the grade, the idle clock and the cylinder
# lock, and nothing of the drive's sums.

HIST_WARM_OIL_C = 85             # src/config.h HIST_WARM_OIL_C100 / 100


def drive_summary(frames):
    """(idle_s, health, misf, weak, weak_cyl) at the end of the log, 255
    where not known, from a timestamped log's frames: the warm settled idle and
    the mean of IdleHealth over it as 0x609 has them, the rest 0x606's."""
    trip, rearm = TRIP_RPM * 4, REARM_RPM * 4
    speed = 0
    oil = None
    idle = idle_frames(frames)
    cyl = CylTrack()
    stopped = False
    in_gate = False
    base = idle_since = prev_ms = None
    armed = True
    warm_ms = misf = 0          # the count's own settled idle, and its dips

    for f in frames:
        d = f.data
        if f.can_id == 0x1A0 and len(d) >= 4:
            if (d[1] & 0x40) != 0 and (d[1] & 0x03) == 0:
                speed = (d[2] | (d[3] << 8)) * 5
            continue
        if f.can_id == 0x420 and len(d) >= 4:
            oil = None if d[3] == 0xFF else d[3] - 60
            continue
        if f.can_id != 0x280 or len(d) < 8 or f.ts_ms is None:
            continue
        now = f.ts_ms
        rq = d[2] | (d[3] << 8)
        warm = oil is not None and oil >= HIST_WARM_OIL_C
        if rq == 0:
            stopped = True
        elif stopped:
            stopped = False
            cyl.drop()
        cyl.frame(now, rq, d[5], warm)      # every frame, standing or not
        if speed > GATE_SPEED_MMH or d[5] > GATE_THROTTLE or rq == 0:
            in_gate = False
            prev_ms = None
            armed = True
            continue
        if not in_gate:
            in_gate = True
            idle_since = now
            base = rq << EWMA_SHIFT
        baseline = base >> EWMA_SHIFT
        settled = now - idle_since >= round(SETTLE_S * 1000)
        if not settled and baseline >= rq + trip:
            idle_since = now
        if settled:
            if prev_ms is not None and warm:
                warm_ms += now - prev_ms
            if armed and baseline >= rq + trip:
                armed = False
                if warm:
                    misf += 1
            elif not armed and baseline <= rq + rearm:
                armed = True
        prev_ms = now
        base += rq - baseline

    def rnd(num, den):
        return (num + den // 2) // den

    secs = warm_ms // 1000
    wsum = wn = 0
    wcount = [0, 0, 0, 0]
    for _, dev, weak, was_warm in cyl.out:
        if was_warm and wn < 0xFFFF:
            wsum += dev[weak - 1]
            wn += 1
            wcount[weak - 1] += 1
    q = 0
    for i in (1, 2, 3):
        if wcount[i] > wcount[q]:
            q = i
    return (min(idle.warm_ms // 1000, 65535), idle.health(),
            min(rnd(misf * MISF_AVG_SCALE, secs), 254) if secs else 255,
            min(rnd(wsum, wn), 254) if wn else 255,
            q + 1 if wn else 255)


# --- the knock control's retard through a pull: 0x605 b6, 0x606 b6 --------
#
# compute.c's knock_frame(), line for line; src/config.h, "the knock control's
# retard", has the rule and why each constant is what it is, and
# docs/firmware/can-decoding.md, "The knock control's retard on 0x280", what
# the two bytes are. aqyecu's tools/knockbus.py is the same rule with the
# pulls and the knocks listed one by one, beside a VCDS 020 log; its
# test_knockbus.py holds the two against each other on that corpus.

KNOCK_PULL_THROTTLE = 205   # the pedal on the floor (217-218 there)
KNOCK_HOLD_FRAMES = 100     # about a second of it before a pull is read
KNOCK_D_BIAS = 8            # b4 - b1 from -8 ...
KNOCK_D_SPAN = 38           # ... to 30, in one unsigned byte
KNOCK_SPIKE = 2             # a frame this far over both neighbours
KNOCK_GAIN = 8              # the leaky count: up at a spike, one down a frame,
KNOCK_CEIL = 64             # never over this,
KNOCK_PRESENT = 24          # and a retard present from here
KNOCK_STEP = 2              # a spike this far over the last knock's is another
KNOCK_NIBBLE_MAX = 14       # PullRetard and DrvRetard saturate here; 15 = not known
KNOCK_COUNT_MAX = 254       # Knocks saturates here; 255 = not known
# config.h, the knock frame: one step of the ECU's is a knock, not every
# rise (after 6.0)
KNOCK_STEP_END = 4          # counts of 0.75 degCA under 2,520 rpm and from 5,000
KNOCK_STEP_MID = 6          # between
KNOCK_LOAD = 50             # the control works from this A6
KNOCK_ON_ALL = 0xFF         # 0x6B6's last eight page 0s over it, 0.32 s
KNOCK_UNKNOWN = 255


class KnockTrack:
    """The converter's reading of 0x280's b4 - b1 through the pulls.

    `frame()` once for every 0x280 frame, in order. `pull_bits` is the
    largest spike of the pull now running or last finished, `drv_bits` the
    log's, `knocks` its knocks: all KNOCK_UNKNOWN until a pull has been
    read. `retard_byte()` is 0x605 b6.
    """

    def __init__(self):
        self.held = self.n_hist = self.d1 = self.d2 = 0
        self.count = self.held_bits = 0
        self.pull_bits = self.drv_bits = self.knocks = KNOCK_UNKNOWN

    def frame(self, throttle, b1, b4):
        if throttle < KNOCK_PULL_THROTTLE:
            self.held = self.n_hist = self.count = self.held_bits = 0
            return
        if self.held < KNOCK_HOLD_FRAMES:
            self.held += 1
            if self.held == KNOCK_HOLD_FRAMES:
                self.pull_bits = 0
                if self.knocks == KNOCK_UNKNOWN:
                    self.knocks = self.drv_bits = 0
            return
        d = (b4 - b1 + KNOCK_D_BIAS) & 0xFF     # one byte, as the C has it
        if d > KNOCK_D_SPAN:
            self.n_hist = 0
            return
        if self.n_hist == 2:
            m = max(self.d2, d)
            if self.d1 >= m + KNOCK_SPIKE:
                s = self.d1 - m
                self.count = min(self.count + KNOCK_GAIN, KNOCK_CEIL)
                if self.count >= KNOCK_PRESENT:
                    if self.held_bits == 0 or s >= self.held_bits + KNOCK_STEP:
                        self.held_bits = s
                        if self.knocks < KNOCK_COUNT_MAX:
                            self.knocks += 1
                    s = min(s, KNOCK_NIBBLE_MAX)
                    self.pull_bits = max(self.pull_bits, s)
                    self.drv_bits = max(self.drv_bits, s)
        else:
            self.n_hist += 1
        self.d2, self.d1 = self.d1, d
        if self.count:
            self.count -= 1
            if not self.count:
                self.held_bits = 0

    def retard_byte(self):
        """0x605 b6: DrvRetard in the high nibble, PullRetard in the low;
        255 while neither is known."""
        return ((self.drv_bits << 4) & 0xF0) | self.pull_bits


def knock_summary(frames):
    """(0x605 b6, Knocks) at the end of the log, from its 0x280 frames."""
    k = KnockTrack()
    for f in frames:
        if f.can_id == 0x280 and len(f.data) >= 8:
            k.frame(f.data[5], f.data[1], f.data[4])
    return k.retard_byte(), k.knocks


# --- the ECU's own frames, 0x6B4 to 0x6B6: 0x604 to 0x609 -----------------
#
# compute.c's compute_on_tel(), compute_tel_second() and
# compute_tel_lambda(), line for line; src/config.h, "the ECU's own frames",
# has every rule. replay.py --host-build holds the two to the bit through
# tel_summary()'s hash. The figures are version 3.0's, the frames after it: a
# capture with the older 0x6B0 is made into them first, reframed().

TEL_IDLE_MIN_Q4 = 2000          # 500 rpm
TEL_IDLE_MAX_Q4 = 4600          # 1150 rpm
TEL_WINDOW_S = 60
TEL_WEAK_MIN_S = 10
TEL_FAST, TEL_CYL, TEL_REST = 0x6B4, 0x6B5, 0x6B6
TEL_FAST_NOCOUNT = 0x40         # 0x6B4 b0: the misfire detection does not count
TEL_PAGE_IDLE = 2               # 0x6B6's page 2: the idle regulator, its learnt air
TEL_CYL_BAND1 = 0x80            # 0x6B5 b0: the crank wheel's band 1 learnt
TEL_LOAD_A6 = 100               # the load's word over the maps' A6
TEL_S16_UNKNOWN = -32768
TEL_S16_MIN = -32767
TEL_ROUGH_N_MAX = 255
TEL_SHOW_S = 5                  # 0x605's window, seconds (version 5.1)
TEL_TIMEOUT_MS = 500
TEL_POS = (0, 2, 3, 1)          # 0x6B0's pages 2 and 3: cylinders 1, 3, 4, 2
TEL_CAP = 14894                 # reframed()'s made-up cap: aqyecu's 94, a warm stop
FLAG_BAND1, FLAG_COUNTING, FLAG_MISF_VALID = 0x04, 0x08, 0x10
UNKNOWN = 255
SAT = 254

# The idle's air learnt, a digit of Learn (version 8.0): src/config.h, AIR_*.
AIR_AC = 0x01                   # page 2 b5: the A/C asked for
AIR_ZERO = 0x8000               # the regulator at nought, the word never learnt
AIR_IN = 370                    # counts: 0.20 g/s
AIR_OUT = 1024                  # counts: two steps of 512, 0.55 g/s
AIR_WARM_C100 = 8550            # 0x288 b1 at 178: 85.5 C
AIR_WAIT = 55                   # an idle's pages before it is read: 20 s
AIR_IN_PAGES = 28               # 10 s
AIR_OUT_PAGES = 167             # 60 s
# Learn's four digits, each 1 or 2 (version 9.0; three in 8.0, band 1, the
# trim, the air): band 1, the air, the trim, the last tooth's law.
LEARN_NONE, LEARN_BAND1, LEARN_AIR, LEARN_TRIM, LEARN_LAW = 1111, 1000, 100, 10, 1


def _div_round(num, den):
    return 0 if den == 0 else (num + den // 2) // den


def _div_round_s(num, den):
    return -_div_round(-num, den) if num < 0 else _div_round(num, den)


def _sat(v):
    return SAT if v > SAT else v


def _rough_mean(total, n):
    """compute.c's rough_mean(): n words' mean in hundredths of the word / 256."""
    if n == 0:
        return TEL_S16_UNKNOWN
    m = _div_round(abs(total) * 100, n << 8)     # within 12,800: no clamp
    return -m if total < 0 else m


def _weak(sums, n):
    """(cylinder 1-4, WeakBy in 0.02) of four sums of n seconds' means."""
    if n < TEL_WEAK_MIN_S:
        return UNKNOWN, UNKNOWN
    total = sum(sums)
    q = 0
    for i in (1, 2, 3):
        if sums[i] > sums[q]:
            q = i
    return q + 1, _sat(_div_round(4 * sums[q] - total, n << 3))


def reframed(frames):
    """A capture's frames with every 0x6B0 made into the three the converter
    reads after 7.0; as they are where it has none.

    test/logread.h's log_reframe(), its twin: each 0x6B0 is one pass, its
    time and counter kept, the cells the last that came, nothing before all
    four of its pages were in, the cap on the load made up (`TEL_CAP`) and
    page 2's A/C asked for, so that the idle's air is not read from it."""
    if not any(f.can_id == 0x6B0 for f in frames):
        return frames
    out = []
    rough, misf, retard = [0] * 4, [0] * 4, [0] * 4     # cylinders 1-4
    status = load = altitude = adapt1 = adapt2 = lam = front = rear = 0
    pages = turn = 0
    for f in frames:
        d = f.data
        if f.can_id != 0x6B0:
            out.append(f)
            continue
        if len(d) < 8:
            continue
        n, page = d[0] & 15, d[0] & 3
        pages |= 1 << page
        if page == 0:
            rough[0], rough[2] = d[1:3], d[3:5]
            status, load = d[5], d[6] * TEL_LOAD_A6
        elif page == 1:
            rough[3], rough[1] = d[1:3], d[3:5]
            altitude, adapt1, adapt2 = d[5:8]
        else:
            to = retard if page == 2 else misf
            for p, i in enumerate(TEL_POS):
                to[i] = d[p + 1]
            lam = d[5:7]
            if page == 2:
                front = d[7]
            else:
                rear = d[7]
        if pages != 15:
            continue
        i = page
        new = [(TEL_FAST, bytes((n | (0x40 if status & 0x80 else 0), 0, 0, 0, 0, front)) + lam),
               (TEL_CYL, bytes((n | (0x80 if status & 0x40 else 0),)) + rough[i]
                + bytes((misf[i], retard[i], 0, 0, 0)))]
        if n & 1:
            which = 0
            if page == 3:
                which = turn = turn % 8 + 1
            cells = {0: (load & 255, load >> 8, TEL_CAP & 255, TEL_CAP >> 8, rear, 0, 0),
                     1: (altitude, 0, 0, adapt1, adapt2, 0, 0),
                     2: (0, 0, 0, 0, AIR_AC, 0, 0),
                     6: (0, 255, 0, 0, 0, 0, 0)}.get(which, (0,) * 7)
            new.append((TEL_REST, bytes((n | which << 4,) + cells)))
        out += [canlog.Frame(f.ts_ms, can_id, data) for can_id, data in new]
    return out


class TelTrack:
    """The converter's reading of the ECU's own frames, 0x6B4 to 0x6B6.

    `engine(throttle)` for every 0x280 (the pull), `frame(can_id, data, ts,
    throttle, rpm_q4, in_gate, clt_c100)` for every one of the three -- the
    last two the idle gate as IdleTrack has it and the coolant of 0x288, for
    the idle's air --, `second(oil_c100)` once a second and `lambda_close()`
    ten times a second, in the order the firmware runs them. Every attribute
    is compute.c's tel_t field of the same name; cylinders 0-3 are cylinders
    1-4.
    """

    def __init__(self):
        self.last_ms = 0
        self.lost = 0
        self.prev_b0 = 0
        self.seen = False
        self._open()
        self.rough = [TEL_S16_UNKNOWN] * 4
        self.rshow = [TEL_S16_UNKNOWN] * 4     # 0x605: the last TEL_SHOW_S seconds
        self.sw_sum = [[0] * 4 for _ in range(TEL_SHOW_S)]
        self.sw_n = [[0] * 4 for _ in range(TEL_SHOW_S)]
        self.sw_tot = [0] * 4
        self.sw_ntot = [0] * 4
        self.sw_idx = 0
        self.load = UNKNOWN
        self.cap = 0
        self.sec_flags = 0
        self.rwin = [[0] * 4 for _ in range(TEL_WINDOW_S)]
        self.rwsum = [0] * 4
        self.rw_idx = self.rw_n = 0
        self.mwin = [[0] * 4 for _ in range(TEL_WINDOW_S)]
        self.mwsum = [0] * 4
        self.mw_idx = self.mw_n = 0
        self.mprev = [None] * 4                # mhave: None until read once
        self.drv_misf = [0] * 4
        self.drv_counted = False
        self.dw_sum = [0] * 4
        self.dw_n = 0
        self.warm_cnt_s = 0
        self.warm_misf = 0
        self.rprev = [0] * 4
        self.load_on = 0
        self.knocks = UNKNOWN
        self.pull_ret = self.pull_cyl = self.drv_ret = self.drv_cyl = UNKNOWN
        self.pull_now = False
        self.pull_held = 0
        self.lsum = self.ln = 0
        self.lam = TEL_S16_UNKNOWN
        self.front = self.rear = self.altitude = UNKNOWN
        self.adapt1 = self.adapt2 = UNKNOWN
        self.air_n = 0
        self.air_short = False

    def _open(self):
        self.rsum = [0] * 4
        self.rn = [0] * 4
        self.load_sum = self.load_n = 0
        self.fast = self.one = False
        self.not_idle = self.not_count = self.not_band = False
        self.pend = [0] * 4

    def engine(self, throttle):
        """compute.c's pull_watch()."""
        if throttle < KNOCK_PULL_THROTTLE:
            self.pull_held = 0
            self.pull_now = False
        elif self.pull_held < KNOCK_HOLD_FRAMES:
            self.pull_held += 1
            if self.pull_held == KNOCK_HOLD_FRAMES:
                self.pull_now = True
                self.pull_ret = 0
                self.pull_cyl = UNKNOWN
                if self.drv_ret == UNKNOWN:
                    self.drv_ret = 0

    def frame(self, can_id, d, ts, throttle, rpm_q4, in_gate=False, clt_c100=None):
        """compute_on_tel()."""
        if can_id == TEL_FAST:
            self._fast(d, ts, throttle, rpm_q4)
        elif can_id == TEL_CYL:
            self._cyl(d)
        elif d[0] >> 4 == 0:
            load = d[1] | (d[2] << 8)
            if self.load_n < 255:
                self.load_sum += load
                self.load_n += 1
            self.load_on = (self.load_on << 1) & 0xFF | (load >= KNOCK_LOAD * TEL_LOAD_A6)
            self.cap = d[3] | (d[4] << 8)
            self.rear = _sat(d[5])
        elif d[0] >> 4 == 1:
            self.altitude = _sat(d[1])
            self.adapt1 = _sat(d[4] ^ 0x80)
            self.adapt2 = _sat(d[5])
        elif d[0] >> 4 == TEL_PAGE_IDLE:
            self._air(d, in_gate, clt_c100)

    def _air(self, d, in_gate, clt_c100):
        """The idle's air (src/config.h, AIR_*): a page 2 of 0x6B6. One count
        for both, as compute.c has it: to AIR_WAIT the idle's pages before
        this one, over it the pages in a row against the verdict."""
        if not in_gate or d[5] & AIR_AC:
            self.air_n = 0
            return
        i = self.air_n
        w = i + 1 if i < AIR_WAIT else AIR_WAIT
        if d[3] | (d[4] << 8) == AIR_ZERO:
            if i:
                self.air_short = True               # never learnt
        elif i >= AIR_WAIT and clt_c100 is not None and clt_c100 >= AIR_WARM_C100:
            reg = d[1] | (d[2] << 8)
            if self.air_short:
                if abs(reg - AIR_ZERO) <= AIR_IN:
                    w = i + 1
                    if w == AIR_WAIT + AIR_IN_PAGES:
                        self.air_short = False
                        w = AIR_WAIT
            elif reg < AIR_ZERO - AIR_OUT:
                w = i + 1
                if w == AIR_WAIT + AIR_OUT_PAGES:
                    self.air_short = True
                    w = AIR_WAIT
        self.air_n = w

    def learn(self, trim=False, law=False):
        """0x609's Learn as txframes_gather_drive() puts it together, the
        trim's digit and the law's from the caller (they are 0x6B2's and
        0x6B6's page 9's, decode.c's)."""
        return (LEARN_NONE + (LEARN_BAND1 if self.sec_flags & FLAG_BAND1 else 0)
                + (0 if self.air_short else LEARN_AIR)
                + (LEARN_TRIM if trim else 0) + (LEARN_LAW if law else 0))

    def _fast(self, d, ts, throttle, rpm_q4):
        if self.seen and ((d[0] - self.prev_b0) & 0x0F) != 1 and self.lost < 0xFFFF:
            self.lost += 1
        self.prev_b0 = d[0]
        self.seen = self.fast = True
        self.last_ms = ts
        if throttle > GATE_THROTTLE or rpm_q4 < TEL_IDLE_MIN_Q4 or rpm_q4 > TEL_IDLE_MAX_Q4:
            self.not_idle = True
        if d[0] & TEL_FAST_NOCOUNT:
            self.not_count = True
        self.front = _sat(d[5])
        if self.ln < 255:
            self.lsum += (d[6] | (d[7] << 8)) - 32768
            self.ln += 1

    def _cyl(self, d):
        i = d[0] & 3
        self.one = True
        if not d[0] & TEL_CYL_BAND1:
            self.not_band = True
        if self.rn[i] < TEL_ROUGH_N_MAX:
            v = d[1] | (d[2] << 8)
            self.rsum[i] += v - 0x10000 if v >= 0x8000 else v
            self.rn[i] += 1
        if self.mprev[i] is not None:
            v = d[3] - self.mprev[i] if d[3] >= self.mprev[i] else d[3]
            self.pend[i] = min(self.pend[i] + v, 255)
        self.mprev[i] = d[3]
        v, w = _sat(d[4]), self.rprev[i]
        self.rprev[i] = v
        if self.knocks == UNKNOWN:
            self.knocks = 0
        # one step of the ECU's, not every rise: no more than a step, and
        # from nought a step with the control working
        if (w < v <= w + KNOCK_STEP_MID and self.knocks < KNOCK_COUNT_MAX
                and (w or (v >= KNOCK_STEP_END and self.load_on == KNOCK_ON_ALL))):
            self.knocks += 1
        if self.pull_now:
            if v > self.pull_ret:
                self.pull_ret, self.pull_cyl = v, i + 1
            if v > self.drv_ret:
                self.drv_ret, self.drv_cyl = v, i + 1

    def second(self, oil_c100):
        warm = oil_c100 is not None and oil_c100 >= HIST_WARM_OIL_C * 100
        band = self.one and not self.not_band
        counting = self.fast and not self.not_count
        valid = band and counting
        idle = band and self.fast and not self.not_idle
        all4 = True
        for i in range(4):
            if self.rn[i] == 0:
                all4 = False
            self.rough[i] = _rough_mean(self.rsum[i], self.rn[i])
            # 0x605's window (version 5.1): the oldest second out, this one in
            self.sw_tot[i] += self.rsum[i] - self.sw_sum[self.sw_idx][i]
            self.sw_ntot[i] += self.rn[i] - self.sw_n[self.sw_idx][i]
            self.sw_sum[self.sw_idx][i] = self.rsum[i]
            self.sw_n[self.sw_idx][i] = self.rn[i]
            self.rshow[i] = _rough_mean(self.sw_tot[i], self.sw_ntot[i])
        self.sw_idx = (self.sw_idx + 1) % TEL_SHOW_S
        # 0x604's Load in VCDS's per cent (version 4.0, config.h LOAD_PCT_MAX):
        # 100 x the load over its cap, over the second's page 0s.
        self.load = (UNKNOWN if self.load_n == 0 or self.cap == 0
                     else min(_div_round(self.load_sum * 100, self.cap * self.load_n), 100))
        self.sec_flags = ((FLAG_BAND1 if band else 0) | (FLAG_COUNTING if counting else 0)
                          | (FLAG_MISF_VALID if valid else 0))
        if idle and all4:
            for i in range(4):
                if self.rw_n >= TEL_WINDOW_S:
                    self.rwsum[i] -= self.rwin[self.rw_idx][i]
                self.rwin[self.rw_idx][i] = self.rough[i]
                self.rwsum[i] += self.rough[i]
                if warm:
                    self.dw_sum[i] += self.rough[i]
            self.rw_n = min(self.rw_n + 1, TEL_WINDOW_S)
            self.rw_idx = (self.rw_idx + 1) % TEL_WINDOW_S
            if warm and self.dw_n < 0xFFFF:
                self.dw_n += 1
        if valid:
            self.drv_counted = True
            sum4 = 0
            for i in range(4):
                self.drv_misf[i] = min(self.drv_misf[i] + self.pend[i], 0xFFFF)
                sum4 += self.pend[i]
            if idle:
                for i in range(4):
                    if self.mw_n >= TEL_WINDOW_S:
                        self.mwsum[i] -= self.mwin[self.mw_idx][i]
                    self.mwin[self.mw_idx][i] = self.pend[i]
                    self.mwsum[i] += self.pend[i]
                self.mw_n = min(self.mw_n + 1, TEL_WINDOW_S)
                self.mw_idx = (self.mw_idx + 1) % TEL_WINDOW_S
                if warm and self.warm_cnt_s < 0xFFFF:
                    self.warm_cnt_s += 1
                    self.warm_misf = min(self.warm_misf + sum4, 0xFFFF)
        self._open()

    def lambda_close(self):
        if self.ln:
            self.lam = max(_div_round_s(self.lsum, self.ln), TEL_S16_MIN)
            self.lsum = self.ln = 0

    # --- the getters, compute.c's of the same names -------------------------
    def weak(self):
        return _weak(self.rwsum, self.rw_n)

    def misf_known(self):
        return bool(self.sec_flags & FLAG_MISF_VALID) and self.mw_n != 0

    def misf(self, i):
        return _sat(self.mwsum[i]) if self.misf_known() else UNKNOWN

    def misf_idle(self):
        return _sat(sum(self.mwsum)) if self.misf_known() else UNKNOWN

    def drv(self, i):
        return _sat(self.drv_misf[i]) if self.drv_counted else UNKNOWN

    def hist(self):
        """(misf, misf_all, weak_cyl, weak_by) of the record."""
        misf = (UNKNOWN if self.warm_cnt_s < HIST_MIN_IDLE_S
                else _sat(_div_round(self.warm_misf * MISF_AVG_SCALE, self.warm_cnt_s)))
        wc, wb = _weak(self.dw_sum, self.dw_n)
        # 0x609's Misf (7.0): the whole drive's, the four together
        misf_all = _sat(sum(self.drv_misf)) if self.drv_counted else UNKNOWN
        return misf, misf_all, wc, wb


HIST_MIN_IDLE_S = 60            # src/config.h


def _fnv(h, b):
    return ((h ^ (b & 0xFF)) * 16777619) & 0xFFFFFFFF


def tel_summary(frames):
    """replay_core.h's walk over a timestamped log: the hash of every close
    -- 0x604's IdleHealth and IdleNow and every figure of the ECU's frames --
    and the figures at the end, as test/build/replay_host prints them."""
    t = TelTrack()
    idle = IdleTrack()
    speed = 0
    target = IDLE_NO_TARGET
    throttle = rpm_q4 = 0
    oil = clt = None
    h = 2166136261
    secs = 0
    next_sec = next_lam = None
    for f in reframed(frames):
        if f.ts_ms is None:
            return {}
        ts = f.ts_ms
        if next_sec is None:
            next_sec, next_lam = ts + 1000, ts + 100
        if ts >= next_sec:
            t.second(oil)
            for i in range(4):
                v = t.rshow[i] & 0xFFFF
                h = _fnv(h, v >> 8)
                h = _fnv(h, v)
                h = _fnv(h, t.misf(i))
                h = _fnv(h, t.drv(i))
            h = _fnv(h, t.misf_idle())
            for b in t.weak():
                h = _fnv(h, b)
            for b in (t.load, t.sec_flags, t.pull_ret, t.pull_cyl, t.drv_ret,
                      t.drv_cyl, t.knocks):
                h = _fnv(h, b)
            for b in t.hist():
                h = _fnv(h, b)
            h = _fnv(h, idle.shown)
            h = _fnv(h, int(idle.idling))
            h = _fnv(h, int(t.air_short))
            secs += 1
            next_sec = ts + 1000
        if ts >= next_lam:
            t.lambda_close()
            v = t.lam & 0xFFFF
            h = _fnv(h, v >> 8)
            h = _fnv(h, v)
            for b in (t.front, t.rear, t.adapt1, t.adapt2, t.altitude):
                h = _fnv(h, b)
            next_lam = ts + 100
        d = f.data
        if f.can_id == 0x280 and len(d) >= 8:
            rpm_q4 = d[2] | (d[3] << 8)
            throttle = d[5]
            idle.frame(ts, rpm_q4, throttle, speed, target,
                       oil is not None and oil >= HIST_WARM_OIL_C * 100)
            t.engine(throttle)
        elif f.can_id == 0x1A0 and len(d) >= 4:
            if (d[1] & 0x40) != 0 and (d[1] & 0x03) == 0:
                speed = (d[2] | (d[3] << 8)) * 5
        elif f.can_id == 0x288 and len(d) >= 6:
            clt = None if d[1] == 0xFF else d[1] * 75 - 4800
            target = d[5]
        elif f.can_id == 0x420 and len(d) >= 4:
            oil = None if d[3] == 0xFF else (d[3] - 60) * 100
        elif TEL_FAST <= f.can_id <= TEL_REST and len(d) >= 8:
            t.frame(f.can_id, d, ts, throttle, rpm_q4, idle.in_gate, clt)
    misf, misf_all, wc, wb = t.hist()
    return {"idle_rough": idle.counts(), "idle_steps": idle.n,
            "idle_ms": idle.idle_ms, "idle_health": idle.shown,
            "drv_idle_s": min(idle.warm_ms // 1000, 65535),
            "drv_health": idle.health(),
            "tel_hash": h, "tel_seconds": secs, "tel_lost": t.lost,
            "tel_knocks": t.knocks, "tel_drv_ret": t.drv_ret,
            "tel_drv_cyl": t.drv_cyl, "drv_misf": misf, "drv_misf_all": misf_all,
            "drv_weak_cyl": wc, "drv_weak_by": wb,
            "air_learnt": int(not t.air_short)}


def firmware_summary(path):
    """What `replay.py --host-build` compares against test/build/replay_host:
    IdleHealth -- the running grade and the figure shown -- and the drive's
    warm idle from 0x280, and everything of the ECU's frames, all from one walk
    (tel_summary()). Empty for a log with no timestamps."""
    frames = canlog.parse_file(path, fix_doubled=os.path.basename(path).startswith("02"))
    if not frames or frames[0].ts_ms is None:
        return {}
    return tel_summary(frames)


def health_summary(path):
    """The idle and the start as a converter would have had them at the end
    of a log, the figures of version 2.1 among them -- for the tools and the
    fixtures' summary; the firmware's own today are firmware_summary()'s.

    The grade is IdleTrack's from the last start to the end of the log: a new
    start clears it (compute.c, start_watch()). Over a log with one start or
    none that is the whole log. Empty for a log with no timestamps.
    """
    frames = canlog.parse_file(path, fix_doubled=os.path.basename(path).startswith("02"))
    if not frames or frames[0].ts_ms is None:
        return {}
    gated = series(path)[3]
    t0 = last_start_s(frames)
    idle = idle_track(gated, t_from=t0)
    wsum, total, _ = misfires(gated, t_from=t0)
    crank, dip, clt = start_fields(frames)
    dev, weak, blocks, named = cylinders(gated, t_from=t0)
    return {"idle_rough": idle.counts(), "idle_steps": idle.n,
            "idle_ms": idle.idle_ms, "idle_health": idle.shown,
            "misf_window": wsum, "misf_total": total,
            "start_crank": crank, "start_dip": dip, "start_clt": clt,
            "cyl1": dev[0], "cyl2": dev[1], "cyl3": dev[2], "cyl4": dev[3],
            "cyl_weak": weak, "cyl_blocks": blocks, "cyl_named": int(named),
            **dict(zip(("drv_idle_s", "drv_health", "drv_misf", "drv_weak",
                        "drv_weak_cyl"), drive_summary(frames))),
            **dict(zip(("knock_retard", "drv_knocks"), knock_summary(frames)))}


# --- per-cylinder structure ------------------------------------------------
#
# Each update is one 180 deg window (docs/firmware/can-decoding.md trap 6), and the cylinders
# take turns, so a cylinder that differs from its neighbours repeats every FOUR
# windows -- 720 deg, one full four-stroke cycle, the same cylinder coming
# round. That is a PERIOD in the sequence, and a period is testable.
#
#   one cylinder differing            -> period 4  (f = 0.25 cycles/window)
#   two differing, OPPOSITE in order  -> period 2  (f = 0.50)
#   two differing, ADJACENT in order  -> period 4, with a period-2 component
#   all four differing EQUALLY        -> NO period at all
#
# ⚠ THE LAST LINE IS THE IMPORTANT ONE. This method is blind by construction to
# four cylinders that are equally bad: the governor holds the mean speed and
# nothing periodic is left. "It is all four together" is the one hypothesis
# that cannot be confirmed or refuted here.
#
# ⚠ AND IT NAMES NO CYLINDER. Which slot is which cylinder needs camshaft phase
# (not on this bus) and the firing order (not sourced anywhere in this repo).
# Worse, the ABSOLUTE PHASE IS LOST at every missed update, so slot 0 of one
# run is not slot 0 of the next -- which is why every statistic below is
# computed WITHIN a run and only then combined.

CYL_BREAK_HOLD = 6   # a hold this long is a missed window: the phase slips
CYL_DETREND = 21     # centred moving average, removing the governor's wander.
                     # ⚠ NOT a multiple of 4: a length-4k moving average
                     # annihilates period 4 exactly, which would delete the
                     # signal being looked for. At 21 the attenuation is ~5 %.
CYL_BLOCK = 64       # periodogram block. A power of two so that f = 0.25 and
                     # f = 0.50 fall exactly on bins 16 and 32 rather than
                     # leaking between two.


def cylinder_runs(gated, t_from=None, t_to=None):
    """Sequences of one engine-speed value per 180 deg window.

    Broken wherever a hold of CYL_BREAK_HOLD frames or more says a window was
    never observed -- two consecutive windows quantising to the same 0.25 rpm
    value. Each break loses the cylinder phase, so the runs cannot be pooled.
    """
    out, cur, prev, hold = [], [], None, 0
    for s in _settled_stream(gated, t_from, t_to):
        if s is None:
            if len(cur) > 40:
                out.append(cur)
            cur, prev, hold = [], None, 0
            continue
        if prev is None:
            prev, hold = s, 1
            continue
        if s == prev:
            hold += 1
            continue
        if hold >= CYL_BREAK_HOLD:
            if len(cur) > 40:
                out.append(cur)
            cur = []
        cur.append(prev / 4.0)
        prev, hold = s, 1
    if len(cur) > 40:
        out.append(cur)
    return out


def _detrend(v, w=CYL_DETREND):
    h = w // 2
    return [v[i] - sum(v[i - h:i + h + 1]) / w for i in range(h, len(v) - h)]


def slot_means(run):
    """The four phase-slot means of one run, in rpm, deviation from its mean.

    One slot is one cylinder. WHICH one is unknowable, and it differs between
    runs, so these are a shape and never a name.

    Returns (means, spread, se, n, sd_true).

    ⚠ ``spread`` -- the plain max minus min -- is BIASED UPWARD and must not be
    compared between recordings of different length. Four means of pure noise
    still have a range: about 2.06 standard errors for four draws, so a run
    whose slot means carry +-1.4 rpm of noise shows nearly 3 rpm of "spread"
    from an engine whose cylinders are identical. The shorter the run, the
    bigger the bias, so comparing a short recording against a long one this way
    manufactures a difference.

    ``sd_true`` is the unbiased one and is the figure to quote: the variance
    between the slot means minus the variance the noise puts there,
    ``var(means) - mean(SE^2)``, floored at zero and square-rooted. It is what
    the rough-against-smooth comparison in aqyecu's docs/engine-health/refuted.md A5 rests on.
    """
    d = _detrend(run)
    slots = [[] for _ in range(4)]
    for i, x in enumerate(d):
        slots[i % 4].append(x)
    if min(len(x) for x in slots) < 8:
        return None
    means = [statistics.mean(x) for x in slots]
    se = statistics.mean(statistics.stdev(x) / math.sqrt(len(x)) for x in slots)
    se2 = statistics.mean((statistics.stdev(x) ** 2) / len(x) for x in slots)
    sd_true = math.sqrt(max(0.0, statistics.pvariance(means) - se2))
    return means, max(means) - min(means), se, len(d), sd_true


def period_power(runs, freq, block=CYL_BLOCK, half=5):
    """Power at `freq` against the MEDIAN of the neighbouring bins.

    A ratio rather than an absolute, and against the local continuum rather
    than the whole spectrum, because the idle governor puts a great deal of
    power at low frequency and none of that is per-cylinder. Returns
    (ratio, n_blocks); check it against a control frequency where nothing is
    expected before believing any of it.
    """
    blocks = []
    for r in runs:
        d = _detrend(r)
        for start in range(0, len(d) - block + 1, block // 2):
            blocks.append(d[start:start + block])
    if len(blocks) < 3:
        return None, len(blocks)
    acc = [0.0] * (block // 2)
    for b in blocks:
        m = sum(b) / block
        x = [v - m for v in b]
        for k in range(1, block // 2 + 1):
            w = 2.0 * math.pi * k / block
            re = sum(v * math.cos(w * i) for i, v in enumerate(x))
            im = sum(v * math.sin(w * i) for i, v in enumerate(x))
            acc[k - 1] += (re * re + im * im) / block
    sp = [v / len(blocks) for v in acc]
    c = int(round(freq * block)) - 1
    near = [sp[i] for i in range(max(0, c - half), min(len(sp), c + half + 1))
            if abs(i - c) > 1]
    med = statistics.median(near)
    return (sp[c] / med if med else 0.0), len(blocks)


def step_hist(gated, t_from=None, t_to=None, edges=None):
    """How often each size of step between firing events happens.

    Returns (percentages, n). This is the distribution the grade summarises,
    and it is the answer to "what is actually being measured": not an event,
    not a threshold, but the SHAPE of this table compressed into one number.
    """
    if edges is None:
        edges = ((0, 2), (2, 4), (4, 6), (6, 10), (10, 15), (15, 25),
                 (25, 10 ** 9))
    steps = _settled_steps(gated, t_from, t_to)
    n = len(steps)
    if not n:
        return [0.0] * len(edges), 0
    return ([100.0 * sum(1 for d in steps if lo * 4 <= d < hi * 4) / n
             for lo, hi in edges], n)


def _settled_stream(gated, t_from=None, t_to=None):
    """The settled-idle samples in q4, with None marking a break in the gate.

    One walk of dips_cheap()'s gate and settle rule, which cylinder_runs()
    was measured with; the grade's own is IdleTrack's.
    """
    trip = int(TRIP_RPM * 4)
    base = None
    idle_since = None
    for t, rpm_q4, throttle, speed_mmh, *_ in gated:
        if (t_from is not None and t < t_from) or (t_to is not None and t >= t_to):
            continue
        if speed_mmh > GATE_SPEED_MMH or throttle > GATE_THROTTLE or rpm_q4 == 0:
            base, idle_since = None, None
            yield None
            continue
        if idle_since is None:
            idle_since = t
        if base is None:
            base = rpm_q4 << EWMA_SHIFT
        baseline = base >> EWMA_SHIFT
        below = baseline - rpm_q4
        settled = (t - idle_since) >= SETTLE_S
        if not settled and below >= trip:
            idle_since = t
        if settled:
            yield rpm_q4
        base += rpm_q4 - baseline


def _settled_steps(gated, t_from=None, t_to=None):
    """|step| in q4 units, once per change of the field, over the idle the
    grade is taken over -- roughness()'s own steps, before the deadband."""
    return [d for _, d in idle_track(gated, t_from, t_to).steps]


def rough_bands(gated, t_from=None, t_to=None, deadband_rpm=ROUGH_DEADBAND_RPM):
    """What share of the dead-banded sum each size of step contributes.

    This is the argument for grading rather than counting, in numbers: the
    band that carries the discrimination is 10-20 rpm, and TRIP_RPM sits just
    above it.
    """
    dead = deadband_rpm * 4
    edges = ((3, 5), (5, 10), (10, 20), (20, 10 ** 9))
    total = 0
    parts = [0] * len(edges)
    for d in _settled_steps(gated, t_from, t_to):
        step = max(0, d - dead)
        total += step
        for i, (lo, hi) in enumerate(edges):
            if lo * 4 <= d < hi * 4:
                parts[i] += step
                break
    if not total:
        return total, [0.0] * len(edges)
    return total / 4.0, [100.0 * p / total for p in parts]


def _last(seq, t):
    vals = [v for tt, v in seq if tt <= t]
    return vals[-1] if vals else float("nan")


def report(path, thresholds, t_from, t_to, label=None, depths_too=False):
    rpm, oil, clt, gated = series(path)
    counts, span = [], 0.0
    for thr in thresholds:
        ev, span = dips(rpm, thr, t_from, t_to)
        counts.append(ev)
    cheap, idle_s = dips_cheap(gated, t_from, t_to)
    seg = [
        r
        for t, r in rpm
        if (t_from is None or t >= t_from) and (t_to is None or t < t_to)
    ]
    end = t_to if t_to is not None else rpm[-1][0]
    cells = "  ".join(
        "%4d (%5.1f/min)" % (len(ev), len(ev) * 60 / span if span else 0)
        for ev in counts
    )
    cells += "  | %4d (%5.1f/min) in %5.1fs" % (
        len(cheap), len(cheap) * 60 / idle_s if idle_s > 1 else 0.0, idle_s)
    print(
        "%-26s %6.1fs  %5.0f rpm  %s  oil %5.2f  clt %6.2f"
        % (
            label or os.path.basename(path),
            span,
            sum(seg) / len(seg) if seg else 0,
            cells,
            _last(oil, end),
            _last(clt, end),
        )
    )
    if depths_too:
        for thr, ev in zip(thresholds, counts):
            print("    >=%d rpm: %s" % (
                thr, " ".join("%.1f" % d for d in
                              sorted((d for _, d in ev), reverse=True))))
    return counts


#: The rough and the smooth recordings, as the contrast is quoted from them.
#: Both rough logs are the engine BEFORE the injectors, plugs and leads; both
#: smooth ones are the same engine, the same week, at 73 C. ⚠ So the contrast
#: below is between temperature states of one engine and NOT between a sick
#: engine and a well one -- no recording of a well one exists yet. What it
#: establishes is the scale's 100 point; whether the index separates sick from
#: well is still open: the post-repair idle was not healthy either.
ROUGH_LOGS = ("09_idle_60s_z1.txt", "18_coldstart_z1.txt")
SMOOTH_LOGS = ("11_idle_noac_z1.txt", "12_idle_ac_z1.txt")


def _window(path, t_from, t_to):
    for name, lo, hi in TABLE:
        if os.path.basename(path) == name:
            return (lo if t_from is None else t_from,
                    hi if t_to is None else t_to)
    return t_from, t_to


def _cylinders_main(paths, args):
    print("Power at a frequency against the MEDIAN of its neighbouring bins.")
    print("f=0.25 is period 4 = one cylinder; f=0.50 is period 2 = two opposite")
    print("ones. 0.20 and 0.30 are controls: nothing should be there.\n")
    print("%-26s %6s %8s %8s %8s %8s" % (
        "log", "blocks", "f=0.25", "f=0.50", "f=0.20", "f=0.30"))
    for path in paths:
        lo, hi = _window(path, args.t_from, args.t_to)
        runs = cylinder_runs(series(path)[3], lo, hi)
        r25, n = period_power(runs, 0.25)
        if r25 is None:
            print("%-26s %6d  -- too little settled idle to test --"
                  % (os.path.basename(path), n))
            continue
        print("%-26s %6d %7.1fx %7.1fx %7.1fx %7.1fx" % (
            os.path.basename(path), n, r25,
            period_power(runs, 0.50)[0],
            period_power(runs, 0.20)[0],
            period_power(runs, 0.30)[0]))

    print("\nThe four phase slots of each long run, in rpm about its own mean.")
    print("⚠ One slot is one cylinder, but WHICH is unknowable and it differs")
    print("between runs -- a shape, never a name.\n")
    print("%-26s %7s  %-30s %8s %9s" % (
        "log", "windows", "slots (rpm)", "spread", "sd_true"))
    print("⚠ 'spread' is biased upward by noise and is NOT comparable between")
    print("  recordings; 'sd_true' has that subtracted and is the one to use.\n")
    summary = {}
    for path in paths:
        lo, hi = _window(path, args.t_from, args.t_to)
        runs = sorted(cylinder_runs(series(path)[3], lo, hi),
                      key=len, reverse=True)
        for i, r in enumerate(runs):
            got = slot_means(r)
            if got is None or got[3] < 80:
                continue
            means, spread, se, n, sd_true = got
            summary.setdefault(os.path.basename(path), []).append(sd_true)
            if i < 3:
                print("%-26s %7d  %-30s %6.2f %8.2f" % (
                    os.path.basename(path), n,
                    " ".join("%+6.2f" % v for v in means), spread, sd_true))
    if summary:
        print("\n%-26s %7s %9s   %s" % ("log", "runs", "mean sd_true", "range"))
        for name, v in summary.items():
            print("%-26s %7d %9.2f rpm   %.2f - %.2f" % (
                name, len(v), statistics.mean(v), min(v), max(v)))
    return 0


def _roughness_main(paths, args):
    if args.deadbands:
        print("deadband   rough %-18s smooth %-17s contrast"
              % ("(" + ", ".join(n[:2] for n in ROUGH_LOGS) + ")",
                 "(" + ", ".join(n[:2] for n in SMOOTH_LOGS) + ")"))
        cache = {n: series(os.path.join(FIXTURES, n))[3]
                 for n in ROUGH_LOGS + SMOOTH_LOGS}
        for k in (0, 1, 2, 3, 5, 8):
            def mean_of(names):
                vals = []
                for n in names:
                    lo, hi = _window(n, None, None)
                    vals.append(roughness(cache[n], lo, hi, deadband_rpm=k)[0])
                return sum(vals) / len(vals)
            r, c = mean_of(ROUGH_LOGS), mean_of(SMOOTH_LOGS)
            print("  %2d rpm      %7.3f rpm              %7.3f rpm          %5.2fx"
                  % (k, r, c, (r / c) if c else 0.0))
        return 0

    if args.hist:
        # What the grade is a summary OF. --bands says where the SUM comes
        # from; this says how often each size of step happens at all, which
        # is the shape a reader can actually picture. The rough pair and the
        # smooth pair each agree with themselves and differ from each other
        # in the 6-15 rpm columns -- everything else is much the same.
        edges = ((0, 2), (2, 4), (4, 6), (6, 10), (10, 15), (15, 25),
                 (25, 10 ** 9))
        print("%-26s %7s  %s" % ("log", "events",
              "  ".join("%5s" % ("%d-%d" % e if e[1] < 10 ** 9 else ">%d" % e[0])
                        for e in edges)))
        for path in paths:
            lo, hi = _window(path, args.t_from, args.t_to)
            hist, n = step_hist(series(path)[3], lo, hi, edges)
            if n < 50:
                continue
            print("%-26s %7d  %s" % (os.path.basename(path), n,
                  "  ".join("%4.1f%%" % h for h in hist)))
        return 0

    if args.bands:
        print("%-26s %9s   %s" % ("log", "sum", "share of it by size of step"))
        print("%-26s %9s   %7s %7s %7s %7s"
              % ("", "", "3-5", "5-10", "10-20", ">=20"))
        for path in paths:
            lo, hi = _window(path, args.t_from, args.t_to)
            total, parts = rough_bands(series(path)[3], lo, hi)
            print("%-26s %7.0f rpm   %6.1f%% %6.1f%% %6.1f%% %6.1f%%"
                  % (os.path.basename(path), total, *parts))
        return 0

    print("%-26s %8s %7s %8s %7s %6s  %s"
          % ("log", "idle", "events", "mean", "byte", "index", "oil / clt"))
    for path in paths:
        lo, hi = _window(path, args.t_from, args.t_to)
        rpm, oil, clt, gated = series(path)
        spans = [(lo, hi)]
        if args.windows:
            t0 = gated[0][0] if gated else 0.0
            start = lo if lo is not None else t0
            end = hi if hi is not None else (gated[-1][0] if gated else 0.0)
            spans = [(w, min(w + args.windows, end))
                     for w in _frange(start, end, args.windows)]
        for a, b in spans:
            mean_rpm, counts, n, idle_s = roughness(gated, a, b)
            if n < 50:
                continue
            print("%-26s %7.1fs %7d %6.3f rpm %7d %6d  oil %5.1f  clt %5.1f"
                  % (os.path.basename(path) if len(spans) == 1
                     else "  %.0f-%.0f s" % (a, b),
                     idle_s, n, mean_rpm, counts, idle_index(counts),
                     _last(oil, b if b is not None else 1e9),
                     _last(clt, b if b is not None else 1e9)))
    return 0


def _frange(start, end, step):
    t = start
    while t < end:
        yield t
        t += step


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    ap.add_argument("files", nargs="*", help="logs to read (default: the table)")
    ap.add_argument("--thresholds", default="20,15", help="rpm, comma separated")
    ap.add_argument("--from", dest="t_from", type=float, default=None)
    ap.add_argument("--to", dest="t_to", type=float, default=None)
    ap.add_argument("--depths", action="store_true",
                    help="print the depth of every dip instead of counting them")
    ap.add_argument("--segments", action="store_true",
                    help="print how often 0x280's engine-speed field changes")
    ap.add_argument("--degrees", action="store_true",
                    help="...and the same gaps as crank angle, which is sharper")
    ap.add_argument("--roughness", action="store_true",
                    help="grade the idle instead of counting events")
    ap.add_argument("--bands", action="store_true",
                    help="with --roughness: where the sum comes from, by step size")
    ap.add_argument("--deadbands", action="store_true",
                    help="with --roughness: the contrast against the deadband")
    ap.add_argument("--cylinders", action="store_true",
                    help="look for per-cylinder structure: period 4 = one, 2 = two")
    ap.add_argument("--hist", action="store_true",
                    help="with --roughness: how often each size of step happens")
    ap.add_argument("--windows", type=float, default=None, metavar="S",
                    help="with --roughness: split each log into windows of S seconds")
    args = ap.parse_args(argv)

    paths = args.files or [os.path.join(FIXTURES, n) for n, _, _ in TABLE]

    if args.degrees:
        print("%-26s %11s %6s %10s %11s" % (
            "log", "rpm band", "n", "update", "crank angle"))
        for path in paths:
            for lo, hi, n, gap, deg in segment_degrees(series(path)[0]):
                print("%-26s %5d-%-5d %6d %8.1f ms %8.0f deg" % (
                    os.path.basename(path), lo, hi, n, gap * 1000, deg))
        return 0

    if args.segments:
        print("%-26s %11s %6s %10s %10s" % (
            "log", "rpm band", "n", "update", "one firing"))
        for path in paths:
            for lo, hi, n, gap, firing in segments(series(path)[0]):
                print("%-26s %5d-%-5d %6d %8.1f ms %7.1f ms" % (
                    os.path.basename(path), lo, hi, n, gap * 1000, firing * 1000))
        return 0

    if args.cylinders:
        return _cylinders_main(paths, args)

    if args.roughness:
        return _roughness_main(paths, args)

    thresholds = [int(x) for x in args.thresholds.split(",")]
    header = "  ".join("%15s" % ("dips >=%d rpm" % t) for t in thresholds)
    print("%-26s %7s  %9s  %s  | %s"
          % ("log", "span", "mean", header, "cheap detector, over settled idle"))

    if args.files:
        for path in args.files:
            report(path, thresholds, args.t_from, args.t_to, depths_too=args.depths)
    else:
        for name, lo, hi in TABLE:
            report(os.path.join(FIXTURES, name), thresholds, lo, hi,
                   depths_too=args.depths)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
