# Firmware — ideas for extending the converter

**Ideas, not plans.** What the converter could do next, written down on
22/11/2026 when the owner asked what the engine-health work suggests, so that
none of them has to be thought of again. Each says what it would show, what it
would take and where it stands. One that is built moves out of this file into
the document that describes it; one that is declined stays here, marked, with
the reason, so it is not proposed twice.

The engine's own investigation is `docs/engine-health/`; this file is about
the converter, the display and the board.

---

## Built

- **Each cylinder's share of a standing idle, live** — frame 0x605, built
  22/11/2026. `frames.md`, *0x605*.
- **A summary of every drive's warm idles, kept in the EEPROM** — the
  owner's idea, frames 0x606 (this drive) and 0x607 (the previous one),
  built 22/11/2026: warm idle time, mean `IdleHealth`, misfires a minute,
  the weakest cylinder's mean deviation. `frames.md`, *0x606 and 0x607*.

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
  mixture and the probes (`docs/engine-health/open.md`, S19; H11, settled 1/12, in `refuted.md` C32). It
  needs a sensor boss in the exhaust.
- **A fuel pressure sender, 0–5 V, on the rail.** The rail pressure is
  to be measured once with a gauge (`docs/engine-health/open.md`, *Kept for
  later*, 8u); live,
  it would show whether it moves when the idle stumbles (H7).

Worth doing only if those questions are still open after the timing belt
(`docs/engine-health/plan.md`, Step 1).

## Proposed, firmware only

- **A ring of the last drives' summaries in EEPROM, read out over CAN**
  (*the owner*, 29/11/2026, proposed by Claude; not started). 0x606/0x607
  keep this drive and the one before; the owner photographs the display
  after each drive so that `tools/displaylog.py` can compare drives before
  and after a change on the car (`docs/engine-health/plan.md`, *After a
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

- **Torque and Power as a driver reads them** (*the owner*, 2/12/2026;
  being tuned in simulation, nothing in `src/` yet). Today the driving gate
  (`frames.md`, *The driving gate*) drops to a hard zero the instant the
  pedal reaches rest, tenths go out ten times a second, and the overrun
  clamps at zero. His three asks: no hard zero while driving (in a queue
  the figure flips between zero and a value; on `50` a light foot on the
  pedal's edge flips 0x280 b5 every 220 ms at the median), whole numbers
  at about four a second, and engine braking below zero with the standing
  idle still a hard zero. **The candidate**, `tools/torquesim.py`, every
  number a knob: standing or cranking a hard zero as now; moving with the
  pedal pressed the signed net torque; the pedal at rest (debounced) only
  the negative part, faded out towards idle so the governor's lift never
  shows; a first-order filter; whole Nm and kW published at 4 Hz with a
  hysteresis. The engine braking it shows is the ECU's b7 under the drag
  line (−8 to −13 Nm at 2,000–3,000 rpm with the fuel cut, to about −39
  at the top of a pull's overrun), not a measured braking torque.
  **The decision the owner keeps**: this relaxes a rule `frames.md`
  calls fixed, and it changes 0x601's layout (signed, whole units) and
  `mfd15/tri/S-AQY.TRI` in the same breath, with `test_txframes.c`'s
  offsets, the gate's tests in `test_compute.c` and the twin in
  `tools/replay.py`.
  **The pedal as a sensor of its own** (*the owner*, 2/12/2026): 0x280
  b5 as 0–100 % of its measured travel (35 at rest to the full-throttle
  plateau 218 on this throttle body), whole percent at 10 Hz. Its first
  step off rest is 6 %, so the shown value **crosses 0–6 % slowly**
  (`--pedal-band-s`, 0.6 s) and above it follows at 400 %/s: no 0 ↔ 6
  jump, at most about 0.9 s to 90 % on a full-throttle tip-in (*the
  owner* accepts a second). It needs a byte: 0x601 repacked as Power
  (whole kW, signed, one byte), Pedal, Torque (whole Nm, signed), Flow,
  VddConv. **The simulations, to play in a browser**:
  [a queue, `50`](https://htmlpreview.github.io/?https://github.com/PoJD/canfuel/blob/main/docs/firmware/torquesim/queue.html), [a drive with pulls and engine braking,
  `62`](https://htmlpreview.github.io/?https://github.com/PoJD/canfuel/blob/main/docs/firmware/torquesim/drive.html) — `docs/firmware/torquesim/`, remade by
  `python tools/torquesim.py test/fixtures/50_queue_drive_z1.txt --start 690
  --out docs/firmware/torquesim/queue.html` (and `62` from 1140 s,
  `drive.html`) whenever a knob moves.

## Proposed, needing a new board

- **The crank and cam sensors (G28, G40) read directly.** The way the ECU
  itself detects misfire: every tooth of the crank wheel timed, and the cam
  sensor naming the cylinders, where 0x605 has one engine speed per 180° and
  names them by a convention. It needs an input for an inductive sensor and
  one for a Hall sensor, a capture timer, and a tap on the wiring to the ECU
  that cannot load the signal the engine runs on. A new revision of the
  frozen board; the oscilloscope work on G28 and G40 planned in
  `docs/engine-health/open.md` (*Kept for later*, 6r) would show what such an input has to
  take.
- **K-line, to read VCDS block 014 without VCDS.** Settled that it cannot be
  done over CAN (`refuted.md` B13), which says what the K-line route would
  take. The owner decided on 22/11/2026 to stay with VCDS; kept here in case
  a new board is made for the item above anyway.
