# VCDS on this car — the blocks we read, and how to record them

The ECU's own view of the engine comes through VCDS on the OBD socket, and
none of it is on the CAN bus the firmware reads. This file is **our own summary
of the blocks this project uses** and the one recording technique everything
in `open.md` rests on.

⚠ **The label file itself is not kept in this repository and should not be.**
It is Ross-Tech's, part of a commercial product rather than something its owner
publishes openly, so it does not belong in a repository under Apache 2.0 — not
even in `NOTICE`, which is for material whose owners do publish it. **The
tables below are our own notes of what we looked up**, not a copy of theirs.
Anyone with VCDS for this ECU has the file.

The ECU is `06A 906 018` (`06A 906 018 EJ` on the screen), Motronic 5.9.2,
labels `06A-906-018-AQY.LBL`.

**What is inside it** (*a file vendor's listing, not a Bosch or VW
document*, read 20/10/2026, ecufile.net, *BOSCH M5.9.2 0261206327 …
06A906018EJ 1037352075 V04*): Bosch hardware **`0261206327`**, software
**`1037352075`**, version **V04** — the `V04` VCDS prints in every log's
header (*MOTR HS V04*) — flash **AM29F200** (2 Mbit, 256 KB), EEPROM
**24C02**. The part number and the version both match this car, which
is what makes it worth writing down. **No map definition** (damos, XDF,
A2L) for M5.9.2 was found in the open; definitions are sold, and are
tied to one software version (`refuted.md` C33).

**Cylinder numbering.** Cylinder 1 is at the timing-belt end; standing at the
engine, **cylinder 4 is the one at the far right** (*owner*, 28/9/2026). VCDS
numbers the same way, so every cylinder in these groups is the real one. An
observation by eye names its cylinder by this rule — the plug-boot oil of S10
was first recorded counted from the wrong end and corrected on 28/9/2026.

---

## The blocks

