# Firmware — ideas for extending the converter

**Ideas, not plans.** What the converter could do next, written down on
22/11/2026 when the owner asked what the engine-health work suggests, so that
none of them has to be thought of again. Each says what it would show, what it
would take and where it stands. One that is built moves out of this file into
the document that describes it; one that is declined stays here, marked, with
the reason, so it is not proposed twice.

The engine's own investigation is [`docs/engine-health/`](https://github.com/PoJD/aqyecu/tree/main/docs/engine-health/); this file is about
the converter, the display and the board.

---

## Built

- **Each cylinder's share of a standing idle, live** — frame 0x605, built
  22/11/2026. `frames.md`, *0x605*.
- **A summary of every drive's warm idles, kept in the EEPROM** — the
  owner's idea, frames 0x606 (this drive) and 0x607 (the previous one),
  built 22/11/2026: warm idle time, mean `IdleHealth`, misfires a minute,
  the weakest cylinder's mean deviation. `frames.md`, *0x606 and 0x607*.
- **Torque and Power as a driver reads them, and the pedal** — the
  owner's three asks of 2/12/2026 (no hard zero while driving, whole
  numbers about four times a second, engine braking below zero with the
  standing idle still a hard zero) and the pedal as a sensor of its own
  with no 0 ↔ 6 % jump; tuned in simulation with `tools/torquesim.py` and
  built the same day, 0x601 repacked as Power, Pedal, Torque, Flow,
  VddConv. `frames.md`, *The rule of 2/12/2026*. The engine braking it
  shows is the ECU's b7 under the drag line, not a measured braking
  torque. **The simulations, to play in a browser**:
  [a queue, `50`](https://htmlpreview.github.io/?https://github.com/PoJD/canfuel/blob/main/docs/firmware/torquesim/queue.html), [a drive with pulls and engine braking,
  `62`](https://htmlpreview.github.io/?https://github.com/PoJD/canfuel/blob/main/docs/firmware/torquesim/drive.html) — `docs/firmware/torquesim/`, remade by
  `python tools/torquesim.py test/fixtures/50_queue_drive_z1.txt --start 690
  --out docs/firmware/torquesim/queue.html` (and `62` from 1140 s,
  `drive.html`) whenever a knob moves; a knob that moves moves in
  `config.h` and in `torquesim.py`'s `FW` with it.

## Declined

### Not done: the engine lamp on 0x604

*Declined by the owner, 22/11/2026.* The lamp's state (0x480 b1 bit 3,
`can-decoding.md`) and a count of its lightings with the engine running could
ride in two free flag bits of 0x604. **The cluster already shows the lamp, and
it stays lit until the fault memory is cleared or several starts pass**, so
the display would add nothing.

## Proposed, with the display's own inputs — no change to the converter

The MFD15 has **six analog inputs, 0–5 V, ten bits**, and supplies the
sensors from pin C6 (`mfd15/docs/manual-mfd15-gen2.pdf`); the TRI format
already has an air/fuel-ratio sensor type. Each idea below is a sensor and
rows in the TRI file, nothing more:

- **A wideband lambda controller with an analog output.** Lambda is not on
  the bus (`can-decoding.md`, *What is NOT on the bus*), so this would be the
  first live view of the mixture — the engine-health questions about the
  mixture and the probes ([`docs/engine-health/open.md`](https://github.com/PoJD/aqyecu/blob/main/docs/engine-health/open.md), S19; H11, settled 1/12, in `refuted.md` C32). It
  needs a sensor boss in the exhaust.
- **A fuel pressure sender, 0–5 V, on the rail.** The rail pressure is
  to be measured once with a gauge ([`docs/engine-health/open.md`](https://github.com/PoJD/aqyecu/blob/main/docs/engine-health/open.md), *Kept for
  later*, 8u); live,
  it would show whether it moves when the idle stumbles (H7).

Worth doing only if those questions are still open after the timing belt
([`docs/engine-health/plan.md`](https://github.com/PoJD/aqyecu/blob/main/docs/engine-health/plan.md), Step 1).

## Proposed, firmware only

- **A ring of the last drives' summaries in EEPROM, read out over CAN**
  (*the owner*, 29/11/2026, proposed by Claude; not started). 0x606/0x607
  keep this drive and the one before; the owner photographs the display
  after each drive so that [`tools/displaylog.py`](https://github.com/PoJD/aqyecu/blob/main/tools/displaylog.py) can compare drives before
  and after a change on the car ([`docs/engine-health/plan.md`](https://github.com/PoJD/aqyecu/blob/main/docs/engine-health/plan.md), *After a
  change*). Kept on the converter instead: about thirty drives' records
  (warm idle minutes, health, misfires, the weakest cylinder and its
  deficit, a drive counter), written once at a drive's end, and sent on a
  request frame from the USBtin, so that the laptop collects them now and
  then and no photograph is needed. What it would take: the EEPROM's map
  (`persist.h`: the ring at 0..767 and the drive record's two slots from
  768 leave little room — the record shrunk or the ring shortened, by
  decision), the endurance arithmetic of one more write a drive (D120),
  a frame the converter answers (it transmits only on its own schedule
  now, `main.c`), a dump tool, and the coupling of any new frame to
  `mfd15` (`frames.md`). Worth it only if the photographs prove too
  laborious.

- **0x605 named by the camshaft's mark — a specification** (17/12/2026,
  at *the owner's* request: find a way to name the cylinders from the
  bus alone, and write the firmware's change down before anything is
  built; **not started, the owner decides**). The bus does carry the
  camshaft's phase, in the timing of 0x280's frames
  (`can-decoding.md`, *The camshaft's mark*): the stroke opened by
  cylinder 4's speed sends its next two frames late, on every standing
  idle of every timestamped capture, whichever cylinder is strong and
  on every ECU image. So Cyl1–Cyl4 can be real names again, and **this
  replaces both entries below** (the pair the wheel gives; Cyl14, Cyl23,
  PairNamed) if the owner takes it.
  - **What changes on the wire: nothing but what a name means.** 0x605
    keeps Cyl1–Cyl4, CylWeak, CylBlocks and its layout version;
    `CylNamed` (bit 0) says **the mark has named this stop's strokes**
    instead of "the strongest slot stood clear". 0x606/0x607 keep
    Weak and WeakCyl. The TRI needs no change, so by `changelog.md`'s
    rule it is a MINOR version. *A decision for the owner*: whether the
    reserved byte 6 should carry the mark's margin for the first weeks
    on the car (below, *What only the car can show*) — that one adds a
    TRI row.
  - **The measurement** (`compute.c`, `cyl_frame()`, which already puts
    every change of the speed on a stroke and a slot). At a change that
    opens a new stroke, remember `now_ms` and the slot; at the second
    gated 0x280 frame after it, **span** = `now_ms` less that time. A
    span of `CYL_MARK_LOST_MS` (25) or more holds a lost frame and is
    dropped, as is one cut short by the next change (it cannot be: two
    frames are about 20 ms and a stroke at idle 27–40) or by a held
    value (a stroke with no frame of its own opens no span).
  - **The decision, with no division.** Each slot takes its first
    `CYL_MARK_ROUND` (64) spans of a *round* into a sum; when all four
    have 64 the round's sums are added to four running totals (`uint16`:
    64 × 24 ms a round, 32 rounds at most) and the round starts again.
    **Named** when the largest total stands over the next by
    `CYL_MARK_FLOOR_MS` (80 ms, as a sum) and by `CYL_MARK_SLOPE_MS`
    (28 ms) for every round added: that slot is cylinder 4, the firing
    order 1-3-4-2 names the rest. Not named in `CYL_MARK_LIMIT` (32)
    rounds: the totals start again. The mark is about 56 ms a round
    and the scatter between two slots about 15, so the slope is half
    the mark and the floor five times the scatter — **the slope is what
    keeps a bus with no mark from being named by chance**: a floor of
    40 ms alone named a third of the runs whose spans had been put on
    random slots. On the captures (aqyecu's `tools/cammark.py
    --rounds`, which carries these constants as `ROUND_*`): **354 of
    the 358 standing runs named, none wrongly**, after a median of 612
    strokes (about 23 s at idle), nine in ten within 740, at most
    1,333; the four not named are too short for two rounds. With the
    spans on random slots (`--rounds --shuffled`): none of the 358
    named.
  - **How long a name lasts: the lock.** The count is phase-locked, so a
    slot stays its cylinder while `cyl_lock` holds; the totals and the
    name are forgotten in `cyl_drop()` with the rest (a gap, the car
    moving, the pedal) and found again at the next stop. Once named,
    the rounds go on into fresh totals, and one that names a
    *different* slot by the same rule clears the name — it cannot
    happen while the count holds, and if it does the count slipped.
  - **A block finished before the name** (a stop's first, as a rule:
    the name comes a little after it): published as today with `CylNamed` clear, its slots put on the
    cylinders by the largest total so far. With the flag clear the
    display's names are a guess, as they are today.
  - **What goes.** "The strongest slot is cylinder 2" and
    `CYL_NAME_MARGIN`, in `cyl_finish()` and in `idledips.py`'s
    `_cyl_finish()`; the warnings that the names are a convention
    (`frames.md` 0x605, `config.h`, `idledips.py`) become the mark's
    description. The crank wheel's correction (`CYL_WHEEL_Q16`) stays
    and gets its sign from the name instead of from the stronger pair.
  - **Twins and tests.** `tools/idledips.py`, `cylinders()`, carries
    the same rounds on the capture's own millisecond stamps, line for
    line, and `replay.py --host-build` holds the C to it exactly, as
    now. `test_compute.c` and `test_replay.py`: a stop named by a cut,
    one named by block 202, one on the original image, one whose
    strongest stroke is not cylinder 2 — from the frozen set where it
    has them, else the owner agrees which capture joins it.
    `test_scheduler.c`: the name survives the EEPROM write's blocking
    gap (spans it stretches are over `CYL_MARK_LOST_MS` or are noise in
    one round). `test_props.c`: no name without four full slots; a name
    never moves while the lock holds. aqyecu's
    `test_idledips_cylscan.py` then holds the oracle's names to
    `cammark.py`'s on the whole corpus.
  - **Cost.** RAM: four round sums, four totals, four counts, the open
    span's time, slot and frame count — about 24 bytes. Time: a
    subtraction and an addition on a 0x280 frame, four comparisons a
    round; no multiply, no division (`optimisation.md`); nothing new in
    a transmit slot.
  - **What only the car can show.** Every figure above is on the
    adapter's clock (whole milliseconds at reception). The converter
    stamps a frame with the pass that polled it: the same millisecond
    grain, plus the pass's own length, which is uneven (`timing.md`:
    the longest pass is several ms, the EEPROM write longer). That is
    noise, not a bias — nothing in the converter runs in step with the
    crank — but **how much margin it costs is not known until it runs**,
    and a capture and the converter cannot be on the bus together to
    compare. So the first build either shows the margin (byte 6) or is
    read against one stop named by block 202 on the same drive.
  - **The risk that stays.** The mark is the ECU's program's doing, not
    a signal it means to send: held from `18` to `87`, across the
    original, the remap and every Stage Z image, but an image that
    changed the code could move or remove it. Removed, `CylNamed` stays
    clear (no margin); moved, only a cut or block 202 would show it —
    aqyecu's `cammark.py` checks every capture that has either.

- **0x605's names held to the pair the wheel gives** (proposed 15/12/2026
  by Claude; not started). 0x605 names the cylinders by the convention
  that the strongest slot is 2. On the owner's fuel-factor images
  ([`docs/engine-health/open.md`](https://github.com/PoJD/aqyecu/blob/main/docs/engine-health/open.md) S1, *The fuel factor series, read by
  pair*) that stopped holding: on `78` the strongest slot jumped between
  the two slots of pair 2/3 in a quarter of the half minutes (1 and 4
  shown the other way round) and once fell on a slot of 1/4 (every name
  one slot over). The crank wheel's own alternation names the pair
  (1/4 or 2/3) on the overrun fuel cut before a stop ([`tools/pairscan.py`](https://github.com/PoJD/aqyecu/blob/main/tools/pairscan.py)),
  so the firmware could keep the name's pair fixed from it and choose
  only within the pair — a 90° slip no longer possible, the 360° one
  still a convention. What it would take: the alternation measured on
  the overrun (about 0.22 % of engine speed, [`tools/cylscan.py`](https://github.com/PoJD/aqyecu/blob/main/tools/cylscan.py)
  `WHEEL_ALT`), held into the stop, a twin in `idledips.py`, and the
  tests. On the original image the convention holds; worth it only if
  an image that moves fuel between cylinders stays.

- **0x605 by pair, always: Cyl14, Cyl23, PairNamed** (*the owner*, 15/12/2026, at the `fuel134b`
  write: he means to drive on the settled fuel image and keep watching
  it; not started). **No build switch** (*the owner*): a repair of the
  real cause would change which slot is strongest again, so any switch
  set for one image would mislead after it. **The layout changes**
  (*the owner*, the same day): Cyl1–Cyl4 and `CylNamed` are retired;
  0x605 carries **Cyl14** and **Cyl23**, each pair's share against the
  four's mean (the sum of its two, or their mean, a decision with the
  scale), and **`PairNamed`**, so the display's cylinder screen needs
  two rows instead of four and has room for more. The pairs survive the
  slip `78` showed most (the strongest slot within 2/3, a 360° mistake
  that swaps 2 with 3 and 1 with 4) but not a one-slot slip (180°),
  which swaps the pairs.
  - **What `PairNamed` means.** Today's `CylNamed` says only that the
    strongest slot stood `CYL_NAME_MARGIN` clear of the next; neither
    `compute.c`'s `cyl_finish()` nor `idledips.py`'s `_cyl_finish()`
    knows whether even the pair was told. It would say instead whether
    the pair was: the slot parity whose sum is higher (the crank wheel
    raises 2/3's slots, `cyl_finish()`'s `w`) standing a margin clear
    of the other. Set: the pairs are named; clear: even the pairs may
    be swapped, and on the owner's reading that is good news for the
    idle, the combustion evening out. CylWeak names the weaker pair
    (14 or 23; the TRI prints "1/4", "2/3", or "?" with the flag
    clear). The freed bytes are reserved (255) unless the cloud session
    finds a use the owner agrees.
  - **For the cloud session to settle on data first**: whether a
    block's parity sums tell the pair safely at all — the margin, over
    every capture's warm blocks and every injector cut that named the
    cylinders ([`cylscan.py`](https://github.com/PoJD/aqyecu/blob/main/tools/cylscan.py)), on the original image and on the fuel
    series — against the overrun's alternation ([`tools/pairscan.py`](https://github.com/PoJD/aqyecu/blob/main/tools/pairscan.py),
    the previous entry), which names the pair without the idle's own
    combustion. If neither is safe, pairs alone with the flag
    retired.
  - **Settled on data, 15/12/2026 evening** (the cloud, on `80`): **the
    parity sums are not safe on the image this is for.** Over the
    longest warm stop of every capture whose pairs a name can be put
    to — the overrun's alternation ([`pairscan.py`](https://github.com/PoJD/aqyecu/blob/main/tools/pairscan.py), 24 captures) or the
    owner's cut (`80`) — in `CYL_BLOCK_STROKES` blocks, the mean step
    of 2/3's slots less 1/4's: on the original image and on `fuel3`,
    `fuel13`, `fuel34` (23 captures, `27`–`78`) above zero in all but 7
    of 1,170 blocks (`56` 4 of 96, `60` 2 of 79, `65` 1 of 88; medians
    +1.9 to +5.6 rpm) — there the sum would name the pair; **on
    `fuel134` (`79`) 1 of 88 below zero and 54 under 1.5 rpm, and on
    `fuel134b` (`80`) 35 of 79 below zero** (median +0.33 rpm): with 1
    and 4 fed and 2 leaned, the pairs' combustion cancels the wheel's
    alternation and the higher parity is often 1/4. A margin cannot
    save it: the blocks under any margin are most of the stop. **The
    overrun's alternation is safe where it reads** (it agrees with
    every cut, `79` included) **but does not always read**: it needs a
    clean overrun at 1,300–2,500 rpm before the stop and an unbroken
    count to it; on `80` the last was an hour of queue earlier, and of
    the captures since 24/9 it read 24. So by the rule above: **pairs
    alone with the flag retired**, unless the owner wants the firmware
    to carry the overrun's alternation (a phase taken at the last
    clean overrun and kept while the count holds) — a larger change,
    not started. The scratch script is not kept; the figures are
    re-derived with `pairscan.phase_signs()` and `cylscan.Run.S`.
  - **0x606/0x607.** The drive record's weakest cylinder and its mean
    deviation become the weaker pair's; a decision, written in
    `frames.md`.
  - **Coupling.** The new layout changes `mfd15`'s TRI in the same
    commit — a MAJOR version by `changelog.md`'s rule, the layout
    version in byte 7 raised — (`frames.md`, *the coupling*). Twins: `idledips.py`'s
    `_cyl_finish()` and `compute.c`'s `cyl_finish()`, with
    `test_txframes.c` and `replay.py --host-build` holding them.
  - **Already done on the laptop**: [`tools/minutetable.py`](https://github.com/PoJD/aqyecu/blob/main/tools/minutetable.py) prints the
    pair sums 1+4 and 2+3 for every unnamed block, and for every block
    with `--pairs` (used from the `fuel134b` drive on).

## Proposed, needing a new board

- **The crank and cam sensors (G28, G40) read directly.** The way the ECU
  itself detects misfire: every tooth of the crank wheel timed, and the cam
  sensor naming the cylinders, where 0x605 has one engine speed per 180° and
  names them by a convention. It needs an input for an inductive sensor and
  one for a Hall sensor, a capture timer, and a tap on the wiring to the ECU
  that cannot load the signal the engine runs on. A new revision of the
  frozen board; the oscilloscope work on G28 and G40 planned in
  [`docs/engine-health/open.md`](https://github.com/PoJD/aqyecu/blob/main/docs/engine-health/open.md) (*Kept for later*, 6r) would show what such an input has to
  take.
- **K-line, to read VCDS block 014 without VCDS.** Settled that it cannot be
  done over CAN (`refuted.md` B13), which says what the K-line route would
  take. The owner decided on 22/11/2026 to stay with VCDS; kept here in case
  a new board is made for the item above anyway.
