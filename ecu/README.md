# ecu — the car's engine ECU, not the canfuel firmware

**Nothing here touches the converter.** This folder is about the car's own
engine control unit: Bosch Motronic M5.9.2, VW `06A 906 018 EJ`, hardware
`0 261 206 327`, software `1037352075`, an AM29F200 flash of 256 KB. It
exists for one change, **Stage Z** (`docs/engine-health/roi-plan.md`,
*Stage Z — the symptom without the cause*): the idle's ignition taken later
so that the idle governor holds 780 rpm on more air.

**No image ever enters the repository** — not the original, not the remap,
not a Stage Z image (VW/Bosch software; the repository is public).
`.gitignore` refuses `*.bin` here. The original and the 2018 remap are in
the owner's private artifact *Beetle AQY ECU flashes*; the Stage Z images
are in the private artifact *Beetle AQY Stage Z flash*. Each carries its
SHA-256; every image is checked against it before use.

| file | what |
| --- | --- |
| `m59img.py` | reads an image: ident, checksums, every table, one table, a comparison; builds Stage Z and the shaped images and verifies them |
| `flash_m59.py` | drives NefMoto's `ecuflash.exe` on the laptop: `check`, `read`, `write`, each guarded and logged |
| `m96dis.py` | a small MCS-96 disassembler: a listing of any range of an image, or every instruction that names an address (`--xref`); reads only |
| `test_m59img.py`, `test_flash_m59.py`, `test_m96dis.py` | the tests, on a synthetic image, a fake `ecuflash` and hand-built instruction bytes (CI runs them) |

## The tables — read off the image, no definition behind them

There is no public map definition for the 2.0 8v on M5.9.2 (NefMoto's
thread on the 06A906018AB, 2024). Every table in this image is its axes —
a type byte, a count, the increments — then its data, so the tables walk
out of the image by their own structure (`m59img.py tables`). What a table
*is* is inferred from its shape and from VCDS readings, and marked so.

- **How an axis is stored** (*measured*, 14/12; until then every axis
  here was read as the running sum of its bytes, which names each row one
  place and a constant off): the bytes after the count are steps, and
  **the last one only fills the sum up towards 256** — the first point is
  256 less the sum of them all, each next point one step on. Three
  readings that do not lean on each other:
  - **`70`** (`stagez-8-idle.bin`: every row of both tables lowered 8
    steps, 6°, but the first two). 003's advance at a closed throttle,
    against the original's at the same engine speed: **0.0° at 760 rpm,
    −1.2° at 800, −6° over 1,000–1,300** (748, 599 and about 30 samples;
    the original 3,800 and 2,100). The first two rows are 600 and 760
    rpm, the third 960: the idle sits just above the second. Read as
    running sums they were 160 and 360 rpm, and the warm idle would have
    moved by the whole 6°.
  - **The idle speed against the coolant** (every log with 001 and 003,
    a closed throttle): 805 rpm at 40–50 °C, 806, 798, 795 at 70–80 °C,
    781 warm. The curve at `0x0A283` gives 805, 798, 792, 786 and 780
    read this way, 864 to 814 and 801 as running sums.
  - **The figures it gives are a calibrator's**: the idle speed curve's
    points fall on −30, 0, 20 and 85 °C (0.75 °C a unit, −48), the three
    ignition maps share 1,000 … 6,200 and 6,520 rpm where the sums gave
    280, 680, 1,080 … and a last row at 9,520.
  The full-throttle fit that gave 40 rpm a unit and 0.75° a step (the
  owner's artifact *Beetle AQY remap diff*) does not tell the two
  readings apart (the same error either way), so both scales stand; that
  artifact's row and column figures are the running sums, one place off.
- **The idle speed target**: four identical curves from `0x0A283`, on axis
  type 155 (the coolant: −30 / 0 / 20 / 85 °C), 117 / 95 / 82 / 78 —
  1,170 rpm at −30 °C, 950 at 0 °C, 820 at 20 °C and **780 warm**, at
  10 rpm a unit; the idle read in the logs follows it (above). Not
  changed.
- **The idle's ignition, `0x0B850`** (data at `0x0B85F`, 7 × 4): rows on
  the rpm axis (type 164, 40 rpm a unit) at 600 / 760 / 960 / 1,280 /
  1,800 / 3,000 / 4,000 rpm, columns on load (type 166) at 22 / 30 / 36 /
  44. 39 up to 1,280 rpm, more above (43–58: 7 to 18° at 1,800–4,000
  rpm). 39 is 4.25° BTDC on the scale fitted to VCDS 003 (0.75° a step,
  −25°), and 003 reads a median 3.8° at the warm stop. **This is the
  table the warm standing idle runs on** (`70`, above: the step in the
  advance falls at 760 rpm, this table's second row; the other's is at
  720 and would have given −1.1 to −1.4° at 760–780 rpm), **and the
  closed throttle above it**: the original's advance there holds 4.5° to
  1,400 rpm and climbs to 6–9° by 1,500–1,700, this table's shape. Its
  rows reach 4,000 rpm at a low load — the closed throttle from the idle
  up through the overrun.
- **Its twin, `0x0B87B`** (data at `0x0B88A`, 7 × 4): rows at 600 / 720 /
  960 / 1,280 / 1,360 / 1,520 / 1,600 rpm, columns at load 40 / 58 / 74 /
  90. 39 up to 1,280 rpm, less above — at the lowest load down to 24 and
  21 (−7 and −9.25°) at 1,520 and 1,600 rpm. **When it runs is not
  known**: not at the warm standing idle, not with the A/C on at it
  (`docs/engine-health/open.md` S1, *`75`, the idle at 860 rpm, read*:
  the A/C took 2–3° off on `steep.bin` and on `idle860-z10.bin` alike,
  where `0x0B87B` stood 7.5° apart) and not at a closed throttle over
  1,300–1,700 rpm (above). Its axes are an engine near the idle's
  speed on about twice the idle's charge, with the spark taken away
  hard once the speed passes 1,300 rpm — the run-up after a start, a
  cold fast idle or the idle under a load would each look like that
  (*reasoned*); on the original the two tables hold the same 39 wherever
  the recordings reach, so none of them tells. Stage Z changes both;
  an image that changed one alone would say (`docs/engine-health/roi-plan.md`,
  *Stage Z*). **Where the code chooses between them** (an independent
  review's disassembly, 14/12/2026; the bytes checked in the original
  image): a pointer list at `0x899C` holds `0xB850` then `0xB87B`
  (`50 B8 7B B8`), reached as `0x855A` + `0x0442` / `0x0444`. At
  `0x21042` the code reads `32 FF 11`, a jump on bit 2 of register
  `0xFF` (Intel MCS-96 `JBC`): with the bit set it loads `#0x0442`
  (`0x0B850`), with it clear it jumps to `0x21056` and loads `#0x0444`
  (`0x0B87B`). What sets that bit is *not known*; the review traced it
  to a state byte at `0xD409` and did not name it.
- **The per-cylinder fuel factor** (an independent review found it,
  14/12/2026; the code read again here in the original, every byte
  below checked): `0x1F0B1`–`0x1F0CF` loads the mask byte at **`0x06D8C`
  (`05`)** (`LDB FC, 008C[R24]`, R24 = `0x6D00` from `0x0033F`), shifts
  it and for i = 3 … 0 stores at `0x048A`+i either the factor or `0x80`
  (1.0) by bit i. **Bit i is the i-th cylinder in firing order** (1, 3,
  4, 2): the output selectors at `0x007D6` (`01 04 08 02`) and the
  injector test's codes E1–E4 at `0x00654` give the same order. So the
  original's `05` gives the factor to **cylinders 1 and 4**, the
  ends. The factor comes from the map **`0x092CC`** (rpm axis 800 /
  1,000 / 1,480 / 2,000 / 3,000 / 4,000, eight load columns 36–130 on
  axis type 166, data at `0x092DE`; 128 = 1.0: 130 / 129 at 800 rpm,
  up to 133 at 1,480–2,000) times a coolant curve `0x092C0`, all 128.
  At `0xEA6C` (and `0xE97E`, `0xEBBE`) each cylinder's value is
  multiplied by its factor unless it is `0x80`. **The map is held
  beyond its last row and column** — 132 (3.1 %) at 4,000 rpm and
  load 110–130 — so the mask reaches full load as well, if the path
  runs there (the audit's A011.3; `docs/engine-health/plan.md`, *The
  spark at the top*, *Cylinder 1 at full load*). **It runs only** with
  bit 6 of register `0x7B` set and bit 2 of `0x88` clear (`0x1F08A`);
  what they are is *not known*, so whether it runs at the warm idle is
  not known either. `fuel3` (`m59img.py`, `--recipe fuel3`) is the
  mask `02` and the 800 and 1,000 rpm rows at 148
  (`docs/engine-health/plan.md`, *`fuel3`*).
- **The processor** is of the Intel MCS-96 (80C196) family: the
  instructions, their lengths, the jumps and the register names NefMoto
  uses (`RWF4`, below) are that family's (the same review, checked on
  the bytes above). The exact part is *not known*.
- **The checksum**: a 16-bit byte sum, big-endian at `0xBF00`, over
  `0x200`–`0xBEFF` less `0x400`–`0x4FF`, `0x1B00`–`0x1BFF` and
  `0x1F00`–`0x201F`, plus `0xC000`–`0x3BFFF` — NefMoto's
  `FirstWakeFlash.cs` (`M38M59ByteSum`). It reproduces this image's stored
  `0xA808` with the hole ending at `0x2020` and not at `0x2000`. The hole's
  end is not guessed: NefMoto finds it in the ECU's own code (`M38M59HoleEnd`:
  a compare with `#0x1F00`, then `ADD RWF4,#0x120`), at `0x2F261`/`0x2F269`
  in this image — the ECU's own checksum routine, most likely.