| block | what it carries | what it has been used for |
|---|---|---|
| **001** | engine speed · coolant · **lambda control** (−10…+10 %) · basic-setting bits | logged at most captured sessions since 12/10, alone at `32`'s warm idle and through `50`'s queue; **the one group that carries both engine speed (to align on) and the lambda correction**, so it can be logged alone at VCDS's fastest (`open.md` S1, *Around a weak stroke, by cylinder*) |
| **002** | engine speed · load · injection time · **mass air flow** | full-load air and load; b6 of 0x288 is injection time |
| **003** | engine speed · **mass air flow** · throttle angle · ignition advance | mass air flow is not on the CAN bus; the idle advance shows the idle control working. **003.2 is reckoned from the load after the ECU's cap** (register `4E` from `CA90` × engine speed; `ecu/README.md`, *The altitude factor, the throttle model and the cap*; the audit's A008.4): with a load field at 99.5 % in the same log it is the cap's air, not the meter's |
| **004** | engine speed · **ECM supply voltage** (spec 12.0–14.5 V) · coolant · intake air temperature | the ECM's own view of its supply: the voltage-drop tests in `open.md` H4 |
| **006** | engine speed · load · **intake air temperature** · altitude correction factor | the volumetric-efficiency bracket in `docs/firmware/frames.md`; **the only group that shows D's inputs beside the load field** — 006.4 is `C00D`, 100 × (`C00D` − 128) / 128 % (−35.2 % throughout `loop1`, 16/12), 006.3 the intake air `9A` at 1.5 °C a step (two values of `9A` each), so `tools/loadaxis.py` rebuilds D and recovers `A6` (`ecu/README.md`, *The load field*). Logged with 003 as `loop1`; the air at the sensor rose 24 → 58 °C over a 25-minute warm stop |
| **010** | engine speed · **relative load** · throttle · advance | the load reference (0 °C, 1013 hPa) |
| **014** | engine speed · load · **misfire count** · detection state | the idle misfires (S3). **The load field** (014.2, and 002.2, 005.2, 006.2, 010.2 …) is 256 × `A6` / D in the code — the lambda gain maps' load axis `A6` scaled by a moving D, not `A6` (`ecu/README.md`, *The lambda controller*). **Not comparable between days as a load**: D moved from about 117 (`81`, 15/12, *reasoned* from 003) to 95–99 (`loop1`, 16/12) with `C00D`, and within a stop with the intake air. **D is also the cap on the load: a field at 99.5 % is the load cut off at it** (`open.md` H23, *The low state is the load's cap*; `tools/altfactor.py`) |
| **020** | ignition retard of **all four cylinders** in one group | knock control per cylinder (S4); replaces 022 + 023 and frees a slot |
| **022 / 023** | ignition retard per cylinder, 1–2 and 3–4 | the first cylinder-4 log |
| **026** | **knock sensor voltage per cylinder**, *amplifier factor included* | S5. Not the raw signal: the ECU scales each cylinder |
| **032** | lambda adaptations, idle and part load | the rich trim that was the MAF (S9); slightly negative at idle since (`open.md` H16; `refuted.md` C21) |
| **055 / 056** | idle regulator, its adaptation, target idle speed | 055 logged once, on the cold start of 11/9 (`vcds-coldstart-014-055.csv`): regulator −0.46 → −0.08 g/s as the engine warmed, adaptation **−0.73 g/s** throughout, load-state bits `0000`. The cold-start baseline for the sessions of 3–4/10 (`open.md` S3). **In the code** (16/12, `ecu/README.md`, *Who else reads it*): 055.2 is `CEA8` and 055.3 `C4CE`, both centred, and the idle air they correct is multiplied by 128 / the altitude factor after them — the same g/s shown moves 1.45 times the air at a factor of 0.70 or below (`open.md` H23, *What the factor reaches*) |
| **070** | evaporative valve test | TEV OK (27/9, the old valve, lambda deviation 0.0 %; **14/11, the new one: the valve to 23.4 %, the lambda controller to −7.8 %, 0.24 g/s**; **15/11, run by the ECU itself on a drive: 39.1 %, +7.8 %, 0.08 g/s**; **read as a measuring block, field 1 is the ECU's own purge**, *070 on this ECU* below) — the valve opens; whether it seals it cannot show (`refuted.md` A6, `open.md` H16). P0440 stored 6/11 (S21). *This said "purge ruled out" until 6/11.* |
| **100** | readiness bits, OBD status, time since start | all monitors complete |

**Specifications worth quoting, because they turn an observation into a
finding:**

- **Misfires, block 014, are specified `0...5`.** This car reads 12–120. It
  also shows the counter is a *current* count, whatever `(celkovy)` says: 0 to
  5 is not the range of a lifetime total. **In practice the specification
  is zero**: this counter reads mostly in multiples of 12, now and then
  13–17 (every 014 log in `test/fixtures/vcds/`, counted 3/10/2026), and
  its smallest non-zero reading on record is 12 — already outside 0–5. A sister VAG ECU
  says it outright — the AUA's list of blocks and specifications gives
  014 field 3, *Zähler Verbrennungsaussetzer insgesamt*, as **0**, and 015/016
  per cylinder likewise (wiki.a2-freun.de, *J537 – Motorsteuergerät AUA –
  Messwertblöcke und Sollwerte*, read 3/10/2026; a different engine and
  ECU, so supporting evidence, not this car's figure).

- **This ECU has no per-cylinder misfire counters.** Blocks 015 and 016,
  which carry them on other VAG engines, do not exist on this car's ECU
  (*owner*, checked on the car; confirmed again 9/10/2026), and the label
  file defines only 014 in that range. So **no misfire on this car can
  be put to a cylinder by VCDS**. The only per-cylinder readings it has
  are the knock ones — 020 and 022/023 (timing retard) and 026 (knock
  sensor voltage) — and those see the engine under load, not at idle.
  **The bus does name them, since 12/11**: `tools/cylscan.py --vcds LOG
  CAPTURE` puts each rise of 014 at a standing idle to the cylinder of
  the weakest stroke before it — 1,135 rises so far, 80 % on cylinder 3
  since 21/10 (`open.md` S3, *What 014 counts, by cylinder*; *Naming
  the cylinder*). *This said "engine speed on the bus cannot name a
  cylinder either" until then.* It needs a capture beside the log, so
  not a drive with the MFD in. **Set the split against chance** (12/11
  night): the same pick with no rise puts 50 % on 3, so 80 % is a lead
  of 83 to 50, not of 80 to 25. **Off idle**, `tools/drivescan.py
  --vcds LOG CAPTURE` does the same through the whole drive with those
  control windows beside it: 014 counts while crawling as it does
  standing and next to never under load (`open.md`, *Naming the
  cylinder*, *Off idle*).

  **What the number is** — Bosch's patents on misfire detection
  (DE19547058B4, DE19622448B4, DE19814732A1, DE10010459; read 3/10/2026),
  a principle and not this ECU's calibration: the ECU times each crank
  segment, one per firing; from the differences between successive
  segments it computes a roughness (*Laufunruhe*), with slow changes such
  as acceleration compensated; roughness above a threshold that depends on
  engine speed and **load** counts as a misfire; and the counts are summed
  over a window of crank revolutions (1000 in the patents) and reset. So
  014 is **the output of that calculation, not a number of misfired
  combustions**. **Its window, measured 5/11** (all 50 014 logs, 31
  aligned to the bus; `open.md` S3, *What the number is*): **200 crank
  revolutions**, about 15 s at idle, the field reset to zero at each
  window's end — between resets the bus's integrated revolutions are
  k × 200 in 388 of 388 pairs; VW names the 200-revolution window for this
  ECU (SSP 175, English New Beetle edition, pp. 45–47:
  https://www.volkspage.net/technik/ssp/ssp/SSP_175_d2.pdf), the
  catalyst-protection one. **The weight per misfire is 12 at idle below
  about 34 % load, 13 above** (`vcds-step6d-cold-cut-014-001-003.csv`, the
  cut at 35 % load, counts in thirteens), and more with engine speed —
  **the first rise from zero in every log, 14/11: 12 to 1,500 rpm, 12–15
  at 1,500–2,000, 12–16 at 2,000–2,400, 13–19 at 2,400–2,800, 15–19
  above**, so a 16 or an 18 on the road is one misfire; why 12,
  no public source says (a factor the ECU sends the tester is the likeliest
  reading). While detection reads `deaktiv.` the count and the window's
  revolutions freeze. **At a warm idle it reads `aktivováno` 83–100 %
  of the time on every capture but two** — `72` (31 %) and `81`
  (43 %), the two images with the idle's spark 8 steps earlier, where
  it went off in stretches of 1–3 minutes, the advance the same either
  way and the load only loosely lower; the cause is *not known*
  (`open.md` S3, *`81` in the low state*; A005.1). 014's rate is a
  rate over the time it was on: `changecheck.py` prints that share as
  `cover014` beside it. *This said "holds about 3 s here" until 5/11.* **Measured with one cylinder
  dead** (injector cuts at a warm idle of about 800 rpm,
  `vcds-step5-014-055-003.csv` 10/10 and
  `vcds-step5b-warm-014-055-003.csv` 3/11): the field climbs by **72 at
  almost every sample** (0.9 s apart), which is 12 for each of the dead
  cylinder's six missing combustions, and falls back near 1,164–1,188
  to start again. So with a cylinder fully out, one counted combustion
  is 12 (*reasoned* from the two cuts), and the peak of 1,164–1,188 is the
  window's 100 missed combustions (97–99 × 12); a partial burn counts when
  its stroke loses about 19 rpm or more against the one before at 28 %
  load, more at higher load (`open.md` S3, *What it counts*, a fit, 5/11). *Reasoned from it:* a threshold
  that moves with load, and load computed from the MAF, is the likely
  reason the counter's sensitivity changed with the MAF (`refuted.md` A11).

  **What VW says about the same detection on Motronic M5.9** — VW's
  self-study programme *SSP 175, On-Board-Diagnose II, Konstruktion und
  Funktion*, pp. 10 and 50–52 (read 9/10/2026; not kept here, it is VW's).
  M5.9 is this ECU's family, not its calibration:
  - **The fault code needs more than 2 %.** The rate is checked "in
    festgelegten Meßintervallen von 1000 KW-Umdrehungen"; 1.5 times the HC
    limit "entspricht einer Aussetzerrate größer 2 %". A second window of
    200 revolutions, weighted by engine speed and load, watches for a rate
    that damages the converter (the lamp blinks). Codes P0300/16684 and
    P0301–P0304/16685–16688. *Arithmetic:* at 780 rpm, 1000 revolutions
    are 77 s and 2000 firings, so 2 % is about **31 misfires a minute** —
    which is why this car's 014 has never left a code at idle.
  - **The crank wheel is adapted on the overrun**: "Um kleine
    Fehler/Toleranzen am Zahnkranz zu kompensieren, findet während des
    Fahrbetriebes in der Schubphase eine Geberradadaption statt." Detection
    measures the 60-2 wheel through G28 segment by segment, so its tooth
    errors have to be learned first. **Whether a battery disconnect clears
    it on this ECU is not known**; that it is learned only with the fuel
    cut, which here needs ~76–84 °C of coolant and 1,500+ rpm
    (`tools/coastscan.py`), is VW's statement plus this car's bus.
    Bosch's patent on the adaptation (US 6,142,011) stores the values
    from the last run and starts from zero on the very first.
  - **No freeze frame on this ECU** (*owner*, 3/11/2026): a stored code
    carries its status only, not the engine speed or load it was set at.
  - **Rough roads switch it off** for a set time, on a signal from the
    ABS — so a count is suppressed, never invented, by the road.
- **Ignition retard per cylinder, 022/023/020: 0–15 °CA while driving** — from
  VW's repair manual (Golf Mk4, *Motronic injection and ignition system,
  2.0 ltr.*, as transcribed on workshop-manuals.com), which matches this ECU's
  groups field for field.
- **The idle regulator, block 055, is −2.00 to +2.00 g/s**, its learnt
  value **−1.50 to +1.50 g/s**, and the target idle in 056 is 780 rpm.
  (An earlier revision gave the learnt value's top as +0.150, a
  transcription slip.) VW's note on the learnt value: it is *"the amount
  that the idling speed stabilisation has moved away from the prescribed
  average. For a new engine the values lie in the positive range, because
  of the higher friction and in the negative range with an engine that
  has run-in."* Field 4's bits, left to right: A/C compressor on, gear
  engaged, A/C switched on, not relevant. *Source for this and the next
  three bullets: VW's repair manual for this engine, as transcribed on
  workshop-manuals.com — Golf Mk4, Motronic (2.0 ltr. engine),
  Evaluating measured value blocks, display groups 0…9 and 50…69, read
  28/9/2026.*
- **Idle air mass, block 002: 2.0–5.0 g/s**; below 2.0 is *"large amount
  of unmetered air between intake manifold and air mass meter"*. Idle
  injection period 2.0–5.5 ms, engine load 15–35 %.
- **Block 032, the lambda learnt values: idle (additive) and part load
  (multiplicative), each −10.0 to +10.0 %.** Negative means the engine
  ran rich and the ECU takes fuel away. VW's evaluation of **low values**,
  for this engine, in its order: **low at idle with part load normal —
  possible oil dilution**, gone after a motorway drive or an oil change; a
  leaking injector; fuel pressure too high; **the activated charcoal
  filter solenoid valve (N80) permanently open**; the air mass meter; the
  lambda probe heating, or a soiled probe. *High* values point at
  unmetered air, a blocked injector, low fuel pressure. Block 033 field 1
  is the live lambda regulation, −10.0 to +10.0 %, which should swing
  around 0. *Source: VW's repair manual, Golf Mk4, Motronic (2.0 ltr.
  engine), Evaluating measured value blocks, display groups 30…49
  -Lambda regulation-, as transcribed on workshop-manuals.com, read
  25/10/2026.*
- **Fuel pressure** (same manual, *Checking fuel pressure regulator and
  holding pressure*): **about 2.5 bar at idle** with the regulator's vacuum
  hose on, **about 3.0 bar** with it off, and **at least 2.0 bar ten
  minutes after the ignition is switched off**; below that, the pump's
  non-return valve, then the regulator (the return pinched), then the
  O-rings of the rail and the injectors.
- **Block 003 at idle: ignition 0–12 ° BTDC, throttle angle 0–6°.**
- **Blocks 060 and 098 both adapt the throttle** when run under basic
  settings, ignition on, engine not running; the adaptation procedure
  itself (page 24-119) uses **098**. Its zones: ADP state, operating
  condition *Idling*, positioner sender G127 **60.0–90.0 %**, angle 0–6°.
  060 shows the same but G127 as a voltage, 0.0–5.0 V. **VW asks for the
  adaptation after a battery disconnect** as well as after a new J338.
- **Intake air** is specified −45.0 to +108.5 °C.
- **Idle speed**, every block that carries it: 740–820 rpm, target 780
  (050/056).
- **Supply voltage, block 004 field 2: 12.0–14.5 V.**
- **The lambda probes, read 9/11 from the label file** (the owner's copy;
  `CLAUDE.md`, the private artifact *VCDS label 06A-906-018-AQY*):
  **033** field 1 the front loop's live regulation (−10.0 to +10.0 %),
  field 2 **the front probe's voltage (0.00–1.00 V)**; **036** field 1
  **the rear probe's voltage (0.00–1.00 V)**, field 2 its availability
  verdict — **036's title names no basic setting**, so its voltage reads
  as an ordinary measuring block; **037** (basic setting) field 3
  *"Lambda Regulator, klidová perioda"*, −1200 to +1200 ms, the field
  most likely to be the rear probe's correction of the front loop (SSP
  175 p. 28 describes that second loop; *reasoned*, not labelled so);
  **in the ECU's code** (16/12, read in `ecu/m96dis.py`'s listing;
  `ecu/README.md`, *The lambda controller*): 033.1 (and 001.3) is the
  high byte of the controller word, **0.78125 % a count** — the steps
  VCDS shows; 033.2 (and 031.1) the probe byte less 38 at **5 mV a
  count**, the ECU's switching threshold at raw 125, **435 mV** on
  that scale; 037.3 is one rear-loop timing term (`C86D`), the
  field named above;
  **041** the heater resistance of the front (field 1) and rear (field
  3) probe, **6.4–47.5 Ω**, and whether each heater is on — **on this
  car the figure moves one count with the supply** (15/11, `53`: the
  front's 26.8 at 13.2 V and over, 25.5 at 13.0 V and under, in the same
  second), so a step in it at a load is not the heater; **030** both
  probes' status bits (heater on, ready, regulation active), 111 each.
