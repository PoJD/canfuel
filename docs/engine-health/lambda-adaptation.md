# The idle's negative lambda adaptation — what is seen, and its causes ranked

**One working document for one question**: why VCDS block 032's idle
cell (the additive lambda adaptation) has read negative at every reading
since August — the ECU taking fuel away at idle — and what makes it.
The idle is where this engine's main fault is, so the idle cell is what
this file is about; the part-load cell is kept beside it where it helps.

*Started 28/11/2026 at the owner's request*: everything about the
adaptation in one place, with **a clean ranking of the possible causes**
and **what the data show**, kept current like `open.md` (`CLAUDE.md`,
*Engine health*). It holds the evidence and the ranking; `open.md` S19
(P0172 and 032's split) points here, and the hypotheses that also bear
on the idle's roughness (H7, H22; H11 until it was settled 1/12,
`refuted.md` C32) stay in `open.md` with a pointer
back. Settled forms keep their `refuted.md` entries (C20, C21, C22, C27,
C30, C31); this file names them and says what of each is left.

**Rules for this file.** Every 032 reading of a session goes into
*The readings*; every reading, repair or test that bears on a cause
goes into that cause's evidence and, if it moves anything, into *Where
it stands* — in the same commit, unasked. A ranking change is agreed
with the owner. A cause settled against moves to `refuted.md` and its
row here says where it went. Marks as in `open.md`: *owner*, *general*
(engine knowledge or a source), *reasoned* (inference), *measured*.

---

## Where it stands — 17 December 2026

*Condensed 9/12/2026 at the owner's request: the dated paragraphs of
1/12–8/12 are folded into what they showed; each reading stays in *The
readings* and its drive in `idle-log.md`. The section as it stood:
`git show d8cbf35:docs/engine-health/lambda-adaptation.md`.*

**What is seen** (*The readings*, *What the data say*): the idle cell
**−0.8 to −14.8 %, median −6.3 % (to 7/12), at every end-of-drive
reading** (39 since 21/10; −5.5 and −4.7 on the old parts in August
and September), **never positive until `75`** (+0.8, 14/12 evening:
the first drive after a reset, at 860 rpm; below); the part-load cell +2.3 to +8.6 %,
median +6.3 %. **The idle's need changes from day to day by up to
thirteen points** (28/11): the cell learns it within a minute or two of
warm idle and the live regulation then sits within a point of zero, so
the cell is that day's need, not a slow memory — **towards zero after
long hot running, away from it after cold, gentle driving** (O3). A
fault in a part — the pressure, an injector, a meter's curve, the
supply — is the same every day and cannot swing thirteen points;
something the drive fills and hot running empties can. M2–M6 can only
be a **floor** under the swing: on its best day the idle needed about
−2.5 % (25/11).