- **What ECUFlasher sends** (`PrepareImage`): `0x000`–`0x1FF` and
  `0x400`–`0x4FF` filled with `0xFF`, then the `0xBF00` word rewritten from
  that sum — always, unasked. **For the original and both Stage Z images
  the prepared image equals the file byte for byte** (`m59img.py info`,
  *NefMoto*; `verify` refuses an image for which it would not).
- **The 2018 remap balanced its change** in the erased block
  `0xBD00`–`0xBE00` (257 bytes of `0xFF` written lower), keeping the
  16-bit sum of every byte: its sum differs from the original's by exactly
  −65,536. Stage Z does the same in the same block, so every sum over any
  range holding both stays as it was.

## Stage Z — what `m59img.py stagez` does

1. Refuses anything but the original (SHA-256).
2. Lowers **every cell** of `0x0B850` up to 1,280 rpm (its first four
   rows) and of `0x0B87B` up to 1,520 rpm (its first six) by `--steps`
   (0.75° each): the shape kept, so the spark above the target never
   exceeds the spark at it.
3. Takes `65,536 − removed` out of the `0xFF` block, keeping the sum.
4. Runs `verify`: same size and ident, the whole-image and the
   `0x0000`–`0xBFFF` sums unchanged, `0xBF00` matching and unchanged, no
   byte changed outside the two tables and the block, no NefMoto marker,
   NefMoto's preparation leaving it unchanged, and the file equal to a
   fresh Stage Z at the same steps. A failing image is not written, and
   `flash_m59.py` will not send it.

The idle target stays 780. **Why more air follows** (*reasoned*): the
cell is the spark's base at idle, 4.25° before top dead centre — already
far later than the spark that would give the most torque, on purpose, so
that the ECU can catch a dip by advancing the spark within one firing
while the air would take a fraction of a second. Stage Z sets the base
later still (4 steps: 1.25° BTDC; 8 steps: 1.75° after TDC), so each
charge gives less torque; the engine would slow, and the idle governor
opens the throttle until 780 rpm holds again — on more air, with the fuel
following at λ = 1. **Read on VCDS 003 at the warm stop**: the advance
lower by about steps × 0.75°, the air mass higher; 055's idle learning
higher. Neither moving means the other table, or none of them, runs the
idle. **Read 12/12 at 4 steps** (`67`; `docs/engine-health/idle-log.md`):
the advance 3.5 → 0.4°, as reckoned; the charge about 4 % higher (the
air 3.07 → 3.18 g/s and the fuel 1.10 → 1.14 l/h, each 3.8 %; 055's
learnt air −1.04 → −0.98 g/s), b7 2 % lower — at 4° before top dead
centre three degrees cost few per cent of a charge's work, so the
charge grows by little (*reasoned*); 8 steps later, fitted to it, 7–11
% (`docs/engine-health/open.md` S1, *What Stage Z 4 changed,
measured*).

**What else it touches**: rows are interpolated, so above the last row
lowered the change fades out towards the next row — `0x0B850` from
1,280 to 1,800 rpm, `0x0B87B` from 1,520 to 1,600 — and **above 1,800
rpm nothing is changed**: the overrun keeps the original's spark. **The
owner wanted the change only up to about 1,500 rpm**, the cold idle's
range (11/12): at a closed throttle 1,500 rpm keeps 58 % of the steps
and 1,800 none, so the images as built nearly are that (until 14/12
this said the change reached 3,000 rpm and beyond, on the axes as they
were read then). The cold idle's own late spark (003 −5 to −12° at
880–920 rpm in the seconds after a start at 22–27 °C, the original and
Stage Z alike) is not these tables' 39: something else takes it there. The 8-step image of 11/12 (every
row) is the one written as `ecu3c` on 13/12, after the idle-only one
had missed the idle (*Which rows the idle runs on*, below).

## The opposite direction — `stagez --advance`

**Asked by the owner** (12/12, after `67`): the same 40 cells **raised**
by `--steps` instead, the idle's base spark earlier — 4 steps: 4.25° →
7.25° BTDC. `m59img.py stagez ORIG OUT --steps 4 --advance` and `verify
... --steps 4 --advance`; `flash_m59.py write ... --steps 4 --advance`
refuses a lowered image and the other way round. **The sum**: the cells
add 160, so the `0xFF` block gives exactly 160 back (one byte, `0x0BD00`
`0xFF` → `0x5F`) rather than 65,536 less a removal. **The shape**: in
`0x0B87B` the row above the last one raised still carries less spark
(1,600 rpm: 21/35/34/33 against the 1,520-rpm row's 28/40/39/38 at 4
steps); in `0x0B850` the 1,280-rpm row meets the 1,800-rpm row's first
cell, 43, so that column is flat between them.

**The series was planned on 12/12 as idle rows only** (`--idle-only`,
both tools): the first two rows of each table stay the original's — a
decision, `67` having cranked 1,120 ms against 672 on `66`, taken on
the axes as they were read then (120/160 and 360 rpm, "the cranking
rows"); they are 600 and 720/760 rpm, the warm idle's own — so 24 cells
change, not 40. Built and in the private
artifact: 8 steps lowered (−1.75°, after top dead centre), 4 and 8
raised (7.25° and 10.25° BTDC). **Only the first was written** (`ecu3`,
13/12): it missed the warm idle (below), and the night went on with
every-row images — `stagez-8.bin` (`ecu3c`), `advance-8.bin` (+8,
`ecu5c`) and `stagez-10.bin` (−10, `ecu6`; the one kept, *the owner*,
14/12), the last two built at the
car with `stagez ... --steps 8 --advance` and `--steps 10`, `verify`
passing (their SHA-256 in the laptop's commit of 14/12, `b2cd18e`);
they are not in the private artifact.

**Why it is safe to drive** (*reasoned*; no datasheet settles it): the
change fades out above the last row raised exactly as Stage Z's did —
gone by 1,800 rpm in `0x0B850` and by 1,600 in `0x0B87B`. Neither
table's load axis reaches a wide-open throttle (44 and 90 at most,
where the main map's runs to 180), and at a full-throttle pull 003 read
15.0° at 2,040 rpm and 15.8° at 2,480 (`67`), where `0x0B850` holds
10.25° at most — the spark at full load is not these tables'. The knock control (022/023,
`docs/engine-health/vcds.md`) stays the backstop, and the drive's pulls
are where it would show. **What it touches besides the idle** is the
mirror of Stage Z's: a closed throttle up to 1,800 rpm a little earlier
spark.

## Shaped images — `m59img.py shaped`

**Asked by the owner** (14/12): `ecu7` and `ecu8`
(`docs/engine-health/plan.md`, Part 2, *`ecu8` — why*, which has
every cell and why). Stage Z moves every cell by the same steps; a
shaped image sets **rows of `0x0B850` to given values** and, if asked,
**the four idle-speed curves** (`0x0A283`, `0x0A28D`, `0x0A297`,
`0x0A2A1`, data six bytes on), on the original or on a Stage Z base.
The recipes live in `m59img.RECIPES` — `steep`, `idle860-steep`,
`idle860-z10` — and nothing else is built:

```
python m59img.py shaped original.bin steep.bin --recipe steep
python m59img.py verify original.bin steep.bin --recipe steep
python flash_m59.py write steep.bin --orig original.bin --out DIR --recipe steep
```

`shaped` refuses a source that is not the original and a cell whose
original value is not the one the recipe expects; the balance is one
pass over `0x0BD00`–`0x0BE00` for the whole change, a Stage Z base
included. `verify --recipe` runs every check `verify` runs for Stage Z,
with the recipe's cells as the only ones allowed to differ and a fresh
build of the same recipe as the reference. Built 14/12; the images
and their SHA-256 are in the private artifact *Beetle AQY Stage Z
flash*.

## Which rows the idle runs on — read 13/12, settled 14/12

**Measured** (`70`, `stagez-8-idle.bin`; VCDS 003 at the warm stop,
`test/fixtures/vcds/`): with the first two rows of each table kept and
every row from the third up lowered 8 steps, the warm idle's advance
read 2.8–3.0° and its air 3.06–3.07 g/s — the original's (3.0–3.8°,
3.06–3.12 g/s), not the −2.7° (6° below it) the image was built for. The same 8
steps in every row (`71`) and 8 earlier and 10 later in every row
(`72`, `73`) moved the warm idle's advance as reckoned: −2.8°, +9.8°,
−4.4° (`docs/engine-health/open.md` S1, *The spark series read*). **So
the warm idle runs on the rows `--idle-only` keeps**, and an image
meant for the idle changes every row (decision, 13/12; `m59img.py`
says so when `--idle-only` is given).