- **036 field 2 as read on this car** (9/11 and 10/11): `R1-S2 vyp.`
  for about the first 75 s from a cold start, then `R1-S2 zap.`, then
  `R1-S2 OK` — after about 7 minutes from 73 °C of coolant on 9/11,
  after about 20 minutes from a cold start on 10/11 (once the 1,500 rpm
  had run), and `OK` throughout a drive. **What the ECU checks between
  `zap.` and `OK` is not known**; the label file names the field only
  the probe's availability.
- ⚠ **020 and 026 are not in this ECU's label file** — it defines 022/023 for
  the retard. They are on Ross-Tech's general list and this ECU answers them
  (both were logged in September 2026), so the fields are read without a
  label and without a specification.

**What is not there, looked up rather than assumed:**

- **No absolute misfire counter and no per-cylinder one.** 014 is the only
  misfire block.
- **No oil temperature.** The label file defines 29 blocks — 001–006, 010,
  014, 022, 023, 030, 032–034, 036, 037, 041, 046, 050, 054–056, 060, 066,
  070, 077, 098–100 — and every temperature in them is coolant (001, 004, 077,
  099, 100), intake air (004, 006) or catalytic converter (034, 046). So
  `OilTemp` on 0x420 cannot be cross-checked against the ECU
  (`docs/firmware/can-decoding.md` question 10).
