# Release notes — the converter firmware

## Versions

**The firmware is numbered `MAJOR.MINOR`** (*the owner*, 2/12/2026). Each
version has a section here, newest first. **No git tags**: a cloud session
cannot push them, so the mapping lives in the table below and Claude keeps
it.

| Version | Firmware commit | mfd15 TRI commit | In the car |
|---|---|---|---|
| 3.0 | `1790789` | `bb6454c` | not yet |
| 2.1 | `596597a` | `06bbba3` | 18/12/2026 |
| 2.0 | `25226b7` | `06bbba3` | 2/12/2026 |
| 1.2 | `32a8ff4` | `cb390a1` | 22/11/2026 |
| 1.1 | `5ace55a` | — | 4/11/2026 |
| 1.0 | `efe8573` | — | 24/9/2026 |

- **The firmware commit** is the commit whose `src/` and `mplab/Makefile` are
  the version. Later commits that touch only documents or tools leave it the
  same version. `tools/flash.py` reads this table: its `flashed:` line names
  the version whose firmware matches the tree (`version 2.0`), and says
  `+changes` when the tree differs from the newest one.
- **The mfd15 TRI commit** is the `tri/S-AQY.TRI` that goes with the
  version. It is given only from 1.2 on; the TRIs of 1.0 and 1.1 were not
  recorded.