**Why** (14/12, *The tables*, *How an axis is stored*): the rows kept
are 600 and 760 rpm (720 in `0x0B87B`) and the first one lowered is 960
— the idle's 780 rpm lies a tenth of the way from the second row to the
third. The laptop's reading of 13/12 (the labels some 380–400 rpm
under the engine's speed, "360" at the target) was this, seen from the
side of the data; at a closed throttle over 1,000–1,300 rpm the series
reads as built on `70` and `71` (−6°), `72` (+6°) and `73` (−5 to −7°,
three or four samples a step of engine speed); what stood against it,
Stage Z 4 reading above the original there (`67`: 1.5 to 8° against
4.5, as few samples, the blips' own spark among them), is left as it
is — nothing rests on it. **What `70` was, then**: the original's spark at
and under 760 rpm and 6° less from 960 up — **the idle's spark made
steeper against engine speed above its target, its level left alone**
(0.03° a rpm added there; `captures.csv` reads the spark's gain 30 %
up, −0.28° a rpm against −0.21 to −0.22). What that did to the idle is
in `docs/engine-health/open.md` S1, *`70` read as what it was*.

**The start** (14/12, *measured*): 003's advance while the starter
turns (120–240 rpm) read 5.3, 6.8 and 5.3° on Stage Z 4, Stage Z 4 and
the idle-only image (coolant 25, 4.5 and 22 °C) and 1.5 and 0.0° on 8
later and 8 earlier (77 and 86 °C) — following the coolant, not the
image: **the cranking spark is not these tables'**. And the crank to
the first firing that made the decision of 12/12 (`67` 1,120 ms, `69`
1,440) is inside the original's own cold starts — 1,152 to 1,376 ms on
four of them at 13–20 °C (`27`, `30`, `31`, `40`), 672–896 on the
rest; `69` started at 4.5 °C, the coldest start recorded. The three
warm starts straight after a write read 800–928 ms, 8 earlier among
them, against the original's 640–736 warm: after a write, whichever
way the spark went. **A longer crank from a later idle spark is not
shown.**

## The lambda controller — read 16/12/2026

Found by the independent audit's A006.2 and **read again here, every
address below, in `m96dis.py`'s listing of the original** (the review's
own interpreter was not used for it; `docs/engine-health/audit-responses.md`,
A006.2). *Read* means the instructions say it; *not known* means they
do not.

