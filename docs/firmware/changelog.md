# Release notes — the converter firmware

**A release is a flash of the converter in the car.** Each one gets a
section here, newest first. Its date, commit and hex hash come from the
`flashed:` line `tools/flash.py` prints, the same line as the row in
`flashing.md`'s table.

Between flashes, every change to anything that ends up in the hex (`src/`,
`mplab/Makefile`) adds a line under *Next flash*, in the commit that makes
it. When the change also needs `mfd15/tri/S-AQY.TRI` changed, the line says
so. The two must then be flashed and uploaded together.

At a flash, *Next flash* gets the date, the commit and the hash, and a new,
empty *Next flash* section is opened above it.

To check that nothing is missing, run `git log <last flash's commit>.. -- src
mplab/Makefile`. Every commit it lists belongs under *Next flash*.

---

## Next flash — not yet in the car

Since `32a8ff4` (22/11/2026). **Needs the `S-AQY.TRI` of 2/12/2026 uploaded at
the same time** (mfd15 `06bbba3`). The old TRI reads the new 0x601 as
nonsense, and the new TRI reads the old 0x601 as nonsense.

### Torque and Power as a driver reads them (2/12/2026, `25226b7`)

These are the owner's requests, tuned in simulation (`tools/torquesim.py`)
before the firmware changed. `frames.md`, *The rule of 2/12/2026*, explains
the rule.

- **No hard zero while driving.** Lifting off the pedal no longer drops
  Torque and Power to zero:
  - with the pedal at rest, only **engine braking** shows, **below zero**;
  - near idle this fades out, so the idle governor's lift never shows as a
    positive figure;
  - the pedal counts as at rest only after `PEDAL_REST_MS`.
- **A standing car, or the engine cranking, is still a hard zero**, at once,
  whatever the pedal does.
- **Whole Nm and kW, at most four changes a second.** The values are
  filtered (`TORQUE_TAU_UP_MS` rising, `TORQUE_TAU_DOWN_MS` falling) and
  published every `TORQUE_PUBLISH_MS`, with a hysteresis. Before, they were
  tenths, ten times a second.
- **A new sensor, `Pedal`**, 0–100 % of the accelerator's travel. It
  crosses its first 6 % slowly, so the display shows no 0 ↔ 6 jump, and
  follows fast above that.
- **0x601's new layout**:

  | Byte | Value |
  |---|---|
  | 0 | Power, kW + 64 |
  | 1 | Pedal, % |
  | 2–3 | Torque, Nm, signed |
  | 4–7 | Flow and VddConv, unchanged |

  In the TRI file, Torque and Power keep their positions, and Pedal is
  appended as row 60.
- **Engineering changes that come with it:**
  - the drag line's `>> 16` no longer compiles to a sixteen-step loop;
  - the worst-case receive time rose (`timing.md`, *The guard rail*);
  - program memory went from 85.5 % to 93.9 %.

### The previous drive's summary is kept (2/12/2026, `6ac7cff`)

- **The drive record (0x606/0x607) is written only after at least
  `HIST_MIN_IDLE_S` of warm idle with a converged grade.**
- Before, a short drive (on 30/11, the drive home) overwrote the previous
  drive's record with "not known". 0x607 then showed 255 / 0.0 even though a
  good drive had preceded it.

---

## 22/11/2026 — `32a8ff4`

The hex hash is in `flashing.md`.

- **0x605**: each cylinder's share of a standing idle.
- **0x606/0x607**: this drive's and the previous drive's warm idles, kept in
  the EEPROM.
- Board 2's `VDD_NUMERATOR_C`.

## 4/11/2026 — `5ace55a`

- **0x604 layout 2**: `Misfires` and `MisfAvg` in place of `IdleRough` and
  `StartHealth`.

## 24/9/2026 — the tree of `efe8573`

- The first flash with `REFUEL_RISE_L` = 4 and 0x604, the engine-health
  frame.
- Earlier flashes were not recorded.
