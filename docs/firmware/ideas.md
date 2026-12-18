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
- **0x605 named by the camshaft's mark, at every idling stroke** — built
  18/12/2026 (*the owner*: the mark the only way a cylinder is named; a
  figure in a queue, not only at a stop). The specification of
  17/12/2026 was built as written, but for two of the owner's changes:
  the count and the mark run at any speed between 500 and 2400 rpm, and
  the figure is a running mean of every idling stroke, the car standing
  or not, from about 2.5 s into an idle. A figure is never made before a
  name, so the "block before the name" the specification allowed for
  does not exist, and byte 6 stays reserved (`CylNamed` is enough,
  *the owner*). `frames.md`, *0x605*; `config.h`, 0x605.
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

- **The knock control's retard through a pull, from 0x280 alone** (*the
  owner*, 18/12/2026: an approximation of VCDS block 020 without VCDS, in
  the full-throttle pulls; **proposed, not built — his decision**).
  **This stood under *Declined* for a morning** (`d4a4ea8`): the first
  look averaged 0x280's b4 − b1 over a pull, found half a bit and an AUC
  of 0.60 pull by pull, and concluded the data did not carry it. The
  average was the mistake: the ECU puts **each cylinder's own retard on
  about one frame in four, at its full size** (`can-decoding.md`, *The
  knock control's retard on 0x280*; read in the ECU's code, aqyecu's
  [`ecu/README.md`](https://github.com/PoJD/aqyecu/blob/main/ecu/README.md), *The torque bytes of 0x280*).
  - **What it would show.** With the pedal on the floor for a second (the
    throttle byte at 205 or more), every 0x280 frame: a *spike* is a
    frame whose b4 − b1 stands two bits or more over both neighbours'; a
    leaky count of spikes says a retard is present; then
    **`PullRetard`** — the largest spike of the pull now running or last
    finished, in bits: about °CA at 4,700–5,900 rpm, an under-reading
    above; 0 a pull with nothing found, 255 no pull yet — and
    **`Knocks`** — the knocks of the drive's pulls (a retard appearing,
    or its spike growing by two bits), a floor; 255 no pull yet. The
    bytes are there: byte 6 of 0x605 and byte 6 of 0x606 / 0x607 are
    reserved (`frames.md`), and the drive record's slot in the EEPROM
    has room for a tenth byte.
  - **How well it reads**, against the 020 logs of aqyecu's `86`, `87`,
    `88` (46 pulls; aqyecu's [`tools/knockbus.py`](https://github.com/PoJD/aqyecu/blob/main/tools/knockbus.py), the same rule in Python):
    a knock in 12 of the 13 pulls 020 shows 1.4 °CA or more in, in none
    of the 33 where 020 stays at zero.
  - **What it cannot do**: name the cylinder; give degrees other than by
    that rule of thumb; count two cylinders knocking together as two;
    see anything above about 5,900 rpm on the original calibration, or
    reliably at the very top of an image whose spark stands at the ECU's
    optimum there (the one miss: 3.0 °CA at 6,250 rpm). **What a degree
    reads moves with the spark map**, so a figure compares drives on one
    image, and 020 stays the instrument for degrees and cylinders
    (aqyecu's `tools/knockscan.py`).
  - **What it would take — the room, measured.** A prototype on version
    2.1 (18/12/2026, a scratch copy under XC8 v4.00, not kept; its C
    gives `knockbus.py`'s knocks frame for frame on `55`, `86` and `88`)
    with both figures and the EEPROM byte: **636 bytes, of the 838
    that version 2.1 leaves free**, with the detector working on a copy
    of its eight bytes of state; 498 with `PullRetard` alone — and
    1,002, which does not fit, written as the other trackers are,
    through the state's pointer. So nothing has to be cut, and about
    200 bytes are left after it. Beyond the room:
    b1 and b4 decoded (`decode.c`), the constants in `config.h`, the
    oracle in `tools/idledips.py` beside 0x604's and its twin tests, the
    struct copy in `tools/cycles.py`'s tables and `timing.md`, the layout
    of 0x605 and of 0x606 / 0x607 changed with `mfd15`'s TRI in the same
    breath, and the drive record grown to ten bytes — the nine-byte
    record on the car then fails its CRC once, and 0x607 reads "not
    stored" until the first drive is written.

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

- **0x605's names held to the pair the wheel gives** and **0x605 by pair,
  always: Cyl14, Cyl23, PairNamed** (both 15/12/2026) are **superseded**
  by the camshaft's mark (18/12/2026, *Built* above): the cylinders have
  names of their own again, on every image. The two entries are in git
  (`git log -S "PairNamed" -- docs/firmware/ideas.md`).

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
