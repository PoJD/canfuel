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
| `test_m59img.py`, `test_flash_m59.py` | the tests, on a synthetic image and a fake `ecuflash` (CI runs them) |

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
2. Lowers **every cell** of `0x0B87B` up to 1,000 rpm and of `0x0B850` up
   to 1,200 rpm by `--steps` (0.75° each): the shape kept, so the spark
   above the target never exceeds the spark at it — lowering the 760 row
   alone would give the governor more spark when it overshoots.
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
lowered the change fades out towards the next row (`0x0B87B`: 1,000 to
9,640 rpm; `0x0B850`: 1,200 to 2,400 rpm) — throttle-closed running above
idle, mostly coasting on fuel cut. **The owner wanted the change only up
to about 1,500 rpm**, the cold idle's range (11/12): `0x0B87B` has no
row between 1,000 and 9,640, so at a closed throttle 1,500 rpm keeps 3.8
of the 4 steps and 3,000 rpm 3.1; ending it at 1,500 would mean moving
the table's last rpm point, which shifts the original's own spark above
1,000 rpm by up to 3 steps — the images are kept as built (decision). If either table is the cold start's
catalyst heating instead, a cold start also runs a little later (warmer
exhaust, the catalyst lit sooner). The 8-step image of 11/12 (every
row) is the one written as `ecu3c` on 13/12, after the idle-only one
had missed the idle (*Which rows the idle runs on*, below).

## The opposite direction — `stagez --advance`

**Asked by the owner** (12/12, after `67`): the same 40 cells **raised**
by `--steps` instead, the idle's base spark earlier — 4 steps: 4.25° →
7.25° BTDC. `m59img.py stagez ORIG OUT --steps 4 --advance` and `verify
... --steps 4 --advance`; `flash_m59.py write ... --steps 4 --advance`
refuses a lowered image and the other way round. **The sum**: the cells
add 160, so the `0xFF` block gives exactly 160 back (one byte, `0x0BD00`
`0xFF` → `0x5F`) rather than 65,536 less a removal. **The shape**: the
rows above the target still carry less spark than the target row (the
1,000-rpm row's cells 28/40/39/38 against 43), so an overshoot still
meets less spark; the twin's 1,200-rpm row meets its 2,400-rpm row's
first cell, 43, so that column is flat between them.

**The series was planned on 12/12 as idle rows only** (`--idle-only`,
both tools): the rows labelled below 400 rpm (120/160 and 360) stay
the original's — a decision, `67` having cranked 1,120 ms against 672
on `66` — so 24 cells change, not 40. Built and in the private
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
change fades out above the last row raised exactly as Stage Z's did, so
between 1,000 and 3,000 rpm a closed throttle gets about 3–4 steps
more. In the twin, between 1,200 and 2,400 rpm, its fourth column (load
234) gets up to 3 steps more; whether that column runs at a wide-open
throttle is not known, but at a full-throttle pull 003 read 15.0° at
2,040 rpm and 15.8° at 2,480 (`67`), where this table holds 10.25° at
most — the spark at full load is not this table's, so it is read as
the closed-throttle spark it looks like (decision). The knock control (022/023,
`docs/engine-health/vcds.md`) stays the backstop, and the drive's pulls
are where it would show. **What it touches besides the idle** is the
mirror of Stage Z's: coasting on the fuel cut a little earlier spark,
the cold start's cranking rows earlier.

## Which rows the idle runs on — read 13/12

**Measured** (`70`, `stagez-8-idle.bin`; VCDS 003 at the warm stop,
`test/fixtures/vcds/`): with the rows labelled 120/160 and 360 kept and
every row from 680 up lowered 8 steps, the warm idle's advance read
2.8–3.0° and its air 3.06–3.07 g/s — the original's (3.0–3.8°,
3.06–3.12 g/s), not the −2.7° (6° below it) the image was built for. The same 8
steps in every row (`71`) and 8 earlier and 10 later in every row
(`72`, `73`) moved the warm idle's advance as reckoned: −2.8°, +9.8°,
−4.4° (`docs/engine-health/open.md` S1, *The spark series read*). **So
the warm idle runs on the rows `--idle-only` keeps**, and an image
meant for the idle changes every row (decision, 13/12; `m59img.py`
says so when `--idle-only` is given).

**What the rows' labels mean is not settled.** The laptop's reading of
13/12: the axis is engine speed relative to the idle target, offset
about 380–400 rpm, so "360" sits at the target, "120" some 260 rpm
below it and 680 and up are overshoot rows — `--idle-only` touched
mostly the overshoot. For it (*measured*, `70`): at a closed throttle
with the engine speed falling through 1,000–1,250 rpm (blips, the ends
of coasting), `ecu3`'s advance sat 5–7° below the original's (22
samples). Against it, or at least not for it: Stage Z 4 (`67`, every
row) read *above* the original over 1,100–1,250 rpm in the drives,
where it should read 3° below, and the blips are too few to fit the
offset. Another scale (load, or the rpm in other units than
`RPM_PER_UNIT`'s 40) fits the same few points. It needs no settling
for anything planned: every image now changes every row, and the
cranking rows go with them (`71`–`73` started warm and cranked
800–928 ms; the cold crank on `stagez-10.bin` is watched on the MFD,
`docs/engine-health/plan.md`, *Which image stays*). Settling it would
take 003 logged through slow blips on one image and the original (decision: not run unless an
image limited to the idle is wanted again).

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
  SDK) continues the held greeting instead, and is what `flash_m59.py
  --exe DIR\ecuflash.exe` runs. Its connect still wakes twice — once for
  the ident, once to hold the session — and the ECU leaves the second
  wake unanswered more often than not, either cable; **decision**: the
  local copy raises `KWP2000SettingsDefaults.NumConnectionAttempts` from
  3 to 10 and `TimeBetweenSlowInitForKWP2000MS` from 1500 to 3000, more
  tries rather than a different protocol. The blue cable held the
  session at its second connect and read the whole calibration (13 min,
  every block answered first time). Reported to NefMoto with the writes
  and the held read's two windows: `NefMoto/NefMotoOpenSource#177`
  (the owner, 14/12).

### At the car — in this order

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
   ... --steps 4 --advance --idle-only`),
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