**The memory window is a decision**, not a datasheet fact: file offsets
below `0xC000` are the same logical address; code at or above `0xC000`
runs at `0xC000` + (offset mod `0x4000`), and a relative jump or call is
resolved on the 16-bit logical address (`m96dis.py`'s docstring). Every
routine below resolves consistently under it.

- **What VCDS shows** (selector table at `0x81B6`, four bytes a group,
  handlers at `0x087E` + 2 × (selector − 1), the word read in the
  common window — `ADD F4,#087E` at `0x2CDD6`; selector `0x16` reads
  `0xD901` at `0x08A8`, the bank's `0x2D901`; corrected 16/12 after
  A007.5, it read `0x2087E`): **033.1 and 001.3**
  through `0x2D901` the high byte of the controller `C802` (`C803`;
  unity `0x8000`, 0.78125 % a count); **033.2 and 031.1** through
  `0x2D9AD` the front probe `C816` less 38 (5 mV a count); **036.1,
  031.2, 037.2** the rear probe `C817`; **037.3** `C86D`, one of the rear
  loop's timing terms; **032.1** `C829` (centred), **032.2** `C825`;
  **006.4** `C00D`; **004.4, 006.3** `9A` (the intake air, G42);
  **001.2** `9B` (the coolant, 0.75 × `9B` − 48 °C). The load field of
  **002.2, 005.2, 006.2, 010.2, 014.2, 022.2, 023.2, 028.2, 037.1** is one
  handler, `0x2D88E`: **floor(256 × `A6` / D)**, D = floor(`CA92` / 100)
  — the gain maps' load axis `A6` scaled by a dynamic D, never `A6`
  itself. A handler for raw `A6` exists (`0x2D8B7`); no group 001–146
  selects it.
- **The update** (`0x4C49`–`0x4D37`): the probe byte `C816` against
  `0x71A9` (**125**, 435 mV on 033.2's scale) at `0x4C71` — a switching
  threshold, not a lambda; after a crossing the mask `C81B` (reloaded
  from `D337`) holds the old side. `D337` is the curve `0xA7FD` on
  engine speed (55 at 720 rpm, 25 at 2,200: about 53 at the idle). The
  asymmetry `C81A` = `D336` + `D339` + `C874` + `C88C`, each about 128,
  saturating (`0x4CA1`–`0x4CF1`); above 128 the high side waits that many
  updates (`C819`), below it the low side.
- **The step** (`0x4D38`–`0x4DC1`): while waiting it holds; on an
  accepted crossing it moves `C802` by 16 × `C81D` (**the jump**), else
  by `C81C` (**the ramp**); the high side subtracts, the low side adds;
  limited by `CEC0` (low) and `C808` (high, `0x71AA`, 160, as the high
  byte on the ordinary path). **The update's period is not known.**
- **The hold after a crossing, read instruction by instruction**
  (16/12 night; `0x4C4C`–`0x4C67`): while `C81B` is not zero it is
  counted down one an update, **the probe is not read**, the side is
  the old one (`FC` bit 5 copied to `F4` bit 2) and the crossing flag
  (`F4` bit 1) is cleared — no crossing is accepted for `D337` updates
  after one (reloaded at `0x4C97`; about 53 at the idle, 25 at 2,200
  rpm). The step routine then ramps through the hold.
- **The cycle at the idle** (*reasoned* from the above and the three
  logs of 001 alone, `docs/engine-health/open.md` S1, *What sets the
  cycle*; the update's period is inferred, not read): the ramp at the
  idle is 10 counts of `C802` an update (0.0305 %) and measures about
  2.6 %/s, so **an update is about every 10–12 ms and the hold about
  0.55–0.65 s**. With the gas reaching the probe a time *Td* after the
  injection, a crossing is accepted *Td* after the command passes the
  middle, or when the hold ends, whichever is later. **Jump over ramp
  is 54 updates at the idle (16 × 34 / 10), the hold's own length**:
  the jump takes the command back to about the middle and the ramp
  runs on from there. If *Td* is under the hold the half cycle is the
  hold and the peak (jump + ramp × hold) / 2; if over, **the peak is
  ramp × *Td*, whatever the jump, and the half cycle 2 *Td* − jump /
  ramp**. The logs read a mean half cycle of 0.68–0.76 s, uneven from
  one to the next: the second case, *Td* about 0.6 s. **So the ramp
  sets the swing's height and the jump over the ramp its period**; a
  period shorter than 2 *Td* is not to be had from any map, and the
  hold's curve `0xA7FD` is not what limits it.
- **The gains** (`0x13BF3`–`0x13D0B`): the ramp from slot `0x02D8`
  (map **`0xA57F`**: engine speed 800 / 1,400 … rpm, load `A6` 30 / 35 /
  46 …, data at `0xA593`, first row 11 11 18 18 …), the jump from slot
  `0x02DA` (map **`0xA5D3`**, 840 rpm first, data at `0xA5E7`, first row
  35 35 51 …, 51 everywhere else); each × `0x80` (`0x71B5`, `0xC0`, when
  bit 0 of the caller's `F8` is set) and doubled, so **2 × floor(raw /
  2)**: 11 and 10 act alike, 9 and 8 alike. Then the ramp × the curves
  of slots `0x02E6` (**`0xA821`**, on the coolant `9B`: 32 to `9B` 104,
  64 from 157, about 70 °C) and `0x02E8` (**`0xA82F`**, on `CF70`'s high
  byte: 64 from 115, i.e. from 0.90; 83 at 0.40), the jump × `0xA82F`
  alone. At a warm idle `0xA821` reads 64 (001.2 shows the coolant);
  **`0xA82F` reads 64 only if `CF70` stays at 0.90 or above, which is
  assumed, not read**: `CF70`'s high byte has a handler (`0x2D924`,
  selector `0x19`) that no group 001–255 selects, and 032.2 is `C825`,
  another term (A007.5). States in `C911` bypass
  the maps for fixed gains (`0x71B3` 28, `0x71B4` 84); `D160` bit 3
  scales by `D15F`. What sets either at the idle is *not known*.
- **The bias** (`0x12BFE`–`0x12C3E`): `D336` = the map of slot `0x02DC`
  (**`0xA627`**, or **`0xA70B`** at pointer offset `0x12`; the two are
  byte for byte the same; first row 123 123 123 129 …) **plus `C539`
  (0–16)**; `D3D8` bit 3 bypasses the map. Only a zeroing write to
  `C539` is found (`0x0D751`): what fills it is *not known*, so 123 is
  a floor of `D336`. `D339` is `0xA807` on the coolant (178 cold, 128
  from `9B` 144, 60 °C).
- **The rear loop** writes `C874` (`0x0D86E`, `0x1B522`), which enters
  `C81A` at `0x4CBF`: the rear probe moves the front's asymmetry. Its
  activity at a warm idle is *not known*.
- **The output**: `C806` = `C802` × `C824` (032.2's multiplicative
  cell) × `CF70`, each doubled and saturating (`0x29636`–`0x29653`).
  The call for a second bank at `0x2962B` is skipped always (`CMPB
  00,#00; JE`): one bank. From `C806` to the injection time
  (`0xE97E`, `0xEA6C`, `0xEBBE`, with the per-cylinder factor
  `0x048A`+i) is the review's static trace, not read again here.
- **The 2018 remap** changes none of `0xA57F`–`0xA83C`.

### The load field — D rebuilt, read 16/12/2026

The load field's D, read in `m96dis.py`'s listing of `fuel134-adv8.bin`
(its maps here are the original's; the image differs from the original
at `0x092DE` on, not in what follows). `CA92` at `0x1E3C3`–`0x1E446`:
the slots `0x0068` and `0x006A` through the table at `0x855A` +
`C5DD` — **`0x8D26` and `0x8D7A`, byte for byte the same**, so the
blend by `D367` changes nothing; rows the engine speed (type 164, first
point 1,040 rpm), columns `B9` (type 185, first point 92; 003.3 shows
`B9` as 0.434° a count, about 4 at a warm idle); **155 at the corner**,
156 at the next column. The high byte × 100 (`MULUB F0,F1,#64`), then
× `C00F` / 128 and × `D0D5` / 128, each floored and saturating, then ×
the curve of slot `0x0070` (`0x8DEE`, **flat at 128**) unless `D0C5`
bit 0; stored as `CA92`. **`C00F`** is `C00D` (the high byte of `C00C`,
stored at `0x1E586`) clamped at `0x1E5B5`–`0x1E5D1`; **`D0D5`** is the
curve of slot `0x007A` (`0x9298`, on `9A`: 138 / 133 / 128 / 122 / 117
at 37 / 64 / 94 / 137 / 171) at `0x1E640`. The display: 006.2 the
handler `0x2D88E` (format 2, scale 195: 0.39 % a count, 255 when `A6`
≥ D); 006.3 `0x2D851` (format 5, `9A` / 2 + 68); 006.4 `0x2D91D`
(format 20, scale 100: 100 × (`C00D` − 128) / 128 %). **`C5DD` is
taken as 0** — *a decision*: no write to it was found, and offset
`0x12` would point the blend at `0x9298`, a curve. **What `loop1`
confirmed** (`tools/loadaxis.py`, its docstring): the interpolation
floors, and with `C00D` as 006.4 shows it the log is read with 5 of
2,728 samples refused; nothing else tried reads it. **What writes `C00C`:
the next section.**

### The altitude factor, the throttle model and the cap — read 16/12/2026

*The session the owner asked for* (`docs/engine-health/open.md`, H23,
*The low state is the load's cap*). Every address below is read in
`m96dis.py`'s listing of the original; the 2018 remap changes none of
these tables or constants.

- **The load itself** (`0x0DF10`–`0x0DFC6`): the air mass meter's load
  `CD70` through a first-order filter (`CA96`, gains `D0C9` / `D0CA`),
  then **`CMP FA,CA92` / `LD FA,CA92` at `0x0DF85`: the load is cut off
  at `CA92`**, stored as `CA90` and, divided by 100, as `A6`. So `CA92`
  is not only the display's divisor (*The load field*, above): **it is
  the cap on the load every map reads**, and a load field at its top
  code, 255 (99.5 %), is the load standing on it. The cut value is also
  what the filter keeps (`ST FA,CA96` at `0x0DF91`, after the cut), so
  a load that has touched the cap stays marked by it for a while.
- **003's air is that same load** (the audit's A008.4, read 16/12
  evening): at `0x186A6`–`0x186BD` `CA90` × `CA8C`, shifted and
  divided, is stored as register `4E`, and selector `0x05` — 003.2 and
  002.4 — reads `4E` (`0x2E1B2`, × 25 / 2). **So VCDS's mass air flow
  is the load after the cap times the engine speed**: on the cap it
  shows the cap's air, not the meter's, and `A6` rebuilt from it is
  the ECU's own `A6` to the display's rounding (`loadaxis.py --air`:
  intercept about 0, r 0.92), not a second measurement. A log cannot
  say how much air the cap took away.
- **The throttle model** (`0x185F7`–`0x1869C`): the maps of slots
  `0x0076` and `0x0078` (**`0x8E08` and `0x9050`**, byte for byte the
  same; rows the engine speed, 760 … 6,400 rpm, columns the throttle
  `B9`, 7 … 185: 3° to 80°) × `D0D5` / 128 × `C00C` / 32768, × 100,
  stored as `CA98` — the load the throttle angle predicts at this air
  and altitude; `CA9A` is `CA98` through a filter of its own
  (`0x0DEB6`–`0x0DF0F`). **The routine stores three more bytes** (the
  audit's A008.4, read 16/12 evening; `0x18681`–`0x18691`): **`D0D2`,
  the maps' own value before the air's term and the factor**, `D0D3`,
  the scaled value's high byte, and `D0D6`, `D0D2`'s change since the
  pass before — or `A6` itself in the two bytes' place under
  conditions on `C0F4` bit 6 and `C0EC` bits 0 and 2 (`0x18663`–
  `0x1867E`; not read further). **Their readers, outside the routine**
  (`--xref D0D2 D0D3 D0D6`): `D0D2` at `0x0E35F`, `0x1667C`, `0x1669F`,
  `0x1C8FC`, `0x1CB83`, `0x1CB91`, `0x1E64C`, `0x1F7A1`, `0x2A080`;
  `D0D6` at `0x194B0`, `0x21A09`, `0x2904D`; `D0D3` at `0x29031`. **One
  path is traced**: `0x1669F`–`0x166AE` takes `D0D2`'s change against
  its own copy (`D3BA`), `0x16796` stores a term from it as `CFEC`,
  `0x0E340`–`0x0E351` adds `CFEC` into `CFDC`, and `0x0E49D` adds
  `CFDC` into the injection time on its way to `0404` (002.3's field,
  handler `0x2D8DB`) — a fuel term on the change of the load the
  throttle predicts, a transient's by its shape (*reasoned*); its
  enabling conditions and its size are *not read*. The other readers
  are *not read*. **`D0D2` does not carry the altitude factor**: the
  factor never moved this path, and a change to the maps' cells
  would. At full throttle the cap's map `0x8D26` stands
  1.27–1.32 times the model's (185 against 140 at 4,000 rpm; 1.14 at
  2,000): the cap is the model with about 30 % of headroom, both moving
  with the same factor.
- **The adaptation** (`0x1E49D`–`0x1E586`): with the switch `0x6D80` at
  0, as here (otherwise `C00C` is copied from `C010`, a pressure
  sensor's path this car does not have), and **inside a throttle
  window** — `B9` above the curve of slot `0x0058` (`0x8C98`) and below
  that of slot `0x0056` (`0x8C80`), both on engine speed: nothing below
  about 1,870 rpm, **25° to 50° at 2,120 rpm, 25° to 80° from 2,600 to
  4,000 rpm**, nothing from 4,520; full throttle (88–90°) is outside it
  — `C00C` moves by a step proportional to **`CA90` − `CA9A`**, the load
  less the model: down when the meter's load is under the model, up
  when over (`0x1E574`, `0x1E57F`). Further conditions (`C0EC`, `C0F4`,
  `D2BE`, a threshold on `CA69` from the curve of slot `0x005A` on the
  coolant) are *not read*. **So `C00C` settles where model × factor
  equals the measured load inside the window**: it is the ratio of the
  two there, whatever its cause, not a pressure.
- **Its limits and its reset**: `C00F`, the copy the cap uses, is
  clamped to 64–154 (`0x6D7B`, `0x6D7A`); a fault is raised outside
  58–154 (`0x6D79`, `0x6D78`). **The reset value is `0x7300`**
  (`0x6D7E`, stored at `0x0C2D8`): `C00D` 115, 0.898, −10.2 % on 006.4.
  A second writer (`0x1ABEF`) adds the curve of slot `0x0054` on `D233`
  every hundred passes while `D233` is above 4 (`0x6D7C`); what `D233`
  is (it is copied from `D279`) is *not known*.
- **Who else reads it — every reference traced, 16/12** (`--xref C00C
  C00D C00E C00F`: 29 instructions; the cap, the model, 006.4's handler
  and the writers' own reads apart, these). `C00D` is axis type 240's
  input where a curve is "on the factor"; 90 / 102 / 115 / 128 are 0.70 /
  0.80 / 0.90 / 1.00, a curve's ends held.
  - **The idle air — the one path into a warm idle.** `0x1D935`: the
    curve of slot `0x0292` (`0xA41D`: 114 / 119 / 123 / 128) → `D331`;
    at `0x20D08` the pre-control's sum (`CEB4` + `CEB6` + `CEBE`) ×
    `D331` / 128, plus `CEB8` and `CEBC`, is `CEBA`. `0x1D68B`: the
    curve of slot `0x024A` (`0xA267`: **186 / 161 / 143 / 128** — 128 /
    `C00D`, the air's density) × that of slot `0x024C` (`0xA271`, on the
    intake air `9A`: 113 … 144) → `D30C`; at `0x0534C` **(`CEBA` ± 2 ×
    the adaptation `C4CE`, 055.3, ± 2 × the regulator `CEA8`, 055.2) ×
    `D30C` / 128**, less `D30D`, is `CE8E`, and with `CF58` the demand
    `CE90` the actuator's characteristic turns into its two outputs
    (`CE8A`, `CE8C`). With bit 2 of register `C4` set — another unit's
    torque request, by the code that sets it (`0x16144`) — `CF12` goes
    in its place. **So at a factor of 0.70 or less the pre-control is
    × 0.89 × 1.45 = 1.29 and everything the regulator and the adaptation
    add or take × 1.45**, against 1.07 and 1.12 at the reset value and
    1.00 at a factor of 1.
  - **The start.** `0x105A4`: the fuel while register `88` bit 2 is set
    (set under 240 rpm, cleared at about 700: `0x10439`, `0x10461`) ×
    the curve of slot `0x0160` (`0x9B39`: 114 / 119 / 123 / 128) —
    **11 % less at 0.70 or below**, 4 % less at the reset value.
  - **The phase after a cold start** (register `90` bit 2; its curves
    act only between a coolant of about 10 and 40 °C: the idle 100 rpm
    up, slot `0x025E`). `0x1F4D3`: **the phase is ended when the factor
    is under 0.70** (`0x6D5A`, 22,938); `0x1F681`: its mixture term
    `D23F` × the curve of slot `0x0144` (`0x9A85`: 218 / 230 / 255 / 255
    of 255); `0x1F790`: off idle its spark term is neutral from 0.80 up
    (`0x7374`), else the map of slot `0x0460`.
  - **Four diagnoses that do not run under a threshold** — each only at
    a closed throttle (register `88` bit 1) with the car standing
    (`D233` zero: `D233` is the road speed by this use, *reasoned*):
    `0x12E34`, `C00D` under 92 (0.72; `0x7D05`) — it steps an output
    (`CD29`) and watches the lambda controller `C803` and the idle air
    `CE90` move, the tank ventilation's check by its shape (*reasoned*);
    `0x1DC78`, `C00D` 92 or less (`0x6F2E`) — the idle speed's own
    check (fault index `0x44`: the speed off its target with the air at
    a limit); `0x19D79`, the factor 0.72 or less (`0x7CDE`, 23,560) — a
    check that **takes hold of the lambda controller** (`C911` bits 3
    and 4: one of the states that put the fixed gains 28 / 84 in the
    maps' place, *The gains*, above; `C90E`, `CA1E` count its
    switches); `0x18AA2` and `0x1E96F`, the factor 0.74 or less
    (`0x6E8C`, 24,248) — bit 4 of the condition word `CC84` beside the
    intake air's and the coolant's windows; what it gates is *not
    read*.
  - **Nothing in this calibration**: `0x1961C`, `0x19669`, `0x1D2A7`
    (the maps and the curve of slots `0x0002`, `0x0006`–`0x000A` are all
    zero); `0x1D7BA` (slot `0x0260`, flat at 60); `0x11F4F` (wants the
    throttle above 255); `0x1FC78` (wants a factor above 1.70);
    `0x13A34` (loaded, never used).
  - **Not among them**: the idle's spark, the warm idle's fuel, the
    lambda controller's gains and bias, and the misfire detection —
    014.3 is `CC18` and 014.4 bit 7 of `CBF8` (handlers `0x2E37B`,
    `0x2DDF2`), and none of the readers above, nor a reader of what
    they store (`D30C`, `D331`, `D23F`, `CD32`, `CD38`), writes either.
- **When the model's load takes the meter's place** (`D0CC` bit 1,
  `0x186CE`–`0x18777`): on the fault bit `C524` bit 4, or when the
  meter's raw load `CD70` falls under its filtered value by more than
  `0x6D88` with the model within `0x6D8A` of it, at a wide throttle
  (`D25C` above `D0D0`) and a load above `D0CD` — a guard for a
  collapsing reading at a wide throttle (*reasoned*); not at an idle.
- **What the logs confirm** (`tools/altfactor.py`): rebuilt from the
  load field, 003's air and the cap's map, the factor × `D0D5` / 128
  reads **0.85–0.90 at the start of every drive after a reset** (the
  reset value) and falls within minutes of driving inside the window;
  `loop1`'s 006.4 (0.648) and the rebuild at its idle (0.626 with the
  intake air's part) agree.

- **The transient fuel term, sized** (read 16/12, on `alt1`'s day).
  `0x1669F`–`0x1679C`: `D0D2`'s change a pass, less a dead band of 6
  (`0x734C`), × 100 × `CFE2` / 128 (`CFE4` for a fall) is `CFEC`, in
  the injection time's own unit (0404, about 1 µs a count by 002.3's
  format). `CFE2` is slot `0x03F4` (on the engine speed) × slot
  `0x03F8` (on the coolant) × the learnt `C535` × `CFEE`: **about 384
  warm at 2,000 rpm with `C535` at its floor 128 and `CFEE` settled at
  0x2000 — some 300 µs for each count of the model's step**, against
  about 10,000 µs for a full load; up to four times that cold by the
  coolant's curve. It runs while the throttle is under slot `0x0402`'s
  curve and the engine speed condition at `0x16667` holds. *Computed
  from the code, not measured.* **So the model's cells are the
  acceleration's fuel**, and a fit that lowers them at 15–35° lowers
  this term there — by how much is not their ratio: the pass adds
  what it carried (`CFD6`, `0x166C1`–`0x166EF`) before the dead band
  and subtracts what it last gave (`CFEC`, `0x16759`), so the same
  step in one pass or in five is dosed differently (the audit's
  A009.4).
- **`D0D2`'s other readers, by what they do**: `0x1E64C` the model
  filter's two gains (slots `0x007C`, `0x007E`, both flat: no effect);
  `0x194B0` `D0D6` over a threshold sets `8C` bit 1 and `D395` / `D396`
  (slot `0x03C4`); `0x21A09` `D0D6` under a limit as a steady-state
  condition; `0x1F7A1` the spark off idle in the phase after a cold
  start. **The last four, read 16/12 night as far as their use — none
  adds to the injection time or the spark**: `0x1C8FC`, `D0D2` as the
  input of slot `0x03BE`'s lookup, its result against two thresholds
  with a hysteresis (`0x72DE`, `0x72DF`; flags in `D394`), only while
  register `96` bit 2 is clear; `0x1CB83` / `0x1CB91`, in the same
  module (`D36x`–`D3Ax`), `D0D2` — or, with `88` bit 0 clear, 4 × the
  curve of slot `0x0374` × `D0D2` / 256 — stored as `D36F`, the input
  of slot `0x0376`'s lookup, whose result against `0x7266` steps a
  counter (`D36C`); `0x2A080`, in the lambda controller's bank, a
  condition — the coolant above `0x71E3`, **`D0D2` above `D33B`**, off
  the idle switch, three more bits — held for `0x71E5` passes before
  it sets `F8` bit 3; `0x29031` / `0x2904D`, `D0D3` as the axis of a
  limit (slots `0x01CE`, `0x01D0`, with `D295`) that `D0D6`, the
  change a pass, must stay under — a steady-state gate of a check
  with timers at `D2A2`–`D2A7`. What the two modules are is *not
  read*. *Reasoned*: each takes `D0D2` as the load the throttle stands
  for, so a model fitted to the air gives every one of them the value
  its calibration was written against. The maps have no other lookup
  than `0x18601` / `0x1860B`.
- **The second writer** (`0x1AB99`–`0x1ABEF`) adds slot `0x0054`'s
  curve (0 / 16 / 32 / 47) on the road speed while the fuel is cut
  (`98` bit 0), or at a closed throttle above the speed `0x6D7C`, and
  only under 0x8000. On `alt1` it moved `C00D` by one count in 338 s
  of closed throttle; the window moved it 22 up and 12 down in 107 s.
- **The reset is the kept memory's whole clearing** (`0x0C2AA`:
  `C59C` on, 0x486 bytes, then `C00C` and `C00E` from `0x6D7E`).
  **A fault-memory clear does not reach it**: `alt1` read 006.4
  −34.4 % with 032 at 0.0 / 0.0, after the owner's clear (16/12).

**One recipe holds the factor still** (16/12, `ALTITUDE_HOLD`:
`fuel134-adv8-alt` and `fuel134-adv8-swing-alt`, nine cells on either
image): the window's lower limit at 255, the second writer's curve at
zero, the reset value 0x7B00 (0.961, 006.4 −3.9 %). It leaves the model
and the cap as they are (`docs/engine-health/plan.md`, *The throttle
model's fit*); **the fallback only**: the owner chose the model's fit
(16/12), so it is not written to the car. **The lambda
gains have one** (16/12, `m59img.py shaped … --recipe
fuel134-adv8-swing`; `docs/engine-health/plan.md`, *Next*): at the warm
idle `A6` sits at 27–33 (`loop1`), between the gain maps' first two
load points, whose cells are equal — 10 / 34 effective — and the recipe
is `fuel134-adv8` with those two cells of each map's first row lower:
the ramp (`0xA593`, `0xA594`) 11 → 8, the jump (`0xA5E7`, `0xA5E8`)
35 → 28, so 8 / 28 act; 61 cells in all. **The throttle model has
one** (16/12 night, `THROTTLE_REMAP`; the recipes `fuel134-adv8-throttle`,
`fuel134-adv8-swing-throttle` and `fuel134-adv8-swing6-throttle`): the
logs' air against the model reads as **an angle misread, the same at
every engine speed** — where the throttle reads 15°, 20°, 30°, 35°
and 40° the body of 2/10 lets in the air the model holds at 14.3°,
16.9°, 20.8°, 27.3° and 38.2° (`tools/altfactor.py --fit`: 92 logs,
the same curve to a count from two disjoint halves of them) — so
**those five columns of both twins are read off their own rows at
the remapped throttle** (`remap_rows`; `B9` 35 → 33, 46 → 39, 69 →
48, 81 → 63, 92 → 88), linear between the row's cells, rounded half
up: 68 cells a twin on the original, 193 in all on `fuel134-adv8`,
197 with either swing. The columns at 3°, 5° and 10° and from 45°
stay, and so do the cap's map, the window and the factor's reset
value: **the adaptation is left working**. No byte of the image is in
the recipe — five pairs of axis values. **A larger step of the same
four cells** (`fuel134-adv8-swing6`, 16/12 night, the owner's
question): 6 / 20, the jump over the ramp kept at 53 updates (*The
cycle at the idle*, above); not on the car without the owner's word.

## Misfire detection — read 17/12/2026

*Read on the laptop at the car, the night of `image`'s first drive
(`85`), from the original image with `m96dis.py`; every address below
read again in the cloud the same day, and set against the capture.*
What VCDS shows in group 014 and what stores P0300–P0304.

- **The load gate** (`0x219EA`: `CMPB A6,CBD0`, no count below it).
  `CBD0` is the curve of slot `0x0098` (`0x12625`; the slot table at
  `0x855A` + slot gives **`0x9376`**), on engine speed: 800 / 1,000 /
  1,520 / 2,000 / 3,000 / 4,000 / 5,000 / 6,000 rpm → **30 / 32** / 31 /
  31 / 32 / 38 / 47 / 58, its data at `0x9380`. `A6` is the load the
  lambda gain maps run on (*The load field*): detection counts only
  with `A6` at or above the curve. A curve with the same axis and all
  but one value (46 at 5,000 rpm) stands at `0x9388`, slot `0x00A8`;
  no instruction loads that slot the way `0x12625` loads `0x0098`, so
  it is **left alone** (a decision: what reads it is not known). The
  other gates read beside it: engine speed from 18 × 40 = 720 rpm
  (`0x7C23`) to 160 × 40, and |`D0D6`| at most 20.
- **The threshold** (`0x208E8`–`0x20913`): each cylinder's roughness
  against the map of slot `0x009A` (`0x939A`, engine speed × load; at
  800 rpm 4 / 5 / 9 / 18 / 28 / 33 / 39 / 44 at load 24 / 36 / 52 / 68 /
  84 / 100 / 120 / 140) plus `CBC8`, the coolant's term (slot `0x009E`,
  `0x94EA`: 55, 33, 17, 6, 2, 0, 0, 0 — nothing warm), and never under
  `CBCA`. **`CBCA`** (`0x125CF`–`0x1260C`) is **the coarse curve of
  slot `0x0096`** (`0x936C`: 1,000 / 2,000 / 4,000 / 5,000 rpm → 10 /
  16 / 44 / 70) **while bit 0 of `C012` is clear** — the crank wheel's
  first band not learnt — the curve of slot `0x0094` (`0x9358`) where
  only the band the engine runs in is not learnt, and 0 otherwise.
  **So with the wheel unlearnt the idle's threshold is 10 where it is
  4 to 5 learnt**: a dead cylinder at a warm idle reads about 7
  (rebuilt from the bus), which is why **the cut of injector 4 on `85`
  stored P1240 alone, no P0300 and no P0304**, where every earlier cut
  stored both.
- **The crank wheel's adaptation** (`0x21960`–`0x21C2F`; register `98`
  bit 0 → `0x21A95`): learnt only **on the overrun fuel cut**, in four
  bands of engine speed whose edges are the bytes at `0x6DD9` × 40 rpm
  — **1,520 / 2,520 / 3,520 / 4,520 / 5,520** — one bit of `C012` for
  each band; the first 8 cycles of each overrun are not counted
  (`0x7C2B`), and a cycle counts only while the engine speed falls
  slowly (the laptop's reading of the limit: about 70 rpm/s at 1,520,
  150 at 2,000; about 380 accepted cycles a band). **The idle needs
  band 1, 1,520–2,520 rpm.** Every write of the flash forgets it (the
  state is in the adaptation memory the write clears). **Whether
  clearing the fault memory forgets it is not known** (`85`'s codes
  were cleared at 01:59 on 17/12; 204.1 before the next start
  settles it).
- **VCDS blocks 202–204** (group n is row n of the selector table at
  `0x81B6`): **202** the last roughness of each cylinder, 1 to 4;
  **203** the wheel's residual and its bands; **204.1** the learning
  state — the handler at `0x2DE90` shows `C012` << 4 | `C013` & 0x0F
  as eight binary digits, `00000000` with nothing learnt. Groups 015
  and 016 select nothing on this ECU.
- **Measured on `85`** (17/12, `fuel134-adv8-swing6-throttle.bin`
  written before midnight): 014 counted nothing through the drive
  out, the pulls and the 47-minute warm stop, though 014.4 read `aktivováno` for 74 % of the stop; 204.1 read
  `00000000` at 01:18:39, `00000001` at 01:29:03 (about 5,013 s of the
  capture), `00010000` at 01:29:47, `00110000` at 01:33:24, and 014's
  first rise came at about 01:38:24. **Which digit is the band**
  (the audit's A011.5, read again 17/12 night): `C012`'s bit 0 is
  204.1's **fifth digit from the right**; the low four are `C013`'s
  and flicker (`00000001`, `00000010` from 400 s of the log on the
  way home). By the log itself, set on the bus by engine speed
  (4,547.4 s), **the band's digit first stood at 441.8 s — about
  4,989 s of the capture** — so the count below, made to 5,013 s on
  the laptop's clock times, runs some 24 s long. **Counted on the bus** (the fuel
  cut as `tools/coastscan.py` reads it, 1,520–2,520 rpm, the first 8
  cycles of each overrun dropped, the slope limit a crude stand-in —
  70 × (rpm / 1,520)³ rpm/s): from the restart at 1,790 s to the bit
  at 5,013 s about 710 cycles on the cut, about 435 of them slow
  enough — **of the order the code asks** (*reasoned*: the stand-in
  is crude). The owner's restart at 00:36 threw away what
  the first half hour had collected (about 970 cycles on the cut, 490
  slow enough, by the same count); the three first drives of the
  images before it collected 860–2,240 before their warm stops and
  counted misfires at them. **So a drive after a write is read for
  014 only once 204.1 shows band 1** — or the wheel is relearnt first:
  4th or 5th gear from about 2,700 to under 1,500 rpm on the overrun,
  no pedal, clutch or brake, a few times.
- **Why detection drops out at the warm idle since `fuel134-adv8`**
  (*corrected in the cloud, 17/12: the laptop's note put it to the
  throttle model's fit*). The gate is on `A6`, and the fit does not
  move `A6` at the idle — it moves the altitude factor, so **014.2,
  the load VCDS shows, reads on another scale** (`A6` over D, and D follows the factor: `A6`
  30 was 014.2 of about 28–30 % with the factor at 0.65, and is about
  19.5–20 % with it near 0.97). What lowered the idle's `A6` is **the
  spark 8 steps earlier**, which takes about a tenth off the charge:
  014.4 read `aktivováno` for 98–100 % of the warm stop on every image
  before it, **31 % on `72`** (8 earlier on the original), **43 % on
  `81`, 56 % on `82`, 74 % on `85`** (`captures.csv`, `cover014`). The
  idle's `A6` now runs 27–33 with its middle on the gate's 30.
- **The recipe** (`m59img.MISFIRE_GATE`; agreed by the owner 17/12,
  `docs/engine-health/plan.md`, *Misfire detection's load gate*): the
  curve's first two cells, **30 and 32 → 26** — 014.2 of about 17 % on
  today's scale, under `85`'s lowest idle minute (17.6 %); the cells
  from 1,520 rpm up as they are. The threshold map already has a row
  for it (4 at load 24, 5 at 36), so nothing else is changed. It goes
  **only into an image written for another reason** (a write forgets
  the wheel): `fuel134-adv8-swing6-throttle-gate`, the image in the
  ECU with the two cells, 199 cells, SHA-256 `9e93476a…35af`; and
  `fuel34b-adv8-swing6-throttle-gate` (below).

### Full throttle on the fitted model — read 17/12/2026

*The owner's question after `85`: the pulls felt weaker again above
about 5,000 rpm — has the throttle model's fit taken fuel away under
load?* **It has not; it gave the pulls their true load back, and the
spark map at that load is later.**

- **The fuel** (the bus, 0x480's counter a stroke, and 0x288 b6):
  `85`'s pulls carry **the most fuel a stroke of any drive** — 54.0 µl
  at 4,500–5,000 rpm in 3rd (`83`, `84` 53.5; `81`, the load on the
  cap, 49.6; the original's `60`, `65` 51–51.7). The front probe at
  full throttle (033.2) 0.865 V, the richest of the drives that log it
  (`83`, `84` 0.79–0.81; `81` 0.68–0.74 with the loop closed).
- **The air** the ECU reckons with: 518 / 505 / 486 / 447 mg a stroke
  at 4,500 / 5,000 / 5,500 / 6,000 rpm and over; 420–445 with the load
  on the cap. The load field 79–84 % through the pulls.
- **The spark** (003.4 at full throttle): **21.8° at 4,500–5,000 rpm,
  22.5° at 5,000–5,500, 24.4° at 5,500–6,000, 32.3° above** — as
  `alt2` and `alt3`, whose pulls stood at the cap's edge on the old
  model (014.2 at its top code in 11 of 12 and 15 of 16 paired
  full-throttle samples, b7 still high; A010.1); on the drives with
  the load deep on the cap **24.0 / 25.9 / 29.6 / 33.8°** (`81`) and
  25.5–25.9 / 27.0 / 31.5 / 36.0° (`60`, `65`). **In the image**: the
  spark map at `0x0B72C` (engine speed × load; not in *The tables*
  until now) at 5,000 rpm falls from 68 at load 100 to
  63 at 120 and 60 at 130 (0.75° a step) — the capped load read the
  map two columns to the left, **3.5–5° more advance than the factory
  calibrated for the air the engine was taking**, on a mixture near
  λ 1 (the loop stayed closed on the capped load) where the true load
  runs open, rich. Whether the knock control took any of it back is
  not known: 020 has never been logged with the load on the cap.
- **The torque the acceleration needs** (the capture's speed and an
  assumed car; 3rd gear at 4,000–4,500 / 4,500–5,000 / 5,000–5,500 /
  5,500–6,000 rpm): `85` 161 / 147 / 141 / 127 Nm, `81` 167 / 158 / 144 /
  128, `65` 165 / 156 / 141 / 127, `60` 183 / 169 / 161 / 145, `84`
  187 / 162 / 150 / —; 4th at 4,500–6,000: `85` 153 / 138 / 125, `81`
  153 / 142 / 132, `60` 148 / 140 / 126. **`85` lies with `alt2`,
  `alt3` and the middle of the original's drives, 0–5 % under `81`
  above 5,000 rpm** — inside what the method tells apart (the tank
  41 l against 5 l is about 27 kg; the road's slope and the wind are
  not known). So his impression has a mechanism — less advance and a
  rich mixture where the capped days ran 4° more on λ 1 — and a size
  the bus cannot show.
- **Part load** (his other question: 032's part-load cell at +3.9 %
  where the days before read +7): before the fit the load stood on
  the cap at 35–50° of throttle with the loop closed — 37 % of such
  samples on `alt2` (the loop adding 1.9 %), 9 % on `81` (3.1 %) —
  and the controller's correction for the clipped load was learnt
  into the cell. **On `85` none stand on the cap** and the controller's
  mean is within ±1.2 % in every band of throttle: the cell is lower
  because the clipping is gone, not because fuel is. (`81`'s cell
  read +3.9 too, one drive from a reset.)
- **The cap after the fit**: six full-throttle samples of 014.2 at
  99.5 % on `85`, each the first sample after the throttle reopened
  on an upshift (the sample before at 26–88°), none in a pull's
  steady part — the load overshooting the model as the manifold
  fills, said as it reads.
- **What is done about it** (*the owner*, 17/12 evening; `plan.md`
  Part 2, *The spark at the top*): **the spark's full-throttle corner,
  `m59img.WOT_STEPS`** — nineteen cells of the main map at `0x0B72C`
  (data `0x0B750`; rows 720…6,520 rpm, columns load 20…180), **each
  row on the columns its own pulls read**: 4,600 rpm +1 +2 +2 on
  120 / 130 / 140; 5,000 and 5,600 rpm +2 +4 +4 +2 on 120 / 130 /
  140 / 150; 6,200 and 6,520 rpm +1 +2 +2 +1 on 110 / 120 / 130 / 140.
  **The pulls do not stand at load 120–128**, as the corner was first
  laid out for (all five rows on 110–140; the audit's A011.2): `A6`
  is 140 at 4,500–5,000 rpm, 137 at 5,000–5,500, 132 at 5,500–6,000
  and 121 above, by 003's air and by 014.2 × the cap × the factor
  alike. There the first layout added +1.1 / +2.0 / +2.4 / +1.6°,
  about half of what `81` ran over `85` below 6,000 rpm; **moved
  (*the owner*, 17/12 night, before any write) the cells add +2.25 /
  +3.0 / +2.9 / +1.5°** — `81`'s spark to 5,500 rpm and 2° under it
  above — and +0.25° at 4,000–4,500 rpm (0.75 at most; the cell at
  4,600 rpm and load 150 is left for that). **003.4 at full
  throttle is this map alone**: 0.75 × the map at (engine speed,
  `A6`) less 22.0°, 0.63° rms over `85`'s 362 samples from 3,000 rpm.
  **The code can blend a second map in** — `0x20F99`–`0x20FD4`: slot
  `0x0440` is this map, slot `0x0448` the map at `0x0B986` (same
  axes), mixed by the weight `D08D` (written at `0x1971E`, a ratio
  of `D08A` to `D08C`; what drives it is *not known*) — and a branch
  at `0x20F85` (bit 1 of `FF`) can take the three-by-three map of
  slot `0x0454` (`0x0BB3E`) instead; **fitted to the logs the second
  map's share at full throttle is nil** (−0.01 on `85`, within ±0.1
  on `alt2`, `alt3` and 10/12's two), so neither is what the pulls
  run on. Every row still falls
  with load; the columns from 160, which no pull reaches, are left
  (the 2018 remap raised the columns from 150 by up to 4 steps from
  2,000 rpm without ever running them). Built
  17/12 night on both fuels: `fuel34b-adv8-swing6-throttle-gate-wot`,
  218 cells, SHA-256 `e16cf98e…3d82`, and
  `fuel134-adv8-swing6-throttle-gate-wot`, 218 cells,
  `768c2be3…c1e7` (*the first layout's images, never written:*
  219 cells, `f9f57f23…d5fc` and `feed2440…4f7b`). 020 is logged through the first drive's pulls —
  the knock control's retard, cylinder 4's above all (S4).

### A factor for each cylinder — fits the loop's own bytes; a design, not built

*Read 17/12 for the owner's question — how to level the four at the
idle without 3's swells or 2's dropouts.* The factor's loop
(`0x1F0B1`–`0x1F0CF`, *The tables*, above) gives every masked cylinder
**one value** — the map's — and every other one `0x80`: two levels.
After the lambda loop that is one free number, and the four want
three (`docs/engine-health/plan.md` Part 2, *`fuel34b`*).

- **The loop is 31 bytes** and the 28 from `0x1F0B4` can hold another
  one of the same length that reads a weight for each cylinder:
  `LDB FC,F1` / `SUBB F0,FC,#80` / `MULUB F0,table[F8]` / `ADDB
  F1,#80` / `STB F1,048A[F8]` / `DEC F8` / `JC` / `LDB F1,FC` — 27
  bytes: each cylinder gets 128 + (map − 128) × weight / 256, the
  weights four bytes of erased flash (the balance block's last four
  are free unless a change takes the whole block). A first form was
  assembled and read back through `m96dis.py` at the desk (17/12);
  it overwrote `F1`, the map's value, inside the loop — the form
  above keeps it in `FC` and puts it back.
- **Not built, and not on the car**: it is the first change to the
  ECU's **code**; nothing here has run it. Before it is built: that
  `FC`/`FD` and `F0`/`F1` are free where the loop uses them (the
  original leaves the map's value in `F1` and the mask in `FC`), that
  `0x048A`+i is read nowhere expecting exactly `0x80` for "no factor"
  beyond `0xEA6C`'s test (a weight of 0 gives `0x80`), and the
  weights' range. A code patch that is wrong can stop the engine
  running; the flash itself is rewritten over the same cable.

## The procedure

**Where pin 43 is**: a pin of the ECU's **harness connector**, not a point
on the board. With pin 43 at +12 V when the ECU powers up it starts in its
write session, the "OTP boot" (NefMoto, `docs/M5.9.2.md`): "In the car the
usual OBD pin is 13: bridging it to pin 16 (+12 V) selects that boot." VW
looms often wire OBD 13 to ECU 43; some leave it empty. **Nothing is
opened**: the bridge is a fused switch in the diagnostic socket. *OTP*
names the microcontroller's one-time-programmable memory: the loader lives
there, not in the flash a write erases (*reasoned* from the name and from
NefMoto's recovery, which is to power up in the same session and write
again), so an interrupted write is written again, not a dead ECU.

**What is needed**: a dumb K-line cable with a genuine FTDI or a CH340 chip
(the owner's two KKL cables ran the old VAG-COM; Ross-Tech HEX-V2 and
HEX-NET are not supported); NefMoto ECUFlasher (MSI, .NET 10 Desktop
Runtime, `ecuflash.exe` beside it); Python on the laptop; the bridge; a
multimeter; VCDS for the readings before and after.

**The bridge** sits between the car's socket and the K-line cable, which
uses only OBD 4, 5, 7 and 16, so pin 13 is free. Either an OBD breakout
box (male to the car, female for the cable, every pin on a jack) with two
banana leads through a fuse holder, or — the one preferred, since the
state is switched without touching wires — a male-to-female OBD
extension with a tap from 16 to 13:

```
 male (to the car)                         female (for the cable)
   16 (+12 V) ───────────┬────────────────── 16
                      [fuse 1 A]
                      [switch]   ON = ECU pin 43 at +12 V
   13 ───────────────────┴────────────────── 13
   (every other pin straight through)
```

A 1 A fuse against a short; the input itself draws next to nothing, so 0.5 A serves as well (the converter's spare, 11/12). What it guards: the added wire shorted to 4, 5 or 7 inside the plug, or a car whose OBD 13 is earthed or wired elsewhere — without it the current is limited only by the car's own fuse on OBD 16, sized for far more than a thin wire carries. **Without a fuse** (the owner's option): wire of 0.5 mm² or more, every joint sleeved, and step 2 on the bare socket first; a short then costs the car's OBD 16 fuse, not the plug. No
series resistor (decision: the input's load is not known, and a resistor
could pull the voltage down). A switch with a lamp shows the state.
**Cheap extensions often wire only 4, 5, 6, 7, 14, 15, 16**: check 13, 16,
7, 4 and 5 male to female with a meter before use.

**The owner's choice (11/12): no switch — one KKL cable bridged for good.**
He has two KKL cables and needs neither for VCDS (the Ross-Tech cable does
that), so one is given up: inside its OBD plug, a wire from pin 16 through
an in-line 0.5–1 A fuse (or none, below) to a contact in position 13. **The plain cable is
"switch OFF"** (the read, the read-back), **the bridged one "switch ON"**
(the probe, the writes, a failed write's retry); everything below that
says *switch* means which cable is in the socket, and the cable is changed
only with the ignition OFF. Decided here:
- **The chips, as `ecuflash usb` lists them** (the laptop, 11/12): the
  black cable a genuine FTDI FT232R (Windows' own driver); the blue one
  a CH340 (USB 1A86:7523), listed only once WCH's CH341SER driver was
  installed. One cable in at a time, each is index 0.
- **Which cable is bridged**: the black FTDI one, the better chip for the
  step that matters (the write); the blue one stays plain for the reads —
  **only once `ecu1` has read with both** (`check` lists each, `read` with
  each). If the blue one fails there, the bridge is a switch after all.
  **Settled at `ecu1`–`ecu2` (11–12/12)**: the blue one read the whole
  calibration, the black one wrote — two cables, no switch.
- **Both of the owner's plugs carry all sixteen contacts** (his
  photographs, 11/12; both shells open with screws): no contact is added.
  The plug opened, **13 is checked to be wired to nothing inside** (no
  lead, no track on the board), then a wire from the back of 16's contact
  (or its lead) to the back of 13's. A plug with no contact in 13 would
  need a loose male OBD terminal pushed in from behind. Position 13 is in the row of 9–16,
  directly under 5. Checked with a meter, plug off the car and the
  laptop: 13 to 16 under an ohm or two (the fuse); 13 to 7 and 13 to 4
  and 5 each the same reading as from 16 (the cable's own electronics:
  its K-line pull-up from 16 to 7, its supply to its earth), never near
  0 Ω. **The black one, made 11/12**: no fuse (the 9 mA it carries, the
  socket's 13 measured), 0.5 mm² FLRY soldered from the back of 16's
  contact to 13's on the plug's own small board, after 13 read open to
  every contact of both plugs, the header between the boards and both
  ICs; then 13–16 0.02 Ω, 13–4 about 19.6 kΩ and 13–7 about 1 kΩ, each
  as from 16. Its PVC tape under the wire stays (an insulator).
- **Step 2 with this cable** (OBD 13 safe to bridge) is measured before
  the bridge is made: on the car's bare socket, or on the back of the
  black cable's opened plug in the socket, its 13 seen wired to nothing
  — 13 to 4 not a short, 0 V on 13 with the ignition on (the owner
  chose the bare socket, 11/12). The socket's face: `obd-socket.svg`
  (SAE J1962's standard layout). From the back of the plug the rows are mirrored: find 16
  as the contact at battery voltage to 4 (ignition off); 13 is the
  fourth in 16's row counting from 16, under 5. The bridged cable goes
  in only after that.
- **The bridged cable is labelled** ("PIN 43 — FLASH ONLY"): left in the
  socket at a start it starts the ECU in its write session — the engine
  does not start, nothing is harmed, but it reads as a dead car.

### Before the day

- **The images on the laptop**, outside the repository: from the private
  artifacts, each with `python m59img.py unpack FILE.b64.txt OUT.bin --sha
  <the SHA-256 the artifact lists>`; then `python m59img.py info` on each
  (*NefMoto: writes the file unchanged*) and `python m59img.py verify
  original.bin stagez-4.bin --steps 4`: OK.
- **The laptop**: on mains; sleep and hibernation off; USB selective
  suspend off (Power Options); VCDS closed — one program on the cable.
- `python flash_m59.py check` — the tool's version, its layouts (29F200
  among them), the cable listed by `ecuflash usb`. A cable that is not
  listed is a driver question, settled before the car.
- **The ecuflash that reads** (the car, 11/12): the release v1.9.9.3 has
  no `kwp read cal` (its held read is `kwp read full --slow` with no
  layout) and wakes the ECU a second time at the start of the read,
  which this ECU does not answer. NefMoto's source after it (`git clone`
  of `NefMoto/NefMotoOpenSource`, `dotnet publish ecuflash/ecuflash.csproj
  -c Release -r win-x64 --self-contained false -o DIR`, the .NET 10
  SDK) continues the held greeting instead, and is what `flash_m59.py`
  runs: its only default, `C:\Cars\VW\ecuflash-master\ecuflash.exe`,
  with no fallback (the car, 15/12: the release, run by mistake, asked
  for security up-front with a key the M5.9.2 refuses — InvalidKey — and
  each refused key started a lockout, `7F 27 37`, that switching off did
  not clear; half an hour waited). It also writes: it asks for the key
  only when the erase answers 0x33, by `FirstWakeFlash.Key`. Its connect still wakes twice — once for
  the ident, once to hold the session — and the ECU leaves the second
  wake unanswered more often than not, either cable; **decision**: the
  local copy raises `KWP2000SettingsDefaults.NumConnectionAttempts` from
  3 to 10 and `TimeBetweenSlowInitForKWP2000MS` from 1500 to 3000, more
  tries rather than a different protocol. The blue cable held the
  session at its second connect and read the whole calibration (13 min,
  every block answered first time). Reported to NefMoto with the writes
  and the held read's two windows: `NefMoto/NefMotoOpenSource#177`
  (the owner, 14/12). **Upstream's answer** (14/12 evening): the code is
  being rewritten from scratch, since it does not work well across
  other M5 ECUs; the owner agreed to test a release candidate on this
  car when one is ready. Until then the local copy stays as above.

### At the car — in this order

**Since the bridge is in the black cable** (14/12, *the owner*, fixed
for every write from `ecu8` on; `docs/engine-health/plan.md` Part 1
carries it step by step): steps 2–5 below were the first writes'
proof and are not repeated. A write session is: **the write**, its
progress followed live (`flash_m59.py` passes ecuflash's output and
its log on as they arrive); no 032 055 and no fault memory before it,
**no read-back after** (the write verifies its own checksum; the
first three read-backs were all equal); the cable out; **the owner,
by hand**, clears the sporadic "no communication" codes (the cluster,
sometimes the gateway), runs basic setting 098 and turns the ignition
off and on; then the captured drive with VCDS 014 001 003, 032 055 at
its end. No switch (the black cable carries the OBD 13 bridge) and no
charger.

The steps as the first writes ran them:

**In two sessions** (`docs/engine-health/plan.md`, `ecu1` and `ecu2`;
*the owner*, 11/12): the first runs *Before the day*, step 3 with each
cable and step 2 (OBD 13's two readings, before the bridge is made),
and writes nothing; the second runs 1 and 3–7, the bridge made.

Engine **cold** (no fan running on after the ignition), parked, the
battery charged, lights, blower, seat heaters and radio off.

1. **VCDS first**: the fault memory, then **032 and 055** (`vcds_log.py
   --groups 032 055 --seconds 20`, saved as
   `test/fixtures/vcds/vcds-<step>-adaptations-032-055.csv`): a write
   resets them, as the tuner's of 3/11 did. VCDS closed.
2. **Is OBD 13 safe to bridge?** Switch OFF, the bridge in the socket, no
   cable yet. Ignition OFF: OBD 13 to OBD 4 is not a short (above about
   1 kΩ; a short would only blow the fuse, but it means pin 13 is a
   ground). Ignition ON: OBD 13 reads **0 V**. A voltage of
   its own means something drives pin 13: **stop**, nothing is bridged.
   Switch ON (ignition off): OBD 13 reads battery voltage. Switch OFF.
   A socket with no contact in position 13 is not wired: stop.
3. **Read** (switch OFF, the cable in the bridge, ignition ON, engine off):
   `python flash_m59.py read --orig original.bin --out DIR`. Equal: the
   cable, the tool and the ECU's contents are as expected. Not equal, or
   no file: stop. Nothing has been written.
4. **Probe** (ignition OFF, wait a minute, **switch ON, then** ignition
   ON): `python flash_m59.py probe --out DIR` — `ecuflash kwp info`; the
   ECU answering in its write session shows OBD 13 reaches pin 43. Then
   ignition OFF, a minute. If it does not answer, OBD 13 is not wired to
   pin 43: a wire from OBD 13 to the harness connector's pin 43,
   back-probed with the ECU unplugged — still nothing opened (the numbers
   are moulded on the connectors; the ECU has two).
5. **Write the original** (switch ON, then ignition ON, engine off):
   `python flash_m59.py write original.bin --orig original.bin --out
   DIR`. It refuses any other file, asks for YES, runs `ecuflash kwp write
   full --layout 29F200 -f`, and reports the tool's verdict. Then ignition
   OFF, a minute, **switch OFF**, ignition ON, step 3 again: equal. This
   proves the whole path on a file known to run the car.
6. **Write Stage Z** the same way (`write stagez-4.bin ... --steps 4`;
   the series' images with their flags, e.g. `write advance-4-idle.bin
   ... --steps 4 --advance --idle-only`; a shaped image with its
   recipe, `write steep.bin ... --recipe steep`),
   then `read --expect` the same file: equal. **Switch OFF before the
   engine is started.** Start; idle; VCDS fault memory.
7. **The drive** by `plan.md`'s protocol (*The protocol after every
   change*), captured, with 003 at the warm stop.
8. **The way back** is step 5, at any time.

**If a write fails** (NefMoto, *troubleshooting*, "M5.9.2 write fails"):
ignition OFF, **the switch left ON**, a minute, ignition ON, the write
again — "Leaving the ECU powered does not clear a failed write." Do not
start the engine. A failed security key starts a lockout that switching off
does not clear: wait it out. If `ecuflash` still shows a prompt that `-f`
does not skip, `flash_m59.py` closes its input and the tool cancels before
erasing ("Cancelled. Nothing was erased."): run the same command by hand in
a terminal and press Enter.

**What is not known**, and what was decided:

- How long the ECU keeps itself powered after the ignition goes off:
  **a minute** is waited before each power-up (decision; a cold engine so
  no fan runs on). Too short shows as the next step finding the ECU in the
  wrong session.
- Whether "power" in "pin 43 at +12 V before power" is the ignition or the
  constant feed: the ignition is what is cycled (NefMoto's in-car use of
  OBD 13 implies it). If the probe never sees the write session, the next
  thing to try is the battery's negative off for a minute, switch ON, then
  the battery back — 032/055 reset either way.
- What `ecuflash kwp info` prints in each session: read from its output on
  the day.
- Whether `-f` skips the OTP write's own confirmation (`ConfirmOtpWrite`):
  above.
- **A whole read (`kwp read full`)**: settled 11/12 from
  NefMoto's source: it does not; the write session refuses it and the held
  session serves `0x0000`–`0xBFFF` alone. The calibration read covers every
  byte Stage Z changes (`0xB85F`–`0xBE00`) and the checksum word. NefMoto's
  `kwp write cal --slow` (calibration only, no pin 43) entered its code on
  8/12, after v1.9.9.3, and is not used here.
