# The idle log — chasing a rough idle and misfires on a VW 2.0 AQY

**A diary of one investigation, kept for the owner looking back and for
anyone with the same engine and the same complaint.** The forums hold many
threads about an AQY that idles unevenly and counts misfires, and most of
them end unresolved (`open.md`, *What the forums say about this idle*). This
one records what was done to the car, what was tested, what changed after —
and, just as much, **what nobody can say for sure a repair achieved**.

It covers the two symptoms that matter here, **S1** (the idle is unsettled)
and **S3** (the ECU counts misfires at idle). Other faults appear only where
they crossed this path. Where things stand **now** is `open.md`; what comes
next is `plan.md`; what was settled against is `refuted.md`; the car's
service record is `vehicle-history.md`. This file is the story between
them, kept current until the idle is fixed — then it stays, as reference.

**How to read it.** One entry per day, or per job where a day held two.
Every entry opens with the same three lines, and a line that would be
empty is left out:

- **Repairs** — what was changed, fitted, adjusted or added on the car;
- **Tests** — what was only tested, read or recorded;
- **Changes after** — what moved afterwards, split into *measured*, *felt*
  (the owner's impression, nothing behind it) and *not known*.

The detail follows, short. Analysis and questions that only re-read
earlier data are not entries: their findings belong to the symptom in
`open.md`. ⚠ **A repair followed by a better idle is not proof that the
repair fixed it** — several were done together, adaptations were reset
along the way, and the instruments changed twice.

*All dates are 2026. Condensed 20/10/2026 (the full version is
`git show d327332:docs/engine-health/idle-log.md`) and restructured
28/10/2026 into the three lines above (the version before is
`git show c3d8760:docs/engine-health/idle-log.md`).*

---

## What is being chased, in one picture

![One idle dip](dip-profile.svg)

*Added 11/10/2026, at the owner's request.* At a warm standing idle, every
few seconds, **the engine speed falls by twenty-odd rpm in two strokes and
climbs back in about a fifth of a second.** The picture is the average of
four hundred of them, read off the CAN bus (`open.md` S1).

1. **Half a second before**, the idle has crept a few rpm high and the ECU
   takes about one per cent of air and fuel away.
2. **Then one combustion fails or nearly fails**; the crank loses speed over
   two strokes.
3. **The ECU adds fuel, air and advance at once**; the idle is back within
   about five strokes.

**The ECU regulates correctly; the engine has lost the margin** to absorb a
charge one per cent smaller than usual. Where it went is the open question.
*Read again 29/11 with every stroke on its cylinder (the next picture): the
creep and the trim of step 1 are the last engine cycle, 0.1–0.2 s, and
nothing moves in the seconds before it.*

## Around a weak stroke, in one picture

![Around a weak stroke](weak-stroke-context.svg)

*Added 29/11/2026, at the owner's request; drawn by
`tools/weakcontext.py --svg`.* The source is `open.md` S1, *Around a weak
stroke, by cylinder*.
The owner's question: with every stroke named, what do the bus and VCDS
show in the seconds before and after a weak stroke — and how far ahead does
anything move? Each line is the mean of 2,321 weak strokes on cylinder 3
(red) or 1,448 on 1, 4 and 2 (blue), warm standing idle, `19`–`55`, **less
random moments**: zero is "no different from any other moment".

1. **Six seconds to half a second before: nothing moves.** Cylinder 3 does
   not weaken ahead of its weak stroke, and the air, the throttle, the idle
   regulator, the lambda controller and the advance hold still. Only a
   background: the charge a few tenths of a per cent smaller — after the
   stroke as much as before, so a state the weak strokes come in, not a
   warning.
2. **The last cycle**: the engine runs about 3 rpm fast, and the ECU takes
   torque and half a per cent of fuel away — the "one per cent" above. On
   every cylinder alike, a stroke three or four after a strong one is
   weaker (the bottom panel: k = −4 high, then the weak one); a weak stroke
   on 3 is four times as likely after its own stroke a cycle before was
   strong. The ECU's spark — 003's advance follows engine speed at about
   −0.2° per rpm — not cylinder 3's own; 3 is the one that fails because
   it sits nearest its edge.
3. **The catch**: +1° of advance and the next strokes stronger within
   0.3 s; the air does not answer a single stroke.

**So what makes 3 the weak one does not change in the seconds before each
weak stroke**; it is read in 3's floor and swell, over minutes. The red
and blue lines lie on each other: whatever tips a weak stroke tips any
cylinder's, and 3 has three in five of them.

## What the idle is made of, in one picture

![What IdleHealth is made of](idlehealth-parts.svg)

*Added 17/11/2026, at the owner's request; the source is `open.md` S1,
under the heading of the same name.* The idle is **two things on top of each
other, and a third that is not the engine at all**. Of a typical warm
`IdleHealth` of about 68:

1. **The crank wheel, about 8.** The toothed wheel the ECU reads engine
   speed from makes cylinders 1 and 4 read 1.7 rpm low at idle and 2 and
   3 high. No combustion is in it; every engine with this wheel shows it
   on the display, and no repair can lower it.
2. **B — cylinder 3, about 22**, and a few more inside the rest. Cylinder
   3 gives less than the others at every warm idle since at least
   August: a floor of about −6 to −9 % of a stroke that swells over
   minutes to −20 to −28 % and falls back. Its weak strokes are **the
   misfires group 014 counts** — 80 % of them are 3's over the last 30 days (to 16/12, `55`–`82`: 3 80, 4 9, 1 4, 2 7 %; `66` none, the reset's; `changecheck.py share014`; the fuel factor's `76` and `78`, 3 fed, are not in it — nothing names their stops, and by the crank wheel's pair their rises went to pair 1/4). This is list B
   in `open.md`; fixed, the grade would drop to roughly 38–46
   (*reasoned*).
3. **A — the common part, about 38.** A small unevenness on all four
   cylinders, 2.6–3.2 rpm rms a stroke at every warm idle since 24/9,
   moved only by a load, the provider's gas and temperature, never by a
   repair. 014 does not count it. This is list A; whether a healthy AQY
   has less is not known (H0). **About 4 of it is the bus's own
   measurement noise**; the rest is the flame varying from stroke to
   stroke, which the provider's gas took almost entirely (17/11).

**Cylinder by cylinder** (17/11, *the owner's request*;
`cylinders-share.svg`; the source is `open.md` S1, *Every stroke named*
and *The common part by cylinder*). Two different things are read per
cylinder:

![What each cylinder gives, and how much it wobbles](cylinders-share.svg)

