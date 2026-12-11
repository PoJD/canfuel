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
| `m59img.py` | reads an image: ident, checksums, every table, one table, a comparison; builds Stage Z and verifies it |
| `flash_m59.py` | drives NefMoto's `ecuflash.exe` on the laptop: `check`, `read`, `write`, each guarded and logged |
| `test_m59img.py` | the tests, on a synthetic image (CI runs them) |

## The tables — read off the image, no definition behind them

There is no public map definition for the 2.0 8v on M5.9.2 (NefMoto's
thread on the 06A906018AB, 2024). Every table in this image is its axes —
a type byte, a count, the increments — then its data, so the tables walk
out of the image by their own structure (`m59img.py tables`). What a table
*is* is inferred from its shape and from VCDS readings, and marked so.

- **The idle speed target**: four identical curves from `0x0A283`, on axis
  type 155 (most likely coolant), 117 / 95 / 82 / 78 — 1,170 rpm cold to
  **780 warm** at 10 rpm a unit. Not changed.
- **The idle's ignition, `0x0B87B`** (data at `0x0B88A`, 7 × 4): rows on
  the rpm axis (type 164, 40 rpm a unit) at 120 / 360 / 680 / 760 / 920 /
  1,000 / 9,640 rpm, columns on load (type 166). 39 up to 760 rpm, less
  above — the spark taken away when the engine overshoots. 39 is 4.25°
  BTDC on the scale fitted to VCDS 003 (0.75° a step, −25°; the owner's
  artifact *Beetle AQY remap diff*), and **003 reads a median 3.8° at the
  warm stop** — this table, not the main map, sets the idle.
- **Its twin, `0x0B850`** (data at `0x0B85F`, 7 × 4): 39 up to 1,200 rpm,
  more above. Which of the two runs at a stop is not known, so Stage Z
  lowers both.
- **The checksum**: a 16-bit byte sum, big-endian at `0xBF00`, over
  `0x200`–`0xBEFF` less `0x400`–`0x4FF`, `0x1B00`–`0x1BFF` and
  `0x1F00`–`0x201F`, plus `0xC000`–`0x3BFFF` — NefMoto's
  `FirstWakeFlash.cs` (`M38M59ByteSum`). It reproduces this image's stored
  `0xA808` with the hole ending at `0x2020` and not at `0x2000`. **ECUFlasher
  rewrites that word on every full write**, so a file whose sum is right is
  written unchanged.
- **The 2018 remap balanced its change** in the erased block
  `0xBD00`–`0xBE00` (257 bytes of `0xFF` written lower), keeping the
  16-bit sum of every byte: its sum differs from the original's by exactly
  −65,536. Stage Z does the same in the same block, so every sum over any
  range holding both stays as it was.

## Stage Z — what `m59img.py stagez` does

1. Refuses anything but the original (SHA-256).
2. Lowers **every cell** of `0x0B87B` up to 1,000 rpm and of `0x0B850` up
   to 1,200 rpm by `--steps` (0.75° each): the shape kept, so the spark
   above the target never exceeds the spark at it — lowering the 760 row
   alone would give the governor more spark when it overshoots.
3. Takes `65,536 − removed` out of the `0xFF` block, keeping the sum.
4. Runs `verify`: same size and ident, the whole-image and the
   `0x0000`–`0xBFFF` sums unchanged, `0xBF00` matching and unchanged, no
   byte changed outside the two tables and the block, and the file equal
   to a fresh Stage Z at the same steps. A failing image is not written.

The idle target stays 780. **Read on VCDS 003 at the warm stop**: the
advance lower by steps × 0.75°, the air mass higher. Neither moving means
the other table, or none of them, runs the idle.

## The procedure

**Where pin 43 is**: it is a pin of the ECU's **harness connector**, not a
point on the board. With pin 43 at +12 V before the ECU powers up it
starts in its write session (NefMoto, `docs/M5.9.2.md`): "In the car the
usual OBD pin is 13: bridging it to pin 16 (+12 V) selects that boot." VW
looms often wire OBD 13 to ECU 43; some leave it empty. **Nothing is
opened**: the bridge is a fused jumper in the diagnostic socket.

What is needed: a dumb K-line cable with a genuine FTDI or a CH340 chip
(Ross-Tech HEX-V2 and HEX-NET are not supported; cheap "KWP2000" cables
with counterfeit FTDI chips do not enumerate); NefMoto ECUFlasher (MSI,
.NET 10 Desktop Runtime); an OBD breakout or back-probe pins for OBD 13 and
16 with a 1 A fuse between them; a battery charger.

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

A 1 A fuse against a short; the input itself draws next to nothing. No
series resistor (decision: the input's load is not known, and a resistor
could pull the voltage down). A switch with a lamp shows the state.
**Cheap extensions often wire only 4, 5, 6, 7, 14, 15, 16**: check 13, 16,
7, 4 and 5 male to female with a meter before use. In the car, ignition
off, the ECU connected: switch off, OBD 13 to OBD 4 reads 0 V; switch on,
battery voltage. **Switch on before the ignition** for a write; off for a
read.

0. **Is OBD 13 wired?** Look into the socket: a contact in position 13.
   Then, ignition off, ECU connector unplugged, a meter from OBD 13 to pin
   43 of the harness connector (the numbers are moulded on it): continuity.
   If there is none, a wire from OBD 13 to harness pin 43 (back-probed) —
   still nothing opened.
1. `python flash_m59.py check` — the tool, the layouts, the cable.
2. **Read** (no bridge, ignition on, engine off):
   `python flash_m59.py read --orig original.bin --out DIR` —
   `ecuflash kwp read cal --slow`, then `m59img.py calcheck` against the
   original. Nothing is written. **Equal**: the cable, the tool and the
   ECU's contents are as expected. Not equal: stop.
3. **Write the original** (ignition off; bridge fitted; ignition on; the
   charger on; engine off):
   `python flash_m59.py write original.bin --orig original.bin --out DIR`
   — `ecuflash kwp write full --layout 29F200`. Then ignition off, bridge
   out, 10 s, ignition on, step 2 again: equal. This proves the write path
   on a file known to run the car.
4. **Write Stage Z** the same way, then `read --expect stagez-4.bin`:
   equal. Start the engine; VCDS 003 at the warm stop.
5. **The way back** is step 3.

**If a write fails** (NefMoto, *troubleshooting*, "M5.9.2 write fails"):
ignition off, the bridge left in, ignition on, the write again — "Leaving
the ECU powered does not clear a failed write." A failed security key
starts a lockout that a power cycle does not clear: wait it out.

**What is not known** (each costs what it says): the delay between
ignition off and on (10 s chosen); whether the ignition alone powers the
write session or the ECU's constant feed must also be cycled (the ignition
is what the procedure cycles); whether `kwp read full` works on this ECU
(not used: the calibration read covers every byte Stage Z changes).