- **No torque in Nm.** Looked for in 2026 and not there; the scale came from
  the full-throttle plateau instead (`docs/firmware/can-decoding.md`
  question 8).

### 202, 203, 204 — misfire detection's own figures (found 17/12/2026)

Found in the ECU's selector table the night of `85`
(`ecu/README.md`, *Misfire detection*); VCDS labels them only
generically. Logged as `--groups 202 203 204`, or two of them beside
014.

| field | what it is | read on `85` |
|---|---|---|
| **202.1–202.4** | each cylinder's last roughness, cylinders 1 to 4, signed; VCDS shows it in "/s" | ±2 to ±4 at a warm idle |
| **203.1** | the crank wheel's residual | 0.0004 unlearnt |
| **203.2** | a count that runs down while the wheel is learnt | 317 unlearnt, 0 learnt |
| **204.1** | **what is learnt**, eight binary digits: the high four the bands of engine speed — **the fifth digit from the right is the idle's band, 1,520–2,520 rpm** — the low four a state that flickers and is no band | `00000000` after a write; `00000001` and `00000010` coming and going, then `00010001` (the band learnt, 441.8 s into the log on the way home), `00110001` |
| **204.2–204.4** | the segment corrections, °crank | −0.039, 0.000, 0.000 unlearnt |