**12/12**: `ecu2` reset the cell again (the original written back,
then Stage Z at 4 steps, the idle's spark 3° later and its charge
about 4 % up at λ = 1 — the lambda controller's mean unchanged,
`open.md` S1, *What Stage Z 4 changed, measured*); **−1.6 / +4.7 after the first drive, −2.3 in the garage
after it** — as the first drives after every reset (−3.1 on `66`).
One drive on a fresh cell tells no cause apart; the ranking is
unchanged. **13/12, the second drive on it** (`69`, no driving
between: the odometer 157,410 at both ends): **−2.3 / +4.7 again**
after ten pulls and a 27.5-minute warm stop — the cell has not moved
back into its band as after `66`'s reset (−6.3 on the next morning's
four drives); a cold, gentle drive is what has taken it down before
(O3), and this one had none. **13–14/12, the spark series** (four
flashes in a night, each a reset; `70`–`73`): **−3.1, −1.6, −3.9 and
−0.8** on the idle cell after each image's drive, **+4.7 on the
part-load cell every time** — the first drives after a reset, as
before; **the idle's charge moved 25 % between the images** (0.99 to
1.31 l/h) **with λ = 1 held and the cell's figure no different** —
a fixed fuel or air error at idle would weigh by the charge, and one
drive from zero cannot read it. The ranking is unchanged. **14/12, `ecu7`** (`74`, the original's charge on a
tilted spark): **−1.6 / +6.3** — the first drive after a reset again;
the part-load cell +6.3, above the series' +4.7 on the same kind of
drive (one reading). The ranking is unchanged. **14/12 evening,
`ecu8`** (`75`, the idle at 860 rpm, its charge a seventh over `73`'s:
4.02 g/s, 1.50 l/h): **+0.8 / +3.9 at 18:07 and +0.8 / +5.5 at the end
— the first positive idle cell on record** (*the owner* pointed it
out), λ = 1 held (the lambda controller's mean −0.42 %). *Reasoned*:
every cause ranked below is an error of a fixed size — vapour from the
oil, an offset, a dead time, a leak, a curve at small flow — so each
weighs less on a larger charge, and the hour of queue before it was
long hot running, which M1 says empties the oil; a fixed error of
`73`'s −0.8 would read about −0.7 on this charge, not +0.8, so the
charge alone does not make the step. One drive from zero after a
reset, as every reading since 12/12: it tells no cause apart. The
ranking is unchanged. **15/12, the per-cylinder fuel factor** (`76`–`78`,
three writes in a night, each a reset; `open.md` S1, *The fuel factor
series, read by pair*): **−4.7, −5.5 and −3.9 / +5.5, +7.0, +4.7** at
the ends. Each image gave the four about 3 % more fuel at idle than
the original (the factors' sum 532 against 516), and with 033 the
loop's total reads −5.1, −6.2 and −4.3 % against about −2 on the
series' first drives after a reset (`70`–`75`) — **2 to 4 points
leaner, the extra fuel taken back: the factor runs at idle**
(`plan.md`, *`fuel3`*'s question, answered on 033 + 032 together).
For M4: 3's imbalance mended on all three, but the weak stroke moved
to pair 1/4 rather than going (S1), so the probe saw an imbalance
throughout — nothing for or against. One drive from zero each: the
ranking is unchanged. **15/12 midday, `fuel134`** (`79`, the factor on 1, 3 and 4, the
sum 542, **about 5 % more fuel** than the original): **−7.0 / +7.0** at
the end — **the extra fuel taken back in full**: without it about
−2.0, as `76`–`78` read −1.6, −2.4 and −0.8 without theirs and every
first drive after a reset since 12/12 (−0.8 to −3.9). So the most
negative idle cell of the series is the image's, not a need of the
day's: **it tells no cause apart, and the ranking is unchanged**. The
owner's question (15/12) — −7.0 against O10's "more negative goes with
calmer" — is read in O10. **15/12 evening, `fuel134b`** (`80`, the same three at 134, the sum
530, **about 2.7 % more fuel** than the original): **−4.7 / +7.0** at
the end, inside the −4 to −5 predicted (`plan.md` Part 2, *The choice
after `fuel134`*) — again about −2 without the image's extra fuel, and
the sum 12 lower than `fuel134`'s (about 2.3 %) given back as reckoned, the cell 2.3 points nearer zero. The
image's arithmetic holds; the ranking is unchanged. **15/12 night, `fuel134-adv8`** (`81`,
`fuel134`'s fuel — the sum 542, about 5 % over the original's — with
the idle's spark 8 steps earlier): **−4.7 / +3.9** at the end, 2.3
points nearer zero than `fuel134`'s −7.0 on the same fuel. No figure
was written for 032 before this drive. *Reasoned*: the earlier spark
took about 10 % off the idle's air and fuel together (2.84 g/s, 0.95
l/h against 3.16 and 1.07), which leaves the mixture where it was, so
the cell's move is not the spark's arithmetic; a reset's first drive
reads −0.8 to −7 on this series, and the part-load cell's +3.9 (+7.0
on `79` and `80`) came on a drive in the meter's low state. One
drive; the ranking is unchanged. **16/12, `loop1`** (the same image,
after the owner's clear of 15/12 night): **−8.6 / +7.0** at the end of
a morning's drives with about 49 minutes of idle, the last 27 a hot
warm stop — the most negative reading on the fuel images, about −3.6
without the image's extra 5 % (*reasoned*, as for `79`). One reading,
a reset's first day; whether it is the hot idle's (M1's form) or the
day's is what the record of drives (*Next*, T2) reads, not one figure.
The ranking is unchanged.

**16/12, the lambda loop in the ECU's code** (the audit's A006.2, read
again in `ecu/m96dis.py`; `ecu/README.md`, *The lambda controller*):
032.2 is the high byte of `C824`, which multiplies the controller into
the fuel at `0x29636` — the multiplicative cell, as VW says; 032.1
reads `C829`, whose use was not traced. The front controller's mean
is also shifted by a wait from a bias map and by the rear loop's
`C874`, neither read by any 032 field (*What 032 is*). No reading, no
cause moved: the ranking is unchanged.

**16/12, the meter's two states are the ECU's cap on the load**
(`open.md` H23, *The low state is the load's cap*; `refuted.md` C38):
the "low state" is the ECU cutting the meter's load off at a cap its
altitude factor sets, not anything on the meter's signal — so it says
nothing for M2, as before, and **the meter reads the throttle model's
air to 3 % at full throttle whenever the cap is clear**. (*Added 16/12
evening, the audit's A008.4*: that holds on the new meter's two
cap-clear logs, 4/10 and 9/10 — 24/9's, read beside them until now,
was the morning's drive on the old meter; and 003's air is the load
after the cap, so on the cap it shows the cap's air. Nothing in it
for the idle cell or the ranking.) The factor
itself (0.60–0.86 at the warm stops of 38 captures, from the throttle
body of 2/10 against the ECU's throttle model) is new here: **the idle
cell against it, ρ −0.39 to −0.42 over 16–17 captures** — the lower
the factor, the less negative the cell — under what counts at that
number. **The factor's readers, traced the same day** (`open.md` H23,
*What the factor reaches*; `ecu/README.md`, *Who else reads it*):
**none touches the fuel at a warm idle** — the one path into the idle
is the idle air, scaled by 128 / factor, which the cell does not see
(the load there is the meter's); the cranking fuel is 11 % down at
0.70 or below; and two checks at a standing idle that work through
the mixture — the tank ventilation's, by its shape, and one that takes
hold of the lambda controller — do not run under 0.72, so most warm
stops since October ran without them. The −0.4 has no path in the
code. No cause moved: the ranking is unchanged.

**17/12, the throttle model fitted** (`85`, the first drive on
`fuel134-adv8-swing6-throttle.bin`; *The readings*): the idle cell
**−4.7, then −5.5** on a reset's first drive — where the first drives
after every reset have ended (−8.6 to +0.8 since 12/12), with the
image's three fed cylinders as before; the smaller swing was not meant
to move the mean and the cell does not say it did. **The part-load
cell +3.9 %, under the +7.0 to +8.6 of the three drives before**: read
as the cap's clipping gone — the cell had been holding the lambda
controller's make-up for a load cut off at 35–50° of throttle — and
not as fuel taken away; the controller's mean within ±1.2 % in every
band of throttle on the drive (*measured*; one drive from a reset, so
the cell's settled value is the next days'). With the factor near
0.97 the two idle checks that take hold of the mixture run again
(above); nothing stored on this drive. No cause moved: the ranking is
unchanged.

**Ranked** (*The causes, ranked*; **agreed with the owner, 28/11**,
unchanged since):
1. **M1 fuel from the oil through the crankcase ventilation** — fuel
   that cold starts wash into the oil, boiled off once the oil is hot
   and drawn in with the breather's gas; VW's own first cause for this
   engine's pattern. Fits the swing and its direction on most drives
   since (O3: `60`–`62` and the evening of 2/12 in its order), not on
   two (`58`'s 43 minutes of hot idle moved the cell nowhere, `first1`'s
   28.7 a step away).
2. **M2 an electrical offset on the air mass meter's signal** that
   varies (a contact, an earth, moisture) — C27 against its steady
   form; 8ae (the plug renewed, 2/12) moved neither the cell nor the
   meter's idle reading; the earth point C (4/12) left the cell back in
   its band by the third drive (−3.1, −2.3, −4.7). **The meter's two
   states** (`open.md` H23): the low state reads about 4 % less air at
   idle between drives (within `66` the idle did not follow it), yet
   the fuel off the counter and the cell (before the garage) are the
   same in both — the low reading does not reach the cell (O9); **and
   it is no electrical offset** (10/12 evening, `open.md` *Only with the
   throttle open*): part throttle reads alike in both states and full
   throttle low at the same reading (`refuted.md` C36), so it bears on
   M2 neither way — **and it is not the meter at all** (16/12: the
   ECU's cap on the load, `refuted.md` C38);
   at full throttle the low state keeps the loop closed and adds 6–22 %
   where the high state enriches open-loop (10/12; the throttle on its
   stop in both, the loop opening on the load read), and the cells stay
   alike all the same.
3. **M3 the ECU's supply below the injectors'** (`open.md` H22) — 1–3 %
   by its mechanism; the lowest reading came at night with the lights
   on, against it; 004's gap to the battery the same after the earth
   point C (5/12, 7/12). The bus cannot show the ECU's dead-time
   allowance (`open.md` H22, 9/12).

**Water in the ECU's bay** (9–10/12 night, *owner*; `open.md` H22):
standing water round the ECU and its looms after the car stood
outdoors; the ECU's connectors clean and dry inside (10/12). **It
touches M2 and M3 alike** — a damp contact on the ECU's
earth or connectors is the varying offset M2 names and M3's kind of
loss, and it would come and go with the rain, **a cause that can swing
from day to day**, which the steady forms of M2–M6 cannot (*reasoned*).
Not set against the readings yet: whether the cell follows the days
the car stood out in rain needs the rain beside T2 (`weather.csv` holds temperatures only).
The ranking stands until it is read with the owner.
4. **M4 the front probe read rich by cylinder 3's imbalance**
   (hydrogen; H11's form that `refuted.md` C32 does not refute) — a
   point or two, steady; the new rear probe (1/12) moved neither cell.
5. **M5 the fuel side: base pressure high, an injector leaking, the
   return restricted** (`open.md` H7) — steady, and a high pressure
   would pull the part-load cell negative too.
6. **M6 the air mass meter's own curve reading high at the idle's
   small flow** — steady; both meters negative.

**Not the idle's own misfires feeding the oil** (O8): the cell does not
follow the drive's misfires (r −0.15 on thirteen captures, +0.07 on 22
sessions of VCDS 014). **A clear does not touch what makes it** (1/12):
from 0.0 / −0.8 back to −4.7 / +5.5 within fifteen minutes of brisk
driving, as after every reset.

**Since the garage** (8/12, a probable reset with the alternator):
**−1.6 cold → −0.8 at the end of `63`'s stop → −1.6 home; `first1` −1.6
cold → −2.3** — five readings nearer zero than C27's band (−3.9 to
−9.4 since 16/11 but 25/11's −1.6), but a reset's first drives read so
(5/12's −3.1 and −2.3 went back to −4.7 on the third). The part-load
cell +1.6 to +6.3, low after the reset as always until a brisk drive.
**After Step 2's reset** (10/12, the ECU unplugged; `step2`, `66`):
**0.0 / 0.0 cold → −3.1 / +7.0** at the end, 055's learnt air 0.00 →
−0.80 g/s — the same first reading as after 4/12's reset (−3.1 / +2.3,
5/12), not nearer zero; `changecheck.py check 66`: H22's
`a032_idle_after+` not shown on the first drive. The part-load cell
already +7.0 after twenty pulls and a motorway stretch.
**The drives after it** (10/12): **−6.3 / +8.6 after the four morning
drives, −5.5 / +9.4 after the drive home** — back in C27's band, so
C27's earth form stays settled (`refuted.md` C27): **Step 2 did not
move the idle cell**, as neither earth point nor the meter's plug did.
The three were read together after the fourth drive, not one by one
(*owner*), which the rule does not need: nearer zero than −3.9 at the
end of all three was the revival, and the fourth already reads −6.3.

**Next**: 032 at the end of every drive, **each reading set beside the
drive before it** (cold starts that day, minutes of oil above 90 °C,
the last warm idle's length; T2) — the one record that reads M1
against M2 with nothing new to do. **Step 2's earth by the ECU (M2,
M3), 9–10/12**, with the water found in its bay, **moved nothing**:
from its reset −3.1 at the end of its captured drive (`step2`, `66`),
then −6.3 and −5.5 (10/12), back in the band (`refuted.md` C27).
`first3` has no date. Then **the breather test** (`open.md`, *Kept
for later*, 8ag; *Tests*, T1) and 8u's gauge for M5 by opportunity;
Step 3's soak of 3's and 4's chambers and ports (repair A) and EPR
flush in the spring; Step 4, the meter's plug measured from behind,
was dropped 16/12 (*the owner*: the two states are the ECU's cap), and
M2's one planned test with it. **16/12**: `alt1` read (the drive home,
VCDS 014 006 003): **0.0 / 0.0 → −7.0 / +8.6** over one drive with a
57-minute warm stop, on `fuel134-adv8.bin` — the idle cell where the
image's first drives have left it (−4.7 to −8.6; about 5 points of
it the image's own extra fuel at idle), the part-load cell at the
top of its range; nothing in it tells a cause apart, the ranking
unchanged. **16/12 night**: `alt2` and `alt3`, there and back on the
same image, nothing cleared between: **0.0 / 0.0 → −4.7 / +7.0**
(`alt2`, half an hour, no stop) and **−7.0 / +7.0 → −7.8 / +7.0**
(`alt3`: the cell moved on to −7.0 in the minutes after `alt2`'s last
reading, then −7.8 after a 10-minute part-warm idle and the drive) —
the idle cell where `alt1` left it, the part-load cell on its top
step; 055's learnt air −1.26 → −1.49 g/s; nothing in it tells a cause
apart, the ranking unchanged. **Next**: one image
(*the owner*, 16/12 evening, kept the same night; `plan.md` Part 1,
*Next*): the lambda
controller's smaller swing — not predicted to move the idle cell —
together with the ECU's throttle model fitted to the throttle body of
2/10 (a recipe built at the desk first), which brings the idle air's gain from
1.45 to about 1.05 — the one path from the altitude factor to the idle
cell, read on that drive's 032 and 055.

**29/11**: an oil leak found at the oil cooler's line by the sump
(`open.md` S28, *owner*) — nothing here: not the breather's path.

---

## What 032 is, and how it learns

**VW's specification** (`vcds.md`): field 1 the idle cell, **additive**,
field 2 the part-load cell, **multiplicative**, each −10.0 to +10.0 %;
negative means the engine ran rich and the ECU takes fuel away. **VW's
evaluation for low values, for this engine, in its order**: *low at idle
with part load normal — possible oil dilution*, gone after a motorway
drive or an oil change; a leaking injector; fuel pressure too high; N80
permanently open; the air mass meter; the probe's heating or a soiled
probe. *High*: unmetered air, a blocked injector, low pressure.

**What additive and multiplicative mean** (*general*; Bosch's mixture
adaptation as described in its patents and the trade, *Sources*): the
multiplicative cell corrects an error **in proportion to the fuel** —
an air mass meter's gain, the fuel pressure, an injector's flow; the
additive cell corrects a **fixed amount** — an injector's opening delay
per pulse, or a mass per unit of time such as unmetered air or fuel
vapour drawn in. A fixed amount is a large share of the idle's small
fuel and a small share at part load, which is why it is learnt at
idle. **An additive *negative* is therefore fuel the engine gets that
the ECU did not meter, or air it metered that the engine did not get**
(*reasoned*).

**Measured on this car** (the relearns from zero: `vcds-mafswap-002-032.csv`
24/9, `vcds-step8d-drive-014-032-036-2.csv` 10/11,
`vcds-step8k-drive-032-055-014.csv` 11/11, `vcds-step8n-drive-032-036-001.csv`
12/11, `vcds-step8z-cold-001-032-070-2.csv` 17/11; *an ad-hoc script, not
kept*):
- **The resolution is 0.78 % a step** (1/128): −0.8, −1.6, −2.3, −3.1 …
  so a change of one step between readings is nothing.
- **The part-load cell learns first**, to +3.9 to +4.7 within the first
  minutes of part load, **before the idle cell has moved at all** — so
  the part-load cell's positive is its own, not a reflex of the idle
  cell's negative.
- **The idle cell learns only at a warm idle**: its first step on 17/11
  came at a coolant of 81 °C (none during the warm-up's idle below it);
  then a step every 8–16 s while the live regulation stands rich, three
  to four steps in under a minute (8k, 8n).
- **Once learnt, the live regulation is flat**: 001's lambda at warm
  idle −0.3 to −0.7 % in 25 logs, 0 ± 0.5 off idle at every speed band
  to 3,000 rpm. The first minute of a stop is often a little richer
  (−1 to −2.3 %), then it settles.
- **The cell moves both ways within a drive**: −14.8 → −7.0 on 12/11's
  brisk drive, −6.3 → −3.9 → −4.7 at 10/11's stops, −5.5 → −7.0 at
  17/11's stop. **So a reading at the end of a drive is the need of its
  last warm idles.**
- **In the code** (16/12, `ecu/README.md`, *The lambda controller*):
  032.2 reads `C825`, the high byte of the multiplicative word `C824`
  that multiplies the live controller `C802` (033.1) into the fuel at
  `0x29636`; 032.1 reads `C829`, centred — where it is added was not
  traced. The live controller's 0.78 % steps are its own high byte.

---

## The readings

**Before the repairs**: −5.5 (20/8), −4.7 (10/9), old injectors and the
old MAF (S9's rich trim of that MAF is `refuted.md` §D). **The old MAF's
−16.4 / −13.3 %** (`refuted.md` D4, C2) is not this file's swing
(*reasoned*, 28/11, *the owner's question*): **both cells** stood far
negative, the part-load cell as well — a gain error over the whole
map, the meter over-reading — where M1 adds a mass per unit of time
that is a few per cent at most at part load; the new meter took the
part-load cell to +4.7 at once. The idle cell's −16.4 may have held
M1's few points on top; the conclusion on the meter stands. **The first
drive on the new MAF**, from zero (24/9): −2.3 / +3.9, a first drive.

**Every reading since 21/10, end of a drive or cold before one**
(idle / part load, %; the circumstances in `idle-log.md` under the
date; the files `test/fixtures/vcds/vcds-*-032*.csv`):

| date | reading | what came before |
|---|---|---|
| 21/10 | −6.3 / +5.5 | warm idle, settled |
| 24/10 | P0172 stored, cleared before 032 was read (`open.md` S19) | |
| 25/10 | −4.7 / +3.9 midday (from zero the night before); −7.8 / +6.3 evening | |
| 25/10 night | −7.8 → −8.6 / +7.8; **−12.5 for 40 s with the regulator's hose off** (C20) | |
| 27/10 | −6.3 / +8.6 cold; **−3.1 / +6.3 → −6.3 within 9 min** at the evening stop; −8.6 / +8.6 night | the day after the oil change |
| 31/10 | −7.8 / +7.0 | |
| 3/11 | 0 → −6.3 / +3.1 in one drive; −6.3 / +3.9 | the original map, reset |
| 9/11 | −7.8 / +6.3 all day | the hydrogen clean |
| 10/11 | −7.8 / +7.0 → −6.3 / +5.5; from zero −3.9 / +7.0 | both probes new; the relearn drive |
| 11/11 | −7.0 / +7.0 → from zero −5.5 → **−3.9 / +2.3 at the end of a long warm stop**, −3.1 after it | the canister plumbed back |
| 12/11 night | from zero **−5.5 / +2.3** | |
| 12/11 morning | from zero **−14.8 / +2.3** | **one 40-min morning drive** (MFD; how it was driven not recorded) |
| 12/11 | −14.8 → **−7.0 / +8.6** | the brisk drive with five pulls (`49`) |
| 12/11 evening | −7.0 → **−4.7 / +6.3** | 67 min of queues and a 15-min stop (`50`) |
| 14/11 | −8.6 / +7.8 | the new N80 |
| 15/11 | −8.6 → **−9.4 / +5.5** | a gentle drive |
| 15/11 | **−5.5 / +6.3** | 8h: a motorway drive with pulls (`53`), then a 39-min warm stop with the loads |
| 16/11 | from zero −5.5 / +5.5 | one gentle drive (C27) |
| 17/11 | from zero −4.7 (cold log) → −5.5 → −7.0 at the stop → −6.3 / +7.8 | `54`, the new gasket |
| 22/11 | −4.7 / +7.8 | five days on 6t's first can |
| 25/11 night | from zero **−2.3 / +3.9 → −1.6** | **a brisk drive, 30 min of warm idle, the blips** (8aa) |
| 26/11 | −6.3 / +7.8 cold; −3.9 / +4.7 after 32 min and 8 min of idle | after 25/11's three drives; the probes' sockets (C31) |
| 26/11 afternoon | −4.7 / +6.3 → **−5.5 / +7.0** | 53 km with pulls, 29 + 11 min of warm idle (`55`) |
| 1/12 night | −5.5 / +4.7 cold → **−4.7 / +7.0** warm, the same before the clear; after the owner's clear **0.0 / −0.8**, then **−4.7 / +5.5** at the end | **the new rear probe** (8e, the battery left in, so the cold reading the old probe's): 34 km with pulls and 27 min of warm idle (`56`); 8ah's minutes with the meter off, then the clear; the end after about 15 min of brisk driving home with two 4-min stops. 055 −1.21 → −1.33 → −1.43, −1.39 after the clear (not reset), −1.24 at the end |
| 1/12 evening | −4.7 / +5.5 cold → **−5.5 / +6.3** | the day's second cold start (`57`, about 18 h after `56`'s; −3.5 °C the day's mean), a 25-min town drive, oil 90 °C for the last 7 min, 2.5 min of warm idle; 8f's second drive since the clear. 055 −1.24 → −1.29 |
| 1/12 night | −6.3 / +6.3 cold → **−6.3 / +7.0** | the day's third cold start (`58`, after about 2 h parked, −3 °C), a short drive with five pulls, **43 min of warm idle at oil 97–99 °C**, read about 1½ min into the drive home; 8f's third drive since the clear. 055 −1.32 → −1.23 |
| 2/12 | −6.3 / +7.8 cold → **−4.7 / +7.0** | **8ae, the meter's plug renewed** the night before (nothing reset; `60`): a cold drive, fourteen pulls in 3rd–5th, **25 min of warm idle at oil 94–100 °C**, a drive with a 1½-min key-off at a petrol station, 4.5 min of idle at the house, read there. 055 −1.19 → −1.38 |
| 2/12 morning | **−5.5 / +7.8** (at the end only) | 8ae's second drive (`61`): one cold start, a town drive, three pulls, **short warm stops only** (1–1½ min, oil 90–94 °C), read while driving home (1,400 rpm) at "konec". 055 −1.32 |
| 2/12 late morning | −6.3 / +7.8 warm start → **−3.9 / +7.0** | 8ae's third drive (`62`), about 40 min after `61`'s end, the engine still warm (oil 58 °C): a town drive, **eight pulls**, two sweeps in neutral to about 3,500 rpm, **an 11-min warm stop at oil 102–105 °C**, read as he drove off. 055 −1.31 → −1.05 |
| 2/12 evening | **−5.5 / +7.8** (read at home that night, the ignition on, the engine off) | the drive home from work on the MFD, no capture: a cold start after the day parked (*reasoned*), about a minute of warm idle on the way, **12–13 min of warm idle at the end** at oil 99 °C (`idle-log.md`, *2 December 2026 evening*). Photographed 23:44 (the album). 055 −1.09; the fault memory empty (*owner*) |
| 4/12 evening | **−5.5 / +8.6** (ignition on, engine off, photographed 20:56; then **reset**: the battery out) | the drives of 3/12 (*not reported*); then **the earth point C in the engine bay renewed** (`idle-log.md`, 4/12; M2, M3), its two crimps corroded through; 098 run after it. 055 −1.35 before the reset |
| 5/12 just after midnight | from zero **−3.1 / +2.3** (warm idle, at the end) | "plan C", the first drive after the earth point C: a cold start in the frost, a gentle drive round the house, a warm stop in the everyday state with two restarts and full pulls in 2nd, **about 30 min of warm idle at oil 93–100 °C** in all. 055 −1.18 |
| 6/12 evening | **−3.1 / +2.3 → −2.3 / +1.6** (the ignition on, the engine off, photographed 20:58) | the second drive after the earth point C: **one cold start after about 44 h parked in the frost, about ten minutes round the house** (*owner*), no capture, the MFD not photographed, so the warm idle's minutes not known. 055 −1.19 |
| 7/12 morning | **−2.3 / +1.6 → −4.7 / +3.9** (at the garage, the engine running at 780 rpm, photographed 09:02) | the third drive after the earth point C, **to the garage**: a cold start (*reasoned*: the morning), town traffic and a rough surface, **two full pulls in 3rd to about 6,000 rpm and two in 2nd, no long motorway pulls** (*owner*), **4.4 min of warm idle** (the display), oil 95–96 °C at the end; no capture. 055 −1.33 |
| 8/12 afternoon | **−1.6 / +1.6** (cold, before the start, 16:05) **→ −0.8 / +4.7** (warm, the engine running at the end of the stop, 17:30) **→ −1.6 / +6.3** (home, 17:47) | **Step 1's captured drive** (`63`–`64`), the first after the garage (the belt, the pump, the ribbed belt, **a new alternator**): the cold reading already nearer zero than 7/12's −4.7 / +3.9, 055 −0.83 against −1.33 — *reasoned*: the battery off for the alternator, so a reset, and some minutes learnt at the garage (not reported); then 18 full pulls and a motorway stretch, **a 25-minute warm stop**, blips, **13 minutes of idle under the charging's loads** (every consumer, the A/C included) before the second reading; the drive home with a pull and a 4-minute stop before the third. 055 −1.20, −1.30 |
| 8/12 late evening | **−1.6 / +6.3** (before the start, 23:02, oil 30 °C) **→ −2.3 / +4.7** (about a minute into the drive home, 00:01) | **`first1`** (`65`), the first of the three captured drives with nothing changed, about five hours after `63`–`64`: a start at oil 30 °C, a minute's cold idle, 17 full pulls and a motorway stretch, **a 28.7-minute warm stop at oil 97–102 °C** (about 43 minutes of oil above 90 °C in all), the tank about 15 l. 055 −1.30 → −1.28 |
| 10/12 night | **0.0 / 0.0** (cold, before the start, 02:37, ignition on, engine off: the reset) **→ −3.1 / +7.0** (warm, at the end, the engine at 800 rpm, 04:09) | **Step 2's captured drive** (`step2`, `66`): the earth point by the ECU renewed that night, **the ECU unplugged, so 032 and 055 from zero**; a cold start (oil 21 °C), oil 90 °C 16 minutes after it, **20 full-throttle pulls** and a motorway stretch, **a 26.5-minute warm stop** at oil 98–102 °C, a restart, a calm drive, a six-minute stop, a drive with pulls (about 34 minutes of warm idle in all); the tank about 11 l; the meter low for the first nine pulls, high from the tenth (03:15) and at the last five. 055 0.00 → −0.80 learnt, the regulator −0.43 |
| 10/12 afternoon | **−3.1 / +7.0 → −6.3 / +8.6** (the ignition on, the engine off, 15:58, after the morning's drives) **→ −5.5 / +9.4** (warm, the engine running at 810–910 rpm, at the end, 17:09) | **the four drives after `step2`** on the MFD, read together (*owner*: to the doctor, to the kindergarten, towards work with 9.6 min of warm idle, on to work with 2.4; `display.csv`), the car parked through the day; then **the drive home**, VCDS 014 003 020 only, no capture (16:00–17:08): a cold start after the day parked (*reasoned*), **thirteen full-throttle pulls, every one in the meter's high state** (003), **a 13-minute warm stop** (16:41–16:54) and a short idle at the end. **The part-load cell +9.4, the highest since 21/10.** 055 −1.33 → −1.20 |
| 12/12 night | **−3.9 / +7.0** (before `ecu2`, about 00:0x, the ignition on; after the two short drives of 11/12 on the MFD) → 0.0 / 0.0 (the original written back: the reset) → **−1.6 / +4.7** (warm, at the start of the drive home, 1,660 rpm, 02:49) **→ −2.3 / +4.7** (the garage, a warm idle, 03:11) | **`ecu2`: the original written back, then Stage Z at 4 steps** (the idle's spark 3° later; `67`–`68`): a cold drive to oil 90 °C, four pulls, **a 26.5-minute warm stop** at oil 94–98 °C, the drive home; then ten minutes off and a warm idle in the garage with three blips. The idle's air 2–4 % up with Stage Z, the fuel with it at λ = 1. 055 −1.04 before; −0.76 / −0.28 at 02:49; **−0.65 → −0.98 learnt** on `68` |
| 13/12 afternoon | **−2.3 / +4.7** (warm, the engine at 790 rpm, at the end of the warm stop, 15:07) | **`ecu2b`, Stage Z's second captured drive** (`69`), the car not driven since `68`: a cold start (oil 80 °C 14 minutes in), ten full-throttle pulls, **a 27.5-minute warm stop** at oil 97–99 °C, a swell of 3 in its first ten minutes; the tank about 47 l; the A/C switched on while driving but never on the bus. 055 −0.01 / −1.06 g/s; no reading before the start |
| 13/12 evening | **−1.6 / +5.5** (Stage Z 4's, before `ecu3`'s write, 21:41, the ignition on) → reset (*reasoned*: every flash resets it) **→ −3.1 / +4.7** (warm, at the stop, the owner blipping, 23:10–23:15) | **`ecu3`** (`70`): the idle's spark 8 steps later in the idle rows only, which **left the warm idle on the original's spark and air** (2.8°, 3.07 g/s); a cold start, 17 pulls, a 20-minute warm stop broken by blips; the meter low. 055 −1.04 before; −1.29 learnt with the blips |
| 13–14/12 night | **0.0 / 0.0** (after the write, 23:53) **→ −1.6 / +4.7** (warm, at the end of a 31-minute stop, 00:33); reset **→ −3.9 / +4.7** (01:59, at the stop); reset **→ −0.8 / +4.7** (03:46, the engine at 800–810 rpm, after the capture) | **the spark series in every row**, each flash a reset: **8 later** (`71`, the air +12 %, 1.26 l/h), **8 earlier** (`72`, the air −10 %, 0.99 l/h), **10 later** (`73`, +16 %, 1.31 l/h), λ = 1 held at each (the lambda controller's mean −0.44, −0.35, −0.31 %); warm starts, warm stops of 31 + 17, 29.6 and 33 minutes. 055 −0.11 / −0.60, −0.02 / −1.44, +0.22..+0.30 / −0.71 g/s |
| 14/12 midday | reset (`ecu7`'s write, no reading before it, *the owner*) **→ −1.6 / +6.3** (warm, 13:32:45, read while driving off at 2,130 rpm) | **`ecu7`, `steep.bin`** (`74`): the idle's base spark tilted about the idle at the original's level, the air and fuel the original's (3.16 g/s, 1.13 l/h), λ = 1 held (the lambda controller's mean −0.26 %); a cold start (22 °C), four pulls, **a 28.5-minute warm stop**, the A/C's two minutes at its end; the meter high. 055 −0.76 / −0.86 g/s |
| 14/12 evening | reset (`ecu8`'s write) **→ +0.8 / +3.9** (warm, 18:07, at the stop, 055 relearnt) **→ +0.8 / +5.5** (18:43, the end of the warm stop, 860–870 rpm) — **the first positive idle cell** | **`ecu8`, `idle860-z10.bin`** (`75`): `stagez-10.bin`'s spark, the warm idle at 860 rpm, the air 4.02 g/s and the fuel 1.50 l/h (a seventh over `73`), λ = 1 held (the lambda controller's mean −0.42 %); a part-warm start (42 °C), **about an hour of stop-and-go queue**, a restart, eight pulls, **a 31-minute warm stop**, the A/C's two minutes at its end; the meter low; the oil 104 °C at the stop. 055 −0.09 / −0.58 g/s at the stop, 0.00 / −0.35 at the end |
| 15/12 night | reset (`fuel3`'s write) **→ −1.6 / +5.5** (02:19 and 02:23, at the stop) **→ −4.7 / +5.5** (02:47, the end of the warm stop, 810 rpm) | **`fuel3`, `fuel3.bin`** (`76`): the original with the per-cylinder fuel factor on 3 alone (+15.6 % at 800–1,000 rpm), the factors' sum 532 against the original's 516 — about 3 % more fuel at idle for the loop to take back; a cold start, eight pulls, a 31-minute warm stop; the meter low; 033 −0.38 % at the stop. 055 −0.08 / −1.18 g/s at the end |
| 15/12 night | reset (`fuel13`'s write) **→ −7.0 / +7.0** (04:01–04:05, the stop's start) **→ −5.5 / +7.0** (04:29, its end, 780–790 rpm) | **`fuel13`, `fuel13.bin`** (`77`): the factor on 1 and 3 at 138, the sum 532; warm from the write session, no motorway, pulls, a 30-minute warm stop; the meter high; 033 −0.67 %. 055 −0.04 / −1.02 g/s |
| 15/12 early morning | reset (`fuel34`'s write) **→ −3.9 / +4.7** (05:53, on the way home, after the capture, 810–820 rpm) | **`fuel34`, `fuel34.bin`** (`78`): the factor on 3 and 4 at 138, the sum 532; pulls, a 26-minute warm stop; the meter high; 033 −0.36 %. 055 −0.58 to −0.68 / −0.26 g/s, fresh after the clearing |
| 15/12 midday | reset (`fuel134`'s write) **→ −7.0 / +7.0** (12:32:45, the engine idling after the cut of 4, 770–790 rpm) | **`fuel134`, `fuel134.bin`** (`79`): the factor on 1, 3 and 4 at 138, **the sum 542 — about 5 % more fuel at idle** than the original's 516; a cold start (oil 30 °C), a 4½-minute cold idle, much queue, few pulls, **a 29-minute warm stop**, then injector 4 cut for about 40 s; the meter high; 033 −0.35 %, the front probe's mean 0.467 V (the highest of 14). 055 0.03–0.06 / −1.17 g/s |
| 15/12 evening | reset (`fuel134b`'s write) **→ −4.7 / +7.0** (18:18:23, the engine idling after the cut of 4, 780–790 rpm) | **`fuel134b`, `fuel134b.bin`** (`80`): the factor on 1, 3 and 4 at 134, **the sum 530 — about 2.7 % more fuel at idle** than the original's; a part-warm start (42 °C), an hour of queue with a restart, six pulls, **a 26-minute warm stop**, then injector 4 cut for about 54 s; the meter high; 033 −0.44 %, its swing 2.02 % sd (the fourth highest of 37), the front probe's mean 0.441 V. 055 0.00 / −1.04 g/s |
| 15/12 night | reset (`fuel134-adv8`'s write) **→ −4.7 / +3.9** (23:42:04, the engine idling after the cut of 4) | **`fuel134-adv8`, `fuel134-adv8.bin`** (`81`): `fuel134`'s factor (1, 3 and 4 at 138, the sum 542) with the idle's spark 8 steps earlier; a cold start (coolant 37 °C), sixteen pulls by the bus' count, **the meter low** (b7 160), **a 26-minute warm stop**, then injector 4 cut for about 47 s; 033 −0.10 %, its plain sd 2.22 % (detrended 1.16), the front probe's mean 0.406 V. 055 −0.70 / −0.56 g/s |
| 16/12 | reset (the owner's clear of the fault memory after `81`, 15/12 night) **→ −8.6 / +7.0** (about 10:57:40, the engine idling after `loop1`'s stop) | **`fuel134-adv8.bin`, nothing changed**: the morning's drives from cold with queues, **about 49 minutes of idle in the drive** (DrvIdleMin 48.6), the last 27 a warm stop with VCDS 006 003, oil 100–103 °C; refuelled (*owner*). 055 −0.10 / −1.51 g/s learnt |
| 16/12 midday → evening | reset (the owner's clear of the fault memory on arriving, after `loop1`'s reading; reported in the afternoon) **→ 0.0 / 0.0** (16:30:08, before `alt1`'s start, the engine off: the reset read) **→ −7.0 / +8.6** (18:18:10, driving home after the stop and the cut of 4, 2,550 rpm) | **`alt1`, `fuel134-adv8.bin`, nothing changed** (`82`): a part-warm start (coolant 34.5 °C), queues and town, fifteen pulls by the bus' count, **the meter high** (b7 182, at the cap's edge), **a 57-minute warm stop** (oil 101 °C, the intake air to 67 °C), then injector 4 cut for about 48 s; no 033; the tank full. 055 −1.53 g/s learnt before the start (kept through the clear), −0.76 / −1.32 g/s at the end. **006.4 −34.4 % before the start and −22.7 % at the end** — the altitude factor moved 12 points through the drive and the idle cell learnt its usual figure beside it |
| 16/12 night | **0.0 / 0.0** (21:03, before `alt2`'s start, the engine off; the owner's clear after `alt1`) **→ −4.7 / +7.0** (21:27, at the end of `alt2`, 2,160–2,360 rpm) **→ −7.0 / +7.0** (23:03, before `alt3`'s start, the engine off) **→ −7.8 / +7.0** (23:34:51, driving, 2,550 rpm) | **`alt2` and `alt3`, `fuel134-adv8.bin`, nothing changed** (`83`, `84`): there and back, about half an hour each, no warm stop and no cut; `alt3` opened with a 10-minute standing idle on part-warm oil (to 69 °C, coolant 92 °C); seven pulls by the bus' count in each, **the meter high** (b7 186). 055's learnt air −1.26 g/s through `alt2`, −1.26 → −1.49 g/s through `alt3`. **006.4 −23.4 → −26.6 % (`alt2`), −26.6 → −18.8 % (`alt3`)**. The cell's step from −4.7 to −7.0 lies between `alt2`'s last reading and `alt3`'s first; no sample between them dates it (A010.5) |
| 17/12 night | reset (the write of `fuel134-adv8-swing6-throttle.bin`, 16/12 before midnight) **0.0 / 0.0** (00:07, before the start) **→ −4.7 / +3.9** (01:13:30, the warm idle after the stop and the cut of 4, intake air 51 °C) **→ −5.5 / +3.9** (01:56:43, driving, at "konec") | **`image`, `fuel134-adv8-swing6-throttle.bin`** (`85`): the lambda gains at 6 / 20 and the throttle model fitted to the body; the pulls (the meter high on all, b7 192), a 47-minute warm stop, the cut of 4, a last stop with every load on for five minutes. 055's learnt air −1.14 g/s at the stop's end, −0.88 at the end. **006.4 −10.2 → −1.6 %**. **The part-load cell at +3.9 where `alt1`–`alt3` ended at +7.0 to +8.6**: before the fit the load stood on the ECU's cap at 35–50° of throttle with the loop closed (37 % of such samples on `alt2`, the controller adding 1.9 % there) and the cell learnt the controller's make-up; on `85` no such sample stands on the cap and the controller's mean is within ±1.2 % in every band of throttle (`ecu/README.md`, *Full throttle on the fitted model*). `81`'s +3.9 was a reset's first drive with few capped samples (9 %) |

## What the data say

**O1 — always negative.** Every end-of-drive reading since 21/10 (39
to 8/12), −0.8 to −14.8, median −6.3 (to 7/12); on two MAFs, two sets
of injectors and of probes, both maps, three fuels, two alternators,
before and after every repair (*Settled*); the five since the garage's
probable reset −0.8 to −2.3.

**O2 — it swings by day, by up to thirteen points.** −14.8 and −5.5 on
the same day from zero (12/11); −1.6 one night and −6.3 the next
morning (25–26/11). Since the live regulation sits within a point of
zero once the cell has learnt (*How it learns*), the swing is in what
the engine needs, not in the learning (*measured*; 25/11: the cell
−2.3 and the live −0.4 over 28 minutes, so the need that night was
about −2.7).

**O3 — hot running takes it towards zero, cold short gentle driving
away from it.** For: 25/11 (−1.6 after the longest warm idle and a
brisk drive), 11/11 (−5.5 → −3.9 at the long warm stop), 12/11 (−14.8 →
−7.0 on the brisk drive; −7.0 → −4.7 over the long queue drive), 15/11
(−9.4 → −5.5, a motorway drive and a 39-minute warm stop); 12/11
morning (−14.8 from zero after one morning drive, how it was driven
not recorded), 15/11 (−8.6 → −9.4, gentle). Against or
neither: 26/11 afternoon (−4.7 → −5.5 after 53 km with pulls and 40
minutes of warm idle); 27/10 (−3.1 → −6.3 within nine minutes of a
stop). **Since 28/11** (*The readings*): for — `60` −4.7 after 25
minutes of hot idle, `61` −5.5 after short stops only, `62` −3.9 after
the hottest oil, 2/12 evening −5.5 after 12–13 minutes, in that order;
`57` −5.5 after 2.5 minutes; against — `58` −6.3 → −6.3 over 43
minutes of hot idle on the day of three frosty cold starts, `first1`
−1.6 → −2.3 over 28.7 minutes after the garage's reset. *Reasoned*: a
pattern in about a dozen drives, not measured against a logged history
of each day's driving — which the MFD drives lack.

**O4 — the split.** The part-load cell is positive on every reading
(+2.3 to +8.6) and learns first. Across the readings the two go weakly
together, the idle more negative where part load is more positive
(r −0.45 without 12/11's −14.8, −0.08 with it). VW's *low at idle with
part load normal* is this engine's case with the part-load cell on the
high side of normal.

**O5 — the stop's first minute is richer** (−1 to −2.3 % live, then
−0.3 to −0.7): something extra at the start of a warm stop that fades
in a minute or two (*measured*, 25 logs; small).

**O6 — P0172 once** (24/10, `open.md` S19), never since; the idle cell
reached −14.8 on 12/11 with no code (VW's −10 is the specification, not
the code's threshold, which is not known).

**O7 — the tank's level: not shown** (28/11, *the owner's question*;
0x320 b2 in every capture with a 032 reading, start and end medians,
*an ad-hoc script, not kept*; the gauge reads low, 51 is a full tank).
Eleven end-of-drive readings with a capture: **r −0.61**, the fuller
tank the more negative, about half a point per ten indicated litres —
the two readings straight after a fill the most negative of the
ordinary ones (14/11 −8.6 at 51, 15/11 −9.4 at 51), the three on the
lowest tank (11–13) at −4.7 to −7.0. **But**: with 12/11 morning's
−14.8 on a tank of about 20 (between `47`'s 34 and `49`'s 20) r falls
to −0.08; the full-tank readings are confounded with the drive (15/11's
−9.4 a gentle drive, and on the same full tank −5.5 after the motorway
and a 39-minute stop the same afternoon); 25/11's −1.6 has no capture
and no tank level. *Reasoned*: the tank could reach the idle only
through its vapour — the canister and N80, settled for the learning by
070's valve shut on 17/11 (C30; one session, on a tank of 40 → 33). Not
a column in the table below until it is shown; T2 writes the tank's
level beside each reading, which shows it or not.

**O8 — the drive's misfires: no link shown** (28/11, *the owner's
question*: could the causation run the other way — the bad idle's
unburnt fuel reaching the oil and making M1, so that mending the idle
brings the cell to zero?). Thirteen captures with a 032 reading after
them (`40`, `42`–`44`, `46`, `47`, `49`–`55`), each read whole with
`idledips.misfires()` (the firmware's misfire estimate, 97–344 events a
drive), its settled idle (12–54 min) and the minutes of oil above
90 °C and below 60 °C (*an ad-hoc script, not kept*). **The cell at the
end against the drive's misfires r −0.15, against misfires per minute
of idle +0.16, against the minutes of idle −0.24**, against the share
of the drive with the oil above 90 °C +0.22; on the nine drives that
started from a learnt cell, the change over the drive (with its pull
back from the start taken out, r −0.88 with the start alone) against
the misfires −0.21, against the minutes of oil below 60 °C −0.26,
against the share above 90 °C +0.31. **Widened with VCDS 014** (28/11,
*the owner's request*; 014 counts differently from the estimate, so
read beside it, not pooled): **22 sessions** with 014 logged and 032
read after it (every `test/fixtures/vcds/` step from 6b to 8ad, 6d left
out for its reset at the end), the misfires the counter's rises
divided by 12 (`tools/misfshare.py`'s weight), windows of an injector
cut (a peak of ten misfires or more) left out, 0–241 a session over
4–88 minutes of logged idle: **the cell at the end against the
misfires r +0.07, against misfires per minute of idle +0.10, against
the minutes of idle −0.02**; the sessions with the fewest misfires per
minute and those with the most both a median of −6.3. On the eight
that started from a learnt cell, the change (its pull back from the
start, r −0.86, taken out) goes with more misfires *towards* zero
(+0.58) — the opposite of what the reversed causation predicts, on
eight. **Nothing there**: every figure small, in both sets. **And the size argues against it**
(*reasoned*): a misfire at idle wastes one charge of about 8 mg of fuel
(0.22 g/s over some 27 injections a second at 800 rpm), so 350 of them
are under 3 g a drive, nearly all of it out of the exhaust and only
the blow-by's share — a few per cent — past the rings, **a fraction of
a gram against the 35–100 g M1 needs**; the fuel in the oil is the cold
start's and the warm-up's, on cold walls and an enriched mixture. A
misfire's own effect on the probe is the other way: its unburnt oxygen
reads lean and would push the cell positive. **So mending the idle
should not bring the cell to zero through the oil**; through M4 (the
probe and 3's imbalance) it could take a point or two.

**O9 — the meter's own reading at a warm idle, before and after every
time it or its plug was touched** (28/11, *the owner's question*; VCDS
003 field 2, or 002 field 4, at 700–900 rpm, warm — coolant at 85 °C
or more where 001 was logged, otherwise the last 60 % of the log —
the median of each log; the display steps by about 0.07 g/s; *an
ad-hoc script, not kept*):

| when | the touch | before (g/s) | after (g/s) |
|---|---|---|---|
| 7/2026 | the plug cleaned (`idle-log.md`, *Before September*) | — | — |
| 24/9 | **the meter renewed** | 3.68 (11/8), 4.51 (24/9 morning) | 3.12–3.26 (24/9), 3.19–3.33 (25/9) |
| 1–2/10 | the throttle and breather job, the battery off | 3.19–3.33 | 3.19–3.26 (3–4/10) |
| 4/10 | **the wiggle test** (the plug and loom moved at idle) | — | nothing: 3.06–3.54 against 2.92–4.03 unmoved (`idle-log.md`, 4/10) |
| 9/10 | the meter-to-hose clamp; the smoke test | 3.19–3.26 (4/10) | 3.12–3.26 |
| 12/10 | the airbox's crack sealed, a new filter | 3.12–3.26 (10/10) | 3.26–3.33 (15/10), 3.19 (18/10) |
| 9/11 | the hydrogen clean's hose into the intake behind the meter | 3.33–3.54 | 3.26 |
| **15–16/11** | **8y: the plug off, the lock's pieces out; the ECU unplugged and its earth cleaned** | **3.19–3.47 on 3/11 to 15/11** (3.26 at 14/11's and 15/11's stops) | **3.06 on all three since** (17/11, 24–25/11, 26/11) |
| 24/11 | the earth's crimps brushed, the ECU unplugged an hour | 3.06 | 3.06 |
| **2/12** | **8ae: the plug renewed, five new terminals and leads** | 3.06 (17/11–1/12, four logs) | **3.07 (the median 3.06), 3.02 without the radiator fan and 3.10 with it** (`60`'s 25-min stop); **3.19 (`61`) and 3.16–3.26 (`62`) the same day** |
| 4/12 | the earth point C in the engine bay renewed, the battery out (the meter's earth if it runs here) | 3.19–3.26 (`61`, `62`) | **3.19–3.26** (5/12, "plan C", three logs; 3.19 over the 13.6-minute stop) |

**Only 8y is followed by a step**: about −0.13 to −0.2 g/s, 4–6 % of
the idle's air, on every log from it to `60` — *gone from `61` on (2/12
morning; 5/12 the same): the meter's idle reading back at 3.16–3.26,
the level of before 8y; whether the renewed plug or the days did it,
one day's logs cannot say* — and on no log before it but one
(12/11's long hot stop at the end of the queue drive, 3.06). **What it
would mean** (*reasoned*): the idle speed is held by the throttle, not
by the meter, so the engine takes the same air either way; a meter that
reads 4–6 % less for the same air makes the ECU inject 4–6 % less, and
032's idle cell should move the same way by about as much — **its
median moved from −6.3 (3/11–15/11, thirteen end-of-drive readings) to
−5.5 (16/11–26/11, seven)**, under a point of the four to six — inside
O2's swing, so the cell neither shows nor refutes it. 055 did not move (−1.0 to −1.4 before and after), as it should
not. **Against reading it as the plug's**: three logs; the stops after
8y were long and hot, and a long hot stop reads low on its own (12/11);
8z's gasket came the next night (a leak sealed would raise the reading,
not lower it). It is M2's first trace in the meter's own figure. **8ae read it
directly** (2/12, `60`): 003 at the warm stop as the four logs since 8y
— no step; its spread too (sd 0.11 g/s, `55`'s 0.12, `54`'s 0.08; the
longest unchanged value 15 s, `54`'s and `55`'s 17–18), so the owner's
"wavers less" is not in the log. **At full throttle**, where no row
above looks, the meter read about a fifth less a stroke than up to
17/11, in two steps (8aa's drive of 24–25/11 and `60`), while the fuel
at full throttle did not move — **and back at 508–525 mg a stroke on
the next drive** (`61`, 2/12 morning), so it was that night's, not the
meter's (`open.md` H23, *8ae read*).

**Read again over the meter's two states, 9/12** (`open.md` H23, *The
idle in the two states*; `changecheck.py`'s figures of the drives on
the original map): **this table's two levels are the drives' state, not
the touches** — 3.05–3.10 g/s at a warm idle on all six drives with 003
that read low at full throttle, 3.16–3.38 on the five that read high,
switching within a day as the full-throttle state does — **while the
fuel off the counter at idle is the same, 11.4 µl a stroke** (1.09 l/h
at 797 rpm in both; `43` alone 10.4), the loop's mean (001) the same,
and the idle cell before the garage too (−4.7 to −7.0 low, −3.9 to
−8.6 high). So *what it would mean* above — the ECU injecting 4–6 %
less and the cell learning it — does not happen (*measured*): the
lower idle reading does not reach the injected fuel, and the cell has
nothing of it to learn. Where the idle's fuel is reckoned from, if not
that reading alone, is not known here (*reasoned*).

---


**O10 — the common part is calmer when the idle cell is more negative**
(1/12, *the owner's question*: is the mixture reckoned wrong in general,
and is that the common part? `changecheck.py`'s `common` against
`a032_idle_after`, `captures.csv`): **r +0.72 on 16 captures** (`24`–`56`),
**+0.65 on the 12 without fresh adaptations**, about 0.07 rpm rms of the
common part per point of the cell — 2.6–2.8 at −7.8 to −9.4, 3.0–3.2 at
−2.3 to −5.5. No circumstance in the file carries it (the oil at the
stop r +0.31 and +0.22, the stop's length, the high revs before it, the
tank, b7, the injection, 055: all under 0.4 with one or the other).
**So it is the other way round to "the mixture reckoned wrong makes it
rough"**: the more fuel the ECU takes away at idle, the calmer the
idle. *Reasoned*, not tested: if the cell is M1's fuel from the oil, the
breather brings that share of the idle's fuel already as vapour, mixed
with the air — a gaseous fuel burns more evenly from stroke to stroke
than one laid as a film in the port, as the provider's gas calmed the
common part on 9/11 (`open.md` S1); if it is an offset on the meter (M2)
or the supply (M3), nothing in the mechanism would calm the idle. One
correlation over 16 drives, not a cause; read again at every capture.
**The owner's reading, 6/12**: the earth, the meter's plug or the
probes' sockets made the engine run richer, the richness covered a poor
burn, and the repairs brought the idle nearer the right mixture, which
the engine (the belt, he hopes) lights less well — the cell nearer zero
and the idle rougher since 8ae. **Not excluded** (*the owner*, 6/12:
without an independent measurement of the real lambda it is all
reasoning, and the loop is not proven to reach λ 1 every time). What
argues against it is *reasoned* and unmeasured: at a warm idle the loop
aims the mean at the narrow-band probe's switching point, so a cell
nearer zero should not by itself mean a leaner burn — but the probe
sees the four cylinders mixed, so 3 can be lean while the mean is
right, the loop swings about ±1.5 % about it (a period of 1.2–1.5 s; ±2–3 % only at its extremes — written ±2–3 % until 15/12, `open.md` S1, *The swing measured*), and where the switching point
lies against true λ 1 is nowhere measured here; and in the cold open
loop the learnt cell should be applied as learnt, so a reset cell would
make a cold idle richer, not leaner — unverified on this ECU. For it:
the idle sits near its lean limit, 3 nearest (8ah), the weak strokes
fall in the loop's lean half, and O10's sign is his. **What would
measure it**: a four-gas analyser's CO, HC and O₂ at a warm and a cold
idle (any garage with an emissions bench), or a wideband probe in a
spare boss — **declined** (*the owner*, 6/12). The captured drive
after the belt (8/12, `63`): the cell −0.8 on a probable reset, the
common part 2.96 rpm rms (mid-range) — nothing for O10's sign either
way.
**Re-read 15/12 midday on everything since** (*the owner's question*,
after `79`: its cell −7.0 and its idle the calmest on record): over
**38 captures** with the cell read at the end (`19`–`79`) the sign
holds but **weakly — r +0.36 with the common part, +0.39 with the
grade, +0.48 with the grade over minutes 2–10** (the 16 captures of
1/12 read +0.72); since `58` (21 captures) +0.32 to +0.46. Taking the
fuel images' extra fuel out of their cells (`76`–`78` +3.1, `79` +5.0
points) changes none of it by more than 0.15. **Within the fuel
series the cell does not order the idle**: `76` −4.7 graded 88, `77`
−5.5 graded 83, `78` −3.9 graded 61, `79` −7.0 graded 43 — `79`'s
calm comes with 1 and 4 fed together and 3 fed (`open.md` S1), and
its cell without the image's 5 % is about −2, where O10's line puts a
rougher idle than `79`'s. **So O10 is a weak correlation, not a lever:
how the fuel is shared between the cylinders moved the idle where the
cell's own figure did not** (*reasoned*: an idle near its lean limit
on one or two cylinders, H13 and H1, reads both a more negative cell
and a rougher idle only through what each drive does to both, the
oil's fuel (M1) for one). The owner's reading of 6/12 is no more and
no less excluded than before.
**And a wrong reckoning cannot reach the idle's mean mixture** while the
loop is closed (*general*, the switching probe): the front probe swings
fully, 0.06–0.73 V, about λ 1, a narrow-band probe's step lying within
about a per cent of λ; an offset of tens of millivolts on its wires
moves the regulated λ by a fraction of that, and the controller's own
swing at idle is 1.3–2.6 % sd (033) with nothing in it ahead of a weak
stroke (`open.md` S1, *Around a weak stroke*). Only a probe reading far
off true could, and it would not switch. **The direct test — the front probe
unplugged for two minutes at a captured warm stop, the loop open — was
declined** (*the owner*, 1/12: nobody under the car with the engine
running). **The swing about the mean does matter** (1/12, `open.md` S1,
*The lambda controller's swing and the weak strokes*): the weak
strokes fall twice as often in the loop's lean half as in its rich
half — the idle sits close to its lean limit, though its mean is held.

## The causes, ranked

✔ fits, ~ fits weakly, ✘ does not fit, — says nothing.

| | O1 always | O2 the swing | O3 hot → 0 | O4 the split | O5 first minute | O6 P0172 once |
|---|---|---|---|---|---|---|
| **M1** fuel from the oil | ✔ | ✔ | ✔ | ~ | ~ | ✔ |
| **M2** the meter's signal, varying | ✔ | ~ | — | ✔ | — | ~ |
| **M3** the supply (H22) | ✔ | ✘ | ✘ | ~ | — | — |
| **M4** the probe and 3's imbalance (H11) | ✔ | ✘ | — | — | — | — |
| **M5** pressure, a leaking injector, the return (H7) | ✔ | ✘ | ~ | ✘ | — | ✔ |
| **M6** the meter's own curve | ✔ | ✘ | — | ✔ | — | — |

### M1. Fuel from the oil, drawn in through the crankcase ventilation

**The claim** (*general*: VW's evaluation for this engine names it
first; GM's bulletins on 2.0 l engines tie P0172 to short trips letting
fuel collect in the crankcase; a Kia case cured by restricting the PCV
hose, *Sources*): every cold start and warm-up washes some fuel past the
rings into the oil; once the oil is hot it boils off and leaves with the
crankcase gas through the breather into the intake — **fuel the ECU did
not meter, a mass per unit of time: an additive error, largest against
the idle's small fuel**. Short cold trips fill the oil, a long hot drive
empties it.

**For:**
- O2 and O3, the swing and its direction — the only cause here that
  predicts either (*reasoned*).
- **The size is in reach** (*reasoned*, this engine's figures where
  known): the warm idle burns about 0.22 g/s of fuel (3.2 g/s of air,
  002 on 24/9), about 0.8 kg an hour, so −7 % is some 55 g an hour; the
  sump holds about 3.5 kg of oil, and 1–3 % of fuel in it is 35–100 g,
  enough for an hour of that. At part load the same grams an hour are a
  few per cent at most of five to ten times the fuel.
- November: cold mornings, the drives often short (*owner*, the
  idle-log's dates), the coolant 2 °C at the start on 27/11.
- O5: the first minute of a stop richest fits gas that the drive's load
  carried and that the idle's lower flow has not yet thinned
  (*reasoned*, weak).
- O6: one P0172 in a window that held a stand of hours and short drives
  (`open.md` S19).
- **Not fed by the idle's misfires** (O8): the fuel in the oil is the
  cold start's; the misfires bring a fraction of a gram a drive, and
  the cell does not follow them.

**Against, and what is not known:**
- **C21** (`refuted.md`): after the oil change of 26/10 the cell was
  back at −8.6 the next evening. **It refutes old, accumulated dilution,
  not this form**: fresh oil takes up its day's fuel within the first
  cold starts, and the light ends that make the vapour are refilled
  every morning and boiled off every hot drive, so a steady state comes
  back within a day (*reasoned*). C21's entry says so since 28/11.
- **The dipstick has not risen** (`open.md`, *Routine*, the oil level; 26/11 about 1 mm under
  the top mark): 35–100 g of fuel is a millimetre or two on it at most,
  inside its reading (*reasoned*).
- **The path at idle is not known** for this car: the breather hose
  (`06A 103 493 N`, new 12/10) runs from the breather to the intake hose
  behind the meter (`refuted.md` A15), where the pressure at idle is
  near the air's; the gas leaves the crankcase pushed by blow-by and
  the boiling, not drawn — whether there is also a path to the intake
  manifold is not in this repository.
- Against O3 once: 26/11 afternoon, −5.5 after a long hot drive.
- O4: M1 makes the idle cell, not the part-load cell's positive.

**Where the fuel comes from, and whether it is a fault** (28/11, *the
owner's question*; *general*): a cold engine is run rich, and the fuel
that condenses on the cold port and cylinder walls is scraped by the
rings into the sump, with the unburnt part of the warm-up's blow-by —
the more cold starts, the shorter the drives and the colder the
weather, the more. The crankcase ventilation exists to carry it out
again once the oil is hot, and the lambda loop and 032's additive cell
exist to take it back off the injection. **VW's text reads it as an
operating condition, not a part's fault**: it is the only item in its
list that names no part to check or renew, and it says the value goes
after a motorway drive or an oil change (`vcds.md`). So, if T1 shows
it, there is nothing to repair while the cell stays inside VW's ±10 %
with no code. **It becomes a fault** when something makes more of it
or keeps it in: much blow-by (rings, H13's ring lands — a leak-down
reads it, item 9), a breather that does not carry it out, a cold start
richer than it should be (a coolant sender reading cold, S24 closed),
an injector leaking (M5) — or **when the oil holds enough fuel to thin
it**, which an oil analysis reads (T4) and a dipstick does not. What
mends it in use: now and then a drive long enough to hold the oil hot
for twenty minutes or more, and on winter short trips a shorter oil
interval (*general*).

**29/11, an oil leak at the sump** (`open.md` S28): **the oil cooler's
line** (*owner*), not the crankcase ventilation, which was renewed with
its hoses — so it does not touch M1's path or 8ag. **No change to the
ranking.**

**Tests:** T1 the breather test (8ag); T2 032 read beside each day's driving
(nothing new to do); T3 a long motorway drive's reading against a week
of short trips; T4 an oil analysis with fuel dilution, optional.

### M2. An electrical offset on the air mass meter's signal that varies

*Its idle side was `open.md` H23 from 28/11* (the connector, general;
the meter reaches the idle through the governor's model); **H23 was
reworded 16/12** (*the owner*) to the ECU's throttle model against the
throttle body of 2/10, once the meter's two states proved the ECU's
cap, and the connector's form is what its record keeps.

**The claim** (*reasoned*; `refuted.md` C27): a contact resistance in
the meter's plug or an earth the ECU's reference moves with makes the
ECU read more air than the engine takes — a fixed amount, largest
against the idle's small flow; a contact that moisture and heat change
would change it by the day.
**For:** **O9**: the meter's warm-idle reading about 4–6 % lower on
all three logs since 8y cleaned the plug and the ECU's earth, and on
`60`, then back at the old level from `61` on (2/12; 5/12 the same; the idle
cell's median under a point nearer zero, inside the swing); O1, O4 (an offset over-reads small flows most, and a meter
reading high at idle and right or low at part load gives the split's
shape); the plug's lock found broken and the earth by the ECU corroded
(C27); the old plug taken apart at 8ae (2/12, *the owner*): its
housing brittle, the lock in pieces, the terminals loose in it though
not corroded — felt, not measured; 25/11's −1.6 came the night the earth's crimps were brushed and
the ECU's connectors sprayed, and was gone by the next morning — *the
owner's* second reading of C27, "the earth helped for a day".
**Not a flicker** (28/11, `refuted.md` C2): the injection time on the
bus scatters the same share stroke to stroke on both meters and before
and after 8y, so M2 is a steady offset if anything — it reaches 032,
not the idle's smoothness; **nor one cylinder's**: b6 averaged by
cylinder at every stroke is the same on all four to under 0.2 % of the
pulse (C2, 28/11). **The likeliest form** (*reasoned*): contact 3, the
meter's earth to the ECU, carries its heater current as well as the
signal's reference, so a contact resistance there offsets the signal by
that current times the resistance.
**Against:** one gentle drive after the plug and the earth were cleaned
put the cell back at −5.5 (C27, 16/11); nothing ties its swing to
weather or wet (not looked for); O3's direction is not what a contact
predicts.
**8ah, 1/12** (`open.md` H23, *8ah, the meter unplugged*): **the
injection byte b6 is reckoned from the meter's reading** — it fell 13 %
with the ECU's substitute air and rose in one 10-ms frame when the plug
went back, b6 ÷ g/s the same throughout — while the ECU's fuel counter
rose 8 %: a slower correction (the lambda loop, *reasoned*) on top. So
an offset on the meter goes straight into the fuel and only the loop
and the idle cell take it out — M2's path, measured; and **a contact's
offset is the rich side** (a poor earth reads high), the side the idle
cell takes away. The substitute's third too little air made the idle
lean and every cylinder misfire: a scale far beyond a contact's.
**Tests:** **8ae** — the meter's plug renewed the night of 1–2/12,
the battery and the ECU left connected; **its captured drive 2/12**
(`60`): neither the cell (−6.3 cold, −4.7 at the end) nor the meter's
idle reading (3.07 g/s) moved, nor on the second drive (`61`, −5.5 at
the end after short stops only) or the third (`62`, −3.9 after the
hottest stop, 3.16 g/s at its warm idle); then 032 over the days after it, beside
the drive (T2): a cell that stays near −2 % whatever the
driving says M2, one that still swings with the drive says M1. **The
earth point C** (4/12, an earth in the engine bay whose loads are not
known): −3.1, −2.3, −4.7 over three drives from the reset (7/12) — the
cell back in its band, so not the meter's earth if it runs there.
**8af** — the earths.
**Off idle — the meter's two states** (3/12 and 9/12; `open.md` H23,
*Not one night* and *What the maxima follow*; *measured*): all nine
drives on the remap high, **eight of sixteen on the original map 13–17 %
low at full throttle and about 4 % low at idle** (003's 3.05–3.10 g/s,
O9's lower level), all three since the garage among them (`66`,
10/12, low for its first nine pulls and high from its tenth) — the acceleration not weaker, the fuel down
only 8 %: **the reading low, not the air** (by the outside air's
density; G42 at the meter, read on `66`'s pulls, the outside air's
in both states, `refuted.md` C35); **only with the throttle open**
(10/12 evening): part throttle reads alike in both states, so the
two states are no offset on the signal (`refuted.md` C36) and say
nothing for M2. **The cells were the same in both states** (the
part-load cell +3.9 to +8.6 low, +3.1 to +7.8 high; the idle cell
before the garage alike), so the large-flow state does not move them;
the earth form of M2 would read high, not low (*until 9/12 this said
the heater-current form predicts it*). Neither for nor against M2's
idle form; no ranking change. **Ross-Tech's signature of an
under-reading meter** (its tech tip, 2013: the part-load cell positive
out of spec, the idle cell in spec; `open.md` H23, *What the
literature says*, 9/12) is not met: the part-load cell is positive but
inside VW's −10 to +10 % (`vcds.md`), and alike in both states, so it
tells them nothing. **At full throttle the low state keeps the loop closed** (10/12,
`open.md` H23, *the ECU's own lambda loop*; *measured*, 001 on `53` and
`63`, 033 on `49`): the correction at +6 to +22 % and the probe
switching, where the high state's pulls read 0.0 with the probe rich —
the map's enrichment; the ECU's own probe finding more air than the
meter read. The cells alike in both states all the same, so what the
loop finds there does not reach them (*reasoned*: too few seconds at
full throttle, or outside the cells' window — which, not known). **Not
the pedal** (10/12, *the owner's question*; `open.md` H23, *Not the
pedal*): the throttle on its stop at the low pulls as at the high (b5
218, 003's plate 88–90°), and the loop's opening following b7 with it
there — so the closed loop is the low load read, not a part-open
throttle. **A wet loom** (10/12, `open.md` H23, *A wet loom*): the
meter's wires measured sound end to end at 8y; only a leak between
two wires, not measured, could read low by more at more flow, and the
low state's absence on the remap's nine drives, on the same loom,
stands against the loom (*reasoned*). **16/12 — what the two states
are** (`open.md` H23, *The low state is the load's cap*; `refuted.md`
C38): the ECU's cap on the load, moved by an altitude factor it learns
from the meter against a throttle model; the remap's nine drives were
high because the factor, reset to 0.90 by each of October's battery
disconnections, had not yet fallen under about 0.75 where the cap
meets the engine's air (*reasoned* from the factor rebuilt log by
log). The cells alike in both states is then no surprise: the cap cuts
only at full throttle.

### M3. The ECU's supply below the injectors' (`open.md` H22)

**The claim**: the ECU allows each injector's opening delay from the
voltage on its own pins; read lower than the injectors get, it allows
too long and over-fuels every pulse by a fixed time — additive.
**For:** O1; 004 sits under the battery and loses most of a load's
step (S25, closed 8/12 in `refuted.md` D16; `open.md` H22).
**Against:** the mechanism's size is 1–3 % of an idle pulse (H22);
**O2 and O3**: the gap is largest with the lights on, and 25/11's −1.6
was learnt at night with the lights on, the least negative reading of
all.
**Water in the ECU's bay** (9–10/12, above, *Where it stands*): the earth
point by the ECU and both of its connectors stood in it; **the loom by
the ECU for a long time, not this once only** (*owner*, 10/12), and the
small connector's earth wire black inside beyond where it could be cut
back (Step 2) — so the ECU's earth may still carry a drop under
current; the cell after Step 2 read it, back in the band (below).
**Tests:** `open.md`, *Kept for later*, 8af, and the cell after the fuse holder and cables
are renewed (H22's own tests). **The earth point C** (4/12; `plan.md`):
**004 read 5/12 — as far under the battery as on 27/11**, so the earth
did not narrow the gap; **the cell over three drives −3.1, −2.3, −4.7**
(7/12), back in its band. **7/12**: 004 at the garage 12.18 V beside
the MFD's 12.5 with every load on (the A/C too) and 13.65 beside 13.9
with everything off — the MFD 0.3 V over 004, as on 27/11; the supply
before the new alternator. **8/12, the new alternator** (S25,
closed 8/12, `refuted.md` D16): 004 11.83–12.39 V under every load at idle, as before; the
battery 13.56 V with the lights and heaters (26/9: 12.72) — **the
ECU's supply under full load unchanged**, so M3's gap is not the old
machine's; the cell −0.8 at the end of those loads, on a probable
reset. It can be at most a part of the floor. **10/12, Step 2's earth
by the ECU** (`66`, *measured*): 004 13.3–13.7 V at the warm idle,
13.37–13.86 at the pulls against 13.79 at part load (the battery not
read); the cell from zero to −3.1 on the first drive, as after 4/12's
reset; **then −6.3 and −5.5 (10/12), back in the band** — the renewed
earth did not move the cell (`refuted.md` C27).

### M4. The front probe read rich by cylinder 3's imbalance (H11's hydrogen form, not refuted by `refuted.md` C32)

**The claim** (*general*: the cylinder-imbalance patents — one
cylinder's unequal burn sends hydrogen, which diffuses through the
probe's protective layer faster than the other gases and makes it read
richer than the true mean, and the ECU then leans the mixture,
*Sources*): 3 is a fifth of a stroke short at idle and 1–3 % at full
load (`open.md` S1, *Off idle*), so the bias would be at idle.
**For:** O1, a steady idle-only bias.
**Against:** **the swell moves neither the regulation nor the
injection time** (`open.md` S1), though it trebles 3's deficit — a
hydrogen bias would follow it; the probes renewed 10/11 and the cell
unchanged (a new probe reads hydrogen too, so that is weak); **the new
rear probe of 30/11 and the cell as before** (−4.7 warm, `56`). Its size
*a point or two* (`open.md` S19).
**Tests:** none of its own; what removes 3's deficit (`open.md`'s list
B) reads it.

### M5. The fuel side: pressure high, an injector leaking, the return restricted (`open.md` H7)

**The claim**: VW's second and third causes. More pressure than the
ECU assumes over-fuels in proportion (multiplicative); a leaking
injector or a regulator that does not hold adds fuel by the second
(additive), worst hot; a return restricted backs up the rail.
**For:** O1; O6's P0172 with the start that died at once (S19: a
flooded start); VW's list.
**Against:** **O2** — a part does not swing thirteen points by the day;
**O4** — a high base pressure pulls the part-load cell negative too, and
it is positive; the pump delivers an order more than the engine burns,
so a return restriction raises the rail alike at idle and part load
(`open.md` S19, *re-reckoned 17/11*); the regulator answers its
reference (C20); four new injectors (9/2026) and 2 and 3 swapped with
the cell as before.
**Tests:** **8u**, the gauge on the rail — 2.5 bar at idle with the
reference, 3.0 without, at least 2.0 bar ten minutes after switching
off (`vcds.md`).

### M6. The air mass meter's own curve, high at the idle's small flow

**The claim** (*general*: a hot-film meter's errors act as a gain,
except at the smallest flows, where the idle's pulsing and backflow
make it read off): the genuine meter of 24/9 reading a little high at
idle.
**For:** O1, O4.
**Against:** O2; the old meter (rich everywhere, S9) and the new both
negative at idle; 002's idle air 3.0–3.2 g/s inside VW's 2.0–5.0.
**Tests:** none cheap; a borrowed meter.

---

## Settled — what is not the cause

- **The purge and N80** — learnt with the valve shut (070, 17/11), the
  same before and after the new N80 and the canister plumbed back
  (`refuted.md` C30).
- **The regulator's vacuum reference** (C20).
- **Accumulated fuel in old oil** (C21; its daily form is M1).
- **The remap's MAF scaling**, and the map at idle (C22, C23).
- **The meter's plug and the ECU's earth as a steady offset** (C27; its
  varying form is M2).
- **The probes' wiring and sockets** (C31), **the old probes** (renewed
  10/11; **both probes alike off true**, H11, settled 1/12 after the new
  rear probe of 30/11, C32), **the old injectors and the old MAF** (both
  renewed in September and the cell as before), **the fuel itself**
  (three fuels, `refuted.md` D2), **a large intake leak** (it would push
  the cell positive, A7).
- **Oil burnt past the valve stems** (`open.md` H18) as fuel: the oil
  used is about a millimetre a week on the stick, a thousandth of the
  fuel (*reasoned*) — too small to show.

---

## Tests

- **T1 — the breather test** (`open.md`, *Kept for later*, **8ag**, *the owner*,
  28/11): warm, at idle, VCDS 001 and 032 logging; the
  breather hose's cuff off the intake hose behind the meter, **the
  intake's port closed** (a stopper or tape, so that no air enters
  there) and the hose's end left open in the engine bay, for about a
  minute, then back; twice. **Read**: 001's lambda stepping towards
  plus by several per cent (the ECU having to add back fuel the vapour
  was giving) says M1 through this path; no step says not through this
  path. Best after a short cold drive, when M1 would be largest. *What
  it costs*: the crankcase vents into the engine bay for a minute; a
  smell of fuel at the hose's end is a reading too.
- **T2 — 032 beside the drive** (from 8/12 evening also `plan.md`'s
  captured drives, *Next*; otherwise no new step: `open.md`, *Routine*, 8f's readings,
  with that day's cold starts, the minutes of oil above 90 °C, the
  last warm idle's length and **the tank's level** (O7) written beside
  each).
- **T3 — the extremes on purpose**, when the drives allow: 032 after a
  long motorway drive with a warm idle at the end, and after a week of
  short trips.
- **T4 — an oil analysis with fuel dilution** (a laboratory, at the
  next oil change), optional.
- **The air mass meter's plug measured from behind** (M2: the earth's
  drop under the heater's current) — it stood as `plan.md` Step 4 and
  was **dropped 16/12** (*the owner*); M2 keeps no planned test;
- **The earth point C in the engine bay** (M2, M3), renewed by the owner
  4/12 — the cell over three drives from the reset, against C27's
  threshold — **done 7/12**: −3.1, −2.3, then −4.7 at the garage, back in
  the band; 004 against the battery read 5/12, unchanged; not the cell's
  earth (C27);
- **The earth point by the ECU renewed** (M2, M3) — `plan.md` Step 2,
  done 10/12 (the rings, the drop not measured): the cell from zero to
  −3.1 on its captured drive (`66`), **then −6.3 and −5.5, back in the
  band — done 10/12**, not the cell's earth (C27);
  **8af** (M2, M3) and **8u** (M5) — `open.md`, *Kept for later*.

---

## Sources

- VW's repair manual, Golf Mk4, Motronic (2.0 ltr. engine), display
  groups 30…49 *Lambda regulation*, as transcribed on
  workshop-manuals.com, read 25/10/2026 (`vcds.md`).
- The additive and multiplicative adaptation and what each corrects:
  Bosch's patents on mixture adaptation, e.g. [EP1382822A2](https://patents.google.com/patent/EP1382822A2/en)
  and [US 8,903,629](https://image-ppubs.uspto.gov/dirsearch-public/print/downloadPdf/8903629)
  (a hot-film meter's error multiplicative, leakage additive per unit of
  time); the trade's summary, [W220 wiki, *Mixture formation*](https://w220.wiki/Mixture_formation);
  read 28/11/2026.
- Hydrogen and a probe read rich by one cylinder's imbalance: Toyota's
  imbalance patents, e.g. [US 8,650,943](https://image-ppubs.uspto.gov/dirsearch-public/print/downloadPdf/8650943),
  [US 8,600,647](https://image-ppubs.uspto.gov/dirsearch-public/print/downloadPdf/8600647);
  read 28/11/2026.
- Fuel in the oil and the crankcase ventilation as a rich trim:
  [GM's bulletin on fuel in the oil, 2.0 l](https://www.vehicleservicepros.com/tsbs/article/53092623/fuel-in-oil-2019-04-03);
  [a PCV case on a 2.4 l, diag.net](https://diag.net/discussion/sbtnvzihqakeywpsuroloh2jeh);
  read 28/11/2026. None is for this engine; the mechanism is general.
