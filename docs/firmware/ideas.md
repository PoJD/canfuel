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

### Not done: the knock control's retard from the bus, in place of VCDS 020

*Looked into at the owner's request and not built, 18/12/2026: the data do
not carry it.* The question was a counterpart of `Misfires` for VCDS block
020 (the retard after a knock, by cylinder).

- **By cylinder: no.** No byte names a cylinder (`can-decoding.md`, *The
  camshaft's mark*), and the knocks of this engine are at 4,700 rpm and over,
  where 0x280's 10 ms frame cannot see one stroke from the next
  (`CYL_LOCK_MAX_Q4`).
- **For the whole engine: a trace, too faint to use.** 0x280 b4 − b1 (the
  inner torque without, less with, interventions; `can-decoding.md`, *The bus
  byte by byte*) does carry the spark: 2 at every warm idle (the idle's spark
  reserve). Around the 11 clean first knocks at full throttle in aqyecu's
  `49`, `55`, `86`, `87` and `88`, set against their 020 logs by engine speed,
  it went from 0.00 in the 2 s before to **0.4–0.6 of a bit** for 1–4 s after
  and back as the retard was given back. **Pull by pull it does not tell a
  knocked pull from a clean one**: over 86 pulls (30 with a 020 rise) the
  mean of b4 − b1 (clipped 0–5) was 0.40 knocked against 0.42 clean, an AUC
  of 0.60; its level moves between pulls and between ECU images (0.05–0.45
  with no retard) by more than a knock moves it. Interventions (a shift, the
  traction control) put 40 and more on it.
- **And the room is not there**: program space 97.4 % used (`README.md`).

Scratch scripts, not kept; VCDS 020 stays the instrument (aqyecu's
`tools/knockscan.py`).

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