- **What each gives** (*redrawn 18/11 at the owner's request*: it
  showed 3's mean over each period, which moves with how much of a stop
  was floor and how much swell; now capture by capture against the mean
  of 1, 2 and 4, the events that moved something named under the axis;
  1, 2 and 4 over every warm window, **3's floor and 3's swell drawn
  apart**; `swellscan.py --series --csv`, warm, the A/C off, the median
  window; the provider's gas, 9/11, at the right). **3's floor −8 to
  −12 %, its swell −20 to −27 %, both steady since September**; before
  3/11 3 was almost never on its floor (above −10 % against the four),
  so only its swell shows there. **4 was −15 % on the old MAF, −5 to
  −10 % through October and level since the VW leads (21/10)**; 1 and 2
  wander a few per cent about each other — each cylinder a floor of its
  own (`open.md`, list A). On the provider's gas 3 −17, 4 −3, 1 and 2
  +1 to +2 %: the gas calmed the common part, not 3's deficit. What a
  healthy cylinder gives is not known.
- **How much each wobbles** stroke to stroke about its own mean (the
  common part): **3 > 4 ≈ 1 > 2 at every capture**, the order of the
  cold weak strokes and nearly of the deposit; stable since
  mid-October, 4 the one that came down. The provider's gas took most
  of it on all four and kept the order.

The three do not add exactly: the grade counts the steps above a
dead-band, so a smaller common part also makes 3's deficit count less —
**the provider's gas made 14–29 with 3 still 9–13 % short** (9/11).
S1 closes under 30 (*the owner*, 12/11): that needs B gone and most of
A, since the wheel's 8 stays.

---

## The car, the symptoms, and the instruments

**The car.** VW New Beetle, 2.0 l **AQY** (85 kW), ECU `06A 906 018`,
model year 2000, bought in 9/2017 at 126,200 km and driven little since.
**Remapped in 6/2018**, described by the owner as mild; the tuner kept the
original (*owner*, 13/10). The engine warning lamp had been masked by a
previous owner and was restored in 2017.

**S1 — the unsettled idle.** At a standstill the engine speed dips by 20–45
rpm every few seconds and recovers in about a quarter of a second. Felt from
the seat. Roughest cold, calmer as the oil warms, calmest hot *(until
9/10/2026 this said "worst at about 71–85 °C of oil"; that peak was 014's,
not engine speed's)*. A reading without the oil temperature beside it
compares with nothing.

**S3 — misfires counted at idle.** VCDS group **014** field 3:
- a **current count** held about 3 s, not a lifetime total, despite its label;
- it **moves in steps of 12**;
- the label file specifies **0–5**; this car reads 12–120;
- it reads `deaktiv.` below about 20 % load — right at the hot idle;
- **what it counts changes with the air measurement and the adaptations**.
  **A yes/no witness, not a ruler.**

**The instruments.**
- **VCDS**: 014, 003, 055 (learned idle air), 032 (lambda adaptations), knock groups.
- **A CAN capture** (USBtin, listen only, the adapter's timestamps) —
  engine speed once per 180° of crank, one value per firing.
- **`IdleHealth`**, the mean firing-to-firing change of engine speed × 50,
  on the display and recomputed from captures; lower is smoother. **Its 100
  is two recordings on the old parts**: the 60 s warm idle of 11/8 at 85 °C
  of oil (`09`) and the five-minute cold warm-up of 11/9 (`18`), both 106 on
  this scale. And **dips ≥ 20 rpm a minute** (`tools/idledips.py`).
  **Neither reproduces 014** (`docs/firmware/can-decoding.md` question 11).

---

## Before September 2026 — the history

- **1/2018** — fault memory (`photos/vcds-faults-2018-01.png`): **16824 /
  P0440, EVAP**, intermittent; not seen again until 6/11/2026 (below).
- **5/2019** — fault memory (`photos/vcds-faults-2019-05.png`): **P0172 too
  rich, P0300, P0304 cylinder 4**, all intermittent and stored only above a
  2 % misfire rate (`vcds.md`). Not seen again until 24/10/2026. What made
  2019 rich is not known *(this blamed the MAF until 11/10/2026; that MAF
  read near zero in August — `refuted.md` C2)*.
- **12/2017** — fuel filter changed; the old one corroded and leaking, dark
  cloudy fuel in it. **6/2018** — remap. The fuel tank was replaced at some
  unknown point.
- **For years** the idle stumbled and the cold start was poor.
- **6/2026** — new ignition coil, after a misfire under full load (gone since).
- **About 6/2026** (*owner*, recalled 16/10): **every start ran on three
  cylinders** at first, on fuel about three years old (`refuted.md` A14);
  gone with fresh fuel. Which cylinder is not known. Throttle body
  inspected: clean.
- **6/2026** — new fuel pressure regulator (*owner*, 25/10/2026; *this
  said 7/2026 until then*).
- **7/2026** — MAF connector cleaned. **The bad cold starts went for
  about two weeks after it, then came back** (*owner*, recalled
  15/11/2026).
- **Summer 2026** — heater replaced; **battery off more than a week**, every
  adaptation restarted. A secondary-air hose torn off in the work (P0411,
  11/8) and refitted.
- **11/8** — the first captures (`09`, `11`, `12`). Hot idle **43–48** (29
  with the A/C on); at 85 °C of oil 15 dips a minute. *This line also
  carried 032 −4.7 / +1.6 %; the owner's photo dates that reading 10/9,
  not 11/8.*
- **20/8, 7:49** — 032 **−5.5 / 0.0 %**; 001 at the same idle 760 rpm,
  coolant 94.5 °C, regulation +0.8 % (`photos/vcds-001-032-2026-08-20.jpg`,
  found by the owner in the album 25/10). Two months on the oil of 15/6,
  before any of the captures' cold idles.
- **6–9/2026, how the car was used** (*owner*, 25/10): still unregistered,
  so **many short cold runs**: started in the garden and left idling while
  he and his son sat in it, now and then moved a little on the property.
  Next to no road driving between the oil change and September.

**The picture then:** a leaking injector.

---

## 10/9 — the converter replaced

- **Repairs:** the exhaust from the flex pipe back, by a garage.
- **Changes after:**
  - *measured:* 032 **−4.7 / +1.6 %** at 17:49 (`photos/vcds-032-2026-09-10.jpg`)
    — on cells that mostly still held what was learnt on the old exhaust.

The converter of 10/2017 was **completely blocked, cracked outside, one
chamber burned through** — raw fuel burning in it, i.e. misfires. **The
one hard fact of the investigation.**

## 11/9 — a cold start recorded, on the old parts

- **Tests:** a cold start captured (`18_coldstart_z1`), VCDS 014 + 055.

**1.24 s of cranking, first firing at 451 rpm, a fall to 311 rpm, nearly
died.** The dips and the 014 increments were the same events (all seven
beside a dip, p = 0.023); no single cylinder dominated (`refuted.md` A5);
014 up to 36 at the cold idle.

## 17/9 — plugs and leads, compression

- **Repairs:** new plugs and NGK leads, at a garage.
- **Tests:** compression.
- **Changes after:**
  - *felt:* the idle a little calmer (*owner*);
  - *measured:* nothing measured it (`refuted.md` C12).

**Compression 12 bar, even on all four** (`refuted.md` A4). The old plugs
were worn out after about 1,500 km, one visibly worse — which cylinder is
not known.

## 23/9 — new injectors and fuel filter

- **Repairs:** four new Bosch injectors (the same part), a new fuel filter,
  the lines flushed; battery off.
- **Changes after:**
  - *measured:* no codes;
  - *felt:* the idle "not fundamentally different";
  - *not known:* the old injectors were never leak-tested.

Clear petrol throughout. ⚠ **Three of the four sat about 1 mm proud** of
their bores until 1/10: fitted already clipped into the rail, then the rail
pushed down; cylinder 4 was home. An old injector tried alone clicked fully
home in every bore. The manifold-end O-ring is the seal against the intake
(`open.md` H3).

## 24/9 — the MAF replaced

- **Repairs:** the MAF, genuine VW `06A 906 461 A` (afternoon; the 2018
  unit kept, since thrown away, *owner*, 28/11).
- **Tests:** a drive on all the new parts in the morning (`19`); 032 before
  and after.
- **Changes after:**
  - *measured:* 032 **−16.4 / −13.3 % → −3.1 / +4.7 %**, the air-to-fuel
    ratio back to August's; standstill dips **down 51–65 %** in every oil
    band; **014 counted more** at the hot idle, five to fifty times more per
    dip (`refuted.md` A11) — the counter, not the engine;
  - *felt:* the morning drive pulled better; the misfires stayed;
  - *not known:* since when the old MAF over-read.

In the morning the air per commanded fuel was up 14–45 % on August: **the
old MAF was over-reading**, about a third high on the hot idle after the
pulls (`refuted.md` C2). **Confident: the rich trim was the MAF.** For
anyone else: do not compare 014 across a MAF change.

The new MAF's connector points forward, as on the 2018 unit; flow direction
right; the harness not clipped in, **left as it is** (*owner's decision*,
3/10).

## 25–27/9 — testing everything cheap

- **Tests:** the table below.

| test | result |
|---|---|
| knock retard (022/023), 026 | none at idle (`refuted.md` A10); cylinder 4 retards at higher speeds (`open.md` S4/S5) |
| secondary-air valve, N112 hoses pulled at idle | valve seals; no change in `IdleHealth` (A8) |
| evaporative purge (070) | OK (A6) |
| coil connector, earths, voltages under load | no gross fault (`open.md` H4) |
| **spray test, warm idle**: front hoses, MAF-to-throttle hose | **no change**; back of the intake, injector seats, throttle joints **not** sprayed |
| loads on at idle (A/C, lights, blower) | **`IdleHealth` 70–80 → 35–50** |
| filler cap off at idle | audibly slightly worse |
| oil at the back of the head, smoke, a possible hiss | new symptoms: the cover gasket (S10, `refuted.md` D5), the hiss (S11) |
| injectors looked at, 27/9 | three of four proud (23/9) |

**The picture at 27/9:** a small unmetered air leak (the proud injector
seats, the back of the intake, the breather). Never proven.

## 1–2/10 — the valve cover, throttle and breather job

- **Repairs:** injectors refitted one by one, all four home (rail at
  10 Nm; cylinder 2's manifold-end O-ring, found pinched, replaced by
  one off an old injector — *this said only "cylinder 2's O-ring
  replaced" until the owner's account of 15/11*: the rail-end rings are
  new on all four, the manifold-end ones those supplied on the new
  injectors on 1, 3 and 4); new valve cover gasket (⚠ the
  wrong part, 3/10); new upper plenum gasket; new crankcase breather (Febi
  `32452`), a new ring `100690` in the old filler cap; new throttle body
  (Pierburg `7.03703.13.0`); the vacuum elbow replaced by a longer hose;
  the throttle cable's slack taken up; battery off, every adaptation from
  zero.
- **Tests:** leads about 6 kΩ each, injector windings 15.9 Ω each; 098
  *ADP OK* (10.4°, 59.2 %); 054 5.6° at rest, 91.1° on the floor; the
  ignition-on routine still 20 s; a check start standing, part-warm
  (`vcds/vcds-postrepair-checkstart-003-014-055.csv`).
- **Changes after:**
  - *measured:* at the check start the idle as `19`'s (794 against 798
    rpm, air 3.96 against 4.28 g/s); 014 counted 13 twice, then nothing;
    `IdleHealth` 57 at its lowest that evening, every load on, fresh
    adaptations; no leaks, no hiss;
  - *not known:* one job by the owner's decision, **so no improvement can
    be put down to one part**.

**Found:** the old breather **loose on a ring flowed out of shape**
(`refuted.md` A15), the patch on its body original (C15); **six of eight
cover nuts loose by hand** over a gasket gone hard, almost like plastic
(D5); the vacuum elbow hard; the old throttle's idle switch silent, its
idle-stop face **worn 1–2 mm** (`open.md` H8). Sound: both plenum gaskets,
the June throttle gasket, the plenum face, the rear hoses, every injector
connector; no emulsion. The 20 s routine closed S13 (`refuted.md` D7, C16).
A ticking at the timing-belt end went once the belt cover was refitted.

## 3/10 — the cover leaks

- **Tests:** session A — a cold start after 27 h, a warm-up drive, warm and
  hot stops.
- **Changes after** (of 1–2/10):
  - *measured:* **014 still counted**, 16–17 a minute at 57–92 °C of oil;
    engine speed mixed — as rough or rougher in the middle band, smoother
    at the one hot stop (about a minute); the start clean, 0.77 s;
  - *not known:* how much of the counting was the hole below.

**The new cover gasket leaked a stream of oil** at cylinder 4's end, about
20 minutes in, down to the coil (`photos/cover-leak-2026-10-03-*.jpg`);
about 0.5 l topped up. Cover off that night: Elring `325.070` is **a gasket
for another engine** (AZJ, BER, AZG, AEG), with **an open arch leaving a
hole about 1 cm across into the crankcase** where the old one had a solid
ribbed half-moon (`refuted.md` C17, D5). About a litre had run down to the
driveshaft.

## 4/10 — the right gasket, then two sessions

- **Repairs:** the right cover gasket, Elring `915.653` (solid half-moons,
  metal sleeves); the plenum back on; battery off and 098.
- **Tests:** session A on fresh adaptations; the MAF wiggle test; session B
  in the afternoon after a cool-down to 47 °C of oil.
- **Changes after:**
  - *measured:* **the joint stayed dry**; **014 zero at both warm stops of
    session A — the first time ever**; hot `IdleHealth` 60–72, 4.4 dips a
    minute; 032 −0.8 / +2.3 %; **after five minutes of hard driving 014
    counted at every idle**, and in session B again from the start;
  - *felt:* calmer in session A; the belt noise gone (most likely the belt
    rubbing a cover that sat low on the wrong gasket);
  - *not known:* whether the gasket did anything for 014.

The MAF wiggle test found nothing (003 3.06–3.54 g/s against 2.92–4.03
before, 014 already counting): the contact is sound. About 1 l of oil
topped up in all. **Together** (`refuted.md` C19): 014 followed **055's
learned idle air value** — quiet above about −0.93 g/s, counting from −0.95
on, warm or cold.

| change | sure it helped? |
|---|---|
| the MAF, 24/9 | **yes** — the rich trim, and smoother engine speed |
| the job of 1–2/10 | **not shown** — both calm hot stops were on fresh adaptations, and on settled ones the hot idle is back where the MAF left it |
| the right gasket, 4/10 | **for the oil, yes**; for 014 **not shown** |
| plugs, leads, injectors, coil | did not fix the idle; the old injectors probably caused the bad cold start, which is gone. The cold burble came back warm on 4/10 (`open.md` S14) |

**`IdleHealth` against its own 100:**

| state | before the repairs | 24/9, new MAF | 3/10 | 4/10 |
|---|---|---|---|---|
| middle band, ~77–87 °C of oil | **106 (`09`, 11/8)** | 84 | 111 | **98** (A), **107** (B) |
| cold idle, first five minutes | **108 (`18`, 11/9)** | — | — | **121** (A) |
| hot, ~97 °C | 48 (`11`, a 22 s hold) | 92 | — | **72** (A) |

Against its own 100 the idle had not measurably improved.

**The starts measured from the capture** (`tools/idledips.py`;
`docs/firmware/frames.md`, *The start*). ⚠ Only a near-stall or a crank
past 1.2 s counts on its own.

| | stand | coolant | crank to first firing | `StartDip` |
|---|---|---|---|---|
| 11/9 (`18`), old injectors | ~10 h | 16 °C | 1.22 s | 141 rpm, nearly died |
| 24/9 (`19`) | ~19 h | 12 °C | 0.83 s | 118 rpm |
| 25/9 | ~12 h | — | 0.77 s | — (clean) |
| 26/9 | ~10 h | 14 °C | 0.93 s | 74 rpm |
| 3/10, session A | 27 h | 17 °C | 0.77 s | 15 rpm |
| 4/10, session A, after a disconnect and 098 | ~15 h | 15 °C | 1.38 s | 0 rpm |
| 4/10, session B, part-warm | ~2 h | 44 °C | 0.70 s | 0 rpm |

## 9/10 — small leaks sealed, and the first drive on kept adaptations

- **Repairs:** the exhaust joint behind the converter remade with a
  two-bolt sleeve connector and sealant; the dipstick guide renewed; the
  MAF-to-hose clamp changed to an all-metal one.
- **Tests:** the intake smoked, cold; the exhaust smoked, cold; a drive on
  kept adaptations (`30_step2b_z1`, steps 2b and 2c); the brake servo,
  checks a and b.
- **Changes after:**
  - *measured:* **014 counted** on the cold idle, at both warm stops (6.8 a
    minute at 79–85 °C, 11–12 at 94 °C) and home; 055 −1.1 to −1.3; 032
    −2.3 / +5.5 %; the grades no calmer;
  - *felt:* calmer at the first warm stop (*owner*);
  - *not known:* whether the MAF joint leaked before.

The exhaust joint and the dipstick guide were done for comfort and for the
smoke test; nothing is claimed for S1 or S3 (the joint is behind both
probes). **The smoke test**: the back of the intake — plenum, injector
seats, hoses — showed nothing; one stream at the dipstick guide, a faint
wisp once reseated; **smoke at the MAF-to-hose joint** under the owner's
rubber-lined clamp, clean with an all-metal clamp. Cold and stopped, so a
joint that opens only hot is not cleared. The exhaust took hardly any
pressure: H2 neither found nor ruled out. The servo assists and holds
vacuum. Cylinder 4's knock retard stayed with all four injectors home,
clearing the injectors from it (`refuted.md` B7). **A constant sputter
close behind the engine** heard: S15 (`refuted.md` D8).

## 10/10 — new plugs, leads and intake gasket; injectors 1 and 4 cut

- **Repairs:** NGK `RC-VW254` leads and `BKUR6ET-10` plugs (the same plug
  type), a new upper intake gasket.
- **Tests:** a drive (`31_step4_drive_z1`), the brake servo held twice on
  the cold idle, injectors 1 and 4 cut hot (47–73 s each).
- **Changes after:**
  - *measured:* **014 still counts** — 3.6 a minute cold, 9.4 at 81–84 °C,
    6.0 hot; `IdleHealth` hot 77 (against 89), the same mid, cold 120
    (against 95); cylinder 3 the weak one, −15 % of a stroke with 54 %
    of the weak strokes, 4 −3 % with 35 % (`tools/cylscan.py`, 12/11;
    *this read "the dips no longer kept to one slot, 26 % of pairs"
    until then, on a count since withdrawn*); cylinder 4's retard nearly
    gone, on a gentler drive;
  - *not known:* whether the leads did anything — the intake gasket changed
    the same day.

**The old parts:** lead 4's plug end scored inside over plug 4's pitted
terminal; plug 1 almost loose; every old plug end came off far more easily
than the new ones go on (`open.md` H15). **The servo held: no dip** — cleared
(`open.md` H3). **The cuts named no cylinder** (dips by name 1: 0, 2: 7,
3: 11, 4: 2, p = 0.28); afterwards only the cut cylinders' codes stored
(P1237/P1240, P0301/P0304, P0300), cleared. The exhaust joint of 9/10 heard
moving again: S6 reopened.

## 12/10 — the joint shimmed, a new air filter, the idle raised and put back

- **Repairs:** the exhaust joint shimmed (a strip round the 54.2 mm pipe,
  sealant, nothing moves); **a new Bosch air filter** and a crack in the
  airbox ahead of the MAF sealed with putty; in the evening the joint's
  bolts tightened again and **lead 4 reseated**.
- **Tests:** the exhaust photographed from below, cold; the exhaust test
  cold (ten closures); the clutch up and down at idle; the idle speed
  raised in steps and put back (`32_step3_item1_z1`); three original hoses
  looked at.
- **Changes after:**
  - *measured:* **the warm idle calmer than any day before** at the same
    oil — `IdleHealth` 50 and 61 against 77–89 on 9/10 and 10/10; 014 5.3
    rises a minute hot, 40 % of samples (9/10: 8.8, 58 %); 055 −1.18 to
    −1.21; 032 0.0 / +2.3 %; cylinder 3 at −9 to −15 % with 55 % of the
    weak strokes (`cylscan.py`, 12/11; *"the dips kept to one slot again,
    38 %" until then*); the joint not heard (S6 closed, the sputter S15 with it);
  - *not known:* whether the calmer idle is the filter and the airbox, the
    weather or chance.

From below nothing seen at the front joint or 3 and 4's pipes; the blanked
boss behind the front probe is an old probe, leads cut. The exhaust test
cold found nothing: H2 not refuted, a crack may open only hot. **The clutch
makes no difference** (`open.md` S30, H12 until 2/12). The hiss (S11) closed at the owner's
decision. A tick in neutral, cold, pedal up: S16, not pursued.

**The idle speed** (`refuted.md` D9): two minutes at each stage, then back
to 128 (`vcds/vcds-step3-1-back128-014-056.csv`). **No stage quieted 014.**

| channel 01 | specified rpm | `IdleHealth` | dips /min | 014 steps up /min |
|---|---|---|---|---|
| 128 | 780 | 61 | 4.9 | ~9 |
| 130 | 800 | 66 | 2.3 | ~5 |
| 132 | 820 | 68 | 5.1 | ~4 |
| 133 (the ECU's limit) | 830 | 68–70 | 2.6–3.1 | ~5 |

**The three original hoses** (photographed; `refuted.md` A15, C9): the
breather hose `06A 103 493 N` split at its cuff, oily, a black layer about
0.5 cm thick inside; the shroud supply crazed; **the thin hose to the tee by
the runners, `06A 133 374`, cracked at its bend and leaking** — the one at
manifold vacuum. All three to be replaced (*owner's decision*). The intake
hose `1C0 129 684` leaks nowhere.

## 14/10 — the hoses renewed, and the vacuum gauge, cold

- **Repairs:** **a new breather hose** (Gates `EMH118`), **the thin hose to
  the tee** and **the 8 mm hose to the throttle**, new clips.
- **Tests:** a vacuum gauge (MAR-POL `M57673`) on the top of the tee by the
  runners, cold (`33_step3_gauge_cold_z1`) and part-warm
  (`34_step3_gauge_2500_z1`).
- **Changes after:**
  - *measured:* `IdleHealth` about 103 (`33`) and 114 (`34`), cold and
    part-warm; 003's cold air and the cold idle as on earlier days —
    nothing sets the renewed hoses apart, cold;
  - *not known:* the effect warm.

| moment | true vacuum, inHg (±1½) |
|---|---|
| settled idle, ~815 rpm | **about 18–19** — in the green band |
| throttle opening, ~1600–1700 rpm | about 13, a moment |
| steady 2000–2150 rpm | about 20–21½ |
| sharp release from ~2600 rpm | **about 24–25**, back to 19 in ~3 s |

**Steady and normal** (`open.md`, *How the vacuum gauge is read*): no large
leak behind the throttle, no valve that does not seal, as far as a gauge on
the plenum can say; it cannot see a small leak at one runner. **No flick**
at the dips that could be read. The hiss heard again, cold: S11 reopened.

## 15/10 — a can of cleaner, and the gauge warm

- **Repairs:** one can of Liqui Moly *DFI Cleaner* with about 18 l of OMV
  MaxxMotion 100.
- **Tests:** the drive (`35`–`38`), the vacuum gauge warm (`38`), the
  hardest drive yet (~10 min at 5000 rpm).
- **Changes after:**
  - *measured:* 032 −4.7 / +4.7 %; 055 −1.18 g/s; 003 at the warm idle
    3.15 g/s, unchanged; `IdleHealth` 54 at home and 59 over `38`, as calm
    as 12/10; 014 on 25 % of samples at the home idle; after the hard drive
    the display read **23–25 with the A/C and blower on**, the lowest
    yet, and about 80 lights only at home after;
  - *not known:* the can had been in an hour — a before, not an after.

**The gauge warm**: about 19 inHg at idle, 22 steady at 2490 rpm, 22½–23 on
each release; no flick of 0.1 inHg in 78 readable seconds, none at seven
readable dips. **The display's `OilTemp` moved to `raw − 60`** the same
evening; every oil figure since is on it (`docs/firmware/can-decoding.md`
question 10).

## 16/10 — 014 against the A/C

- **Tests:** a brisker drive, then the warm idle with the A/C on and off
  (display, VCDS 014).

`IdleHealth` about 50–70 at oil 99 °C. **A/C on: 014 zero for several
minutes, `IdleHealth` about 70; A/C off: 014 counting, `IdleHealth` barely
moved** (`open.md` S3, *The A/C switches it*).

## 17/10 — the cleaner's tank run down

- **Repairs:** refilled with OMV MaxxMotion 100, no cleaner.
- **Tests:** a brisk motorway drive and a warm stop (display).
- **Changes after** (of 15/10's can):
  - *measured:* `IdleHealth` mostly 70–90 loads off, about 40 at its lowest
    with every load on — **no better** than before the can; `FuelAvg` 10.3
    l/100 km;
  - *felt:* pulled normally.

No second can (`plan.md`, Part 2).

## 18/10 — cylinder 3 out, and a tick

- **Tests:** the fault memory read before the afternoon drive.

**Morning, cold**: on a short gentle drive the engine **ran on three
cylinders for a while**, with a tick at camshaft rate (the owner's video);
the clutch did not change it. **P0303 and P0300 stored** — the ECU's first
named cylinder. Cylinder 3 dropped out again, lamp flashing; after a
restart all four ran and the tick stayed gone. The day after the cleaner's
tank ran out (`refuted.md` D10, S18).

**Afternoon, warm**: P0300 and P0303 twice each, sporadic; cleared. **The
tick came back a few minutes in and stopped by itself**; `IdleHealth` while
it ticked about 120–130, 80–90 without. 014 two bursts under part load,
270 and 351 — nothing above 72 had been logged driving. **Not known**: a
flake of deposit, or a valve or lifter on 3; the owner holds deposits (H13)
the most likely.

## 19–20/10 — the adaptations read, and the look inside

- **Repairs:** injector 4's peeling tape renewed; lead 2 torn on removal.
- **Tests:** VCDS engine off (19/10); a borescope through the ports and the
  plug holes, the plenum off (`plan.md` 6b; `open.md` H13 test 3).

19/10: fault memory **empty** after three drives; **032 −3.1 / +5.5 %, 055
−1.27 g/s**, inside their earlier ranges — an adaptation learnt in the
misfires is not why the idle got worse. Warm idle that day about 100 loads
off, about 50 every load on.

A reading of a cheap screen, not a measurement:

| | 1 | 2 | 3 | 4 |
|---|---|---|---|---|
| inlet port deposit | least | little | **most** | some |
| back of the inlet valve | thin lacquer | thin lacquer | thin lacquer | thin lacquer |
| injector tip | clean | clean | clean | clean |
| plug, firing end | **black, sooted** | lighter, grey | **the cleanest** | **black, sooted** |
| oil on the plug's thread | yes | yes | yes | yes |
| lead's plug end came off | hard | hard, **tore** | **easily** | **easily** |
| exhaust valve | a band at the edge | clean | **deposit come away** | a thin rim |
| piston crown | thin layer | thin layer | **layer breaking up** | **crust at the edge** |
| wet patches on the crown | yes | yes | yes | yes |
| bore | cross-hatch, no scores | the same | the same | the same |

**No valve back coked** — nothing for a walnut clean; valves whole, bores
unscored. **3 and 4 differ from 1 and 2**; only 3 shows deposit come away.
The camera cannot show whether a valve seals.

## The week of 19/10 — the valve cover nuts re-tightened

- **Repairs:** the cover nuts re-tightened, a few hundred km on the new
  gasket (*owner*, reported 26/10). Nothing claimed for the idle.

## 21/10 — VW plugs and leads, a new plenum gasket, and the drive after

- **Repairs:** plugs `101 000 033 AA` (NGK `BKUR6ET-10` in the box, the plug
  of 10/10) and **VW leads `06A 905 409 L`**, routed clear of the plenum's
  brackets (`photos/leads-vw-2026-10-21-*.jpg`); the plenum back on a new
  Elring `271.230`.
- **Tests:** an hour's drive (`40_refit_drive_z1`): a cold start, the
  two-state warm stop, full-throttle pulls, a warm stop at the end; VCDS
  014, 001, 003, 020, 032, 055.
- **Changes after:**
  - *measured:* the warm stop loads off `IdleHealth` 67–79, every load on
    **34–45**, about where it was before 18/10, not better; against every
    settled idle since 24/9 **level with 12–15/10**, and every load on the
    calmest recorded (37, 0.7 dips a minute); cold 94, against 109–137;
    014 at warm idle 2.7 and 4.6 rises a minute (26 % and 43 % of
    samples), a hard zero every load on; **cylinder 3 as weak as before
    the leads**, −14 to −15 % with 64 % of the weak strokes
    (`cylscan.py`, 12/11; *this read "the dips spread over all four, top
    two 58 %, the first capture not keeping to a pair" until then, on a
    count since withdrawn*); 032 −6.3 / +5.5 %, 055 −1.42 to −1.37 g/s; nothing the MAF can
    see changed;
  - *felt:* calmer, with longer quiet stretches, though not always; full
    throttle a touch livelier — nothing measured shows it, nor contradicts
    it;
  - *not known:* one drive.

Every VW plug end went on with the same force, clicked, and sits with no
play; the NGK ends had a slight play at 3 and 4, perhaps 1. Fault memory
empty throughout. Cylinder 4 still retards at full throttle (S4). A
hesitation of about a second after a 1–2 change was **the traction
control** (0x1A0 reading inferred from this one event); not a symptom
(*owner's decision*).

## 23/10 — the first tank of 44K

- **Repairs:** one can of BG 44K into 23.5 l of OMV MaxxMotion 100, at
  154,501 km (`plan.md` 6a).
- **Tests:** a hard motorway run and Prague traffic (display); VCDS
  afterwards, engine off.
- **Changes after:**
  - *measured:* `IdleHealth` in the everyday state 45–50 between jerks,
    70–90 with them; **37 straight after a stretch above 4000 rpm**, the
    lowest yet in that state, back to 50 within a minute; fault memory
    empty; 032 −3.1 / +4.7 %, 055 −1.32 g/s, back where they were before
    21/10;
  - *felt:* new to the owner — after hard driving before, the lowest came
    only after about half a minute;
  - *not known:* whether it is the cleaner, and whether it lasts.

## 24/10 — the second tank of 44K, a bad start, P0172

- **Repairs:** the first tank run down to 0.4–0.7 l; **the second can of
  44K** and 50.88 l of **Orlen Verva 100** at 154,755 km — the first fill of
  another brand since 2017.
- **Tests:** about 340 km in the day, an hour above 4000 rpm; a phone
  recording over injectors and cover, part-warm (`plan.md` 6c), and **the
  injector loom flexed by hand** while it was made, above all the repaired
  wire at injector 4, judged by ear only (*owner*, reported 28/10): no
  change heard; a cold
  capture with injector 4 cut for 30 s (`41`, `plan.md` 6d, VCDS
  014/001/003).
- **Changes after:**
  - *measured:* **no tick, no miss, no lamp** all day; `IdleHealth` 70–80
    part-warm and warm, everyday state — no change; `Power` about 87 kW
    above 5000 rpm; the first tank 9.9 l/100 km off the pump
    (`docs/firmware/fuel-check.md`); in the cold capture `IdleHealth`
    123–131 for the first five minutes, 87–104 from oil 73 °C;
  - *felt:* pulls well, perhaps better (the owner calls it possibly
    placebo);
  - *not known:* whether the strong tank did anything to the idle; what set
    P0172.

**S18 closed** (*owner's decision*; `refuted.md` D10): no tick, no
three-cylinder running and no lamp since the evening of 18/10.

**A bad start in the afternoon**: after about 4 hours parked nose uphill,
the engine **caught and died at once, as if it had no fuel**; the next start
normal. The first in about a month (`open.md` S7).

**The phone recording** (oil 52–58 °C, 810 rpm): one click per firing, all
four alike, at every one of the eight places — **no cylinder's sound stands
out**; injector against injector cannot be told this way.

**The cold capture**: the fault memory before the start held **16556 /
P0172, too rich**, the first since 5/2019; after the cut **17648 / P1240,
injector 4 open circuit**, and no P0304 — 014 counted through the cut
regardless, and counts cold (12 to 72 in the first five minutes). Both
cleared by the owner, so the trims behind P0172 were lost: 032 read 0.0 /
0.0 % after, 055 −1.31 g/s. **Cold, 3 the weak one with 4 beside it**:
3 −16 %, 4 −6 %, the weak strokes 56 % on 3 and 22 % on 4
(`cylscan.py`, 12/11; *this read "the dips: all four alike, 3 31 %"
until then*).

## 25/10 — the regulator's vacuum hose found cracked and renewed

- **Repairs:** the regulator's vacuum hose — first the cracked end cut back
  about 1 cm and the hose turned round; in the evening **a new hose**
  (STARLINE 4 × 8 mm) **with a spring clip at each end**
  (`photos/fpr-vacuum-hose-2026-10-25-*.jpg`; `plan.md` 6e).
- **Tests:** the old hose pulled off at a running idle; VCDS 032/055 before
  the new hose; the first warm idle on it, VCDS 014/001/033 (`plan.md` 6i);
  a drive and a warm stop in the everyday state, VCDS 014/001/032 (`plan.md`
  6j).
- **Changes after:**
  - *measured:* 032 −8.6 / +3.9 % before (the most negative idle value
    on record, perhaps carrying the seconds the hose was off) → **−4.7 /
    +3.9 %** after the first idle → **back to −7.8 / +6.3 %** after the
    drive; **014 still counts warm** on the new hose, more towards the end
    of a long stop; `IdleHealth` loads off about 90, every load on 35–40,
    where it sat warm before; fault memory empty;
  - *felt:* no jerk in the seat at any point; in the calmer stretches the
    engine speed drops a little and holds there (*owner, by ear*);
  - *not known:* a smoother idle; the hose answers part of the rich idle,
    not all of it.

**Found:** the hose's intake end **breaking up**, the wall parted into
layers, a crack from the bore outwards; no clip on it since 6/2026 and
pinched at least once in an intake job — the crack from about September
(*owner*). A split there pushes rich (`open.md` H7), the first part found
that fits 032's shape. **Pulled off at idle for a few seconds**: vacuum on
the intake side, no fuel at the regulator end, `IdleHealth` 70 → about 120.

**The first idle on the new hose**, oil about 80 °C: the lambda regulation
sat at **+6.5 %** for a minute and a half — the ECU giving back fuel the
adaptation had learnt to take away — then fell to −10 % and settled at
about −1 %: **something brought about 3 points of fuel two minutes into a
warm idle**, the canister purge the obvious candidate (*not shown*). The
probe switches 36–50 times a minute, against VW's 20. 014 read 12 on and
off loads off and 0 every load on.

**The drive and warm stop**: 014 12 ten times, 24 twice and 36 once on a
4.7-minute stop at 94–99 °C of coolant, `IdleHealth` 70–80; it also
counted while driving; no step in the regulation like the first idle's.

**The morning's cold start**, after 12 hours on the level, **caught and
died**, the second ran — so 24/10's slope was not needed. S7 reopened
(`open.md`); priming on alternate mornings (`plan.md` 6h).

## 25/10, night — N80 and the regulator, cold

- **Tests:** N80 blown through engine off and felt at a running start; the
  regulator's hose off at the intake end twice for about 40 s (`plan.md`
  6e; VCDS 032, 055, 001, 033).

**N80 passes "really little"** blown through at rest — by 6e's rule a valve
that does not seal — but with the engine running a finger on its port felt
no suction until the pulses came, and no liquid fuel. **With the canister
cut off** (*the tank's line, in truth: the canister was found bypassed
11/11*) **the regulation sat at −0.7 % with 032's −7.8 still in force**: the
fuel behind the negative idle trim does not come through N80, at least
that night. **The regulator's hose off**: the regulation went to −8.6 and
−10.2 % within seconds, +3 to +8.6 % back on — the step the regulator owes
its reference, twice. **So neither N80 nor the regulator's reference is
the source**; H17 and an injector are left (`open.md` H7, H17). N80 not
replaced (*owner's decision*). `IdleHealth` 120–140 cold. Fault memory
empty; 032 −8.6 / +7.8 % after.

## 26/10 — the cold start, plain, and the readings before the oil change

- **Tests:** the cold start not primed (`plan.md` 6h); 032 and 055 engine
  off (`plan.md` 6g's *before*); a phone recording hot, oil 100 °C (`plan.md`
  6c).

**The start**: about 10 hours in the garage, coolant 24 °C; the starter
held about 4 s; **it did not die**. **`StartCrank` 1.22 s, `StartDip`
218 rpm** — the deepest `StartDip` on record: it fired at 1.22 s and fell
back to cranking speed, the catch and die of 24 and 25/10 carried by the
starter (`open.md` S7).

**032 −8.6 / +7.8 %, 055 −1.14 g/s**, fault memory empty
(`photos/vcds-032-055-2026-10-26-before-6a.jpg`).

**The phone recording hot**: one click per firing, all four alike at all
eight places, no cylinder standing out — **hot, no lifter ticks** at
camshaft rate, which the part-warm recording could not say.

## 26/10 — two EPR flushes and the oil change; P0507, P1582

- **Repairs:** at 154,999 km **two cans of EPR**, each 30 minutes at
  1220–1300 rpm with the pedal held by a stick; drained hot after each, a
  Bosch `0 451 103 314` filter between; **VW filter `06A 115 561 B`, a new
  VW drain plug and Total *Quartz 9000 Energy* 5W-40**, about 4 l; at night
  **the battery off for about a minute**.
- **Tests:** the fault memory and 032/055 after each flush; 098 (opened as
  a measuring block, so it did not run); 055 logged as it relearnt
  (`vcds/vcds-step6a-055-relearn-014-055-001.csv`).
- **Changes after:**
  - *measured:* **P0507** (idle above target) after each flush and
    **P1582** (idle adaptation at its limit) after the second — the stick
    holding the speed up for half an hour; **055 −2.10, then −2.78 g/s**,
    outside VW's ±1.50; on the first drive without the stick **P1582 back
    and the engine nearly stalled after a warm start**, twice; the minute's
    disconnect reset 032 to 0.0 / 0.0 but **not 055**; then **055 learnt
    itself back** over warm idling, −2.78 → **−0.90**, and the next three
    starts were clean, lamp off;
  - *felt:* the engine livelier overall, revving more willingly (*owner*,
    28/10, who allows it may be placebo);
  - *not known:* anything for the idle — read on the new oil with 6g's 032
    at about 200 km.

No tick during either flush. The first drain dark, even, no foam, no
emulsion; the second black. The underside oily, the sump's rear the
wettest, before the change too (`open.md`, *Other*). **055 learns only at a
warm standing idle** and holds through driving; **with the A/C on it reads
exactly 0.00** (bits `0101`). 014 counted at every learnt value from −2.8
to −0.97 (19–49 % of the warm idle), with no trend. `IdleHealth` off the
display 55–60 at 62 °C of oil, about 100 warm with the value at about −2.

## 27/10, morning — a primed cold start, and the A/C at a warm stop

- **Repairs:** about 0.4 l of oil topped up at 155,024 km, after the level
  fell overnight as the oil ran back from the head; at the top mark after
  the drive (`plan.md` 6i's first reading).
- **Tests:** the cold start primed four times (`plan.md` 6h); a gentle
  drive and a warm stop in steps of load, A/C on and off (`plan.md` 6k;
  display video, VCDS 014/055/001).

**The start**: 11 hours at 18 °C, primed four times. **Not clean**: it
cranked long, ran and **hesitated for a while**; `StartCrank` 1.18 s,
`StartDip` 0 — the display misses a stumble carried by the held starter.
Before the new injectors priming always made it catch at once (*owner*), so
this is not the rail draining while standing.

**The warm stop**, oil about 88 °C:

| state | `IdleHealth` (video) | 014 | 055 field 3 |
|---|---|---|---|
| everyday | **~70** (59–73) | 12–72 | −1.11 → −1.04 |
| + A/C, first minute | 59 → 45 | 0 | **0.00** (`0101`) |
| + A/C, minutes 2–5 | **35–50** | 0 | 0.00 |
| + A/C, minute 6 | **56 → 75** | 0 | 0.00 |
| + A/C + every load but main beam | **35 → 25** | 0 | 0.00 |
| every load but the A/C and main beam | **54–62**, 37 at the end | 12 ×3, then 0 | −1.04 → −0.77 |

**`0101` is the A/C**: with it on field 3 holds 0.00 and field 2 carries
the correction. The loads calm the idle without the A/C too, and the A/C's
sixth minute was not calm. **On the drive 014 counted on the road**, at
1160–2100 rpm and 25–30 % load, at the jerk the owner feels when the
throttle goes back on: **S12 reopened**. 032 −6.3 / +8.6 %; fault memory
empty.

## 27/10 — the throttle cable slackened, and 055 reset

- **Repairs:** **the throttle cable slackened** — taken up to the stop on
  1–2/10, the top of the pedal's travel no longer felt right; **the battery
  off, both poles, for several hours**; 098 run under basic settings.
- **Tests:** 054 after the cable; 032 and 055 before and after 098; the
  drive home (40 minutes) and the idles after it, VCDS 014/055/003
  (`plan.md` 6l).
- **Changes after:**
  - *measured:* 054 about 5° at rest, 90° on the floor — the plate still
    rests and still opens fully; **after hours off 032 and 055 both at
    0.00**: a disconnect of hours resets 055, a minute does not; 098 *ADP
    OK*, plate 5.6°; **055 relearnt to −1.11 to −1.13 within three
    entries into idle** (about 3 minutes in all) — back where it was;
    032 −6.3 / +6.3 % after the drive; `IdleHealth` about 50 in the
    everyday state, as on 26/10;
  - *not known:* not a repair, and not meant as one.

**055 learns only in the 15–30 s after each entry into idle** — a stop, the
A/C going off, a blip — and holds between; a steady drive teaches it
nothing. Fault memory empty throughout. The 098 *ADP OK* of 26/10 and of
this morning had been read as a measuring block, so no adaptation ran then.

## 27/10, evening — the accelerator pedal greased, and the drive after

- **Repairs:** **the accelerator pedal greased.**
- **Tests:** the plate angle logged against the pedal before and after,
  ignition on, engine off (VCDS 098/060/003 as measuring blocks); a
  15-minute drive and a warm stop in two states (VCDS 014/003/055, two
  display videos).
- **Changes after:**
  - *measured:* off rest the plate now moves **in steps of 0.4–0.5°, the
    sensor's own resolution**, four times out of four, where before it
    jumped 1–4° (5.6 → 8.7 → 10.0°); at the warm stop, oil 100 °C, every
    load off **`IdleHealth` mean 54**, swinging 35–65 in waves of about a
    minute and a half, every load on with the A/C **mean 34**, 26–32 in its
    third minute; 014 counted 12–36 five times on the road at a steady
    2000–2200 rpm and 25 % load, none at a tip-in; 032 −8.6 / +8.6 % —
    back where it was on 26/10; 055 −0.97;
  - *felt:* **the throttle could be fed in smoothly, for the first time
    with this car** — **S12 closed** (`refuted.md` D6);
    the speed wandering at a held pedal (S20, part of S12 since 25/11) a little better, still
    there (28/10);
  - *not known:* nothing at idle — the pedal is not touched there.

The pedal stuck in the band where the ECU switches from idle to part load.
At the warm stop loads off **014 counted in the calming halves** of the
waves and not in the climbs, about 7 rpm lower and 1° more advance while it
counted — two waves on one stop, so not a finding, but the opposite of 014
counting a rough idle (`open.md` S1, *By ear*). The display's supply 14.1 V
loads off, 12.5 V loads on. *The two `IdleHealth` means are read off the
videos (28/10); the owner's glances had given about 45 and 39.* Fault
memory empty before and after.

## 28/10, morning — the cold start, plain

- **Tests:** the cold start not primed, after about 10 hours (`plan.md`
  6h).

**It ran**: perhaps a slight hesitation in the first second, but **no
fall of the engine speed** as on the mornings before (*owner*).
**`StartCrank` 0.7 s, `StartDip` 0** — as quick as the clean starts of
24/9–4/10 (0.70–0.93 s). The temperature was not given. Three starts now
(26/10 plain, bad; 27/10 primed, hesitant; 28/10 plain, clean) do not
follow the priming, which is against a rail that drained while standing
(`open.md` S7). **The throttle cable does not fit** (*owner*): it was
taken up from the new throttle's fitting on 1–2/10, and the starts were
clean for three weeks after that, until 24/10. *This said the cable,
slackened 27/10, could not be told apart from the battery disconnect.*
The owner's reading: the fuel, or deposits loosening as the cleaner's
tank runs out — not known.

## 28/10, afternoon — after 6 hours outdoors, caught and died

- **Tests:** the start not primed, after about 6 hours parked outdoors on
  the level, about 10 °C outside (*owner*; `plan.md` 6h).

**It caught and died at once**; the starter was not held (*owner*), so
nothing carried it as on 26/10. The second start was clean. **The first:
`StartCrank` 1.41 s, longer than any start above, `StartDip` 254 — saturated,
the engine stopping inside the 2 s — `StartClt` 18 °C. The second: 0.74 s,
0, 18 °C.** Shortly after, coolant and oil 20 °C, the display's supply
14.7 V, `VddConv` 5.00 V. On the level, unlike 24/10's nose uphill.
Like 24/10, an afternoon after a few hours outdoors; the morning's start,
after about 10 hours in the garage, was clean (`open.md` S7).

## 29/10 — the second 44K tank run out; OMV; a start that did not fire

- **Repairs:** 50.16 l of OMV MaxxMotion 100plus at 155,193 km, no cleaner; the Verva and
  44K tank run down to 2.2 l indicated (`vehicle-history.md`).
- **Tests:** the cold start, plain; the four figures before the nozzle
  (`docs/firmware/fuel-check.md`, *The fill of 2026-10-29*); the
  afternoon's start; 032 and 055 at about 200 km on the new oil.
- **Changes after:**
  - *measured:* the afternoon's start `StartCrank` 0.80 s, `StartDip`
    103, `StartClt` 22 °C; **032 −8.6 / +5.5 %, 055 −1.11 g/s**;
    `IdleHealth` 90–130 home from the pump;
  - *felt:* the afternoon's start bad, less than the morning's; the idle
    home very unsettled;
  - *not known:* anything about OMV yet — the lines still held the Verva.

**The start**: **3–4 s of cranking with not one firing**, the key off;
the second caught a little and died; the third ran (*owner*) — the first
start in the investigation that did not fire at all (`open.md` S7).
In the garage at 17 °C, coolant and oil about 25 °C; the morning's start,
before the fill. How long parked and the display's figures not given.

**The tank**: 438 km by the odometer, **11.45 l/100 km off the pump**;
the converter's fuel within 0.6 % of the pump's, its distance 1.2 % over
the odometer (`fuel-check.md`). **The idle at its end no calmer**: about
70 everyday on 27/10, 70–100 on 28/10 (`open.md` S1).

## 30/10 — the first starts on OMV

- **Tests:** the cold start, plain, after about 16 hours in the garage
  (`plan.md` 6h); `IdleHealth` at a warm stop; the afternoon's start,
  plain, after about 4 hours in the garage, about 30 km on OMV; the
  evening's, plain, after about 4 hours more.
- **Changes after:**
  - *measured:* the morning's `StartCrank` 0.77 s, `StartDip` 0,
    `StartClt` 20 °C (oil 24 °C, 17 °C in the garage); `IdleHealth`
    80–100 everyday at 99 °C of oil; the afternoon's `StartCrank` 0.70 s,
    `StartDip` 0, coolant 38 °C and oil 41 °C before it; the evening's
    not read;
  - *felt:* the morning's start nearly clean, a slight hesitation; the
    afternoon's and the evening's clean, as before 24/10 (*owner*; *the morning's said
    "clean" until the afternoon*);
  - *not known:* whether it is the OMV — the morning's lines held only
    about 8 km of it, and the later two came after only a few hours,
    the afternoon's warm.

## 31/10 — the cold start on OMV; S7 closed

- **Tests:** the cold start, plain, after about 12 hours in the garage
  (`plan.md` 6h, its last).
- **Changes after:**
  - *measured:* `StartCrank` about 0.7 s, `StartDip` 0; before it coolant
    22 °C, oil 26 °C, 17 °C in the garage, the battery 12.6 V (album);
  - *felt:* clean (*owner*).

The fourth start on OMV without a fall, and the first cold one with the
lines full of it: S7 closed as the fuel at the owner's decision of 30/10
(`refuted.md` D2), and 6h left the plan.

## 31/10 afternoon — 032 and 055 on OMV

- **Tests:** the start after about 4 hours; 032 and 055 warm after the
  drive (coolant 95 °C, oil 75 °C; album); the fault memory, empty.
- **Changes after:**
  - *measured:* `StartCrank` 1.02 s, `StartDip` 0; **032 −7.8 / +7.0 %,
    055 −1.17 g/s** at 790 rpm, load bits `0000`;
    about 81 km on OMV (the cluster's trip 81.2 km, `TripDist` 82.3 km);
  - *felt:* the start clean (*owner*).

032 where it sat on the Verva after about 81 km on OMV: the split trim
is not the fuel (`open.md` S19). The fifth clean start on OMV.

## 31/10 evening — heat-shield clips; a can of old OMV

- **Repairs:** new clips on the exhaust's sheet-metal heat shields, which
  rattled at certain engine speeds; 5 l, perhaps 6, of OMV MaxxMotion
  100plus from a can filled 8/9, at about 81 km on the tank
  (`vehicle-history.md`).
- **Tests:** the joint behind the converter, by hand: firm; the shields
  loose before the clips; then the underside from right under the
  engine: nothing loose anywhere, a few sheets bent a little; **the
  engine dry of fresh oil, the gearbox leaking**; the manifold rusty, no
  soot marks, no holes, its joint to the head nothing visibly wrong from
  below (*owner*).
- **Changes after:**
  - *felt:* S17's resonance at about 2200 rpm still there, perhaps nearer
    the engine (*owner*);
  - *not known:* how the stored fuel starts.

## 2/11 — the start after 36 hours, the can's fuel in

- **Tests:** the start, plain, after about 36 hours in the garage at
  16 °C (album).
- **Changes after:**
  - *measured:* `StartCrank` 0.80 s, **`StartDip` 78 rpm**, `StartClt`
    18 °C (oil 22 °C), the battery 12.5 V;
  - *felt:* clean, a slight dip heard and taken as normal; nothing near a
    stall (*owner*).

The first dip on OMV, the size of the good month's after long cold stands
(74 and 118 rpm, 26/9 and 24/9); S7 stays closed (`refuted.md` D2).

## 2/11 — the idle on the display, the day before the map

- **Tests:** `IdleHealth` cold and at a warm stop, everyday state.
- **Changes after:**
  - *measured:* cold 110–140; warm, oil about 100 °C, 85–105;
  - *felt:* worse again (*owner*).

The last reading on the remap: the baseline 3/11 is read against
(`open.md` S1).

## 3/11 — the original map written back; the drive home captured

- **Repairs:** **the original map written back** by the tuner who made
  the remap of 6/2018, at 155,357 km; the adaptations reset with it
  (`vehicle-history.md`).
- **Tests:** the drive home captured (`42`, 58 min): a cold idle of
  about 3 min, the drive until warm, five full-throttle pulls to the
  limiter on 014/003/020, a warm stop of about 9 min with throttle
  blips, the stops near home; VCDS 014/055/003 throughout; 032/055
  before and at the end; the fault memory empty before and after.
- **Changes after:**
  - *measured:* `IdleHealth` cold 98 ± 3 (oil 50–61 °C); warm 93 for the
    first 3 min after the motorway, **54 ± 3** settled into the stop,
    63–77 near home; **014 zero all session**, at an idle load of about
    30 %; cylinder 3 at −10 to −18 % with 58 % of the weak strokes
    (`cylscan.py`, 12/11; *"the dips 45 % on one slot" until then*);
    032 −6.3 / +3.1 %, 055
    −1.04 g/s at the end; the idle advance, the full-load advance and
    air, b7 and the overrun cut as on the remap; cylinder 4 retarding
    alone at full load, to 6.0° against 11.2° on the remap; the start
    0.70 s, dip 0, coolant 61 °C;
  - *felt:* the later full-throttle runs stronger than the first
    (*owner*, 3/11) — b7 196–206 against 181–192, on 5–11 % more air at
    the same engine speed and the same advance;
  - *not known:* the idle once 032 has settled; what the map changed,
    until the tuner's files.

The map's own channels did not move, 014 did (`refuted.md` C33, S3).

## 3/11 evening — the second drive on the original map, to football

- **Tests:** the drive captured (`43`, about 46 min, to football, not home; *owner*; the drive home after it with the MFD in): mostly
  motorway until oil 90 °C, full-throttle pulls on 014/003/020 at oil
  90–99 °C, a warm stop with every load off and **injector 4's
  connector off for 57 s** (the capture; about 30 s as felt at the
  car), at least 3 min of idle untouched after it,
  a stop near home; VCDS 014/055/003 otherwise; the fault memory and
  032/055 read at the end, then cleared by the owner.
- **Changes after:**
  - *measured:* the fault memory empty before every run; after the cut
    P1240 (N33, injector 4, open circuit, sporadic; *this said N34 until 4/11: VW's table gives P1237–P1240 as N30–N33*), P0300, P0304 and **P0303**;
    032 −6.3 / +3.9 % (part load from +3.1), 055 790 rpm, 0.02, −1.32;
    `IdleHealth` at the warm stop, loads off, oil 99 °C: **86 ± 4** the
    first 3 min, 74 the 2 min after the cut, **48 ± 3** the last 5;
    014 there 10 episodes in 200 s before the cut, 9 climbing past 12,
    and **zero the last 2 min**; **cylinder 3 the weak one, −13 % with
    62 % of the weak strokes** (`cylscan.py`, 12/11; *"the cut named
    cylinder 3: 43 % of the dips" until then*); the pulls in 4th short of air (flat at 75–76 g/s
    from 5,000 rpm), b7 155 at 2,400; cylinder 4 retarding alone, to
    4.5°; the start 0.74 s, dip 0, coolant 35 °C;
  - *felt:* **014 counting again at the warm stop** (*owner*, read off
    VCDS); the pulls of this drive weaker (*owner*);
  - *not known:* whether the calm at the end was the cut or the stop
    settling, as `42`'s did by its fifth minute; what limited the air on
    the first pulls (not pursued, *the owner*).

Read in a cloud session the same evening (`plan.md` 5c, done): the
cut on injector 4 names cylinder 3 (`open.md`, *Naming the cylinder*;
S3; H14). *It read "the first capture that names one cylinder since the
VW leads" until 12/11: by `cylscan.py` every capture since 24/9 names 3.*

## 3/11 night — the idle on the display, the drive home from football

- **Tests:** `IdleHealth` at a warm stop, everyday state, the MFD back in.
- **Changes after:**
  - *measured:* **70–95**, oil 101 °C (*owner*).

The first display reading on the original map, 032 relearning since
the clearing after `43`'s cut; a little under the remap's 80–105
(`open.md` S1).

## 4/11 — the idle on the display, queues and a revved stretch

- **Tests:** `IdleHealth` at warm stops, oil about 100 °C, everyday
  state and with the A/C, the blower on full and the rear window heated.
- **Changes after:**
  - *measured:* **90–110** after queuing, until the engine was revved;
    **70–90** after it; **45–50** with the A/C and the rest on, the
    supply at about 12.4 V at times (*owner*);
  - *felt:* the larger dips in the seat at 90–110 (*owner*).

Load and revving both calm it, as on 19/10 and 26/10; read against the
hypotheses on those two patterns alone (`open.md` S1, the ranking's
re-read of 4/11).

## 5/11 — the first `Misfires` after a warm-up, on the display

- **Tests:** `IdleHealth`, `Misfires` and MisfAvg at stops on two short
  morning drives, the engine perhaps never fully warm and never revved
  above 3500 rpm (*owner*), the A/C on at every stop; photos and a
  video in the album; oil not read.
- **Changes after:**
  - *measured:* `IdleHealth` **60–76**; `Misfires` **2** (7:33) and
    **5–10** (9:05); MisfAvg 7.4 and 9.8–11.6; cold the night before
    `Misfires` 18–23, `IdleHealth` 121–146 (*owner*, the album);
  - *felt:* `Misfires` falling as the engine warmed (*owner*).

The A/C's near-zero of the captures (`open.md` S3) not seen; whether the
compressor ran is not known.

## 5/11 evening — the drive home on the display

- **Tests:** `IdleHealth`, `Misfires` and MisfAvg over an hour's drive,
  mostly queues, revved a little at times; the everyday state plus the
  A/C and the blower on 2 throughout; a video at the end, oil 100 °C.
- **Changes after:**
  - *measured:* at the end `IdleHealth` **51–54** (from 60–67 within
    45 s), `Misfires` **3–4**, MisfAvg 8.7 → 8.2; over the drive
    `Misfires` **1–22** (*owner*).

## 5/11 evening — the injector connectors, a first look

- **Repairs:** contact cleaner into injector 4's connector and the loom's
  3-pin connector T3 while they were off (*owner*; not expected to
  change anything).
- **Tests:** which injector connectors can be reached with the upper
  intake on: **1 and 4 only**; from a pin of 4's connector to a pin of the
  loom's 3-pin connector by cylinder 1, about 2 Ω (1.9–3.4, the probe not
  seated firmly; the probes together read 0); the figure did not move with
  the loom flexed at 4; that connector's latch worn, it comes off by
  pulling (*owner*).
- **Changes after:**
  - *measured:* after re-zeroing, injector 1's and 4's contact 1 to the
    same T3 pin **0.001–0.002 Ω** each — the 2 Ω was the probes (*owner*).

The rest of `plan.md` 6m waits for item 8's result. *9/11: the clean left 4's deficit; 6m proposed next for 4. 12/11: that deficit was the crank wheel's alternation; 6m is read for 3 (`open.md` S1, *Every stroke named*).*

## 5/11 night — the lower manifold's gasket from below, the oil level

- **Repairs:** the gasket's bent edge at runner 3 straightened by hand
  (*owner*).
- **Tests:** the lower intake manifold's joint to the head looked at and
  photographed from below; the oil level read and photographed at
  155,546 km (`plan.md` 6i).
- **Changes after:**
  - *measured:* the gasket **torn at runner 4, the tear perhaps into the
    sealing face; bent at 3; whole at 1 and 2** (*owner*); the oil
    **0.5–1 mm under the top mark**, 522 km after the mark (*owner*);
  - *not known:* whether 4's tear reaches the sealing face; whether the oil
    is consumption or the reading.

`open.md` H3 and H18.

## 6/11 — the idle on the display, the day after the small fixes

- **Tests:** `IdleHealth`, `Misfires` and MisfAvg at the end of a drive
  of about 40 minutes with a few queues; the everyday state plus the A/C
  and the blower on 2; oil 98 °C; a photo in the album.
- **Changes after:**
  - *measured:* `IdleHealth` **65**, `Misfires` **18**, MisfAvg **23.0**
    (*owner*);
  - *felt:* the engine behaved the same, as expected (*owner*).

`Misfires` and MisfAvg above 5/11's because the drive had only about 5
minutes of idle in all, hardly any of it warm (*owner*). The first of `plan.md` 8's baseline readings; 5/11's contact cleaner and
gasket edge changed nothing seen.

## 6/11 evening — the engine lamp, P0440; the drive home on the display

- **Tests:** `IdleHealth`, `Misfires` and MisfAvg at a warm stop on the
  drive home, oil 90 °C, the A/C off, the blower on 1; the fault memory,
  032 and 055 read with VCDS that evening, photographed
  (`photos/vcds-faults-2026-11-06.jpg`,
  `photos/vcds-adaptations-2026-11-06.jpg`); the code then cleared by the
  owner by hand.
- **Changes after:**
  - *measured:* **the engine lamp lit, steady**, on the way; **16824 /
    P0440, evaporative emission system, 35-10, sporadic**, the only
    code; **032 −7.0 / +6.3 %**, **055 790 rpm, −0.01, −1.24 g/s**, load
    bits `0000`; `IdleHealth` **73**, `Misfires` **6**, MisfAvg **8.6**
    (*owner*, the album);
  - *felt:* the idle "relatively OK" (*owner*).

The lamp the first the owner has seen in years; the code that of 1/2018.
No fill on 5/11 or 6/11 and no hose touched around N80 in 5/11's work
(*owner*). `refuted.md` D14 (S21) (added at the owner's request), H16, S19.

## 6/11 night — the purge valve N80 out, looked at, refitted

- **Repairs:** the same valve cleaned, its connector's contacts
  included, and refitted (*owner*).
- **Tests:** N80 taken out of its rubber holder and photographed with
  both of its ends and the hose from the canister's side (the album,
  20:01–20:03; `photos/n80-2026-11-06-label.jpg`,
  `photos/n80-2026-11-06-hose-end.jpg`); the canister-side port and
  hose looked into and smelt (*owner*).
- **Changes after:**
  - *measured:* the valve **Bosch `0 280 142 353`, VW `1C0 906 517 A`,
    date code `040`**; **no granules, no dirt, no smell of fuel**; the
    rubber hoses — the same kind as the fuel pressure regulator's — old
    but sound (*owner*); the hose to the T at the throttle left on the
    car; **blown through out of the car, unpowered: not clearly at all
    — at most "really very little"**, and what seemed to pass may have
    been the hose's grooved end; far less than the old perished hoses at
    the intake (*owner*).

The valve on the car is the part 8a was to buy (`plan.md` 8a); the
canister is left. **Not replaced for now** (*the owner's decision*,
6/11): the part is known, and it is bought if P0440 comes back or item
8 changes nothing. `open.md` H16, S21.

## 8/11 — the coldest start on record, and a part fill of Efecta 95

- **Repairs:** 4.76 l of Orlen Efecta 95 on reserve at 155,691 km
  (`vehicle-history.md`).
- **Tests:** the start after about 14 hours outdoors at −2.5 °C, on the
  display (album, 9:58–9:59).
- **Changes after:**
  - *measured:* `StartCrank` **1.47 s**, the longest on record (1.41 on
    the failed start of 31/10), `StartDip` **0**; coolant 2 °C, oil 5 °C,
    the display's supply 12.5 V (*owner*, the album);
  - *felt:* the start a little longer but clean; **for the first second
    or two the valvetrain clattered, then stopped** — the first time
    the owner has heard it (*owner*).

## 8/11 — the idle on the display, after the OMV fill

- **Repairs:** 47.61 l of OMV to the click at 155,707 km, on top of the
  4.76 l of Efecta 95 (`vehicle-history.md`).
- **Tests:** `IdleHealth`, `Misfires` and MisfAvg at home, oil 97 °C, the
  everyday state, about a minute.
- **Changes after:**
  - *measured:* `IdleHealth` **70–75**, `Misfires` **9–12**, MisfAvg
    **12.5** since the start at the pump (*owner*).

The drive mostly gentle on the last of the fuel, a little higher revs
after the fill (*owner*). Part of `plan.md` 8's baseline.


## 9/11 — the hydrogen decarbonisation, captured from home to work

- **Repairs:** a hydrogen decarbonisation at Bez Karbonu, Prague
  (oxyhydrogen, a machine of 800 l/h run at about 60 %): the gas into
  the intake behind the MAF, the engine held at 1,750–2,150 rpm by the
  provider for about an hour, oil 97–106 °C, the last two minutes at
  idle (`vehicle-history.md`; `plan.md` item 8, done).
- **Tests:** one capture from home to work (`44`–`46`) with 014/001/003
  throughout, a warm stop in the everyday state with a 30 s cut on 4
  before the clean (stop 3) and after it (stop 7); 032/055 four times;
  the fault memory at every phase, cleared by the owner at the end;
  S22's tick filmed during the clean and at stop 7 (at idle and about
  1,120 rpm).
- **Changes after:**
  - *measured:* stop 3 `IdleHealth` **90** for five minutes, then **50**;
    stop 7 **57–63** throughout. **Cylinder 3's swell gone at stop 7** —
    its weak strokes 25 → 5 per 1000, 014 1.03 % → 0.12–0.14 % of
    combustions; **3's floor (−9 % after stop 3's cut, −8 to −9 % at
    stop 7) and the settled level kept** (`cylscan.py`, 12/11; *this
    read "its share of the dips 48 % → 23 %, its steady deficit 7–14 % →
    0–3.6 %; 4's deficit (5–8 %) kept" until then*). With the gas flowing at idle,
    **no dips at all** and `IdleHealth` 14–29. The tick unchanged. No
    code but the cut's; 032 −7.8 / +6.3 % unchanged, 055 −1.13 → −1.05;
  - *felt:* more unsettled at the provider straight after the clean,
    014 still counting (*owner*, 11:26); **"a little calmer"** on the way
    on, which he no longer trusts himself to judge (*owner*);
  - *not known:* whether 3's calm start lasts — one stop each side. *Answered 10/11 evening (`47`): it did not, the swell back on 3 a day later.*

Read in a cloud session the same day (`open.md` S1, *The clean of
9/11*; S3); S22, the tick, closed the
same evening as the clean's own sound (`refuted.md` D11). The capture's
cylinders were re-read 12/11 with `tools/cylscan.py`, whose count does
not slip (`open.md`, *Naming the cylinder*).


## 9/11 night — the lambda probes read, before the front probe's swap

- **Tests:** standing outside from a cold start, VCDS 001/033/036 from
  coolant 73 °C (23:47–00:02): the warming idle, then loads off, the A/C,
  loads off, 1,500 rpm for 1 minute, idle — shortened at the owner's
  decision (a housing estate near midnight); 041/032/055 once; the fault
  memory before and after, empty (`plan.md` 8c, the reading before).
- **Changes after:**
  - *measured:* the rear probe sinking towards lean at every idle, below
    0.2 V by the third, back near 0.6 V after 1,500 rpm; not lifted by
    the A/C; heaters 27–31 Ω front, 22–24 Ω rear; 032 −7.8 / +7.0 %, 055
    −1.17 g/s unchanged; `IdleHealth` on the display 130–140 loads off,
    90–100 with the A/C (*owner*);
  - *felt:* the valves' ticking loads off, not with the A/C; a puff into
    the exhaust loads off (*owner*).

Read the same night (`open.md` H11, *The reading before the swap*; S2;
`refuted.md` D11 for the tick, not reopened).

## 10/11 — both lambda probes replaced

- **Repairs:** both probes replaced by the owner in the garage, front
  Bosch `0 258 006 978`, rear `0 258 010 032`, tightened by hand to
  about 50 Nm estimated; the leads below tidied; the plugged spare boss
  left as it was; the battery left connected (`vehicle-history.md`;
  `plan.md` 8c).
- **Tests:** the old probes' tips photographed — **the front's coated in
  a cracked grey-beige layer, the rear's dark and clean**; the
  converter's outlet face seen through the rear probe's boss with the
  borescope: light grey, the cells regular, nothing melted or sooted
  (`photos/converter-outlet-borescope-2026-11-10.jpg`).
- **Changes after:**
  - *measured:* the reading after the swap, the same day (next entry).
    *This said "not known: everything — the reading after the swap is
    next" until it was read.*

Read in a cloud session the same morning (`open.md` H11, *The old
probes seen*).

## 10/11 — the probes read after the swap; the battery disconnected

- **Repairs:** **the battery disconnected** by the owner after parking
  at work, every adaptation to relearn (`plan.md` 8d).
- **Tests:** from a cold start after about 3½ hours standing, the
  garage door open, VCDS 001/033/036 through the phases of 9/11 night
  (the warming idle, loads off, the A/C, loads off, 1,500 rpm for 1
  minute, idle); 041/032/055 once; then the drive on to work, about 29
  minutes, VCDS 014/033/036, and a warm stop at the end in the everyday
  state, the A/C off, oil 101–102 °C; 032/055 and the fault memory
  before, between and at the end (`plan.md` 8c, done).
- **Changes after:**
  - *measured:* **the new rear probe flat at 0.59–0.60 V for 18
    minutes of idle** (9/11: sinking within the first phase), **then in
    one sample the front's swing**, 0.07–0.78 V, until the 1,500 rpm;
    flat again at the last idle and for the first 1½ minutes of the warm
    stop, spells of the swing after; on the road 0.51–0.59 V in the
    steadier minutes; `IdleHealth` loads off **112–140**, the A/C
    **66–75**, the warm stop **48–90**, `Misfires` 3–7 there (*owner*);
    014 0.24 % of combustions at the stop; **032 −7.8 / +7.0 → −6.3 /
    +5.5 %** over the drive, 055 −1.06 → −1.18 g/s; heaters 26.8 /
    21.7 Ω, on; no code;
  - *not known:* where 032 settles from zero on the new probes
    (`plan.md` 8d) — *read that evening: back to −6.3 % within 37
    minutes (below)*.

Read in a cloud session the same day (`open.md` H11, *The reading after
the swap*): the old probes carried most of the lean mean, the idle was
as rough without it. The radiator fan not heard at the rear probe's
switch, 11:54 (*owner*). VCDS dropped at the start; the log continues in
its `-2` file.

## 10/11 evening — the relearn drive after the battery disconnect

- **Repairs:** **098 run by the owner** on reconnecting the battery;
  **P0137 cleared by the owner** at the end, which resets 032.
- **Tests:** 032/055 and the fault memory before the start (all zero,
  empty); **the drive home from work captured** (`47`, the MFD out)
  with VCDS 014 032 036 throughout; queues, the A/C twice, a brisk
  stretch, a warm stop of about 10 minutes in the everyday state with
  the hazard lights on as well (*owner*), the
  A/C off, no cut; the fault memory, 032/055, 030/033/036 and 041 at
  the stop; then **034, 046 and 037 under basic settings by the owner**
  (`48`, photographed), the fault memory again (`plan.md` 8d, done).
- **Changes after:**
  - *measured:* **032 0.0 / 0.0 → −6.3 / +6.3 % within 37 minutes**,
    −3.9 / +7.0 at the end; 055 0.00 → −0.91 g/s; `IdleHealth` at the
    queue stops 49–92, the warm stop 52–84 a minute for 8 minutes,
    **then 36–45 for four** (17:38–17:42); 014 0.15–0.24 %; **cylinder
    3 with 73 % of the weak strokes again**, its deficit falling in one
    step from −22 to −9 % at 17:38 (`cylscan.py`, 12/11; *"3 leading
    the dips again, 41 %" until then*); **the rear probe's signal falling
    under load from 16:57 and 0.000 V at full load from 17:29, P0137
    sporadic**; at the stop the front probe switching 0.06–0.73 V, the
    rear 0.03–0.14 V, heaters 25.5 / 22.9 Ω; 034, 046, 037 OK, the rear
    probe back at 0.535–0.575 V by 17:48; the fault memory empty at
    17:50;
  - *felt:* in the queue at 100–102 °C of oil the seat jerks "as always
    when the idle is unsettled" (*owner*);
  - *not known:* what made the calm of 17:38–17:42 — it began before
    the clear of P0137 (17:40:05–17:41:44, VCDS's 0x200 on the bus) and
    the basic settings (from 17:41:44 on the bus); what failed on the
    rear probe's signal (`plan.md` 8e).

Read in a cloud session the same evening (`open.md` H11, *The relearn
drive*; S19; S23, added at the owner's request): the split is not the
old probes'; the idle and 3's lead as before the clean.

## 10/11 night — the probes' harness found damaged and taped

- **Repairs:** the rear probe's heater lead and the front probe's signal
  earth, each cracked on the harness side inside the black box under the
  car, wrapped in PVC tape, then the whole bundle wrapped so it cannot
  move or be pressed, Tesa fabric tape over all of it; the probes'
  spare lead left outside the box (*owner*).
- **Tests:** the connectors and leads looked at under the box; which
  wire meets which of the probe's own (*owner*, photographs).
- **Changes after:**
  - *not known:* whether S23 comes back and where 032 relearns — the
    drives after read it (`plan.md` 8f).

Found that evening (`open.md` S23, *Found at the harness*); the leads
had been tucked into the box with the harness that morning.

## 11/11 evening — the charcoal canister found bypassed

- **Repairs:** the rubber elbow that joined the two lines cut off;
  **the canister plumbed back** — the line to N80 (the thin one with the
  red mark) to the canister's wider port, the line from the filler neck's
  valve to its narrower one, as the lines reach (*owner*; which port VW
  meant for which was not found; the two top ports pass freely into
  each other, so the canister works either way, *reasoned*), each
  with a new rubber piece, eased on with a heat gun; the tank's line,
  set crooked by years joined, bent back with heat; **a clip on every
  end**, and the tank's line tied above the joint so the rubber does not
  carry its bend (*owner*; the album, 19:21–20:02).
- **Tests:** the right rear wheel and the wheel arch liner off; the
  canister and its hoses looked at and photographed (the album,
  17:02–17:27); the valve at the top of the filler neck taken out and
  blown through; the line to the engine blown through with N80 on it
  and off it (*owner*); **the oil level read and photographed**, the car
  standing in the garage (the album, 20:51:55; `plan.md` 6i).
- **Changes after:**
  - *measured:* **the oil about another 0.5–1 mm lower than on 5/11**,
    a little under the top mark (*owner*, given 12/11; the photo agrees:
    the film ends a few millimetres short of the mark); the odometer not
    noted, between 155,853 (10/11) and 155,969 km (12/11) by the bus;
  - *measured:* **the line from the tank joined straight to the line to
    N80** through a rubber elbow with a worm clamp; **the canister's
    port open, nothing on it**; dried white runs on its side (*owner*,
    the album);
  - *measured:* **the valve at the filler neck, VW `1C0 201 756`** (the
    last digit not clear; the album, 17:45:43): **by mouth nothing
    passes either way unless it is moved** (*owner*); the line to the
    engine: with N80 on it nothing, or hardly; off at N80 it passes,
    not easily (a long line under the car) — **not blocked**; the
    canister has its vent to the air at the bottom (*owner*);
  - *measured, later that evening:* the valve **passes held as it sits
    on the car**; upside down nothing passes unless it is shaken — a
    gravity valve, working (*owner*; the first try had it upside down);
    **the canister passes**: in at either top port, out at the other,
    and with that one closed out at the vent, a little harder (*owner*);
    with both top ports closed nothing passes from the vent; the line
    across its top the mould's, not a crack (the album, 18:55); the
    canister out, **`1HM 201 801 B`**, nothing rattling, dry inside to
    the borescope (*owner*);
  - *not known:* who bypassed the canister and when — not in the
    owner's time.

What 25/10 and 6/11 called the canister's side of N80 was the tank's
line. `refuted.md` D14 (S21), H16; the summer overpressure at the filler cap reported
the same afternoon. The canister goes back, plumbed in (`plan.md` 8j).

## 11/11 just after midnight — the first start after the harness was taped

- **Repairs:** the battery back in, **098 run, OK** (*owner*).
- **Tests:** a cold start and a few minutes' idle, VCDS 030/033/036
  logged (`vcds/vcds-harness-taped-cold-030-033-036.csv`); 032/055 read
  once; the MFD watched.
- **Changes after:**
  - *measured:* the rear probe healthy-shaped after warming (0.535–0.575
    V flat), then 0.31–0.61 V with the front's swing, never zero; the
    front switching normally; 032 0.0 / 0.0, 055 −1.12 / 0.00 g/s;
    `IdleHealth` 64 at 1–2 minutes, `Misfires` 1 (*owner*, the MFD);
  - *not known:* whether S23 stays away on a hot drive.

Read the same night (`open.md` S23, *The first start after the tape*).

## 11/11 night — the first drive on the canister (8k)

- **Repairs:** none; P0137 (sporadic) found before the drive and
  cleared by the owner, which reset 032.
- **Tests:** VCDS 032 055 014 for 1½ minutes before the clear, then over
  the whole drive, 21:23–22:29 (`vcds/vcds-step8k-precold-*`,
  `vcds/vcds-step8k-drive-*`); at the last stop 001 033 014 and 001 036
  014 (`vcds/vcds-step8k-warmstop-*`); 032/055 at the end
  (`vcds/vcds-step8k-end-adaptations-032-055.csv`); the MFD at every
  stop; the engine bay recorded at the first warm stop (the album).
- **Changes after:**
  - *measured:* 032 −7.0 / +7.0 % before the clear; **from zero to
    −3.9 / +2.3 % at the drive's end, −3.1 / +2.3 after the last stop**;
    `IdleHealth` (the everyday state) 80 → 100–119 → 70–89 after the
    motorway (oil 102 °C), 35–50 with every load and the A/C, near home
    90–110 → 25–40 at 100 °C of oil and coolant; 014 zero through the
    last four minutes logged; **the rear probe 0.000 V at the last stop**;
    G62 cycling 99–106.5 °C there; **after the drive P0137 present and
    P0118 (G62) sporadic** (*owner* for the MFD figures);
  - *felt:* a tick once per cycle at the first warm stop, as during the
    clean but quieter; the idle calming and dropping a little in speed
    every so often, taken by the owner for the radiator fan; the MFD's
    coolant up to about 110 °C and once down from about 107 to 90 within
    seconds (*owner*);
  - *not known:* how far the canister and how far G62 made the calm last
    stop.

`refuted.md` D14 (S21), *The first drive on the canister*; S22 reopened; S23,
*Back, and steady*; S24 added. **Both codes cleared by the owner after
the session** (032/055 read first, 22:49), to see which comes back.

## 12/11 just after midnight — G62 cleaned, the old rear probe back

- **Repairs:** **G62's connector and the sensor's socket cleaned of old
  oil**, the sensor out and back with its O-ring and clip; **the old rear
  probe refitted** in place of the new one (*owner*; the album
  23:55–00:29).
- **Tests:** the coolant's level looked at; both rear probes measured
  cold with a multimeter.
- **Changes after:**
  - *measured:* the coolant's level fine; oil standing round G62's pins;
    the new rear probe's heater 8.3 Ω, the old one's 9.2 Ω, every other
    pair and every pin to the body open on both (*owner*);
  - *not known:* whether P0118 and P0137 come back on the next hot drive.

`open.md` S23, *Both rear probes measured cold*; S24, *Found*.

## 12/11 night — the drive on the old rear probe and the cleaned G62

- **Repairs:** none; P0300 and P0303 cleared by the owner after the stop.
- **Tests:** VCDS 032 036 001 over a 52-minute drive with a brisk
  motorway stretch (`vcds/vcds-step8n-drive-*`), 014 001 036 at the warm
  stop near home (`vcds-step8n-stop-014-001-036.csv`), 032/055 at the end
  (`vcds-step8n-end-adaptations-032-055.csv`); G62 looked at three times
  for a leak; the MFD at every stop.
- **Changes after:**
  - *measured:* **no P0137, no P0118**; the old rear probe 0.575 V at a
    warm idle, zero only on the overrun; G62 39–100.5 °C, no step; 032
    from zero to **−5.5 / +2.3 %**; **P0300 and P0303 stored, 35-00**;
    the limiter once (6,280 rpm); at the stop near home 014 +12 six times
    in 7.7 minutes; `IdleHealth` (the everyday state) 80–90 at 92–95 °C,
    70–90 after the motorway, near home 90–120 → 34–50 (*owner*);
  - *felt:* G62 dry throughout; the idle rougher than the night before
    until the long stop settled (*owner*);
  - *not known:* when P0303 was set, and whether the limiter set it.

The new rear probe goes back to the seller (`open.md` S23); S24's oil
was the fault, one drive; S3, *P0300 and P0303*.


## 12/11 — the captured warm drive on the canister (item 6)

- **Tests:** a 50-minute capture with the MFD out (`49`), VCDS 014 020
  033 over the drive and the first four minutes of the stop, 014 032 036
  for the rest (`vcds/vcds-step6w-*`); 032/055 before and after; the
  fault memory before, between and after; five full-throttle pulls to
  6,000–6,320 rpm; a warm stop of 18 minutes, oil 102 °C, the everyday
  state with the seat heater off until about 11:31, **no injector cut**.
- **Changes after:**
  - *measured:* the stop began rough — `IdleHealth` 76–89 for four
    minutes, **cylinder 3 swelling to −23 % of a stroke**, 014 at 0.69 %
    of combustions, 37 of its 40 rises on 3 — **then 3 stepped to −6 to
    −8 % at 11:19:30 with no cut, no load and no throttle**, and the
    stop held **30–44** for the last fourteen minutes, 014 silent but for
    one count on 4 at the end; the small dips there on all four
    (`cylscan.py`; `open.md` S1, *The first captured stop on the
    canister*); 032 −14.8 / +2.3 → **−7.0 / +8.6 %**, 055 −0.84 →
    −0.98 g/s; 020: cylinder 4 in 47 % of the full-load samples above
    3,000 rpm, to 12.7° there and 14.2° on a tip-in, 2 in 14 % to 6.0°
    near the limiter (S4); no fault code; the engine lamp lit only for
    its check before the start;
  - *felt:* frequent small shudders in the seat at 35–40 (*owner*; S1,
    his ruling the same day);
  - *not known:* whether the canister keeps the floor longer — fourteen
    minutes here with no second swell, one stop; settled it was no calmer
    than `44` and `48` before the canister (H16).

## 12/11 evening — the queue drive, VCDS one group at a time (6q)

- **Tests:** a 70-minute capture with the MFD out (`50`), 19 km, the
  A/C off, the everyday state; VCDS 014 004 003 while warming, then 003
  alone, 001 alone, and at the last stop 003, 001, then 004 055 014
  (`vcds/vcds-step6q-*`); 032/055 before and after; the fault memory
  before, at the stop and after; a last stop of 14.8 minutes slightly
  uphill, oil 100–101 °C, **no injector cut**; the phone at the
  tailpipe through it (6p's first half, three recordings, read that
  night).
- **Changes after:**
  - *measured:* in the queue cylinder 3 at −9.5 to −15 % of a stroke
    at every standing idle, `IdleHealth` 72; **at the last stop three
    swells of 3's to −23 or −24 % and two falls to −5 and −6 % with no
    cut**, the falls 108 and about 80 s, the bottoms 5½ minutes apart,
    `IdleHealth` 82–86 at the peaks and 36–48 at the bottoms, no settled
    floor; **mass air, the advance and the lambda regulation the same
    through swell, fall and floor** (under 1 % of air; the regulation's
    swing 1.5 s and about 5 % throughout); 014 19 rises in the stop's
    last 84 s, 16 on 3; 032 −7.0 / +8.6 → **−4.7 / +6.3 %**, 055 −0.93 →
    −0.97 g/s; no fault code; the engine lamp lit only with the engine
    off (`open.md` S1, *The queue drive, and what the ECU sees through a
    swell*); **at the tailpipe every weak stroke is a louder pulse**
    (+15 to +22 % for one 12 rpm down), and **3's pulse grows with its
    deficit and drops with the fall** — +11 % at −23 %, −7 % at −5 %,
    on its steady strokes too (S1, *The phone at the tailpipe through a
    swell and a fall*);
  - *felt:* an exhaust puff heard at the tailpipe at about 17:20, in
    the second swell's deepest minute, the puff he knows (*owner*; S2) — on the recording
    the loudest pulse, +77 %, is at 17:19:48.9, two firings after 3's
    deepest stroke;
  - *not known:* whether a seat or a dilution makes 3 burn late — the
    sound fits both; why this stop kept no floor where the morning's
    held fourteen minutes.

## 13/11 morning — the timing belt's marks (8i)

- **Tests:** a cold engine, the upper belt guard off, the crank turned
  by hand; the camshaft sprocket's OT mark set against its mark
  (*owner*; a tooth painted white beside it); the crankshaft pulley
  looked at from below and through the borescope; nothing loosened.
- **Changes after:**
  - *measured:* **the pulley's one narrow notch 30–60° of crank behind
    the groove on the block** (*owner*, by eye, a finger on the notch;
    first given as about 45°; **the same evening: 2–3 cm at least, more likely more, not over 5, along
    the rim, not misjudged**, the pulley's diameter not measured — about
    15–40° if it is 14–16 cm across, *reasoned*); no other notch, two wide cut-outs at 4
    and 9 o'clock read as balancing cuts;
  - *not known:* whether that is the belt out by 1.5–3 teeth or the
    marks misread — the direction holds only if these are the true
    marks (*owner*: the crank clockwise, the notch short of the groove,
    so the cam advanced; *the owner*, 14/11: not settled otherwise), the
    size is not settled: the flat full-load pulls argue against so many teeth; the piston at
    plug 1 was not looked at (*the owner*: not taking a plug out).

The owner decided to have the belt and the water pump renewed at a
garage (`plan.md` 8q), the mechanic to read the old marks first
(`open.md` A1).

## 14/11 — the new N80 fitted (8a, steps 1–2)

- **Repairs:** the purge valve N80 replaced with a new one of the same
  part (Bosch `0 280 142 353`), the old one kept; the small hose from
  N80 to the plastic line back to the canister renewed, the old one well
  worn; the hose on N80's other side left on, too awkward to reach.
- **Tests:** before the swap, the fault memory read (empty) and 032/055
  photographed (the album, 14:25): −9.4 / +7.8 %, −1.24 g/s.
- **Changes after:**
  - *measured:* on the first drive the same evening, nothing at the
    idle (the next entry).

Done cold, by the owner, ahead of the laptop session; photographs of the
valve, its hoses and N112's vacuum hose in the album.

## 14/11 evening — the first drive on the new N80, with 070 (8a)

- **Tests:** a captured drive of 20 km (`51`, 16:39–18:19, the MFD out,
  the everyday state) with VCDS 014 001 003 in three logs, the fault
  memory before and after each (empty every time), 032/055 at the end;
  basic setting 070 at both warm stops, the screen filmed.
- **Changes after:**
  - *measured:* cylinder 3 swelled four times at the two warm stops, to
    −19 to −26 % of a stroke, and fell to a floor of −2 to −9 % twice —
    as on the old valve; the common part 2.97 rpm rms (`49` 3.01, `50`
    2.94); 014 at 0.29 % of combustions at the pump's idle and one
    count in 7.7 minutes on the second stop's floor; 032 −9.4 / +7.8 %
    before the swap, −8.6 / +7.8 after the drive, 055 −1.24 → −1.19 g/s.
  - *felt:* 014 counting less than before, at zero from about 18:03 to
    18:10; small shakes in the seat at about 18:08 (*owner*).
  - *not known:* 014 through three of the four swells (VCDS was closed
    for 070); 032 after a gentle drive on the new valve.

070 would not start at the first warm stop, on the tank's reserve
(`Test OFF` for half an hour, 001 field 4 at `111111`; 034, 036 and 037
ran); after the fill it ran at the first try — the valve to 23.4 %, the
lambda controller to −7.8 %, 0.24 g/s, `TEV OK` — and did not run again
at two more tries. 003's throttle angle read under 2° at the pump's
idle (*owner*); it has before (`open.md`, *Where it stands*). Read in
`open.md` S1 and S3, *The first drive on the new N80*, and H16.

## 15/11 — the second drive on the new N80, gentle, with 014 070 004 (8a); the phone on the cam cover (6p)

- **Tests:** a captured drive of 15 km (`52`, 10:49–11:40, the MFD out,
  the everyday state, the A/C off) with VCDS 014 070 004 through it,
  070 as a measuring block; the fault memory before and after every
  log (empty every time); 032/055 before and at the end; the owner's
  phone on the cam cover above cylinder 3 for ten minutes of the warm
  stop (11:17:41–11:28:07); the fuel filler cap opened at the stop.
- **Changes after:**
  - *measured:* 070's field 1 shows the ECU's own purge; at the warm
    stop of 18½ minutes it ran two phases, and cylinder 3's three
    swells (to −20, −24 and −24 % of a stroke) came with the valve shut
    and open alike; b7 falls from 29 to 24 with the valve open; 014 at
    0.31 % of combustions over the stop, 0.78 % in the second swell,
    91 % of its standing rises on 3; the common part 2.63 rpm rms; 3's
    floor −8.2 %, a minute at the longest; 032 −8.6 / +7.8 % before,
    −9.4 / +5.5 % at the end (read while driving), 055 −1.18 →
    −1.31 g/s; the supply 13.4 → 13.1 V and the intake air 13.5 →
    30 °C through the stop, neither with the swell; on the recording
    no tick at 3's place, in the swell or out of it.
  - *felt:* the cold idle "cleaner" at about 10:57, oil about 24 °C;
    no hiss at the filler cap (*owner*).

The ECU ran the purge valve's test by itself at an idle on the way
(11:06:51–11:07:08: the valve to 39.1 %, the lambda controller to
+7.8 %, 0.08 g/s, `TEV OK`). The radiator fan came on at about
11:20:15, coolant 99 °C (*owner*). 8o, the drives with N80 unplugged,
dropped on this drive's 070. Read in `open.md` S1, *The second drive
on the new N80* and *The phone on the cam cover through a swell and a
fall*, S3 and H16.

## 15 November 2026 — 8h, the loads against the sensors' voltages

- **Tests:** a captured drive (`53`) with full pulls on the motorway,
  then a warm stop of 39 minutes, oil 101 °C, the everyday state:
  ten minutes of plain idle on VCDS 014 055 036, then the A/C (with
  blower 1), the rear window heater, main beam and the blower on 4,
  about 45 s each, three rounds on 004 033 036, 004 060 002 and
  004 026 041 (the blower on 3 in the first, redone on 4); the fault
  memory before and after every log (empty every time); 032/055 at the
  end.
- **Changes after:**
  - *measured:* only the supply steps with a load (−0.25 to
    −0.63 V); the ECU's coolant sender moved only with the cluster's,
    the throttle's second sensor only with the first, the air mass and
    the knock sensors only with the A/C's load, the front probe not at
    all; the front heater's resistance figure one count down with the
    supply; the rear probe +0.02 to +0.07 V, not resolved. No swell in
    the ten minutes of plain idle (cylinder 3 at −12 to −6 % of a
    stroke), 055 and 036 steady through them; three swells, to −20,
    −20 and −22 %, with the loads. 014 at 0.12 % of combustions in the
    plain idle; 032 −5.5 / +6.3 %, 055 −1.54 g/s at the end.

The drive home was not recorded. Read in `refuted.md` C26 (until 26/11 `open.md` H21, *8h, the loads
at a warm stop*), and S1, *8h's plain idle and its loads*.

## 15 November 2026 evening — the supply at the battery against the MFD

- **Tests:** a multimeter on the battery's terminals beside the MFD,
  warm, the engine running, about 20 minutes after the drive home; the
  MFD's DisplayVolt calibrated against it (four uploads) and read again,
  the ignition on and the engine running, and with main beam.
- **Changes after:**
  - *measured:* 13.57 V at the battery with the MFD at 14.0; 13.50 V
    with main beam, the MFD at 13.7; then, the MFD calibrated against
    the battery (DisplayVolt's column 17 = 27.3, `mfd15`: 12.4 against
    12.36 V, 13.7 against 13.7), 11.7 V on the MFD against 12.12 V at
    the battery with main beam and the engine stopped.

The MFD reads 0.2–0.4 V high; the battery barely moves for main beam,
where 004 fell 0.54–0.63 V at `53`'s stop. Read in `open.md` H4, *The
supply as the ECU sees it, against the battery*.

## 15 November 2026 night — the air mass meter's plug (8y, first part)

- **Tests:** the meter's plug off, looked into and photographed (the
  album, 23:47–23:59); the car's half measured with the ignition on,
  the engine not running.
- **Changes after:**
  - *measured:* contact 4 to the engine's earth 5.002 V, 4 to 3 the
    same; 1 to 3 4.6 V; 2 to 3 40 mV; 5 to 3 9.8 mV; every contact
    in the car's half holds when pressed from the front (*owner*,
    16/11).

**The red lock in the car's half of the plug is broken** — its lower
edge chipped and its end at the last contact gone
(`photos/maf-plug-2026-11-15-harness-lock.jpg`) — **and pieces of it lie
in the meter's half, in the recess under contacts 2 and 1**
(`-debris.jpg`, `-meter-side.jpg`); the gold pins clean and straight.
The owner is getting them out. VW's figures for the plug off are met
(4.5–5.5 V on 4; 2 dead with the engine off, as it should be). Read in
`open.md` S19, *The meter's plug and its earth*.

## 16 November 2026 just after midnight — the ECU unplugged, an earth point by it found corroded (8y)

- **Tests:** the battery disconnected (032 and 055 reset with it); the
  ECU's plug off and looked at (the album, 01:09); the earth point by
  the ECU looked at (01:10); the meter's wires measured to the ECU's
  plug, VW's third part (an OWON B35T on its lowest Ω range).
- **Changes after:**
  - *measured:* contact 3 to pin 12 0.2 Ω, 4 to 11 0.4 Ω, 5 to 13
    0.5 Ω, with the leads alone 0.2–0.5 Ω — inside VW's 1.5 Ω; the
    earth point's rings and stud read nothing steady (open to 5–10 Ω
    on the bare surface, the leads' figure where the probe was scraped
    through).
  - *not known:* the earth point's resistance under current; whose
    earth it is.

**The earth point is corroded**
(`photos/earth-point-by-ecu-2026-11-16.jpg`): green verdigris on the
crimps and the wires behind them, one ring white with corrosion, dirt
around it. The ECU's plug and pins clean. The meter's three wires to
the ECU are whole. *The figures were first read 0.002–0.005 Ω off the
meter's display, which reads 000.5 Ω (the album, 01:39).*

## 16 November 2026 night — the earth point by the ECU cleaned; the first start after it

- **Repairs:** the earth point by the ECU cleaned — both rings, the
  stud and its nut sanded to bare metal, **the rings not re-crimped**
  (no spare rings), the crimps green on the outside left as they are
  (*owner*; `photos/earth-point-by-ecu-2026-11-16-before.jpg`,
  `-cleaned.jpg`); the battery reconnected.
- **Tests:** a cold start, idling (the MFD in).
- **Changes after:**
  - *measured:* `IdleHealth` **50–60** while the secondary air ran,
    then **up to over 150** after it (*owner*) — every captured cold
    start reads calmer in its first two minutes and 110–160 after
    (`refuted.md`, S23's first start after the tape), so the shape of
    every cold start, at its top.
  - *not known:* the earth's voltage under current, before or after
    (not measured); 032, from zero after the battery's disconnect.

A cold reading says nothing about 8y: its reading is 032's idle cell
after two or three drives (`plan.md` 8y).

## 16 November 2026 night — the first drive after the plug and the earth (8y's reading)

- **Tests:** a gentle drive of about 30 minutes with the MFD; 032,
  055 and 014 read at the end (the album, 03:18–03:19).
- **Changes after:**
  - *measured:* **032 −5.5 / +5.5 %** from zero; 055 −0.12 / −1.11 →
    −0.02 / −1.22 g/s at 800 rpm, load bits `0000`; 014 0.

The idle cell back where it relearns to after every reset: the plug and
the earth point were not its cause (`refuted.md` C27).

## 16 November 2026 — P0300 and P0303 stored on a drive, no lamp

- **Tests:** the fault memory read by the owner after the day's
  driving (the album, 13:56).
- **Changes after:**
  - *measured:* **16684 P0300 35-00, 16687 P0303 35-00**; the engine
    lamp neither lit nor flashing (*owner*);
  - *not known:* on which drive, at what odometer, whether it was
    cleared.

The second without an injector cut in four days (`open.md` S3). The
same day the owner set the belt for 7/12 and decided to renew the
lower manifold's gasket and the injectors' lower O-rings himself
before it, with VW's parts (`plan.md` 8z). **The hiss (S11) heard
lower down** the same day: hardly above the cam cover, clearly a head's
height below it, to his ear a fault — perhaps placebo, *owner*
(`open.md` S11).

## 16–17 November 2026 night — the lower manifold's gasket renewed (8z); the injector circuits measured (6m)

- **Repairs:** the lower intake manifold off and back on a new Elring
  `165.210`, the upper on a new Elring `271.230`; the manifold, its
  injector bores and the faces washed in benzine; the injectors back
  on their old lower rings, each oiled, **2 and 3 swapped**; the lower
  manifold at 20 Nm, the rest at 10 Nm; the battery off throughout;
  **the throttle's adaptation (098) run** after it went back on.
- **Tests:** the valve cover's nuts tried; the plug leads' ends, the
  injector seats and bores, the old gasket, the flange against a
  square, the inlet ports and valve 3 open, looked at and photographed
  (the album, 00:00–01:59, each set 1-2-3-4); 6m with a multimeter.
- **Changes after:**
  - *measured:* each injector 16.1, 16.1, 16.0, 16.0 Ω (leads 0.1 Ω);
    contact 1 to contact 1 0.2 Ω on all six pairs and to T3's supply
    pin; flexing the loom moved nothing;
  - *measured, the next morning* (`54`, the entry below): 3's deficit,
    floor and swell as before, 2 still the strongest.

Nothing found that marks cylinder 3 out. The cover's nuts tight and its
joint dry; the VW leads' ends all clean inside; every manifold bolt
stiff; the four lower rings and injector 4's collar sound. The original gasket whole round each port, only its lower strap
torn; oil along the flange's edge at every runner and across the land
at 4, an oil film in the injector bores (most at 4, then 3), layers of
oil and sludge at 2 and 3; the flange rocks on a square by a hair in
the middle. **A brown liquid stood round the backs of inlet valves 2,
3 and 4 before anything was washed** — entered as evidence for H18 and
H3, not a symptom (*the owner's decision*); H3 refuted the next
morning (`refuted.md` C28). Inlet seat 3, open, looks
sound as far as it shows. `open.md` H3 (*Oil soaked into the joint*),
H18, H4.

## 17 November 2026 — the first start and drive on the new gasket, captured (8z, 8x)

- **Tests:** the capture `54` from before the ignition, the MFD out;
  VCDS 032/055 before and after, 001 032 070 from the cold start, 014
  032 070 through the warm stop, 014 020 033 on the pulls, 014 001 003
  home; the fault memory before and after every log; the hiss and the
  puffs listened for (*owner*).
- **Changes after:**
  - *measured:* **3 −12 and −10 %, 2 +6 and +5 %** at the two warm
    stops — the deficit did not follow injector 3 to 2; 3's floor
    −8.6 %, its swell to −22 %, the common part 2.96 rpm rms, the
    grade 63, all as on `49`–`53`; 014 zero until 07:13 (fresh
    adaptations), then 88 % of its rises on 3; 032 from 0.0 / 0.0 to
    −6.3 / +7.8 %, the idle cell learnt with 070's valve shut, 055
    −1.16 g/s; cylinder 4's knock as before; the acceleration on the
    pulls as before, within a tenth; no fault stored, the engine lamp
    lit only with the engine stopped;
  - *felt:* the idle the same; the exhaust puffs and the hiss still
    there; it pulls better to high revs, by his own reading perhaps
    placebo or the cold air (*owner*), not shown by the pulls;
  - *not known:* whether the pull was better at a like intake air
    temperature (004 not logged).

No fuel leak at the start. The first crank caught and died, the second
started it — as after every time the rail has been out (*owner*). The
limiter held in 2nd and 3rd, by his account the first time so, with no
misfire counted under load. **The gasket and the injector are cleared**
(`refuted.md` C28, C29); the ranking re-read with the owner.
`open.md` S1, *The first stop on the new gasket*; S3, S4, S19.

## 18 November 2026 — the first can of BG 44K Platinum (6t)

- **Repairs:** the first of 6t's two cans of BG 44K Platinum (`208`),
  poured in at a 4 l top-up of OMV at 156,365 km, about 25 l in the tank
  with it (21 l indicated before, 24–25 after; *owner*).
- **Tests:** `IdleHealth` on the MFD at the day's warm stops, the
  everyday state: **50–70, 70–90 in the waves** (*owner*).
- **Changes after:**
  - *felt:* the idle as on the days before (*owner*);
  - *not known:* whether the stops came before or after the can, and
    the cleaner's effect — 6t reads it at the end of the second tank.

The can went into about 25 l, not the 15–20 l the plan named: the tank
was not run down further first. `open.md` S1, the display table.

## 18 November 2026, evening — the first drive home on the 44K can

- **Tests:** `IdleHealth` and `Misfires` on the MFD through the drive
  home, a queue with much slow crawling and a few standstills, then a
  standing stop of about five minutes; oil 103 °C, the everyday state
  (*owner*).
- **Changes after:**
  - *measured:* `IdleHealth` **60–70** at the first stops, **then 30–50,
    mostly 34–45, lowest 32**, `Misfires` **3**; at the stop **3's
    swell after about three minutes, 60–70**, `Misfires` **4**, **then
    back to about 35 ± 2**, fairly steady, `Misfires` **2**, **then 31–32
    at the lowest and 35–40 again**, `Misfires` **1**, then 30–40, steady
    at 35–37, **then 25–29** about ten minutes into the stop, **then
    another swell, 50–60, about half a minute, then under 40 again**, further swells to 60 at most,
    each falling straight back; **nothing above 73 over the whole
    drive**, 73 only at the start, not yet fully warm; **then the engine off
    about five minutes and restarted warm: 60–70 after the start, then
    50–60, `Misfires` 0**; **then about ten minutes of brisker
    driving and a stop: 40–50, within a minute 70–90, in about three
    minutes 50–60 and slowly falling, at moments towards 40, then
    holding about 50–60** (*owner*);
  - *felt:* small shudders in the seat even at 35–37 (*owner*), as at
    12/11's stop; after the brisker stretch "more like before" (*owner*);
  - *not known:* whether the cleaner made the calm — one drive, the
    same range read on 10/11 evening and 12/11 night with no cleaner,
    and the swell came as at every warm stop; 6t reads it at the end of
    the second tank.

MisfAvg is not used: the converter or its wiring dropped out now and
then on the drive, so its mean since the start did not cover it
(*owner*). The calmest queue on the display (5/11 evening 51–54 with
the A/C, `50`'s queue 72 on the bus). `open.md` S1, the display table.

## 19 November 2026 — a gentle drive to work on the 44K can

- **Tests:** `IdleHealth` on the MFD through the drive to work, very
  gentle, never over 3,000 rpm, no long standing idle; the everyday
  state (*owner*).
- **Changes after:**
  - *measured:* **about 100** shortly after the start, cold; **50–60**
    at the traffic lights; **about 100** at arrival, oil 100 °C (*owner*);
  - *not known:* the cleaner's effect — 6t reads it at the end of the
    second tank.

Before the start the MFD showed the converter's bus fault again; moving
the display brought it back and it held the whole drive. `open.md` S1, the display table.

## 19 November 2026 evening — home on the 44K can, high revs at light load

- **Tests:** `IdleHealth`, `Misfires` and MisfAvg on the MFD through
  the drive home, about 50 min: queues, and long stretches in 2nd at
  high revs but light load, the pedal gentle; then about 15 min of
  standing idle; the everyday state (*owner*).
- **Changes after:**
  - *measured:* **mostly 40–50**, waves to **62** at most, lowest
    **35**; `Misfires` 1–6; **MisfAvg 4.1** with StartCrank shown;
    oil 101 °C; the waves to 62 only at the stop's start, then **55** at most
    over about ten minutes, 35–46 at times, `Misfires` 0–2, MisfAvg
    3.9, then **3.3**, still 3.3 at engine off; a wave of 45–54 about
    the fifteenth minute, the radiator fan cycling then (*owner*);
    after about 10 min off, a warm restart, standing: **40–60**,
    `Misfires` 1–2, MisfAvg 2.9 since that start, not comparable
    (*owner*);
    a drive on, high revs at light load again, and a stop: **90–110**
    for about three minutes, then 50 for a moment, then waves of
    60–70 (*owner*: no correlation with the drive before);
  - *not known:* the cleaner's effect — 6t reads it at the end of the
    second tank.

No drop-out of the converter all day after the morning's fault. `open.md` S1, the display table.

## 20 November 2026 — a restless day on the 44K can

- **Tests:** `IdleHealth` on the MFD through the morning drive and the
  evening's, the evening's a queue with the engine revved now and then;
  the everyday state (*owner*).
- **Changes after:**
  - *measured:* **80–100 all day, never under 70**, warm, the morning
    included; in the evening's queue **80–100** before the revs,
    **mostly 60–89** after them, at moments **50**, at moments **100**;
    oil 104 °C (*owner*: worse today); about five minutes into a stop
    **40–45**, `Misfires` 0, MisfAvg **6.0**, at moments **30–35**,
    then oscillating about **50–55**; the morning's cold start
    **150** after the secondary air stopped (*owner*: not seen for a
    long time; *this read 160 until he corrected it the same evening*)
    — inside every captured cold start's 110–160;
    nothing else different that day (*owner*);
  - *not known:* the cleaner's effect — 6t reads it at the end of the
    second tank.

`open.md` S1, the display table and *After high revs*; H13, *With a
cleaner in*.

## 21 November 2026 night — a short drive on empty roads, revved a little

- **Tests:** `IdleHealth` on the MFD at a standing idle after a short
  drive on empty roads, the engine revved a little; the everyday state
  (*owner*).
- **Changes after:**
  - *measured:* **40–60** about ten minutes into the stop (*owner*);
  - *not known:* the stop's start; the cleaner's effect — 6t reads it
    at the end of the second tank.

The converter's drop-outs went on.
`open.md` S1, the display table.

## 22 November 2026 — two short drives on the 44K can, not warm

- **Tests:** `IdleHealth` on the MFD at the idles of two short drives,
  the engine never fully warm, oil 66 °C at most, then a longer standing
  idle after them, held at 2,000 rpm to warm the oil to 93 °C; the
  everyday state (*owner*).
- **Changes after:**
  - *measured:* **70–90 most of the idling, at moments under 60**, both
    drives alike; **about 100** three minutes into the standing idle,
    oil 72 °C; **then 80–100 at oil 78 °C, `Misfires` 11, MisfAvg 8.9**
    (*owner*; *this read 80–90 until he corrected it minutes later*);
    **then, oil 83 °C, falling to 60–79, at moments holding at 60,
    `Misfires` 3, MisfAvg 7.1**; then held at 2,000 rpm to warm the
    oil, and **a minute after the pedal was released, oil 93 °C: 40–55,
    `Misfires` 5, MisfAvg 6.5** (*owner*);
  - *felt:* the idle unchanged (*owner*);
  - *not known:* where the standing idle settles once warm; the
    cleaner's effect — 6t reads it at the end of the second tank.

The converter ran both drives without a drop-out, 0x603's Unhealthy at
0 (*owner*). MisfAvg ran from a cold start about 1½ hours after the
previous short drive, so it holds the cold part. About 6 l of the first
can's tank left. `open.md` S1, the display table.

## 22 November 2026 evening — the first can's last stop, the second can in

- **Repairs:** the second can of BG 44K Platinum (`plan.md` 6t) into a
  full tank at 156,539 km, the first tank run down to 0.2 l indicated.
- **Tests:** a standing idle of about 40 minutes warm at the petrol
  station before the fill, the everyday state, read on the MFD — the
  first stop on the converter's 0x605 (each cylinder) and 0x606 (the
  drive's warm idles), photographed (the album 21:29–23:17).
- **Changes after:**
  - *measured:* 3 on its floor, −7 to −9.5 %, `IdleHealth` 32–39 at its
    calmest, for the first ~24 minutes of warm idle; then swells to −22,
    −23.5 and −15 % about 6–7 minutes apart, `IdleHealth` 56–67 in them;
    the drive's warm idle at 38.7 min: Health 48, Misf 2.5 a minute, the
    weakest −11.0 %, cylinder 3 (`54`: 67, 7.1, −12.0);
  - *not known:* the second can's effect — 6t's two captures at the end
    of its tank read it.

Cold, 4 was the weakest (−30 % in the first block, oil 26 °C) until
the secondary air ended, then 3, as at every cold start since 17/11.
0x603's Unhealthy latched at the end from changing the display's
settings in oDSS (two sensors' Max, the rev LED off), the error counters
at 0 (`mfd15` CLAUDE.md, *Operating oDSS puts errors on the CAN bus*).
`open.md` S1, the display table and *The swell's shape*.

## 22 November 2026 night — the second can's first drive and stop

- **Tests:** 24.5 km on the new tank, the limiter several times and a
  motorway stretch, then a warm standing idle of about 25 minutes near
  home, read on the MFD and photographed (the album 23:56–00:27); at
  home the fault memory and 032/055 with VCDS (*owner*, the album 00:29).
- **Changes after:**
  - *measured:* 4 the weakest for the first four minutes (to −15 %),
    then 3's floor and its first swell after about 12 minutes (to
    −20 %), a second straight after; the drive's warm idle at 25.2 min:
    Health 61, Misf 3.8 a minute, the weakest −11.0 %, cylinder 3; the
    fault memory empty, 032 −4.7 / +7.8 %, 055 −1.28 g/s;
  - *not known:* the second can's effect — 6t's captures read it.

0x607 at power-up held the evening's drive (Health 48, Misf 2.5, the
weakest −10.5), so the converter's drive record works on the car. 4's
early weakness is a note to this stop; whether it is S4's is not known
(`open.md` S1, the display table).

## 23 November 2026 — the second can's second drive, a swell at the end

- **Tests:** the morning drive to work, about 2 minutes of warm standing
  idle on the way, then about 10 minutes left idling at the end, the
  everyday state, read on the MFD and photographed (the album 09:59).
- **Changes after:**
  - *measured:* oil 101 °C, coolant 99 °C; a swell of 3's, −21.0 then
    −18.5 % and falling at the photographs (1 +6.5, 2 +9.5, 4 +3.0),
    `IdleHealth` 84–87 in it, `Misfires` 4; the drive's warm idle at
    11.5 min: Health 74, Misf 6.2 a minute, the weakest −11.5 %;
  - *not known:* the second can's effect — 6t's captures read it.

0x607 held the night's drive exactly as it was shown live (61, 3.8,
−11.0). The swell came within 11.5 minutes of warm idle, as the night's
first did (`open.md` S1, the display table and *The swell's shape*).

## 23 November 2026 afternoon — two long stops, swells to −24.5 and −26.5

- **Tests:** two power-ups read on the MFD and photographed (the album
  14:27–16:44), the everyday state (no other said): a drive with a
  standing idle at the end, about 19 min of it warm (0x606; about 30 in
  all, *owner*), the engine off; then a second power-up with about 50 min
  of warm idle, a drive of about 3 min, about 45 min more of idle, then
  the drive on with a few minutes' idle in it.
- **Changes after:**
  - *measured:* oil 95–101 °C, coolant 95–99 °C, the supply 13.0–13.5 V;
    the first stop 3 at −8.5 to −10.5 %, `IdleHealth` 51–71; the second
    power-up **3 at −2 to −4.5 % with `CylNamed` clear in the blocks
    photographed at 6–7, 13.5 and 40–41.5 min of warm idle** (not
    watched between: the owner on calls),
    `IdleHealth` 32–50, `Misfires` 0–3, and **swells to −24.5 % (14:58,
    `IdleHealth` 71) and −20.0 % (15:30, 107)**; after the short drive 3
    at −11 to −14 %, 59–62; **−26.5 % after 16:20** (*owner*, not
    photographed); after the drive on, the last block (16:44) **4 the
    weakest at −7.0 %, 3 at −6.0** (1 and 2 +6.5, named), `IdleHealth`
    60–62, `Misfires` 3; 0x606 at the end, 103 min: **Health 61, Misf
    3.5 a minute, the weakest −13.0 %**;
  - *not known:* the second can's effect — 6t's captures read it.

`CylNamed` clear on the shallow floor is the naming at work, not a fault:
the strongest slot is called 2 only when it stands clear, and with 3
nearly level 3's slot comes as close as 2's (`docs/firmware/frames.md`,
0x605). −26.5 % is the deepest read on the display; the captures reach
−27 to −30 (`open.md` S1, the display table and *The swell's shape*).

## 24 November 2026 night — the earth point by the ECU brushed clean

- **Repairs:** the earth point by the ECU taken apart again: the two
  original brass rings (one brown wire from each of the ECU's two
  connectors, the smaller connector's ring the lower, as found), the
  verdigris on their crimps brushed off with a fine wire brush, tiny bits
  left under the strands, the same rings refitted on the flanged bolt;
  the ECU's two big connectors and its sockets sprayed with contact
  spray (*owner*; the album 22:40–23:07). The battery stayed on; the
  ECU unplugged for about an hour.
- **Changes after:**
  - *measured:* 032 and 055 all zero before the next drive (24/11
    23:56): the hour unplugged reset them; the drive is the next entry.

Not re-crimped: the only spare rings at home were solder-type, and a
soldered ring on an earth stiffens the wire where it vibrates
(*general*). What this leaves of `refuted.md` C27 is said there.

## 24–25 November 2026 night — the relearn drive after the earth (8aa)

- **Tests:** 032 and 055 cold before the drive; a drive of about 27 minutes
  with a motorway stretch and full-throttle pulls, then a warm standing
  idle of about 30 minutes (from about 00:25), VCDS 014 001 003 through
  it; 036 for a minute and 032/055 at the warm stop, 032/055 again over
  throttle blips and at home; the fault memory before and after each
  log; the MFD read and photographed (the album 00:29–01:14), the
  everyday state (no other said). No CAN capture.
- **Changes after:**
  - *measured:* 032 and 055 all zero before the drive (the hour
    unplugged reset them); **032 −2.3 / +3.9 % at the stop, −1.6 / +3.9
    after the blips and at home** — the idle cell nearest zero of any
    reading since 8/2026; 055 −0.28 → about −1.1 to −1.37 g/s; 036 R1-S2
    OK; the fault memory empty every time; 014 at the stop 53 in 31 min,
    0.11 % of combustions, its largest rise at the swell's start; oil
    98–101 °C; 3 at −3.5 to −8.5 % outside the swells, **swells from
    about 24 min of warm idle, to −17 and then −20.5 %** (00:49–00:57);
    a spell of 4's at −13 % at about 10 min (00:35–00:36, 3 at −4.5);
    `IdleHealth` 43–84 through the stop, **26–37 at its end**; 0x606 at
    18.7 min 62 / 3.7 / −6.5 %, **at home, 41.0 min: Health 56, Misf 3.4
    a minute, the weakest −7.5 %**; 0x607 (the drive before) 67 / 5.1 /
    −12.0;
  - *felt:* a very calm idle at the end, by this car's standard (*owner*);
  - *not known:* whether the cell's move is the earth or only the
    reset — the next drives' 032 tell (`plan.md` 8f, 8ab).

The calm stretch at the end is not new: 23/11 afternoon, before the
earth and on the same tank, read 3 at −2 to −4.5 % and `IdleHealth`
32–50. 3's swells came as before. What the earth may have changed is
032's idle cell (`refuted.md` C27). The owner's "1 the strongest, 3 and 4
alternating as the weakest" is partly the naming: the blocks where 4 read
+9 % had `CylNamed` clear (`docs/firmware/frames.md`, 0x605). Recorded
as one stop, not as a change of S1 (*agreed with the owner*, 25/11).

## 25–26 November 2026 night — both probes' sockets on new terminals (8e, its wiring)

- **Repairs:** both lambda probes' harness-side sockets renewed by the
  owner after midnight — the new housings that came with the new
  probes, all eight wires on VW repair wires `000 979 021 EA` with butt
  crimp sleeves and heat-shrink, each terminal in its old cavity; the
  bundle wrapped again; the corrugated sleeve's broken end held with
  PVC tape. **The old rear probe left on**, so the wiring is the only
  change.
- **Tests:** the parts looked at as they came apart (the album): every
  pin and both housings corroded, the heater's outer pin the worst in
  both, the front worse than the rear, the copper corroded inside most
  harness wires; **the blue wire (red seal) green with verdigris end to
  end in both sockets**; the terminal taken for broken in half split by
  design (read from the album, 26/11); **no earlier repair**
  (the owner's suspicion of 25/11 not confirmed).
- **Changes after:**
  - *not known:* whether either probe or 032 moves — the captured drive
    after it (`plan.md` 8ac).

The joints could not be rung through once fitted to the car (*owner*);
whether every sleeve holds is the drive's first question.


## 26 November 2026 early morning — the drive after the probes' sockets (8ac)

- **Tests:** 032, 055 and 036 cold before the start, the ignition on;
  VCDS 014 033 036 through the warm-up, a drive of about 32 minutes
  (town, a steady stretch, hard driving out of town to 4,960 rpm) and a
  warm standing idle of about 8 minutes (05:38–05:46), 032 and 055
  warm at its end; the fault memory before and after every log; the
  owner's basic settings 046, 034 and 037 at a warm standing engine
  (05:52–05:56, his own clicks); the MFD photographed through the stop
  and on to about 25 minutes of warm idle (the album 05:38–06:05), the
  everyday state (no other said). **No CAN capture**: the MFD in the
  car (*the owner*).
- **Changes after:**
  - *measured:* **both probes work on the new sockets**: no code stored
    at any of nine reads; the front probe switching about 80 s after
    the start, 0.09–0.73 V warm; the rear `R1-S2 OK` about 11 minutes
    from the cold start and through the rest of the drive; 046, 034
    and 037 all OK. **032 −6.3 / +7.8 % cold before, −3.9 / +4.7 % warm
    after**; 055 −1.42 → −1.14 g/s. 014 at the warm stop 10 misfires in
    8.4 min (1.2 a minute), inside the range of the first 8 minutes of
    the nine earlier warm stops logged that long without a cut (0 to 12.1
    a minute; 8aa's 2.7). On the
    display 3 at −1 to +1 % and 4 the weakest (−5.5 to −8.5 %) for the
    first 8 minutes, `IdleHealth` 53–82; **3's swell from about
    20 minutes**, to −18.5 %, gone within about two minutes; 0x606 at
    25.5 min **53 / 3.1 a minute / −7.0 %**, against 0x607's previous
    drive (25/11, on the old wiring) 82 / 5.2 / −11.0;
  - *felt:* a calm idle until the swell (*owner*); the hopping at a
    light pedal not reported;
  - *not known:* the stroke-to-stroke scatter by load, which needs a
    capture; whether 032's move holds (`plan.md` 8f).

One drive. 032's −3.9 is inside what the cell has read with nothing
changed (−3.9 to −9.4 since 10/11), so one reading does not show the
wiring's hand (`open.md` S19); the display's figures are those of 8aa's stop
(24–25/11 night) and 3's swell came as before (`open.md` S1).

## 26 November 2026 — the oil level

- **Tests:** the oil level read on the dipstick (*the owner*): **about
  1 mm under the top mark**, as the week before; the odometer from
  `plan.md` 8ad's capture (0x520): 156,868 km at its start.

## 26 November 2026 afternoon — the captured drive on the USBtin's new harness (8ad)

- **Tests:** 60 Ω across the USBtin's H and L before the ignition
  (*the owner*); the CAN capture (`55`, listen only) from the ignition
  on to the house, the engine running throughout from 14:14; VCDS 032
  055 cold before and warm at the end, 014 020 033 through the drive
  (two logs, the ECU dropping at 14:14:50), 026 014 standing in neutral
  with two slow sweeps to about 3,500 rpm, 014 020 033 home, 014 001
  003 at the house stop; the fault memory before and after every log.
  A drive of about 53 km (town, the motorway, **full-throttle pulls in
  3rd–5th to 6,438 rpm**, seven in 3rd and 4th, about 14:31–14:41, a queue), **a
  warm standing idle of about 29 minutes at a petrol station**
  (14:47:40–15:16:37), a queue home and **11 minutes standing at the
  house** (15:35:52–15:46:47), the everyday state, the A/C off.
- **Changes after:**
  - *measured:* **032 −4.7 / +6.3 % cold before, −5.5 / +7.0 % at the
    end** (8ac's end −3.9 / +4.7); 055 −0.92 → −1.17 g/s; the fault
    memory empty at all thirteen reads; the engine lamp never lit with
    the engine running. **At the petrol station 3 −10.7 %, 1 +10.2, 2
    +2.9, 4 −2.4** (`cylscan`): 3's swell to −16 % from about 2 to 12
    minutes, a fall to −3 % at 14:58:40, a calm phase with 2 at about 0,
    a second swell at 15:06–15:09 to −17 %, then after the sweeps **the
    calmest minutes, `IdleHealth` 33–44** (65–75 in the swell, 41–53
    in the calm phase; the owner's livewatch read 31 at 15:14); at the house 3 −9.1, 1 +6.8, 2
    +8.5, **4 −6.1** (4 the weakest in five of the first eight minutes),
    3's swell from its ninth minute to −17 %. 014 at standing idle **73
    in 20.4 min** in the drive log (0.23 %), **90 % of the standing rises on 3**,
    14 of 14 in neutral, 15 of 18 at the house. **020: no retard at idle
    in 1,837 samples** (not logged at the house, where 4 led); **on the
    pulls above 5,300 rpm 4 and 2 in 51 %, 3 in 22 %, 1 never — 4 about
    half as often as on 12/11 and 17/11**; 4 to
    **15.0 °CA** on tip-ins at 3,300–4,000 rpm and part load on the
    motorway after the pulls. 026 in neutral as before (4 over 1 by
    10–53 % at 1,400–3,350 rpm, 1 over 4 above). **The stroke-to-stroke
    scatter by load as on `54`**, the four alike;
  - *felt:* the idle restless at 14:52 (*owner*); **the hopping at a
    light pedal at about 15:23–15:24**, 25 km/h and about 1,900 rpm,
    for about 20 s (*owner*, "teď"); on the pulls 4 in 020 "no longer
    jumps nearly as much" (*owner*, off the screen);
  - *not known:* whether 032's idle cell goes on to −6 % or deeper (the
    second drive, `plan.md` 8f); why 1 leads and 4 trails at this
    drive's stops more than on any capture since early November.

The first of the two drives of 032 before 8ab. 3's floor and swell, 014
on 3 and the common part as before; the sockets moved neither the
scatter by load nor the idle; H21 settled against the same evening
(`refuted.md` C31, *the owner*).

## 26 November 2026 night — the scope set up on the desk; 6r's injectors dropped

- **Tests:** the owner's LHT00SU1 analyser set up on the laptop (its own
  USB cable faulty, another one enumerating it; WinUSB, `sigrok-cli`,
  PulseView) and the breadboard divider (10 kΩ in series, 1 kΩ to earth)
  calibrated on the desk off the analyser's own 5V pin: **a ratio of
  10.94**, the zero 0.105 V and 0.089 V a few minutes later; the owner
  looked at injectors 2 and 3 at the engine. Nothing measured on the car.

Contact 2 of the injector connectors sits towards the middle and on 2 and
3 is not reached with the upper intake on, only on 1 and 4; taking the
intake off for it is not worth the small chance of a finding (*the
owner's decision*), so 6r's injectors 3 and 4 were dropped and back-probing
3's wire at the ECU's connector not taken up. The scope stays for G28 and
G40 another day; `tools/injscope.py` written for it.

## 27 November 2026 evening — the supply against the fuses (8ab 2c)

- **Tests:** parked outside in the snow, coolant 2 °C at the start; the
  multimeter's black lead on the battery's minus, VCDS 004 beside it
  (*the owner*). **Ignition on, the engine off, a seat heater on**:
  004 11.69 V, the MFD 11.9, the battery 11.87, fuse 10 11.80, fuse 29
  11.78, fuse 32 0 (behind J17, the pump primed and off). **Running,
  past the cold fast idle and the secondary air pump, the same seat
  heater only**: 004 14.0, the MFD 14.3, the battery 14.24, fuses 10
  14.20, 29 14.16, 32 14.18, each the same on both pads, the readings
  moving by hundredths. **Running, every consumer on** (both seats on
  full, the rear window, the heated screens, the blower on full, the
  lights; the A/C switched on but not engaged by the engine): 004
  12.1, the MFD 12.4, the battery 12.68; **fuse 32 the highest, about
  12.7; fuses 10 and 29 0.3–0.4 V below it on both pads, steadily over
  several readings, 29 the lowest**; the lights made most of the
  difference — the fuses read alike until they went on. With the A/C
  and the rear window together the supply went under 12 V; everything
  was switched off and the engine stopped.
- **Changes after:**
  - *not known:* which feed fuses 10 and 29 share with the lights (the
    wiring diagram not read).

The first reading of step 3 had fuse 29 at 12.7 with 32; the owner's
repeated readings put 29 nearer 10 and then under it — when it changed
is not known, and the first may have had the fuses mixed up; the later
readings are the ones he is sure of (*owner*). 8ab's rule (`plan.md`) asked for the
earth point only if 004 fell more than 0.2 V short of fuses 10 and 29
or the gap grew by 0.2 V; it grew by about 0.1 V. **8ab ended there**, nothing
reset. **Later the same evening** (*the owner*): the fuse holder on the
battery read with every consumer on, the black lead on the battery's
plus — **20–40 mV to each of its five outputs**, so the 0.3–0.4 V lies
after it; photographed (the album 22:25–22:29: copper strands splayed
out of every ring's crimp, rust on the lower nuts; `open.md` S25). **Then
the ripple** on V~ across the battery: 0.1 mV off, about 17 mV at idle
with no load, 20–25 mV with every consumer on, brief jumps to 120 mV
(*owner*).

## 29 November 2026 — an oil leak found at the sump; oil topped up

- **Repairs:** engine oil topped up, about 0.2 l (*the owner*).
- **Tests:** the underside looked at; the dipstick read about 2 mm under
  the top mark before the top-up.
- **Changes after:** *not known:* the idle and the mixture — nothing was
  changed that could touch them.

A new source of an oil leak: **the oil cooler's line**, from below at the
sump forward to the cooler, under some rubber pulled over it as a
makeshift repair from before his ownership (`open.md` S28; *this said
"a hose the owner takes for the oil pump's; which line it is waits for a
photograph" until he named it the same evening*). Not the crankcase
ventilation, which was renewed; the garage may be asked at 8q.

## 30 November 2026 — two drives after three days in the frost; the second 44K tank at its end

- **Tests:** two drives read on the MFD and photographed (the display's
  album 09:17–09:18 and 09:52), the everyday state (no other said):
  after three days standing outside in frost, a cold start, driven off
  at once (*owner*); the first drive to 3.5 min of warm idle; a warm
  restart, a short standing idle, the second drive to 8.4 min of warm
  idle.
- **Changes after:**
  - *measured:* the first drive's end `IdleHealth` 82–85, `Misfires` 16,
    3 −7.0 then −10.5 % (1 +3.0, 2 +11.5, 4 −4.0), 0x606 88 / 7.6 a
    minute / −12.5 %; **the warm restart's short idle about 40, calm**,
    less so through the second drive and at its end (*owner*); the
    second drive's end 68–75, `Misfires` 6, 3 −11.5 % (1 +6.0, 2 +8.0,
    4 −2.0), 0x606 75 / 6.5 / −12.0 %; oil 101 °C, coolant 98 °C, the
    supply 13.4 V; the tank 4.7 l, 44 km of range;
  - *felt:* the cold start OK (*owner*);
  - *not known:* the second can's effect — read on the first capture
    after the tank (`plan.md`, *After a change*; `55` was the capture on
    the second tank).

0x607 at the first power-up held the drive before, not photographed, as
50 / 2.3 / −5.0 — the shallowest weakest on 0x606 or 0x607; at the
second, the first drive as 89 / 7.9 / −13.5. 156,953 km after the second
drive; the refill with plain fuel on the way home, about 10 km on, the
drive home not captured (*owner*; the next entry). The new rear probe (`plan.md` 8e) came the same day, to go in
that evening if it works out, with a new corrugated sleeve over the
probes' harness; the meter's plug parts (8ae) expected 1/12 (*owner*).
`open.md` S1, the display table.

## 30 November 2026 afternoon — home on the treated tank's last litres; the fill with plain fuel

- **Tests:** three short drives home read on the MFD and photographed
  (the display's album 16:45, 17:09–17:10 and 17:16), **short idles
  only** (*owner*), the everyday state (no other said): from work to the
  petrol station, 1.2 min of warm idle; after the fill to a parcel stop,
  1.6 min; then home, 0.5 min.
- **Changes after:**
  - *measured:* at the station `IdleHealth` 60–70, `Misfires` 6, 3 −7.0 %
    (1 +4.5, 2 +7.5, 4 −4.5), 0x606 72 / 6.9 / −7.0 %, the tank 2.0 l;
    after the fill 67–76, `Misfires` 6, `CylWeak` 4, 3 and 4 level at
    −6.0 % (1 +1.5, 2 +10.5), 0x606 70 / 7.3 / −7.5 %; at home 75,
    `Misfires` 3, 3 −10.5 % (1 +4.5, 2 +11.0, 4 −5.0), 0x606 73 / 7.3 /
    −10.5 %; oil 96–98 °C, coolant 93 °C, the supply 13.5 V;
  - *not known:* the second can's effect — read on the first capture
    after the tank (`plan.md`, *After a change*).

**6t's second tank ended** at the fill, 2.0 l indicated before it, plain
fuel after; the cluster's trip 0.3 km at 156,962 km (16:55), zeroed at
the fill. 0x607 at each power-up held the drive before as the EEPROM
had it — the station drive as 84 / 13.8 / not known, written early in
its minute of idle (`docs/firmware/frames.md`, 0x606). The new rear
probe goes in that night (*owner*). `open.md` S1, the display table.

## 30 November 2026 night — the new rear probe (8e)

- **Repairs:** a new rear oxygen probe, Bosch `0 258 010 032`, fitted
  by the owner, the old rear probe off; the probes' harness put into a
  new corrugated sleeve over the joints of 25–26/11; the battery left
  connected, nothing cleared.
- **Changes after:**
  - *not known:* whether 032's idle cell or the idle moves — read on
    the captured drive (`plan.md` 8e and *After a change*), whose first
    step is 032 and 055 cold, still the old probe's learning.

The captured drive the same night or on 1/12 morning, with 8ah at the
end of its warm stop; it reads 6t's end as well (*the owner's
decision*, 30/11).

## 1 December 2026 night — 8e's captured drive on the new rear probe, and 8ah, the air mass meter unplugged

- **Tests:** the captured drive by the protocol (`56`, 00:43–02:09 on
  VCDS's clock, the laptop; the MFD out): 032 and 055 cold first, VCDS
  014 033 036 through a cold drive, full-throttle pulls in 3rd and 4th
  (01:03–01:12) and a warm stop of 27 min (01:13:42–01:41:10), the
  everyday state, the A/C off; 032 and 055 warm; then **8ah**, VCDS 003
  alone: **the meter's plug off at 01:41:10, back at 01:43:30**, the
  engine off and started again at 01:45:04–01:45:09, two minutes more at
  idle; the fault memory read; 032 and 055 before and after the
  owner's clear; 014 033 036 home; 032 and 055 at the end. The amber
  lamp photographed at 01:42:34 (the album).
- **Changes after:**
  - *measured:* the new rear probe healthy (no code, 0.5–0.7 V
    driving), **swinging with the front at the warm idle** from the
    stop's third minute (`open.md` S29); **032 −5.5 / +4.7 cold, −4.7 /
    +7.0 warm**, 0.0 / −0.8 after the clear and −4.7 / +5.5 at the end;
    the stop's grade 54 as on `55`, 92 → 64 in its first ten minutes
    after the pulls, 37–50 after, one swell (−19.9 %), 3's floor −9.4 %,
    1 less 4 +3.7 (`55` +12); 014 0.27 % of combustions, 88 % of its
    rises on 3; the engine lamp never lit running. **With the meter
    off**: the ECU's substitute air 2.77 g/s against 3.05, the plate
    opened 2.6° → 4.3°, about 3.8 g/s taken; **`IdleHealth` 42 → 199**,
    3 −10 → −30 %, weak strokes on 3 9 → 134 per 1000 and on the others
    0–3 → 34–65; b6 −13 %, the fuel counter +8 %; the ASR lamp from
    2.4 s after the pull to the restart; **P0102 (G70) and P0112 (G42)
    stored, sporadic, cleared by the owner**. Back to 57 with the plug
    on, 45 after the restart.
  - *felt:* at the pull the engine nearly stalled, then ran on roughly;
    the rear probe on VCDS 0.5–0.6 V, dipping to 0.1–0.3 V (*owner*).
  - *not known:* what 014 would have counted with the meter off (003
    alone); whether the lambda loop was active without the meter (033
    not logged then).

**8e's reading** (`plan.md`, *After a change*; `changecheck.py check
56`): the idle as predicted, unmoved; 032's idle cell towards zero not
shown (−4.7 against −5.5, inside the noise); 3's floor deeper than on
`55`, against the prediction by two of its noise. **6t's end on the
same capture**: 1 less 4 back to the VW leads' level, 3 not helped
(`open.md` S1, *The long view of 1 and 4*); 6t done. **8ah**: the
substitute reads about a third too little air, the idle runs lean and
every cylinder misfires, 3 first — little margin to lean, 3 the least;
b7 and b6 follow the meter (`open.md` H23). The amber lamp is the ASR
lamp, lit by the brake unit while the ECU flagged its torque on the
bus. **H11 settled** at the owner's yes the same day (`refuted.md`
C32; his word of 26/11 that it is settled after 8e). Next: 8ae, the
meter's plug.

## 1 December 2026 evening and night — 8f's second and third drives since 8ah's clear, captured

- **Tests:** two captured drives (the laptop; the MFD out; the A/C
  off): **to football** (`57`, 20:06–20:33 on VCDS's clock), 032 and
  055 cold, 014 020 033 through a 25-minute town drive with no pulls in
  3rd or 4th and a stop of 2.5 minutes at the destination, 032 and 055
  idling at the end; **home** (`58`, `59`, 22:26–23:33), 032 and 055
  cold, 014 020 033 through a short drive, five pulls (to 6,482 rpm),
  **a warm stop of 43 minutes** (22:48–23:31), oil 97–99 °C, outside
  about −3 °C, and 032 and 055 on the drive home; the fault memory read
  before and after every log. The owner's phone video of S26's squeal
  heard in the cabin, 20:33:32 at the football stop (the album).
- **Changes after:**
  - *measured:* the fault memory empty at every read, the engine lamp
    lit only before each start; **032 −4.7 / +5.5 → −5.5 / +6.3, then
    −6.3 / +6.3 → −6.3 / +7.0**; the football stop 3 −15 %, the grade
    86, 014 11 of 12 on 3; **the stop home: the first six minutes after
    the pulls 3 −14 to −20 %, then 3 level with the others for 32
    minutes** (3's floor −0.9 %, the grade on it 36, both the best on
    record; the whole stop 42), 2 down to −5 to −9 %, 1 the strongest;
    014 34 of its first 40 rises on 3, then ten single misfires on the
    level floor, none of them 3's; the common part 3.01 rpm rms and the
    governor as before. The squeal in the video (S26, the owner's
    word): a tone of about 600 Hz with its harmonics, not following
    engine speed — a belt slipping rather than a bearing (`open.md`
    S26).
  - *felt:* the livewatch lines at the laptop: the stop swell-free from
    about 22:55 to the end (*owner*, as the laptop's note has it).
  - *not known:* the blower and seat heater's state at either stop.

**Reading** (`open.md` S1, *Thirty-two minutes level*; S3; nothing was
changed, so no prediction is read): one drive in which 3's floor let go
six minutes into a stop and stayed level for half an hour — watched
until a second drive repeats it; the same day's temperature gave a
floor of 2.5 minutes that morning, so not the frost (S1, *The outside
air*). 032 one step further from zero each drive since the clear, not
yet held (`plan.md` 8f).

## 2 December 2026 night — 8ae, the air mass meter's plug renewed

- **Repairs:** **the air mass meter's plug renewed** (`plan.md` 8ae):
  the housing `1J0 973 999 A`, three repair wires `000 979 026 E` (a terminal at each end, cut in two: six leads, five used, one spare; *the owner*)
  joined wire by wire into the harness; the battery and the ECU left
  connected, nothing cleared (*the owner*; `vehicle-history.md`).
  The album (1/12 23:57 to 2/12 02:47): all five contacts on new yellow
  leads, each crimped to the old wire with an insulated red butt
  connector, staggered, taped one by one, the bundle taped and back in
  its corrugated sleeve; the old terminals tinned with yellow contact
  tips, none burnt or green. In the hand (*the owner*): the old
  terminals loose in a brittle housing, the lock falling to pieces as
  it came out, the wires sound; the new terminals closed tubes, not
  gold-plated, gripping tighter than the old split springs.
- **Tests:** the new plug's car half measured with a voltmeter, the
  ignition on, the engine not running: **the same contacts live as at
  8y (15/11: 4 at 5.002 V, 1 at 4.6 V against 3), and contact 3
  earth** (*the owner*; no figures given), so no pin swapped; a test
  start: without a fault (*the owner*).
- **Changes after:**
  - *felt:* the meter seems to read a little more — perhaps the cold
    engine, whose idle takes more air (*the owner*).
  - *not known:* everything else, read on the captured drive by the
    protocol (the entry below); 032 not read since `58`'s drive home (−6.3 / +7.0).

## 2 December 2026 night — 8ae's captured drive on the meter's renewed plug

- **Tests:** a captured drive by the protocol (`60`, about 03:08–04:23,
  the MFD out, the A/C off, the everyday state, outside about −3 °C):
  032 and 055 cold
  before, VCDS 014 001 003 from before the start to a key-off at a
  petrol station and again to the house, 032 and 055 at the end, the
  fault memory before and after each log; a cold drive, fourteen
  full-throttle pulls in 3rd–5th (03:28–03:38), **25 minutes of warm
  idle** (03:39–04:05, oil 94–100 °C), the drive to the petrol station,
  a 1½-minute key-off, 4.5 minutes of idle at the house.
- **Changes after:**
  - *measured:* the fault memory empty at all six reads, the engine
    lamp never lit running, no near-stall, no ASR lamp; **032 −6.3 /
    +7.8 cold, −4.7 / +7.0 at the end**, 055 −1.19 → −1.38 g/s;
    **003's air at the warm idle 3.07 g/s** (the median 3.06, as on
    every log since 8y; 3.10 with the radiator fan running, 3.02
    without); **at full throttle 003 about a fifth lower a stroke than
    up to 17/11** (half of it already on 8aa's drive of 24–25/11),
    the fuel injected and the acceleration as before; the grade 66,
    3 −14 % with four swells to −20…−26 %, 3's floor −6.5 %, the
    common part 2.70 rpm rms; 014 0.52 % of combustions at the warm
    stop, 85 % of its rises 3's; **at the house 4 at −9 % beside 3's
    −11 %**, 24 of 014's 38 rises 4's (`open.md` S1, S3, H23).
  - *felt:* the idle's air wavering less, sometimes holding a value for
    several seconds (*the owner*, maybe placebo) — not in the log (its
    spread and the longest held value as on `54` and `55`); at the house
    the idle restless again, the meter perhaps reading a little less
    (*the owner*).
  - *not known:* whether the full-throttle reading holds — it did not:
    back at about 520 mg a stroke on the next drive's pulls (`61`, the
    entry below); 032 over the days after.

## 2 December 2026 morning — 8ae's second captured drive, 003 on the pulls

- **Tests:** a captured drive (`61`, about 08:15–09:07, the MFD out,
  the A/C off, the everyday state), VCDS 014 001 003 from the start to
  "konec", 032 and 055 at the end, the fault memory before and after; a
  cold idle on the spot, a town drive with short warm stops only (1–1½
  minutes, oil 90–94 °C; no long stop, *the owner*: an appointment),
  three full-throttle pulls (08:49–09:02).
- **Changes after:**
  - *measured:* the fault memory empty, the engine lamp lit only before
    the start; **032 −5.5 / +7.8 at the end** (driving), 055 −1.32 g/s;
    **003 at full throttle back where it was to 17/11**: 508–525 mg a
    stroke at 4,000–5,500 rpm (`60` 422–433), 94.3 g/s at most, the
    highest on record — so `60`'s fifth less was that night's, not the
    plug's or the meter's; the fuel and the acceleration as before (the
    torque the pulls need over b7's 0.92); at the short warm stops 3
    −10 to −13 %, **4 −3 to −7 %**, 014's warm rises 18 of 29 on 3 and
    9 on 4; the cold idle **3 −17.6 %**, the lowest on record, and 12
    of its 16 rises of 014 on 4 (`open.md` S1, S3, H23).
  - *not known:* the idle's grade and 3's swells (no stop long enough);
    032 over the days after 8ae.

## 2 December 2026 late morning — 8ae's third captured drive, to work, two sweeps and a warm stop

- **Tests:** a captured drive (`62`, about 09:49–10:37, the MFD out,
  the A/C off, the everyday state; *the owner*'s request), the engine
  still warm from `61`; VCDS 032 055 before and at the end, 014 001
  003 from the start, **014 020 033 on eight full-throttle pulls**
  (10:07–10:12, to 6,410 rpm), **two sweeps in neutral to about 3,500
  rpm** (the second on 026 014 020), then **014 020 033 through an
  11-minute warm stop** (oil 102–105 °C); the fault memory at every
  log; **a 13-second video from the driver's seat at about 2,400 rpm
  in neutral** (the album, 10:23:47), of a tapping he hears often.
- **Changes after:**
  - *measured:* the fault memory empty, the engine lamp lit only before
    the start; **032 −6.3 / +7.8 before → −3.9 / +7.0 at the end**, 055
    −1.31 → −1.05; **the stop's minutes 2–10 graded 48, the lowest of
    twenty such stops**, 3 −10 % with few swells, 014 0.09 % of
    combustions, 12 of its 18 warm rises 3's; the cold idle 3 −12 to −16
    %, 24 of 26 rises 3's; **020: 4 alone on the pulls (to 9.0 °CA at
    3,000–4,700 rpm), none on any cylinder above 5,300 rpm, none at idle
    or in the sweeps**; 026 in neutral 1 over 4 at 1,400–2,600 rpm, the
    reverse of 26/11 (`open.md` S1, S3, S4, S5); the video's sound
    carries a once-per-cycle beat.
  - *not known:* what the tapping is; **part of S22** (*the owner*, 2/12).


## 2 December 2026 evening — home from work on the MFD, 8ae's first display drive

- **Tests:** the drive home read on the MFD and photographed (the
  display's album 17:14–17:15), no capture and no VCDS on the drive,
  032 055 and the fault memory read that night; the everyday state
  (no other said): about a minute of warm idle on the way, **12–13
  minutes at the end** (*owner*); 0x606 counted 13.2.
- **Changes after:**
  - *measured:* 0x606 **70 / 10.0 a minute / −14.5 %, cylinder 3** —
    the most misfires and the deepest weakest of the display's drives
    since 26/11 (3.1–7.6 a minute, −7.0 to −13.5 %); at the end
    `IdleHealth` 67–73, `Misfires` 9, 3 −16.5 % (1 +8.0, 2 +8.0, 4
    +0.5); oil 99 °C, coolant 97 °C, the supply 13.2 V;
  - *felt:* **the stop's first minutes 3 in its swell to about −25 %
    and `IdleHealth` above 100 at times, then calmer**, staying so to
    the end; nothing out of the ordinary (*owner*);
  - *measured, that night:* **032 −5.5 / +7.8, 055 −1.09** (read at
    home at about 23:44, the ignition on, the engine off, photographed
    into the album); the fault memory empty (*owner*, not photographed);
  - *not known:* what the swell's depth and the stop's rough start owed
    to the day's cold or the drive before it.

0x607 at the power-up showed 255 / 0.0 / not known: most likely the
30/11 drive home (half a minute of warm idle), as the EEPROM kept it —
`hist_save()` writes a drive's first record at its first second of warm
idle, before the grade has converged, and the next only five minutes
later, so a drive with less warm idle than that leaves its first second
(`src/config.h`, 0x606; the station drive of 30/11 the same). The
captured drives between, the MFD and the converter out, cannot touch it. The rough start that
settles is S1's (*After high revs, and the rough start of a warm stop*),
not a new symptom. One display drive after 8ae against two before it
with five minutes of warm idle (`displaylog.py compare`): nothing to
read yet; the misfires a minute outside the display's range so far,
watched until a second drive repeats it. `open.md` S1.

## 2–3 December 2026 night — the first drive on firmware 2.0, pulls from 80 °C of oil

- **Tests:** a drive on the MFD after the converter's firmware 2.0 (flashed about
  23:19, `docs/firmware/flashing.md`), no capture, no VCDS; photographs
  and a 13-second video of the display (the display's album
  23:56–00:16); **pulls begun at about 80 °C of oil** instead of 90
  (*owner*), then a warm stop.
- **Changes after:**
  - *measured:* the stop's first minutes **`IdleHealth` 118–132**, 3
    −23.5 to −28 %, `Misfires` 13, oil 96 °C, coolant 97 °C, the supply
    13.6 V; the drive at 5.1 minutes of warm idle 106 / 11.3 a minute /
    −18.0 %; 0x607 70 / 10.0 / −14.5 %, the drive home of 17:14 — the
    drive record fix of 2.0 at work;
  - *felt:* **within about two minutes `IdleHealth` 60, then 50, 3 at
    −6 %** (*owner*); **the car jerking at a crawl at the moments the
    display's pedal flicked 0–6 %** (the video, 00:09; `open.md` S12,
    the idle switch);
  - *measured, at the end* (00:44): the drive **82 / 8.3 a minute /
    −16.0 %, cylinder 3, over 28.3 minutes of warm idle**; the live page
    `IdleHealth` 56–60, `Misfires` 3, 1 +6.0, 2 +7.5, 3 −12.5, 4 −1.0 %,
    oil 98 °C;
  - *felt, at the end:* calm moments, never below 46, often about 100 in
    3's swells (*owner*);
  - *not known:* whether the cooler oil at the pulls made the stop's
    start rougher (one drive).

The rough start that settles is S1's (*After high revs*), deeper than
usual. Torque, Power and the pedal behaved by the rule of 2/12 (*owner*).


## 4 December 2026 evening — the earth point C in the engine bay renewed

- **Repairs:** **the earth point C** under the battery tray by the left
  headlight, reached with the battery and the left headlight out (the
  same point discussed on the forums, *the owner*): **two thin brown
  wires' rings cut off, each wire cut back to bright copper, new yellow
  insulated crimp rings** (a size larger than the wire, the only ones at
  home; "everything holds", *the owner*), the stud and nut cleaned, the
  rings back under the plastic retainer and greased over
  (`vehicle-history.md`); **the battery's two clamps sanded bright
  inside and the positive feed's ring sanded, contact spray on them**
  (none was bright; "a little help perhaps, no big change expected",
  *the owner*); **the battery out, so 032 and 055 reset**;
  098 run after it, done (*the owner*).
- **Tests:** 032 and 055 read just before, ignition on, engine off:
  **−5.5 / +8.6 %, 055 −1.35 g/s** (the album 20:56).
- **Changes after:**
  - *not known:* everything; the first drive is a short slow one round
    the house on summer tyres in the frost, the MFD in, no capture
    unless the idle looks very different (*the owner*).

**As found** (the album 21:41–22:15): the retainer's cap full of dirt
and leaves; **both old crimps green with verdigris and the strands
black inside the barrels** (`photos/earth-point-c-old-crimp-2026-12-04.jpg`)
— corroded through the crimp, as the probes' sockets were (26/11) and
worse than the earth point by the ECU (16/11). Whose earth it is the
wiring diagram says; the wires are thin, so not a main strap. Read on
004 against the battery and 032 over three drives (`plan.md`, *The
earth point C*, "plan C"); the point's own drop is not read, the left
headlight would have to come out again (*the owner*).


## 5 December 2026 just after midnight — plan C: the earth point C read

- **Tests:** the laptop session "plan C" (`plan.md`), the MFD in, no
  capture: the fault memory before and after each of five VCDS runs;
  **014 001 003** from the start through a gentle drive round the house
  (00:20–00:36); **004 at idle against a multimeter on the battery's
  posts** under every consumer but the A/C, then one seat heater
  (00:37–00:42); **014 001 003 through the warm stop** in the everyday
  state (00:42–01:15) — restarted at 00:47, a short rev, a short drive
  with full pulls in 2nd to the limiter and engine braking, restarted
  again at 01:00:42; 032/055 for 20 s at the end; the MFD photographed
  through the stop (the display's album, 00:44–01:20).
- **Changes after:**
  - *measured:* **004 still about 0.5 V under the battery with every
    consumer on** (12.2–12.5 V against 12.9) **and 0.2–0.25 V with one
    seat heater** (13.71–13.75 against 13.95) — 27/11's 0.5 and about
    0.2 V, so the earth point and the clamps narrowed nothing (`open.md`
    H22, S25); **014 zero the whole session**, 28 minutes of warm idle,
    the pulls and two restarts included, while the display's own
    `Misfires` read 8–13 a minute (fresh adaptations, `refuted.md` C19);
    003 at the warm idle 3.19–3.26 g/s, 001's regulation, the plate and
    the advance as on `60`–`62`; **032 from zero −3.1 / +2.3 %, 055
    −1.18 g/s**; no fault stored;
  - *measured, the display:* the first engine run (11.8 minutes of warm
    idle) 89 / 8.9 a minute / −16.0 % on 3; the second (the pulls) 79 /
    9.7 / −17.0; the last (17.2 minutes) **69 / 5.9 / −9.0** — after
    3's swells to −20 to −25 % at 01:05–01:06, **3 at −1 to −6.5 % for
    about eight minutes with 4 as low** (01:07–01:15), `IdleHealth`
    42–75, then 3 back at −12 to −14; the drives against those before
    4/12 unmoved (`displaylog.py compare`);
  - *felt:* **the first `IdleHealth` under 50 that day, once 40**
    (*owner*);
  - *not known:* 032 over the next three drives.

The ECU's supply sits as far under the battery as before: the loss
27/11 put on the positive side ahead of fuses 10 and 29 is not this
earth's. Whose earth point C is stays the wiring diagram's.

## 6 December 2026 evening — the earth point C's second drive, 032

- **Tests:** about ten minutes round the house after a cold start, the
  car parked about 44 hours in the frost (*owner*); no capture, the MFD
  not photographed; 032 and 055 read with the ignition on and the
  engine off, photographed 20:58 (the album).
- **Changes after:**
  - *measured:* **032 −2.3 / +1.6 %** (−3.1 / +2.3 after the first
    drive, 5/12), **055 −1.19 g/s**; the oil to about 70 °C only; on
    the MFD's live page (*owner*, not photographed) **fully cold
    `IdleHealth` about 160, 3 at −28.5 %**, after the short warm-up
    about 100 and 3 at about −14 % (a short idle);
  - *felt:* the idle more unsettled since 8ae (*owner*; S1 has the
    display's drives after 2/12 worse);
  - *not known:* the minutes of warm idle in the drive; whether the cell
    holds nearer zero — the third drive, to the garage on 7/12, read
    there (`lambda-adaptation.md`).

## 7 December 2026 morning — the drive to the garage, the earth point C's third, 004 beside the MFD

- **Tests:** the drive to the garage, the MFD in, no capture, no
  multimeter (*owner*: not managed before the garage), so neither the
  battery's figure nor the ripple, and no reading at 2,000–3,000 rpm;
  at the garage, warm (oil 95–96 °C, coolant 94.5–96 °C), **VCDS 004 at
  idle beside the MFD's `DisplayVol`** twice, then **032 and 055** with
  the engine running, then the display's live and summary pages (the
  album 09:01–09:03, the main album, not the display's); 004 only
  photographed, not logged; the fault memory read, empty (*owner*).
- **Changes after:**
  - *measured:* **004 12.18 V with the MFD 12.5, and 13.65 V with
    13.9**, both at 800 rpm: the first with every load on — the A/C, the blower at its highest, the rear window heater, the dipped lights, the windows' heating and both seat heaters at full (*owner*), the second with
    everything off, the lights too (*owner*, 7/12). The full state is
    heavier than 5/12's (every consumer but the A/C: 004 12.2–12.5), and
    004 sits at its bottom; the empty state has no twin (5/12 one seat
    heater, 13.71–13.75); the gap to the MFD about 0.3 V both times, as
    on 27/11 (004 12.1 against 12.4) — **the supply before the
    alternator's refurbishment** (`open.md` S25, H22);
    **032 −4.7 / +3.9 %, 055 −1.33 g/s** at 780 rpm (−2.3 / +1.6 and
    −1.19 after the second drive, 6/12) — **the idle cell back inside
    C27's band** (−3.9 to −9.4) on the third drive from the reset
    (`lambda-adaptation.md`); the display's drive **85 / 11.2 a minute
    / −14.5 % on 3**, 4.4 minutes of warm idle, under `displaylog.py
    compare`'s five; on the live page `IdleHealth` 87 then 106,
    `Misfires` 11, Cyl 7.5 / 6.0 / −14.0 / 1.0;
  - *felt:* the part-load cell lower than usual, perhaps for want of
    full pulls — only two in 3rd to about 6,000 rpm and two in 2nd, the
    traffic and the surface allowing no long motorway pulls (*owner*);
  - *not known:* the battery's own figure (no multimeter).

The three drives after the earth point C read −3.1, −2.3 and −4.7: the
first two from the reset, the third back in the band every settled
reading since 16/11 has kept — the earth point did not move the idle
cell (`refuted.md` C27). The car stays at the garage for `plan.md`
Step 1.

## 8 December 2026 — the timing belt, the water pump, the ribbed belt and a new alternator at a garage

- **Repairs:** **the timing belt, its tensioner and idler, the water
  pump and the ribbed belt renewed; a new alternator** (a refurbishment
  would have cost about the same) — a garage, `plan.md` Step 1
  (`vehicle-history.md`).
- **Tests:** **the timing, by the garage: "OK, only the belts
  stretched"** (*the owner*, from the garage); nothing else found or
  changed ("jinak nic"). How they set TDC, the marks' photographs and
  the sprocket's teeth were not reported.
- **Changes after:**
  - *not known:* everything; the captured drive by the protocol follows
    the same day (`plan.md`, *The protocol after every change*).

**The timing right** puts 8i's 30–60° (13/11) on the groove on the
block not being TDC, or on the eye, not on the belt (`open.md` H24); a
stretched belt retards the cam by a fraction of a tooth at most
(*reasoned*). The captured drive reads the four changes together;
`plan.md` Part 2 predicted for a right belt nothing moving in the
common part or the grade (H0).

## 8 December 2026 afternoon — Step 1's captured drive, after the belt and the alternator

- **Tests:** the captured drive by the protocol (`63`, 16:04–17:31, and
  the drive home `64`, 17:31–17:48; Claude on the laptop, the MFD out):
  032/055 cold before the start, VCDS 014 001 003 throughout, a cold
  idle, 18 full-throttle pulls and a motorway stretch, **a 25-minute
  warm stop** untouched; then the owner's throttle blips; **the
  charging** with a multimeter on the posts and VCDS 004 beside it;
  032/055 at the end and home; the fault memory empty at every read.
- **Changes after:**
  - *measured:* **the common part 2.96 rpm rms and the grade 50 —
    unmoved** (`changecheck.py check 63`: H0's prediction met, H24's
    not shown); 3's floor −8.5 %, 014 95 % on 3 (282 rises), as before;
    **the stop's first minutes the calmest on record** (minutes 2–10
    45) after the pulls, **then 3 in one swell from the 10th to the
    25th minute** (−17 to −20 %); after the blips 3 at −8 to −11 % for
    about three minutes; 032 −1.6 / +1.6 cold → −0.8 / +4.7 → −1.6 /
    +6.3 (a probable reset at the garage); **the charging 13.56 V with
    the lights, the rear window heater and the blower** (26/9: 12.72),
    **12.78 V with everything on**, the A/C included, 004 11.83–12.39 V
    under it (7/12: 12.18).
  - *felt* (*owner*): the idle right after the pulls "not worse at
    all"; the idle better, warm and cold, perhaps placebo; 014 counting
    a little on the drive "as always".
  - *not known:* whether the cell goes back to its band; the display's
    drives after it.

The four changes of 4–8/12 (the earth point C, the belt, the pump, the
alternator) are read together; none moved the common part, the grade or
3's part. The readings at 2,000–3,000 rpm and the ripple not taken (*the
owner's decision*). Read in `open.md` S1, S3 and `refuted.md` C34
(H24, settled against the same evening) and D16 (S25, closed); and
`lambda-adaptation.md`.

## 8 December 2026 late evening — the throttle body's plug cleaned and sealed

- **Repairs:** the throttle body's (J338) eight-pin plug, its rear end's
  seal crumbled black around the wires and its black wire-boot loose:
  a piece of dirt or a dead insect taken out from between the wires,
  the plug sprayed through with contact spray, its rear end wrapped in
  PVC tape with a zip tie at each end (*the owner*; the album
  22:25–22:45, 15 frames).
- **Tests:** none; looking round the engine bay, the voltages not read
  (*the owner*: the cables would have to come apart further).
- **Changes after:**
  - *measured:* the captured drive the same evening (`65`, the next
    entry): the throttle plate and the common part as before, the
    governor's slow swing not lower — no effect, as the owner expected.

**Read from the album** (Claude, 8/12): the plug's face has eight
cavities, **six with terminals, bronze-coloured with no verdigris**,
two empty; the orange face seal whole; a lint fibre in one cavity. **At
the rear the wire seal is gone to a black crumb** packed round the
wires (violet, white, orange with violet, yellow with violet), **the
insulation whole**, no copper seen. The owner's expectation: almost
certainly no effect. Read against `plan.md`'s prediction (*After a
change*) and `open.md` H8.


## 8 December 2026 late evening — `first1`, the first of three captured drives with nothing changed

- **Tests:** the captured drive by the protocol (`65`, 23:02–00:02;
  Claude on the laptop, the MFD out), about five hours after `63`–`64`
  and the first since the throttle body's plug: 032/055 cold before
  the start, VCDS 014 001 003 throughout, a cold idle, oil 90 °C at
  23:19, seventeen full-throttle pulls (twelve in 3rd and 4th) and a
  motorway stretch, **a 28.7-minute warm stop** untouched
  (23:32–00:01), 032/055 on the way home; the fault memory empty at
  every read.
- **Changes after:**
  - *measured:* **the throttle body's plug: `throttle=` and H0's
    `common=` and `grade=` met, `hunt_rpm-` not shown** (3.44 rpm rms
    against 4.07; `changecheck.py check 65`); **the stop the third
    calmest of 37** (the grade 46, the calmest minute 27): 3 at −11 to
    −14 % for six minutes, a floor of −6 to −8.5 % for ten, **one swell
    of five minutes** (23:49–23:54, to −20 %), **3 nearly level for
    three** (−0.4 to −3.9 %), then −6 to −8; **4 at +7 to +15 % from
    the ninth minute** with 2 falling from +8 to −5 — 4's level over
    the stop +8.2 %, above every capture since 24/9; cold, 4 at −24 %;
    014 87 rises at the stop, 79 on 3 (91 %), 3.2 a minute, the bus's
    estimate 3.8 in the same minutes; **014's load 33.5 %**, the
    highest at a warm idle; **full throttle low for the third drive
    since the garage** (b7 157, 003 418 mg a stroke, the pull the
    same); 032 −1.6 / +6.3 cold → −2.3 / +4.7 on the way home.
  - *felt* (*owner*): about 23:46 the idle quite all right, no swell of
    3; from about 23:50 a slight jerk at the calm idle, 014 counting
    within 1–2 s of each, and in the seat about 23:52 as 3 fell; 014
    silent in the calm minutes about 23:58, counting again about 23:59;
    014's load never under 30 since the garage.
  - *not known:* whether 032's idle cell goes back to its band — Step
    2's reset (10/12) ended that reading; after it the cell went back,
    −6.3 and −5.5 (10/12, *the drives after Step 2*).

Read in `open.md` S1, S3, H8, H23 and *Naming the cylinder* (the
names held through the stop), and `lambda-adaptation.md`.

## 9–10 December 2026 night — Step 2 begun: water in the ECU's bay; the light switch renewed

- **Repairs:** **Step 2's rings** (*the owner*; the album 10/12
  00:50–01:15, eighteen frames): both old brass rings cut off. **The
  small connector's wire (plain brown) could not be cut back further**
  without coming up short: its strands black with corrosion along the
  stripped length, sanded and cleaned with contact spray as far as they
  would come (`photos/earth-point-by-ecu-wire-small-connector-2026-12-10.jpg`).
  **The large connector's (brown with a red trace) cut back about 2 cm
  to clean, bright copper** and cleaned as well
  (`…-wire-large-connector-2026-12-10.jpg`). **New blue insulated ring
  terminals crimped on both**; neither wire moves when pulled
  (`…-new-ring-2026-12-10.jpg`; the old crimp,
  `…-old-crimp-2026-12-10.jpg`). **Heat-shrink over each ring's barrel
  onto the wire**, both rings back on the stud under the round plastic
  retainer, the ECU back in its tray and plugged in (the album 01:46–02:02).
  **The earth's drop not measured, before or after** (*the owner*: the
  loom is probably corroded along its length; the end at least is
  renewed); **098 run after it** (*the owner*). **The light switch renewed** (the Herth+Buss of 9/2026,
  whose contacts were cleaned on 6/12 — the rear fog's flicker had not
  come back since; renewed for the play in its dial, the new one firm
  as the original was, *the owner*; a MEYLE `100 890 0011`); **the window sealant in the corner of the ECU's bay
  opened again**, so that the moisture can get out (*the owner*;
  `vehicle-history.md`).
- **Tests:** after it, ignition on: **the fault memory empty, 032 and
  055 at zero** (*the owner*); **032 and 055 not read before the ECU was unplugged**
  (*the owner*: the last reading stands for it — `first1`'s end,
  −2.3 / +4.7, 8/12; since then only about three minutes into the
  garage on 9/12); **the ECU unplugged, so 032 and 055 reset**; the
  ECU's bay under the dashboard's top looked at, the ECU
  out for Step 2, the car having stood outdoors (the album 10/12
  00:30, five frames).
- **Changes after:**
  - *measured:* Step 2's captured drive the same night (`66`, the next
    entry);
  - *read later:* 032 back in its band over the drives after it, −6.3
    and −5.5 (10/12, *the drives after Step 2*).

**As found** (*the owner*; the album): **water round the ECU and on the
bay's floor, the Tesa-wrapped looms and the ECU wet** — the looms not
right up to the ECU, further along; drops on the black plastic box
beside the ECU; **leaves, twigs and dirt in the frame beside the ECU's
tray**, a dried tide mark on the floor under them. **Part of Step 2's
repair, not a symptom** (*the owner's decision*, 10/12). **The black box
beside the ECU is not identified**: not a gearbox's control unit (0x488
reads no automatic gearbox, `docs/firmware/can-decoding.md`), and it
carries no label; left as it is (*the owner*, 10/12). **The ECU's two
connectors clean and dry inside** (*the owner*, 10/12). Why it matters: the earth point by the ECU, in the
same bay, was found green with verdigris on 16/11 (`open.md` H22, *Water
in the ECU's bay*).

## 10 December 2026 night — `step2`, Step 2's captured drive

- **Tests:** the captured drive by the protocol (`66`, 02:46–04:08;
  Claude on the laptop, the MFD out), the first after Step 2 (**the
  ECU unplugged, so every adaptation from zero**) and with `first2`'s
  groups: 032/055 cold before the start, VCDS **014 003 004**
  throughout (the start dropped the K-line, a second part from
  02:48:59), oil 90 °C at 03:03, **twenty full-throttle pulls** and a
  motorway stretch, **a 26.5-minute warm stop** untouched (03:19–03:45),
  a restart (the key off 11 s) and 2½ minutes of idle, **a calm
  five-minute drive, a six-minute stop** (03:54–04:00), a drive with
  pulls; 032/055 warm at the end (04:09); the fault memory empty at
  every read.
- **Changes after:**
  - *measured:* **Step 2's prediction: H22's `grade=` met,
    `a032_idle_after+` not shown** (`changecheck.py check 66`) — **032
    0.0 / 0.0 → −3.1 / +7.0**, 055's learnt air 0.00 → −0.80 g/s, as on
    the first drive after 4/12's reset; **004 13.37–13.86 V at the
    pulls** against 13.79 at part load, 13.3–13.7 at the warm idle;
    **the meter low for the first nine pulls and high from the tenth**
    (03:15; first read low throughout on the median b7 157, corrected
    the same day after *the owner* saw 80+ g/s at the last pulls); **G42
    7.5–10.5 °C at the pulls of the first half**, in both states —
    **warm air at the meter settled** (`refuted.md` C35) — and 11 → 45 °C over the warm stop; **the warm stop**: the
    first minute graded 97, **1 at −10 to −14 % for two minutes**, then
    3 at −10 to −16 % (graded 56–82) with one swell to −23 % in minutes
    18–21, the stop's grade 61, the common part 2.75 rpm rms, both in
    their range; after the restart 3 at −13 to −16 %; **the six-minute
    stop after the calm drive: 3 on its floor, −7 to −10 %, graded
    37–48**, sinking to −12 % by its end; **014 zero at every standing
    idle** with its detection on — the reset's — counting off idle six
    times; 3 less 2 at a light pedal −27 %, below every capture; the
    engine lamp only at the two key-ons.
  - *felt* (*owner*, reported during the drive): the warm stop's start
    "dost neklidný"; about 03:27 "trojka zatím nic moc"; about 03:28
    and again 03:48 014 "nepočítá jak jsme čekali", after the restart
    too, the idle still swelling; after the calm drive "jel jsem hodně
    klidně a trojka je teď na dně".
  - *read later:* 032 back in its band over the drives after it, −6.3
    and −5.5 (10/12, *the drives after Step 2*).

The owner's two questions — why the idle after the calm drive was calmer
than after the pulls, and why 014 did not count — are read in
`open.md` S1 (*After high revs*: 3 in a swell at the first stop and on
its floor at the second, nothing measured apart; the pulls or the
stop's length not told apart by one drive) and S3 (the detector after
a reset, `refuted.md` C19). Also H22, H23 (*The intake's
temperature*), `lambda-adaptation.md`.

## 10 December 2026 — the drives after Step 2, and the drive home with VCDS

- **Tests:** four drives in the morning on the MFD (to the doctor, to
  the kindergarten, towards work, on to work; the last two photographed,
  `display.csv`), the car parked through the day; **032/055 at 15:58**,
  the ignition on, the engine off; **the drive home** (16:00–17:08,
  Claude on the laptop, the MFD on, no capture): VCDS **014 003 020**
  throughout, one part; **thirteen full-throttle pulls**, a warm stop
  of about 13 minutes (16:41–16:54) and a short idle at the end;
  032/055 at the end with the engine running (17:09); the fault memory
  empty before and after.
- **Changes after:**
  - *measured:* **032 −3.1 / +7.0 (end of `step2`) → −6.3 / +8.6 after
    the morning's four drives → −5.5 / +9.4 at the end of the drive
    home**, 055 −1.33 → −1.20 — back in the band: **Step 2 did not move
    the idle cell** (`refuted.md` C27); the part-load cell the highest
    since 21/10. **Every pull in the meter's high state** (003 463–502
    mg a stroke, 83–90 g/s at 5,200–5,800 rpm); **020**: 4 alone above
    5,300 rpm, 16 % of samples, to 4.5 °CA, 0.60 °CA summed — a high
    drive's figure; **014 counting again**: 92 misfires in 19.9 minutes
    of standing idle, **5.0 a minute at the warm stop** — as the low
    drives count, though this one was high at full throttle; the stop's
    003 3.06 g/s and 3.6° (the low state's idle figures), 014's load
    25.8–27.0 %.
  - *felt* (*owner*, 16:51): **after a puff from the exhaust the idle
    calms, every time, for seconds up to minutes**; at that stop the
    display read 3's swell at −20 % and `IdleHealth` up to about 90
    (photographed; not in the album when this was read, 10/12 evening).
  - *not known:* which cylinder 014 counted (no capture).

Read in `open.md` S2 (*After a puff the idle calms*, tested on the
captures since 24/9), S3 (*Against the air mass meter's state*), S4,
H23 (*Not one night*) and `lambda-adaptation.md`.

## 11 December 2026 morning — a short drive and an idle on the MFD; the squeal again

- **Tests:** about ten minutes of gentle driving (oil 70 °C at its
  end), then about 15 minutes of idle in which the oil reached 85 °C,
  read on the MFD and photographed (the display's album 09:12:12–34,
  the engine running); no capture, no VCDS.
- **Changes after:**
  - *measured:* 0x606 **105 / 10.2 a minute / −19.5 %, cylinder 3**
    over 5.4 warm minutes at 09:12, **110 / 9.0 / −19.5** as it closed
    (0x607 at 10:18) — the highest `DrvHealth` of the display's drives;
    at 09:12 `IdleHealth` 96–100, `Misfires` 9, 3 −21.0 %
    (1 +7.0, 2 +16.5, 4 −2.5), oil 90 °C, coolant 95 °C, 13.9 V; 0x607
    72 / 6.8 / −13.0, the drive home of 10/12 as it closed (read 74 /
    7.5 / −13.0 at its end);
  - *felt* (*owner*): **the idle unsettled**; **the squeal from the
    accessory drive heard again during the idle** — S26 reopened at
    his decision; **the A/C off** (*owner*: he hardly switches it on
    now);
  - *not known:* whether the squeal was 1/12's 600 Hz tone.

The warm minutes were the stop's start only, after a drive too short to
warm the oil — a rough start after a gentle drive, one drive, watched
(`open.md` S1, *The rough start of a warm stop*). The squeal three days
after the belt, the alternator and the pump were renewed, the A/C off,
the wheel untouched and the belt looking all right (*owner*), puts the
radiator fan's motor first: its pitch falls for about 10 s at a steady
idle (*owner*), a part slowing that the crank does not drive (`open.md`
S26).

## 11 December 2026 morning — the short drive home on the MFD

- **Tests:** the drive home after the morning's idle, read on the MFD
  and photographed (the display's album 10:18:39–50, the engine
  running); no capture, no VCDS.
- **Changes after:**
  - *measured:* 0x606 **98 / 13.9 a minute / −14.5 %, cylinder 3**
    over 3.4 warm minutes — **13.9 the highest `DrvMisf` of the
    display's 17 drives**, 98 its second-highest `DrvHealth` after the
    morning's 110; at the end `IdleHealth` 107–109, `Misfires` 21, 3
    −18.5 % (1 +8.5, 2 +16.5, 4 −6.5), oil 91 °C, coolant 97 °C,
    14.0 V;
  - *not known:* the blower and seat heater's state; why the day's
    idles were the roughest on the display.

The morning's high grade repeated on a second drive: both 3's swell,
nothing changed on the car since Step 2, whose three drives of 10/12
read normally (`open.md` S1, *The rough start of a warm stop*).

## 11 December 2026 evening and night — `ecu1`, the ECU's calibration read with each cable

- **Tests:** the ECU's calibration read over OBD with NefMoto's
  ECUFlasher (`ecu/README.md`), nothing written: outside with the blue
  CH340 cable, equal to the original; then in the garage on the charger
  with the black FTDI cable (22:23–22:35), equal, and twice more with
  the blue one (USB selective suspend then turned off), all four equal
  outside the windows the held read does not return; **OBD 13 on the
  bare socket**, 1.413 kΩ to 4 with the ignition off, 2.3 mV on.
- **Changes after:**
  - *measured:* nothing on the car changed; the black cable bridged 13–16
    for good for the write (`ecu/README.md`, *The bridge*).

The tuner's original and the ECU agree byte for byte, so Stage Z could
be built on the original image. How the read was done and what it
cannot read is `ecu/README.md`; the session as planned, `git show
a87e557:docs/engine-health/plan.md`, *`ecu0`, `ecu1` and `ecu2`*.

## 12 December 2026 night — `ecu2`: the original written back, then Stage Z at 4 steps; its captured drive

- **Repairs:** **the tuner's original written back over OBD**
  (00:25–00:41, the bridged cable, slow init) and read back equal;
  **Stage Z at 4 steps written** (01:06–01:23) and read back equal — the
  idle's spark tables 0x0B87B and 0x0B850 four steps of 0.75° later up
  to 1,000 and 1,200 rpm, the target 780 kept, the checksum kept; every
  adaptation reset with it (032 −3.9 / +7.0 %, 055 −1.04 g/s read
  before). The garage, the battery on the charger.
- **Tests:** the probe of the write session (fast init unanswered,
  slow init answered); the fault memory of every unit before the start
  (17 and 19 01314 sporadic — the ECU silent on the bus while written;
  46 three sporadic; the owner cleared them); **`67`, the captured drive
  by the protocol** (01:53–02:56, VCDS 014 001 003 throughout): a cold
  drive with no pulls to oil 90 °C (02:20), four pulls, **a 26.5-minute
  warm stop** (02:22–02:48), the drive home; 032 055 at 02:49; **`68`**,
  a warm idle in the garage ten minutes after (03:06–03:15), VCDS 055
  032 003 with three blips for 055, then 014 003; the fault memory
  empty at every read.
- **Changes after:**
  - *measured:* **the prediction** (`changecheck.py check 67 --record
    "ecu2 Stage Z 4 steps"`): **`advance-` met** — 0.4° at the stop
    against 3.5 on `66`; **`air+ throttle+ inj+ fuel_lh+` not shown** —
    3.18 g/s, 2.70°, 37.3, 1.14 l/h, each 2–5 % above `66` and inside
    the range; `rpm=` met; **`weak3- misf014- swell_share- grade-` not
    shown**, all inside the range — but 3 on its floor for the whole
    stop, 3.0 weak strokes per 1000, **no swell** (the first long stop
    without one), 014 0.54 a minute with eight of fourteen rises on 4;
    the grade 54. **After the stop the swell back**: −14.8 % at the end
    of the drive home, and on `68` −11 to −16 % from its first minute at
    3.2–3.5 g/s and 31 % load. 055's learnt air −0.65 → −0.98 g/s on
    `68`'s first three minutes, near the −1.04 before the flash; 032
    −1.6 / +4.7 at the end of `67`, −2.3 / +4.7 on `68`; b7 21.2 and
    014's load 27.6 %, as before; the crank to the first firing 1,120 ms
    (672 on `66`); 3 less 2 at a light pedal −31.9 %, below every
    capture for the second drive running; the lamp only before the
    start.
  - *felt* (*owner*): at the warm stop "not quite calm, a little jerky"
    at the start, **"calm" from about 02:40**, "but such idles we had
    before; really I think the values did not change"; on `68` the air
    3.4 and the load over 30 %, then 2.98, then up again — "values we
    have seen before".
  - *not known:* whether the calm stop was Stage Z's, the gentle drive's
    or chance's.
  - *read again 13/12* (analysis, not an entry; `open.md` S1, *What
    Stage Z 4 changed, measured*): against December's long stops,
    whose fuel and b7 hold within 1 %, the shifts above are real — the
    air and the fuel +3.8 %, **b7 2 % down, not "as before"**; the slow
    swing of engine speed under what 3's state predicts on `67` and
    `68`; the common part unmoved.

**Why the air hardly moved** (*reasoned*): at the idle's 4° before top
dead centre the spark is already far after its best, and three degrees
later cost the charge only a few per cent of its work — the governor
opened the throttle by that much, 055 learnt it, and the fuel followed.
"About a fifth more air" in `roi-plan.md` had no figure behind it. The
charge that thins 3's weak strokes (b7 above 25, the A/C's) is a fifth
and more above the idle's, so Stage Z at 4 steps has not reached it,
and 8 steps (the spark after top dead centre) would roughly double a
few per cent. Read in `open.md` *Where it stands*, S1 (*On Stage Z,
four pulls and a calm stop*), S3 and `plan.md`, *After a change*.

## 13 December 2026 afternoon — `ecu2b`, Stage Z's second captured drive

- **Tests:** **`69`, the captured drive by the protocol** (14:05–15:08,
  VCDS 014 001 003 from 14:07 to "konec" at 15:06), nothing changed
  since `67`–`68` and the car not driven between: a cold start (14:08),
  oil 90 °C at 14:28, **ten full-throttle pulls** from about 14:30,
  **a 27.5-minute warm stop** (14:40:51 to the end), the parking brake
  on, the everyday state; 032 055 at 15:07; the fault memory empty
  before, after the log and around 032 055. The A/C switched on several
  times against the misted windows (*owner*) **but never on the bus**
  (0x288 b2 bit 3 clear throughout).
- **Changes after:**
  - *measured:* **the prediction** (`67`'s again, `changecheck.py check
    69 --record "ecu2 Stage Z 4 steps, second drive"`): `advance-` met
    (0.3°), `rpm=` met; `air+ throttle+ inj+ fuel_lh+` not shown — 3.22
    g/s, 2.93°, 38.0, 1.16 l/h, inside the range; **`weak3- misf014-
    swell_share- grade-` not shown** — 11.6 weak strokes per 1000, 014
    3.6 a minute, 22 % of the stop in swells, the grade 62. **`67`'s
    calm stop not repeated**: 3 at −9 % in the first minute, **a swell
    from 14:45 to −23 % at 14:50**, 3's weak strokes over minutes 2–10
    30 per 1000 (above every long stop); back to −7 % at 14:52 and **−1
    to −7 % for the last 17 minutes**, unbroken; **014's count up 1,008
    in the swell's ten minutes and 108 in the 17½ after**, 78 of its 93
    rises on 3 (84 %); for the last eight minutes 1 at +7 to +10 % and 2
    at −3 to −7 %. **The slow swing of engine speed 3.02 rpm rms, the
    lowest of 40**; 3's floor −5.7 %; the common part 2.94. The crank to
    the first firing **1,440 ms**, the longest on record (`67` 1,120);
    the air mass meter between its states (b7 178 at full throttle,
    pull by pull b-H-H-b); 032 −2.3 / +4.7, 055 −0.01 / −1.06 g/s; the
    lamp only before the start.
  - *felt* (*owner*, about 14:50, in the swell): not as rough as the
    figures said, the rocking of the engine speed smaller.
  - *not known:* whether 1 up and 2 down at the end of the stop is
    anything (one drive).

The two drives on Stage Z 4 now read one point of the spark series:
the swell is there as on the original map, the slow swing is lower on
both (the felt "smaller rocking"), 3's floor −7.6 and −5.7 %. Read in
`open.md` *Where it stands*, S1 (*On Stage Z*), S3 and `plan.md`,
*The spark series* (as of `8a72062`).

## 13 December 2026 evening — `ecu3`, the idle's spark 8 steps later in the idle rows only

- **Repairs:** **`stagez-8-idle.bin` written over Stage Z 4** (21:44–22:01,
  the black cable) and read back equal (22:03–22:24, the blue one, which
  lost the session about 33 times and resumed): the idle's spark tables
  8 steps later in every row above the cranking rows, those (120/160
  and 360) the original's; every adaptation reset with it (032 −1.6 /
  +5.5 %, 055 −1.04 g/s read before).
- **Tests:** other units' faults after the write (17, 19 01314; 46
  01483, 00928, sporadic; cleared by the owner); **`70`, the captured
  drive by the protocol** (22:31–23:22, VCDS 014 001 003): a cold start,
  oil 90 °C at 22:48, **17 full-throttle pulls**, **the warm stop
  23:01:51–23:21:53**, broken by the owner's blips for 055 (032 055 003,
  23:10–23:15) and the driver's door; the fault memory empty at every
  read; 014's recognition held off for 19.5 minutes after the start.
- **Changes after:**
  - *measured:* **the image did not reach the warm idle** —
    `changecheck.py check 70 --record "ecu3 8 later, idle rows only"`,
    on its mechanism only (`plan.md`, *After a change*): `advance-`
    **against** (2.8° at the stop, Stage Z 4 0.4°, the original 3.3°),
    `air+ throttle+ inj+ fuel_lh+` not shown (3.07 g/s, 2.46°, 35.6,
    1.11 l/h — the original's), `rpm=` and `common=` met; **the rows the
    warm idle runs on are among the ones kept** (`ecu/README.md`,
    *Which rows the idle runs on*); falling through 1,000–1,250 rpm with
    the throttle shut 003 read 5–7° under the original. **The crank 768
    ms** (Stage Z 4's 1,120 and 1,440; the original's cranking rows
    back). **3 in its swell for 58 % of the warm idle**, to −26.7 %, 28
    weak strokes per 1000 (moved, worse), **014 12.4 a minute** (moved,
    worse), 87 % of its rises on 3; **the air mass meter low** at all
    eleven pulls read (b7 159); the slow swing 2.98 rpm rms, the lowest
    of 41; 032 −3.1 / +4.7 at 23:10; the lamp only before the start.
  - *not known:* whether the swell came with the lowered overshoot rows,
    the meter's low state or chance (one capture).

## 13–14 December 2026 night — the spark series in every row: `ecu3c` 8 later, `ecu5c` 8 earlier, `ecu6` 10 later

- **Repairs:** **three images, every row** (`plan.md`'s order left at
  the car, *the owner*): **`stagez-8.bin`** (`ecu3c`, 23:33–23:49, not
  read back; 032 and 055 at zero after it); **`advance-8.bin`**
  (`ecu5c`, built at the car and verified, 01:11–01:27); **`stagez-10.bin`**
  (`ecu6`, built and verified, 02:31–02:46) — in the ECU until `ecu7` (14/12 midday); the
  throttle's basic setting 098 by the owner after the last two; every
  adaptation reset by each.
- **Tests:** a captured drive after each, warm starts: **`71`**
  (23:55–01:06; a 31-minute warm stop at once, then a drive with 12
  full-throttle pulls and a 17-minute stop); **`72`** (01:31–02:27; 18
  pulls, a motorway stretch to 156 km/h, a 29.6-minute stop); **`73`**
  (02:52–03:40; seven pulls, a 33-minute stop); 032 055 (or 055) relearnt
  in each stop; 032 055 after `73` at 03:46; the fault memory empty at
  every read; 014's recognition 9.8, 5.3 and 5.5 minutes after the
  flashes.
- **Changes after:**
  - *measured:* **each image's mechanism as predicted** (`plan.md`,
    *After a change*; `changecheck.py check 71/72/73`): **the advance
    −2.8°, +9.8° and −4.4° at the warm stop** (6.1, 6.5 and 7.7° from the
    original's 3.3°, the steps' 6, 6 and 7.5), **the air 3.45, 2.78
    and 3.57 g/s, the fuel 1.26, 0.99 and 1.31 l/h** — the charge
    falling 1.7 % a degree of advance over all thirteen points (r
    −0.98); 780 held. **3 did not follow the spark**: its floor −7.1,
    −8.5 and −7.0 %, over the series' thirteen captures **−0.13 ± 0.09
    points a degree of advance, against a slow burn's +0.4** (six
    standard errors) and beside a dilution's −0.08 (`open.md` S1, *The
    spark series read*); 3's weak strokes, its swells and 014 flat
    within their noise. **The others and the governor did**: per degree
    of advance the common part −0.046 rpm rms, the grade −3.6, the slow
    swing +0.11 — **`72` (+8) the calmest grade of the night (47, the
    floor's 42) with the largest slow swing (4.68)**, its first swell
    only at minute 24.5, 3 on its floor at −8 to −11 %; **`73` (−10) the grade 101**
    (minutes 2–10 108, above the range), the common part 3.27, `common=`
    against, one swell to −23 % in minutes 9–12, 2 at +16 % (above the
    range); `71` (−8) 3 level for four minutes, then at −12 to −15 %,
    the floor's deep end, swells 7 % of the time. **014: 0.53, 4.4 and 1.0 a
    minute**, 83–91 % on 3; by 3's state −8 and −10 read 7–9 a minute
    on the floor (the original's stops 16–67) and **3.5 and 20 in their
    swells, against 117–200** at the same depth — **with the meter high
    on `71` and `73`, low on `70` and `72`**, so the floor's figure is
    not the image's alone (S3). 032 at the ends −1.6, −3.9 and −0.8 /
    +4.7; 055's learnt air −0.60, −1.44 and −0.71 g/s; the lamp only
    before each start. The fuel cut after a lift came soonest on `72`
    (0.41 s once, the corpus's shortest).
  - *felt* (*owner*): on `72` (+8) **more unrest in the seat than on −8**
    despite the calm figures — the slow swing, not the fine steps; on
    `73` (−10) **"no jerking in the seat"**, calmer; on −10 **a slightly
    deeper exhaust note**, an observation, not a symptom (*his
    decision*).
  - *not known:* how much of 014's fall on −8 and −10 is the meter's
    state, and which image the idle is better on over days — the MFD's
    drives on `stagez-10.bin`.

**What the night settled** (`open.md` S1, *The spark series read*):
cylinder 3's deficit is not a slow burn — five spark settings from −4.4°
to +9.8° left its floor where it was; the spark is a lever on the
others and on the governor, a trade between the fine steps (earlier
calmer) and the slow swing and the fuel (later calmer, about 2 % more
fuel a degree). Read in `open.md` *Where it stands*, S1, S3, H1, H13,
and `plan.md`, *Which image stays*.

## 14 December 2026 midday — `ecu7`, the steep spark (`steep.bin`)

- **Repairs:** **`steep.bin` written cold over `stagez-10.bin`**
  (12:09–about 12:23, the black cable, `--slow`; SUCCEEDED, checksum
  4F1E matched; two slow inits failed before the third held): the
  idle's base spark `0x0B850` tilted about the idle — 11.0° at 600 rpm,
  4.25° at 760 (the original's), −4.75° from 960 — and `0x0B87B` the
  original's; no 032 055 or fault memory before, no read-back after
  (*the owner*). Then, by hand (*the owner*): the sporadic "no
  communication" codes cleared, **098**, the ignition off and on. Every
  adaptation reset by the flash.
- **Tests:** **`74`, the captured drive by the protocol** (about
  12:34–13:33; VCDS 014 001 003 from 12:34:44, the ECU dropped at
  12:35:14, reconnected 12:35:37–13:31:32): a cold start (coolant 22
  °C), oil 90 °C at 12:52, **four full-throttle pulls**, **a 28.5-minute
  warm stop** (13:03:24–13:31:55), the parking brake on, the everyday
  state, **the A/C on for its two minutes** at 13:28 and a minute
  untouched after; 032 055 at 13:32:45, read driving off; the fault
  memory empty before and after.
- **Changes after:**
  - *measured:* **the prediction, against the original's December
    stops** (`changecheck.py check 74 --before 58-66 --record "ecu7
    steep spark"`): `spark_gain- advance- common+ air= fuel_lh=
    throttle=` met (−0.33° a rpm, 2.0°, 3.71 rpm rms, 3.16 g/s, 1.13
    l/h, 2.75°); `hunt_rpm-` not shown — **2.71, the lowest of 45**
    (−1.6); `floor_d3=@H1` against (−9.4 %). **The swing moved up to 2–3.5
    Hz** (half again to twice the original's), a stroke against the one
    a cycle before −0.47 (the lowest of 47), **3's weak strokes 43 and
    the others' 9.8 per 1000, both the most of 46**; 3 at −14.5 % over
    the stop, swells to −22 % (minutes 6–7) and −23 % (15–17), 46 % of
    the stop; **014 9.5 a minute** (82 % on 3), the most of any drive
    with the meter high; 17 rises while driving at a light pedal, the
    original's rate. The meter high (`Hb`). The crank 1,152 ms at 22 °C.
    032 −1.6 / +6.3, 055 −0.76 / −0.86 g/s. The lamp only before the
    start.
  - *felt* (*owner*, at the stop): the idle "strange", "arguing",
    hunting for the right combustion; **"now it rocks really
    unpleasantly"** in the swell of 13:18–13:21; **more unpleasant than
    nearly all of the night's images**; not calm with the A/C on either.
    014 counting almost regularly while cruising at a light throttle — a
    note on this drive, not a change to S3 (*his decision*).
  - *not known:* whether a gentler tilt than `70`'s would keep the slow
    swing's calm without the fast band (not planned).

The steep spark did what it was built to do to the slow swing and paid
for it at 2–3.5 Hz, where the seat feels it: not kept. Read in
`open.md` *Where it stands*, S1 (*`74`, the steep spark, read*), S3 and
`plan.md`, *`ecu7` read*; then `ecu8` on `stagez-10.bin`'s spark (below).

## 14 December 2026 evening — `ecu8`, the idle at 860 rpm (`idle860-z10.bin`)

- **Repairs:** **`idle860-z10.bin` written over `steep.bin`** with the
  black cable, `--slow`: the first attempt (16:24) stopped at 50 %,
  "no replies", the cable not fully home in the socket (*the owner*);
  the second 16:35–16:51 SUCCEEDED, checksum 4F1E matched, no
  read-back (*the owner*): `stagez-10.bin`'s spark (the idle's two
  spark tables 10 steps later) with **the idle curve's 20 °C and 85 °C
  points at 860 rpm**. Then, by hand (*the owner*): the sporadic "no
  communication" codes cleared, **098**, the ignition off and on.
  Every adaptation reset by the flash.
- **Tests:** **`75`, the captured drive by the protocol** (about
  16:55–18:44; VCDS 014 001 003 from 16:56:24, the ECU dropped at
  16:57:25, reconnected 16:57:48–18:05:20; 014 032 055 18:06–18:08,
  055 relearnt; 014 001 003 18:09:21–18:42:21; 032 055 at 18:43): a
  part-warm start (42 °C), **about an hour of stop-and-go queue**, oil
  90 °C at 17:12, a restart at about 18:02 (the key off under a
  minute), **eight full-throttle pulls**, **a 31-minute warm stop**
  (18:13:05–18:44:15), the parking brake on, the everyday state,
  **the A/C on for its two minutes** at 18:39:15 and a minute
  untouched after; the fault memory empty at every read.
- **Changes after:**
  - *measured:* **the prediction, against `73`** (`changecheck.py check
    75 --before 73 --record "ecu8 idle 860"`): `rpm+ air+ fuel_lh+
    spark_gain=` met (878 rpm on the bus, 4.02 g/s, 1.50 l/h, −0.20° a
    rpm); **`advance=` against** (−6.1°, `73` −4.4). With the tenth an
    rpm figure loses at 860 taken back, **the slow swing 3.07, the 2–3
    Hz band 2.38 and the common part 3.44 — `73`'s** (3.05, 2.37,
    3.27). 3's floor −9.0 % (`73` −7.0), over the stop −12.9 %, −16 to
    −20 in its first five minutes and no swell in minutes 10–25; 4 at
    −6.4 % beside it (the third lowest of 47); **014 1.2 a minute at
    the stop** (88 % on 3) **and none in the hour before the restart**,
    though `aktivováno`. 032 **+0.8 / +5.5**, the first positive idle
    cell; 055 0.00 / −0.35 g/s. **The coolant to 101.9 °C, the oil 104
    °C at the idle and 106 at its highest — both the highest of 47.**
    The crank 704 ms at 42 °C. The meter low (`L`). The lamp only
    before each start.
  - *felt* (*owner*): in the queue the idle unsettled, "as if one
    cylinder now and then hardly fires at all"; at the stop 3's swell
    felt, "not that bad", a small twitch the whole time; **better than
    `74`, about the same as `73`**; the oil and coolant warmer than he
    is used to.
  - *not known:* why the ECU takes 1.7° more spark off the same table
    at 860; what held 014 at zero for the first hour.

The faster idle did what was reckoned to the air and the fuel and
nothing to the calm, by the bus or the seat: the flywheel was not the
lever. Read in `open.md` *Where it stands*, S1 (*`75`, the idle at 860
rpm, read*), S3 and `plan.md`, *`ecu8` read*; next `ecu9`, the spark 4
earlier (`advance-4.bin`, *the owner's choice*), not `stagez-10.bin`
back.

## 15 December 2026 night — `fuel3`, the fuel factor on cylinder 3 alone (`fuel3.bin`)

- **Repairs:** **`fuel3.bin` written over `idle860-z10.bin`** (01:20–01:3x,
  ecuflash-master, checksum matched; four earlier attempts ran the
  release by mistake and were refused, the ECU unchanged): the
  original with the per-cylinder fuel factor's mask `05` → `02` and
  its 800 and 1,000 rpm rows at 148, **3 alone +15.6 %**, 1 and 4
  without the factory's +1.6 %. Then, by hand (*the owner*): the
  no-communication code cleared, **098**. Every adaptation reset.
- **Tests:** **`76`, the captured drive by the protocol** (01:45–02:47;
  VCDS 014 033 003, at the stop 032 055 033 twice to let 055 settle,
  then 014 033 003 02:24–02:46, 032 055 at 02:47): a cold start, oil
  90 °C at 02:02:38, eight pulls and the motorway, **a 31-minute warm
  stop**; the fault memory empty at every read.
- **Changes after:**
  - *measured:* **3 not weak** — on `cylscan.py`'s names its floor
    −0.8 % (the original's December −6.9), turned by 360° the
    strongest (+12.8 %); no swell in a 24.5-minute floor, its weak strokes
    2.9 per 1000 (15.1); **pair 1/4 worse** — 11.8 weak strokes per
    1000 (the original 1.4–8.4), its weak cylinder −14 %, 014 8.6 a
    minute on it, 6 % on 3; the grade 88. 032 −1.6 → **−4.7 / +5.5**.
    The meter low.
  - *felt* (*owner*): nothing reported for the stop.
  - *not known:* which of 1 and 4 is the weak one (the wheel names the
    pair only; `open.md` S1, *The fuel factor series, read by pair*).

3 answers fuel at this idle; the factor taken from 1 and 4 shows in
pair 1/4. Read in `open.md` S1, S3 and `plan.md`, *`fuel13`*.

## 15 December 2026 night — `fuel13`, the factor on cylinders 1 and 3 (`fuel13.bin`)

- **Repairs:** **`fuel13.bin` written over `fuel3.bin`** (03:13:42,
  checksum matched): mask `03`, 1 and 3 at 138 (+7.8 %), the sum as
  `fuel3`'s. The owner's clearing and **098**. The adaptations reset.
- **Tests:** **`77`, the captured drive by the protocol** (03:40–04:30;
  VCDS 014 033 003, at the stop 032 055 033, then 014 033 003
  04:06–04:28, 032 055 at 04:29): no motorway, oil 90 °C at 03:52:29,
  pulls, **a 30-minute warm stop**; the fault memory empty at every
  read.
- **Changes after:**
  - *measured:* pair 1/4 **9.1** weak strokes per 1000, 2/3 **3.5**; no
    swell of 3; the grade 83; **014 nothing at the stop and once in
    the session**, recognition on; 032 −7.0 → **−5.5 / +7.0**. The
    25-minute stop not named by `cylscan.py`. The meter high.
  - *felt* (*owner*): "calm, now and then something, but better".
  - *not known:* why 014 counted nothing.

## 15 December 2026 early morning — `fuel34`, the factor on cylinders 3 and 4 (`fuel34.bin`)

- **Repairs:** **`fuel34.bin` written over `fuel13.bin`** (04:46–05:0x,
  checksum matched): mask `06`, 3 and 4 at 138, the sum as before.
  The owner's clearing and **098**. The adaptations reset. In the ECU
  until `fuel134` (15/12 midday).
- **Tests:** **`78`, the captured drive by the protocol** (05:08–05:49;
  VCDS 014 033 003 throughout): oil 90 °C at about 05:17, pulls,
  **a 26-minute warm stop**, nothing touched; 032 055 at 05:53, after
  the capture; the fault memory empty at every read.
- **Changes after:**
  - *measured:* pair 1/4 **7.0**, 2/3 **2.1**; no swell of 3; **the
    grade 61**, the calmest of the three (the original's December 59);
    014 3.6 a minute, on the weak one of 1/4; `fuel34`'s prediction
    met on the turned names, against on `cylscan.py`'s (`plan.md`,
    *`fuel34`*, *Read*); the pulls as `77`'s, the meter high on both.
    032 **−3.9 / +4.7**.
  - *felt* (*owner*): "calm again, certainly no big shakes"; the pulls
    better than on `77` — not borne out by the bus.
  - *not known:* which of 1 and 4 is the weak one — `fuel134`
    answered (15/12 midday): both need their share.

Over the three: 3 swells on none with extra fuel; the cylinder of 1/4 left
without the factory's share goes weak. Read in `open.md` S1, *The fuel
factor series, read by pair*, S3, and `plan.md`, *`fuel34`*.

## 15 December 2026 — the fluids checked before `fuel134`

- **Repairs:** engine oil **topped up, about 0.15 l**; **coolant topped
  up, about 0.25 l** — the first loss the owner has seen since the
  coolant was changed (6/2026 and once more since, `vehicle-history.md`;
  the water pump renewed 8/12/2026), with much brisk driving lately
  (*owner*).
- **Changes after:**
  - *not known:* whether the coolant goes on falling; only watched,
    not a symptom (*owner*, 15/12).

The oil's fall is as before (`vehicle-history.md`, 27/10 and 29/11); the
coolant's is new.

## 15 December 2026 midday — `fuel134`, the factor on cylinders 1, 3 and 4 (`fuel134.bin`)

- **Repairs:** **`fuel134.bin` written over `fuel34.bin`** (about
  11:0x, `--slow`, checksum matched, no read-back): mask `07`, 1, 3
  and 4 at 138, the sum 542. The owner cleared the no-communication
  codes and ran **098**. The adaptations reset. In the ECU until
  `fuel134b` (15/12 afternoon).
- **Tests:** **`79`, the captured drive by the protocol** (11:17–12:33;
  VCDS 014 033 003 throughout, one part): a cold idle of 4½ minutes
  (oil 30 °C), much queue, oil 90 °C at about 11:37, six full-throttle
  pulls by the bus' count, **a 29-minute warm stop**,
  nothing touched; **injector 4's connector off for about 40 s at its
  end** (12:29:49–12:30:30 by the bus); the fault memory empty before,
  P1240 (N34 open), P0300 and P0304 after, from the cut, **not
  cleared**; 032 055 at 12:33, the engine idling.
- **Changes after:**
  - *measured:* **named by the cut of 4, the wheel agreeing**: 1 +9.1,
    4 +2.6, 3 −3.9, **2 −7.8 %**; pair 1/4 **1.45**, 2/3 **5.5**; 3
    sinking three times to −12…−15 %, no swell; 2 the weak one for the
    last ten minutes; **the grade 43, minutes 2–10 41, the calmest of
    36 long stops**; the cold idle 72 over 4½ minutes (its first minute
    106, as others); the scatter at a light pedal the lowest of 29
    drives; 014 1.9 a minute, 3 32 and 2 21 of 58 rises; the common
    part 3.71, the highest of 50 — cylinder 2's scatter alone, the
    leaned one; all four's 3.41, inside the original's December
    3.17–3.76 (*this said "watched" until 15/12 afternoon*). 032 **−7.0 / +7.0**; 055
    −1.13 to −1.17 g/s learnt. `fuel134`'s prediction: pair 1/4 met,
    **pair 2/3 against** — the second drive not run (`plan.md`,
    *`fuel134`*, *Read*).
  - *felt* (*owner*): the cold idle "never this calm since the
    secondary-air pump was switched off", "maybe the best yet"; calm in
    the seat the whole drive and at short stops; 3's sinks "felt only
    faintly, certainly less than on the other maps"; the drive itself
    calmer at a light pedal — borne out at 1,600–2,100 rpm (the
    scatter the lowest on record), not shown at 1,150–1,600.
  - *not known:* whether 2's weakness at −5.5 % or 3's sinks at +1.8 %
    would settle on a second drive — `fuel134b` answered for 2 (15/12
    evening): the extra relative fuel did not prevent it (one drive,
    A002.2); whether the ECU drops the cut's codes by
    itself (the owner cleared them before `fuel134b`).

Read in `open.md` S1, *The fuel factor series, read by pair*, *`fuel134`
read*, S3, and `plan.md`, *`fuel134`*, *Read*.

## 15 December 2026 evening — `fuel134b`, the same three cylinders at 134 (`fuel134b.bin`)

- **Repairs:** **`fuel134b.bin` written over `fuel134.bin`** (the
  afternoon, the black cable, `flash_m59.py write --recipe fuel134b
  --slow`; the slow init failed twice, then connected; the checksum
  matched, no read-back): mask `07`, 1, 3 and 4 at 134, the sum 530.
  The owner cleared the no-communication codes (and `79`'s cut's) and
  ran **098**. The adaptations reset. **In the ECU since.**
- **Tests:** **`80`, the captured drive by the protocol** (about
  16:31–18:19; VCDS 014 033 003 throughout, one part): started
  part-warm (42 °C), an hour of mostly queue, oil 90 °C at about 16:48,
  six full-throttle pulls by the bus' count, the meter high; **the
  owner restarted the engine at 17:16:40** (off 7 s) because 014 had
  not counted; **a 26-minute warm stop to the cut** (from about
  17:48:30), nothing touched; **injector 4's connector off for about
  54 s at its end** (about 18:14:12–18:15:06 by the bus); the fault
  memory empty before, P1240 (sporadic), P0300 and P0304 after, from
  the cut; 032 055 at 18:18, the engine idling.
- **Changes after:**
  - *measured:* **named by the cut of 4**: over the whole run (the
    cut's strokes out) 1 +10.2, 4 +5.6, 3 −6.7, 2 −9.1 %; over the 25.5
    minutes to the cut 1 +10.5, 4 +6.0, 3 −8.2, 2 −8.3 % and **pair 1/4
    1.82, pair 2/3 4.92** weak strokes per 1000 (by the cut's names: the wheel cannot
    read this stop, and on `79` the two agree to the stroke); **3 sank
    from −8 to −14.5 % over the first 18 minutes, then within 40 s
    (about 18:08:20) rose to +2 % while 2 fell from −11 to −18 % and
    stayed there to the end, after the cut too** — six full minutes
    before the cut with 2 under −10 %; nothing on the bus or in VCDS
    moved at that moment; **the grade 43, minutes 2–10 40, the calmest
    of 37 long stops** (`79` 41); 014 2.1 a minute at the stop once it
    counted, 42 of 60 rises on 3 and 12 on 2 — on 3 while 3 was the
    weak one, on 2 after; **014 counted nothing for the first 72
    minutes**, its first count 28 minutes after the restart (S3); the
    fuel at idle 1.15 l/h (`79` 1.07, predicted 1.05–1.10); the scatter
    at a light pedal 71 (`79` 43). 032 **−4.7 / +7.0**; 055 −1.04 g/s
    learnt. `fuel134b`'s terms (`plan.md` Part 2, *The choice after
    `fuel134`*): pair 1/4 met, **pair 2/3 not, 2 under −10 % for six
    minutes, 2 at −11.5 % on `a2`** (the limit −6, `79` −9.3), the grade
    met, no swell of 3 by `swellscan.py`.
  - *felt* (*owner*): the idle in the queues very calm, calmer than
    `fuel134`'s; at the warm stop a wave at 17:49 and at 17:57 (3 at
    −12 % then), "one can drive with it, better than some earlier
    maps"; 3's waves still coming, shallower.
  - *not known:* what moves the weakness between 2 and 3 in one step
    with nothing else changing; what holds 014 silent for the first
    hour of a drive (S3).

Read in `open.md` S1, *`fuel134b` read*, S3, and `plan.md` Part 2,
*The choice after `fuel134`*.

## 15 December 2026 night — `fuel134-adv8`, 138 with the spark 8 steps earlier (`fuel134-adv8.bin`)

- **Repairs:** **`fuel134-adv8.bin` written over `fuel134b.bin`** (from
  22:20:08, the black cable, `flash_m59.py write --recipe fuel134-adv8
  --slow --yes`; the byte sum and the first wake's checksum matched, no
  read-back): `fuel134`'s fuel (mask `07`, 1, 3 and 4 at 138) with the
  idle's spark tables 8 steps earlier. The owner cleared the
  no-communication codes and ran **098**. **In the ECU since**, kept
  by the seat (`plan.md`).
- **Tests:** **`81`, the captured drive by the protocol** (about
  22:42:50–23:42:58; VCDS 014 033 003 in two parts, the unit dropping at
  the start): started cold (coolant 37 °C), a cold standing idle,
  oil 90 °C at 22:58, sixteen full-throttle pulls by the bus' count,
  **the eight read all in the meter's low state** (b7 160); **a
  26-minute warm stop to the cut** (from about 23:12), the parking
  brake on, the driver's door open about a minute in its 15th minute;
  **injector 4's connector off for about 47 s at its end** (about
  23:38:24–23:39:11 by the bus, 3,346.5–3,393.5 s); the fault memory empty
  before, P1240 (sporadic), P0300 and P0304 after, from the cut; 032
  055 at 23:42, the engine idling; the tank on reserve (5 l).
- **Changes after:**
  - *measured:* **its prediction met** for the advance (9.3°), the
    air (2.84 g/s), the throttle, the idle speed and both pairs (1/4
    1.13, 2/3 7.47), the fuel (0.95 l/h), the slow swing (4.76) and
    the grade in the direction written; **3's floor against
    "unmoved"** (−5.5 %, `79` −2.3). Named by the cut of 4: 1 +7.9, 4
    +4.8, 3 −5.7, 2 −7.0 % over the stop; 3 on its floor throughout,
    never a swell; 2 at −1…−4 % for seven minutes, then mostly −7.5
    to −10 %, never five minutes under −10 %; **the grade 33, minutes
    2–10 38 and 10–25 30, both the calmest on record**; 3's weak
    strokes 9.7 per 1000 to the cut (`79` 5.2), as deep as `79`'s,
    half as many deep ones as `72`'s; the lambda loop's cycle as on
    `79`/`80`, 2's and 3's weak strokes 3.8 × and 2.5 × in its lean
    part (the whole run; 3.5 × and 2.5 × to the cut, A005.2); 014 4.1
    a minute at the stop over the 43 % of it recognition was on
    (A005.1), 30 of 48 rises on 3 and 16 on 2, the meter low; **014's rises follow the stroke's depth** (the
    owner's question). 032 **−4.7 / +3.9**; 055 −0.56 g/s learnt.
  - *felt* (*owner*, before any figure): the cold idle "completely,
    beautifully calm"; at the stop a very slight unrest in its first
    minute, then calm; from 23:18 a slight unrest "heard more than
    felt", not kicking the seat, while 2 sank; at 23:20 a very gentle
    tapping where earlier maps gave a big dip every few seconds; at
    23:23 a wave; unchanged after minute 20; he likes the map, better
    in the waves than the classic big dips; the lower idle
    consumption (0.91–0.99 l/h) liked too.
  - *not known:* whether 014's
    higher rate is the meter's low state or the lower load.

Read in `open.md` S1, *`fuel134-adv8` read*, S3, and `plan.md` Part 2,
*`fuel134-adv8`*, *Read*.

## 16 December 2026 — `loop1`, VCDS 006 with 003 through a 25-minute warm stop

- **Repairs:** the fault memory **cleared by the owner** at home after
  `81` (P1240, P0300, P0304 from the cut of 4), so 032 relearnt from
  zero on this morning's drives. Nothing else changed: `fuel134-adv8.bin`
  stays. **Cleared again by the owner on arriving, after this entry's
  readings** (P0300, P0302; reported in the afternoon): 032 from zero
  once more for the drive home (`alt1`) — **not 055's learnt air nor
  the altitude factor**, which `alt1`'s reading before the start
  found where the morning had left them (−1.53 g/s, −34.4 %; as
  first written here: "032 and 055 from zero").
- **Tests:** **`loop1`**, VCDS alone, the MFD in, no capture (laptop
  clock): the fault memory 10:28:50; **006 with 003 from 10:29:03**,
  one part, the whole log a standing warm idle in the everyday state
  (the owner already standing warm), 25 minutes on his stopwatch at
  10:55:48, "konec" 10:56:17; the fault memory 10:56:29; 032 055 from
  about 10:57:40, the engine idling. The display photographed at the
  stop's start, during it and at its end (`display.csv`).
- **Changes after:**
  - *measured:* **the gain maps' load `A6` at 27–33 through the whole
    stop** (`tools/loadaxis.py`: 28.7 mean over minutes 0–5, 29.1 over
    20–25; 2,723 of 2,728 samples kept), **006.4 at −35.2 %
    throughout** (`C00D` 83), the intake air 24 → 58 °C; the displayed
    load 28.9 → 30.6 % from the air's warming, not the load; the
    advance 9.5° → 6.4° by five-minute means with the throttle
    1.74° → 2.42° and the air 2.72 → 2.78 g/s (`81`'s stop 10.2° →
    8.0°). Both stops in the gain maps' first column, 10 / 34
    effective. **The fault memory before and after: P0300 and P0302**
    (35-00), **the first cylinder-2 misfire code on record**, stored
    on the morning's drives with no lamp (*owner*). 032 **−8.6 /
    +7.0** (`81` −4.7 / +3.9), 055 −0.10 / −1.51 g/s. The display at
    the end: DrvHealth 48, DrvMisf 9.1, DrvWeak −8.0 (3), DrvIdleMin
    48.6; the cylinders' page 8.5 / −7.0 / −6.5 / 5.0 at the end, 2
    and 3 both under the mean on six of the seven photographs of the
    stop (2 at 0.0 once, 10:29:07), 1 and 4 over it.
  - *felt* (*owner*): nothing on the drive; IdleHealth higher than on
    15/12 (30–40 then), about 60 in the queues, mostly 40–50 at the
    stop.
  - *not known:* which drive stored P0302. *(Until the same day's
    trace this also asked whether the fault clear had reset `C00D`,
    about 98 on `81`'s stop: the factor falls within minutes of any
    drive at 20–35° of throttle, so the morning's drives account for
    83 either way — `open.md` H23, *The low state is the load's cap*.)*

Read in `plan.md` Part 2, *Where the idle sits on the gain maps*,
`open.md` S1 and S3, and `lambda-adaptation.md`.

## 16 December 2026, evening — `alt1`, the drive home with VCDS 014 006 003

- **Tests:** **`alt1`**, the laptop session, the MFD out, nothing
  changed (`fuel134-adv8.bin`; the fault memory and 032 cleared by the
  owner at midday, the car not driven since): 032 055 006 and the
  fault memory before the start, the engine off (16:30); the capture
  `82` from 16:29:31, **VCDS 014 006 003 16:32:47–18:17:01** in one
  part; oil 90 °C at 16:46; **fifteen full-throttle pulls by the bus'
  count**, two read in 3rd or 4th, both high; **a 57-minute warm stop**
  (17:17–18:14, the owner on a call in the car, the state not
  reported); **injector 4's plug off 18:10:20–18:11:09** (about 48 s,
  the stop's minute 53), three minutes more of idle, then home; the
  fault memory 18:17, 032 055 006 at 18:18 while driving; **the fault
  memory cleared by the owner at home, 006 for 20 s after it** (18:23,
  the engine off). The capture stopped about five minutes before the
  garage.
- **Changes after:**
  - *measured:* **named by the cut of 4: 1 +12.3, 4 +1.3, 3 +0.2,
    2 −13.7 % over the stop** — **3 level for the whole of it**, 53
    minutes unbroken on a floor at +0.2 % (the longest and the highest
    of 53 captures), **2 under −10 % from minute 5 to the cut, to
    −17 %** (its lowest on record; `81` −7.0), the pair's sum where it
    was (−13.5 %; `81` −12.7). Weak strokes per 1000: 1 0.5, 4 1.0, 3
    3.8, 2 4.0 — all four's 2.4, the fewest read. **The grade 42**
    (`81` 33), minutes 2–10 37, the calmest on record, 10–25 41; the
    advance 9.0–9.8° falling to 4.6° as the intake air rose from 29
    to 67 °C. **014 3.1 a minute at the stop over the 56 % of it
    recognition was on, 2 69, 3 18, 4 4 of 91 rises**; off the
    standing idle 1.1 a minute. **The fault memory: none before; after,
    P1240, P0300, P0304, the cut's — no P0302**; the lamp only at the
    start and from the cut. 032 **0.0 / 0.0 before, −7.0 / +8.6** at
    the end; 055's learnt air −1.53 g/s before the start (the clear
    had not reset it either), −1.32 at the end. **006.4, the altitude factor:
    −34.4 % before the start** (the midday clear had not reset it),
    down at 20–35° of throttle and up at 35° and wider — 14 of 15 and
    22 of 30 steps — to −22 to −26 % through the pulls, **still for
    the 57 minutes of idle** (−24.2 %), −22.7 % at the end and −23.4 %
    after the owner's clear at home; the pulls at the cap's edge (the
    load field at its top code in 22 of 27 samples, b7 182, about 3 %
    cut); the factor rebuilt from the load field and 003 within 0.02
    of 006.4 in all 100 stable minutes. Pulls in the lower gears read
    the same b7 as those in 3rd (183 against 182; *the owner's*
    question from the car).
  - *felt:* nothing reported.
  - *not known:* what moved the weakness from 3 to 2 between `81` and
    this drive on the same image — the adaptations learnt, the full
    tank, the gentler quarter-hour before the stop or its length.

Read in `open.md` S1, *`alt1` read*, S3, H23, *`alt1` read*, and
`lambda-adaptation.md`.

## 16 December 2026, night — `alt2` and `alt3`, there and back with VCDS 014 033 003

- **Tests:** **`alt2`** and **`alt3`**, the laptop session, the MFD
  out, nothing changed (`fuel134-adv8.bin`; the fault memory and 032
  cleared by the owner after `alt1`, nothing cleared between the two).
  **`alt2`** (`83`): 032 055 006 and the fault memory before the start,
  the engine off (21:03); the capture from 21:04:34, **VCDS 014 033 003**
  in two parts (the first to the start, the second 21:06:33–21:26:20);
  about 22 minutes of town and road, seven full-throttle pulls by the
  bus' count, **no stop and no cut** (*the owner*: no time); 032 055
  006 and the fault memory at the end (21:27). **`alt3`** (`84`): 032
  055 006 and the fault memory before the start, the engine off
  (23:03); the capture from 23:04:24, **VCDS 014 033 003
  23:05:06–23:33:52** in one part; **9½ minutes at a standing idle
  after the start** (the owner waiting for the audit; oil to 69 °C,
  coolant 92 °C), then town and road, seven pulls by the bus' count;
  "konec" at about 23:33, 032 055 006 at 23:34:51 while driving; the
  capture closed still driving. Both read against the throttle
  model's recipe before the write (`altfactor.py --check`, 23:34).
- **Changes after:**
  - *measured:* **both drives fit the recipe's curve, held out** —
    `alt2` 10 cells 0.96–1.02, the factor in the window at 25–35°
    0.966; `alt3` 11 cells 1.00–1.05, 0.987; **the 40° column covered
    by neither**. **No cylinder named** (no cut; `alt3`'s idle unnamed,
    the strongest slot 0.8 rpm clear, no overrun before it). **The
    fault memory empty in all twelve saved reads — no P0302**; the lamp only
    at the bulb check. 014 off the standing idle 0.25 and 0.26 a
    minute (`alt1` 1.7 counted alike), 3.5 a minute over `alt3`'s
    part-warm idle. 033.1 over that idle detrended 1.25 %, as `81`'s
    warm stop. 032 **0.0 / 0.0 → −4.7 / +7.0** (`alt2`), **−7.0 / +7.0
    → −7.8 / +7.0** (`alt3`); 055's learnt air −1.26 → −1.49 g/s;
    **006.4 −23.4 → −26.6 → −18.8 %**. The pulls high (b7 186).
  - *felt:* nothing reported.
  - *not known:* the pair's state on this image — without a stop and
    a cut these two drives cannot say whether 2 or 3 is the weak one.

Read in `open.md` S1, *`alt2` and `alt3` read*, S3, H23, *`alt2` and
`alt3` read*, and `lambda-adaptation.md`.

## 17 December 2026, night — `image`, the first drive on `fuel134-adv8-swing6-throttle.bin`

- **Repairs:** **`fuel134-adv8-swing6-throttle.bin` written over
  `fuel134-adv8.bin`** (16/12 before midnight, the engine as `alt3`
  left it; 197 cells, SHA-256 `34aa1829…`, the checksum matched, no
  read-back): the lambda controller's two gain maps at 6 / 20 in the
  idle's cells and the throttle model's five columns read at the
  body's own angles, the fuel (138 on 1, 3, 4) and the spark (+8) as
  before. **Every adaptation reset; the crank wheel's adaptation with
  them.** The no-communication codes cleared and 098 by the owner.
- **Tests:** the laptop session, the MFD out (`85`; 17/12
  00:06–01:57). 032 055 006 before the start; **VCDS 014 033 003**
  through the drive out, the pulls (24 by the bus' count, the laptop
  counting 9) and the warm stop's 25 minutes; **the engine restarted
  by the owner at about 00:36** because 014 counted nothing; **033
  alone** for three minutes at the stop; **injector 4 unplugged for
  48 s** (01:10:53–01:11:41); 032 055 006 and the fault memory;
  **202 203 204**, then 014 203 204 on the way home and 004 014 204 at
  a last stop — blower 3 and the rear window's heater, then **every
  load on** for five minutes (01:46:41–01:51:24), then the everyday
  state; 032 055 at "konec" (01:56:43). The codes cleared by the
  owner at about 01:59.
- **Changes after:**
  - *measured:* **the swing's gauge met** — 033.1's detrended spread
    over the stop's first 1,500 s **0.78 %** (predicted 0.70–0.91;
    `81` 1.16), the probe still switching (1,005 crossings of 0.45 V in
    1,669 samples; `81` 1,150); the plain spread 1.16 % (`81`
    2.22, the lowest of 39). **The fit's gauges**: 006.4 **−10.2 →
    −1.6 %** at the stop's end; the load over the model inside the
    adaptation's window 0.94 (0.65 against the original model);
    **every pull high** (b7 192, the load field 79–84 %), six
    full-throttle samples at 99.5 %, each the first after the
    throttle reopened on an upshift. **By the cut's names** over the
    stop: **1 +9.5, 4 +1.9, 3 +0.9, 2 −12.3 %**; 3 level throughout,
    2 near the others for three minutes and at −8 to −16 % from the
    fourth; weak
    strokes a thousand 1 1.3, 3 5.4, 4 1.5, 2 5.9. **2 not worse by
    the rule** (above −20.4 %, no P0302). The grade 41 (3rd of 56);
    the slow swing 3.75 rpm (`81` 4.76); the fuel 0.96 l/h, 797 rpm,
    the advance 9.8°, the air 2.90 g/s; the idle's load field
    20.3 % (the scale's, not the charge's). **014 counted nothing
    until the wheel was learnt again** (204.1 `00000000` at 01:18:39,
    its first bit at 01:29:03, band 1 at 01:29:47; the first rise at about 01:38:24), and
    **the cut stored P1240 alone** — no P0300 or P0304; the lamp lit
    from the cut to the capture's end. 032 **0.0 / 0.0 → −4.7 / +3.9
    → −5.5 / +3.9**; 055's learnt air −1.14, then −0.88 g/s. Every
    load on: IdleHealth 8 and 13 on the monitor, the supply 12.04 V
    (004); 27–29 back in the everyday state. The pulls' torque by
    the acceleration as `alt2`'s and `alt3`'s, 0–5 % under `81`'s
    above 5,000 rpm, inside the method's spread; the spark at full
    throttle 3.5–5° later than on the drives with the load on the
    cap, the mixture richer.
  - *felt:* the pulls "not as willing above about 5,000 rpm"; the
    tip-in cleaner, **the hesitation after an upshift with the pedal
    floored again gone**; the warm idle calm, "the odd very slight
    twitch", better than the last days or not he cannot tell.
  - *not known:* whether the factor now stands still (the morning's
    drive, 006.4 itself); whether clearing the codes forgot the
    wheel again (204.1 cold); what the knock control does in the
    pulls at the true load (020 not logged).

Read in `open.md` S1, *`image` read*, S3, H23, *`image` read*;
`ecu/README.md`, *Misfire detection* and *Full throttle on the fitted
model*; `lambda-adaptation.md`.