**After every ECU write 204.1 reads `00000000` and 014 counts nothing
that means anything** until the wheel is learnt on the overrun (4th or
5th gear from about 2,700 to under 1,500 rpm, no pedal, clutch or
brake, a few times): read 204.1 before reading 014, **and read its
fifth digit from the right** (`xxx1xxxx`; the code tests bit 0 of
`C012`, which 204.1 shows shifted four places — the audit's A011.5;
a `00000001` is not a learnt band). A stop is scored for 014 only
where that digit stood before it. What the low four digits and the
fields of 203 mean beyond this is not known.

**202 names the cylinders with no injector unplugged** (17/12/2026,
at *the owner's* question; `tools/name202.py`). The ECU knows each
cylinder from the camshaft, so 202's fields are cylinders 1 to 4 by
name, where the bus gives every stroke and no name. Each field set
against the bus' step of its cylinder's last stroke before the sample
(`cylscan.py`'s strokes), for each of the four ways to name them and
every clock offset within ±4 s in hundredths: on `85`'s minute of 202
(67 samples, 0.9 s apart, seven minutes after the cut of injector 4)
**the cut's naming reads r −0.48 at +3.21 s — 202.1 −0.49, 202.2
−0.46, 202.3 −0.50, 202.4 −0.39, a slow stroke a positive roughness —
and no other naming goes under −0.20**; each half of the minute alone
picks the same naming on the same clock (r −0.46 at +3.25 s and −0.57
at +3.20 s) though neither half passes the two limits by itself (its
runner-up at −0.28 and −0.26; *as first written*: "−0.33, −0.56").
The same search on eight wrong minutes
of the same stop finds nothing under −0.25, and its two best namings
within 0.07 of each other. A name is accepted at −0.30 or under with
every other naming above −0.25 (`NAMED_R`, `CLEAR_R` — decisions on
this one minute). **One log, with the wheel unlearnt** (203.2 at 317):
what 202 reads once the wheel is learnt is *not known*. The window is
narrow (r under −0.30 over 0.12 s of offset; one stroke is 0.037 s),
so the search is the method, not the header's clock. **To log it**:
`--groups 202 203 204 --seconds 120` in the warm stop, the capture
running, **in the same unbroken idle as the minutes it is to name**;
202's means alone do not name (−2.4, +0.9, −0.9, −1.5 on
`85`, no cylinder's level in them). **A naming is taken only when
the two halves agree and the crank wheel's pair does not speak
against it, and it is then bound to its run** (`name202.py --bind`,
`cylscan.NAMED_202`; `plan.md` Part 2, *202 in place of the cut*):
from `76` on no run is named by its strongest stroke.

## Basic settings: the verdict blocks

**034, 037, 046, 060, 070, 098 and 099 are *basic setting* blocks** (036 is
listed with them until 9/11; its title in the label file names no basic
setting, and its first field is the rear probe's voltage): they
run a routine and report a verdict rather than a state. The catalytic
converter temperature in them is a **gate** that has to be met before the
verdict means anything, not a reading to interpret.

| block | tests | gates | answer |
|---|---|---|---|
| **034** | pre-cat oxygen sensor ageing | 2200–2800 rpm, cat ≥ 352 °C, period ≤ 2.2 s | `B1-S1 OK` / `not OK` |
| **046** | catalytic converter conversion | 2800–3200 rpm, cat ≥ 352 °C, amplitude 0.00–0.55 | `CatConvB1 OK` / `not OK` |
| **036 / 037** | post-cat sensor availability and response | 037 wants 15–35 % load | `B1-S2 OK`, `Sys. OK` |

On 24/9/2026, at a hot idle, every one of them reported OK at once, with no
rpm hold needed.

**070 on this ECU** (14/11, `51`; the owner's clicks, the album's films
of the screen). Its four fields: the valve's opening in %, the lambda
controller's deviation in %, the flow in g/s, the verdict. A run takes
about 20 s: `test běží` with the fields at zero for some ten seconds,
then the valve stepped open — 2.0, 3.5, 6.3, 18.4, 23.4 % at two-second
looks — the controller following (−3.9, then −7.8 %) and the flow 0.10,
0.24 g/s, `TEV OK`, and the valve closing with the last figures kept.
- **001 field 4 at `111111` is not its whole gate.** At the first warm
  stop (coolant 94–99 °C, field 4 `111111`, the A/C off) 070 showed
  `Test OFF` at every try for half an hour — after login 01283, a
  restart and the A/C on and off — while 034, 036 and 037 ran. After a
  fill it ran at the first try. **The tank was on its reserve before**
  (0x320: 5–6 l indicated, the reserve lamp's bit set) **and at 51 l
  after**. *Reasoned, not from a source*: a fuel-level condition on the
  test, which this project's label notes do not name; one day.
- **It runs once.** Started again two and four minutes later, the
  screen showed the first run's figures with the valve at 0.0 %, and
  the bus showed no second purge (the fuel counter's rate did not dip,
  where the first run took 8 % off it for 40 s). Whether a key cycle
  re-arms it was not tried.
- **As a measuring block field 1 lives; fields 2–4 are the test's**
  (15/11, `52`, 014 070 004 logged through a whole drive, nothing
  clicked; `open.md` S1, *The second drive on the new N80*). **Field 1
  is the ECU's own purge**: zero cold, first off zero at 63 °C of
  coolant (to 3.9 % at a cold idle), on the warm road in bursts up to
  99.6 %, and at a warm standing idle in phases — a ramp from zero to
  about 20 % over 100 s, held there for up to 8½ minutes, shut within
  a quarter of a minute, 2½ minutes shut between two. **Fields 2–4
  stay at zero and `test vyp.` until the ECU runs the test by
  itself** — 15/11 at a standing idle on the way, coolant 91.5–93 °C:
  `test běží` for 17 s, the valve stepped to 39.1 %, the controller to
  +7.8 %, 0.08 g/s, `TEV OK`; a try two minutes earlier ended when the
  car moved off — **and then keep that run's figures to the end of the
  log**. **On the bus the purge is b7 at a standing idle**: 29.0 with
  the valve shut, 24.3 with it over 15 % open (r −0.92). *The owner's
  guess* (14/11 night) that the ECU's own purge needs what the test
  needs, 001 field 4, was not read: 001 was not logged beside it.
  Until 15/11 this entry said the block had not been read this way.
- **On the bus** a basic setting is 0x480 b1 bit 5 (the ECU cutting the
  A/C compressor, `docs/firmware/can-decoding.md`): set from the moment
  a group is engaged in basic settings, whether or not its test starts.

**Basic settings is not the output test**, and the two are easy to confuse.
`Akční členy` steps through actuators with START/DALŠÍ with the engine
stopped. Basic settings is the **`Přepnout na základní nastavení`** button
inside `Měřené hodnoty`, takes a group number, and runs whatever that group
defines (VAG-COM manual §5.2 and §5.3); some need the engine running.

---

## Recording VCDS and the CAN bus together

**Do not try to align the two in time. Match them on engine speed.** Engine
speed is on the bus (0x280 b2–b3) and in almost every VCDS group, so the
VCDS log can be slid against the capture until the two engine-speed traces
agree. The offset with the smallest mean |Δrpm| is the alignment; on the
24/9 drives it came out at 207.6 s and 802.3 s with a mean error of
23–36 rpm, and on the cold start at 129.3 s with 19.1 rpm RMS. No clocks
have to agree.

⚠ **Not for a log taken wholly at a standing idle** (12/11 evening, `50`):
VCDS reads the idle as 760 or 800 rpm, and a flat trace fits anywhere —
003 at the last stop fitted five and a half minutes late with the same
error as in its place, and 001's queue log missed `cutscan.align()`'s
40 rpm bound altogether. **Set such a log by the clock in its header**:
a driving log of the same session gives the capture's start as its header's
time less its offset (16:19:07.5 on 12/11, from two logs to 0.05 s), and
the standing log is then trimmed within a few seconds on engine speed.
**The trim, to 0.05 s** (29/11, `tools/weakcontext.py`'s `trim`): VCDS
reads the idle in steps of 40 rpm (10 in 055), and where the true speed
sits near a step's edge the step flips with the 0.8 Hz swing, so its
correlation with the bus's speed averaged over a cycle peaks sharply
within a few seconds of the header's whole second — on `55`'s petrol
station, a driving log whose answer is known, 0.05 s from the alignment
on the whole drive (r 0.74, against about 0.4 at 0.3 s either side);
`49`'s stop comes to 2,255.5 s and `55`'s house stop to +5,208.45.
`cylscan.py --vcds LOG --offset S` takes the offset so found (26/11,
`55`: the house stop's 014 001 003 aligned 2.6 s out on engine speed,
which put half its rises on 1 and 4; at +5,208.2 s from the headers, 15
of 18 on 3); without `--offset` it aligns on engine speed, which holds
only for a log with driving in it.

⚠ **A capture's clock is short by whole minutes after a key-off of more
than a minute** (14/11, `51`): the adapter's timestamp wraps every
60.001 s, and with the bus silent the wraps in between are lost — the
fill's 291.7 s read 51.7 s. The driving logs find it: those before the
fill put the capture's start at 16:39:21, those after at 16:43:21, 240 s
apart. **Give every log of a session its own offset**, and correct any
clock time taken from capture time after such a gap
(`test/fixtures/README.md`, `51`'s row).

- **The two tools do not interfere.** VCDS is on the OBD socket and this
  engine diagnoses over K-line; the USBtin is on the CAN pair at the cluster,
  in listen-only mode.
- **Log to a file, and choose three groups that include engine speed.**
  VCDS reads the groups one after another, about 0.3 s apart, so a sample in
  one group sits that far from the next group's. That blurs a transient,
  not a steady hold.
- **The ECU answers about 3.35 blocks a second, and that is all there is.**
  Measured off every log in `test/fixtures/vcds/` (11/10): one group alone
  ran 3.36 rows/s (`vcds-sessionA2-004.csv`), two groups 1.67 rows/s, three
  1.11 — the same 3.35 blocks/s every time, divided among the groups. So a
  group read **alone** comes three times as often as one of three, and that
  is the only speed-up available. What does not help, and why:
  - **VCDS's *Turbo* button** is for engine ECUs on KWP-2000, CAN or UDS
    (Ross-Tech, *Advanced Measuring Blocks*). This one is KWP-1281 on
    K-line, where Ross-Tech states the ceiling is in the ECU's firmware —
    "about 3.5 samples per second when running a single group" on some
    ECUs. Ours is one of those.
  - **Shortening the protocol timing** (*Options*, `Blk Int` down to 25)
    is reported on forums to gain a little and to make some ECUs drop the
    link. It cannot pass the ECU's own ceiling; not worth losing a session
    to.
  - **A change inside the ECU** — a flag, a remapped CAN frame carrying
    lambda — would mean reading and rewriting its flash. Nobody publishes
    an open tool or a map definition for Motronic M5.9.2 (NefMoto's flasher
    covers ME7, Simos 3 and EDC15), forum posts say an M5 file comes out
    only by desoldering the chip, and a mistake leaves the car without an
    engine ECU. **Decided against (11/10).**
  - So a faster lambda is a **separate measurement**, not a faster VCDS:
    the scope on the probe signal or a wideband in the blanked boss,
    `refuted.md` C32 (H11, settled 1/12).
- **For a single quantity at speed, log one group that carries engine
  speed** — 001 has engine speed and the lambda correction together, so it
  aligns to the capture by itself; 033 has no engine speed and cannot be
  aligned on its own.
- **Check that the log is still running after the engine catches.** VCDS has
  lost the ECU during cranking twice and does not recover on its own. The
  cold start of 11/9 lost its first 86 s of running to it.
- **For a steady measurement, hold the engine speed 10–15 s per point**, in
  neutral, handbrake on. Two holds at the same speed with a different load
  (A/C off and on) are the only way to tell a quantity that tracks load from
  one that tracks speed.
- **Note the oil temperature** off the display beside every session. Nothing
  about the idle compares without it. With the display out, the capture
  has it: `tools/oilwatch.py` reads the capture file while it is being
  written, in a second window, and beeps when an idle is due in its band
  and when it has been long enough.

The CSV files are in `test/fixtures/vcds/`, described in
`test/fixtures/README.md`.

## VW's repair manual — where the specifications come from

The VW specifications quoted in these documents are read from **VW's repair
manual for this engine as transcribed on workshop-manuals.com** — free,
public, HTML only, a third-party transcription rather than VW's own
document, and so far consistent with this ECU field for field. The
official source is VW's paid **erWin** portal. The pages used:

- [Idling check](https://workshop-manuals.com/volkswagen/golf-mk4/power_unit/motronic_injection_and_ignition_system_(2.0_ltr._engine)/mixture_preparation_system_electronic_inj.gas/checking_functions/idling_check/)
- [Evaluating measured value blocks, display groups 0…9](https://workshop-manuals.com/volkswagen/golf-mk4/power_unit/motronic_injection_and_ignition_system_(2.0_ltr._engine)/self_diagnosis_v.a.g_inspection_service/evaluating_measured_value_blocks_display_groups_0...9_-basic_functions-/)
- [Evaluating measured value blocks, display groups 50…69](https://workshop-manuals.com/volkswagen/golf-mk4/power_unit/motronic_injection_and_ignition_system_(2.0_ltr._engine)/self_diagnosis_v.a.g_inspection_service/evaluating_measured_value_blocks_display_groups_50...69_-speed_regulation-/) — 055, 056, 060, 098
- [Adapting engine control unit to throttle valve control part](https://workshop-manuals.com/volkswagen/golf-mk4/power_unit/motronic_injection_and_ignition_system_(2.0_ltr._engine)/mixture_preparation_system_electronic_inj.gas/engine_control_unit/adapting_engine_control_unit_to_throttle_valve_control_part/) — page 24-119
- [Checking throttle valve control part](https://workshop-manuals.com/volkswagen/golf-mk4/power_unit/motronic_injection_and_ignition_system_(2.0_ltr._engine)/mixture_preparation_system_electronic_inj.gas/checking_components/checking_throttle_valve_control_part)
- [Adjusting throttle cable](https://workshop-manuals.com/volkswagen/golf-mk4/engine/4-cyl._injection_engine_(2.0_ltr.)_mechanics/fuel_supply_gas_operation/accelerator_mechanism/adjusting_throttle_cable/)

Every page has `<` / `>` links to the neighbouring chapters, which is the
quickest way through the rest of the manual.