- **MAJOR goes up when the display's TRI file must change with the firmware**
  (a frame's layout, a new field). The two are then flashed and uploaded
  together.
- **MINOR goes up for everything else**: a fix, a constant, a rule that
  leaves every frame's layout as it was.
- **The three flashes before numbering began are 1.0, 1.1 and 1.2**,
  numbered afterwards. By the rule above two of them would have been
  majors; the rule applies from 2.0 on.

**A version is cut when its code is ready to flash.** Its row goes into the
table, its section gets the number, and a new, empty *Next* section opens
above it. A change to `src/` or `mplab/Makefile` after that is a new
version; a cut version's commit never moves.

**Every change to anything that ends up in the hex adds a line under *Next*,
in the commit that makes it.** To check that nothing is missing:
`git log <the newest version's commit>.. -- src mplab/Makefile`.

**3.0 was cut twice, at the owner's word** (18/12/2026): one "not known" on
0x604–0x607 and no EEPROM write in a pull went into it before it had been
flashed, and its row moved from `1ed1c07` / `0c4e18a` to the commits above.
A version that is in the car is never re-cut.

**When a version goes into the car**, its row gets the date, and its section
the hex hash from the `flashed:` line, the same line as the row in
`flashing.md`'s table.

---

## Next — not cut yet

Nothing since 3.0.

---

## 3.0 — cut 18/12/2026 and re-cut the same day, not flashed yet

Changes since 2.1. **Major: the TRI changes with it** — four rows appended
(`PullRetard`, `DrvRetard`, `DrvKnocks`, `PrvKnocks`; mfd15 `0c4e18a`) and
the offset of every row of 0x604 to 0x607 moved by one unit (*One "not
known"*, below). **The two go in together**: the TRI of 2.1 on 3.0 reads
every figure of those frames one high, and the TRI of 3.0 on 2.1 one low,
"not known" as 254. The flash is the usual one, `python tools/flash.py
--power-from-programmer --preserve-eeprom`; the trip record survives it.

### The knock control's retard through a full-throttle pull (18/12/2026)

The owner's request: VCDS block 020's question — did the knock control take
spark back in that pull — on the display, from the bus alone. `frames.md`,
*The knock control's retard through a pull*, explains it.

- **`PullRetard`** (0x605 byte 6, low nibble): the largest retard found in
  the pull now running, or in the last one — **0 is a clean pull, any other
  figure is spark taken back**. In bits of 0x280's torque bytes, about one
  a degree at 4,700–5,900 rpm on the ECU images of 17/12/2026; 14 is "14 or
  more".
- **`DrvRetard`** (the same byte, high nibble): the largest of the drive.
- **`DrvKnocks`** (0x606 byte 6) counts how many times in the drive a
  retard appeared or grew; **`PrvKnocks`** (0x607 byte 6) is the previous
  drive's, from the EEPROM. A floor: two cylinders knocking together are
  one.
- **A pull is the pedal on the floor for a second**; the figures read
  "not known" (−1) until the drive's first pull has been read.
- **The drive record in the EEPROM is ten bytes, not nine.** The record
  2.1 left is not read: **after this flash the previous-drive rows read
  "not known" until the first drive on 3.0 has written its record** (the
  owner's decision: no code for it). The trip record is untouched.
- 0x605's and 0x606/0x607's layout version goes from 1 to 2, 0x604's
  from 2 to 3.
- **No EEPROM write while the pedal is on the floor** (the owner's request,
  18/12/2026). Either record blocks the loop for 40–48 ms and the receive
  FIFO loses about three 0x280 frames behind it; the knock figures take
  neighbouring frames for neighbours, so a write inside a pull could lose a
  knock or make one (simulated on seven drives of aqyecu's corpus: one knock
  more or fewer at a few phases, DrvRetard once two bits high). Both writes
  now wait for the pedal to lift, a few seconds at most; `main.c`,
  `PULL_RUNNING`; `test_the_knock_figures_survive_the_eeprom_writes`.
- Program memory is all but full after it (`optimisation.md` §12); the
  "not known" fills became `memset`s, which paid for this section's code
  and more.

### One "not known" on 0x604 to 0x607 (18/12/2026)

The owner's request: the display had 255 for "not known" on most rows,
+63.5 on the cylinders and 15 on the new nibbles — too many to keep in the
head. **Every figure byte of 0x604 to 0x607 is now sent one up, and 0 is
"not known"**; the TRI takes the unit off again. On the display **−1 is
"not known" on every row that cannot go below zero** (−1.0 on the rows in
tenths, −1.00 s on StartCrank), and the row's lowest figure on the two
signed in earnest — **−64.5 % on the deviations, −51 °C on StartClt**. A
quiet bus is now zero in every byte of every frame. Inside the firmware and
in the EEPROM nothing moved. `frames.md`, *Not known on 0x604 to 0x607*;
`config.h`, `WIRE_BIAS`.

- MisfAvg, DrvMisf and PrvMisf saturate at 24.5 a minute instead of 25.4;
  StartCrank reads 8 ms low, a quarter of its step, and saturates at
  7.17 s instead of 8.1; IdleSec at 254 s instead of 255.

---

## 2.1 — flashed 18/12/2026

The hex hash is in `flashing.md`.

Changes since 2.0. **Minor: the TRI is unchanged**; every byte of 0x605 to
0x607 is where it was, and means what it meant but for how a cylinder is
named.

### IdleHealth from about 5 s of idle, not 30 (18/12/2026)

The owner's request: the first stop of a start showed IdleHealth only after
half a minute. `config.h`, *IDLE_FIRST_STEPS*, explains it.

- **The grade starts as a plain mean**: its first 128 steps are summed,
  the next to 256 go through the filter of half the length, then its own
  filter as before. It reads the idle's level from its first known step,
  where the filter from zero read healthy and was withheld 30 s.
- **IdleHealth and 0x606's DrvHealth samples are known from 128 steps**,
  about 4.8 s of warm idle. Measured over 128 warm stops of aqyecu's
  corpus: the first figure is a median 9 points off the stop's minute (30 s
  ago 5), the same as before from about 40 s.
- `IDLE_CONVERGE_S` is gone; `replay.py --host-build` gains `idle_steps`.

### The cylinders named by the camshaft's mark, at every idling stroke (18/12/2026)

The owner's request: name the cylinders from the bus alone, now that the
fuel-factor images made "the strongest slot is cylinder 2" untrue, and
show them in a queue, not only at a stop. `frames.md`, *0x605*, explains it.

- **Cyl1–Cyl4 are real names.** The ECU sends the two 0x280 frames after
  cylinder 4's change of engine speed late (`can-decoding.md`, *The
  camshaft's mark*); the converter finds that slot and names the four from
  it. `CylNamed` now says the mark holds a name **now**; without one no
  figure is made, so a figure is never sent under a guessed name.
- **A figure at every idling stroke, the car standing or crawling**: the
  pedal at rest and engine speed at or under 1150 rpm, at any road speed.
  The first comes about 2.5 s into an idle and then one about every 2.5 s,
  a running mean that settles over about 20 s. Before, one block per 19 s
  of a settled standing idle.
- **CylBlocks counts figures**, so it climbs about eight times as fast and
  saturates at 254 within a drive.
- **0x606's Weak and WeakCyl** are taken over every warm figure, the
  crawling ones included.
- **IdleHealth and Misfires are unchanged**: a standing idle only.

---

## 2.0 — flashed 2/12/2026

The hex hash is in `flashing.md`.

Changes since 1.2. **Major: needs mfd15's `S-AQY.TRI` of `06bbba3` uploaded
at the same time.** The old TRI
reads the new 0x601 as nonsense, and the new TRI reads the old 0x601 as
nonsense.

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

## 1.2 — flashed 22/11/2026

The hex hash is in `flashing.md`.

- **0x605**: each cylinder's share of a standing idle.
- **0x606/0x607**: this drive's and the previous drive's warm idles, kept in
  the EEPROM.
- Board 2's `VDD_NUMERATOR_C`.

## 1.1 — flashed 4/11/2026

- **0x604 layout 2**: `Misfires` and `MisfAvg` in place of `IdleRough` and
  `StartHealth`.

## 1.0 — flashed 24/9/2026

`efe8573` changed no firmware; its firmware is its parent's.

- The first flash with `REFUEL_RISE_L` = 4 and 0x604, the engine-health
  frame.
- Earlier flashes were not recorded.
