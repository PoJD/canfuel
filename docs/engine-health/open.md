# Engine health — what is still wrong, and how to find out why

**The working document for one open investigation into the engine itself.**
It holds only what is **unresolved**: the symptoms still present, the
hypotheses still standing, and the test that would confirm or kill each one.
It has an end date. When every symptom below is either fixed or shown to be
normal for this engine, the file is deleted.

| file | what is in it |
|---|---|
| **this one** | symptoms → hypotheses → tests. Short on purpose |
| `refuted.md` | every hypothesis **settled against** and every symptom closed, with what settled it. Read it before proposing something |
| `vcds.md` | the VCDS blocks read on this car, their specifications, and how to record them |
| `vehicle-history.md` | the service record: parts, dates, distances. **Stays when this investigation closes** |
| `idle-log.md` | **the diary of the idle investigation**: what was done and measured at each stage. **Stays** |
| `plan.md` | **the planned fixes, in order**. Emptied as the work is done |
| `lambda-adaptation.md` | **032's negative idle cell**: every reading, what the data say, its causes ranked (since 28/11) |
| `roi-plan.md` | **the next steps for S1 and S3 by what they cost against what they settle** — a review at the owner's request (10/12), not the plan |
| `audit-responses.md` | **the response to every finding of the independent audit** (`docs/audit/engine-health/`, the auditor's; since 15/12), by its ID |

**The full text this file was condensed from** — every alignment,
every table session by session, every argument and its corrections — is
in git: **on 2/12/2026** (*Where it stands*, every symptom, and the plan's
routine moved here) `git show fc201d5:docs/engine-health/open.md`; on
20/10/2026 `git show d327332:docs/engine-health/open.md`. The dated log
before it: `git show 7c69883:docs/engine-health.md`. Nothing in the tree
depends on any of them.

**Rules for this file.** A hypothesis that is refuted, or a symptom that
closes, moves to `refuted.md` in the same commit and leaves this file. A
new measurement goes into the evidence of the symptom and of every
hypothesis it touches, not into a dated section. Owner reports are marked
*owner*; general engine knowledge *general*; an inference *reasoned*.
**Every new observation of the owner's is checked against the symptom
list, and the owner decides** whether it is a symptom. When the symptom
list changes, every fit table gains or loses the column in the same commit
and the ranked list is re-read.

⚠ **Nothing here changes a constant in `src/`.** `IdleHealth` and the start
bytes on 0x604 are one of the instruments (`docs/firmware/frames.md`).

---

## Where it stands — 17 December 2026 (**`image` read**, the first drive on `fuel134-adv8-swing6-throttle.bin`: the swing's gauge met at 0.78 %, 006.4 from −10.2 to −1.6 %, every pull high, 2 not worse by the rule and still the weak one at −12 %; **014 read zero because a write forgets the crank wheel** — misfire detection read in the code, its load gate at the idle to go into the next image; **the pulls after the fit**: more fuel and a richer mixture, the spark 3.5–5° later at the true load; **the four cylinders read against their fuel as one model**, and the next image proposed on it — the factor on 3 and 4 at 134 with the gate; **17/12 evening, the owner: that image is the next step, with the spark's full-throttle corner in it and 020 read after it — built as `fuel34b-adv8-swing6-throttle-gate-wot`; S8, the top end, reopened; the cylinders named from block 202 from now on**; **17/12 night, the audit's A011 answered before the write, all six findings accepted in their facts: the pulls stand at load 137–141 and not 120–128, so the corner as built gives about half of the spark back below 6,000 rpm; 202's names are bound to their run and nothing after `75` is named by its strongest stroke; the rules for the fuel, the spark and the gate made exhaustive — and the owner keeps the spark's corner in this image against the audit's advice to try it apart; then, on his word and before the write, the corner moved onto the columns of load the pulls read — +2.25 / +3.0 / +2.9 / +1.5° by band, 218 cells, `e16cf98e…3d82`**; the state of 16/12, every step of that day, is `git show ca2afc4:docs/engine-health/open.md`)

*What was done and measured, day by day, is `idle-log.md`; each result
is in the evidence of its symptom and hypotheses below. This section
holds only the current state. Condensed again 9/12/2026 at the owner's
request, with the sixth research; the version before it, every reading
of 2–8/12 spelled out, is `git show d8cbf35:docs/engine-health/open.md`
(and before 2/12, `git show fc201d5:docs/engine-health/open.md`).*

**Closed**, in `refuted.md` §D: S6 the exhaust joint behind the
converter, S7 the cold start (the fuel), S9 the rich
trim, S10 the oil leak at the back of the head, S13 the throttle's
routine, S15 the sputter, S16 the tick in neutral, S18 cylinder 3 out
with a tick, S21 P0440 and the summer overpressure, S23 the new rear
probe's signal at zero, S24 the coolant reading, S25 the supply at idle
under load (8/12). **S26, the squeal from the engine bay, closed
10/12 and reopened 11/12** (heard again at a warm idle). **S8, the
top end, closed 4/10 and reopened 17/12** (*the owner*: the pulls
less willing above about 5,000 rpm since the throttle model's fit;
the spark there 3.5–5° later at the true load — the next image gives
2.2–3° of it back, its corner moved onto the load the pulls have, and
020 is read on it).
**Hypotheses settled** (`refuted.md` §C): H3 (C28),
H9, H10, H11 (C32), H14 (C23, C33), H15, H16 (C30), H17, H19, H21
(C31), **H24, the timing belt (C34, 8/12)**, and the forms C25 (the
purge times the swell), C26 (a shared sender earth), C27 (the meter's
plug or the ECU's earth makes 032's idle cell), C29 (injector 3),
**C35 (warm air at the meter makes its low state, 10/12)**, **C36
(the low state a fault on the signal's voltage — the wire, a wet loom,
a damp ECU board; 10/12 evening, with the owner)**, **C37 (a slow
burn on 3, H13's form; the spark series, 14/12)** and **C38 (the low
state the meter's own reading; it is the ECU's cap on the load,
16/12)**.
H12 became a symptom, S30 (*the owner*, 2/12).

**What is known about the idle**:
- **It came a long way, then stood** (S1, *From the beginning*): two
  repairs moved it, **the new air mass meter (24/9) and the plugs,
  leads and intake gasket (10–12/10)** — the warm grade 113 → about 83
  → 61–67, 3's weak strokes about halved, 014 from about 10 misfires a
  minute to 3–4. **Since 12/10 the grade over minutes 2–10 of a long
  warm stop has run 45–70, median 61, through every repair since** —
  the belt, the pump, the new alternator, both earth points and the
  throttle body's plug included (`63`, `65`).
- **It is two things on top of each other.** **Cylinder 3's part**: a
  floor of about −6 to −9 % of a stroke under the mean at every warm
  idle since 24/9, swelling over minutes to −20 to −28 % and falling
  back in under a minute; most weak strokes and **80 % of 014's
  standing rises are 3's** (the last 30 days to 16/12, `55`–`82`: 3
  80, 4 9, 1 4, 2 7 %; `changecheck.py share014`; `66` none, the
  reset's; `67` 29 %, four of its fourteen; `70`–`75` 82–91 %; **`76`
  and `78`, 3 fed, are out of it since 17/12 night**: nothing names
  their stops (`cylscan.RULE_UNTIL`), and the 70 % read until then
  held their rises on the names of a rule that does not hold there —
  by the wheel's pair they were pair 1/4's, S3; to 14/12 it read
  85 %) —
  **against about 50 % for the same pick at moments 3–11 s away in
  the same stops**, since 3 is the weakest most of the time anyway: the
  rises lean on 3 by some 35 points, which names it, but the share is not
  the share of the misfires that are 3's (S3, *What 014 counts, by
  cylinder*); **on `79` (`fuel134`) 3 32 and 2 21 of 58, on `80`
  (`fuel134b`) 3 42 and 2 12 of 60, on `81` (`fuel134-adv8`) 3 30
  and 2 16 of 48, and on `82` (`alt1`, the same image a day on) 2 69,
  3 18, 4 4 and 1 none of 91**, by the cut's names;
  level once for 32 minutes (`58`)
  and for minutes at a time since (5/12, `65`). **The common part**:
  2.6–3.2 rpm rms on all four at every warm idle since 24/9, moved only
  by a load, the provider's gas and temperature, by no repair — **and
  by the spark, a little**: Stage Z's 3° moved it nothing (`67`), the
  series' 14° about a quarter as much as the governor's lever,
  **later spark rougher** (2.55 at +9.8°, 3.27 at −4.4°; S1, *The
  spark series read*) — on 1, 4 and 2, not on 3, and with the spark
  after top dead centre **2 stands 15–18 % of a stroke over the mean
  and 4 7–12 % under it on 3's floor**, a steady pattern that makes
  most of those images' higher grade, not explained and **not a
  symptom** (*the owner*, 14/12 night: an image's, gone with it; S1,
  *The spark series, cylinder by cylinder*) — **and by how hard the
  spark answers
  engine speed**: `70`, whose image left the idle's spark where it was
  and made it 6° steeper above the idle, read 3.16 with the lowest
  slow swing of all 54 captures (2.98 rpm rms), on the original's air
  and fuel (14/12, S1, *`70` read as what it was*; one short stop);
  **`74` made it steeper still, by design** (`steep.bin`, the spark's
  gain −0.33° a rpm): the slow swing lower again (2.71, the lowest of
  45) but **moved up to 2–3.5 Hz rather than gone**, the common part
  3.71 (the highest of 46), 3's weak strokes 43 per 1000 and the
  others' 9.8 (both the most) — **the seat worse** (*owner*: "rocking
  really unpleasantly"); not kept (S1, *`74`, the steep spark, read*).
  **`75` raised the idle to 860 rpm** on `stagez-10.bin`'s spark: with
  the tenth an rpm figure loses at 860 taken back, the slow swing, the
  fast band and the common part read as `73`'s, and the seat felt
  "about the same as `73`" (*owner*) — the flywheel was not the lever
  (S1, *`75`, the idle at 860 rpm, read*).
- **The idle sits close to its lean limit, 3 closest**: the lambda
  loop's lean half holds twice the weak strokes of its rich half, at
  the lowest load only — **on the fuel images too** (`79`–`80` pooled,
  all four 2.7 ×; 2 3.3 ×, 3 1.55 ×, the two not shown to differ;
  **`81` alone, the cycle no larger: 2 3.8 ×, 3 2.5 ×**) —
  and on the original's maps **the cycle's lean part holds a third of
  3's weak strokes**, while 3 keeps about 10 a thousand at its richest;
  a scenario with those bins at the middle's rate gives about 14 %
  fewer on 3 — an illustration, not a ceiling nor a prediction for 2
  or the seat (15/12 night, A004.1; S1, *The swing measured*); **the
  ECU's own fuel command, off 0x480** (16/12, A006.1): on `81` 3's
  weak strokes 18.3 a thousand when the command ran low against its
  recent mean, **4.6 when high** (×4.0), 2's ×2.6, 1 and 4 none; on nine
  long stops on the factory's fuel only ×1.7 on 3 and ×1.5 on 1 and 4;
  **against `79`** (the same 138, A007.1) 3's low band rose 6.1 → 18.3
  and its high band stayed (4.3, 4.6), with the spark, the meter's
  state and the air all changed between them; an association within
  one stop, not a change's result (S1, *The ECU's own command, off the bus*); load helps 3 (a fifth of a stroke short at
  idle, 1–3 % at full load); 8ah's unplugged meter made 3 misfire
  first (H23).
- **3's floor answers fuel, and nothing else done to the mixture or
  the spark** (15/12, the fuel factor series; S1, *The fuel factor
  series, read by pair*): the ECU's per-cylinder fuel factor on 3
  (`76`–`78`) took pair 2/3 below every original stop but `58` and
  3's swells away on three warm stops; **3 was the weak one on none of
  them, whichever naming** — `cylscan.py`'s floor −0.8…+0.7 % (2 the
  strongest), or, turned by 360° (which swaps 2 and 3 with 1 and 4),
  3 the strongest (+12.8 % on `76`). **3 answers fuel at the factory's
  idle**, where the mixture's mean (10/12), 14° of spark, the charge
  from −9 to +16 %, the idle speed and an easy-burning gas moved
  nothing (14/12 night). That is against H1's charge-loss form (a
  valve late onto its seat; *agreed with the owner* as H1's first form
  on 14/12 night). **It does not show fuel short at the valve**: extra
  fuel also makes up for a weak ignition, a local mixture or residual
  gas — H4's drive, H13's deposit, H1's dilution form read alike
  (*reasoned*; an independent review, 15/12). **And the cylinder
  of pair 1/4 the factor leaves out goes weak**, so 1 and 4 need the
  factory's end-cylinder share too: the margin is small on 3, 1 and 4,
  largest on 2 (*reasoned*) — **15/12 midday, `fuel134` (`79`), named
  by the cut of 4: 1 and 4 fed together, pair 1/4 at 1.45; but 2's
  margin is not large — at −5.5 % it was the weak one**, and 3 at
  +1.8 % sank three times short of a swell: **every cylinder's margin
  is a few per cent of fuel**, 2's included (S1, *`fuel134` read*) —
  **15/12 evening, `fuel134b` (`80`)**: 2.1 points more on 2 and 0.7
  less on 3, and **2 no better** (six minutes under −10 %, down to −18 %)
  while 3 sank lower: the relative fuel 134 gave 2 did not prevent its
  sustained weakness (one drive each, the states' lengths unequal, so
  a share of fuel in it is not excluded; A002.2);
  **the weak one moved within pair 2/3 in one step**, nothing measured
  moving with it (S1, *`fuel134b` read*) — **15/12 night,
  `fuel134-adv8` (`81`)**, 138 with the spark 8 steps earlier: no such
  step; 3 on its floor at −3…−8 % the whole stop and 2 sinking to
  −8…−10 % from minute 12, both under the mean (S1, *`fuel134-adv8`
  read*) — **16/12, `alt1` (`82`), the same image a day on, the
  adaptations learnt and the tank full: the step again, all of it
  to 2** — 3 level for the whole 57-minute stop (+0.2 %; the first
  long warm stop since 24/9 with no floor under it), 2 at −10 to
  −17 % from its minute 5 (−13.7 % over the stop, the lowest of 53
  captures) and 1 at +12 %, **the pair's sum unmoved** (2 and 3
  together −13.5 %; `81` −12.7); 2's deficit a steady one — 4 weak
  strokes a thousand, 3's 3.8, all four's the fewest on record —
  the grade 42, **no P0302** (S1, *`alt1` read*; one drive, what
  moved it between `81` and `82` not known) — **17/12, `image`
  (`85`), the swing a third smaller and the throttle model fitted:
  the same state again** — 3 level for the whole 47-minute stop
  (+0.5 %), 2 near the others for three minutes and at −8 to −16 %
  from the fourth (−11.7 %), 1 +9.0 %, the pair's sum −11.2 %; no P0302 (S1,
  *`image` read*). **Read as one model over every image a cut names**
  (17/12; S1, *The four against their fuel*): **a pair's level follows
  the pair's fuel**, about 3 to 3.5 points of level for each per cent,
  and the pairs stood level on the one image that fed them alike
  (`78`); **what a pair lacks sits on one of its two, and on 2/3 it
  moves between them** — so 2's −12 % is the 3.7 % of fuel pair 2/3
  gets less than pair 1/4, landing on 2 since `82`.
  **Minute by minute** (17/12, for *the owner's* question; S1, *2
  against 3, minute by minute*): 2 + 3 is −(1 + 4) by the arithmetic
  of a mean the governor holds; beyond it **something moves between 2
  and 3 alone** — on five long stops of thirteen 2 gives 0.7 to 1.2
  points for each point 3 gains, 1 and 4 standing — **and it is on
  the original too**: `58` ended at 1 +7, 3 0, 4 0, 2 −7 %, the
  picture of `82` and `85`. Not the stroke count, not the governor's
  spark, not fuel moved between them; *not known* what — the coil
  they share was proposed and **set aside 17/12** (*the owner*: the
  trouble was there before the coil of 6/2026; H4, `refuted.md` A3).
  **The ranking is unchanged.**
  **The cylinders are named without a cut from now on**: VCDS block
  202 against the bus' strokes gave the cut's names on `85`
  (*Naming the cylinder*; `tools/name202.py`).
  The A/C's charge still helps 3 beyond any map.
- **What 3's swells follow: nothing measured** (the sixth research,
  9/12; S1, *From the beginning*). The fifth research's reading — the
  time in swells following the day's temperature and shortened by high
  revs before the stop — **does not hold on the four long stops since
  it**: `60` and `63` lie 6 and 9 standard errors above it, and over
  all nineteen long stops neither the temperature, the date nor the
  high revs stands (t 1.1, −1.6, −1.3). Since 26/11 five of seven long
  stops spent 6–12 % of their time in swells, `60` 42 % and `63` 62 %.
- **Not the swell's cause, measured**: 3's air or fuel as a quantity,
  its spark, the supply, the probes, the purge (C25), a shared earth
  (C26); **nor its floor**: injector 3 (C29), runner 3's lower gasket
  (C28), **nor fuel short on 3 by any road** — the lambda controller's
  mean holds within a few tenths of a per cent while 3 goes from −14…−19
  % to level (`58`) and through a swell and its fall (`65`), where fuel
  short by that much on one cylinder moves it by about 3 % (10/12, the
  review; S1, *Thirty-two minutes level*) — **15/12: no longer so**:
  extra fuel took 3's swells away on all three images (S1, *The fuel
  factor series, read by pair*), so 3 answers fuel at the factory's
  idle — fuel short, or a weak burn that more fuel makes up for; what
  stays cleared is a fixed fault on one road (the injector, its
  supply). **Changed and moving neither part**: every part in the fuel
  and ignition path but the meter and the plugs and leads, the
  cleaners, the oil, the hydrogen clean, the canister and N80, the
  gasket, the earth points, the probes and their sockets, the meter's
  plug, the belt, the pump, the alternator, the throttle body's plug;
  the original map 3/11–12/12; **the spark itself** (14/12, below).
  **Stage Z at 4 steps 12–13/12**
  (*Last done*; S1, *What Stage Z 4 changed, measured*, 13/12): the
  idle's spark 2.9° later, **the charge 3.5–4 % larger** (the air and
  the fuel each about 3.8 %, 116 → 120 mg a stroke), not the fifth
  reckoned, so the larger charge it was to test has hardly been made;
  the ECU's own torque bytes 2–3 % down; the common part unmoved;
  **the slow swing of engine speed 12–14 % under what 3's state
  predicts on both captures** — the spark's lever on the governor
  stronger, as reckoned; **`69`** (13/12, the second drive) **the lowest
  of 40** again, with 3 at −9 % over the stop.
- **The meter's "low state" is not the meter: it is the ECU's cap on
  the load, set by its altitude factor** (16/12; H23, *The low state is
  the load's cap*; `ecu/README.md`, *The altitude factor, the throttle
  model and the cap*; `tools/altfactor.py`). **Read in the code**: the
  meter's load is cut off at a cap, about 1.3 × a throttle model × the
  altitude factor, and the factor is learnt as the measured load over
  that model at 25–80° of throttle and 1,900–4,500 rpm. **Measured**:
  VCDS's load field stands at its top, 99.5 %, through the low pulls
  (`60` 142 of 145 full-throttle samples, `65` 48 of 48, `66` 52 of 56,
  `81` 129 of 129) and at 76–87 % on 24/9 (0 of 207); **on `alt1`
  (`82`) 22 of 27 with 006.4 itself at −22 to −27 %, the pulls high
  (b7 182) and cut by about 3 % — the cap's edge**; the factor
  rebuilt from the logs starts every drive after a reset at its reset
  value (0.90) and falls to 0.60–0.65 within minutes of driving at
  20–35° of throttle, where **the engine takes about 0.6–0.7 of the
  model's air on every log since 3/10 and took 0.97–0.99 of it on 24/9**
  (`19`, still through the old air mass meter, changed that afternoon)
  **and 0.93–0.94 on 25/9**, the new meter on the original body (53
  samples, no load field; A008.4) — the two logs before **the new
  throttle body of 2/10**, the only part
  between them and 3/10 that sets air against plate angle (*reasoned*; the
  old body is kept). The meter itself reads the model's air within 3 %
  at full throttle whenever the cap is clear. **Read directly through
  a drive on `alt1`** (16/12, 006.4 beside 003; H23, *`alt1` read*):
  −34.4 % before the start, the owner's fault clear not having reset
  it; 14 of its 15 steps down at 20–35° of throttle and 22 of its 30
  steps up at 35° and wider, to −22 to −26 % after the pulls; not a
  count moved in 57 minutes of idle; the rebuild from the load field
  and 003 within 0.02 of it in every one of 100 stable minutes. **The idle does not go
  with the factor** over 17–20 captures (the grade, 3's swells and weak
  strokes, 014: ρ within ±0.3; 032's idle cell −0.4, not shown). What
  it costs at a pull stands as written below. **Its other readers
  traced the same day** (H23, *What the factor reaches*; *read in the
  code*): **one path into the warm idle — the idle air**, whose
  pre-control, adaptation and regulator are scaled by 128 / factor, so
  the governor's air works at 1.45 times its calibrated gain with the
  factor at 0.70 or below (H8; whether it shows in the swings is not
  shown); **not** the idle's spark, the warm idle's fuel, the lambda
  maps or 014's counting; the cranking fuel 11 % down and the phase
  after a cold start ended under 0.70; four diagnoses at a standing
  idle — the tank ventilation's among them, by its shape — not run
  under 0.72–0.74. **The model fitted to the body and written 16/12
  night** (`85`; H23, *`image` read*): 006.4 from the reset's −10.2 %
  to **−1.6 %** by the end of the warm stop, the load over the model
  0.94 inside the adaptation's window (0.65 against the original
  model), every one of 24 pulls high (b7 192, the load field 79–84 %);
  whether the factor now stands still is read on 006 after the next
  image's write (its own morning's drive dropped, *the owner*, 17/12
  evening).
- **014 after a write counts nothing until the crank wheel is learnt
  again, and since the spark went 8 steps earlier its load gate cuts
  detection out at the warm idle** (17/12, read in the code and on
  `85`; S3, *Misfire detection in the code*; `ecu/README.md`, *Misfire
  detection*): the wheel is learnt on the overrun fuel cut at
  1,520–2,520 rpm; until then the idle's threshold is 10 where it is 4
  to 5, so a dead cylinder stores nothing — `85`'s cut of 4 stored
  P1240 alone. The gate is `A6` 30 at 800 rpm; the idle's `A6` runs
  27–33 with the smaller charge of the earlier spark (recognition on
  for 31–74 % of the stops on the four +8 images, 98–100 % before).
  The throttle model's fit changed the scale 014.2 shows the load on,
  not the load.
- **What was measured of the two states before that** (H23): eight of seventeen
  drives on the original map read 13–17 % less air at full throttle
  while the car pulls the same: the reading low, not the air; **only
  with the throttle open** — part throttle reads alike in both states,
  full throttle low at the same reading, and the low state is three
  times the smoother — **so not a fault on the signal's voltage**
  (`refuted.md` C36; the
  wire, a wet loom, a damp ECU board) but the meter's reading of a
  wide-open flow or the ECU's handling of it; **not a learning still
  settling** (1,960 km since the reflash, the low state on its first
  day, no trend) **nor the flash** alone (a wrong byte cannot
  switch) (10/12 evening, *Only with the throttle open*, *The ECU's
  own software?*); **`66` (10/12) switched within the drive**, its first nine
  pulls low and its last eleven high, and pull by pull six of the
  seventeen read both states (*Not one night*). **Not the warm-up
  and not a step done once in the drive** (10/12, *the owner's
  question*): the first pull read high on nine drives and low on ten,
  and it turns high to low within a drive as well as low to high, with
  no key-off between; **nothing on the bus or in VCDS switches with it**
  but what the ECU reckons from the air, and at full throttle the low
  state runs the lambda loop closed, adding 6–22 % — the ECU's own
  probe finding more air than the meter read; **not the pedal**: the
  throttle on its stop in both states, the loop opening on the load
  the ECU reads (*Not the pedal*). It switches
  within a day and drifts within a drive; not the weather, the hour, the oil,
  the plus's level, 8ae, the ECU's earth, a reset of the adaptations
  nor (the sixth research) the ECU's altitude factor on the bus (0x488's byte, which stands at 0x8D whatever the factor in the ECU, `C00D`, does — 16/12). **On the low drives 014 counts 4.5
  misfires a minute at the warm stop against 1.4** — a lead, which the
  sixth research found holds with `42`'s reset zero left out and on the
  long stops alone (S3); `66`'s zero after Step 2's reset is left out
  the same way. **Against it, the drive home of 10/12** (VCDS only):
  every pull high, yet 5.0 a minute at a 13-minute warm stop whose 003
  read the low state's idle air and advance — 014 going with what the
  ECU reckons at idle, not with the pulls (one drive). **The air's temperature at the meter** (G42, 004's
  fourth field), read at last on `step2`'s pulls (10/12): **7.5–10.5
  °C, the outside air's, through its low pulls and its high ones
  alike** — the low state is not warm air drawn in (`refuted.md` C35; H23, *The intake's temperature*). **The meter's research** (9/12, H23, *What the
  literature says*): no meter in two states on record; the one
  temporary error documented is water through a saturated filter
  (Hella, Golf IV TDI) — not the rain here, not alone; **Bosch's own
  curves leave no plain loss on the signal's wire, earth or reference
  as the whole cause** (it would cost as much or more per cent at idle
  as at a pull) and point at the air the sensor sees.

**Open symptoms**:
- **The idle**: **S1** the unsettled idle, **S3** 014's misfires at idle
  — what `plan.md` works on; they close together.
- **Around the idle**: S2 a puff from the exhaust (a misfire's charge),
  S11 a hiss at the back (the throttle's own air, or H2), S14 bangs on
  an unblipped downshift and on engine braking (the garage found
  nothing, 8/12).
- **The cylinder 4 knock window**: S4 retard on 4 (2 beside it at the
  limiter on some drives), S5 4 high in 026 in neutral; 8w kept for
  later.
- **The top end**: **S8** the pulls less willing above about 5,000
  rpm since the throttle model's fit (reopened 17/12) — the spark
  3.5–5° later at the true load; the next image gives 2.2–3° of it
  back (its corner moved onto the load the pulls have, 137–141 to
  5,500 rpm, *the owner*, 17/12 night; S8) and 020 is read on it.
- **The mixture**: S19 P0172 once, and 032's split — **ranked in
  `lambda-adaptation.md`**: the idle cell −4 to −9 % on every settled
  reading before the garage, −0.8 to −2.3 on the five since its
  probable reset, −3.1 on the first drive after Step 2's, then −6.3
  and −5.5, back in the band (10/12; C27 stays settled); after each
  ECU write since 12/12 −3.9 to −0.8 on the first drive, and **+0.8 on
  `75`** (14/12 evening, the idle at 860 rpm), the first positive
  reading — one drive from a reset, the ranking unchanged; **−7.0 on
  `79`** (`fuel134`, its sum 5 % over the original's: about −2 without
  the image's extra fuel), **−4.7 on `80` and on `81`**, **−8.6 on `loop1`** (16/12, a reset's first
  day, about 49 minutes of idle), **−7.0 on `alt1`** (16/12 evening,
  from zero at midday, 57 minutes of idle), **−5.5 on `85`** (17/12,
  the write's reset, 47 minutes of idle); the
  part-load cell +2 to +9.4 % (**+3.9 on `81`**, the third lowest of
  41 last readings; **+8.6 on `alt1`**, with one other the highest
  of 42; **+3.9 on `85`** — the cap's clipping at a half-open
  throttle gone with the fit, `lambda-adaptation.md`).
- **The drive**: **S30** a jerk at a crawl and on moving off, the
  driveline's play; S12 the speed wandering at a held pedal, a hopping
  at a light pedal.
- **S22** a tick once per engine cycle, warm, and in waves at about
  2,400 rpm in neutral; **S28** oil leaking at the oil cooler's line; **S17** a
  resonance and a metal knock on the exhaust; **S29** the rear probe
  swinging with the front at a warm idle (the exhaust's, not the idle's);
**S26** the squeal from the engine bay, **reopened 11/12** — the
belt, the alternator and the pump renewed 8/12; very rare (once in about
four hours' driving), not pursued until it comes more often (*the
owner*); the A/C off and the
wheel untouched when it came back, the belt looking all right (*owner*),
**the radiator fan's motor first** — its pitch falls for about 10 s at
a steady idle, a part slowing that the crank does not drive (not the
idle's).

**Ranked** (*The idle's candidates, ranked*; *agreed with the owner*;
unchanged by the sixth research; **list B's last two changed places
10/12**, the review's proposal at the owner's request; **re-read
14/12 after the spark series, unchanged**, agreed with the owner — C37
took H13's slow-burn form for 3, not its place; **re-read 14/12 night,
the series cylinder by cylinder: the order unchanged, H1's first form
now the valve late onto its seat**, *agreed with the owner*; **14/12
night, after an independent review: H4 from last to second, as the
injector's drive at 3**, *the owner's decision*; **15/12, after the
fuel factor series: lists B and A merged into one, read cylinder by
cylinder**, *agreed with the owner*; **the same day H1 above H4**, an
independent review's proposal, *the owner's decision*: extra fuel
makes up for a diluted charge as well, so 3's answer to fuel does not
put a drive fault above a valve; **15/12 night, after `81`
(`fuel134-adv8`): unchanged** — its one *against*, 3's floor at
−5.5 % on `floor_d3=@H1`, has one baseline and is attributed to
neither change (`plan.md` Part 2); **16/12, the cap found: unchanged**
— **H23 reworded the same day** (*the owner*): the ECU's throttle
model against the throttle body of 2/10, its place kept; *The idle's
candidates, ranked*):
the symptom is **each cylinder's margin of stable combustion at the
factory's idle** — 1 H13 deposits, each cylinder in its own measure;
2 H1 a valve of 3 that does not seat cleanly (a seat that dilutes; a
stem dragging in its guide; last a tappet); 3 H4 the injector's drive
at 3 (the loom, the ECU's output, the mixture at the nozzle); 4 H0 this engine's own
margin at the factory's idle; 5 H20 coolant into 3; then, all four
alike, H8 the throttle and idle control, H7 the rail's pressure, H2 a
leak ahead of the converter, H18 the stem seals, H22 the ECU's supply
below the injectors', H23 the ECU's throttle model against the new
throttle body.

**Last done** (`idle-log.md`, 17/12 night): **`image`, the first
drive on `fuel134-adv8-swing6-throttle.bin`** (`85`; the write 16/12
before midnight, every adaptation reset; VCDS 014 033 003, 24
full-throttle pulls by the bus' count, a 47-minute warm stop with
three minutes of 033 alone and **the cut of 4** after its 25th
minute, the way home with 014 203 204, a last stop with every load on
for five minutes). **Its prediction read** (`changecheck.py check 85
--expect lambda_sd- weak23- weak3- weak14= fuel_lh= rpm= advance=
air= wot_b7+ --before 81 --record`; `plan.md` Part 2, *After a
change*): `lambda_sd-` **as predicted** (1.16 % against 2.22, the
lowest of 39), `wot_b7+` as predicted (192 against 160), `weak14=
fuel_lh= rpm= advance= air=` as predicted (1.2 a thousand, 0.96 l/h,
797 rpm, 9.8°, 2.90 g/s), `weak23-` and `weak3-` not shown (6.5 and
5.7 against 7.5 and 8.9 — out of one drive's reach, as written).
**The swing's own gauge: met** — 033.1 detrended over the stop's
first 1,500 s **0.78 %** (predicted 0.70–0.91, met at 0.97 or under;
`81` 1.16), the probe switching (1,005 crossings); in the three
minutes of 033 alone 0.78 %, the peaks +1.02 / −1.04 %, a half cycle
0.60 s. **The fit's gauges**: 006.4 **−1.6 %** at the end (met:
between −10 and +5); every pull high, the load field 79–84 %, **six
full-throttle samples at 99.5 %, each the first after the throttle
reopened on an upshift**, none in a pull's steady part (said as it
reads); the factor standing still is read after the next image's
write, on 006 at the sessions' ends. **2 not
worse** (−11.7 % against the rule's −20.4; no P0302) — **and no
better: named by the cut 1 +9.5, 4 +1.9, 3 +0.9, 2 −12.3 %** (S1,
*`image` read*). The grade 41 (3rd of 56), the slow swing 3.75 rpm
(`81` 4.76; a shift of −1.5, watched). **014 counted nothing through
the stop** — the crank wheel unlearnt after the write, learnt on the
way home (S3) — **and the cut stored P1240 alone**; the lamp lit
from the cut on. 032 **0.0 / 0.0 → −4.7 / +3.9 → −5.5 / +3.9**. **By
the rule written before it the image stays.** *Felt* (*owner*): the
pulls not as willing above about 5,000 rpm; the tip-in cleaner, the
hesitation after an upshift with the pedal floored again gone; the
warm idle calm, the odd very slight twitch. **The pulls read for his
question** (H23, *The pulls after the fit*): more fuel a stroke than
on any drive and the richest probe, the torque by the acceleration
as `alt2`'s and `alt3`'s and 0–5 % under `81`'s above 5,000 rpm
(inside the method's spread), **the spark 3.5–5° later at 4,500–6,000
rpm than on the drives with the load on the cap** — the map read at
the true load. **The ranking unchanged.** **The drives before**
(`idle-log.md`, 16/12 night): **`alt2` and `alt3`,
there and back on `fuel134-adv8.bin`, nothing changed** (`83`, `84`;
VCDS 014 033 003, about half an hour each, seven full-throttle pulls
by the bus' count in each, the meter high; **no warm stop and no
cut**, *the owner's* choice; `alt3` opened with 9½ minutes at a
standing idle on part-warm oil). **No prediction on the car**
(nothing changed). **Both held out of the throttle model's fit and
both fit the recipe's curve** (H23, *`alt2` and `alt3` read*:
`alt2` 10 cells 0.96–1.02, the window 0.966; `alt3` 11 cells
1.00–1.05, 0.987; **the 40° column covered by neither**) — the write
followed. **No cylinder named** (no cut, no overrun before a standing
idle), so "2 worse" has no reading from them; **no P0302**, the fault
memory empty in all twelve saved reads, the lamp only at the bulb check;
014 off the standing idle 0.25 a minute on each against `alt1`'s 1.7
counted alike, 3.5 a minute over `alt3`'s part-warm idle (S3); the
loop's swing over that idle as `81`'s (detrended 1.25 % against
1.16). 032 **0.0 / 0.0 → −4.7 / +7.0** (`alt2`), **−7.0 / +7.0 →
−7.8 / +7.0** (`alt3`); 006.4 −23.4 → −26.6 → −18.8 %. *Felt*: nothing
reported. **The ranking unchanged.** **The drive before them**
(`idle-log.md`, 16/12 evening): **`alt1`, the drive
home on `fuel134-adv8.bin`, nothing changed** (`82`; VCDS 014 006 003,
fifteen full-throttle pulls by the bus' count, **a 57-minute warm stop
and injector 4 off for about 48 s at its minute 53**; the fault memory
and 032 cleared by the owner at midday, a full tank). **No
prediction on the car** (nothing changed); against every capture since
24/9 (`changecheck.py check 82`): the grade 42 (4 of 54), minutes 2–10
37 (the calmest on record), all four's weak strokes 2.4 a thousand
(the fewest of 7 read), **3's floor +0.2 % and its longest unbroken
floor 53 minutes** (both "moved — to watch, better"), **2's level
−13.7 %, below the range**, 1's +12.3 %, above it; the advance 7.0°,
the air 2.89 g/s. **Named by the cut** (S1, *`alt1` read*): **1 +12.3,
4 +1.3, 3 +0.2, 2 −13.7 %**; 3 level throughout, 2 under −10 % from
minute 5 to the cut. **014 3.1 a minute at the stop over the 56 % of
it recognition was on, 2 69, 3 18, 4 4 of 91 rises** (S3). The fault
memory empty before; after, only the cut's P1240, P0300, P0304 —
**no P0302**; the lamp only at the start and from the cut. 032
**0.0 / 0.0 → −7.0 / +8.6**, 055 −1.53 → −1.32 g/s learnt (the fault
clear resets 032 alone). **The altitude
factor** (H23, *`alt1` read*): 006.4 −34.4 % before the start (a
fault clear does not reset it), up to −22 to −26 % through the pulls,
down at 20–35° of throttle and up above 35° as the code reads, still
at the idle; **the pulls at the cap's edge** (the load field at its
top with 006.4 at −22 to −27 %, b7 182, `HH`) — the plan's "under
99.5 % above about −28 %" missed by the intake air's term (the cap
clears at a product of about 0.75, as written before it). *Felt*:
nothing reported (the owner on a call through the stop). **The
ranking unchanged** (one drive; 3 level for an hour is the "fault
that moves" again, and 2 weak is the image's own). **The drive
before it** (`idle-log.md`, 15/12 night): **`fuel134-adv8`, 138
with the spark 8 steps earlier** (`fuel134-adv8.bin` over
`fuel134b.bin` with `flash_m59.py write --recipe fuel134-adv8 --slow`,
the checksum matched; the no-communication codes cleared and 098 by
the owner), **one captured drive by the protocol** (`81`: a cold idle,
queue and town, **sixteen full-throttle pulls by the bus' count, the
eight read all in the meter's low state** (b7 160), **a 26-minute warm stop and injector 4 off for
about 47 s at its end**). **Its prediction** (`plan.md` Part 2,
*`fuel134-adv8`*, `--before 79`): **the advance 9.3°** (predicted
8–9.5), **the air 2.84 g/s, the fuel 0.95 l/h, the throttle 2.11°,
the idle speed 798, pair 1/4 1.13 and pair 2/3 7.47 — as predicted**;
the slow swing 4.76 (predicted about 4.7: met in the figure, inside
the range so "not shown"); **3's floor −5.5 % against "unmoved"**
(`79` −2.3; `80`, on 134, −6.5) — one baseline, so attributed to
neither change (Part 2). **Named by the cut** (S1, *`fuel134-adv8`
read*): **1 +7.9, 4 +4.8, 3 −5.7, 2 −7.0 %**; 3 on its floor
throughout, 2 low from minute 12, never five minutes under −10 %;
**the grade 33, the second lowest of 53, minutes 2–10 38 and 10–25 30
the calmest on record**; all four's scatter 3.18; **3's weak strokes
9.7 per 1000 against 5.2 on `79`**, not shallower, but half `72`'s
deep ones; the lambda loop's cycle as before (detrended 1.16 %),
2's and 3's weak strokes 3.5 × and 2.5 × in its lean part to the cut
(3.8 × and 2.5 × with the 213 s after it, A005.2);
014 4.1 a minute at the stop (62 % on 3, 2 a third) **over the 43 %
of it recognition was on** — on every capture but `72` and `81`, the
two images with the idle's spark 8 steps earlier, it is on 83–100 %
(A005.1, `cover014`) — the meter low and the load lower; **014 counts
by depth** on `79`, `80` and `81` alike (S3, *the owner's question*). The fault memory empty before; after, only the cut's
P1240, P0300, P0304; the lamp only at the start and the cut. 032
**−4.7 / +3.9**, 055 −0.56 g/s learnt. *Felt* (*owner*, before any
figure): the cold idle "completely, beautifully calm"; at the stop
**no jolts, a gentle tapping** where earlier maps gave a big dip
every few seconds, one wave at minute 11; he likes the map. **By the
rule written before it the spark is kept** (Part 2: the seat no worse
than `79`'s, the lamp off running, no new fault, 014 inside its
noise). **Before it** (`idle-log.md`, 15/12 evening): **`fuel134b`, the
same three cylinders at 134** (`fuel134b.bin` over `fuel134.bin`,
098 by the owner), **one captured drive by the protocol** (`80`: an
hour of queue with the owner's restart, six pulls, **a 26-minute warm
stop and injector 4 off for about 54 s at its end**). **Named by the
cut** (the wheel cannot read this stop; the pairs from the cut's
names, S1, *`fuel134b` read*): **1 +10.2, 4 +5.6, 3 −6.7, 2 −9.1 %**
over the whole run (the cut's strokes out); **pair 1/4 1.82, pair 2/3
4.92** over the 25.5 minutes to the cut, where the four read 1 +10.5,
4 +6.0, 3 −8.2, 2 −8.3 % (A002.1); **3 sinking to −14.5 % over 18
minutes, then in 40 s 3 to +2 % and 2 to −18 % for the rest** — the
weakness moving within pair 2/3, nothing on the bus or in VCDS with
it; **the grade 43, minutes 2–10 40, the calmest of 37**; 014 silent
for the first 72 minutes, then 2.1 a minute at the stop (S3); 032
**−4.7 / +7.0**, as reckoned. **Its terms** (`plan.md` Part 2, *The
choice after `fuel134`*): pair 1/4 met, **pair 2/3 not, 2 six minutes
under −10 % and at −11.5 on `a2`** — **by the rule written before it,
138 goes back** and **stays** — **with the spark 8 steps earlier
at once, its repeat and the step at 4 left out** (*the owner*, 15/12
night, after the audit's A003.1; `plan.md`, *`fuel134-adv8`*). *Felt* (*owner*):
the queues calmer than on `fuel134`, "better than some earlier maps".
**Before it** (`idle-log.md`, 15/12 midday): **`fuel134`, the factor
on 1, 3 and 4 at 138** (`fuel134.bin` over `fuel34.bin`, 098 by the
owner), **one captured drive by the protocol** (`79`: a cold idle of
4½ minutes, much queue, few pulls, **a 29-minute warm stop and
injector 4's connector off for about 40 s at its end**). **The cut
names the stop, and the wheel agrees** (S1, *`fuel134` read*): **1
+9.1 %, 4 +2.6 %, 3 −3.9 %, 2 −7.8 %**; **pair 1/4 1.45** — 1 and 4
both need the factory's share; **pair 2/3 5.5** — **2 at −5.5 % past
its margin** (the weak one for the stop's last ten minutes, below
every capture) and **3 at +1.8 % sinking three times to −12…−15 %**,
never into a swell; **the grade 43, minutes 2–10 41, the calmest of
36 long stops**; the scatter at a light pedal the lowest of 29 drives;
014 1.9 a minute, 3 32 and 2 21 of its 58 rises; 032 **−7.0 / +7.0**
— the image's extra 5 % taken back, about −2 without it, a reset's
first drive (`lambda-adaptation.md`); the lamp lit at the cut (P1240,
P0300, P0304 stored, **not cleared**). **`fuel134`'s prediction**
(`plan.md`, *`fuel134`*, *Read*): pair 1/4 met, **pair 2/3 against**
(above 4) — **so its second drive is not run and the plan is read
again** (the rule written before it). *Felt* (*owner*): the calmest
idle and drive yet, the cold idle "maybe the best", 3's sinks "felt
only faintly". **Before it** (15/12 night): **the per-cylinder fuel factor,
three images in a night, each with a captured drive by the protocol**
(`ecu/README.md`, *The per-cylinder fuel factor*; `plan.md`,
*`fuel3`*, *`fuel13`*, *`fuel34`*), the original's spark and air, the
fault memory empty at every read, the lamp only before each start:
**`fuel3`** (`76`, 3 alone +15.6 %), **`fuel13`** (`77`, 1 and 3 at
138), **`fuel34`** (`78`, 3 and 4 at 138), each over the one before. Read
by pair (S1, *The fuel factor series, read by pair*): **pair 2/3 calm
and 3 swelling on none of the three** (no swell on 24.5–26-minute stops, pair 2/3 1.5–3.5 weak
strokes per 1000); **pair 1/4 worse than the original on all three**
(11.8, 9.1, 7.0; the original 1.4–8.4); the grade 88, 83, 61 (the
original's December 59); 014 8.6, nothing, 3.6 a minute, on the weak
one of 1/4, not 3 (S3); 032 −4.7, −5.5, −3.9 at the ends, the first
drives after each reset, about the 3 points' leaning the factor's
extra fuel predicts with 033 (`lambda-adaptation.md`). **`fuel34`'s
prediction**: `d4+` and `weak_others-` against on `cylscan.py`'s names,
as predicted on the turned ones — the naming is what is in doubt; the
pairs need none: 1/4 7.0, inside the prediction's "against" (above 7)
by a hair. The pulls (*the owner* felt `78`'s better): the torque they
need over b7's 1.05, 0.96, 1.03 and the air a stroke 433, 503, 511 mg,
the meter low on `76` and high on `77` and `78` — the meter's state,
not the image (the factor's map is the original's above 1,000 rpm).
*Felt* (*owner*): `77` "calm, now and then something, but better";
`78` "calm again, certainly no big shakes".

**Before it** (`idle-log.md`, 14/12 evening): **`ecu8`,
`idle860-z10.bin`** (`stagez-10.bin`'s spark, the warm idle at 860
rpm) written over `steep.bin` with the black cable (the first attempt
stopped at 50 %, the cable not fully home; the second succeeded; no
read-back, *the owner*), 098 by hand, **one captured drive by the
protocol** (`75`: about an hour of queue, a restart, eight pulls, a
31-minute warm stop, the A/C's two minutes at its end). **Its
prediction read against `73`** (`plan.md`, *`ecu8` read*): the idle
878 rpm on the bus, the air 4.02 g/s, the fuel 1.50 l/h up and the
spark's gain unchanged, as predicted; **the advance −6.1° against the
−4.4° predicted** — the ECU took 1.7° more off the same table at 860.
**The slow swing, the 2–3.5 Hz band and the common part, the tenth
taken back, `73`'s; the seat "about the same as `73`", better than
`74`** (*owner*) — by the rule written before it, the flywheel was not
the lever. 3's floor −9.0 % (−9.9 with the tenth back; `73` −7.0), 014
1.2 a minute at the stop (88 % on 3) — **but none in the hour before
the restart**, though `aktivováno` (S3). The cost: the fuel at idle a
seventh over `73`'s and 38 % over the original's, **the coolant to
101.9 °C and the oil to 106 °C at the stop, both the highest of 47**.
The fault memory empty, the lamp only before each start; 032 +0.8 /
+5.5 at the end. *Felt* (*owner*): the idle unsettled in the queue,
"as if one cylinder now and then hardly fires" — 3 at −9 % on the one
standing minute it gave.

**Before it** (`idle-log.md`, 14/12 midday): **`ecu7`, `steep.bin`**
written cold over `stagez-10.bin` with the black cable (no read-back,
*the owner*), 098 by hand, **one captured drive by the protocol**
(`74`), the A/C's two minutes at the end of the stop. **Its prediction
read against the original's December stops** (`plan.md`, *After a
change*): the spark's gain (−0.33° a rpm), the advance (2.0°), the
air, the fuel and the throttle as reckoned, the common part up — **but
the slow swing's calm, the lowest of 45, was paid for in a faster
swing**, 2–3.5 Hz up by half to nearly twice, a stroke against the
one a cycle before −0.47, the weak strokes of all four the most on
record, and **the owner felt the idle rock "really unpleasantly", more
than nearly every image of the night before**; 3's floor −9.4 %
(against `floor_d3=@H1`); 014 9.5 a minute with the meter high (the
most of any high drive); **`steep.bin` does not stay** by the rule
written before it (S1, *`74`, the steep spark, read*). The fault
memory empty, the lamp only before the start; 032 −1.6 / +6.3 at the
end. *Felt* (*owner*): 014 counting at a light throttle while cruising
and the rocking in 3's swells — notes on this drive, not changes to S3
or the slow swing (*his decision*); 014 at a light pedal is the
original's rate (S3).

**Before it** (`idle-log.md`, 13–14/12): **the spark series in one
night** (*the owner* changed `plan.md`'s order at the car: "I do not
want to log the same thing for weeks"), four images each with a captured
drive by the protocol, the fault memory empty at every read, the lamp
only before each start. **`ecu3`** (`70`, 8 later in the idle rows only)
**did not reach the warm idle** — 003 2.8°, the original's, the air
3.07 g/s: the warm idle runs on rows the image kept (600 and 760 rpm;
`ecu/README.md`, *Which rows the idle runs on*) — what it did change
was the spark's steepness above the idle, read 14/12 (S1, *`70` read
as what it was*); its crank 768 ms; a swelling
stop under the meter's low state, 014 12.4 a minute. **Then every row**
(`plan.md`, *After a change*: each mechanism met): **8 later** (`71`,
−2.8°, the air +12 %, 1.26 l/h), **8 earlier** (`72`, +9.8°, 2.78 g/s,
0.99 l/h), **10 later** (`73`, −4.4°, 3.57 g/s, 1.31 l/h) — in the ECU
until `ecu7`. **What it settled** (S1, *The spark series read*): **3's
floor did not follow the spark** — −0.13 ± 0.09 points a degree over
14°, a slow burn on 3 six errors away (`refuted.md` C37), a dilution
and "flat" alike inside the error; **the spark is the governor's and
the others' lever**: later spark, less slow swing (the owner felt
`73`'s idle calmer, "no jerking in the seat") but rougher strokes on
the other three (the grade 85–101, most of its rise 2 standing out
steadily; S1, *The spark series, cylinder by cylinder*) and about 2 %
more fuel a degree; earlier,
the finest steps (`72` graded 47, its floor 42) under a slow swing half
as large again (4.68; *felt*: more unrest in the seat). **014** read
12.4, 0.53, 4.4 and 1.0 a minute, **the meter low, high, low, high** —
the floor's 7–9 a minute on −8 and −10 not the image's alone; their
swells' 3.5 and 20 a minute under every stop before (S3). 032's idle
cell −3.1, −1.6, −3.9 and −0.8 after each flash; the part-load +4.7
each time. *Felt* (*owner*): on −10 a slightly deeper exhaust note,
an observation, not a symptom (*his decision*).

**Before it** (`idle-log.md`, 13/12 afternoon): **`ecu2b`, Stage Z
4's second captured drive** (`69`): the advance met again (0.3°), the
air and fuel up and inside the range; **`67`'s calm stop did not
repeat** — a ten-minute swell to −23 %, 014 up 1,008 in it and 108 in
the 17½ minutes after, 84 % of its rises on 3; the slow swing the
lowest of 40; 3's floor −5.7 %; the crank 1,440 ms; the meter between
its states; the A/C never on the bus though switched on.

**Before it** (`idle-log.md`, 11–12/12): **`ecu1`** (11/12 night)
the ECU's calibration read with both cables, equal to the original;
**`ecu2`** (12/12 just after midnight, in the garage on the charger)
**the original written back over OBD and read back equal, then Stage Z
at 4 steps** (the idle's spark tables 0x0B87B and 0x0B850 three
degrees later), every adaptation reset. **Its captured drive (`67`)
by the protocol, its prediction read** (`plan.md`, *After a change*):
**the advance met** (003 at the warm stop 0.4° against 3.5 on `66`,
3.3 over 25 captures); **the air, the throttle, the injection and the
fuel not shown** — 3.18 g/s against 3.07 on `66` and 3.06–3.20 on
December's six, the throttle 2.70°, the fuel 1.14 l/h, each 2–5 % up
and inside the range; 055's learnt air relearnt to −0.98 g/s against
−1.04 before the flash (`68`): **the governor needed about 4 % more
air for 3° of spark, not the fifth `roi-plan.md` had reckoned** (no
figure behind it; at 4° before top dead centre the idle is far from
the spark's best and three degrees cost a few per cent); b7 21.2,
014's load 27.6 % — the charge grew by little. *Read again 13/12
against December's long stops*, whose fuel and b7 hold within 1 %:
the shift is real, not chance — the fuel +3.8 %, the air +3.8 %, b7
2 % down (S1, *What Stage Z 4 changed, measured*); this said "2–4 %"
and "as before" until then. The cover's
four: inside the range, not shown — but **the stop the calmest of
3's on record**: 3 on its floor (−6 to −11 %) for all 26.5 minutes,
its weak strokes 3.0 per 1000 (second lowest of 39), **its first
swell never**; 014 0.54 a minute, **only four of its fourteen rises
on 3** (4 eight); 4 down to −11 to −12 % for a minute twice (6–7 and
13–14). **After it the swell came back** with nothing changed: the
74-s stop at the end of the gentle drive home −14.8 %, 18 weak per
1000, and **`68`** (the garage, about ten minutes after, 055 relearnt
with three blips) **−11 to −16 % from its first minute**, the blips
moving nothing and **at 3.2–3.5 g/s, more air than the calm stop's**.
One drive, four pulls before the stop: whether Stage Z, the gentle
drive or chance gave it is not told (S1, *After the pulls and after a
calm drive*). 032 −1.6 / +4.7 at the end, −2.3 / +4.7 in the garage;
the crank to the first firing 1,120 ms (672 on `66`; inside the
original's own cold starts and not the image's by what is recorded,
S1, *`70` read as what it was*); 3 less 2 at a light pedal −31.9 %,
below every capture for the second drive running (watched); **the
air mass meter high** at the one pull read (525 mg a stroke at 3,000–
4,500 rpm, H23); the fault memory empty, the lamp only before the start.

**Before it** (`idle-log.md`, 11/12 morning): **two short drives on
the MFD**; the first — about ten minutes gently, oil 70 °C at its end, then about 15
minutes of idle, the oil reaching 85 °C during it: 0x606 **110 / 9.0 a
minute / −19.5 %, cylinder 3** as it closed, all of it the stop's
first warm minutes (S1, *The rough start of a warm stop*); **the owner felt the
idle unsettled**; **S26's squeal heard again during that idle, the A/C
off — S26 reopened** at his decision. **The short drive home** (10:18)
**98 / 13.9 a minute / −14.5 %** over 3.4 warm minutes: the day's two
are the display's highest `DrvHealth` of 17, both 3's swell (S1).

**Before it** (`idle-log.md`, 10/12): **the drives after Step 2** —
032 **−6.3 / +8.6 after the morning's four, −5.5 / +9.4 after the drive
home**: back in the band, **Step 2 did not move the idle cell**
(`refuted.md` C27, its last named test). **The drive home** (VCDS 014
003 020, no capture): **every one of thirteen pulls high**; 020 4 alone
above 5,300 rpm, 0.60 °CA summed, a high drive's figure (S4); **014
counting again, 5.0 a minute at a 13-minute warm stop**, the stop's
003 at the low state's idle figures (S3, H23); 014's load 26–27 %, not
climbed back (S3); the fault memory empty. **The owner's observation
there: after a puff the idle calms, every time, for seconds to
minutes** (S2, S1): **on the captures since 24/9 no calm follows 3's
deepest strokes** beyond a swell's ordinary fall (S2, *After a puff the
idle calms*); at that stop the display read 3 from −26 to −3 % in two
minutes after 16:51:37.

**Before those** (10/12 night, `66`): **Step 2's captured
drive, `step2`**, by the protocol with `first2`'s groups (VCDS 014 003
004), on adaptations Step 2 had reset — **its prediction: H22's
`grade=` met, `a032_idle_after+` not shown** (`plan.md`, *After a
change*): 032 from zero to −3.1 / +7.0 %, as the first drive after
4/12's reset (−3.1 / +2.3); the drives after it read −6.3 and −5.5, back
in the band (C27 stays settled, *Last done*);
**004 held at the pulls** (13.37–13.86 V, a few tenths under part
load) and **G42 read the outside air there** (7.5–10.5 °C), **the
meter low through the first nine pulls (to 03:11) and high from the
tenth (03:15:35; 003 to 79–88 g/s, *the owner* saw 80+ at the last
ones), at the same 7.5–10.5 °C** — **C35, warm air at the meter,
settled** (H23); `changecheck.py`'s median of the pulls' seconds (157)
had read it low, the long early pulls outvoting the short late ones,
and `check` now prints the state pull by pull; **the stop after twenty
pulls**, 26.5 minutes: 3 at −10 to −16 % with one swell to −23 %, the
grade 61, no better after a restart; **after a calm five-minute drive,
six minutes on 3's floor** (−7 to −10 %, graded 37–48) — *the owner's
question* why, read in S1, *After high revs*; **1 at −10 to −14 % for
the stop's first two minutes**, new (watched); **014 zero at every
standing idle with its detection on** — the reset's, not the engine's
(S3, *the owner's question*); 3 less 2 at a light pedal −27 %, below
every capture (watched); the fault memory empty, the lamp only at the
two key-ons. **Before it, the same night** (*the owner*): **Step 2,
the earth point by the ECU renewed**, ahead of `first2` and `first3` —
the small connector's wire corroded black and too short to cut back,
the large one's cut back to clean copper, new rings crimped and
heat-shrunk; the drop not measured; 032 and 055 at zero after it, the
fault memory empty, 098 done. The same evening **the light switch
renewed** and **water found in the ECU's bay**, part of Step 2's
repair, not a symptom (H22, *Water in the ECU's bay*).

**Before it** (`idle-log.md`): **`first1`, 8/12 late evening** (`65`),
the first of three captured drives with nothing changed and the first
after the owner cleaned and sealed the throttle body's plug — **H0's
prediction met, H8's not shown**; the stop the third calmest of 37,
one five-minute swell; **4 at +8 % over the stop, above every capture
since 24/9** (one drive: watched); 014 91 % on 3, 3.2 a minute; **014's
load 33.5 %, the highest at a warm idle** (part of S3, *the owner*,
9/12); full throttle low for the third drive running; 032 −1.6 / +6.3
cold → −2.3 / +4.7; the fault memory empty. **Before it, the same
afternoon, Step 1's captured drive** (`63`–`64`) after the garage's
timing belt, tensioner, idler, water pump, ribbed belt and **new
alternator** (the timing found right): the common part and the grade
unmoved, H24 settled; the stop the calmest start on record, then 3 in
one swell from the 10th to the 25th minute; the charging 13.56 V with
the lights and heaters (26/9: 12.72). **Before that, the earth point C
in the engine bay renewed** (4/12): 004's gap to the battery as before,
032's idle cell back in its band on the third drive (7/12).

**The review of 10/12** (*the owner's request*: everything read
again, the next steps by return): **`roi-plan.md`** — cylinder 3's part
is inside the engine, at one of 3's valves most likely; not fuel short
on 3, measured (above; *15/12: 3 answers extra fuel after all — not
proof of fuel short at the valve*); the best return is **one session with the upper
intake off** (the plugs, a leak-down with 3 first, the borescope with
3's valves open, a soak of 3's chamber and inlet port, the leak-down
again), with a vacuum gauge and a pulse pickup through a swell before
it at next to no cost; the closures in `refuted.md` read again and
agreed with. A proposal: nothing of it is in `plan.md` until the owner
puts it there — **but for the soak, which is `plan.md` Step 3 since
10/12 evening** (repair A, with no reading before it, *the owner*).

**What 3's level stretches tell apart** (10/12 evening, *agreed with
the owner*; S1, *What the level states tell apart*): 3 runs level for
minutes after every swell's fall and once for 32 minutes (`58`), 014
agreeing — so the fault is one that moves (deposit at a seat's edge, a
stem), not one that is fixed (a burnt seat face, worn rings, a weep,
oil down a stem); floor and swell are one mechanism. The ranking's
order is kept; the review's odds moved with it (`roi-plan.md`).

**Next** (`plan.md`; *the owner*: only confirmed steps, 12/12):
**the next image, `fuel34b-adv8-swing6-throttle-gate-wot`**
(*the owner*, 17/12 evening; `plan.md` Part 1, *Next*; built and
verified at the desk, 218 cells, SHA-256 `e16cf98e…3d82`): the image in the ECU with **the
fuel factor on 3 and 4 alone at 134** — after the loop 3 and 4
+2.3 %, 1 and 2 −2.3 %, the pairs fed alike as on `78` at three
fifths of its step, 3 above today's +1.8 % — **misfire detection's
load gate at 26**, and **the spark's full-throttle corner**: nineteen
cells of the main spark map, up to 3° at 4,600–6,520 rpm, **each row
on the columns of load its own pulls read** (120–150 to 5,600 rpm,
110–140 above; `A6` stands at 137–141 to 5,500 rpm and at 121 above
6,000, not at the 120–128 the corner was first laid out for — the
audit's A011.2) — **+2.25 / +3.0 / +2.9 / +1.5° at 4,500 / 5,000 /
5,500 / 6,000 rpm and over: `81`'s spark to 5,500 rpm and 2° under it
above. Moved there on the owner's word, 17/12 night, before the
write** (as first built it gave +1.1 / +2.0 / +2.4 / +1.6° and was
left so for a few hours as the cautious half; the audit asked that
the cells not be raised; `plan.md` Part 2, *The spark at the top*).
**The audit
(A011.3) advises the fuel split and the gate first and the corner
apart; the owner keeps it in this image** (17/12 night) — with it
cylinder 1 loses its factor at full load too (about 3 % of its fuel
there, if the factor runs there), so 1 is read by name on 020. **One
captured drive by the protocol**: the wheel relearnt on the way out
with 204 logged until its band's digit stands, then **VCDS 014 003
020**, five pulls from 3,000 rpm, two of them to about 6,300, the
warm stop, **two minutes of 202 203 204 in the same idle to name the
cylinders — no injector unplugged**; 020 with the pulls of every
captured drive after it until two have read the rule. **How each is
read was made exhaustive before the write** (A011.4–6): the fuel on
the stop's first 25 minutes against `85`'s first 25 (1 +8.2, 3 +1.0,
4 +1.7, 2 −10.8 %; pair 2/3 7.1 and pair 1/4 1.4 weak strokes a
thousand) — against, stays or undecided; the spark on 020 by the
bus' throttle, each cylinder's largest retard and repeats beside the
mean; the gate by exposure over two drives. **No further drive on the
image in the ECU is asked for** (*the owner*): the morning's drive
is dropped, and the factor standing still is read on 006 after the
write. The fuel trades 2's
shortage for a smaller one on 1; **a
factor for each cylinder, which trades nothing, fits the loop's own
bytes but is a change to the ECU's code** (`ecu/README.md`, *A factor
for each cylinder*) and stays behind it. **The record of the step
before**:
**the ECU's throttle model fitted to the throttle body of 2/10,
built at the desk 16/12 night** (*the owner*, 16/12: the new body
stays, the map is brought to it): **the misfit reads as an angle,
the same at every engine speed** — where the throttle reads 30° the
engine takes the air the model holds at 21° — so five columns of the
model are read at the body's own angles, checked on two drives held
out and on two halves of the logs (H23, *The model fitted*;
`plan.md` Part 2, *The throttle model's fit*); **`alt2` and `alt3`,
held out, both fit it** (16/12 night; H23, *`alt2` and `alt3`
read*); **then one image — the lambda controller's smaller
swing and that fit together** (*the owner's decision*, 16/12 evening;
`plan.md` Part 2, *One image or two*: each half read on its own
gauge, dropping one is the image with the other alone) — the swing's
cells built 16/12 at *the owner's* word, **its rule his of 16/12
evening: the data first** — the detrended spread of 033.1 and 2 no
worse decide, the seat only on his outright word; **"2 worse"
written again the same evening**: 2's level over the stop under
−20.4 % (`alt1`'s −13.7 less its gap to `81`'s −7.0, which stands in
for `alt2`'s: `alt2` had no stop), or a stored P0302 — one captured drive by the protocol, 014 033 003, with
032 055 006 before and after, three minutes of 033 alone and the cut
of 4 at the stop's end (`plan.md` Part 1, *Next*; the swing's
`--expect` in Part 2, *After a change*); the day of the write his.
**138 stays in it for now** (*the owner*, 16/12 night, after S1,
*134 against 138, state for state*: 134 read no better for 2 in
either state of the pair). **He waited for the image of both** (*the
owner*, 16/12 night; the swing alone was not written): the write
after his return, `alt2` and `alt3` read against the fit first. **The swing's size in it:
6 / 20** (*the owner*, 16/12 night — `fuel134-adv8-swing6-throttle`;
the first recipe's prediction, 8 / 28, lies between its own "met"
line and the lowest stop on record; S1, *What sets the cycle*: the ramp sets the
swing's height, the gas's time to the probe its period, and no map
raises the frequency; `plan.md` Part 2, *A larger step, asked*).
**What the swing is expected to do, and not** (his question the same
night; S1, *2 and 3 by the fuel command*): 2's weak strokes sit in
the loop's lean band as 3's do, 2's level does not follow fuel — a
tenth of the pair's weak strokes at the most, nothing for the level;
the swing over the original's fuel was weighed and is not proposed
(`plan.md` Part 2, *What the swing can take, said plainly*). **Step 4,
the meter's plug measured from behind, dropped** (*the owner*, 16/12:
the low state is the ECU's cap, `refuted.md` C38). **Before that**:
**`fuel134-adv8.bin` stays** (read 15/12 night, *Last done*; kept by
the seat, the rule written before it) — **its days read on the
display**, the MFD back in; **cylinder 2 watched on it** (P0302 of
16/12 cleared by the owner on arriving; **not returned on `alt1`**,
whose stop the cut named: 2 took 69 of 014's 91 rises there; 134
only if it returns with the lamp lit; any return said to him —
A008.3); the owner's word, if the seat changes
over days, drops it for `fuel134.bin` alone (`plan.md` Part 1,
*Then*). **The record of the step before**: `fuel134-adv8`, 138 back
with the spark 8 steps earlier — 138 by the rule written before
`fuel134b` (2 under −10 % at 134, its extra relative fuel not
preventing it) and **kept as the fuel image** (*the owner*, 15/12
night); **the repeat of 138 alone and the step at 4 left out**, the
spark for finer steps at the idle, **dropped if the seat dislikes it
whatever IdleHealth says** (the audit's A003.1 proposed the repeat
first, then 4): one baseline, `79`, so the drive reads the spark's own
figures and the seat — the seat's word before any figure, the queues
and the stop apart — and not whether the spark moved the fault
(Part 2, *`fuel134-adv8`*, its prediction written: the advance about
8.6°, the fuel about 0.97 l/h, the slow swing about 4.7 as on `72`,
IdleHealth about 35–42); if dropped, `fuel134.bin` alone, 138's second
drive; the cut of 4
at the end of the stop. **Meanwhile**: the lambda loop — **found in
the ECU's code 16/12** (the audit's A006.2, every address read again
in our own disassembler; `ecu/README.md`, *The lambda controller*): a
switching controller, a jump and a ramp from two small maps, a wait
from a bias map the rear loop also moves; **`loop1` read 16/12** (VCDS 006 with 003 through a 25-minute warm
stop; `plan.md` Part 2, *Where the idle sits on the gain maps*): the
maps' load `A6` at **27–33** through the whole stop, D rebuilt from
006.4's altitude factor (−35.2 %, `C00D` 83) and the intake air, 5 of
2,728 samples refused — so the idle runs on the maps' first two cells,
10 / 34 effective, and **the recipe for a smaller swing is those cells
of each map, 11 → 8 and 35 → 28 — built 16/12 as
`fuel134-adv8-swing`** (`ecu/m59img.py`; at *the owner's* word); **the altitude factor, traced the same day** (*the owner's* session of
its own; *What is known*, above; H23): it is learnt from the meter's
load against a throttle model inside a throttle window, 0.90 at every
reset and 0.60–0.65 after minutes of part-throttle driving since the
throttle body of 2/10, and it sets the cap that makes the meter's "low
state" — **its other readers traced the same day** (H23, *What the factor
reaches*), and **`alt1` read it through a drive** (H23, *`alt1` read*); the two
throttle bodies compared on the bench and the kept original refitted
for one captured drive **stay a proposal** (`roi-plan.md`, *The review
of 16/12*) unless the factor is shown to reach the idle (*the owner*,
16/12 — by the trace, he said: it found a path in the code and no
effect in the data, so they stay there); **the recipe for the swing**: in one image with the throttle model's fit (*the owner*, 16/12 evening; until then it went alone) — **the spark stays at +8** (*the owner*, 16/12: +10 and
+12 declined, `plan.md` *`fuel134-adv8`*); a
richer mean and a three-level fuel factor behind it (Part 2, *The
lambda loop in the code*) — **measured before** (S1, *The
swing measured*): a period of 1.2–1.5 s, about ±1.5 %; on the
original's maps a third of 3's weak strokes in its lean part, a
scenario of about 14 % fewer on 3 if only that part ran at the
middle's rate, and on the same assumption about 8–9 % for half the
swing and about 15 % for a mean 1 % richer — conditional estimates,
none for 2 on the fuel images or for the seat (A004.1); 2 and 3 are
tracked apart on every stop from now on. The order before (15/12, with an
independent review's): `fuel134b` (read), the fuel value settled by a
second drive, then the spark 4 steps earlier on it, and 8 only if 4
passes — `ecu9` (4 earlier on the original, *the owner's choice*
of 14/12 evening) superseded by 4 earlier on the fuel image. The 860 rpm idle (`idle860-z10.bin`, in the ECU until `fuel3`)
bought no calm for a seventh more fuel and a hotter stop, and
`stagez-10.bin` (`73`) stays to go back to — the exhaust's heat at 10
later sits badly with him. The spark mends nothing on 3; the series found later
spark calming the slow swing he feels at a cost in fuel, `74` that a
steeper spark trades the slow swing for a faster one he feels worse,
`75` that a faster idle changes neither. `ecu4` (4 earlier) not run.
`first3` (014 003 020 in the low state) left the plan 17/12 — the
low state was the cap, gone with the fit; **`calm1`** (11/12, *the owner*), later,
no date — a gentle drive under 3,000 rpm with no pulls and a 25-minute
warm stop, VCDS 014 001 003 and the capture: whether a stop swells
without pulls before it (S1, *After the pulls and after a calm
drive*); **Step 3, repair
A — the cleaner soaked in 3's and 4's chambers and inlet ports through
the plug holes, the upper intake off, with a BG EPR oil flush, in the
spring** (*the owner*, 10/12 evening, in place of the cleaner drawn in
through a vacuum hose; no reading before it). The routine and every test kept for
later: *The plan, the routine, and what is kept for later*, at the end
of this file.

---

## The symptoms

### S1. Unsettled idle — engine speed fluctuates

*Condensed 2/12/2026 at the owner's request; every reading, session table
and argument as they stood is in `git show fc201d5:docs/engine-health/open.md`,
under the same headings. The captures' figures are `captures.csv`
(`tools/changecheck.py`), the display's drives `display.csv`, the days
`idle-log.md`.*

**What is seen.** Every few seconds the idle dips by 20–45 rpm and
recovers in about a quarter of a second; the larger dips are felt as a
slight jerk in the seat and heard (*owner*, 23/10), and at a calm warm
stop as frequent small shudders (12/11, `IdleHealth` 35–40: the common
part's steps on all four, not 3's misfires). In calmer stretches the
engine speed drops a little and holds (*owner*, by ear, 25/10).
After a puff from the exhaust the idle calms for seconds to minutes,
every time (*owner*, 10/12; S2, *After a puff the idle calms*: on the
captures since 24/9 no calm follows 3's deepest strokes beyond a
swell's ordinary end).

**How it is measured.** `IdleHealth` on 0x604 grades one firing against
the next, the mean step in rpm × 50 (*owner's decision*, 12/10); lower is
calmer; `tools/idledips.py --roughness` gives it from a capture. **A
reading without the oil temperature beside it compares with nothing**,
and since 23/10 only the everyday state is read. Fresh adaptations are
not shown to read calmer or rougher (`refuted.md` C19).

**What `IdleHealth` is made of** (17/11; `idlehealth-parts.svg`). Of a
typical warm grade of about 68: **about 8 the crank wheel's
alternation** (no combustion; every engine with this wheel); **about 22
cylinder 3's steady deficit and its weak strokes** (list B); **about 38
the common part** (list A), 2.6–3.2 rpm rms a stroke on all four, of
which about 4 is the bus's own measurement noise. 3 level would leave
about 38–46; the provider's gas gave 14–29 with 3 still short. The
calmest floor stops read 36–45, the old MAF 113.

**What one dip is worth.** 0x280 is recomputed once per 180° of crank,
so a dip is one cylinder's stroke (`docs/firmware/can-decoding.md` trap
5); a stroke that gives nothing costs 33–57 rpm, the typical dip is
20–22 — a partial burn. **The dip is the failed combustion itself**, the
recovery the idle governor. **How many strokes make a dip**: one weak
firing in 75 %, two in a row in 22 % (mostly on two cylinders), three
or more in 3 %; no repair changed the mix.

**Every session since the repairs** — the table of every capture and
display reading from 24/9 to 1/12 — is in git (the note above); its
reading is *From the beginning* and *Before and after each repair*,
below.

**From the beginning — every capture since 24/9, read again** (2/12,
the fifth research, *the owner's request*; re-read 9/12, the sixth;
`captures.csv`, each figure against the date with the stop's length,
the high revs before it and the oil held; scripts not kept).
- **The idle moved twice, both in the first three weeks**: **the MAF**
  (24/9: the grade 113 → 91, 4's weakness and the others' weak strokes
  halved) and **the plugs, leads and intake gasket** (10–12/10: 3's weak
  strokes 25–30 → 13 per 1000, 014's misfires about 10 → about 4 a
  minute, the common part 3.2 → 2.9 rpm rms, each p ≈ 0.01–0.02; the
  grade over minutes 2–10 of a warm stop from 73–95 to **45–70 since,
  median 61**, nineteen long stops to `65`).
- **Since 12/10 nothing moves with the date**: the grade over minutes
  2–10, 3's weak strokes, 014's misfires, 3's floor (−6.3 to −9.4 %,
  `58`'s −0.9 apart), the swell's depth (−16 to −24 %) and the common
  part are flat; **no repair since 12/10 stands out**, the four of 4–8/12
  included.
- **The time 3 spends in its swells** — the one figure that seemed to
  fall: 46 % of the long stops of 12–21/10, 28 % of 3–17/11's, **6–12 %
  on five of the seven long stops since 26/11, but `60` 42 % and `63`
  62 %**. *2/12, the fifth research*: on the fifteen long stops to 1/12
  it followed the day's mean temperature (about 1.4 points per °C, t
  3.3) and fell after high revs before the stop (t −5.7), the date
  adding nothing — read then as **the cold, not a deposit going**.
  **9/12, the sixth research — it does not hold out of sample**: on the
  four long stops since (`60`, `62`, `63`, `65`; the days' means from
  Open-Meteo, set to Ruzyně's record by their overlap) that fit puts
  `62` and `65` within it and **`60` and `63` 6 and 9 standard errors
  above it** — both cold days after many pulls, where it predicted 3–9 %.
  Over all nineteen long stops nothing stands: the temperature t 1.1,
  the high revs −1.3, the date alone −1.6 (*measured*, the same fit;
  scripts not kept). **So the time in swells is not predictable from
  anything measured**: since 26/11 it is mostly short with two long
  exceptions, not a slope; neither the cold nor a slow clean (H13) is
  shown, and the swell's day-to-day course stays unexplained.
- **The time 3 runs level** (10/12 night, *the owner's question*: were
  there no long calm stretches before?; *measured*: every capture since
  24/9, its warm standing idle in `swellscan.py`'s 30-s windows, oil 90
  °C and over, the A/C off, "level" 3 at −5 % and shallower against 1,
  2 and 4; an ad-hoc script, not kept). **Until 17/11 almost never**:
  on the fourteen captures with ten warm minutes or more 0–7 % of the
  time (four of them above 0: `32` 3, `51` 4, `53` 7, `54` 5 %), never
  more than a minute at a stretch — the two near-level minutes after a
  fall (*The swell's shape*) rarely fill a 30-s window above −5 %.
  **Since 26/11** on eight: `55` 9, `56` 1, `58` **84**, `60` 3, `62` 0,
  `63` 0, `65` 12, `66` 4 %; the longest stretch 1.5, 0.5, **32**, 0.5,
  0, 0, 3.5, 1.5 minutes. **More than chance** (a permutation test,
  before against since: p 0.02; without `58` 0.05) — **a small shift,
  not a cure**: the median goes from 0 to 3.5 %, `58` alone is large,
  and `63`, after the belt, had none. Read with H13's slow clean and
  H1's moving deposit: for both, weakly; it does not tell them apart,
  and the floor's depth and 014 have not moved with it.
 a longer stop
  reads calmer (about −6 points of grade per e-fold of its minutes, t
  −2.6); high revs before it read rougher (+2.6 per e-fold of seconds
  above 4,000 rpm, t 2.1); 3's weak strokes fall with the oil (−1.3 per
  1000 per °C, t −2.4), which vanishes on long stops.

**When S1 closes** (*the owner's decision*, 26/11 night): **with S3** —
when 014 counts nothing (*When S3 closes*), S1 closes the same day. No
healthy AQY's `IdleHealth` is known and some unevenness is this engine's
own (H0), so `IdleHealth` and `cylscan.py` are read and recorded beside
014 but neither is a mark; short of it, the owner may close S1 as
*acceptable, cause known*. *Until 26/11 the mark was `IdleHealth` under
30 warm over three drives; before 12/11 three marks of their own.* On
the overrun 014 reads `deaktiv.`, so a test there is by ear (*owner*,
28/10).

**Load smooths it.** Every consumer at idle makes the ECU open up the
air and the idle calms (loads off about 100, every load on about 50,
19/10); a higher idle speed does not (`refuted.md` D9). **What fails
answers to the charge a stroke**, not to air flow, speed or volts: one
cylinder runs at the edge of stable combustion at the idle's charge
(*reasoned*). With the A/C on the ECU sets the learnt idle air aside and
corrects live; the A/C calms most. **Load by load, in figures** (12/12, `53`'s
loads, each about 45 s, three rounds; *measured*, an ad-hoc script on
`cylscan` and 0x280 b7, not kept): with nothing on b7 19.7 and 3 at
−10.5 % (10.3 weak strokes per 1000); the rear window heater b7 22.9,
3 −15.8 % (12.1); main beam 24.4, −13.7 % (7.0); the blower on 3–4
21.8, −11.0 % (10.6); **the A/C 40.9 — twice the charge — 3 −7.9 %
(6.7), 4 −8.0 % beside it**. So the electrical loads raise the charge
by a tenth to a fifth and 3 does no better (within the stop's swell),
and only the A/C reaches the charge where 3's weak strokes thin — a
charge no spark map can make at idle (`roi-plan.md`, *Stage Z*): the
A/C's calm may be its charge or its mode, not told apart.

**Temperature.** Roughest cold, calmest hot, every session (*general*:
every engine). **The cold idle has come down since 21/10** (*owner*);
**warm oil alone does not bring the calm idle, driving does** — warmed
at idle the grade stops at about 90–110 (*owner's reading*: the chambers
carry something a working drive clears, H13, H18).

**What comes before a dip, and what a dip is** (`dipcontext.py`,
`dipshape.py`). The ECU has trimmed the charge about 1 % just before a
dip — the governor answering a small overshoot (*Around a weak stroke*);
the dips ride the idle loop's 0.8 Hz swing (the lambda controller's 1.2
s). **A steady pattern over the cylinders, apart from the dips**: the
split of the grade above. **The radiator fan's cycle** (coolant 92–100.5
°C every 74–90 s) moves the grade a little through b7, and does not pick
3.

**Around a weak stroke, by cylinder** (29/11; `tools/weakcontext.py`;
every warm standing idle `19`–`55`, 2,321 weak strokes on 3 and 1,448 on
the others against 39,104 control moments, VCDS from 41 logs).

![Around a weak stroke](weak-stroke-context.svg)

- **Nothing moves in the seconds before**: not 3's own strokes, the air,
  the throttle, the idle regulator, the lambda controller, the probe or
  the advance; only a background of a charge a few tenths of a per cent
  smaller, as much after as before.
- **One cycle before, the engine runs a little fast and the ECU takes
  torque away** (2.8 rpm over the controls 0.1 s before, in 26 of 28
  captures; the injection 0.5 % down) — the "1 % less injection" of
  10/10.
- **The stroke after a strong one is weaker, on every cylinder**: the
  advance follows engine speed at once, −0.20° per rpm, so an overshoot
  takes spark away three or four strokes later; 3 is the one that fails
  because it sits nearest its edge.
- **After: the ECU catches it at once** (+1° of advance in 0.3 s, speed
  back within 0.3 s). 3's weak strokes and the others' look the same.
  So 3's cause is read over minutes, in the floor and the swell, not in
  the seconds before a stroke.

**Charge or burn — 3 against the spark** (12/12, at the owner's
question before the spark series; scratch scripts over every capture and log, not
kept as tools). Whether 3's weakness follows a late spark (a slow burn
that earlier spark would help) or the size of the charge:
- **014 does not come at less spark.** 1,308 episodes (the counter from
  0 to its 12–17) in 62 logs holding 014 and 003. At a standing idle
  (934 in 41 logs) the advance 2–8 s before a rise stood **+0.5°
  above** that log's idle mean (± 0.06), not below. 1 s samples and the
  governor advancing after every dip bias this upward, so it says only
  that no lack of spark precedes them.
- **Off idle 014 is not 3's.** 362 of the 1,308 while driving, at
  1,000–3,000 rpm and 9–27°, most as the pedal lifts (014's load 34 →
  23 % at the rise); above 3,000 rpm almost none (9 in 3.0 hours).
  **Named by `drivescan.py --vcds`** (80 logs, 3,078 rises, each against
  the same pick 5 s before and after): at a standing idle 3 has 66 % of
  the rises against 47 % of the controls, **moving to 1,200 rpm 60 %
  against 42 %** — but at 1,200–2,820 rpm 28 % against 27 % (b7 under
  45) and 35 % against 35 % (b7 45 and over), the weakest stroke no
  deeper than the controls'. **3's misfires are the idle's and the
  crawl's, under 1,200 rpm**, where the spark is the idle's; what 014
  counts above is spread as chance spreads it — the pedal lifting, not
  a cylinder. Whether it is the low spark or the low speed that keeps
  them under 1,200 rpm, these data cannot tell: the two rise together.
- **The bus already said it** (*Off idle*, A, above): at a light pedal
  at 1,150–1,600 rpm (b7 20, the spark far earlier than at idle) 3 is a
  fifth to a quarter of a stroke under 2, as at idle; at the same speed
  at part load (b7 62) 3–5 %. **The deficit follows the load, not the
  spark.**
- **Stroke by stroke** (276,000 strokes a cylinder, 41 captures): each
  stroke's step against engine speed 2–6 strokes before it, where the
  governor's spark acts (−0.2° per rpm), is about **11–17 % steeper on
  3** than on 1 and 4 (35–37 of 41 captures). But 1 and 4 differ from
  each other by as much (a slot sees a quarter of the one after it,
  `cylscan.OWN_SHARE`), and 3 is steeper still against speed 10–14
  strokes before, where the spark has long been caught — **3 answers
  everything more, near its edge; nothing spark-specific shows.**
- **Stage Z** (`67`): 3° later and 3 no worse — its calmest stop.

*Reasoned*: a slow or late burn would make 3 lose most at the latest
spark and recover with earlier; nothing measured does, though 3's
outright misfires stay under 1,200 rpm, where the spark is lowest. What lifts 3 is a
larger, denser charge at the same speed (and the A/C's: *Load smooths
it*), and its weak strokes sit in the lambda controller's lean half
(below) — a cylinder simply short of air would run richer and improve
there. **Both fit dilution**: a fixed amount of residual or leaked gas
that weighs less in a larger charge (H1's seat, H13's deposit holding
the valve off, the exhaust side), more than a burn that is merely slow.
Not a ranking change. **Read on the spark series** (14/12, *The spark series read*, below): 3's floor
flat with the spark — the slow burn settled against (`refuted.md` C37), a dilution not told from nothing.

**The lambda controller's swing and the weak strokes** (1/12;
`weakcontext.py --phase`; 23 logs of 15 captures). In the swing's lean
half 3 has **18.7 weak strokes per 1000 against 9.7 in the rich half**,
the others 3.2 against 1.6 — far outside chance (104 shifted controls);
the common part's spread only 4 % apart. The controller is already lean
when that stroke's fuel is injected. **The idle sits close to its lean
limit, 3 closest**; the mean is held at λ 1. **Split four ways**: the
effect is all at the lowest load (b7 21 and under; gone over 25; with
the A/C on 3 has no weak strokes); larger in the swell than on the
floor; everything weaker cold. *Reasoned*: a low-load, diluted, slow
burn on all four, most on 3; what raises dilution at the lowest load on
all four is the valve timing (the belt, H24, settled against 8/12: `refuted.md` C34) and the exhaust side, on 3
alone its seat (H1).

**The swing measured, and how much of the weak strokes it holds**
(15/12 night, *the owner's question* and the audit's A003.1; *measured*
unless marked; `weakcontext.py`'s `offsets`, `detrended` and
`phase_bins`, the bins below by the detrended controller value).
- **Its shape** (the three logs of 001 alone, 0.30 s a sample:
  `step3-1-warm`, `step6q-C`, `step6q-stop`, warm): a jump and a ramp
  — about **1.6 % a jump** and **about 0.8 % each 0.3 s** of ramp
  (about 2.6 %/s) — **a period of 1.2–1.5 s** (the autocorrelation's
  first peak), the half cycles' peaks **±1.4–1.6 %** (medians), ±2.3 to
  ±3.9 at the extremes; VCDS shows the controller in steps of 0.78 %.
  Every other log reads three groups, **one sample every 0.9 s — under
  the swing's own period**, so its period cannot be read there; its
  spread can: the detrended sd **1.14–1.38 % on every warm stop, the
  original's and the fuel images' alike** (`79` 1.33, `80` 1.38;
  `81`, the spark 8 earlier, 1.16 by `swingscan.py shape`) — no
  image moved the swing, as none touched the loop. The "±2–3 %" quoted
  until now was the extremes, not the cycle.
- **What sets the cycle** (16/12 night, *the owner's question*: a
  larger step, a higher frequency?; the three logs of 001 alone
  again, a scratch script — the period by a periodogram on the
  samples' own times, the half cycles by the detrended value's sign).
  *Measured*: **the period 1.32, 1.25 and 1.62 s; the mean half cycle
  0.68, 0.70 and 0.76 s, and uneven** — of one, two, three and four
  samples of 0.3 s in 8 / 62 / 25 / 5 %, 18 / 49 / 23 / 6 % and
  7 / 44 / 37 / 11 % of the half cycles. *Read in the code*
  (`ecu/README.md`, *The lambda controller*, *The hold after a
  crossing*): after every accepted crossing the probe is not read for
  about 53 updates at the idle. *Reasoned* (the same place, *The cycle
  at the idle*; the update's period, 10–12 ms, is inferred from the
  ramp's measured rate and not read): the hold is about 0.55–0.65 s,
  the half cycles are longer and uneven, so **the cycle runs on the
  time the gas takes to reach the probe, about 0.6 s at the idle, and
  not on the hold**; then **the swing's height is the ramp × that
  time, whatever the jump, and the jump over the ramp sets only the
  period** (half cycle = twice the gas's time less jump / ramp). **A
  higher frequency is not to be had from a map**: at the factory's
  gains the half cycle is already within a tenth of the gas's own
  time. **A smaller swing is**: both gains lower in one ratio — the
  swing smaller by the ramp's ratio, the period as it was
  (`plan.md` Part 2, *A larger step, asked*).
- **On `79` and `80`, named by the cut** (A003.1): each stop alone is
  too thin to read — 3's weak strokes 5 lean against 5 rich on `79`, 5
  against 2 on `80`; 2's 11 against 5 and 4 against 0 — and split by
  the stop's state (the lower of 2 and 3 minute by minute) the cells
  hold 0–5 strokes: **inconclusive, left so**. **Pooled**: all four
  **4.9 against 1.8 per 1000** (37/7,583, 15/8,214), ratio 2.7, none of
  104 shifted controls as high; **2 3.3 ×** (15/1,896, 5/2,052; one of
  104); **3 1.55 ×** (10/1,898, 7/2,059; 15 of 104 — not shown); 1 and
  4 together 4.3 × on 12 and 3 strokes. The lean half still doubles the
  weak strokes on the fuel images, at a third of the original's rate.
- **Dose by the controller's value** (14 captures `29`–`56` on
  `cylscan.py`'s names and the original's maps, 3 against the others;
  per 1000 strokes, the detrended controller ≤ −2 / −2…−1 / −1…−0.3 /
  ±0.3 / +0.3…+1 / +1…+2 / ≥ +2 %): **3: 12.7 / 19.6 / 14.3 / 11.1 /
  10.5 / 10.2 / 5.1** (9/707, 85/4,329 … 47/4,622, 3/592); **the
  others: 0.9 / 3.5 / 2.8 / 2.6 / 2.1 / 1.5 / 2.8**; on `79`–`80`, 2 and
  3 together 3.9 / 7.3 / 8.1 / 4.9 / 4.1 / 3.0 / 0. **Steep on the lean
  side, flat on the rich for 3** — at +1…+2 % 3 still has 10 a
  thousand, its floor; the others fall about evenly across the cycle.
  The deepest lean bin is lower for every group (a few strokes);
  *reasoned*: excursions that far are the loop answering a disturbance
  (purge vapour, a transient) — the controller lean while the mixture
  is not — so the controller's value reads the mixture only inside the
  ordinary cycle.
- **What a change to the loop could take — scenarios, not
  predictions** (*reasoned*; worded so after the audit's A004.1,
  accepted: until then "the ceiling of anything the loop can do").
  **Observed**: on the original's maps the cycle's lean part (≤ −1 %)
  holds **24 % of 3's strokes and 34 % of its weak ones** (94 of 272).
  **Scenario**: if only those bins ran at the middle bin's rate (11.1
  per 1000), about 38 fewer — **about 14 % of 3's weak strokes**, a
  twentieth of the others'. It is not a ceiling: a changed controller
  may move the other bins' rates too, and a phase association does not
  show how the engine answers a change of the loop. On the same
  assumption (the rate follows the controller's value at the stroke),
  **a swing half as large** about 8–9 % fewer on 3 (the convex lean
  side) and the others' about unchanged; **a mean 1 % richer** about
  15 % on 3 and on the others, extrapolated past the measured rich
  side. **None of these speaks for 2 on the fuel images, where its
  lean/rich ratio is the largest (3.3 ×, 15 against 5 strokes), nor
  for the seat.** 2's ratio against 3's on `79`–`80`: z +1.04 on the
  log scale (Poisson errors, `swingscan.ratio_z`) — not shown to
  differ; 2 and 3 are reported apart on every comparable stop
  (`plan.md`, *`fuel134-adv8`*). What stays from the dose: the lean
  half's doubling, and 3's rate of about 10 a thousand at the cycle's
  richest. Not a ranking change. **Reproduced by `tools/swingscan.py`**
  (`shape`, `dose`, `phase`; the bins, the alignment and `scenario()`
  in its docstring).
- **The ECU's own command, off the bus** (16/12, the audit's A006.1,
  accepted; `swingscan.py command`, *measured*): 0x480's counter
  carries the fuel the ECU commanded, one or two injections an update
  (the injections inferred agree with the strokes counted from engine
  speed to a dozen in 41,000), and follows 033.1 at r 0.65–0.68. Each
  warm stroke is put by the counter per injection over 300 ms ending
  50 ms before it — **a window that holds the stroke's own injection**
  — against the 4 s before: low ≤ −1 %, high ≥ +1 %. **`81`, to the
  padded cut mask**: 3 **51/2,782 low, 31/4,455 middle, 13/2,809 high
  (18.3 / 7.0 / 4.6 a thousand, ×4.0)**, 2 18/26/7 (×2.6), 1 ×1.0, 4
  ×0.3; in every third of the stop and at both loads. `79` 3 ×1.4 (not
  shown, the minute bootstrap 0.6–2.2), 2 ×2.3; `80` 3 ×3.0, 2 ×2.2.
  **Nine long stops on the factory's fuel** (every named run of at
  least 1,500 s on `58`, `60`, `63`, `65`, `69`, `72`–`75`, `cylscan.py`'s
  names; `70`, whose longest run is 523 s, is not among them;
  `swingscan.py command --min-seconds 1500` prints the runs and their
  pool, A007.4) pooled: **3 581/26,139, 867/48,179, 332/25,065 —
  22.2 / 18.0 / 13.3 (×1.7), 1 and 4 5.3 / 4.6 / 3.5 (×1.5)** — mild
  and on all four. **Two references, two answers** (A007.1): against
  the factory's fuel `81`'s high band is what differs (3 at 4.6 against
  13.3; its low band 18.3 against 22.2); **against `79`, the same 138
  and the same mask, the low band is** — 3 18/2,927 low, 25/5,270
  middle, 13/3,018 high (6.1 / 4.7 / 4.3) against `81`'s 18.3 / 7.0 /
  4.6, the low band ×3.0 (the auditor's first 1,500 s ×2.7, ×2.6
  weighted by minute and load), its deep weak strokes (≥ 15 rpm) 9
  against 21; 2's low band fell (27/2,947 against 18/2,784, deep 4
  against 6). *Reasoned*: 138 brought all three of 3's bands down on
  `79`, and between `79` and `81` — the spark 8 steps earlier, the air
  mass meter's high state against its low, about 10 % less air — 3's
  low band went back to about the factory's; one stop each cannot say
  which of those did it. The low/high ratio within `81` (×4.0) and the
  ratio between drives (×3.0 in the low band) are different questions.
  **Not a prediction**: the low
  band at the middle's rate would leave 63 of `81`'s 95 on 3 and 49 of
  2's 51 — an association within one stop, which a change of the loop
  may not reproduce (A006.1); the counter is the mean of every
  cylinder's injections in the window, not 3's own, and a command, not
  a delivered mass or a lambda.

**Every stroke named: one weak cylinder, and it is 3** (12/11, the third
research; `tools/cylscan.py`; *Naming the cylinder*). Per cent of one
stroke's work against the four's mean, warm:

| captures | 1 | 3 | 4 | 2 | 3's weak per 1000 |
|---|---|---|---|---|---|
| `19` (24/9, the old MAF) | +8 | **−13** | −11 | +16 | 26 |
| `24`–`39` (24/9–18/10) | +4 to +13 | **−10 to −20** | −7 to +3 | +1 to +13 | 6–37 |
| `40`–`54` (21/10–17/11) | +2 to +7 | **−9 to −16** | −3 to +4 | +3 to +10 | 1–22 (the gas 1) |
| `55`–`62` (26/11–2/12) | −2 to +10 | **−7 to −16; `58` −3** | −9 to +4 | −2 to +14 | 4–30 |
| `63`–`64` (8/12, after the belt) | +4 to +9 | **−15 to −19** | +2 to +4 | +2 to +12 | 20–28 |
| `65` (8/12 late evening, `first1`) | −3 to 0 | **−9 to −11** | **+7 to +8** | −3 to +1 | 13 |
| `66` (10/12, `step2`, the ECU reset) | +2 to +7 | **−8.5 to −15** | −2 to +2 | +4 to +10 | 7–16 |
| `69` (13/12, `ecu2b`, Stage Z 4) | +1 to +10 | **−1 to −23** | −5 to +3 | −7 to +14 | 12 |
| `74` (14/12, `ecu7`, the steep spark), the warm stop | +4 to +10 | **−6 to −23** | −6 to +5 | +4 to +16 | **40** |
| `75` (14/12, `ecu8`, the idle at 860), the warm stop | +1.5 to +7 | **−7 to −20** | **−16 to +2** | +11 to +20 | 21 |
| `79` (15/12, `fuel134`: 1, 3, 4 fed, 2 −5.5 %), the warm stop, **named by the cut of 4** | +6 to +11.5 | **−14.5 to +5** | −0 to +8 | **−2 to −15** | 4.7 (2: **6.4**) |
| `81` (15/12 night, `fuel134-adv8`: `79`'s fuel, the spark 8 steps earlier), the warm stop, **named by the cut of 4** | +3.5 to +11.3 | **−2.8 to −8.1** | +1.5 to +6.7 | **−1.1 to −11.9** | 8.9 (2: **5.2**) |
| `82` (16/12, `alt1`: the same image a day on, the adaptations learnt, a full tank), the 57-minute warm stop, **named by the cut of 4** | +3.9 to +14.8 | **−3.1 to +1.8** | −7.8 to +3.7 | **+0.9 to −17.4** | 3.8 (2: **4.0**) |

- **Cylinder 3 is the weak one in every warm idle on record**, from
  24/9, on three sets of plugs and of leads, two MAFs, both maps and
  both sets of injectors (August's short idles too, as far as seconds
  say) — **but for 32 minutes of `58`'s stop** (below). Cylinder 4 was
  weak on 24/9 and is level warm since early October; 2 and 1 give more
  than the mean — **but on `65`** (8/12 late evening) **4 gave the
  most**: about level for the stop's first eight minutes, then +7 to
  +15 % to its end while 2 fell from +8 to −5 %, the most in 3's swell
  (4 +15 with 3 −20); its level over the stop +8.2 %, above every
  capture since 24/9 (−9.4 to +4.8; `changecheck.py`); cold the same
  evening 4 at −24 %. One drive, predicted by nothing: watched. The
  names held (*Naming the cylinder*). *Until 12/11 this file read "3 and 4 weak"*: the crank
  wheel reads 1 and 4 low. **On `79`** (`fuel134`, 15/12) **2, given
  5.5 % less fuel than the mean, is the weak one for half the stop**
  (S1, *The fuel factor series, read by pair*, *`fuel134` read*) — the
  image's, not the engine's: the first warm idle on record where 3 is
  not the weakest over the stop.
- **3's deficit is there in every state** — cold, warm, with the A/C
  (−10 %, its weak strokes nearly gone) and on the provider's gas (−9 to
  −13 %, one weak stroke in 4,400): a load and an easy-burning gas take
  the misfires and leave the deficit. *Reasoned*: 3 gets or keeps less
  charge all the time, and that shortage puts it nearest the edge.
- **Cold, 4 is weak with 3** (weak strokes 3 > 4 > 1 > 2 — the
  borescope's order of deposit, 3 > 4 > 2 > 1, but for the last two);
  what the leads and the MAF cured was mostly 4's.
- **3's deficit moves over minutes, and falls in a step**: "a warm stop
  starts rough and settles" is 3's swell, not tied to the stop's first
  minutes; a cut, a load or nothing seen ends it (read again as a
  sawtooth, *The swell's shape*). The grade correlates −0.6 with 3's
  deficit window by window.
- **The small steps are on all four**: each cylinder's scatter about its
  own median is 3.5 rpm rms on 1 and 4, 4.2 on 3, 2.9 on 2 — the common
  part; the misfires 014 counts are not in it (S3).
- **What it does not say**: why 3 is short. Not its plug, lead or coil
  (each changed, 3 unchanged), not its injector (C29), not the lower
  gasket (C28). **Left for 3 alone: its valves, seats, guides and lifters
  (H1), the deposit (H13), coolant (H20), and last its injector's
  wiring (H4)** — against the wiring since 10/12, the mixture not
  moving with 3's deficit (*Thirty-two minutes level*).
- **Thirty-two minutes level** (1/12 night, `58`; nothing changed since
  `56`): after five pulls, the first six minutes as always (3 −14 to −20
  %); **then 3 came up within one minute and stayed level for 32
  minutes** — its floor −0.9 % (every capture since 24/9 −9.6 to −6.3),
  the floor's grade 36 (the lowest on record), 014's ten misfires there
  none of them 3's; 2 fell to −5 to −9 % as 3 rose; **the common part,
  the governor and the lambda controller did not move**. `56`'s 27
  minutes 20 hours earlier, the same −3.5 °C day, held 3 at −9.4 %.
  **The lambda controller through the step, in figures** (10/12, the
  review; 033 of `vcds-step8f-home-drive-014-020-033-2.csv`, each minute
  of the stop's standing idle; *measured*, an ad-hoc script, not kept):
  its mean **−0.49 %** over the five minutes with 3 at −14 to −19 %
  (−0.26 to −0.67 by the minute) and **−0.37 %** over the thirty after
  with 3 level (+0.02 to −0.64) — **no step**. Fuel short on one
  cylinder by the 14–19 % of a stroke it lost would lean the four's
  mean by a quarter of it, and the controller would stand about 3 %
  higher before the step than after (*reasoned*: lean of λ 1 the work
  follows the fuel); it stood 0.1 % lower. **The same on `65`** (001 of
  `vcds-first1-014-001-003.csv`): −0.15 to −0.38 % on 3's floor, −0.36,
  −0.33 and +0.57 in the three minutes of its swell (3 to −20 %, 014's
  rises 12, 11 and 13 a minute), −0.32 and −0.36 after its fall. **So
  3's deficit, from level through the floor to a swell, is not fuel
  short on 3** — not its injector's wire or driver (H4), nor unmetered
  air at 3 — but what 3 keeps of its charge and how it burns.
  **What the level states tell apart** (10/12 evening, *the owner's
  question*: why does 3 sometimes run level, and does that alone tell
  its hypotheses apart?; *reasoned* from the figures here, agreed with
  the owner). **3 has three states, not two**: **level** — about two
  minutes after every swell's fall (*The swell's shape*), eight minutes
  on 5/12, three on `65`, 32 on `58` — **its floor** (−6 to −9 %) and
  **its swell**; **a fall lands on level, not on the floor**, so the
  cycle is clean → the floor within minutes → the swell over minutes →
  clean at once. **Real, not a naming slip**: 014, which names its
  cylinders from the camshaft's sensor and not from this file's tools,
  put none of `58`'s ten misfires on the level stretch on 3, where it
  had put 34 of the 40 before it; the lambda controller's mean did not
  step. **What it weighs against**: anything fixed — a seat face burnt
  or worn, a worn guide, worn rings or one stuck in its groove (H13's
  ring form), a weep under the coolant's steady warm pressure (H20),
  oil down a stem drawn by the idle's steady vacuum (H18), the
  chamber's hard deposit as the floor's cause (the crust stayed where
  it was through the 32 minutes; inlet-valve deposit takes about 200
  hours to form, SAE 922263). None of them takes a half-hour break at a
  warm idle and is back the next day. The split read after 9/11 (H1: "a
  seat that leaks as a part makes the floor, a deposit the swell") falls
  with them, since the floor went too: **floor and swell are one
  mechanism in two degrees**. **What it leaves**: something that moves
  — a piece of deposit at a seat's edge (the lump at 3's inlet seat, H1
  with H13), which fits the fall in 30–45 s and the fouling over
  minutes best; a stem that drags and frees (S18 its extreme,
  `refuted.md` D10); last a tappet's sticking check ball, whose pump-up
  runs the swell's course backwards (INA). Between those three `58`
  says little. **Why `58` held 32 minutes, not two**: not known —
  nothing measured differed from `56` twenty hours before; what fits is
  a fall that shed more than usual, with what fouls the seat again
  missing for the rest of the stop and its source still there (`60`
  swelled again). **2's fall in the same minute** (+11 → −5 to −9 %) is
  about 3 points of arithmetic (each share is against the four's mean),
  the rest unexplained. **For the repair**: 3 can give a full stroke
  for half an hour warm, so its compression, seat faces and rings are
  sound in principle — the fault comes and goes, which `plan.md` Step 3
  (the soak) aims at; the odds in `roi-plan.md` moved with it (10/12
  evening, *with the owner*).
  **Not predicted, one drive: watched.** *The owner's reading*: partly
  the temperature and the cleaner (6t), or deposits going a little at a
  time (H13); a step within a minute fits deposit that moves (a flake,
  H1's and H13's shared form) better than a slow clean. **Since**: `60`
  (25 min) and `62` (11 min) held 3 at −6.5 and −9 % — not repeated,
  though `62`'s swells were few (*From the beginning*). **5/12** (the
  display only, "plan C", a restart after full pulls in 2nd): after
  swells to −20 to −25 %, **3 at −1 to −6.5 % for about eight minutes
  (01:07–01:15), 4 as low (−1 to −6.5), 2 at −1 to +6**, `IdleHealth`
  42–75, the day's calmest (*owner*: once 40); then 3 back at −12 to
  −14 — a shorter spell of `58`'s kind, the photographs every half
  minute or so, no capture to read its floor. **`65`** (8/12 late
  evening): 3 at −0.4 to −3.9 % for three minutes straight after its
  one swell, 2 at −5 % and 4 at +7 % beside it, then −6 to −8 again.
- **The outside air** (1/12; `weather.csv`, Praha-Ruzyně): raw, a colder
  day goes with a calmer idle, but the temperature and the captures'
  order go together (ρ −0.90); held for the order nothing is left beyond
  chance in the grade or the longest floor, and 1/12 gave a 2.5- and a
  32.5-minute floor at −3.5 °C; **nor, since 9/12, in the time in
  swells** (*From the beginning*).
- **The long view of 1 and 4** (26/11–8/12): 1 less 4 at a warm idle
  +7 to +18 % with the old leads, about +3 from the VW leads (21/10),
  **+12 on `55`**, back to +3.7 on `56` after the treated tanks ended —
  **4's spell of 22–30/11 came and went with the cleaner's tanks** (6t's
  reading), an idle matter only (off idle +3 to +4 throughout), a share
  without misfires. **`65`** (8/12, no cleaner in the tank): 1 less 4
  about −8, 4 the strongest over the stop — one drive, watched.
- **The idle over time**: the calmest minutes 25–33 throughout; the
  swells' depth flat since 12/10.
- **The fuel factor series, read by pair** (15/12, the cloud, on the
  whole of `76`–`78`; `pairscan.py`, `scatterscan.py`, `changecheck.py`
  `weak14` / `weak23`). The ECU's per-cylinder fuel factor moved fuel
  between cylinders three times (`plan.md`, *`fuel3`*, *`fuel13`*,
  *`fuel34`*), and **`cylscan.py`'s naming does not survive it**: it
  takes the strongest slot for 2, which holds on the original only. On
  `77` the 25-minute stop is unnamed (the strongest slot 1.0 rpm
  clear); on `78` the strongest slot jumps between the two slots of
  pair 2/3 in 13 of 52 half minutes — a turn of 360°, 1 and 4 named
  the other way round (the live monitor's "1↔4 flips") — and once,
  21.5 minutes in, onto a slot of 1/4 by 0.01 rpm (the "block 67"
  slip: every name one slot over, the values inflated). **The wheel
  names the pair, never the cylinder within it**, so the series is
  read by pair first. Weak strokes per 1000 of each pair's own, the
  longest warm stop:

  | capture | image | fed (beyond 1.0) | pair 1/4 | pair 2/3 | all four |
  |---|---|---|---|---|---|
  | `55`, `57`, `58`, `60`, `61`, `65`, `56` | the original | 1, 4 (+1.6 %) | 1.4, 8.4, 2.6, 4.1, 3.4, 1.6, 3.2 | 6.6, 14.9, 2.5, 9.7, 6.7, 6.5, 7.7 | — |
  | `70`, `72`, `73`, `75` | the spark images | 1, 4 | 6.9, 2.7, 6.1, 6.3 | 12.4, 9.9, 8.3, 10.6 | — |
  | `76` | `fuel3` | 3 (+15.6 %) | **11.8** | **1.5** | 6.6 |
  | `77` | `fuel13` | 1, 3 (+7.8 %) | **9.1** | **3.5** | 6.3 |
  | `78` | `fuel34` | 3, 4 (+7.8 %) | **7.0** | **2.1** | 4.6 |
  | `79` | `fuel134` | 1, 3, 4 (+1.8 %) | **1.45** | **5.5** | 3.5 |

  (`56`, `60`, `65`, `70`–`73`, `75`, `77` and `78` read "the phase
  disagrees" at another tracker setting: the default setting's figure,
  less certain. `56` to 3,460 s, before 8ah unplugged the meter: until
  15/12 it read 7.5 / 13.6 with the unplugged minutes in. "All four" is the longest stop's, the mean of the two
  pairs; until 15/12 it was the whole warm idle's, 7.7 and 6.6, beside
  the pairs' longest stop — an independent review.) **The same first
  24 minutes of the longest stop** (`pairscan.py --seconds 1440`; the
  review's table, matched here to the hundredth): `56` 3.40 / 8.26,
  `58` 2.82 / 3.66, `60` 4.29 / 9.51, `65` 1.73 / 7.11 against `76`
  11.92 / 1.52, `77` 9.20 / 3.40, `78` 7.17 / 2.20 — **every fuel
  image's 2/3 below all four originals and its 1/4 above all four**.
  **Against every capture since 24/9 whose pairs read** (21, back-filled
  into `captures.csv` 15/12 — the remap's, the original's, the spark
  images; 38 others have no clean overrun before the stop or a gap in
  it): 1/4 1.4–11.6 (`29`, the remap, 11.6), 2/3 2.5–17.1; `78` the
  16th and the 2nd of 21. `changecheck.py check 78 --before 58-66`:
  1/4 +0.7 and 2/3 −0.6 of the noise between drives (4.0 and 8.4 per
  1000) — **one drive passes no rule; the case rests on the three
  images together**, and a second drive on one image (*reasoned*). **Pair 2/3 calmed on every image that fed 3** — below
  every original stop but `58` — and 3 swelled on none of the three
  warm stops (24.5, 25 and 26 minutes; on the original about 4 swells
  an hour). **Pair 1/4 went from the original's 1.4–8.4 to 11.8, 9.1
  and 7.0** — worse on every image that took the factory's factor away
  from 1 or 4 or both, least on `78`. **Within the pair** the names are
  a choice: `cylscan.py` names `78`'s weak one 4 (−9.7 %, 140 of 189
  weak strokes; 014's rises 1,020 of 1,116 on it) and the strong one 1
  (+8.9 %); **turned by 360° the weak one is 1, unfed, and the strong
  one 4, fed — and 2 and 3 swap with them**: a turn of the names moves
  both pairs at once, so 3's figures turn too (`76`: 3 −0.8 % on
  `cylscan.py`'s names, +12.8 % turned; 2 the other way). On `78`
  the weakest phase by its mean raw step is the same in all 52 half
  minutes (an independent review, 15/12): nothing changes places
  during the stop — what fails is `cylscan.py`'s rule that the
  strongest is 2. The small scatter
  (`scatterscan.py`, large dips out) put the fed cylinder calmest on
  `76` (3) and `77` (1); on `78` the calmest phase (2.93 rpm) is the
  strong one of 1/4 and the noisiest (3.97) its weak one. Read so,
  **every image left the unfed cylinder of 1/4 weak and made the fed
  one strong** — 4 −14 % unfed and 1 +3 % on `76`, 1 +13 % fed and 4
  −18 to −25 % on `77` (its short stops), 4 +9 % fed and 1 −10 % on
  `78` — **and the original, feeding both, kept 1/4 calm**: 1 and 4
  both need the factory's end-cylinder share (*reasoned*). **But this
  reading assumes what it would show**: the turn is chosen because the
  fed one should be calmest, so its being calmest is no evidence of the
  turn (an independent review, 15/12; the calm and rough phases of 1/4
  2.90 / 4.12 on `77`, 2.93 / 3.97 on `78`, alike either way). Read
  `cylscan.py`'s way, 4 stays weak fed or not and 1 strong fed or not,
  and the fuel moved 1 (`76` → `77`, +10 points) but not 4 — the
  factor acting on one cylinder of the pair and not the other.
  **`fuel134` was to tell the two apart** (`plan.md`, *`fuel134`*, chosen 15/12;
  read below, *`fuel134` read*: both need it):
  1, 3 and 4 fed; pair 1/4 back to the original's range if both need
  it, still about 7 per 1000 if 4's fault is not its fuel — **read
  without names**, since 1 and 4 get the same factor. **The independent
  review's other readings (15/12, not recomputed here)**: the weak
  phase of 1/4 against 033's instant correction, weak strokes per 1000
  where the controller takes fuel away / adds it — `76` 27.0 / 9.4,
  `77` 41.3 / 11.0, `78` 8.9 / 14.8 (`78`'s two outer groups 7 and 12
  strokes): the weak phase leaned on the controller's lean swing on
  `76` and `77` and not on `78`, a point against one and the same
  leaning mechanism on all three; and 014 on `78`, set to the bus,
  85 of 93 counts on that weak phase (shifted 3–11 s, about 51 %) —
  the ECU sees the same phase, not its name.
  **The grade**: 85 → 83 → 61 (the original's December stops 59);
  the seat "calm again, certainly no big shakes" on `78` (*owner*).
  **`fuel134` read** (`79`, 15/12, the cloud; `plan.md`, *`fuel134`*,
  *Read*). **The cut of 4 names the whole warm stop** (`cylscan.py`'s
  `KNOWN_CUTS`: the dead slot is 4, for the run, the count
  phase-locked; the strongest slot is 1, not 2, so the old rule would
  have named it one slot over) — **and the wheel agrees**: the halves
  `pairscan.py` reads as 1/4 are the slots the cut names 1 and 4, with
  no assumption about which is fed (`test_pairscan.py`, *Fuel134*). The
  whole stop (33 minutes, the cut's minute and a half left out):
  **1 +9.1 %, 4 +2.6 %, 3 −3.9 %, 2 −7.8 %** of a stroke; weak strokes
  per 1000 **1 1.3, 4 1.8, 3 4.7, 2 6.4**; **pair 1/4 1.45, the second
  lowest of 22, pair 2/3 5.5**. Minute by minute 3 sinks three times
  — minutes 3–5, 10–12 and 16–19 into the stop, to −12…−14.5 %, each
  over two to three minutes, the deepest half minute −15.0 % — and
  stands at −1…+5 % for the last ten minutes; **2 is the weak one
  whenever 3 is not**, −10 to −15 % for those last ten minutes, below
  every capture since 24/9 (the lowest until now −2.0). 014's 58 rises
  at the stop, by the cut's names: **3 32, 2 21, 4 4, 1 1** (55 % on 3
  — the weak one of the minute, 3 in its sinks and 2 after them).
  **So**: (i) **1 and 4 both need the factory's share** — fed together,
  pair 1/4 at 1.45 against 7.0–11.8 on the images that left one of
  them out and 1.4–8.4 on the original; the reading `cylscan.py`'s names
  gave `78` (4 weak fed or not) is not borne out — 4 at +2.6 % fed.
  (ii) **2 at −5.5 % is past its margin** — the owner's rich-2
  question answered: 2 held at −3.8 % (`77`, `78`) and not at −5.5 %.
  (iii) **3 at +1.8 % sinks again but not into a swell** — none at
  −15 % or deeper for a whole half minute (`swellscan.py`), against
  four an hour on the original; 3's floor −2.3 % (the original's
  −6.9). **Pair 2/3's 5.5 is 2's as much as 3's** — the reading the
  plan's *against* could not name. The grade **43, minutes 2–10 41
  — the calmest of 36 long stops**; the slow swing 3.76 rpm rms
  (inside); the common part 3.71, the highest of 50 — **but `common` is
  cylinder 2's scatter alone** (`swellscan.py`; an independent review's
  finding, 15/12), and 2 is the leaned one here: **all four's scatter**
  (`common_all`, the median of the four, in `captures.csv` since 15/12
  for every capture) **3.41, inside the original's December 3.17–3.76**;
  each cylinder's 1 3.23, 3 3.51, 4 3.27, 2 3.71. Not a rise of the
  common part; 2's own weakness.
  **Creeping** (`drivescan.py --cylinders`' low bands, warm and moving,
  against every capture with windows there; the owner's question):
  at 650–1,150 rpm and b7 10–27, 3 −9.1 % against −13…−20 on the
  original and `75`, 2 −1.6 against +9…+16, 3's weak-stroke excess
  0 against 23–30 per 1000; at b7 27–35 3 −4.9 against −9…−13 and 2
  −0.4 against +10…+14; at 1,150–1,600 rpm and b7 10–27 3 −9.4
  against −14…−31 (`77` −2.1), 2 +3.6. **The four are evener — 3's
  deficit about halved, 2's surplus gone — but the scatter is not
  lower**: 19.2 against 16.5–23.1, 14.4 against 11.3–16.7, 39.0
  against 37.7–63.1 (with `71`, `72` the lowest). 77–105 windows a
  band; `76`–`78` crept too little to read. Only from 1,600 rpm up is
  `79`'s scatter the lowest.
  *Felt* (*owner*): the calmest drive and idle yet.
  **`fuel134b` read** (`80`, 15/12 evening, the cloud; `plan.md` Part 2,
  *The choice after `fuel134`*). The same three at 134 (2 −3.4 %, 1, 3
  and 4 +1.1 % against the four's mean). **The cut of 4 names the warm
  stop again** (`KNOWN_CUTS`); **the wheel cannot read it** — no clean
  overrun before it, the last an hour of queue earlier — so the pairs
  come from the cut's names over the same interval
  (`pairscan.rates_by_cut()`, which on `79` gives the wheel's 1.45 and
  5.50 to the stroke). **Two scopes, kept apart** (A002.1): over the
  whole run, the cut's strokes out, **1 +10.2, 4 +5.6, 3 −6.7, 2
  −9.1 %**, weak strokes per 1000 **1 2.5, 4 1.2, 3 6.4, 2 3.4**; over
  the 25.5 minutes to the cut (4,665.7–6,195.7 s, the pairs' interval)
  1 +10.5, 4 +6.0, 3 −8.2, 2 −8.3 % — 2 and 3 nearly level — and
  **pair 1/4 1.82, pair 2/3 4.92** (37 of 20,325 and 100 of 20,326); `cylinders-share.csv`'s `a2` −11.5 (`79`
  −9.3). **Minute by minute it is two states, not three sinks**: **3
  sank steadily from −8 % to −14.5 % over the first 18 minutes** (2 at
  0…−10 beside it), **then within 40 s, at about 5,855 s (18:08:20),
  3 rose to +2…+4 % and 2 fell from −11 % to −16…−18 %**, and stayed
  so to the cut and after it (minutes 28–30: 2 −13…−17, 3 +2…+4) —
  six full minutes before the cut with 2 under −10 % (−11.8 to −18.1,
  the unrounded `deviation()`). **In the late state the pair's weak
  strokes fell**: minutes 14–18 3 11 and 2 4 (2/3 3.8 per 1000),
  minutes 20–24 3 0 and 2 6 (1.5) — 2 lower in output, not misfiring
  more; and 2's fall is partly arithmetic, the four summing to zero:
  3 gained 15.0 points, 2 lost 8.1, 1 and 4 together 6.9 (A002.2,
  reproduced with `cylscan.py`). **`79` had the same late state**
  (`cylscan.py --minutes`, the cut's names, re-read 15/12 night): from
  its 20th minute to the cut 3 at −1.5…+2.8 % and 2 at −10.0…−14.7 %
  for nine minutes, before it 3 sinking and recovering three times —
  so on both 134-family drives the stop ends with 3 level and 2 low,
  entered at about its 20th minute on each (`79`'s minute 20 at
  −9.995, so its five-minute run starts at 21); `80`'s deeper (2 to
  −18 against −14.7) and after a steady sink of 3 rather than three. **Nothing on the bus or in VCDS moved
  at that moment**: b7 21.0, the injection 37.0, the coolant cycling
  as before, 003's advance about 0° and the air 3.17 g/s through it,
  the lambda controller's mean −0.2 to −0.5 %, the A/C off. **The
  names hold across it**: a count slipped by 360° would swap 1 and 4
  as well, and 1 stays 5–6 points above 4 before and after (13.7 /
  8.5 → 10.2 / 3.8); 014's rises follow the weak one (on 3 in minutes
  0–19, on 2 from 20). **So the weakness lives in pair 2/3 and moves
  between its two whole** — on `79` "2 weak whenever 3 is not" three
  times, on `80` once and for good; the fourth state the original
  never showed, 2 deeper than 3's floor (2's lowest before `79` −2.0).
  Against `79`: 3 lower (−6.5 against −4.1, minutes 2–10 −10.2 against
  −5.7) and 2 no better (−7.2 against −7.7) **for 2.1 points more fuel
  on 2 and 0.7 less on 3** (against the four's mean, −5.5 → −3.4 % and
  +1.8 → +1.1 %) — 2's weakness did not answer its fuel, 3's
  did, a little (one drive each). The grade **43, minutes 2–10 40,
  the calmest of 37 long stops** (`79` 41); all four's scatter 3.35
  (`79` 3.41), each 1 3.23, 3 3.64, 4 3.22, 2 3.54; dips 5.1 a minute
  (`79` 0.9); 014 2.1 a minute at the stop once it counted, 42 of 60
  rises on 3 and 12 on 2 by the cut's names. **The light pedal's
  scatter 71** (`79` 43, the lowest of 29; `changecheck.py`'s
  "moved, worse") on a drive of an hour's queue — one drive.
  **The fuel images side by side** (`captures.csv`, the longest warm
  stop): pair 1/4 per 1000 — the original's December 1.6–4.1, `fuel3`
  11.8, `fuel13` 9.1, `fuel34` 7.0, `fuel134` 1.45, `fuel134b` 1.82;
  pair 2/3 — the original 2.5–9.7, 1.5, 3.5, 2.1, 5.5, 4.9; 3's level
  −3.4…−15.2, −0.8, —, +0.7, −4.1, −6.5; 2's −2.0…+7.2, +12.6, —,
  +0.1, −7.7, −7.2; the grade 42–67, 88, 83, 61, 43, 43; the fuel at
  idle 1.08–1.16, 1.11, 1.09, 1.08, 1.07, 1.15 l/h. **The two 134-
  family images give the calmest long stops on record (minutes 2–10)
  and are the only ones with 2 weak**; feeding 3 alone or with one end cylinder moved the
  weakness to 1/4, feeding 1, 3 and 4 moved it to 2.
  *Felt* (*owner*): the queues very calm, calmer than `fuel134`'s; at
  the warm stop a wave at 17:49 and at 17:57 (3 at −12 % then), "one
  can drive with it, better than some earlier maps"; 3's waves still
  there, shallower. *Reasoned*: the seat's waves at 17:49 and 17:57
  fall in 3's state; 2's six minutes from 18:08 were not remarked.
  **`fuel134-adv8` read** (`81`, 15/12 night, the cloud; `plan.md`
  Part 2, *`fuel134-adv8`*). 138 on 1, 3 and 4 with the spark 8 steps
  earlier (`72`'s spark on `79`'s fuel). **The cut of 4 names the
  stop** (`KNOWN_CUTS`, about 3,346.5–3,393.5 s, the lamp 5 s into
  it); **the wheel cannot read it** ("the phase disagrees across the
  stop"), so the pairs come from the cut's names over the run, the
  cut out (`pairscan.rates_by_cut()`). **Two scopes, kept apart**
  (A002.1): over the whole run (1,770–3,616 s, the cut's strokes
  out) **1 +7.9, 4 +4.8, 3 −5.7, 2 −7.0 %**, weak strokes per 1000
  **1 1.1, 4 0.9, 3 8.9, 2 5.2**; to 30 s before the cut 1 +7.7, 4
  +4.7, 3 −5.8, 2 −6.7 %, per 1000 1 1.3, 4 1.0, 3 9.7, 2 5.1 (13,
  10, 100, 52 of about 10,280 each); **pair 1/4 1.13, pair 2/3
  7.47**. **Minute by minute** (`cylscan.py --minutes`; the
  unrounded `deviation()`): 3 at −2.8…−8.1 % throughout, never a
  swell (`changecheck.py`: 100 % of the stop on 3's floor, its
  longest unbroken floor 26 minutes); **2 at −1…−4 % for the first
  seven minutes, −8…−12 % in minutes 7–9, back to −3…−4 in 10–11,
  and −7.5…−10.3 % from minute 12 to the cut and after it** — never
  five full minutes under −10 % (minutes 8, 9, 25 and the cut's 26);
  **no fourth state as on `79` and `80`**: 3 never rose level while 2
  sank, both stayed under the mean and 1 and 4 took the difference
  (1 +3.5 → +10.4). By window, per 1000 (3 / 2): minutes 0–10 11.3 /
  6.5, 10–20 10.5 / 4.8, 20 to the cut 5.6 / 3.0 — on `79` 6.5 /
  5.8, 7.8 / 7.3, 0.6 / 4.0; on `80` 7.5 / 3.3, 8.8 / 3.5, 0 / 3.6.
  **The weak strokes' depth** (all four, per 1000 strokes to the cut,
  the residual): ≤ −12 rpm **4.26**, ≤ −18 **0.34** — `79` 3.45 and
  0.15, `80` 3.39 and 0.25, **`72`** (+8 on the original's fuel)
  **6.19 and 1.06**; none ≤ −25 on any of the three fuel drives. So
  3's weak strokes about doubled against `79`, not shallower, yet
  about half `72`'s deep ones. **The grade 33** (2 of 53), minutes
  2–10 38 and 10–25 30 — **both the calmest of their windows on
  record**; all four's scatter 3.18 (`79` 3.41), each 1 2.91, 3 3.75,
  4 2.82, 2 3.40; dips none. **The spark held** (003): 9.3° at the
  stop (`79` 2.2°), about 10° for the first twenty minutes and 7.3–8.4°
  in the last eight, when the regulator opened the throttle 2.2 →
  2.5–2.7° and the air rose 2.75 → 2.9–3.0 g/s; 2's level does not
  follow the advance minute by minute (2 sank at 10° in minutes 7–9
  and stayed low at both 10° and 7.5°). **The lambda loop's cycle
  unchanged**: detrended sd 1.16 % (`swingscan.py shape` over the
  log's idle samples; `79` 1.30, `80` 1.32 read the same way); `changecheck.py`'s plain sd of 033, 2.22 % (`79` 1.44,
  `80` 2.02; "moved — to watch"), is the controller's mean wandering
  over minutes, not the cycle. **2 and 3 apart by its
  phase** (`swingscan.py phase 81`, A004.1; the whole idle run,
  1,770–3,616 s, the 213 s after the cut of 4 included): **2 11/844
  lean against 3/870 rich (3.8 ×, 5 of 104 shifted controls as high),
  3 12/840 against 5/868 (2.5 ×, 3 of 104)**, 1 and 4 1 against 2; to
  the padded cut mask alone (3,337 s; A005.2) 2 10/794 against 3/831
  (3.5 ×), 3 12/792 against 5/829 (2.5 ×) — the direction the same, on
  three and five rich strokes, descriptive; 2's ratio
  against 3's z +0.50, not shown to differ; split by the stop's state
  (2 lower or 3 lower) the cells hold 0–9 strokes and are left open.
  *Reasoned*: both of the pair sit at the lean limit on this image,
  with the same cycle as on `79` and `80` — so the lean half's share
  of their weak strokes is the engine's on this image, not a larger
  swing's, and the loop's lever measured on the original's maps
  (*The swing measured*) is no smaller here; one stop, 23 and 8
  strokes.
  *Felt* (*owner*, written before any figure): the cold idle
  "completely, beautifully calm"; at the stop a very slight unrest in
  its first minute, then calm; from minute 6 the slight unrest "heard
  more than felt", not kicking the seat — "the biggest difference
  from other maps" — while 2 sank; at minute 8 a very gentle tapping
  instead of the big dip every few seconds; at minute 11 a wave (3's,
  he guessed; the seat "like the −12 drive"), 014 reading 60–70;
  unchanged after minute 20; he likes this map, "better in the waves
  than the classic big dips"; IdleHealth describes it best — the
  lower, the fewer strong jolts; a slow swing does not matter, the
  fast drop at some weak firings does. *Reasoned*: his minute 6–9
  unrest falls in 2's first sink (minutes 7–9), his wave at 23:23 in
  minute 11 (3 at −8.1 %, its window's most weak strokes); the grade
  fell by a quarter while the weak strokes rose by a fifth — the
  small steps of all four, which the grade and the seat both follow,
  calmed more than the weak strokes grew.
- **`loop1` on the same image** (16/12; VCDS 006 003 and the display, no
  capture, so no cylinder named by the bus): **P0302 stored for the
  first time**, with P0300, on the morning's drives (the lamp not lit;
  S3) — **the map's, not a new symptom** (*the owner's decision*, 16/12:
  138 on 1, 3 and 4 with 2 left at 128, the loop taking fuel from all
  four, leaves 2 the leanest — as 2 ran weak on `79`, `80` and from
  minute 12 of `81`). **The fault memory cleared by the owner on
  arriving, 16/12**, after these readings; **it did not return on `alt1`** (below). **What the code says and what it does
  not** (A008.3, accepted): a code stored before the stop, on a drive
  since the clear of the night before — which drive, when in it and
  how often are not known, and neither read ties it to any of 014's
  rises; that the map is its cause is the owner's decision on what the
  map does to 2, not something the code shows. On `alt1` its return was
  read on its own (none), 014's rises counted at a standing idle and
  off it over the time recognition was on, and — the stop made and
  the cut of 4 at its end — the stop's cylinders named (as first
  written, before the drive: "no cylinder is named there … `alt1`
  has no cut"). **2 is watched, the image as it is**
  (*the owner*, 16/12; `plan.md` Part 2, *Which image stays*, *Cylinder
  2*): 134 has been driven and did not help 2 (`80`), so no change of
  the fuel before the swing; back to 134 with this spark only if P0302
  returns with the lamp lit. The display's cylinders' page at the 27-minute
  warm stop: **2 and 3 under the mean on six of seven photographs**
  (at the end 8.5 / −7.0 / −6.5 / 5.0), 1 and 4 over it, CylNamed 0
  but once — the display's own names, not checked by a cut; IdleHealth
  34–50 at the stop, the drive's DrvHealth 48 (*owner*: higher than
  15/12's 30–40, about 60 in the queues). The gain maps' load `A6` at
  27–33 through it (`plan.md` Part 2, *Where the idle sits on the gain
  maps*).
- **`alt1` read** (`82`, 16/12 evening, the cloud; **nothing changed**:
  `fuel134-adv8.bin`'s second captured drive, the fault memory and 032
  cleared by the owner at midday, the tank full — 51 l against `81`'s
  5; VCDS 014 006 003, no 033). **A 57-minute warm stop** (2,845–6,280
  s; the owner on a call in the car, its state not reported), **the
  cut of 4 at its minute 53 names it** (`KNOWN_CUTS`, about
  6,049.5–6,098 s, the dead slot 31.5 rpm clear, the lamp 5.8 s into
  it). **Two scopes** (A002.1): over the whole run, the cut's strokes
  out, **1 +12.3, 4 +1.3, 3 +0.2, 2 −13.7 %**, weak strokes per 1000
  **1 0.5, 4 1.0, 3 3.8, 2 4.0** (12, 23, 85 and 89 of about 22,420
  each); to 30 s before the cut 1 +12.2, 4 +1.3, 3 +0.2, 2 −13.6 %,
  per 1000 0.5, 1.0, 3.8, 3.9; **pair 1/4 0.76, pair 2/3 3.85** (`81`
  1.13 and 7.47). **Minute by minute** (`cylscan.py --minutes`): **3
  level throughout**, +1.8 to −3.1 % — the whole stop on its floor at
  +0.2 %, **53 minutes unbroken, the longest and the highest floor of
  53 captures**, no swell; **2 at −4 to +1 % for the first five
  minutes, −10 to −13 % in minutes 5–16, −14 to −16 % in 17–25 and
  −15 to −17.4 % from there to the cut** — under −10 % for 48 minutes
  on end, where `81` never held it five, its lowest level on record
  (−7.7 until now); **1 +4 to +9 % at first, +10 to +15 % from minute
  6**; 4 −8 to +3 % at first, +1 to +3.7 after. By window, per 1000
  (3 / 2): minutes 0–10 5.8 / 2.3, 10–20 4.5 / 2.5, 20–30 2.5 / 4.8,
  30–40 3.5 / 3.5, 40–53 2.9 / 6.0. **2's deficit is a steady one, not
  rougher strokes** (*measured*): at −16 % it keeps 4–6 weak strokes a
  thousand, where 3 at −20 % in a swell kept 30–50. **The weak strokes'
  depth** (all four, per 1000 to the cut): ≤ −12 rpm **2.31**, ≤ −18
  **0.14**, one stroke ≤ −25 — the fewest of the four fuel drives
  (`81` 4.26 and 0.34). **The grade 42** (4 of 54; `81` 33), minutes
  2–10 **37, the calmest on record**, 10–25 41 (`81` 30); all four's
  scatter 3.12 (2 of 52), the common part 3.40, the slow swing 4.62
  rpm rms and the injection's 1.38 % (`81` 4.76 and 1.23), fuel 1.00
  l/h, the dips 6.9 a minute. **The spark and the air** (003, 006):
  9.0–9.8° in the first ten minutes, falling to 4.6° by minute 50 as
  **the intake air rose from 29 to 67 °C** and the regulator opened the
  throttle 1.95 → 3.0° (air 2.81 → 3.04 g/s); 2 sank while the
  advance fell — the opposite of the spark series' pattern (later
  spark, 2 higher) — so the advance is not what sinks it (*reasoned*).
  **The pair's sum did not move**: 2 and 3 together −13.5 % (`79`
  −11.8, `80` −13.7, `81` −12.7), 1 and 4 +13.5 — **the weakness moved
  inside the pair once more, all of it to 2**. **Over the same length
  of stop** (A009.6; the first 25 minutes of each): 2 −10.8 % against
  `81`'s −6.6, 3 +0.4 against −5.8, the pair −10.4 against −12.3 —
  the gap on 2 is 4.2 points where the whole stops give 6.8, part of
  it the longer stop; the move stands. **What differs from
  `81`, the same image** (*measured*; which of them moved 2 and 3 is
  *not known*): the adaptations two drives old instead of an hour (032
  0.0 / 0.0 at midday, −7.0 / +8.6 at the end; `81`'s were reset by
  the write an hour before its stop); a full tank against the reserve;
  55 s above 4,000 rpm in the quarter-hour before the stop against
  414; the stop twice as long, the intake air 30 K hotter at its end.
  *Reasoned*: 2 is the one cylinder the image leaves at 128, 5.5 %
  leaner than the four's mean, and the loop holds the mean — so 2 the
  weakest is what the image predicts; what it does not say is why 3,
  7.8 % richer than 2, was the weaker through `81`'s first twelve
  minutes and is level here for an hour. **3 level for 53 minutes on
  end is the second such stop** (`58`, 32 minutes, on the factory's
  fuel): the fault moves. One drive; **`alt2` and `alt3` could not repeat it** (no stop;
  below). *Felt*: nothing reported.
- **`alt2` and `alt3` read** (`83`, `84`, 16/12 night, read in the
  cloud the next session; **nothing changed**: `fuel134-adv8.bin`'s
  third and fourth captured drives, there and back, about half an hour
  each, VCDS 014 033 003; the fault memory and 032 cleared by the owner
  after `alt1`, not between the two). **No warm stop and no cut** (*the
  owner*: no time), so **no cylinder is named on either**: `alt2`'s one
  standing idle of 30 s or more is the half minute after its start;
  `alt3` opened with **9½ minutes at a standing idle on part-warm oil**
  (75–651 s; oil to 69 °C, coolant 92 °C), which `cylscan.py --all`
  leaves unnamed — the strongest slot only 0.8 rpm clear, where the
  rule wants 2's, and this image's 138 on 1, 3 and 4 makes the
  strongest slot not 2 anyway — and the wheel cannot read it (no
  overrun before it). So **"2 worse" has no reading from these two**,
  and the pair's state on this image stays the two seen (`81`, 3 the
  weak one; `82`, 2). **What they give**: no P0302, the fault memory
  empty in all twelve saved reads (eight around the snapshots, four
  around the logs; A010.5), the lamp only at the bulb check;
  **014's rate** (S3); **the lambda loop's swing on learnt
  adaptations**: over `alt3`'s part-warm idle 033.1 detrended sd
  **1.25 %**, half cycle 0.90 s, peaks +1.20 / −1.25 % (`swingscan.py
  shape --from 90 --to 600`; its three thirds 1.18, 1.26, 1.30 %) —
  inside the range of the warm stops (`81` 1.17 % over its first
  1,500 s), **a description of one warming idle with those bounds,
  apart from the 1,500 s comparison** (A010.4): it does not show that
  learning leaves the spread unchanged; and **both drives held out of the throttle model's
  fit** (H23, *`alt2` and `alt3` read*). The pulls high in both (b7
  186, seven by the bus' count in each). *Felt*: nothing reported.
- **`image` read** (`85`, 17/12 night, read in the cloud the next
  session; **`fuel134-adv8-swing6-throttle.bin`'s first drive**, the
  write before midnight, every adaptation reset; VCDS 014 033 003;
  the tank about 41 l). **A 47-minute warm stop** (2,052–4,843 s),
  **the cut of 4 after its 25 minutes and the three of 033 alone
  names it** (`KNOWN_CUTS`, about 3,879.5–3,923 s). **By the cut's
  names** (`cylscan.py --minutes`, the stop whole, the cut's strokes
  out): **1 +9.5, 4 +1.9, 3 +0.9, 2 −12.3 %**; weak strokes a thousand
  1 1.3, 3 5.4, 4 1.5, 2 5.9. **3 level through all of it** — the
  second long stop with no floor under it, after `82`'s; **2 near
  the others for the first three minutes (−1.6 to −3.9 %) and at −8
  to −16 % from the fourth** to the cut (−10.8 % over the first 25
  minutes, as `82`'s): `82`'s state, on fresh adaptations and a
  different loop. **The loop's swing a third smaller, as built**:
  033.1's detrended spread over the stop's first 1,500 s **0.78 %**
  (`81` 1.16, every stop before 1.14–1.38), 1,005 crossings of 0.45 V
  in 1,669 samples (`81` 1,150); over the three minutes of 033 alone
  0.78 %, the peaks +1.02 / −1.04 %, a half cycle 0.60 s — the jump
  one step of the display, the period as it was. **The weak strokes
  as counts** (`swingscan.py command 85`, the run to the cut,
  2,051–3,871 s): 3 **77 of 11,713** (19 / 44 / 14 in the loop's low,
  middle and high band; deep 33), 2 **73 of 11,680** (21 / 45 / 7;
  deep 13), 1 and 4 26 of 23,384 — 3's rate 6.6 a thousand between
  `81`'s 9.5 and `alt1`'s 3.8, 2's 6.2 above both (5.1, 3.9): **inside
  the spread between drives on one image, a description and no
  verdict**; the low band's share of 2's and 3's (27 %) is its share
  of the strokes there (20 %) times 1.3 — the lean half still holds
  more of them, at a third less swing. **The rest** (`changecheck.py
  check 85`): the grade 41 (3rd of 56), minutes 2–10 as calm; the
  slow swing 3.75 rpm (`81` 4.76, a shift of −1.5: watched, nobody
  predicted it); the fuel 0.96 l/h, 797 rpm, the advance 9.8°, the
  air 2.90 g/s — the image's, unmoved. **The last stop** (from 5,276
  s; blower 3 and the rear window's heater, then every load on for
  five minutes, then the everyday state): out of `captures.csv`
  (`--until 5270`); with the A/C on no weak stroke in five minutes,
  the monitor's IdleHealth 8 and 13 — the A/C's charge helping, as
  ever. *Felt* (*owner*): the warm idle calm, "the odd very slight
  twitch", better than the last days or not he cannot tell; the
  tip-in cleaner and **the hesitation after an upshift with the pedal
  floored again gone** (recorded in S12 and S30 at his word, 17/12
  evening); the pulls not as willing above about 5,000 rpm (S8,
  reopened at his word the same evening; H23, *The pulls after the
  fit*).
- **The four against their fuel** (17/12, the cloud, for *the owner's*
  question how to level the cylinders without 3's swells or 2's
  dropouts; every stop a cut names, and `78` turned by 360° as the
  small scatter reads it; `captures.csv`'s levels over the longest
  warm stop). After the loop (λ = 1 on the four's mean) a cylinder's
  fuel is its factor over the mean of the four:

  | image (stop) | fuel after the loop, 1 / 3 / 4 / 2, % | level, 1 / 3 / 4 / 2, % | pair 1/4 · pair 2/3, means |
  |---|---|---|---|
  | the original (the median of its stops) | +0.8 / −0.8 / +0.8 / −0.8 | +5.5 / −12.7 / +0.2 / +7.3 | +2.9 · −2.7 |
  | `fuel34`, 138 on 3, 4 (`78`, turned) | −3.8 / +3.8 / +3.8 / −3.8 | −9.7 / +0.1 / +8.9 / +0.7 | **−0.4 · +0.4** |
  | `fuel134b`, 134 on 1, 3, 4 (`80`) | +1.1 / +1.1 / +1.1 / −3.4 | +9.5 / −6.5 / +4.3 / −7.2 | +6.9 · −6.9 |
  | `fuel134`, 138 on 1, 3, 4 (`79`) | +1.8 / +1.8 / +1.8 / −5.5 | +9.1 / −4.1 / +2.7 / −7.7 | +5.9 · −5.9 |
  | the same, the spark +8 (`81`) | as `79` | +7.9 / −5.7 / +4.8 / −6.9 | +6.3 · −6.3 |
  | the same (`82`) | as `79` | +12.3 / +0.2 / +1.2 / −13.7 | +6.8 · −6.8 |
  | the same, the swing and the fit (`85`) | as `79` | +9.0 / +0.5 / +2.2 / −11.7 | +5.6 · −5.6 |

  **A pair's level follows the pair's fuel** (*measured*, seven
  stops): pair 1/4's fuel over pair 2/3's by 1.6 % on the original and
  its level 5.6 points over; by 3.7 % on the 138 images and 11.2 to
  13.6 points over; by 2.3 % at 134 and 13.8 over (one drive, off the
  line); **fed alike on `78`, the pairs level to under a point** —
  about 3 to 3.5 points of level for a per cent of fuel. **Inside pair
  1/4** the same slope: fed alike, 1 stands 3 to 11 points over 4
  (six stops, median 6); with 4 7.5 % over 1 (`78`) 4 stood 18.6 over
  1 — level at about 4 some 2 % over 1. **Inside pair 2/3 it does not
  sit still**: fed alike 3 is 20 points under 2; with 3 4.5 % over 2
  (`80`) or 7.4–7.5 % over (`78`, `79`, `81`) they read within 4
  points of each other — and with the same 7.4 %, `82` and `85` read 3
  12 to 14 points over 2. **What the pair lacks against 1/4 sits on
  one of the two** (their sum −11.2 to −13.7 % on all five stops of
  the three-cylinder images, whichever is down): the two states of
  *134 against 138, state for state*. So (*reasoned*) **2's −12 % is
  not 2's own shortage but the pair's** — 3.7 % of fuel less than pair
  1/4 — landing on 2 since `82`; and **the one free number a mask and
  a factor give cannot serve three needs**: the pairs alike, 3 some
  5–7 % over 2, 4 some 2 % over 1 (after the loop about 1 −1, 4 +1,
  3 +3, 2 −3 %). The nearest two-level image is the factor on 3 and 4
  alone — the pairs alike, 3 over 2 — at the cost of 1 under 4;
  `plan.md` Part 2, *`fuel34b` — the four cylinders by pair*. One
  drive a row, the levels move 3–7 points between drives of one image
  (`79`, `81`, `82`, `85`): the model is a guide to the next image,
  not a measurement of any cylinder's need.
- **2 against 3, minute by minute** (17/12, the cloud, for *the
  owner's* question why 2 and 3 sum to the same and one goes down as
  the other comes up; scratch scripts on `cylscan.py`'s minutes, not
  kept as tools: the longest warm stop of seventeen captures from its
  minute 2, the minutes holding a cut out, each other cylinder's
  minute level regressed on 3's). **The arithmetic first**: the levels
  are read against the four's mean and the governor holds that mean,
  so 2 + 3 is −(1 + 4) by construction, and when 3 gains a point the
  other three lose a third each with nothing else happening. Against
  that third, points of 2 / 1 / 4 for a point of 3:

  | stops | 2 | 1 | 4 |
  |---|---|---|---|
  | `58`, `65`, `69` (the original), `77`, `78` | **−0.67 to −1.23** | +0.08 to +0.47 (`65` −0.23) | −0.11 to −0.29 |
  | `79`, `80` (the three-cylinder images) | −0.57, −0.57 | −0.04, −0.16 | −0.39, −0.27 |
  | `50`, `53`, `60`, `71` (the original, the spark) | −0.23 to −0.40 | −0.14 to −0.24 | −0.42 to −0.64 |
  | `63`, `66` | +0.19, −0.17 | −0.58, −0.77 | −0.61, −0.06 |

  (`81`, `82`, `85` and `76`: 3 moved by about a point through the
  stop, no slope read; on `81`, `82` and `85` 2 moved by 3–4 points
  and 1 went against it, −0.52 to −0.60, 3 least, −0.09 to −0.20.)
  **On five stops of thirteen the exchange is between 2 and 3 alone,
  1 and 4 standing; on four it is the arithmetic's third each** — so
  there are two things: 3's own rise and fall, shared by the governor,
  and something that moves between 2 and 3 only. **It is on the
  original too**: on `58` (5/12) 3 came up from −14…−19 % to −3 %
  within a minute, paid a third each (2 +8.6 → +5.2, 4 +1.1 → −3.2,
  1 +3.9 → +1.7); then over the next fifteen minutes 2 went on down to
  −5…−8 % while 1 rose to +7 % and 3 and 4 came to zero — **the stop
  ended at 1 +7, 3 0, 4 0, 2 −7, the picture of `82` and `85`**, with
  2 and 3 fed alike. So 2 under 3 when 3 is level is not the fuel
  image's doing alone; the image adds its 3.7 % to it. **Not the
  count**: the wheel on the overrun gives the pair and agrees with the
  cut on `79` and `85`, and 1 and 4 keep their order through every
  one of these stops. **Not the governor's spark**: stroke to stroke
  (`85`, `79`, `58`, `60`) 3's residual against the stroke two later,
  2's, reads −0.05 to −0.18 and 2's against 3's −0.12 to +0.05, where
  four strokes later, the same cylinder, reads −0.18 to −0.36 on every
  cylinder and three later −0.04 to −0.39 — the governor's answer
  lands a cycle on, not on the cylinder 360° on. **Not fuel moved between them**:
  it happens with 2 and 3 fed alike. *Reasoned*: what 2 and 3 share
  and 1 and 4 do not is one coil (SSP 233 p. 5: two twin-spark coils,
  each firing its two plugs in series through the head), the middle of
  the head and the wall between their bores; whether the exhaust
  manifold pairs them is not read off this car. *Not known*: which.
  The coil's form was set aside 17/12 (*the owner*): H4,
  `refuted.md` A3.
- **134 against 138, state for state** (16/12 evening, the cloud, for
  *the owner's* question whether 136 is worth a try for 2;
  `cylscan.py --minutes` on the four stops a cut names, the long stop
  from its minute 2, the minutes holding the cut out; **3 level** a
  minute with 3 at −3 % or above, **3 down** at −5 % or under; means
  of the minutes, so the whole-stop column differs a little from the
  stroke-weighted levels above):

  | | fuel on 1, 3, 4 | 3 level: minutes · 2 · 3 | 3 down: minutes · 2 · 3 | whole stop: 2 | minutes with 2 under −10 % |
  |---|---|---|---|---|---|
  | `79` | 138 | 15 · −10.7 (to −14.7) · +0.4 | 12 · −4.8 · −9.6 | −8.0 | 10 of 29 |
  | `80` | **134** | 8 · **−16.5** (to −18.1) · +2.5 | 18 · **−6.6** · −11.6 | −9.6 | 9 of 26 |
  | `81` | 138, spark +8 | none | 22 · −6.7 · −6.2 | −7.3 | 3 of 27 |
  | `82` | 138, spark +8 | 52 · −14.4 (to −17.4) · +0.4 | none | −14.2 | 50 of 53 |

  **The four stops are two states of the pair in different shares**,
  and what differs between the drives is mostly how long each state
  lasted: `81` never reached "3 level" (five minutes between the two,
  2 −9.7, 3 −4.5), `82` hardly left it. **State for state, 134 read
  no better for 2 than 138** — lower by 2 to 6 points with 3 level,
  by 0 to 2 with 3 down — for 2.1 points more fuel on 2; and the
  pair's sum was lower on it (−14.0 with 3 level, −18.2 with 3 down;
  138: −10.3 and −14.0, −14.4 and −12.9). One drive at 134 against
  three at 138, whose whole-stop levels span −7 to −14 % with nothing
  changed. *Reasoned*: 2's level does not follow its own share of the
  fuel between −3.4 and −5.5 %; what sets it is which state the pair
  is in, and that is *not known*. 136 has no drive; **138 stays**
  (*the owner*, 16/12 night).
- **2 and 3 by the fuel command, the four fuel drives** (16/12 night,
  the cloud, for *the owner's* question whether 2 is weak in the
  loop's lean phase too or only 3 — and, if only 3, whether the swing
  should go onto the original's fuel instead; `swingscan.py command
  79 80 81 82`, each warm stop to its cut, weak strokes per 1000 with
  the ECU's fuel command low / middle / high, the ratio low over
  high):

  | | 2 | 3 | 1 and 4 |
  |---|---|---|---|
  | `79` (138) | 9.2 / 5.0 / 4.0 (× 2.3) | 6.1 / 4.7 / 4.3 (× 1.4) | 1.4 / 1.4 / 1.5 |
  | `80` (134) | 5.0 / 3.4 / 2.3 (× 2.2) | 8.9 / 6.4 / 3.0 (× 3.0) | 2.3 / 1.9 / 1.3 |
  | `81` (138, +8) | 6.5 / 5.9 / 2.5 (× 2.6) | 18.3 / 7.0 / 4.6 (× 4.0) | 0.7 / 1.1 / 1.1 |
  | `82` (138, +8) | 3.9 / 4.6 / 2.9 (× 1.35) | 5.1 / 3.7 / 2.4 (× 2.1) | 0.8 / 0.7 / 0.7 |
  | the four | **5.7 / 4.7 / 2.9 (× 1.9)** | **8.6 / 5.1 / 3.4 (× 2.5)** | 1.2 / 1.2 / 1.0 |

  (`79`–`81`'s ratios are *The swing measured*'s; `82` and the pool
  are new.) **2 is weak in the lean phase too, on each of the four
  drives** — least on `82`, the one where it stood lowest — and 1 and
  4 not at all; on the original it is 3 × 1.7 and 1 and 4 × 1.5 over
  nine long stops (*The swing measured*). **Level and weak strokes are two things** (*reasoned*): 2's
  level did not follow its fuel (*134 against 138*, above), its weak
  strokes do — fewest of the four drives at 134 (3.5 a thousand
  against 5.8, 5.1 and 3.9) and with the command high about half of
  those with it low. **The scenario** (`scenario()`, the low band at
  the middle's rate — an association within a stop, not a
  prediction): 2 232 → 218 weak strokes, 3 289 → 239, the pair an
  eighth fewer; what the smaller swing is and is not expected to do
  is in `plan.md` Part 2, *After a change*.

**The idle speed target** is fixed warm at 780 rpm; the engine sits
15–18 above it; the actual speed does not tell a calm idle from a rough
one (r 0.07). Not a symptom, not a test.

**After high revs, and the rough start of a warm stop** (`afterpull.py`):
after a drive with high revs a long warm stop usually starts rough and
settles within 5–8 minutes; **the rough minutes are 3's swell**, so "3
is worst" and "a warm stop starts rough" are one observation. How a
stop starts is not predictable from the drive before it (*the owner*,
19/11; not split by a test, *his decision*). The display: on 2–3/12,
after pulls begun at about 80 °C of oil, `IdleHealth` 118–132 and 3 at
−23.5 to −28 % for about two minutes, then 50–60 and 3 at −6 %. **The
two captures since the garage go both ways** (`cylscan.py --minutes`):
**`63`**, after eighteen pulls (263 s above 4,000 rpm in the 15 minutes
before), **did not start rough** — 3 at −6 to −11 % for eight minutes,
minutes 2–10 graded 45, the lowest of the long stops — and then held
one swell at −17 to −20 % from the 10th to the 25th minute; **`65`**,
after seventeen (316 s), began as the rule has it — 3 at −11 to −14 %
for six minutes — then a ten-minute floor, one five-minute swell from
the 17th minute and three minutes nearly level (−0.4 to −3.9 %), the
whole stop the third calmest of 37 (*the owner* felt it so: quite all
right about 23:46, a slight jerk with each of 014's counts from about
23:50). **The owner's blips** (`63`, after the 25 minutes): with 3 at
−18 to −20 %, a few blips to 2,300–4,200 rpm, 3 at −8 to −11 % for
about three minutes after, then back to −13 to −21 % — the revving
lifted the swell for minutes, as the sweeps before `55`'s and `62`'s
calm stops (S3); one try, watched. **The display, 11/12 morning**: after
ten gentle minutes (oil 70 °C) an idle of about 15 minutes in which the
oil reached 85 °C — so 0x606's warm minutes (5.4 at 09:12) are the
stop's start only: **110 / 9.0 a minute / −19.5 %** as it closed, 3 at
−21.0 % and `IdleHealth` 96–100 at 09:12 (1 +7.0, 2 +16.5, 4 −2.5), the
owner feeling it unsettled — a rough start after a gentle drive, not
after high revs. **The short drive home after it repeated it** (10:18):
**98 / 13.9 a minute / −14.5 %** over 3.4 warm minutes, at the end 3
−18.5 %, `IdleHealth` 107–109, `Misfires` 21 (1 +8.5, 2 +16.5, 4 −6.5).
**The day's two drives are the display's two highest `DrvHealth` of
17, and 13.9 its highest `DrvMisf`** (11.2 the next) — **3's swell
both times**, 1 and 2 above the mean; the three drives of 10/12 after
Step 2 read 72–74 and 55, so not Step 2's (nothing changed since);
short drives before read 55–88. Repeated on a second drive, so no
longer one drive's chance — **but nothing measured predicts the time
in swells** (*From the beginning*), and a display drive does not split
3's part from the common one; `first3`'s capture would.

**On Stage Z, four pulls and a calm stop** (`67`, 12/12; *measured*,
`cylscan.py --minutes`): a cold drive under 3,800 rpm to oil 90 °C,
**four pulls** (40 s above 4,000 rpm in the 15 minutes before against
`66`'s 277), then **26.5 minutes with 3 on its floor throughout** —
−9 to −11 % for the first twelve minutes, −5 to −8 % after, its weak
strokes 0–4 a minute and none from the twelfth; **no swell, the first
long stop on record without one** (the first swell had come 0–17
minutes in). After it a gentle drive home under 3,200 rpm and **3 in a
swell at once** (−14.8 % at the 74-s stop at its end), and `68` in the
garage the same (−11 to −16 %, a minute after the start, before 055's
blips). So the calm was the stop's, not the evening's; with few
pulls before it, as `66`'s second stop after a calm drive — **for**
"after high revs a stop starts rough", one drive, and Stage Z
changed beside it (its charge about 4 % only). **`69`** (13/12,
`ecu2b`, Stage Z's second drive; *measured*, `cylscan.py --minutes`):
**not repeated** — after ten pulls (90 s above 4,000 rpm in the 15
minutes before) 3 at −9 % in the stop's first minute, **a swell from
the fifth to −23 % in the tenth** (graded 92 over minutes 2–10, 3's
weak strokes 30 per 1000 there, above every long stop), back to −7 %
in the eleventh and **−1 to −7 % for the last 17 minutes**, none of
it a swell; for the last eight minutes 1 rose to +7 to +10 % and 2 fell
to −3 to −7 % (new: watched). So Stage Z 4 has a swell like the
original's, and the calm of `67` was its night's.

**003's throttle at `69`'s stop** (*the owner's observation* at the
car, 13/12: 3.0 nearly throughout, sometimes 2.6 when the air falls to
about 3.06 g/s): 2.2, 2.6, 3.0, 3.5 and 3.9 are 003's adjacent steps of
0.4°, not states; minute by minute the throttle rose from 2.6 to 3.0
through the swell (the air 3.17 → 3.36 g/s), held 3.0 after it while the
air fell to 3.08–3.12 with 3 level, and read 3.4–3.5 in the last three
minutes (3.34–3.42 g/s; the cause not read). The air the governor needs
follows 3's state (*What Stage Z 4 changed*, 3's swell costs fuel on
all four); at one throttle step the air reads 3.18 (2.6) against 3.21
(3.0) — the same.

**The cold idle's step, on Stage Z** (13/12, *the owner's idea*:
`IdleHealth` is lower in the warm-up's raised idle and rises when it
ends, so the change can be read on that step where a warm idle is not
comparable; *measured*, ad-hoc script, not kept: every cold start
standing — coolant under 45 °C — split by a 3-s mean above or below
880 rpm, the grade of each part): **on the original map** (19 starts,
`19`–`66`; the remap's idle rows were the original's) the raised idle
(912–973 rpm) graded 65–142, the settled (800–833 rpm) 87–154, **the
settled over the raised 0.86–2.13, median 1.45**, under 1 only on the
warmer starts (`58`, `60`, `65`, coolant 27–40 °C). **Stage Z 4: `67`
1.37, `69` 1.33** (raised 99 and 67, settled 136 and 90) — inside the
range, near its median: **the step did not move**. Two cautions
(*reasoned*): Stage Z's rows reach 1,280 and 1,520 rpm (the axes as
read since 14/12, `ecu/README.md`), so both parts
got the later spark and the ratio reads only a difference between
them; and one start's ratio scatters by about a third, so two read
only a move of about half. The spark series' images that reached the
idle (every row, `ecu3c`, `ecu5c`, `ecu6`) changed both parts the same
way; `ecu3`'s (`--idle-only`) missed the warm idle (`ecu/README.md`,
*Which rows the idle runs on*).

**What Stage Z 4 changed, measured** (13/12, *the owner's question*:
the engine's own figures again, more closely, and what they mean for
the idle, 014, 3 and the common part; *measured*, 30-s windows of
warm standing idle as `changecheck.py` cuts them, every byte of 0x280
and 0x288 and the fuel counter, set against **December's eight long
stops on the original map** (`55`–`66`), whose fuel and b7 hold
within 1 % in the everyday state — `check 67` had set `67` against
`66` alone, which hid it; scratch scripts, not kept as tools):

| at the warm stop | original (`55`–`66`) | Stage Z 4 (`67`) | change |
|---|---|---|---|
| advance, 003 | 3.3° (± 0.3) | 0.4° | −2.9° (the image −3.0°) |
| the governor's spark about its base | −0.9° | −0.8° | none; its gain −0.21°/rpm as before |
| air, 003 | 3.07 g/s (`63`, `65`, `66`) | 3.18 | **+3.8 %**, 116 → 120 mg a stroke |
| fuel, the counter | 1.10 l/h (`65`, `66`) | 1.14 | **+3.8 %** (+4.6 % against all eight) |
| injection time, 0x288 b6 | 35.6 (± 0.12), 2.9 ms | 37.3, 3.0 ms | +5 % (b6 carries the opening time too) |
| throttle, 003 | 2.49° (± 0.12) | 2.70° | +0.2° |
| lambda controller, 001 | −0.33 % (± 0.07) | −0.39 % | none; its swing 1.37 against 1.34 |
| b7, b4, b1 on 0x280 | 21.7, 21.8, 21.5 (b7 ± 0.08) | 21.2, 21.3, 20.8 | **−2 to −3 %** |
| engine speed | 797 | 796 | none |

The oil 1.9 K cooler and 3 calmer than on `65`–`66` cancel (+0.4 %
and −0.4 % of fuel, by the windows' own slopes), so **the charge
grew 3.5–4 %**, and more air, more fuel and the same λ agree on it.
**The ECU's torque bytes fell while the charge rose**: its own torque
model counts the late spark as some 6 % less work a charge, where
the governor needed about 4 % (*reasoned*: which model the bytes
carry is not known). `68` (the garage) read 3.25–3.49 g/s and b7
20–25 in steps with the coolant's 96–99 °C — the radiator fan's load
switching — so it is not a second reading of the charge.
- **A curve fitted to it** (*reasoned*: the work of a charge falling
  with the square of the spark's distance from its best, the pumping
  loss falling as the manifold fills; fitted to `67`'s 3.8 %): 8 steps
  later (−2.7°) **+7 to +11 % charge** (best 9: 3.35 g/s, 1.20 l/h),
  4 earlier −2.5 to −4 %, 8 earlier −4.5 to −7 % — almost the same
  whether the best spark is 20° or 35°. **The torque one degree of
  spark buys, the governor's lever**, grows the faster: +15–22 % on
  Stage Z 4, +33–48 % at 8 later, −14 to −21 % at 4 earlier, −27 to
  −39 % at 8 earlier. The exhaust some 20 K warmer on Stage Z 4,
  some 45 K at 8 later (*reasoned*, from the fuel at the same work).
- **The curve checked on the cold starts** (13/12, *the owner's
  idea*: the warm-up's raised idle runs a late spark, so a start
  against its first minute after is a spark step within one run;
  *measured*, ad-hoc script, not kept, 15 cold starts standing through
  the drop, 7 with 003 beside them): **the warm-up's advance −8.0 to
  −0.1° (after top dead centre), the minute after +1.3 to +5.0°**; the
  air a stroke **+3 to +28 %, median +19 %**, for 5–12° — 2.3 % a
  degree (Stage Z 4: 1.3 % a degree nearer the best). **The quadratic
  fitted on `67` alone predicts +6 to +21 %, mean +14 %, against the
  measured mean +18 %**, whatever the best spark (20–40°): the shape
  holds, the cold starts some 4 points above it — the warm-up's 930
  rpm against 815 and its colder oil (more friction a stroke) are the
  likely rest (*reasoned*). So at `ecu3` the upper half of +7 to +11 %
  is the likelier. **Read 14/12**: `ecu3` missed the warm idle; 8
  later in every row (`71`) gave +12 %, 10 later (`73`) +16 %
  (*The spark series read*). **`IdleHealth` in the warm-up is lower** — 65–104,
  mean 82, against 69–141, mean 105, in the minute after; the after
  over the warm-up median 1.26 (0.83–2.17) — **but not from the spark
  alone**: at 930 rpm a stroke's torque moves the speed some 12 % less
  than at 815 (the step goes as 1/rpm, *reasoned*), and the charge is
  a fifth larger with the cold enrichment; what is left for the late
  spark is a tenth or less, and of unknown sign.
- **The slow swing of engine speed (0.5–1.2 Hz) fell with the lever**:
  `67` 3.07 and `68` 3.25 rpm rms, the lowest on record, against a
  swing that follows 3's state (r −0.74 with 3's level over the
  nineteen long stops since 21/10) — **12–14 % under what 3's level
  predicts, 2.6 and 3.4 standard errors, on both captures**; the
  injection's swing low too, not significantly. A stronger spark loop
  damps the air loop's swing; all of the damping from the spark would
  give −13 to −18 %. Two captures, `68` short and on fresh 055:
  watched on `ecu2b` — **`69` 3.02, the lowest of 40, with 3 at −9.2 %
  over the stop**, deeper than `67`'s: a third capture, the fall holds
  (13/12; the owner felt the rocking smaller in its swell).
- **The common part did not move** (`67` +1 % ± 4 % against the
  eight; `68`'s 3.07 on cooler oil and the fan's load, inside the
  range). If it were mostly the burn's timing jittering from stroke
  to stroke, it would have grown with the lever by 15–22 %: **at most
  about half of it is the burn's timing, most likely little**
  (*reasoned*, two standard errors; unless 4 % more charge steadied
  the flame by as much, which it should not) — **the scatter is more
  in how much of a charge burns than in when**. The provider's gas
  took most of it (9/11), as a surer flame would either way; a deposit
  that only slows the early burn (A2's form) fits it less, a weak
  against (A2).
- **What 3's swell costs**: window by window the fuel rises 0.15 % for
  each point 3 sinks (0.17 in December; the physics allows up to 0.3,
  one cylinder being a quarter of the work), the injection and b7
  with it — **3's deficit is work lost and made up by the governor on
  all four**, not a reading of the crank wheel; a swell of −25 % burns
  some 2.5 % more fuel. The same is why the slow swing follows 3.
- **3 against the spark, sharpened** (the prediction of 13/12,
  `plan.md` as of `8a72062`, *The spark series*; **read 14/12 in
  *The spark series read*, below: −0.13 ± 0.09 a degree, the slow
  burn settled against**): **a dilution** (a fixed residual or leak in a larger
  charge) moves 3's floor from −6.9 to −6.3 % at 8 later and −7.3 at
  8 earlier — **about 0.08 points a degree, flat within the series'
  error**; **a slow burn on 3** (its burn some 4.5° behind the others',
  which gives the floor's −6.9 % at today's lever) moves it with the
  lever: −7.9 to −8.3 % on Stage Z 4, **−9 to −10 at 8 later, −4.5 to
  −5 at 8 earlier — about −0.4 points a degree, four to five times the
  error**. `67`'s floor, −7.6 %, lies between the two, a standard error
  from each. **So the series tells a slow burn from no slow burn; a
  dilution reads as flat**, and at these charges it cannot be told
  from nothing (as `53`'s loads, a tenth to a fifth more charge, moved
  nothing). The weak strokes, 014 and the grade follow the floor
  (−1.8 weak strokes per 1000 and −2.3 points of grade per point of
  3, window by window), more steeply in the tails: under a slow burn
  more at 8 later, under a dilution nothing readable; one capture
  reads none of them.

**The spark series read** (14/12, `70`–`73`, the night of 13–14/12;
*measured*, `captures.csv` and a straight line through every long warm
stop since 26/11 with the advance read beside it, 3's floor from
`swellscan`, the original's eight as `plan.md` read them; scratch
scripts, not kept as tools). Five spark settings at the warm stop:
**−4.4°** (`73`, 10 later in every row), **−2.8°** (`71`, 8 later),
**0.4°** (`67`, `69`, Stage Z 4), **2.8°** (`70`, `ecu3`: its idle-only
image left the warm idle on the original's rows, `ecu/README.md`,
*Which rows the idle runs on*), **3.3°** (the original, seven captures)
and **+9.8°** (`72`, 8 earlier in every row) — 14° in all.

| per degree of advance (earlier) | slope ± its error | r | read |
|---|---|---|---|
| air, 003 | −0.055 g/s (−1.7 %) | −0.98 | the charge, as reckoned (+7 to +11 % at 8 later: +12 % on `71`) |
| fuel, the counter | −0.023 l/h (−2.0 %) | −0.97 | 0.99 l/h at +9.8°, 1.31 at −4.4° |
| **3's floor** | **−0.13 ± 0.09 points** | −0.4 | **flat**; a slow burn +0.4 (six errors away), a dilution −0.08 |
| 3 over the stop, its weak strokes, its swells' share, 014 | within one to 1.2 errors of 0 | | flat |
| the common part (all four) | −0.046 ± 0.010 rpm rms | −0.80 | **later spark, rougher strokes** — on 1, 4 and 2, not on 3 (*cylinder by cylinder*, below) |
| the grade (`IdleHealth`), on 3's floor | −3.6 ± 1.1, −4.7 ± 1.1 | −0.7, −0.8 | the same: earlier calmer — on the images after top dead centre most of it a steady pattern, not scatter (below) |
| the slow swing of engine speed | +0.11 ± 0.03 rpm rms | +0.79 | earlier, a weaker lever: the swing larger |
| 2's level | −0.9 ± 0.25 points | −0.74 | 2 above the mean with later spark — read 14/12 night: 2 over and 4 under on 3's floor (*cylinder by cylinder*, below) |

(Thirteen captures, `58` left out of the floor: a level stop, its floor
−0.9 %; with it the slope is −0.08 ± 0.18, a slow burn 2.7 errors
away.)
- **Not a slow burn on 3.** A burn on 3 some 4.5° behind the others'
  would have put its floor at about −10 % at −4.4° and −4 % at +9.8°;
  it read −7.0 and −8.5. The test the series was built for (`plan.md`
  as of `8a72062`, *The spark series*) answers it: **H13's slow-burn form for 3 settled
  against** (`refuted.md` C37). **A dilution fits** (its −0.08 a degree
  inside the error) **but so does nothing** — the series could not tell
  those two apart, as `plan.md` said before it ran.
- **The spark is the others' and the governor's lever.** Later spark:
  more charge and fuel, a stronger lever, a smaller slow swing (the
  owner felt `73`'s idle calmer, "no jerking in the seat"), but rougher
  strokes on the other three (the grade 47 at +9.8°, 101 at −4.4° —
  most of that difference 2 standing out steadily, *cylinder by
  cylinder* below);
  earlier: the finest steps of the night (`72` graded 47, its floor 42,
  dips 0.1 a minute) under a slow swing half as large again (4.68; the
  owner felt more unrest in the seat). **A spark into a falling pressure
  burns less evenly** (*general*; `plan.md`, *the edge of stability*) —
  on 1, 4 and 2; 3's own scatter did not move (below).
- **3's swells and 014.** `72` stayed on its floor for 24 minutes and
  `71` 93 % of its time on floor or level; `73` swelled to −23 % in its
  ninth minute, `70` 58 % of its time — chance as before, no trend with
  the spark (r −0.04). 014 read 12.4, 0.53, 4.4 and 1.0 a minute on
  `70`–`73` — **and the air mass meter read low, high, low, high**: 014
  counts 3's weak strokes about twice as readily in the low state (S3),
  so the night cannot tell the charge's share in 014 from the meter's.
  By 3's state (S3, *What 014 counts, by cylinder*), the swells of −8
  and −10 counted 3.5 and 20 a minute where the original's December
  stops counted 62–200 and the two read in the high state, `58` and
  `69`, 117–119, at the same depth (`cylinders-share.csv`:
  their deepest −20 and −23 %, the original's −22 to −25).
- **What it costs**: about 2 % more fuel at the idle a degree later
  (1.31 l/h on `stagez-10.bin`, 1.10 on the original); the exhaust
  warmer by some tens of kelvin (*reasoned*, `plan.md`, *Safety past
  top dead centre*); the lamp never lit, 014 no higher.

**`70` read as what it was** (14/12, the cloud's review at *the
owner's request*; *measured*, `captures.csv`, `changecheck.py`'s minute
windows, 003 by engine speed; `ecu/README.md`, *How an axis is stored*).
The image's axes had been read one row off: `ecu3`'s image kept the
600 and 760-rpm rows and lowered every row from 960 up by 6°. **So `70`
is no sixth level of spark** — the table above takes it as the
original's 2.8° — **but the one stop with the spark made steeper
against engine speed and its level left alone**: 003 the original's at
760 rpm, 1.2° under it at 800, 6° under it from 1,000; the spark's gain
−0.28° a rpm against −0.21 to −0.22 on every other capture of December;
the air 3.07 g/s and the fuel 1.11 l/h, the original's.
- **Its slow swing is the lowest of the 54 captures**: 2.98 rpm rms
  (17 minute windows, their middle half 2.65–3.40) — beside the later
  images' 3.02–3.14 (`67`, `69`, `71`, `73`) and under the original's
  December stops (3.29, 3.45, 3.51, 3.79, 4.09 on `58`, `65`, `66`,
  `60`, `63`); the line through the series' levels puts 3.8 at its
  2.8°. **The later images' calmer slow swing was had here without
  their later spark, their air or their fuel** — it follows how hard
  the spark answers engine speed, as *The spark is the others' and the
  governor's lever* says, and that can be written into the table's
  rows directly. One stop of 8.5 minutes and 19 minutes of warm idle,
  under a swell (58 % of it) and the meter's low state.
- **Its strokes were rougher on all four with the original's burn**:
  the common part 3.16 rpm rms against 2.70–3.01 on the original's
  five December stops, a stroke against the one a cycle before −0.40
  (the original's −0.24 to −0.29, the later images' −0.30 to −0.32,
  `72`'s −0.22), the others' weak strokes 5.3 per 1000, the most of the
  twelve captures since `58`. The spark stood where the original's
  does, so **this is not "a spark into a falling pressure burns less
  evenly"**: a spark that answers each stroke harder makes the next
  cycle over-correct (*reasoned*). The series' "later spark, rougher
  strokes on all four" (−0.046 rpm rms a degree) is then partly the
  same thing — a later spark is a steeper lever too — and how much of
  it is the burn the series cannot say. The swell does not make it
  (`63`, 62 % in swells: 2.96; `60`: 2.70).
- **What the owner felt on `70`** (*owner*, 14/12, from memory, not
  noted on the night): "relatively OK"; asked again the same day,
  **certainly not rough and certainly not as bad as the +8 image
  (`72`)**, but not to be set against −8 or −10 from memory — his
  attention was on the advance that did not read as expected, the
  image seeming pointless then. Asked what the slow swing is, he
  recognises it as what he feels in the seat. On `73` he felt the
  smaller slow swing as "no jerking in the seat" and on `72` the larger
  one as unrest, with the finest strokes of the night — **confirmed
  14/12: on the +8 image he "certainly felt a rough idle, though
  IdleHealth was low"**; the seat goes with the slow swing, not the
  grade. If the seat
  follows the slow swing, the steeper spark is the lever for it and the
  level is not; the image that would tell is `plan.md`'s `ecu7`
  (*the owner*, 14/12; `steep.bin`, built the same day) — **it told
  otherwise** (`74`, below): the seat follows more than the slow swing.
- **The crank**: not lengthened by the image, by what is recorded
  (`ecu/README.md`, *Which rows the idle runs on*, *The start*):
  `crank_ms` 1,120 on `67` and 1,440 on `69` lie inside the original's
  own cold starts (1,152–1,376 ms on four at 13–20 °C; `69` started at
  4.5 °C), and the cranking spark in 003 follows the coolant on every
  image.

**`74`, the steep spark, read** (14/12, `ecu7`, `steep.bin`: the
idle's base spark 11.0° at 600 rpm, 4.25° at 760, −4.75° from 960, the
original's level at the idle; *measured*, `changecheck.py check 74
--before 58-66`, `cylscan.py --minutes`, the spectrum of engine speed
in the same minute windows as the slow swing by a scratch script, not
kept; one drive, a 28.5-minute warm stop, the meter high).
- **What was predicted, met** (against the original's December stops):
  the spark's gain −0.33° a rpm (−0.20; `70` −0.28), the advance 2.0°
  (3.3), the air 3.16 g/s, the fuel 1.13 l/h and the throttle 2.75°
  inside the original's, the common part up. **The slow swing 2.71
  rpm rms, the lowest of 45** (`70` 2.98, `73` 3.05, the original
  3.3–4.1) — −1.6 in its noise, one drive.
- **What it cost, more than reckoned.** The speed's swing did not go
  away, **it moved up in frequency** (rpm rms in each band, median of
  the minute windows):

  | | 0.2–0.5 Hz | 0.5–1.2 (the slow swing) | 1.2–2 | 2–3 | 3–4 | 4–5 |
  |---|---|---|---|---|---|---|
  | original, `61` / `64` / `66` | 2.0–2.1 | 3.3–4.0 | 2.7 | 2.1–2.2 | 1.1–1.25 | 0.5–0.6 |
  | `73` (−10, flat) | 1.46 | 3.05 | 2.37 | 2.37 | 1.40 | 0.59 |
  | `70` (half the tilt, above only) | 1.79 | 2.98 | 2.56 | 2.76 | 1.77 | 0.64 |
  | **`74` (the steep spark)** | **1.55** | **2.71** | 2.51 | **2.96** | **2.00** | 0.72 |

  A broad hump from 2 to 3.5 Hz (highest at 2.5–2.75 Hz, about every
  2½ engine cycles), not one line; `70`, half the tilt, half way. With
  it every figure of cycle-to-cycle over-correction at its extreme: **a
  stroke against the one a cycle before −0.47** (the lowest of 47; the
  original −0.24 to −0.31, `70` −0.40), **the common part 3.71** (the
  highest of 46, more than the 3.1–3.3 reckoned), **3's weak strokes
  43 per 1000 and the others' 9.8** (both the most of 46), **3 weak
  after a strong stroke 27 times as often as after a weak** (the
  original 2–18), engine speed 5.3 rpm up 0.1 s before 3's weak
  strokes. *Reasoned*: a stroke that runs the engine fast takes spark
  off the next cycles by the table and the governor together (about
  0.33° a rpm), and the marginal cylinder fails first on the later
  spark — the over-correction lands on 3. It is what `plan.md` had
  written as the sign against it, "the gain past what the governor
  bears", at a faster beat than the slow swing it was looked for in.
- **The seat** (*owner*, at the stop): "strange", the advance's fast
  correction or 1 at its worst; the earlier deeper misfires as if
  spread into more and smaller ones, the idle "arguing" more, hunting
  for the right combustion; **"now it rocks really unpleasantly"** in
  3's swell of minutes 15–18 (13:18–13:21: 3 at −19 to −23 %); **more
  unpleasant than nearly all of the night's images**; not calm with
  the A/C on either. **So the seat follows the 0.5–3.5 Hz swing, not
  the slow swing alone**: `73` (less slow swing, the fast band barely
  up) calmer, `72` (a large slow swing) unrest, `74` (the least slow
  swing, the most fast) the worst. 1 at its worst: not on the bus — 1
  stood at +4 to +10 % over the stop, −9.6 only in its first minute.
- **3's floor −9.4 %** (the original's −6.9; −2.6, `floor_d3=@H1`
  against): over the stop 3 at −14.5 % with its weak strokes 59 % of
  all (1 20 %, 4 16 %, 2 5 %), swells to −20/−22 % in minutes 6–7 and
  −19 to −23 % in 15–17 (46 % of the stop in swells), the floor −10 to
  −13 between. *Reasoned*: not a level of spark — the series' 14° left
  the floor flat (C37) — but the faster swing's weak strokes counted
  into it; the image's, gone with it.
- **014** 9.5 a minute at the stop (82 % of its 244 rises on 3) — **the
  most of any drive with the meter high** (0.5–5.1 before: `58`, `61`,
  `62`, `67`, `71`, `73`); S3. While driving, 17 rises at 1,760–2,920
  rpm and 15–37 % load (the owner noticed 014 counting while cruising
  at a light throttle): 51 an hour off idle, inside the original's
  33–96 an hour on `58`–`66`; the series' images had 5–20. `drivescan.py
  --vcds` puts only one of them off idle — its alignment of this log,
  not looked into (the VCDS log's own engine speed counted here).
- **The A/C's two minutes** (3,271–3,404 s): 3 at −13 and −10 %, its
  weak strokes 3 and 0 per 1000; 003 −3° against 1.2° in the five
  minutes before, 3.9 g/s; then a minute untouched, 3 −10.5 %. *Read
  here first as `0x0B87B` running under the A/C*; **`75` says
  otherwise** (S1, *`75`, the idle at 860 rpm, read*): the A/C took
  1.9° off there, where `0x0B87B` stands 7.5° lower than in `74`.
- **The crank** 1,152 ms at 22 °C — the original's own cold starts
  read 1,152–1,376 at 13–20 °C: not lengthened by the 600-rpm row's 11°.
- **Read**: `steep.bin` does not stay (`plan.md`, *`ecu7` read*);
  `ecu8` builds on `stagez-10.bin`. What stands from the series: a
  later level calms the slow swing at a cost in fuel; steepness calms
  it too, but past `70`'s it moves the swing up where the seat feels
  it worse and the weak strokes multiply.

**`75`, the idle at 860 rpm, read** (14/12 evening, `ecu8`,
`idle860-z10.bin`: `stagez-10.bin`'s spark, the idle curve's 20 °C and
85 °C points at 860 rpm; *measured*, `changecheck.py check 75 --before
73`, `cylscan.py --minutes` and `--vcds`, the band spectrum in the
slow swing's minute windows by a scratch script, not kept; one drive,
about an hour of queue, a 31-minute warm stop, the meter low). Every
rpm figure is read with the tenth it loses at 860 taken back
(`plan.md`, *The tools at 860 rpm*; ×1.10, 878 against 797 on the bus).
- **What was predicted, met** (against `73`): the idle **878 rpm** on
  the bus (860–870 in 055), the air **4.02 g/s** and the fuel **1.50
  l/h** up (reckoned 3.8–4.0 and 1.40–1.47; both a little over), the
  spark's gain −0.20° a rpm (`73` −0.24). **Against it: the advance
  −6.1°**, not `73`'s −4.4: the table gives −3.25° at both speeds (its
  760 and 960 rpm rows hold the same 29), so the 1.7° is the ECU's own
  taken off on top at 860 — *not known* why; the throttle 4.46°, the
  highest of 32, carries the air for it.
- **The swing, band by band** (rpm rms, the median of the minute
  windows; `75` raw, then with the tenth back):

  | | 0.2–0.5 Hz | 0.5–1.2 (the slow swing) | 1.2–2 | 2–3 | 3–4 | 4–5 |
  |---|---|---|---|---|---|---|
  | `73` (−10, flat, 797 rpm) | 1.46 | 3.05 | 2.37 | 2.37 | 1.40 | 0.59 |
  | `74` (the steep spark) | 1.55 | 2.71 | 2.51 | 2.96 | 2.00 | 0.72 |
  | **`75`** (860), raw | 1.60 | 2.79 | 2.06 | 2.16 | 1.54 | 0.71 |
  | **`75`**, the tenth back | 1.76 | 3.07 | 2.27 | 2.38 | 1.69 | 0.78 |

  With the tenth back `75` is `73` from 0.5 to 3 Hz, a little more
  below and above;
  the common part 3.13 (3.44 back; `73` 3.27), a stroke against the
  one a cycle before −0.37 (`73` −0.32). **The seat** (*owner*, at the
  stop): 3 in its swell and felt, "not that bad", the twitch the whole
  time, small but felt; **better than `74`, about the same as `73`**;
  in the queue the idle unsettled, "as if one cylinder now and then
  hardly fires at all". So **by the rule written before it, the
  flywheel was not the lever** (`plan.md`, *`ecu8` read*).
- **Cylinder 3** (not predicted): its floor −9.0 % (about −9.9 back;
  `73` −7.0, the range −9.6 to −0.9), over the stop −12.9 % — −16 to
  −20 % in its first five minutes, then −10 to −14 with no swell in
  minutes 10–25 (`73` 39 % of them); its weak strokes 22 per 1000 (`73`
  16; 61 % of all weak strokes 3's, 4 21 %, 1 16 %). **4 low beside
  it**: −6.4 % over the stop (the third lowest of 47), down to −13 to
  −16 % in the minutes 3 rose to −7 to −10 — the two trading places
  (minutes 11–12 and the A/C's). *Reasoned*: one drive; 4 is watched,
  not named. 014 at the stop 1.2 a minute, 88 % of 43 rises on 3
  (`73` 1.0) — not up; the "higher speed, 014 up" sign against it not
  shown.
- **014 silent for an hour** (*measured*, VCDS): `aktivováno` from the
  first minutes of the drive, yet **0 at every standing idle of the
  first log** (16:57–18:05: an hour of queue with standing idles whose
  bus showed 3 at −9 % and 25 weak strokes per 1000; once 16, on a lift
  at about 2,700 rpm at 17:30, cleared five seconds later — *this said
  "0 for the whole first log" until 14/12*, an independent review); its
  first count at an idle at 18:10:52, after the restart of about 18:02. The flashes before read `deaktiv.`
  for 5–10 minutes and then counted. *Not known* what held it; the
  first log's 014 is not a reading of zero, and `75`'s 014 is the
  second log's alone.
- **The A/C's two minutes and `0x0B87B`** (*the owner's idea*: the
  second spark table may be the A/C's; *measured*, 003 in the five
  minutes before, the two minutes, the minute after): `74` (`0x0B87B`
  the original's, 4.25° at its idle rows) **1.2° → −1.8°**, the air
  3.08 → 3.92 g/s; `75` (`0x0B87B` 7.5° lower) **−7.7° → −9.6°**, 4.06
  → 5.03 g/s. The A/C takes 2–3° off on both; were `0x0B87B` to run
  under it, the two images would part by about 7.5° there and they
  part by 1° (*reasoned*). **So the A/C's two minutes run on
  `0x0B850` too; where `0x0B87B` runs stays not known**
  (`ecu/README.md`). 055 was not read with the A/C on in `75` (its two
  reads at 18:06 and 18:43, the A/C off), so its link to the A/C is not
  read here; *general*: the idle air's adaptation learns with every
  load off, the A/C's compressor included, which is a cause of its own,
  not the spark table's.
- **The warm stop's temperatures** (*the owner's question*, not a
  symptom): **the coolant to 101.9 °C** (`73` 99.4, `74` 99.6, the
  original's December stops 98.5–99.6; **the highest of 47**), its
  lowest 95.1 (unchanged: 92.7–99.3 before); **the oil 104 °C at the
  idle, 106 at its highest** (`73` 97 / 98, `74` 99 / 100, the
  original's 92.7–101.9 / 92–105). *Reasoned*: the faster idle on a
  later spark burns a seventh more than `73` and 38 % more than the
  original, and a later spark puts more of it into the walls and the
  exhaust; the cooling still brings the coolant back to 95, so its
  top is the fan's cycle running higher, not a fault. **Whether warmer
  oil worsens the idle**: over 47 captures the oil at the stop goes
  with no worse grade (rank correlation −0.15), slow swing (+0.05) or
  3's weak strokes (−0.23, if anything the other way), but they span
  92–102 °C — 104 lies beyond them, so for it *not known*; inside `75`
  3 was worst in the stop's first minutes and calmer as it went on.
- **The crank** 704 ms (part-warm, 42 °C).
- **Read**: the prediction met but the advance; the seat and the bus
  agree the 860 idle calms nothing `73` had not; it costs fuel and
  heat. **The proposal was `stagez-10.bin` back**; the owner chose `ecu9`, 4 earlier
  (`plan.md`, Part 1).

**The spark series, cylinder by cylinder** (14/12 night, the cloud's
re-read of `67`–`75` at *the owner's question*: the images were to
show that a larger charge helps and showed the opposite, the slow burn
is gone as well — what is being missed; *measured*,
`cylscan.deviation()` minute by minute on every warm standing run of
eight minutes or more since `40`, the A/C's minutes and each run's
first left out; "3's floor" here is the minutes with 3 above −11 %;
scratch scripts, not kept as tools).
- **On 3's floor, per cent of a stroke against the four's mean**:

  | the advance at the stop | 1 | 3 | 4 | 2 |
  |---|---|---|---|---|
  | +9.8° (`72`) | +5.2 | −8.8 | +0.7 | +2.9 |
  | 3.3–3.5°, the original (`60`, `63`, `65`, `66`) | −1.3 to +6.2 | −6.8 to −8.6 | −0.7 to +8.3 | −0.9 to +7.5 |
  | 2.0° (`74`, the steep spark) | +5.0 | −9.4 | −1.9 | +6.3 |
  | 0.3–0.4° (`67`, `69`) | +4.0, +5.1 | −8.1, −5.2 | −2.5, −2.5 | +6.6, +2.7 |
  | −2.8° (`71`) | +1.7 | −8.1 | **−8.4** | **+14.8** |
  | −4.4° (`73`) | −0.9 | −8.7 | **−7.0** | **+16.5** |
  | −6.1° (`75`, 860 rpm) | +3.1 | −9.4 | **−11.9** | **+18.1** |

  **3's floor is where it was on every image; what the late spark
  moved is 2 and 4.** On the three images whose spark lies after top
  dead centre 2 stands 15–18 % of a stroke over the mean and 4 7–12 %
  under it. A degree earlier, over the 23 captures `40`–`74` with 003
  read: 2 −1.07 ± 0.31, 4 +0.80 ± 0.25, 1 +0.36 ± 0.20, **3 −0.10 ±
  0.28** — though 2 is less a line than a step, −1 to +7.5 from +9.8°
  down to 0.3° and +15 to +18 from −2.8° on. Against 1 alone 3 reads
  −6 to −15 on the original, −14 on `72` and −8 to −12.5 on the three
  late images: flat by that yardstick too.
- **The minutes with 4 under −9 %**: sixteen over 28 stops — `71` 6,
  `75` 4, `67` 3, `73` 2, `53` 1, **none on the other 23** — all but
  one on an image of 0.4° or later, nearly all with 3 on its floor.
- **3 and 4 trade places on the late images.** Within a stop, a point
  down on 3 goes with about a third of a point up on each of the others
  on the original (only 3 moves; 4 +0.06 to +0.67); on `71`, `73` and
  `75` with **+0.8, +0.8 and +1.2 on 4** and −0.5 to +0.1 on 2 — 3's
  swell comes as 4 recovers and 2 gives a little back, 3 and 4 together
  holding −15 to −21. It is in the slots' own steps as well, before the
  spread is undone (`71`, minutes 2–5 against 7–13: 3's slot −6.2 →
  −10.2 %, 4's −4.8 → +1.4). The original's mild form was seen 18/11
  (*Every cylinder at 3's floor and in its swell*: "2 and 4 change
  places on 3's long floors").
- **Not the spread's doing**, checked on each image's own weak strokes
  (the mean residual around every stroke 14 rpm or more under its
  slot's median, 83–134 of 3's a capture): the value before the own
  slot holds 0.30 of the own on `60` and `63` (`OWN_SHARE` 0.77), 0.38
  on `72` (0.73), 0.24 on `71`, 0.17 on `73` and 0.25 on `75`
  (0.80–0.85) — **the later the spark, the more of a stroke falls in
  its own slot**, as a later burn has it. Solved again with each
  image's own share the table moves by about a point (`72`: 3 −9.4;
  `71`: 3 −8.4, 4 −7.2, 2 +14.3; `75`: 3 −9.8, 4 −10.7, 2 +17.6).
  Nor the wheel's: it moves 2 with 3 and 1 with 4.
- **What the grade is made of on these images** (minutes 2 on of the
  longest warm stop, the A/C off: the grade as measured; from the
  stroke-to-stroke scatter alone, each slot's 30-s median taken out;
  from the steady pattern alone, every stroke at its slot's mean):

  | | measured | scatter alone | pattern alone |
  |---|---|---|---|
  | the original (`58`, `60`, `63`, `65`, `66`) and `72` | 39–63 | 28–40 | 0–16 |
  | `67`, `69` (0.3–0.4°) | 53, 62 | 32, 38 | 8–10 |
  | `71` (−2.8°) | 81 | 48 | 25 |
  | `73` (−4.4°) | 97 | 52 | 36 |
  | `75` (−6.1°, 860 rpm) | 102 | 52 | 42 |
  | `70`, `74` (the steeper spark) | 80, 99 | 52, 73 | 17, 20 |

  Of the rise from about 50 to 81–102 on the three late images some 15
  points are scatter; **the rest is the steady pattern lifted over the
  grade's dead band — 2's surplus, every fourth stroke.** `70` and
  `74` are the other kind, scatter. The scatter by cylinder (rpm, one
  standard deviation of the residual): `60`–`66` and `72` 1 3.2–3.5,
  3 4.0–4.6, 4 2.9–3.5, 2 2.5–3.0; the three late 1 3.9–4.2, 3
  4.5–4.7, 4 4.0–4.2, 2 3.1–3.2 — **1 rougher by a fifth, 4 by over
  a quarter, 2 by a seventh, 3 by a twentieth**, inside its own
  spread.
- **`71`'s first stop shows the pattern set in**: in its first two
  minutes (3 level at −1 %, about 100 s after a pull to 6,468 rpm; 003
  −0.5°, 3.4 g/s, the throttle 2.9–3.0°) 2 read −0.7 and 4 −5.3; from
  the third (003 −3.2°, 3.60 g/s, 3.4–3.5°) 2 +11.8 and 4 −9.7, 3 at
  −5 and sinking. The spark and 3's state changed in the same minute,
  so the stop does not tell them apart; on `58`, 3 level for 32 minutes
  on the original, 2 read −4.3.
- **The cranking speed by cylinder, tried and not readable**: 0x280
  gives a speed for each 180° before the first firing, and the idle
  after names the slots, but a start holds three to six such values on
  a starter still gathering speed, the first firings among them — over
  44 starts 3's slot reads −3 ± 7 rpm against each start's own line.
  No reading of compression from the bus.
- **Read** (*reasoned*; the lists' order not touched):
  - **C37 stands, and not by the mean's luck**: 2 and 4 moved opposite
    ways and cancelled in the mean the series leaned on; against 1
    alone and with each image's own spread 3's floor is as flat.
  - **"Later spark, rougher strokes on all four" was half of it** (*The
    spark series read*): rougher on 1 and 4, a little on 2, not on 3 —
    3's scatter is not the kind the spark sets — and most of what the
    grade added is one cylinder standing out steadily. **`IdleHealth`
    compared across images overstates the late ones**; the seat said as
    much (`73` felt calmer at 97).
  - **The series never made the charge that helps.** The late images
    carried 12–16 % more air (b7 21.7 → 23.0) and `53`'s electrical
    loads a tenth to a fifth, and 3 stayed; the A/C doubles the work a
    stroke (b7 41), and that is what thins 3's weak strokes and ends a
    swell (*Load smooths it*). So the images do not overturn "load
    smooths it": they show that the charge a spark map can make is not
    that load, and what it costs — which `roi-plan.md`, *Stage Z*, had
    reckoned by 13/12.
  - **3's floor has lost both readings it was given on 17/11** (*The
    floor and the common part read apart*: fuel short by a fixed
    amount, or a burn slowed by deposit) — the first to the mixture's
    mean (10/12), the second to C37. What stands, measured: an amount
    of the order of a tenth of an idle stroke's work that the fuel, 14°
    of spark, the charge from −9 to +16 %, the idle speed and an
    easy-burning gas all leave alone; gone where nothing burns; able to
    leave for 32 minutes (`58`). A cylinder whose mixture is right and
    whose burn answers the spark as the others' do, yet gives less, is
    **short of mixture at the spark, air and fuel together** — the
    review's "what 3 keeps", with "how it burns" taken out.
  - **Which of H1's forms that favours.** Burnt gas drawn back takes
    the air's place but slows the flame as well (*general*), and a
    slowed flame answers the spark; charge lost before the spark does
    not. And a valve late onto its seat — a stem dragging in its guide,
    pushed home once the pressure rises — loses an amount rather than a
    share, since a larger charge seats it sooner, where a fixed gap at
    a seat loses a share (*Off idle*). So **the form that loses charge
    in the compression fits the flat floor better than the one that
    dilutes**; S18's valve of 3, hung outright on 18/10, is its extreme
    (`refuted.md` D10). Not measured; how much of a dilution's 8 % would
    have answered the spark was not reckoned (the series' −0.08 a
    degree counted only the vacuum). **B1's wording follows it**
    (*agreed with the owner*, 14/12 night; *The idle's candidates,
    ranked*).
  - **For the leak-down, whenever it is made** (`roi-plan.md`): a valve
    of that kind is pressed shut by the tester's several bar — a
    cranking test's pressure may do the same (A4's 12 bar on all four)
    — so 3 is read at the lowest pressure the tester holds first.
  - **2 over and 4 under at a late spark is not explained.** It comes
    with the spark after top dead centre, or with the air that goes
    with it; it is there on 3's floor and fades in 3's swell; the
    borescope's order of deposit (3 > 4 > 2 > 1) does not give it — 1,
    the cleanest, gains nothing. An image's, gone with it: on `ecu9`,
    4 earlier, it should not be there (`72`). **Not a symptom** (*the
    owner's decision*, 14/12 night).

**After the pulls and after a calm drive, one night** (`66`, 10/12,
`step2`; *the owner's question*: why is the idle after a calm drive
calmer than after the pulls?; *measured*, `cylscan.py --minutes` and
`idledips.py --roughness` minute by minute, 003 and 004 beside them).
**The stop after twenty pulls** (277 s above 4,000 rpm in the 15
minutes before; 26.5 minutes): the first minute graded 97 — **1 at
−10 to −14 % for two minutes**, 3 at −3 to −4 (on `63` and `65` 1 sat
at +2 to +5 there: new, watched) — then **3 at −10 to −16 % from the
third minute** (graded 56–82), one swell to −17 to −23 % in minutes
18–21, −6 to −11 in the last four (41–57). **A restart** (the key off
11 s) did not lift it: 3 at −13 to −16 %, graded 49–82 over 2½
minutes. **Then five minutes of calm driving and a second stop** (six
minutes): **3 at −7 to −10 %, on its floor**, sinking to −12 % by the
sixth minute, graded 37–48, the calmest of the night (*owner*: "trojka
je teď na dně"). **What differs is 3's state alone**: the first stop
in a swell, the second on the floor of every warm idle since 24/9; the
air (003 2.9–3.3 g/s), the advance (3–5°), the supply (004 13.3–13.7
V), the coolant (94–99 °C on the fan's cycle) and the oil (97–101 °C)
alike. **Nor the air's temperature at the meter** (G42, 004, its first
reading through a stop): 11 → 45 °C through the first, 35–37 °C
through the second — and at the same 34–38 °C the first stop was in
its swell (−15 to −23 %) and the second on its floor. **Nor over every
stop with 004 beside it** (*the owner's question*, 10/12: the stops
seemed to him to differ by the air's temperature, the first warmer — is
the idle rougher as G42 rises?; *measured*, 60-s windows of warm
standing idle from the second minute, the A/C off: `66`'s stops,
`52`'s 17-minute stop, `53`'s stop of the loads, a window of `50`'s —
69 windows, G42 13–60 °C, the four captures with 004 at a standing
idle): **no**. Within a stop the air warms steadily (15 → 44 °C over
`66`'s first 25 minutes, 16 → 30 over `52`'s 17, 39 → 60 over `53`'s 26)
and the grade does not climb with it — `66` ρ −0.50 (55–81 in minutes
2–9, 42–51 in its last four at 40–44 °C), `52` +0.01, `53` −0.30 (its
loads beside it); each stop's mean taken off, r −0.27 over 67 windows,
about 4 points *lower* per 10 K; pooled −0.17. Across stops the same
air gives any grade: at 30–40 °C `66`'s second stop 40, its first 66,
`53` 52. **The first stop was not the warmer one**: 15–44 °C against the
second's 35–37, its warmest minutes among its calmest; only the minute
after the restart (48 °C, 79) was both. Within a stop the air's
temperature and the minutes since the stop began are one variable, so
an effect masked by a swell's timing cannot be ruled out, and it rests
on three long stops (*reasoned*: G42 reads the bay's heat soak; the
ECU meters the air by mass, so a warmer charge is not a leaner one). **What it fits**:
*How the symptoms relate*'s S1 ↔ the drive before (medium, 11/11) —
after high revs a stop starts rough, after a gentle drive it is level
or slowly worse — both halves, though the first stop did not settle in
5–8 minutes; and **driving lifts a swell for a few minutes, a restart
does not** — `63`'s blips (about three minutes), the sweeps before
`55`'s and `62`'s calm stops, now five minutes of calm driving. **What
it cannot say**: whether the pulls made the first stop's swell or the
second stop only ended before one — first swells have come 0–17
minutes into a long stop (median 2, `changecheck.py`), and over
nineteen long stops the high revs before predict nothing (t −1.3,
*From the beginning*). **A confound of this drive alone**: the first
stop was the first warm idle on fresh adaptations (032's idle cell and
055's learnt air learning from zero; −3.1 % and −0.80 g/s by the end),
the second came after half an hour of it; 001 was not logged, so the
lambda controller is not read (*reasoned*: a cell still learning leaves
the controller more to take away at idle, and 3's weak strokes sit in
its lean half, *The lambda controller's swing*). **What would tell**
(*reasoned*): a warm stop of 25 minutes after a calm drive with no
pulls — a swell in it puts the night's difference on the stop's
length, none on the pulls; **in the plan since 11/12 as `calm1`**, at
the owner's request (gentle, under 3,000 rpm, to oil 85 °C, VCDS 014
001 003 and the capture).

**3's swells more frequent since 8ae?** (*owner*, 3/12: "it may be
chance, but it is since the meter's plug was renewed"). The captures'
swells an hour and time in them (stops of ten warm minutes and more):
`60`, the first after 8ae, 11.8 an hour and 42 %; `62` 5.5 and 6 %;
`63` 2.4 and 62 % (one long swell); `65` 4.2 and 10.5 % — against
`56` 2.2 / 7 % and `58` 1.6 / 8 % the day before and November's `50`
12.4 / 41 %: **inside November's range, not a step at 8ae**; nothing
measured predicts the time in swells (*From the beginning*). **The
display's drives** (`displaylog.py compare`, 3/12, two a side):
`DrvHealth` 64 → 76, `DrvMisf` 4.8 → 9.2 a minute, `DrvWeak` −9.5 →
−15.3 % — the owner's direction; those of 5–7/12 as before 4/12; the
display out 8–9/12, back from 10/12. Watched, not read as 8ae's.

**The first captured stop on the canister** (12/11, `49`): the swell
as before (3 to −23 %, 37 of 40 rises on 3), then a step to −6 % and a
floor held fourteen minutes — the canister did not take away what tips
3.

**The swell's shape, and what the common part follows** (12/11–17/11;
`tools/swellscan.py`).
- **A sawtooth**: 3 deepens by 1.5–3 % of a stroke a minute for 3–8
  minutes, then **falls in 30–45 s**; up to three times a stop; every
  stroke of 3's is weaker in it; **a load masks it and does not end
  it**; straight after a fall 3 is nearly level (−1 to −5 %) for about
  two minutes. **Nothing on the bus shares the fall's time, and the mean
  mixture does not move with it.** The first swell comes 12–24 minutes
  into a warm stop on the display (5–6 after pulls); 3's floor held 24
  minutes once (22/11).
- **What the shape allows** (*reasoned*): a relaxation of **something
  physical** (it survives a warm engine-off), **driven by the idle's
  vacuum** (a load masks it), **that slows 3's burn** and **adds neither
  air nor fuel the MAF misses** — a seat holding burnt gas, fouling and
  burnt clean, or the inlet seat's crust (H1, H13); oil or coolant
  pooling, a lifter bleeding down or a deposit soaking fuel fit worse;
  **electrical causes fit the swell badly**. Not the purge (`refuted.md`
  C25). Left to tell them apart: the leak-down (9, *Kept for later*).
- **The common part**: 2.6–3.2 rpm rms at every warm idle since 24/9;
  it does not follow 3's swell; **three things move it — a load, the
  provider's gas and temperature** — no repair and no day. A constant of
  this engine as it stands: what H0 predicts and what a fixed fault on
  all four gives (the belt a tooth out). **The belt's renewal is its
  test.**

**The queue drive, and what the ECU sees through a swell** (12/11,
`50`): three swells and two falls in 14.8 minutes; the air mass
3.02–3.12 g/s, the lambda regulation's swing the same at −23 % and at
−5 % — no mixture moving under all four.

**The phone at the tailpipe through a swell and a fall** (`50`): **a
weak stroke is a louder pulse**, +15 to +22 %, so S1's dips and S2's
sound are one event; the loudest, +77 %, came two firings after 3's
deepest stroke — the owner's puff of about 17:20. **The phone on the
cam cover** (`52`): no once-per-cycle tick at 3's place, in the swell or
out (H1's lifter form, against).

**The first drive on the new N80** (14/11, `51`) and **the second drive
on the new N80** (15/11, `52`): 3 swelled as on the old valve; a purge
opened on purpose did not deepen 3, and the purge's phases did not time
the swell; **the purge's phases on the older captures** (15 of 40 stops)
the same (`refuted.md` C25).

**8h's plain idle and its loads** (15/11, `53`): ten minutes of plain
idle with no swell, then three swells with the loads; neither the rear
probe (036) nor the idle regulator (055, 18 stops) moves through a
swell.

**The first stop on the new gasket** (17/11, `54`; injectors 2 and 3
swapped the same night): **the deficit stayed on 3** (−12.4 and −10.3
%, 2 the strongest) — not the injector (`refuted.md` C29); **3's floor
−8.6 % and its swell to −21.9 % as before** — not the gasket (C28); the
common part 2.96, the grade 63. What is left with the cylinder is its
head and its injector's wiring.

**The advance, the cold fast idle, a warm engine-off and a coast-down**
(17/11, the fourth research).
- **3 gains 1.2–1.4 times what the others gain from the governor's
  spark** (clear in a swell, borderline on the floor) — a burn phased
  later, slow, diluted or lean (*reasoned*).
- **The cold fast idle keeps 3 level, and its end drops 3 within a
  minute** (−5.6 % with no weak strokes against −15.4 % with 22.6 at
  the same coolant and b7, 8 of 9 cold starts); 4 is the weak one in
  the fast idle and its cold weakness fades with the oil. *Reasoned*:
  speed, a denser charge or the enrichment helps 3 — a mixture or
  dilution limit, not a fixed loss of compression.
- **A warm engine-off does not reset 3** (four restarts): what builds
  the swell survives minutes without combustion.
- **Nothing of 3's own after a coast-down**: the overrun's deepest
  vacuum leaves nothing on 3 that shows.

**The floor and the common part read apart** (17/11 evening).
- **The floor is a fixed amount at idle speed, not a share**: in rpm of
  step 3 less 2 is −6.8 to −8.3 from b7 18 to 60, where the vacuum
  behind a seat falls by a third; it falls with speed, not load. **The
  swell is the other kind** — a load removes it. *Reasoned*: the swell
  driven by the vacuum (a seat, H1); the floor what fuel short by a
  fixed amount gives (H4's wire) — or a burn slowed by deposit, which
  the fixed amount does not tell apart.
- **The floor's level has not moved since 24/9** (−6.3 to −9.0 % to
  17/11, −6.5 to −9.4 since but `58`); **what moved is the time spent on
  it** (0–20 % of warm windows before 3/11, 21–81 % since).
- **About two fifths of the common part's variance is the bus's own
  measurement** (1.7–1.8 rpm rms on the overrun; the provider's gas 1.88,
  at that floor): the engine's own share is about 2.3–2.4 rpm rms, near
  7 % of a stroke, early-flame variation on all four that an
  easy-burning gas cures; the spark inside 0–6° does not move it.
- **The common part by cylinder**: 3 > 4 ≈ 1 > 2 at every capture —
  the order of the cold weak strokes and nearly of the deposit
  (`cylinders-share.svg`).

**Every cylinder at 3's floor and in its swell** (18/11): against the
mean of 1, 2 and 4, **on the floor 3 −9.7, 4 −4.4, 1 +1.6, 2 +2.8 %; in
the swell 3 −25.1, 4 −2.6, 1 −0.2, 2 +2.7** — **only 3 swells**; 4
holds a small floor of its own, not steady. **2 and 4 change places on
3's long floors**, over minutes (`47`, `49`; not explained). **1 and 2
against each other** drift about 2.5 % over minutes and differ by stop:
part of the common part.

**Before and after the canister and the new valve** (14/11): nothing in
the common part, the swell or the dips moved; 3's floor two points
shallower on `49`–`51`, back at −8.2 % on `52`.

**Every capture against every capture since 24/9** (29/11;
`tools/changecheck.py`): about sixty figures a capture in
`captures.csv`, each new capture set against every earlier one and
against the captures before the last change in its own drive-to-drive
noise, the longest stop in minutes 2–10 and 10–25; a change is read on
the prediction `plan.md` writes down before it (`predictions.csv`,
`changecheck.py score`).

![Every capture since 24/9](captures.svg)

**Before and after each repair, 24/9 to 26/11** (14/11, by hand; the
warm standing idle in 30 s windows, `swellscan.py --floors`):

| | the grade | 3's weak per 1000 | the others' | the common part | floor, share |
|---|---|---|---|---|---|
| `19`, the old MAF | 113 | 25 | 14 | 3.28 | 10 % |
| `24`–`30`, the new MAF | 83 | 23 | 4.2 | 3.08 | 2 % |
| `31`, `32`, the NGK plugs and leads, the intake gasket | 65 | 12 | 3.2 | 2.84 | 15 % |
| `36`–`38`, `40`, the DFI can, the VW plugs and leads | 61–65 | 13–18 | 1.6–3.2 | 2.66–2.82 | 0 |
| `42`–`54`, the 44K tanks, the oil, the map, the hydrogen, the canister, the gasket | 61–67 | 7–19 | 2.0–3.7 | 2.72–3.09 | 24–58 % |
| `55`, the earth brushed, the probes' sockets | 55 | 10 | 1.4 | 2.83 | 50 % |

- **The idle moved twice, both times at a repair**: the MAF (4 came up,
  the others' weak strokes halved; 3 and the common part did not move)
  and the plugs, leads and intake gasket of 10/10 (3's weak strokes 23
  → 11, the grade 87 → 62); the three parts of 10/10 cannot be told
  apart.
- **Since 12/10 the mean has not moved**; what moved is how the idle is
  made up — more floor, and the swells between as rough as September's.
- **The DFI can, the hydrogen**: a day's relief at most, nothing kept;
  **the 44K week** (23–27/10) cannot be read apart from four other
  changes, but 014's share of combustions halved inside it and held.
  **No cleaner shows on the bus** beyond that: the slow fall of the
  time in swells goes with the cold, not the cleaners' tanks (*From the
  beginning*).

**Each cylinder against the idle's 0.8 Hz swing, and how the weak
strokes follow each other** (11/11–14/11): 3 answers the swing no more
than the others; **a weak stroke comes in a spell of seconds on one
cylinder** (the same cylinder two to six cycles later 1.9–2.5 × as
often weak); the lull right after one no longer tells a mixture limit
from a spark limit (*Around a weak stroke*).

**Why the idle got worse in October** (19/10, *reasoned*): the rise of
16–17/10 came with the cleaner and the hard driving, and passed.

### S2. An occasional puff from the exhaust

*Owner*, at idle, long-standing — before the exhaust work, the injectors and
the MAF. Much weaker than S14's bangs, and in the owner's reading the same
thing smaller: **a misfire's unburnt charge going off in the exhaust**. On
12/10 he heard the puffs **come with the dips** (by ear, not aligned with a
recording). It outlived the resealed joint behind the converter (S6, closed).
**Heard again 26/10** (*owner*), at the warming idle between the two EPR
flushes, on the fresh oil with what EPR was left in it, and recorded by
phone (48 s). Read from the sound (the exhaust note at twice the firing
rate, 65.7 Hz; idle about 990 rpm): **no single stroke stands out** —
of about 1600, none above 1.45× the median pulse — but **four moments,
at about 0:03, 0:12, 0:24 and 0:37, where the exhaust note weakens by
about 20 % and the speed dips about 15–20 rpm for half a second**
(averaged over 0.25 s, so the true dip is deeper), the size of an S1 dip.
**Whether those four were the puffs he hears was never confirmed**;
12/11's recording aligned S2 and S1 instead (below).
**Heard again 9/11 night** (*owner*), standing at a warm idle with every
load off (coolant 92–96 °C, the reading before `plan.md` 8c's swap),
`IdleHealth` about 130 on the display; no capture, so not aligned.
**Heard 12/11 evening at about 17:20** (*owner*, at the tailpipe at
`50`'s last stop, 6p's phone beside it): **the first puff inside a
capture** — in the minute of cylinder 3's second swell at its deepest,
−21 to −23 % with eight weak strokes in 20 s (S1, *The queue drive,
and what the ECU sees through a swell*). "About" a minute is too wide
to name the stroke; the phone's recording, set by the door, can.
**Read that night** (S1, *The phone at the tailpipe through a swell
and a fall*): **every weak stroke on the bus is a louder pulse at the
tailpipe**, +15 to +22 % for a stroke 12 rpm down, so S1's dips and the
exhaust's sound are aligned stroke for stroke, as 26/10's recording
could not show; and **the loudest pulse of the four minutes, +77 % at
17:19:48.9 (3:37 into the first recording), came two firings after
cylinder 3's deepest stroke, −27 rpm** — the owner's reading of S2, a
misfire's charge going off in the exhaust, seen once. **The puff he
heard that evening was this symptom, the one he knows** (*owner*,
12/11 night); whether the pulse at 3:37 is the very one he heard he
has not said.
**17/11, on the new lower gasket and the swapped injectors** (*owner*,
about 06:57, `54`'s warm stop): **the puffs heard as before** —
unchanged by 8z, as 3's swell was (S1, *The first stop on the new
gasket*).
**After a puff the idle calms** (*owner*, 10/12, on the drive home, no
capture; added to S2 and S1 at his decision): **every time, for a few
seconds up to minutes, the idle settles after a puff**, as if something
cleared out of the engine, cylinder 3 or elsewhere. The same evening, at
a stop before the report, the display read cylinder 3's swell at −20 %
and `IdleHealth` up to about 90 (photographed). **The display's photographs
of that stop** (16:41–16:54, the cylinders' page, `display.csv`): 3 at
−9.5 to −14.5 with the grade 57–82 for ten minutes, then **a swell to
−22.5 at 16:51:17 and −26.0 at 16:51:37** (the grade 79, 95) — his
report came at 16:51 — **falling to −16.0 by 16:53:02 (64) and −3.0 by
16:53:46 (43)**, 3 near the others for the stop's last minute: a calm
after the swell's deepest, as he heard it, and as a swell ends.
**Read against the captures** (10/12, *measured*; every warm, named,
A/C-off standing idle of the captures since 24/9, `56`'s unplugged
meter left out; a script in the scratchpad, not kept): **3's deepest
strokes as the puff's stand-in** (`50`'s one aligned puff came two
firings after 3's deepest stroke), the grade (`IdleHealth`'s scale)
over 2–15, 15–60 and 60–120 s after each, against what any moment with
the same grade over the 55 s before it shows next. **No calm after
them**: 46 strokes of 22 rpm or more (one a minute at most, 18
captures) are followed by a grade **4, 6 and 12 points rougher** than
expected, the ordinary weak strokes of 12–18 rpm by 3, 2 and 5, random
moments by 0–3 — the deep strokes sit in rough stretches that go on;
inside a swell (3 at −15 % or deeper over the minute before) the
deepest are followed by **the same fall as any moment of a swell**: 3
back by 1.8 points over the next minute against 2.0, the grade 70 →
65 → 66 against 69 → 66 → 58. **So the bus does not show a deep stroke
ending a swell or calming the idle**; the calm he hears is a swell's
ordinary end (S1: it falls back in under a minute), which a puff
comes near because both come at a swell's deepest (*reasoned*). What
this cannot test: whether every puff is 3's deepest stroke — one puff
aligned (`50`); a phone at the tailpipe beside a capture would.

### S3. Misfires counted by the ECU at idle

*Condensed 2/12/2026 at the owner's request; every session's counts and
tables as they stood are in `git show fc201d5:docs/engine-health/open.md`,
under the same headings.*

**VCDS group 014**, 12–120 against VW's 0–5, on every drive since it was
first logged. No code is stored as a rule (P0300 only above 2 % over 1000
revolutions, `vcds.md`); **P0300 with P0303 was stored twice with no
cut** (12/11 night and 16/11, the lamp not lit; when in the drive not
known), and P0304 with P0172 in an old scan of 5/2019
(`vehicle-history.md`). On this car the lamp has come on the drive after
a static code and not for a sporadic one (*owner*, 22/11). **P0300 with
P0302 stored on 16/12** (`loop1`'s fault memory, before and after, both
35-00; on the morning's drives on `fuel134-adv8`, the lamp not lit, the
memory cleared by the owner the night before; **cleared again at
midday and not stored on `alt1`**, 110 minutes with a 57-minute stop
in which 2 took 69 of 014's 91 rises — the memory empty before,
only the cut's three codes after, the lamp only with the cut): **the first cylinder-2
code on record — the map's, not a new symptom** (*the owner's
decision*: 2 the one cylinder left at 128, S1, *`loop1` on the same
image*). *Not known*: whether 014's recognition gate reads `A6` or the
displayed load 256 × `A6` / D; if the latter, the altitude factor
`C00D`, which moved D from about 117 on `81` to 95–99 on `loop1`
(`plan.md` Part 2, *Where the idle sits on the gain maps*), moves the
recognition's coverage between days (A005.1's 43 % on `81`).

**When S3 closes** (*the owner's decision*, 12/11; **S1 closes with it**
since 26/11 night): **014 at 0 at a warm idle in the everyday state, on
three drives on different days, after the adaptations have settled**,
oil 95–100 °C, the whole idle long; not one rise on any cylinder. The
counter steps in twelves, so zero is the only reading inside VW's
specification. **Each of the three with the air mass meter's state
written beside it** (*the owner*, 9/12: `changecheck.py`'s `wot_b7`,
b7 at full throttle brought to 4,500 rpm — high from 180, low under
174): 014 counts a weak stroke of 3's about twice as readily in the low
state (*Against the air mass meter's state*, below), so a zero counts
only on a drive whose state is known, which takes a few pulls in 3rd or
4th, and the state is said with it.

- **Only at idle, and that is the car.** Detection switches off below
  about 20 % load (22–25 % at 1,400–3,000 rpm, 27–30 % above) and while
  speed falls faster than about 100 rpm/s; driving, new counts are rare
  and just above the cut-off (27/10's episodes went on after the pedal
  was greased, so not the pedal's; `refuted.md` D6). The odd values (13,
  15, 16 …) are **one misfire at a higher speed** — the weight grows with
  engine speed — or one caught where detection switches off at a lift.
- **The events are the S1 dips** (`tools/s3align.py`): half of 014's rises
  sit on a dip in the 1.5 s before (22 % by chance). **Whether it counts
  is decided by the load** (`refuted.md` C19): the A/C silences it, partly
  by the detector's own threshold.
- **What the number is** (5/11; `vcds.md`): **the misfires counted in the
  current window of 200 crank revolutions, times a weight**, reset at the
  window's end — about 15 s at idle; the weight 12 per misfire at idle
  below about 34 % load, 13 above. So **12 is one misfire in the last ~15
  s**, the usual 12–48 one to four in 400 combustions (0.25–1 %).
- **What it costs the converter** (*reasoned*): a misfire rate f heats it
  by about f × 2,500 K — **this car's idle 6–25 K, 33 K at the worst
  minute**, against the hundreds that melt a substrate. Not limited for
  the converter (*the owner*, 6/11).
- **What it counts** (5/11): **one stroke's loss against the one before**,
  a threshold of about 19 rpm at 28 % load rising 0.33 rpm per % of
  load; isolated weak strokes are counted, clusters and sags mostly not.
  `42`'s zero after the map's reset was the detector's state, not the
  engine (`refuted.md` C19); **fresh adaptations**, 17/11, read zero
  again until a restart after the pulls — which adaptation turns the
  count on stays open. **5/12** ("plan C", the battery out 4/12): **zero
  the whole session** — 28 minutes of warm idle, full pulls in 2nd to
  the limiter with engine braking, two restarts — while the display's
  `Misfires` read 8–13 a minute and its drives 5.9–9.7, as before
  4/12: the detector's state again, not the engine; "it often does not
  count after a battery disconnect" (*owner*). Not a reading for *When
  S3 closes* (fresh adaptations). **10/12** (`66`, `step2`, the ECU
  unplugged for Step 2; *the owner's question* why 014 did not count):
  **zero again at every standing idle** — 34 minutes of warm idle in
  three runs, detection `aktivováno` throughout but for the seconds
  after the restart — while 3 sat at −8 to −23 % (14.7 weak strokes per
  1000 at the stop; the bus's estimate 5.1 a minute, `65`'s 3.8 when
  014 counted 3.2); **a restart after the pulls did not bring it back**
  (on `54` one did); **off idle it counted**: six times at 2,080–3,320
  rpm — three caught at a lift where detection switches off, two
  single ones at 2,200–2,280 rpm and 28–31 % load, and **84 in five
  seconds at a steady 42 km/h, 2,080 rpm, b7 31–37** (04:07:15–20), the
  bus showing no stroke 15 rpm down there (in gear the car's mass damps
  one) — not named, watched. **Why, by the patents** (`refuted.md` C19;
  US 5,696,316, US 5,955,663 — the principle, not this ECU's
  calibration): the threshold stays high **per speed range** until the
  crank wheel's tooth errors are learnt there on the overrun; the drive
  gave seventy overrun cuts, all at 1,500 rpm and over, none near the
  idle's 800 — so the counting came back at the drive's speeds and not
  at idle (*reasoned*; whether unplugging the ECU clears the tooth
  adaptation, and which range the idle reads with, not known). After
  4/12's reset 014 counted again by `63` (8/12; none logged between).
- **When it starts counting** (15/12 evening, *the owner's question*
  on `80`; every capture with 014 logged, its first count against the
  start, the overruns, the pulls and the bus's weak strokes before
  it). On `80` **014 read zero for the first 72 minutes** — 28 after
  the restart, 24 of them at a warm standing idle — and then counted
  61 rises in 28 minutes; the bus's weak strokes (≤ −12 rpm) at the
  standing idle were **3.5 per 1000 before the first count and 3.2
  after**: the silence was the detector's, not the engine's. Across
  the captures the first count comes **within about 10 minutes** of
  the start on `19`, `29`–`32`, `35`, `37`, `39`–`41`, `44`, `46`,
  `50`–`53`, `55`–`58`, `60`–`63`, `65`, `68`, `69`, `72`, `73`,
  `76`; **later** on `43` (26 min), `47` (12), `49` (15), `54` (53,
  13 after a restart), `67` (19), `70` (19), `71` (50), `74`, `78`
  (11), `75` (33), `79` (13), `80` and `81` (about 24, on the road
  at 23:09:02, before the warm stop); **never at idle** on `42`, `66` and
  `77` (logged from its 49th minute to its 71st). **Neither a long overrun
  nor a restart turns it on**: `71` had twelve pulls and overruns of
  20–36 s, `77` eight pulls and overruns to 27 s, both with 272 and
  345 weak strokes at a warm idle before, and `71` counted only after
  50 minutes, `77` never; `80`'s restart was followed by 28 silent
  minutes. **What the late and silent ones share** (*reasoned*): all
  but `47`, `49` and `54` were the first drive after a flash or an
  unplugged ECU (`42`, `43`, `66`, `67`, `70`, `71`, `74`, `75`,
  `77`–`81`), with 098 run — but `72`, `73` and `76`, flashed the
  same way, counted within six minutes. So **a reset makes a late
  start likely, not certain**; what finally turns it on is not on the
  bus. For *When S3 closes* and for a change read on 014, **only the
  minutes after the first count are 014's reading**, and a drive that
  never counts is no zero.
- **`80` by the meter's state, at the stop and on the road** (the high
  state, HH, b7 188 at full throttle): after its first count and with
  the cut of 4 left out, 014 was non-zero in 23 % of its samples at a
  standing idle (median 12, maximum 36; 2.1 misfires a minute over 28
  minutes) and 6 % while moving (median 13, maximum 15; 1.1 a minute
  over 3 minutes); `79` (also high) 21 % and 1.8 a minute standing,
  13 % and 1.2 a minute moving. Both inside the high state's
  long-stop range (1.0–1.9, *Against the air mass meter's state*) or
  just above it.
- **Recognition off for part of the stop on `82` too** (56 %, the
  third capture so; the same image as `81`, the pulls high): by five
  minutes of the stop 29, 56, 12, 75, 45, 37, 85, 37, 72, 78 and
  90 % on, with 014's load at 25.4–29.1 % — on more as the load rose
  through the stop, as on `81` (24 % off, 26 % on).
- **`81` in the low state** (`LLLLLLLL`, b7 160 at full throttle,
  the first low drive since `76`): **4.07 misfires a minute at the
  warm stop over the time recognition was on** (48 events in 707 s,
  the 51 s after the reconnection included; 4.12 to the cut alone) —
  **and it was on for only 43 % of the warm idle** (`changecheck.py`'s
  `cover014`; A005.1), against 1.85 on `79` and 2.1 on `80` with it
  on throughout. **Recognition off for most of the stop is the two
  images with the idle's spark 8 steps earlier, `72` (31 %) and `81`,
  and no other capture** (83–100 % on all the rest with 014 at a warm
  idle; `45`, the hydrogen clean, 5 %): on `81` it went `deaktiv.`
  for stretches of 1–3 minutes through the stop, often just after a
  count; the advance does not tell on from off (003's median 9°
  either way), the load only loosely (014's 24.6 % off, 26.1 % on; at
  24 % off in 455 of 459 samples on `81`, on in 64 of 74 on `80`);
  what switches it is *not known*. So the rate is the ECU's own
  sample of 43 % of the stop — neither extrapolated nor read as zero
  for the rest. Against `79`/`80` it is the low state's
  long-stop figure (4.5 against the high state's 1.4), and **the
  load lower** (014's 25.4 % against 27.3, the spark's: a lower
  threshold, *What it counts*), as `plan.md` Part 2 reckoned for the
  spark ("not lower, possibly higher"); which of the two made it is
  not told by one drive.
- **The depth of a weak stroke and whether 014 counts it** (*the
  owner's question*, 15/12 night at the stop of `81`: does the dip's
  depth go with 014's figure?). Every pair of 014 samples on the long
  warm stop to 5 s before the padded cut mask (recognition on at both,
  at most 2.5 s apart, 600–1,000 rpm, the count not falling, five
  strokes or more), the deepest stroke on the bus in
  `cylscan.misfires_014()`'s window (A005.1; *this read 1,004 / 2,613
  / 2,373 intervals and 30 / 50 % until 16/12: those counted every
  idle run of the capture, the drive's short idles included, which
  held no rise*):

  | | intervals | above −8 rpm | −8…−12 | −12…−18 | −18…−25 |
  |---|---|---|---|---|---|
  | `79` | 1,890 | 2/977 (0.2 %) | 21/740 (2.8 %) | 28/166 (17 %) | 5/7 |
  | `80` | 1,681 | 2/864 (0.2 %) | 20/667 (3.0 %) | 32/138 (23 %) | 5/12 |
  | `81` | 705 | 3/394 (0.8 %) | 13/238 (5.5 %) | 25/68 (37 %) | 4/5 |

  **The chance of a rise climbs steeply with depth on all three.** The
  intervals with a rise had their deepest stroke at a median −12.8,
  −12.5, −13.5 rpm, those without at −7.8, −7.8, −7.4. Minute by
  minute 014's count against the bus's weak strokes r 0.64, 0.48,
  0.70 (29, 26, 12 minutes with 20 intervals or more). **So yes, and
  it is depth that 014 counts** — but not depth alone: most strokes of
  −12…−18 rpm go uncounted, and at that depth `81` counted about
  twice as often as `79`/`80` (its lower load and the low state, the
  bullet above) — on 68 intervals in the 42 % of its stop recognition
  was on; the last bin holds 5–12. The deepest stroke of a window does
  not say which cylinder 014 counted. *Reasoned*: 014's figure tracks how many strokes cross
  its threshold, and the seat's "strong jolts" are those strokes — so
  014, `IdleHealth` and the seat read one thing from three sides; the
  slow swing is none of them (*owner*: it does not matter in the seat).
- **What 014 counts, by cylinder** (12/11, the third research;
  `tools/cylscan.py --vcds`): each rise put to the cylinder of the
  weakest stroke before it. **014's count at idle is cylinder 3's
  misfires, with 4's beside them until the leads of 10–21/10, and 1 and
  2 next to never.** Against chance (the same pick 5 s before and after
  each rise) 3's lead is 83 % against 50 %, not 80 against 25; the names
  stand. **Repeated 14/12** (an independent review, then `cylscan.py`'s
  own pick moved ±3, ±5, ±7 and ±11 s inside the same stop, every
  capture since `42`): `42`–`66` **86 % against 52 %**, `70`–`75` **85
  against 51 %**; capture by capture the shifted pick gives 3 between 35
  and 61 %, and 27–29 % on `46` and `67`, the two where the rises
  themselves sat elsewhere. So the rises' share is a lean on 3 of some 35 points over
  what the pick gives anyway, not a share of misfires: how many of
  014's counts are 3's own is *not known* from the bus and 014 alone. **The last 30 days pooled, to 12/12 (`51`–`67`; `66` none,
  the reset's): 3 85 %, 4 10 %, 1 4 %, 2 1 %** (`changecheck.py
  share014`), the same to 13/12 (`51`–`69`); to 14/12 night (`52`–`73`)
  3 86 %, 4 10 %, 1 4 %, 2 1 %; to 14/12 (`52`–`74`) 3 85 %, 4
  10 %, 1 4 %, 2 1 %, **the same to 14/12 evening (`52`–`75`)**; 10/12's figure was 86 / 9 / 3 / 1.
  **To 15/12 (`54`–`78`): 3 73 %, 4 14 %, 1 11 %, 2 2 %** — the fuel
  factor's `76` and `78` put 3 fed and their rises on the weak one of
  pair 1/4 (named 1 on `76`, 4 on `78` by `cylscan.py`'s convention;
  S1, *The fuel factor series, read by pair*); `77` none. **To 15/12
  with `79` (`54`–`79`): 3 73 %, 4 14 %, 1 10 %, 2 3 %**; `79`
  (`fuel134`, named by the cut of 4) **3 32, 2 21, 4 4, 1 1** of 58
  rises at the stop, 1.9 a minute — the first capture where 2 takes a
  share: the weak one of each minute, 3 in its three sinks and 2,
  at −5.5 % of fuel, after them. **To 15/12 with `80` and `81`
  (`54`–`81`): 3 73 %, 4 13 %, 1 10 %, 2 4 %**; `81`
  (`fuel134-adv8`, named by the cut of 4) **3 30, 2 16, 1 1, 4 1** of
  48 rises at the stop (62 % on 3), 4.1 a minute over the 43 % of the
  stop recognition was on; of those the stroke
  at least 12 rpm down 3 20, 2 9, 1 1, 4 1. **To 16/12 with `82`
  (`54`–`82`): 3 70 %, 4 13 %, 1 10 %, 2 7 %**; `82` (`alt1`, the
  same image, named by the cut of 4) **2 69, 3 18, 4 4, 1 none** of
  91 rises at the stop (76 % on 2), **3.1 a minute over the 56 % of
  the stop recognition was on** (the pulls high, `HH`; `cylscan.py
  --vcds`, the cut's rises in: 2 59, 3 22, 4 7 of 88, of those the
  stroke at least 12 rpm down 2 26, 3 11, 4 3) — **the first stop
  where 2 takes most of them**, as the bus puts the weakness on 2
  (S1, *`alt1` read*). **Off the standing idle** (A008.3; over the
  20.6 minutes recognition was on while not in a standing run): 23
  rises, 1.1 a minute — 15 of them at 760–800 rpm, standstills too
  short for a run, and 8 at 1,240–2,280 rpm at a load of 25–30 %; so
  the counter runs off idle too, at a light load, at about a third
  of the stop's rate.
  **`alt2` and `alt3`** (`83`, `84`, 16/12 night, the same image, no
  stop and no cut — so no names): counted alike on all three drives
  (every rise with recognition on, in standing runs of 30 s and more
  and outside them; `alt1`'s cut left out), **`alt3`'s 9½-minute
  part-warm idle 34 rises over 560 s of recognition, 3.6 a minute**,
  and its second, hot stop of 49 s one more (*split 17/12, A010.3:
  "35 over 10.1 minutes" pooled the two*; `alt1`'s stop 3.0, warm);
  **off the standing idle 0.25 and 0.26 a minute** (3 over 12.1 and
  11.7 minutes of recognition on) against `alt1`'s 1.7 — short stops
  and slow rolling among them, so no rate for cruising is read from
  it. **At 1,700–2,900 rpm and a light load** (b7 under 45) the
  counter rose **with recognition on**: once on `alt3` (2,360 rpm,
  25.4 % load, 0 → 13, 48 km/h; 20 s of such driving with recognition
  on), seven times on `alt1` (88 s), never on `alt2` (14 s) —
  *corrected 17/12, A010.3: this said those rises came with
  recognition off on all three*. Rises are counted, not the counter's
  sum (a rise of 24 is one). No P0302 on either.
  `share014` unchanged by them (no named standing rise in either).
  **`image`** (`85`, 17/12): **no rise through the drive out, the
  pulls or the 47-minute stop**, with recognition on for 74 % of the
  stop — **not a reading of zero**: the write had cleared the crank
  wheel's adaptation and the threshold stood at its coarse value
  (*Misfire detection in the code*, below); `misf014` is left out of
  `captures.csv` for it (`changecheck.WHEEL_UNLEARNT`). The first
  rises came on the way home, 9 minutes after 204.1 showed the first
  band learnt (the two logs of the way home hold 4 and 5 rises, at
  the last stop, which no cut names after the driving between: not
  put on a cylinder). `share014`
  unchanged by it; **read again 17/12 night without `76` and `78`**
  (their stops have no names, A011.1): **to 16/12, `55`–`82`: 3 80,
  4 9, 1 4, 2 7 %** of 22,320 counts (*until then* 3 70, 4 13, 1 10,
  2 7 % of 25,668, with the 3,348 of `76` and `78` on the old rule's
  names).
- **Misfire detection in the code** (17/12; the laptop at the car,
  checked in the cloud; `ecu/README.md`, *Misfire detection*). Three
  things decide whether 014 counts, and none is the engine's:
  **the crank wheel must be learnt** — on the overrun fuel cut at
  1,520–2,520 rpm, some 380 slow cycles, forgotten by every write;
  until then the idle's threshold is 10 where it is 4 to 5, and a
  dead cylinder (about 7) stores nothing, as `85`'s cut of 4 did not;
  **the load must be at or over the gate** — `A6` 30 at 800 rpm, 32
  at 1,000 — and the idle's `A6` runs 27–33 since the spark went 8
  steps earlier (recognition on for 31 % of `72`'s stop, 43, 56 and
  74 % of `81`'s, `82`'s and `85`'s; 98–100 % on every image before);
  and the coolant's term, nothing warm. **So 014's rate on the +8
  images is a rate per minute of recognition, over the part of the
  idle with the larger charge** — the weaker minutes are the ones it
  leaves out — and is not compared with the images before as it
  stands (*reasoned*). **The gate goes to 26 at 800 and 1,000 rpm in
  the next image** (*the owner*, 17/12; `plan.md` Part 1). VCDS
  blocks **202** (each cylinder's last roughness), **203** (the
  wheel's residual) and **204** (what is learnt) read it directly
  (`vcds.md`).

  **The four fuel drives whole, by cylinder** (16/12 night, *the
  owner's question*: which cylinders 014's rises sat on through
  `79`–`82`, the driving too; `drivescan.py --vcds`, each run named
  by its cut of 4 from the first stroke to the last, the cut's own
  rises out, each rise against the same pick 5 s before and after —
  the most uneven cylinder wins that pick by chance, so the last
  column is what chance gives). **The names hold through each
  drive**: at every standing idle of 25 s or more in the cut's run,
  20 in the four drives, 1 is the strongest cylinder by those names,
  the long stop reads as `cylscan.py` reads it, and the wheel's
  parity agrees with the cut in all four.

  | | rises | 1 | 3 | 4 | 2 | by chance: 1 / 3 / 4 / 2, % |
  |---|---|---|---|---|---|---|
  | every standing idle of `79` | 69 | 3 | **34** | 5 | 27 | 23 / 33 / 20 / 24 |
  | of `80` | 61 | 6 | **40** | 2 | 13 | 21 / 39 / 16 / 24 |
  | of `81` | 48 | 1 | **28** | 3 | 16 | 12 / 32 / 14 / 42 |
  | of `82` | 118 | 3 | 28 | 15 | **72** | 18 / 26 / 19 / 36 |
  | moving, to 1,200 rpm, the four drives | 15 | 1 | 3 | 6 | 5 | 26 / 21 / 21 / 32 (of 38) |
  | 1,200–2,820 rpm, b7 under 45 | 16 | 6 | 7 | 2 | 1 | 4 / 39 / 14 / 43 (of 28) |
  | 1,200–2,820 rpm, b7 45 and over | 3 | 1 | 0 | 1 | 1 | 9 / 36 / 9 / 45 (of 11) |
  | over 2,820 rpm | 0 | | | | | |

  **At a standing idle 014 follows the weak one of the pair** — 3 on
  `79`, `80` and `81`, 2 on `82` — and 1, the strongest, is counted
  far under chance (13 of 296, chance a fifth). **Off the standing
  idle it counts little, and nobody's**: 34 rises in the four drives
  (`79` 11, `80` 2, `81` 1, `82` 20); over 1,200 rpm 19 in the 46.6
  minutes recognition was on there, and none over 2,820 rpm in 14.6
  minutes. **Moving at up to 1,200 rpm 3 no longer leads** (3 of 15;
  on the original two thirds, *Off idle*, C): `82` has five on 4,
  all in the warm-up (618–1,294 s), and five on 2, rolling at idle
  speed. **At 1,200–2,820 rpm with a light pedal 2 has 1 of 16**
  — *provisional* (the audit's A009.8): the table's chance, 43 % on 2,
  took 8 of its 28 picks from rises outside the band, and it turns
  with the shift. With the rise and its pick both in the band 2 has 7
  of 20 at ±5 s and 4 of 29 at ±2 s, 1 has 1 of 20 and 8 of 29 (the
  tool now asks for both; the table's last column is the older
  rule's). So 014 does not show by itself that 2's weakness ends at
  the standing idle; the bus has its own reading: at a light pedal 3 is still
  7.3 % of a stroke under 2 on `82` (`80` 7.7, `79` 11.6;
  `changecheck.py`'s `light_32`), on the drive whose stop had 2 14 %
  under 3. **1 has 6 of those 16** (chance between 1 of 20 and 8 of 29, by
  the shift), strokes 29–89 %
  of a stroke down, four of them on `79` at 836–1,703 s; on the
  original the rises under load were 8 on 1 and 7 on 3 of 20 (*Off
  idle*, C) — the same split, on small numbers; *watched*, not a
  finding. *Reasoned*: the fuel factor moved what 014 counts at the
  idle and at the crawl, and left what it counts above 1,200 rpm
  where it was.

  | captures | rises | 1 | 3 | 4 | 2 |
  |---|---|---|---|---|---|
  | `24`–`39` (24/9–18/10) | 840 | 26 | **544 (65 %)** | 252 (30 %) | 18 |
  | `40`–`54` (21/10–17/11) | 406 | 17 | **324 (80 %)** | 55 | 10 |
  | `55`–`62` (26/11–2/12), cold idles included | 507 | 18 | **384 (76 %)** | 96 | 9 |
  | `63`–`64` (8/12, after the belt), cold idles included | 310 | 8 | **291 (94 %)** | 7 | 4 |
  | `65` (8/12 late evening, `first1`), the cold idle with none | 87 | 6 | **79 (91 %)** | 2 | 0 |
  | `66` (10/12, `step2`), every adaptation reset | 0 | — | — | — | — |
  | `67` (12/12, the first on Stage Z, every adaptation reset), the warm stop | 14 | 2 | 4 (29 %) | **8** | 0 |
  | `68` (12/12, the garage after it, 014 for 2.6 minutes) | 1 | 0 | 1 | 0 | 0 |
| `69` (13/12, `ecu2b`, Stage Z 4), every standing idle | 93 | 6 | **78 (84 %)** | 9 | 0 |
  | `70` (13/12, `ecu3`, the original's idle spark), the warm standing idle | 151 | 4 | **132 (87 %)** | 14 | 1 |
  | `71` (13–14/12, −8 every row), the same | 23 | 0 | **21 (91 %)** | 2 | 0 |
  | `72` (14/12, +8 every row), the same | 29 | 0 | **24 (83 %)** | 5 | 0 |
  | `73` (14/12, −10 every row), the same | 32 | 1 | **28 (88 %)** | 2 | 1 |
  | `74` (14/12, `ecu7`, the steep spark), the same | 244 | 13 | **199 (82 %)** | 24 | 8 |
  | `75` (14/12, `ecu8`, the idle at 860), the second log only | 43 | 2 | **38 (88 %)** | 3 | 0 |

  Exceptions, each one stop: `46` after the clean and its cut on 4 (4
  led); **`58`'s level floor — ten single misfires in 34 minutes, none
  of them 3's** (4 five, 1 two, 2 two), so **S3's count is 3's swells
  and floor, not a floor of its own**; `60`'s house stop after a key-off
  (24 of 38 on 4, the bus 4 −9 %, 3 −11 %) and `61`'s cold idle (12 of
  16 on 4) — 4 ahead at short or cold stops, watched; `62`'s cold idle
  24 of 26 on 3; **`67`'s calm warm stop on Stage Z, 14 rises, 8 on 4**
  (the weak strokes 1 40 %, 3 29 %, 4 28 %) — a stop with 3 never in
  a swell counts others', as `58`'s did. **`69`** split the other way
  (*the owner's proposal*, 13/12: 014 read in the swell and out of it):
  the count rose by 1,008 in the stop's first ten minutes, 3 in a
  swell, and by 108 in the 17½ after — **about a sixteenth of the
  swell's rate** with 3 on its floor or level. **By 3's state, 30-s
  windows of warm standing idle** (13/12; *measured*, an ad-hoc script
  over `cylscan`'s runs and `misfires_014()`, not kept; 014's count a
  minute; swell under −15 %, floor −15 to −5, level above −5): **the
  original map's December stops** (`55`, `56`, `58`, `60`, `62`, `63`,
  `65`) **swell 128, floor 31, level 3.0** — the floor 12–50 stop by
  stop, never zero; **Stage Z 4**: `69` swell 131, floor 26, level 1.7,
  as the original; `67` floor 6.5, under every original stop. So an
  image that leaves 014 near zero outside the swells would show on one
  capture only against a floor of 12–50; `67`'s 6.5 is the one so far.
  **The spark series, 14/12** (the same split rebuilt, ad-hoc, not
  kept; it gives `69` 117 / 28 / 2.0 where 13/12 read 131 / 26 / 1.7,
  `67`'s floor 6.3): **`70`** (`ecu3`, the original's idle spark, the
  meter low) swell 194, floor 39; **`71`** (−8 every row, high) swell
  3.5 over 3.4 minutes, **floor 7.4 over 34 minutes**, level 0;
  **`72`** (+8, low) floor 54 over the 6.5 minutes 014 was on (the
  flash had it `deaktiv.` for the stop's first 3.4); **`73`** (−10,
  high) **swell 20 over 8.2 minutes, floor 8.6 over 21**. The rises
  87, 91, 83 and 88 % on 3. **So the floor near 7–9 on both later
  images, as on `67`** — but all three in the meter's high state, in
  which the only original stop with a floor long enough, `62`, read 16
  (S1, *The spark series read*); **the swells' 3.5 and 20 a minute**
  are under every stop before, the high ones included.
- **How deep a stroke is counted**: at 20–28 % load a stroke 20 rpm and
  more under its median about two times in three, 11–14 rpm one in seven;
  at 31–36 % load one in three at best.
- **014's own load at a warm idle has risen since October** (*the
  owner's observation*, 8/12 night: "it never goes under 30 since the
  garage"; *measured*, every 014 sample at a warm standing idle,
  760–840 rpm, oil 95–103 °C, the A/C off, the lights on; *ad-hoc
  script, not kept*): **23.8–26.5 % in October, 28–31 % in November,
  32.0 on `56` (1/12), 31.6 on `63` and 33.5 on `65`** (8/12) — the
  highest of 26 captures; `64`'s short stop 27.7, `62` 26.9, `58` 27.3.
  So a slow climb, not a step at the garage; under 30 in 0–2 % of the
  samples on `56`, `63` and `65`. **The air did not climb with it**:
  003's 3.06–3.19 g/s, b7 21–25, the fuel 1.10 l/h and the idle speed
  as before — within a stop the load follows 003's air (r 0.64–0.85),
  but **between captures the load a gram of air rose, from 7.7–9.1 in
  October to 9.6–9.7 on `55` and `60` and 10.3 and 11.0 on `63` and
  `65`**, higher on the colder days (r −0.62 with the day's mean
  temperature on fourteen captures to 26/11; no record for December).
  How the ECU reckons it is not known here (*reasoned*: corrected for
  the intake air's temperature or a learnt factor). **The reset took it
  back** (`66`, 10/12, the ECU unplugged for Step 2): **28.9 %, 9.4 a
  gram**, and flat (27–31 %) over 34 minutes of warm idle while G42 at
  the meter went from 11 to 45 °C — **a learnt factor fits, the intake's
  temperature does not** (*reasoned*, one drive); **not climbed back
  on the drive home of 10/12** (VCDS only, five drives after the reset):
  **25.8–27.0 % at its 13-minute warm stop, about 8.7 a gram** (003
  3.06 g/s), the lowest since October. **Why it matters to
  S3**: the detector's threshold rises with load (*What it counts*,
  above; the weight 13 from about 34 %), so the same weak stroke counts
  less often at 33 % than at 24 % (*reasoned*). **Part of S3, not a
  symptom of its own** (*the owner's decision*, 9/12; flagged 8/12
  night). A count of 12 is a real, nearly
  whole misfire of one cylinder; **S3 closes when cylinder 3 stops
  misfiring**.
- **On `steep.bin`** (`74`, 14/12, the meter high; S1, *`74`, the
  steep spark, read*): **9.5 a minute at the warm stop, the most of any
  high drive** (0.5–5.1 before), 82 % of 244 rises on 3 — counted where
  the steep table's cycle-to-cycle over-correction multiplied 3's weak
  strokes (43 per 1000), so the image's, not the meter's. **While
  cruising at a light throttle** (*the owner* noticed it counting
  almost regularly): 17 rises at 1,760–2,920 rpm and 15–37 % load, 51
  an hour off idle — **the original's rate** (33–96 an hour on
  `58`–`66`, counted the same way from the VCDS log's own engine
  speed); the series' images had 5–20. **Not a change to S3** (*the
  owner*, 14/12: a note on this drive).
- **On `idle860-z10.bin`** (`75`, 14/12, the meter low; S1, *`75`,
  the idle at 860 rpm, read*): **1.2 a minute at the warm stop**, 88 %
  of 43 rises on 3 (`73` 1.0) — not raised by the faster idle. **None
  in the hour before a restart** though `aktivováno`; counted from the
  restart on. Not a reading of zero.
- **On the fuel factor's images** (15/12, `76`–`78`; S1, *The fuel
  factor series, read by pair*): **`76` 8.6 a minute at the warm stop,
  the meter low, 6 % on 3** — 1,680 of 2,196 weighted rises on the slot
  `cylscan.py` names 1, 360 on 4: the weak one of pair 1/4, not 3;
  **`78` 3.6 a minute, the meter high, 3 % on 3** — 1,020 of 1,116 on
  the weak one of 1/4 (named 4; 1 if the names are turned, S1). 014
  follows the weak stroke wherever the fuel leaves it. **`77` counted
  once in the whole session (12, at 1,880 rpm while driving) and
  nothing at its 22-minute stop**, recognition `aktivováno`
  throughout, though the bus holds as many weak strokes as `76`'s (an
  independent review: 216 of 12 rpm against 225); not known why — the
  detector's state after the flash suspected, as on `42`, `66` and the
  first hour of `75`. **Its count is a window, as always**: it climbs
  in steps of 12 and falls back to 0 (on `76` and `78` as on every
  capture before), so only its rises are read (`MISF_WEIGHT`), never
  its level — not a change of 014.
- **Against the air mass meter's state** (9/12, *the owner's question*;
  H23, *The idle in the two states*): on the original map **4.5 a
  minute at the warm stop on the eight drives whose meter read low at
  full throttle, 1.4 on the six high** (p 0.013; 3's share of them 91
  against 71 %), holding with the high revs before the stop and the
  date held out; over all 24 drives, the remap's included, no link. A
  lead, not a finding (28 figures on sixteen drives). **The drive home
  of 10/12 against it** (VCDS 014 003 020, no capture, one drive):
  **all thirteen pulls high** (463–502 mg a stroke and 83–90 g/s at
  5,200–5,800 rpm, where `step2`'s low pulls read 397–425 and 68–74),
  yet **014 counted 5.0 a minute at its 13-minute warm stop** (64 in
  12.9 minutes; 2.8 in the first six, 6.8 in the next seven) — a high
  drive counting as the low ones do, above the long stops' high range
  of 1.0–1.9. **The stop's own 003 read like a low drive's**: 3.06 g/s
  and 3.6° of advance, where the low drives read 3.05–3.10 and
  3.4–4.1° and the high 3.16–3.38 and 2.6–3.2 (H23, *The idle in the
  two states*). So on this drive 014 went with **what the ECU reckoned
  at idle**, not with the state at full throttle — the road H23 already
  names (the reckoned load and advance), and one more sign that the
  idle's state and the pull's need not be the same (*reasoned*, one
  drive, no bus to count 3's weak strokes). **Its two weak
  points checked** (the sixth research, 9/12): `42`, among the high,
  read 0 on fresh adaptations — the detector's state (`refuted.md`
  C19), not the engine — and left out the rest still part (p about
  0.03); on the stops of nine warm minutes and more alone **every low
  drive counted more than every high one** (seven against four: 2.7–11.2
  a minute against 1.0–1.9). The low drives had more high revs before
  the stop (*Weighed*, H23), which stays the other reading. **Per weak
  stroke of 3's on the bus** (9/12, *the owner's question* "is the idle
  the same and only 014 different?"; `captures.csv`, `42` out): the bus
  itself reads the low drives somewhat rougher — 3's weak strokes 13.6
  against 6.7 per 1,000, the dips 6.3 against 2.8 a minute, neither
  apart (p 0.13, 0.09) — and **014 counts 0.82 on 3 for each of them
  against 0.39, the two ranges touching only at 0.6** (0.59–1.34 against
  0.15–0.60, p 0.003), while its count on the other three is the same
  (0.42 a minute in both). So about half of the fourfold on 3 is the
  ruler, half a rougher 3 the bus cannot prove — **the ruler as on
  24/9** (`refuted.md` A11: a meter reading less air, a lower load, a
  lower threshold; *reasoned*), with two reservations: 014's own load
  is not lower on the low drives (it may be reckoned from the fuel,
  which is the same; which load the threshold takes is not known), and
  **the remap's drives, all high, counted 0.34–0.83 per weak stroke**,
  like the low ones — either the remap moved the threshold or the
  meter's state is not the whole of it.
- **014 on 3's floor and in its swell** (18/11): since 10/11 on the floor
  about 0.5 rises a minute (0.03 % of combustions), in the swell about 8
  (0.5 %) — sixteen times the floor's rate. **How deep 3 must be for 014
  to count** (26/11): **no edge at −15 %, a steady climb from about −7**,
  doubling with every 3–4 points deeper (about one a minute at −7 to −11,
  12 at −20 to −25); the deficit is mostly strokes that burn short, the
  misfires its tail. 4 counts hardly at all at the deficits it shows.
- **Three properties to keep in mind** (`refuted.md` A11, A12): steps of
  12; off below about 20 % load; its sensitivity per dip moved five- to
  fiftyfold with the MAF. **014 is a yes/no witness, not a ruler.**
- **An estimate of it on the display since 4/11** (`Misfires` on 0x604):
  no minute in which 014 counted read zero on it. **Set against 014
  stroke by stroke** (*the owner's question*, 8/12 night; `65`'s
  28.6-minute stop and `63`'s 25 minutes, the firmware's estimate
  replayed by `idledips.misfires()`; *ad-hoc script, not kept*):
  **the count** — `65` 110 on the bus, 92 misfires on 014 (3.8 and 3.2
  a minute), `63` 168 and 285; **the minutes** — r 0.69 and 0.80, no
  minute with a count on 014 and none on the bus, but **014 counts more
  in 3's swells and the bus more on its floor** (`65`: minutes 0–17 the
  bus 72, 014 47; its swell, minutes 18–21, the bus 26, 014 47);
  **the strokes** — only 26 of `65`'s 87 rises (96 of `63`'s 265) have
  an event of the bus's in the second before them, against 7 (34) by
  chance: the two count mostly different strokes, the bus a fall under
  a moving mean, 014 a stroke against the one before (*What it
  counts*); **the cylinder** — 014's rises 91 % on 3 (94 % on `63`),
  the bus's events 62 % (73 %), 81 % (92 %) of those with a stroke
  12 rpm down. So they agree in the minute and in the cylinder, and in
  the count as far as a stop's mix of floor and swell allows, not
  stroke by stroke — the same on both stops.
- **The clearing of 24/10** reset 032 and left 055: read 032 before any
  clear.
- **By era** (`misfshare.py`; warm standing idle, share of combustions):
  0.38 % from 11/9 to 18/10, 0.17 % from 21/10 to 10/11, the canister's
  days 0.35 % with the longest silences (12.2 min), the new valve
  0.08–0.31 %; at the long warm stops since 26/11 **0.23 % (`55`), 0.27
  (`56`), 0.09 (`58`), 0.52 (`60`, after fourteen pulls) and 0.09
  (`62`); after the belt 0.71 (`63`, after eighteen pulls, 3's swell
  holding through minutes 10–25; 95 % of its rises on 3); `first1`
  0.20 (`65`, one five-minute swell in 29 minutes; 91 % on 3); `step2`
  0 (`66`, the reset's)** — 014's misfires a minute about 10 before 10/10 and about 3–4
  since, held for the circumstances no trend since 12/10 (S1, *From the
  beginning*). **No repair since 10/10 stopped it.**
- **At the limiter, 17/11** (`54`): 014 rose nowhere under load; with 3
  level at full load the owner reads the P0303s as not set high in the
  revs (*reasoned*, it fits). On the pulls of every capture since, no
  rise.
- *Reasoned* (2/12): the calmest stops of a drive came after two sweeps
  in neutral to about 3,500 rpm twice (`55`, `62`) — two stops, not a
  rule; watched.

### S4. Knock retard on cylinder 4 — near the limiter on 2 beside it — and 4 a little short under load

*Condensed 2/12/2026 at the owner's request; every log's figures as they
stood are in `git show fc201d5:docs/engine-health/open.md`, this heading.
Widened 12/11 (the owner's decision) by 2 at the limiter and by what 4
gives under load.*

**What is seen.** Groups 020 and 022/023: cylinder 4 retards in steps up
to 13.5–15 °CA, on tip-ins after a coast or a gearchange and on hard
pulls, **never at idle**; within VW's 0–15 while driving. Cylinders 1–3
read zero in almost every sample below 5,300 rpm. **The same on both
maps** (3/11; the advance at 3,500 rpm 19.5° on both, `refuted.md` C33), on every set
of leads and with the injectors swapped (17/11).

**By speed** (full load, 014 at 80 % and over; the share of samples that
retard):

| drive | 3,000–4,700 rpm | 4,700–5,300 rpm | above 5,300 rpm |
|---|---|---|---|
| 21/10 (`40`, the remap) | 4 31 %, to 11.2; 1 17 % | 4 40 % | 4 11 %, 1 22 % (few) |
| 3/11 (the original map, two drives) | 4 in 1 of 72 | 4 46–47 %, to 6.0 | 4 45–93 %; 2, 3 under 10 % |
| 12/11 (`49`) | **4 29 %, to 12.7** | 4 53 % | **4 84 %, 2 57 %** |
| 17/11 (`54`) | 4 19 % | 4 30 % | **4 96 %, 2 44 %**, 1 28 %, 3 16 % |
| 26/11 (`55`) | 4 24 %, to 12.0 | 4 40 % | **4 51 %, 2 51 %**, 3 22 %, 1 never |
| 1/12 night (`58`) | 4 1 of 29 | none | 4 38 % |
| 2/12 (`62`, eight pulls) | **4 28 %, to 9.0** | 4 26 % | **none in 24** |
| 10/12 (the drive home, VCDS only, thirteen pulls, all high) | 4 5 %, to 2.2 | none in 27 | 4 16 %, to 4.5 |

- **4's retard at 3,000–4,700 rpm stays on every drive**; **the top
  band's retard on 2 and 3 comes and goes between drives** with nothing
  changed at the sensors (all four at once only on 17/11; 4 alone on
  1/12 and 2/12) — *reasoned*: charge, fuel and air temperature on the
  day rather than a fault, or the meter's state (below).
- **Against the meter's two states** (9/12, *the owner's question*: did
  the last logs show less knock? *measured*, the samples of the table;
  H23, *What the maxima follow*): **the last two 020 logs retarded
  least** — the four cylinders' mean retard summed, above 4,700 rpm,
  0.0–1.2 °CA on `58` and `62` against 1.2–8.7 on 12/11–26/11 — but
  **they were the two coldest drives** (−4.9 and −3.5 °C at the hour)
  **and both in the meter's high state**. Above 5,300 rpm the four
  drives in the low or middle state (`43`, `49`, `54`, `55`) retarded
  1.7–8.7 °CA summed, the four high ones (`40`, `42`, `58`, `62`)
  0.0–1.4 — apart, but four against four (p 0.03) with the weather
  mixed in: the pair of one afternoon, 3/11, `42` high and `43` low at
  5.6–5.8 °C, 1.4 against 1.7, and `55`, low at +0.3 °C, still 3.5.
  *Reasoned*: a meter reading low gives a lower load and the map more
  advance (003 at full throttle 1–2.5° more on the low drives, H23), so
  more for the knock control to take back. **No 020 from 2/12 to 10/12**:
  `63`–`65`, all three low, logged 014 001 003 by the protocol, so
  whether the low state knocks more is not read, and will not be:
  `first3`, which was to log it, left the plan 17/12 with the cap
  itself, and 020 rides with the next image's pulls (S8; `plan.md`
  Part 2, *The spark at the top*). **The drive home
  of 10/12** (VCDS 014 003 020, no capture, all thirteen pulls high):
  above 5,300 rpm 4 in 16 % of 25 samples, to 4.5 °CA, the others
  never, **0.60 °CA summed** — inside the high drives' 0.0–1.4; at
  3,000–4,700 rpm 4 in 5 % of 62; 2 once, 3.0 °CA at 5,400 rpm off
  full load; the low state still not logged with 020. On 26/11 4 reached 15.0 °CA, VW's limit, on
  tip-ins on the motorway right after the pulls.
  **16/12**: the low reading is the ECU's cap on the load, moved by
  its altitude factor (H23, *The low state is the load's cap*) — the
  same lower load and the same extra advance, with the fuel reckoned
  on the cut load besides; whether 020's retard follows the cap pull
  by pull is not read.
- **2 is the strongest cylinder at a warm idle**, which makes its retard
  at the limiter odd (*the owner*) — but **not odd for knock** (*general*):
  the cylinder that fills and burns best makes the highest peak
  pressure, so it knocks first after 4; 3, which gives least, retards
  least. Odd only for a fault in 4's window (H5).
- **Not the rev limiter** (12/11): the retard starts at 5,300–5,500 rpm
  while the engine still climbs freely, comes cylinder by cylinder in
  0.75° steps, and the limiter sits at about 6,300 rpm.

**What cylinder 4 gives under load, from the bus** (12/11 night;
`tools/drivescan.py`): **4 gives 2–4 % of a stroke less than 1** — the
two cylinders the crank wheel reads alike — from 1,600 rpm up, at every
load from part to full, on every drive since 24/9; at part load too,
where 020 reads no retard, so the retard is not all of it. At idle 1
less 4 about +3 to +5 % since the VW leads (+10 before; S1, *The long
view of 1 and 4*).

**Why 4, and why the other way round from 3** (*reasoned*): **it is
not the other way round** — 4 is a share short at every load, 3 an
amount short only at a small charge; two things, not one cause with two
signs. For 4, three readings: **real knock from the crust on 4's crown**
(H13; against as the whole: 4 is short where it does not retard, and
the clean of 9/11 was followed by more retard); **4 fills or burns a
few per cent less** (the crust round its inlet seat, runner 4's gasket
edge, less lift; on its own it would make 4 the least likely to knock);
**something mechanical at 4 that does both** — a valve, lifter or lobe
that lifts short, is heard in 4's window with no load (S5) and ticks
once a cycle (S22): the one reading that takes S4, S5 and the 2–4 %
together, H5 with a part named; against it, 2 beside 4 at the limiter.
**What would tell**: the stethoscope above each cylinder hot and VW's
tappet check, on 4 as well as 3 (*Kept for later*, 9); 026 in neutral
after any work on 4's valve gear; 8w (G66, 4's spells at a warm stop).

**In the hypotheses** (12/11; no fit-table symbol changed): H5 stays,
weakened at the top; H13 and H14 stay (H14 closed 2/12, `refuted.md` C33; the middle band is not the
remap's); H6 fits that S4 changes between logs; the shared sender earth
is against (`refuted.md` C26); H1 nothing — 3 retards least. **The
idle's ranking is untouched**: S4 is outside it (*owner's decision*,
9/10).

### S5. Cylinder 4 reads high in group 026 (knock sensor voltage)

With no load at all, standing in neutral, cylinder 4 reads 20–70 % above
cylinder 1 from about 1,400–2,700 rpm; above about 3,350 rpm the excess
moves to cylinder 1. So **not knock** — knock needs cylinder pressure.
At idle all four sit on the floor. 1 and 4 reading twice 2 and 3 is
explained without a fault (`refuted.md` B2). ⚠ 026 includes the ECU's
amplifier factor, and 1 and 4 are probably on different sensors.
**26/11** (`55`, two warm sweeps): as before — 4 over 1 by 53 % at
2,000–2,700 rpm, so neither the probes' sockets nor the brushed earth is
in S5. **2/12** (`62`, one sweep): **not as before** — 1 over 4 by about a
fifth at 1,400–2,600 rpm and 4 over 1 by 43–46 % at 2,600–3,200; 020 at
zero throughout. *Reasoned*: a band that moves between two warm sweeps a
week apart with nothing done at the sensors points at a source that
depends on the day — a part resonating with temperature, or the engine's
own noise at the speeds held — more than at a sensor's contact. One
sweep: watched; the garage at Step 1 (8/12) found nothing else
(*the owner*: "jinak nic"; `idle-log.md`).

### S8. Less willing above about 5,000 rpm at full throttle — reopened 17/12/2026

*Closed 4/10 as "loses breath above 5000 rpm" (`refuted.md` D3: after
the hard drive of 4/10 the car pulled better at the top); reopened
17/12 evening at the owner's word.*

**What is felt** (*owner*, 17/12, `85`, the first drive on the fitted
throttle model): the pulls less willing above about 5,000 rpm,
"weaker again".

**What is measured** (H23, *The pulls after the fit*; `ecu/README.md`,
*Full throttle on the fitted model*): **not less fuel** — the most a
stroke of any drive and the richest front probe; **the spark 3.5–5°
later** at 4,500–6,000 rpm than on the days with the load on the cap
(21.8 / 22.5 / 24.4° against `81`'s 24.0 / 25.9 / 29.6°), the map
read at the load the engine has; the torque the acceleration needs
0–5 % under `81`'s above 5,000 rpm, inside what the bus tells apart.
So the seat has a mechanism and the bus no figure for its size.

**The cause is read in the map, not one the hypotheses differ on**:
until 16/12 the ECU's cap on the load made the pulls read the spark
map one to two columns to the left; the fit ended that. **No column
is added to the fit tables** and the idle's ranking is untouched —
like S4 it stands outside it; H23's entry carries the reading.

**What is done about it** (*the owner*, 17/12 evening; `plan.md` Part
1, *Next*, Part 2, *The spark at the top*): the next image raises
nineteen cells of the main spark map — up to 3° at 4,600–6,520 rpm,
each row on the columns of load its pulls read; **at the pulls' own
load, `A6` 137–141 to 5,500 rpm and 121 above 6,000, they add +2.25 /
+3.0 / +2.9 / +1.5° by band: `81`'s spark to 5,500 rpm and 2° under
it above** (*the owner*, 17/12 night, before the write: the corner
moved onto those columns; *as first built*, on the columns 110–140
for a load of 120–128 the pulls do not have, it gave +1.1 / +2.0 /
+2.4 / +1.6° — the audit's A011.2 — and the audit asked that it be
left so) — and
**020 is logged through its pulls**, because on the capped days the
knock control was taking that advance back from 4 and 2 above 5,300
rpm (S4). The rule it is read by is written there before the write.

**It closes** when he says the pulls are back and 020 has read
inside the rule on two drives — or when he takes the top end as it
is. **Those two drives are winter's**: 5–10 °C outside in the week of
the write (*the owner*, 17/12), the kindest air for knock, so 020
rides with the pulls once more on the first captured drive at about
20 °C or over (`plan.md` Part 1, *Next*, step 9) — a reading of the
map's margin, not a condition for closing this.

### S11. A hiss at the back of the engine at a warm idle

*Owner*, from 26/9; outlived the new breather and cover gasket. Heard
**on the right side, near the throttle or the hose from the MAF**, only
with his head by the hoses (14/10); moving and covering the hose by hand
changed nothing. On 16/11 heard clearer **a head's height lower**, to his
ear a fault; **17/11 still there on the new lower gasket** — **not the
lower joint** (`refuted.md` C28). Left: the throttle's own air past the
nearly shut plate (*general*) or a leak ahead of the probe (H2). No test
planned.

### S12. The drive's unevenness — the speed wandering at a held pedal, a hopping at a light pedal

*Condensed 2/12/2026 at the owner's request; the full text, S20's
included, is in `git show fc201d5:docs/engine-health/open.md`, this
heading. One symptom since 25/11* (*the owner's decision*: S20, the speed
wandering, joined it; each hypothesis kept the stronger of its two
marks, the ranking unchanged). **The jerk at a crawl left it for S30 on
2/12** (*the owner's decision*: the driveline's play); S12's marks
re-read on it and kept, the hopping and the wandering carrying them.

**Since the image of 16/12** (*owner*, 17/12, `85`, the first drive
on the lambda loop's smaller swing and the fitted throttle model;
recorded here at his word, 17/12 evening): **the tip-in cleaner, and
the hesitation after an upshift with the pedal floored again gone**.
*Felt*, one drive; nothing on the bus measures it. *Reasoned*: the
load is no longer clipped at the cap as the throttle reopens — on
`85` the load field touched its top only in the first sample after
each reopening, where before the fit it stood there through the pull
— so the fuel after a gearchange is reckoned on the air the engine
takes (H23, *The pulls after the fit*). The hopping and the wandering
were not named in it: *not known* whether they changed; the display's
days on the next image say.

**The hopping at a light pedal** (*owner*, 25/11): a small hopping at a
light, steady pedal, like a bad lambda probe but milder. **Off idle the
stroke-to-stroke scatter is largest at a light pedal and the same on all
four** (*Off idle*, F) — the common part, not 3 — and **the same after
the probes' sockets were renewed** (`55`, `refuted.md` C31). At the
owner's "teď" on 26/11 (21–25 km/h, 1,615–1,960 rpm) **the pedal sat at
its rest 80 % of the time, touching 49–57 about once a second**, no 014
rise, no cylinder of its own: the edge where the ECU passes between its
closed-throttle control and part load (*reasoned*). **What would tell**:
the hopping with the pedal held clearly off its rest, with "teď".

**The edge is the throttle body's idle switch, and the engine swings
with it** (*measured*, 3/12; ad-hoc scans over `tools/torquesim.py`'s
`load()`, every `_z1` capture). **The owner, 2–3/12 night** (the
display's video, 00:09): at a crawl he feels the car jerking at the
moments the display's pedal flicks 0–6 % — the flick firmware 2.0
smooths on the display (`docs/firmware/frames.md`, *The pedal*); the
engine still gets it.
- **A switch, not the plate**: 0x280 b5 never takes a value between
  its rest and the first step — 35, then 45 and up on the new throttle
  body; 38, then 44 and up on the original (`17`, `19`, `24`). The ECU
  holds the rest value while the idle switch is closed (*general*: this
  throttle body carries one; not from a datasheet). **The new throttle
  body (2/10) is new with its switch, and its switch clicks audibly;
  the original's never clicked** (*owner*, 3/12: he took it as worn).
- **At a crawl it flicks in a rhythm, and the engine swings with it**:
  runs of four or more flicks 0.3–0.5 s apart, mostly in 2nd, on every
  capture with driving since 25; b7 swings 5–8 Nm and engine speed tens
  of rpm in step (`50` at 14 km/h: b5 35 ↔ 55 every 0.39 s, b7 31 ↔ 39,
  1,926 ↔ 1,951 rpm). **The engine's speed about its trend over 0.4 s in
  2nd is 1.3–1.8 times as unsteady while the switch flicks** (rms 9.0
  against 5.6 on `47`, 10.0 / 5.6 on `50`, 8.5 / 6.0 on `55`, 10.2 / 8.0
  on `62`) — a loop through the driver's foot: the torque step moves the
  car, the foot moves on the pedal, the switch flips again (*reasoned*).
- **The new throttle body flicks far more often**: 11–20 % of 0.4-s
  windows in 2nd at 8–35 km/h since 2/10, 0–0.5 % on the original's
  three captures with driving — three drives with little 2nd gear (46,
  277, 109 s), so a lead, not a measurement. The new switch opens 10 raw
  counts above rest where the original opened 6; the cable was taken up
  1–2/10 and slackened 27/10 (`vehicle-history.md`).
- **Not a fuel cut** (*measured*, 3/12, `50` at 841–843 s): the
  injection time (0x288 b6) holds at 43–45 through every flick; only b7
  swings. The forums' form — a switch stuck closed above the overrun
  cut's engine speed, the fuel cut on and off (*general*, VW forums of
  older cable-throttle engines, no AQY source found) — is not what this
  car does. What the ECU changes at the flick (the advance, most likely,
  *reasoned*) is not on the bus; 003 logged at a crawl would show it.
- **No test** (*the owner's decision*, 3/12: he lives with it; the
  switch's flicking is not the idle's).

**The speed wandering at a held pedal** (S20 until 25/11): hard to hold
the speed steady since the job of 1–2/10, which fitted the new throttle
(Pierburg `7.03703.13.0`) and took up the cable's slack; seen also
during the EPR flush of 26/10 (soft: the stick, P0507 and 055's
learning were in it). **The pedal works the throttle by a cable**, so
what wanders is the plate or the engine's torque at it. **A held plate
holds the car on every throttle** (`42`, 3/11), and since the pedal was
greased (27/10) the plate is held as still as on the old throttle — **this
part lives in the pedal, the cable and the plate**, a little better since
(*owner*, 28/10). Not S1: above idle with the pedal held.

**To catch any of it**: "teď" in the chat at once on a captured drive;
the capture reads the stroke, the load, the pedal and the cylinder.

### S14. Bangs from the exhaust on a downshift without a blip

*Condensed 2/12/2026; the full text in `git show fc201d5:docs/engine-health/open.md`.*
*Owner*, 4/10: on a downshift **without a throttle blip** a series of
small bangs, 1–2 s after the clutch comes up; with a blip almost never;
warm; more muffled since the joint behind the converter was sealed.
**27/11, made precise**: **on engine braking as well, loudest downhill in
2nd**, lasting well beyond the 1–2 s the ECU still injects for, **at a
steady rhythm of about 1.5 Hz** (his guess from memory), different from
S2's puff; perhaps S17's resonance at a lower frequency.
**What the bus says** (`coastscan.py`): on an overrun in gear the
injectors shut 0.8–1.6 s after the lift and stay shut to about
1,400–1,750 rpm, so **a downhill in 2nd is fuel-cut nearly throughout**.
*Reasoned*: after the first second what sounds is not commanded fuel
burning, and a 1.5 Hz rhythm at 2,000–3,000 rpm does not follow the
engine's cycle — a part with a period of its own, the engine rocking on
its mounts the other way on the overrun and pressing the exhaust or the
flex against a stop (S17's knock), fits better than a burn. The first
1–2 s, still fuelled, may be the thin charge burning unevenly (more
large steps there, on no one cylinder, 6/11). **What would tell**: the
phone in the cabin through a downhill in 2nd (does the rhythm follow
engine speed?), the clutch in briefly on the same hill where safe;
asked of the garage at Step 1, **which found nothing else** (8/12,
*the owner*). Otherwise the owner's to watch
(*owner's decision*, 4/10).

### S17. A new exhaust sound, from a new place

**A full symptom since 27/11** (*the owner's decision*). *Owner*: a
resonance on the exhaust **over a wide band of engine speeds** (first
heard 15/10 at about 2,200 rpm); under the car on 25–26/11 he moved the
exhaust by hand and heard **metal knock on metal, as on a stop**, and
**suspects the flex pipe right behind the manifold** (H2's second zone).
Not the heat shields (new clips 31/10, still heard) and not the joint
behind the converter ("held as if nailed"). **Asked of the garage at
Step 1: nothing else found** (8/12, *the owner*; how far they looked
not reported). He suspects one link between S17, S14 and S5 ("only
guesses"). *Reasoned*: a flex whose liner or braid has broken rattles in
this way through a band, and one cracked through leaks between the
probes (H2); a part vibrating near the engine reaches G66 through the
block (H5), and S5's 4-over-1 peak sat at 2,000–2,700 rpm on 26/11, the
band S17 was heard in. 014 counts about 2.3 times as often at
2,000–2,400 rpm on the road (p about 0.005, 6/11) — a candidate link,
not shown.

### S19. P0172 stored, too rich — with one start that died at once

**032's idle cell — every reading, what the data say and its causes
ranked — is `lambda-adaptation.md` since 28/11**; this entry keeps P0172
(*condensed 2/12/2026; the full text and the reading table as they
stood in `git show fc201d5:docs/engine-health/open.md`*).

**16556 / P0172, bank 1 too rich, 35-00**, found on the night of 24/10,
**the first since 5/2019**, in the same window as **the one bad start**
of that afternoon (caught and died at once after 4 hours parked nose
uphill); **suspected to be one event** (*owner's decision*, 24/10): one
cause that puts in too much fuel, once at the start and once later in
closed loop (*reasoned*). It cannot be dated more closely: this ECU's
memory carries no freeze frame. **What sets it is not known**: not the
idle cell reaching −10 % as VCDS shows it (−12.5 % for 40 s on 25/10
left the memory empty). **Not back since.**

**What stands** (`lambda-adaptation.md`): **the idle cell −4 to −9 % on
every settled reading since 25/10, the part-load cell +2 to +9 %** —
a standing cause below the code's threshold. **No repair moved the idle
cell towards zero past its noise**: both MAFs, both sets of injectors,
both pairs of probes, both maps, the fuel, the regulator's reference
(C20), the purge (C30), the meter's plug and the ECU's earth cleaned
(C27), the probes' sockets (C31), the new rear probe (C32) — **but the
first drive after the earth was brushed, 25/11, −1.6 %**, back at −6.3
by the next day (C27, not revived on one drive). The −6 % is the
engine's own, learnt with the purge valve shut. The misfires make it
richer, not leaner (an unburnt charge reads lean); a meaningful intake
leak would push the other way (`refuted.md` A7). **Left**: fuel from the
oil through the breather (M1, ranked first, *agreed with the owner*;
8ag), a leaking injector or high fuel pressure (8u), the ECU's supply
(H22) and its earth — **renewed 10/12** (`plan.md` Step 2), read on
this cell over the drives after it: from zero to −3.1 on the first
(`66`), then −6.3 and −5.5 (10/12) — back in the band, so not the
earth (`refuted.md` C27).

### S22. A tick once per engine cycle — reopened 11/11 night

*Closed 9/11 as the hydrogen clean's own sound (`refuted.md` D11) and
reopened 11/11 night at the owner's decision; condensed 2/12/2026, the
readings in `git show fc201d5:docs/engine-health/open.md`.* **Heard warm
with no clean**, after a hard motorway run, "the same pattern, only
quieter" (*owner*). **Read** (12/11): in the 2–12 kHz envelope the
once-per-cycle rhythm stands about 7 times the median, **one of the four
firings 1.2–1.4 times the mean in every window**, loud in about a
quarter of cycles — **the same once-per-cycle part every engine-bay
recording has carried since 12/10, at its usual size**; it did not grow
after the hard drive, as a lifter bleeding down hot would have. One
microphone does not name the cylinder. **The cam cover above 3, 15/11**:
no once-per-cycle tick at 3's place or any other. **Off idle, in neutral,
2/12** (*the owner*: a clacking in waves at about 2,400 rpm, one valve of
3 his suspicion; **part of S22**, *his decision*): the once-per-cycle
line 11–18 times the median and above the firing line, waxing and waning
every 1.5–2.5 s — not comparable in size with the idle's (the cabin,
another speed). *Reasoned*: it fits a lifter or valve (H1), one injector
or one cylinder's burn alike. **Tests**: the stethoscope above each
cylinder, hot, at idle and held at about 2,400 rpm in neutral, and VW's
tappet check (*Kept for later*, 9).

### Other — not symptoms, but they touch this file

**Oil temperature.** 0x420's `OilTemp` is `raw − 60` °C
(`docs/firmware/can-decoding.md` question 10). A bias moves both sides of
every comparison alike.

**The remap.** The ECU (VW `06A 906 018 EJ`, Bosch `0 261 206 327`) was
remapped in 6/2018, "mild"; **written back to the original on 3/11** at
the tuner; the files compared privately, never in this repository: only
full load changed (`refuted.md` C33). The tuner: the map should not affect the idle.

**Water under the tailpipe during the clean** (9/11): expected after half
an hour at 2,000 rpm with no load (*general*). Not a symptom (*the owner's
decision*); it would bear on H20 only if water kept dripping after a long
warm drive.

**The brake pedal is soft and long** (*owner*, 9/10): hydraulics, a
matter for a garage.

**Oil on the underside** (26/10): the gearbox leaks and the old cover
joint's oil was left on the sump (*owner*, 31/10); **since 29/11 S28**:
a hose at the sump leaks too, so a falling dipstick level is no longer
oil burnt alone.

### S26. A loud squeal from the engine bay now and then — reopened 11/12; the radiator fan first

*Added 28/11 at the owner's request; closed 10/12 at his decision
(`refuted.md` D17); **reopened 11/12 at his decision**: "the sound we
suspected the pulley of has come back, right now"* — at a warm idle of
about 15 minutes after a short gentle drive (*owner*, 11/12 morning,
about 09:00–09:12; the MFD on, no capture; the coolant 95 °C at
09:12). **What was heard before** (*owner*, 28/11): from time to time a
loud squeal from the engine bay, "as if something with dragging
bearings had started turning", standing and driving, often after the
A/C was switched on but not only then. **Recorded once from the cabin,
1/12** (3.8 s, warm idle, 787–806 rpm): **a pure tone at about 600 Hz**
with its harmonics, **its pitch not following the engine**, stopping
within a quarter of a second. **Step 1** (8/12) renewed the ribbed
belt, the alternator, the water pump and the timing belt's tensioner
and idler; not heard on four drives after it (8–10/12), so closed.

**What the owner rules out** (11/12): **the A/C** — off, he hardly
switches it on now; **the steering pump** — he does not touch the wheel
at idle, so it is not loaded; **the ribbed belt** — it looks all right.
**Where** (*owner*, the one time he heard it in the engine bay): from
the middle or the right of it.

**How it goes** (*owner*, 11/12): **a higher pitch first, then a little
lower, fading, and from a certain pitch it stops; about 10 s as a
rule** — and **every time at idle** (*owner*, 11/12, correcting 28/11's
"standing as well as driving"), so its pitch is the engine's at none.
*Reasoned*: a pitch that falls steadily while the engine holds
its idle is **something slowing down that the crank does not drive** —
every part on the ribbed belt turns at a fixed ratio to the crank and
cannot slow at a steady idle. **The radiator fan's motor fits**: it is
switched off (or down a stage) at the end of each cycle and coasts down
over seconds, and a dry bearing or bushing squeals by stick-slip in a
band of speeds and falls silent below it; it runs **at a warm standing
idle** on the coolant's cycle (92–100.5 °C every 74–90 s, S1, *The
radiator fan's cycle*; 95 °C at 09:12) and, as on most cars of its day,
**with the A/C on** (*general*) — "often after the A/C was switched on";
"something with dragging bearings starting to turn" (28/11) is the same
part spinning up; it sits at the front, across the middle, where the
owner heard it. **The A/C compressor's pulley bearing** (*the owner*,
11/12) turns whenever the engine does — the pulley runs on it on the
compressor's fixed nose, the clutch in or out (*general*; corrected the
same day, Claude had it stopping with the clutch in) — and so it cannot
fall in pitch at a steady idle. **1/12's recording** (3.8 s, 787–806 rpm, its pitch not
following the engine, stopping within a quarter of a second) is not
against the fan: a 2.4 % span of engine speed settles nothing about the
crank's parts, and it may hold only the end of a run-down. **The
secondary air pump**, also an electric motor, runs only for the first
minutes after a cold start (`idle-log.md`, 17/11 and 20/11), so not at
a warm idle. **Behind the fan**: the compressor's pulley bearing, the
tensioner's pulley, the steering pump's bearing, the new belt not yet
bedded in — none of them can fall in pitch at a steady idle, and the
squeal comes only there. Driving, the fan seldom runs in winter
(*general*: the air through the radiator does its work), which fits a
squeal at idle only. *Not known*: whether the fan was running or had just stopped on
11/12.

**It bears on the idle not at all** (*reasoned*: the squeal of
28/11–8/12 went with no change in the grade; a fan's load is on the
fan's own cycle, which does not pick 3), so it stands outside the fit
tables — no hypothesis here is of the fan, the belt or its pulleys, and
no column is added. **How often** (*owner*, 11/12): **very rarely and at
random — this time after about four hours of driving since the last**;
his reading: a bearing that sticks now and then. **Not pursued until it
comes more often** (*the owner's decision*, 11/12): too rare to look
for, and he will not stand at an open bonnet waiting for it. **Tests**
(kept for when it does): **engine off and cold, the fan's blade turned
by hand and let go** — rough, noisy, with play, or stopping short is a
worn bearing; the compressor's pulley and the tensioner the same way; a phone recording of the next squeal from the engine bay,
set against 1/12's 600 Hz; the tensioner's and each pulley's play
turned by hand. On a captured drive its clock time is set against the
fan's cycle (the coolant on 0x288 and the load step in 0x280 b7).

### S28. Oil leaking from a hose at the sump, under an old makeshift repair

*Added 29/11 at the owner's request, a full symptom "for safety".*
**What is seen** (*owner*, from below): oil leaking from **the oil
cooler's line** at the sump (from a part with an electrical connector,
forward to the cooler), under **a makeshift repair from before his
ownership — rubber pulled over it**; the level 2 mm under the top mark
that day, about 0.2 l added. Not the crankcase ventilation (renewed, on
top). **It changes what the dipstick says**: a falling level is now leak
and burning together, so it no longer weighs for H18 on its own. **It
bears on the idle and the mixture not at all** (*reasoned*): a pressure
line sheds oil and admits no air. **Tests**: asked of the garage on the
lift at Step 1 — nothing else found or changed (8/12, *the owner*); a
photograph when the car is next up. **The garage's view** (*the owner*,
14/12 night): it looks like a shaft seal; which one is not known here.
**Not to be done for now** (*the owner's decision*, 14/12 night, after
an independent review put it first for its safety). Watched by the
dipstick as before.

### S29. The rear probe swings with the front at a warm standing idle

*Added 1/12 at the owner's decision*, once the dips proved not to go
with cylinder 3. **What is seen** (*owner*, 1/12, VCDS 036 at `56`'s warm
stop): the new rear probe mostly at 0.5–0.6 V, dipping to 0.1–0.3 V.
**Measured** (`56`): from the third minute of the stop **the rear
switches 0.09–0.72 V in step with the front probe, about 0.3 s behind
it**; the first two minutes steady at 0.44–0.51; at short stops from
the first minute; driving at 2,000 rpm and more 0.5–0.7 V. **Not
cylinder 3's**: its low samples go the other way to 3's deficit and
with neither its weak strokes nor 014. **Seen before on other probes**
(10/11 the first new rear probe; `53` the old one), so it is the
exhaust's, not this probe's. **What can give it** (*reasoned*): the
converter's store too small at idle's flow (new since 10/9, with a
universal front pipe); air drawn in between the front probe and the
converter at idle (H2's second zone, S17's flex). **It bears on the idle
not at all**, except through the ECU's rear trim. **The idle or the
belt?** (*the owner's question*, 2/12; *reasoned*): the rear swings
with the front because the front loop's lean and rich halves pass the
converter's store, not because of how the gas was burnt — measured not
to go with 3's part (above), and a tooth of cam timing changes the
burnt gas kept on all four, not the oxygen the loop swings about its
set point, so H24 (settled 8/12, `refuted.md` C34) had no path to it. "A rear probe
that follows the front means a worn converter" is the road rule
(*general*), but this converter passed the ECU's own test, 046, on
24/9 and 10/11 (`refuted.md` C5, D13), and the swing begins only in
the third minute of a stop, steady while driving and for the first two
minutes — what a store that shrinks as the converter cools at idle's
small flow gives (*general*: the store is the washcoat's and falls
with its temperature); a universal converter may carry less of it
(*general*, not measured). **Tests** (proposed, not planned): the
owner's catalyst check, 046, with the new rear probe (his, never
Claude's); 036 beside 033 at a captured warm stop with a minute at
2,000 rpm in neutral. S17's flex was asked of the garage at Step 1,
which found nothing else (8/12).

### S30. The driveline's play — a jerk at a crawl and on moving off

*Added 2/12 at the owner's decision* (*the owner*: "the car still
jerks, but that really is the driveline's play"), out of S12, whose
first part it was. **No hypothesis**: the cause is named in the
symptom, plain to the owner, so H12 (driveline play) became this
symptom the same day; its entry as it stood is in
`git show 0150ac1:docs/engine-health/open.md`, the heading *H12*.

**17/12** (*owner*, `85`; S12, *Since the image of 16/12*): the
tip-in cleaner and the hesitation after an upshift gone on the image
with the fitted throttle model; **the jerk at a crawl was not named
in it** — *not known* whether it changed.

**The jerk** (*owner*, reopened 10/11; its earlier forms, play and a
sticking pedal, closed in `refuted.md` D6): now and then, creeping
gently or moving off, **one hard jerk, as if the throttle were let go**;
not every time; not the pedal. **The bus cannot show a jerk at a crawl**
(0x1A0 steps below 10 km/h); on `47` 014 counted seven single misfires
on the road, **each in a window holding a moving-off** — one stroke in
four missing in first gear is a torque step a driver feels, and at a
crawl 014's rises are two thirds 3's (*Off idle*, C). **The owner's
reading, 2/12**: the jerk is **the driveline's play** (until 2/12 he
read it as 3's). **Measured against it in part**: after an
overrun into a pull 3 is no weaker than in steady driving, and the
strokes half a stroke short are four times as many there **on all four
alike** — a load reversal through the driveline, not a cylinder.
**The traction control** (*a note to S12, now S30's*, *the owner's decision*,
16/11): its torque request twice since September, both at a
full-throttle 1→2 change with real wheelspin; never at a light pedal or
at 3→4; a misfire cannot fool it (it takes torque away); a rear wheel's
one-sample dip is the only thing on the bus that could.

**What H12 held** (kept here): **not the idle's dips** — the MAF swap
halved the dips; play repeats every 360°, the pairs 1+4 and 2+3, while
the dips sit on 3 and 4, 180° apart; the puffs come with the dips, and
play makes no unburnt charge. **The clutch minutes** (12/10): pedal up
no rougher than down — not the gearbox side (`refuted.md` D15). The
crank pulley's damper fine by eye. **Tests**: none planned;
"teď" at a jerk on a captured drive.

---


## How the symptoms relate — what is measured

| pair | link | evidence |
|---|---|---|
| S1 ↔ S3 | **the same events, but 014 is switched** | half of 014's rises sit on a dip; whether it counts follows load and the learned idle air, not the grade (S3) |
| S1 ↔ oil temperature | **strong** | roughest cold, calmest hot, every session |
| S1 ↔ load | **strong** | every load on calms it (S1) |
| S1 ↔ the drive before a warm stop | **medium, 11/11** | four captures of five after high revs (`46` the exception; `49` 12/11), nine after gentle drives: after high revs the stop starts rough on 3 and settles in 5–8 minutes, after a gentle drive it is level or slowly worse (S1, *The rough start of a warm stop*) |
| S2 ↔ S3 | **likely** | the owner heard the puffs come with the dips (12/10); never aligned |
| S14 ↔ S2 | **likely one mechanism** (*owner*), **in doubt since 27/11** | a misfire's charge burning in the exhaust, loud when the fuel cut adds air; but S14 goes on through the fuel cut at a steady slow rhythm, and the owner hears it somewhat differently from S2 (S14) |
| S14 ↔ S17 | **possible** (*owner*, 27/11) | both from the exhaust; S14's rhythm, slower than the engine's cycle, could be S17's part at a lower frequency, loudest when the engine brakes downhill in 2nd (S14) |
| S14 ↔ S3 | **possible** | 014 is blind on the overrun, so it cannot be aligned |
| S4 ↔ S5 | **very likely one thing** | same window, same speeds; S5 needs no combustion |
| S8 ↔ S4 | **one trade** (17/12, *reasoned*) | the spark the top end lost with the throttle model's fit is the spark the knock control was taking back from 4 and 2 above 5,300 rpm on the capped days (S4, *Against the meter's two states*); 020 on the next image reads both |
| S4/S5 ↔ S1/S3 | **none measured** | no retard and no 026 signal at idle; 014's misfires sat on 3 and 4 until the VW leads and on 3 since (S3, *What 014 counts, by cylinder*; *this said "all four alike since" until 12/11*), and lead 4's end was the loosest (`refuted.md` C24) |
| S19 ↔ the bad start of 24/10 | **suspected one event** (*owner*) | same window, both what a cylinder flooded while standing gives (S19) |
| S30 ↔ S3 | **possible, weak** (*reasoned*) | 014 counted seven single misfires on `47`, each in a window holding a moving-off; the owner reads the jerk as the driveline's play (S30) |
| S3 on the road ↔ S17, S5 | **possible, one engine-speed band** (6/11) | 014's road episodes at 21–32 % load: 2000–2400 rpm about twice 1600–1800 and 2400–2600 (S17); the bus shows no stroke-to-stroke roughness peak there |
| S17 ↔ S5 | **possible** (27/11, *reasoned*; with S14, the owner's guess) | on 26/11 4's excess over 1 in 026 stood out most at 2,000–2,700 rpm, S17's band of 15/10; one log, and S17's band is wide (*owner*, 27/11) |
| S11 ↔ S1 | **untested** | if the hiss is a leak, H3 or H2; the owner reads it as the throttle's own air |
| S29 ↔ S1/S3 | **none** (1/12, measured) | the rear's dips go the other way to 3's deficit and its weak strokes, and nothing with 014 (S29) |
| S29 ↔ S17 | **possible** (*reasoned*) | a flex cracked through between the front probe and the converter would draw air at idle (H2's second zone) |

**Two clusters**: **the idle** (S1, S2, S3, S14) and **the cylinder 4
window** (S4, S5), with S17 perhaps beside it and **S8, the top
end, tied to it through the spark** (17/12). S11 sits beside the idle, unplaced; S19 beside
it, the trims. S29, the rear probe at idle,
beside the exhaust (S17). *S23, the new rear probe's
signal, stood apart until it closed 12/11 (`refuted.md` D13).* **S26**,
the squeal from the engine bay, stands apart: closed 10/12 after
Step 1 renewed the belt, the alternator and the pump (D17), reopened
11/12.

---

## The open hypotheses

Each lists what it explains, what speaks against it, and the test that
settles it. ✔ fits, ~ fits weakly, ✘ does not fit, — says nothing.

**The columns are the open symptoms that bear on the engine**: S1, S2, S3,
S4, S5, S11, **S12** (reopened 10/11 night, the jerk at a crawl, which
left it for S30 on 2/12; since
25/11 with S20, added 26/10, merged into it, each row keeping the
stronger of its two marks), S14, S19; S21 (added 6/11, its column dropped when it
closed 15/11, `refuted.md` D14); **S22** (added 9/11, closed
the same evening, `refuted.md` D11, **reopened 11/11 night** at the
owner's decision, its column back: ✔ for H1's lifter, ~ where a part
or one cylinder's burn could tick once per cycle — H0, H2's port, H7's
injector, H13); **S23** (added 10/11 evening, the rear probe's signal;
a column since H21 was added the same evening, — everywhere but there);
**S1s** (added 11/11, *agreed with the owner*): not a symptom but S1's
rough start of a warm stop after a hot drive, cylinder 3's and settled
in 5–8 minutes (S1, *The rough start of a warm stop*) — ✔ where a fault
worst hot on 3 fits it (H1's exhaust seat, H13's flake), ✘ where the
hypothesis expects the drive to calm it at once (H18).
**S17** (a column since 27/11, *the owner's decision*: the resonance on
the exhaust made a full symptom) — ✔ for H5, whose loose part it may
be; ~ for H2, the flex between the probes (a broken inner liner rattles,
and one cracked through leaks; *reasoned*); — everywhere else.
**S29** (a column since 1/12, *the owner's decision*: the rear probe
swinging with the front at a warm idle) — ~ for H2, whose second zone
(air between the probes) gives it while its table is the first zone's,
which does not; ~ for H11's idle form until it was settled 1/12
(`refuted.md` C32); — everywhere else. The converter's
own store, its likeliest reading, is no hypothesis of the idle.
**H24** (the belt, numbered 1/12) had its own table until it was
settled 8/12 (`refuted.md` C34).
**S27** (added 28/11, removed the same evening, *the owner's
decision*: the symptoms are what he sees or feels; its reading — the
idle calmer with the new meter of 24/9 — is H23's reason for being, and
its column went with it).
Left out: **S30** (added 2/12, the driveline's play: its cause is
named in it, and no hypothesis here is of the driveline); **S28** (added 29/11, the
oil leak at a hose by the sump: none of these hypotheses makes an
outside leak, so — everywhere; the oil cooler's line, it bears only on
H18's evidence, the dipstick); S24 (G62's reading, a
sensor's own fault no hypothesis here explained) was never a column and
closed 12/11 (D12); S7 closed on 31/10 (D2)
and its column went with it, as **S25** (a column 27/11–8/12, ✔ for H22
and ~ for H4) on 8/12 (D16); the closed ones are in
`refuted.md` §D.

### H0. The idle is normal for this engine — and there is no fault to find

**Re-read 12/11, the third research** (S1, *Every stroke named*; S3,
*What 014 counts, by cylinder*): **against.** The misfires are one
cylinder's — 80 % of 014's rises on 3 since 21/10, 1 and 2 next to
never — and 3 gives 10–20 % less than the mean at every warm idle; an
engine idling at its limit by design would spread them over four.
What is left for H0 is the small unevenness on all four (about 3.5 rpm
rms a stroke), which no repair has moved.
**12/11 evening, for, in that part** (S1, *The swell's shape, and what
the common part follows*): the common part is the same at every warm
idle since 24/9 — 2.7–3.1 rpm rms by capture, within 5 % — and moves
only with a load (a fifth less), the provider's gas (two fifths less)
and temperature (a fifth more cold): a constant answering to the
charge alone, as an engine's own scatter does. A fixed fault on all
four would read the same; no healthy AQY says which.

| S1 | S1s | S2 | S3 | S4 | S5 | S11 | S12 | S14 | S17 | S19 | S22 | S29 |
|---|---|---|---|---|---|---|---|---|---|---|---|---|
| ~ | ~ | ~ | ✘ | — | ~ | — | ~ | ✘ | — | ✘ | ~ | — |

- **Against:** 014 reads 12–120 against VW's 0–5; the old converter burned
  through; the misfires and the steady deficit are 3's (S1, *Every
  stroke named*; S3), and P0303 has been stored four times (18/10, after
  `43`'s cut, 12/11 and 16/11 without one); the 2019 P0304 and the noisy knock
  window are 4's; the inside of 3 and 4 is worse. *This said "the dips
  sit on 3 and 4" until 12/11.*
- **For, 12/11: about an eighth of `IdleHealth` is the crank wheel's own
  alternation** (S1, *A steady pattern over the cylinders*) — no
  combustion, there on any engine with this wheel, nothing to find.
- **For:** no code is stored (2 % threshold: *under 2 %*, not *healthy*).
- **17/11, the fourth research** (*What the forums say*, searched again
  17/11): still no healthy M5.9.2 log of 014 or 032, and no statement
  that the family idles unevenly by design — nothing for or against.

**Test:** ~~a USBtin capture of a healthy AQY~~ — **not obtainable**
(*owner*, 21/10): the bus is reached only at the cluster harness behind the
vent, and no owner will have a splice made there. What remains needs only the
diagnostic port: **VCDS on 014 at a warm idle of a healthy AQY**, 3–5 min,
loads off — whether a sound engine of this family also counts above VW's
0–5. It compares only on the same ECU (Motronic M5.9.2), and says nothing
of the grade or of the one cylinder.

### H1. A lifter or valve on one cylinder (valvetrain)

**10/12 evening, the level states** (S1, *Thirty-two minutes level*,
*What the level states tell apart*; *agreed with the owner*): 3 runs
level for about two minutes after every swell's fall and for 32
minutes on `58`, 014 agreeing — a fixed fault cannot. **For the forms
that move** (deposit at a seat's edge, a stem that drags and frees),
**against a seat face burnt or worn** and a worn guide; the floor and
the swell are one mechanism in two degrees, so the floor is no longer
read as a part that leaks for good. A tappet stays last.
**Re-read 12/11, the third research** (S1, *Every stroke named*):
**for, and the cylinder is 3 by every measure** — its steady deficit
(−9 % at its floor), its misfires (80 % of 014's rises), and a state
that **swells over minutes of unloaded idle to −26 % and falls back in
one step** at a jolt (a cut on 4, the A/C coming on, or nothing seen):
what a valve that does not quite seat until it turns or sheds a flake,
or a lifter, gives, and what a leak, a wire or a short injector has no
reason to. Against a valve that leaks all the time: the cold
compression (A4), and on the overrun 3's slot reads level with the
others' (nothing left with the wheel out, `--wheel`) — a closed
throttle hardly loads a seat, so weak. **The warm leak-down with 3 twice (item 9) is the test of the
cylinder now named.**
**12/11 evening** (S1, *The swell's shape*): the swell is a sawtooth —
1.5–3 % a minute up, 30–45 s down, with nothing on the bus at the
fall — and every stroke of 3's is weaker in it; a load masks it and
does not end it; the mixture does not move. **For a seat on 3 that
fouls at idle and burns itself clean**, the reading that fits most of
it; **against a flake blown out or a valve turning**, which this entry
named and which would mend in a stroke, not in 250. A lifter only if
it holds a valve off its seat. *Agreed with the owner the same
evening*: the phone's recording through a swell and its fall beside a
capture (`plan.md` 6p; the tailpipe 12/11, the cam cover 15/11, both
read in S1); the warm leak-down made on an engine switched off in a
swell (item 9).
**17/11, the fourth research** (S1, *The advance, the cold fast idle,
a warm engine-off and a coast-down*; *What the forums say*, searched
again 17/11): **for the dilution form** — 3 gains more than the others
from the governor's spark, as a burn phased later does (clear in a
swell, borderline on the floor); the swell survives a warm engine-off
of 25 s to 5 minutes; INA names a warm exhaust seat that "sucks in
exhaust gas", and Mercedes (LI01.30-P-072328) one leaking seat with
no code stored, the leakage test its gate. **Against the lifter
form**: a pumped-up element comes on suddenly and sinks over minutes
(INA), the swell's mirror. *Reasoned*, pulling the other way: the cold
fast idle keeps 3 level, and its end drops 3 by ten points within a
minute at the same coolant and load — more than the vacuum's change
alone gives, so part of 3's floor answers to the mixture or the
speed. *It also read "a seat that dilutes 3 should move the mean
mixture at a swell" until the same evening — wrong*: burnt gas drawn
back is neither air nor fuel the MAF misses, so 3 runs rich by its
shortfall, the others lean by a third of it, and the mean stays put;
only the probe's weighting of 3 could show it, a point or two at most.
What an unmoved mean rules out is a swell of unmetered air or of fuel
short on 3 (*reasoned*).

A hydraulic lifter that bleeds down, or a valve that seats late or not quite,
on one or two cylinders. *General.* **Widened 4/11/2026** (*agreed with the
owner*, after the research of 4/11):
**the exhaust seat on 3 the likeliest form** — a small leak there draws
exhaust back into the cylinder through the intake stroke at idle vacuum,
which load (a higher manifold pressure) eases and a higher idle speed does
not (`refuted.md` D9), and cold cranking compression misses (A4); it is
also where H13's flake would sit (SAE 2000-01-2858, 2003-01-3187: deposit
flakes trapped under exhaust seats leak and run a cylinder rough, water
the strongest trigger of flaking). **A stem sticking in its guide** (varnish
or carbon on the stem, which neither the EPR flushes nor H13's clean
reach) fits S18's cold hang-up and a mild steady excess after it; **a
lifter stuck pumped up** holds its valve a hair open with no tick. A
lifter that bleeds down would tick, and the hot recording of 26/10 found
none at idle; **9/11, a tick once per cycle during the hydrogen clean**
(S22) was closed the same evening as the clean's own sound
(`refuted.md` D11). **8/11, the coldest start on record** (about 14 hours outdoors at
−2.5 °C; `idle-log.md`): **the valvetrain clattered for the first second
or two, then stopped** (*owner*; not a new symptom, *the owner's
decision*) — what hydraulic lifters that leaked down overnight do
until the oil pressure refills them (*general*), so it says nothing for
a lifter stuck at a warm idle; one that kept ticking warm would. *General* for these (GM bulletin 19-NA-219, another engine family:
valve leakage misfires most at idle, compression normal, a leak-down
finds it). **The inlet seats of 3 and 4** (*the owner's reading* of the
port photos, 7/11, re-read with him): looking down the ports of 19–20/10
(album 00:00–00:33; `photos/borescope-2026-10-20-cyl*-inlet-port-*.jpg`),
**1 and 2 have a thin, even brown band where the throat meets the seat
ring; 4 a band of white beaded crust along it** (00:03:06–00:03:49),
**3 a thick, broken crust all round it, with a lump standing out of
the edge** (00:12:31, the owner's marked frame of 7/11, and
00:12:44–00:15:44). The camera sees the ring's upper edge with the
valve a little open; the contact face under the head cannot be seen, so
whether the crust reaches it is not known (*reasoned*). **What an inlet
seat that does not quite seal would do** (*general*, *reasoned*): at
idle, with the manifold at its deepest vacuum, compression and burning
gas leak back into the port, so the cylinder loses charge and takes in
hot residual with the next one — worst at the smallest charge, eased by
load (a higher manifold pressure), not helped by a higher idle speed,
and missed by a cold cranking compression test, as the exhaust seat's
form above. **It answers this hypothesis's main against** (*A steady
pattern over the cylinders*): two crusted inlet seats weaken 3 and 4
together, where one exhaust seat on 3 would weaken 3 alone; and more
crust on 3 fits the dips leaning to 3. **Against**: the crust is seen,
its seal is not; and 3 and 4's ports and chambers are worse alike
(H13), so it may be where the deposit sits rather than what fails. **The
leak-down names it**: a hiss at the throttle with the plenum off. **The
chamber photos beside them** (7/11, *at the owner's request*; album
00:43–02:44): a valve stands open in only a few frames — cylinder 2's
(02:24:33–02:25:20), whose conical seat face reads smooth and even with
white beads of deposit on the head's rim beside it; 4's (00:48:24), out
of focus, crust at the edge; 1's (02:41:31) unclear; **3 none**, every
frame of 3 a closed valve or the crown. Which valve of each is open is
not known from the frame. **So the chamber side neither confirms nor
clears the inlet seats of 3 and 4**; what stands is the ports' contrast,
1 and 2 even against 3 and 4 broken, read from above. **The open valves at full
resolution** (7/11, *the owner's reading*: the inlet head reads light,
the exhaust dark; he sees 4's seat face uneven, 2's and 1's smoother):
the sharp frames, 2's (02:25:20) and 1's (02:41:31), show a smooth
face; **4's only open frame (00:48:24) is out of focus**, and its round
beads are what blur makes of any edge — 2's own blurred frames
(02:24:33, 02:25:09) show the same beads along its rim. So the
difference cannot yet be told from blur (*reasoned*); a sharp frame of
4's face would decide it.
**Test: a warm leak-down on all four**, listening at the
tailpipe (exhaust seat), the throttle (inlet) and the oil filler (rings);
**a stethoscope on the cam cover above 3, hot**, against 1, 2, 4. The AQY's lifters are hydraulic bucket
tappets (*hydrostely*), fed from the head's gallery through a small hole
each; inside, a plunger and a check ball hold an oil column that takes up
the lash. They fail two ways (*general*): **one that does not fill** (a
narrowed feed, air, wear) leaves lash, ticks, and opens its valve late and
short, worst hot at idle; **one whose plunger or ball sticks** with varnish
or debris holds its valve a hair open, which costs compression and misses
at a small charge and is covered by load — the case this hypothesis is
about. The valve is closed by its spring; the lifter only removes the gap.

| S1 | S1s | S2 | S3 | S4 | S5 | S11 | S12 | S14 | S17 | S19 | S22 | S29 |
|---|---|---|---|---|---|---|---|---|---|---|---|---|
| ✔ | ✔ | ✔ | ✔ | ~ | ~ | — | ~ | ~ | — | — | ✔ | — |

- **9/11, after the clean** (S1, *The clean of 9/11*; S22): 3's swell
  gone at stop 7 and its floor kept (−8 to −9 %), the swell back a day
  later (`47`) — the clean cannot reseat a worn seat (*general*), so a
  seat that leaks as a part fits the floor and one that a deposit holds
  open the swell; S22's tick closed as the clean's own sound
  (`refuted.md` D11), reopened 11/11; and with the gas flowing **no dip
  at all**, which a stroke that loses its charge through a seat would
  not obviously give (*reasoned*, against in part). *This bullet read
  "3's excess gone", and "4's deficit kept, which an inlet seat on 4
  fits", until 12/11.*
- **3 is the weak one at every warm idle on record** (S1, *Every stroke
  named*; `43`, 3/11 evening, −13 % with 62 % of the weak strokes) — one
  cylinder, the one with the deposit and 18/10's tick (S18; `refuted.md`
  D10): **for**. A compression or leak-down reading on 3 against the
  others would show a seat that does not close (*general*).
- **4/11, the two patterns on their own** (S1, *Load smooths it* and
  *driving does*; *reasoned*, agreed with the owner): with H13's flake on
  3's exhaust seat, **the one reading that fits both** — a load raises
  the manifold pressure and so cuts the exhaust drawn back past the seat;
  a working drive burns, dries or blows the flake off it for a while, and
  queuing lets it soak and soften again. **For.**
- **The owner's reading of the photos, 4/11** (`borescope-2026-10-20-cyl3-exhaust-valve*.jpg`):
  **coarse deposit right up to the edge of 3's exhaust seat**, in the
  dark band beside the valve's margin. Not conclusive by his own account:
  the contact line itself is hidden while the valve is closed, so the
  photos show deposit beside the seat, not under it. **For**, with H13.
  **How the seat is reached** (*general*, searched 4/11): only with the
  head off — the valve cannot come out with the head on, the cover gives
  only the cam and the lifters, the exhaust port only the back of the
  valve, and a soak through the plug hole (a Kia/Hyundai procedure, TSB
  23-EM-007H, the nearest maker's one found; none from VW for this engine)
  lies on the crown, not the roof (*10/12, the review*: unless the
  chamber is filled to the plug's thread with the piston at the top on
  compression — `plan.md` Step 3, repair A). So the warm leak-down comes first
  (*Kept for later*, 9): the head off for the seat only if it hisses at the
  tailpipe on 3.
- **For:** a valve that seals worse at low cylinder pressure misfires at a
  small charge and is covered by load; the tick once per cycle of 18/10 (`refuted.md` D10); one forum
  AQY case of a sticking bucket tappet (pkw-forum.de, 2003) and one of valves
  not sealing (forum.vwgolf.pl t=522030).
  **The oil before 6/2026** (*owner*, 23/10; `vehicle-history.md`): about
  three years in the engine, nearly one of them standing outdoors,
  condensed water under the filler cap at the change — the conditions in
  which oil forms varnish and acids (*general*), and varnish is what
  sticks a plunger or a check ball. **The old oil came out really black,
  and no flush was run** (*owner*, 24/10). Weak: it says the means was
  there, not that a lifter took it up — black is what a detergent oil
  holding soot looks like after three years (*general*), and the top end
  seen with the cover off on 1/10 carried only a thin golden-brown film,
  no sludge on the cam or the caps (`refuted.md`, the head gasket entry).
- **For, 11/11: the rough start of a warm stop after a hot drive is
  3's** and settles in 5–8 minutes (S1, *The rough start of a warm
  stop*) — what a seat that leaks hot, or holds a flake the drive
  loosened, gives; and the weak strokes come in spells of seconds on one
  cylinder (S1, *How the weak strokes follow each other*). *Reasoned*,
  three captures after high revs, `46` the exception.
- **Neither, 11/11: the cold clatter of 8/11** (the first second or two
  at −2.5 °C): VW's own procedure for the 2-valve 2.0 calls irregular
  valve noise on starting normal (*What the forums say*, 11/11).
- **For, 12/11: the steady pattern is 3's alone** (S1, *Every stroke
  named*): with the crank wheel's alternation out, 3 gives 10–20 % less
  and 4 is level — what one seat on 3 gives. What moves over minutes is
  3's swell; its floor holds still, as a fixed leak would (*reasoned*).
  *This was "against, 5/11: the steady pattern names 3 and 4 alike" until
  12/11*, on a count that slipped with the wheel left in.
- **Off idle, 12/11 night** (*Naming the cylinder*, *Off idle*): 3's
  deficit against 2 is a fifth of a stroke at idle and 1–3 % at full
  load. **For**: a seat's leak is set by time, and fades with speed.
  **Against**: at idle speed it falls from −24 to −9 % when the engine
  pulls (b7 27 → 57) — more charge at the same time per stroke, which
  a leak would follow (*reasoned*). **What is left of the seat is its
  dilution form** (*agreed with the owner*, 12/11 night): an exhaust
  seat that lets burnt gas back into 3 at the idle's vacuum, or a flake
  that holds it off; a seat that loses compression is not what the
  load shows, nor what 12 bar on all four showed.
- **For, 25/11, load in finer steps** (*Naming the cylinder*, *Off
  idle*, F): 3's deficit follows the load at every speed — from b7 35
  to 55 it goes from the idle's fifth to a few per cent — and **not the
  lambda control**: the same with the loop closed and open at full
  load, and not with the correction's swing. A dilution set by the
  manifold's vacuum is that shape (*reasoned*).
- **Against:** compression **13 bar in 2018 and 12 bar even on all four in
  2026** (`vehicle-history.md`) — no cylinder losing; the vacuum gauge
  steady cold and warm, no flick (H3); no ticking before 18/10, and **none on any
  drive since, through 24/10** (`refuted.md` D10) — a lifter that hung
  should not fade, and this did; the idle is never worst hot, where a thin-oil lifter
  should be; **the phone recording of 24/10, part-warm** (oil 52–58 °C):
  one click per firing, all four alike, over every injector and over the
  cover at each cylinder — no once-per-cycle sound over any lifter
  (`idle-log.md`, 24/10), and **the same hot, 26/10** (oil 100 °C): no
  once-per-cycle sound above the noise floor at any of the eight places
  (`idle-log.md`, 26/10); the valves looked whole on 19–20/10 (which says nothing of
  sealing); 18/10 is explained by 3's flaked deposit without it.

**Tests:** a phone recording over each injector and each lifter, **done part-warm 24/10 and hot 26/10, nothing** (the screwdriver by ear dropped 24/10); **the two EPR flushes**, done 26/10 (`idle-log.md`), which clean the
feed passages and the plungers' varnish — alongside BG 44K, so an
improvement would not tell H1 from H13; no tick since; a warm leak-down
(declined 20/10, *owner's decision*; back in *Kept for later*, 9 since 4/11, 3
twice since 11/11); VW's tappet check with the cover off (*Kept for later*, 9). 18/10 coming back, cold, would reopen it (`refuted.md` D10).

**14/12, the spark series** (S1, *The spark series read*): five spark
settings, −4.4° to +9.8° at the warm stop, the charge 25 % apart,
left 3's floor where it was (−0.13 ± 0.09 points a degree); a fixed
leak of burnt gas past a seat would move it −0.08 a degree — inside the
error, and so is no move at all. For H1 by ruling out the slow burn
beside it (`refuted.md` C37), not by a reading of its own; the larger
charges the series reached (+12 % at −8, +16 % at −10) are still under
the A/C's, which does lift 3 (S1, *Load smooths it*).

**14/12 night, cylinder by cylinder** (S1, *The spark series, cylinder
by cylinder*; *reasoned*): 3's floor flat against 1 alone and with each
image's own spread; its two readings of 17/11, fuel short and a slow
burn, both gone — 3 is short of mixture at the spark, air and fuel
together. **For the form that loses charge in the compression** — a
valve late onto its seat, a stem dragging in its guide, pressed home
as the pressure rises: an amount rather than a share, and no slower a
burn — **over the seat that dilutes**, whose burnt gas would slow the
flame and so answer the spark. Such a valve reads tight at a tester's
several bar: the leak-down at its lowest pressure first. **The
ranking's B1 is worded on this form since** (*agreed with the owner*,
14/12 night).

### H2. A leak ahead of the converter — ahead of the front probe (manifold, its joint to the head, the probe boss), or between the probes

At idle the exhaust pulses dip below atmospheric and a crack draws air in.
*General.* **Two zones, which act differently** (the second added 10/11,
*the owner* agreeing; *reasoned*):
- **ahead of the front probe**: the **original manifold, its gasket to
  the head and the probe's boss** — the probe sits on the manifold
  (`vehicle-history.md`). The front probe sees the air, the ECU enriches,
  and the converter gets a mean of about λ = 1;
- **between the front probe and the converter**: the manifold-to-front-pipe
  joint (remade by the garage on 10/9), the new flex pipe, the universal
  front pipe, and **its spare lambda boss, closed by an old probe with its
  leads cut off** (`vehicle-history.md`). The front probe sees the true
  mixture, so the fuelling, 032 and the cylinders are untouched; the
  converter gets the air besides, and **the rear probe reads lean, most
  at idle's small flow**, and sinks over minutes as any lean excess does
  once the converter's store is full (H11, *The sinking is the
  converter's shape*) — the 036 reading of 9/11 night in full (H11,
  *What the rear probe can and cannot say*; H11 now `refuted.md` C32,
  its text in git there); S29 is this zone's reading at idle with the
  new rear probe. Nothing else in the table:
  air there reaches neither a cylinder nor the front probe, so the fit
  below is the first zone's.

| S1 | S1s | S2 | S3 | S4 | S5 | S11 | S12 | S14 | S17 | S19 | S22 | S29 |
|---|---|---|---|---|---|---|---|---|---|---|---|---|
| ~ | ~ | ✔ | ~ | ✘ | ✘ | ✔ | ~ | ✔ | ~ | ✘ | ~ | ~ |

- **For:** the puff (S2), the hiss (S11), air for S14's bangs; a 26-year-old
  manifold that has lived through years of misfires; **for the second zone,
  the rear probe sinking towards lean at every idle** (9/11 night, H11, now `refuted.md` C32),
  and a boss closed by a probe that was never meant as a plug.
  **27/11** (S17, *owner*): the exhaust knocks metal on metal when moved
  by hand and resonates over a wide band, the flex behind the manifold
  suspected — a flex broken inside may also be cracked through
  (*reasoned*); weak, a rattle is not a leak.
- **The plugged boss, 10/11 night** (*owner*, the album 22:45–22:47):
  the cut-off old probe in it **would not turn further — tight**; the
  boss's weld on the pipe rusty and lumpy, a darker patch at one edge
  that a photograph cannot tell from soot (*reasoned*).
- **Against:** air outside the cylinder does not stop one firing, and cannot
  pick a cylinder; no ticking, no exhaust smell (*owner*); just before a dip
  the probe read a little *rich*, not lean; the cold tailpipe test found
  nothing (12/10, the whole exhaust ahead of the tailpipe, both zones) and
  the cold exhaust smoke test nothing (9/10, the exhaust
  would hardly take pressure); **the manifold seen from close below on
  31/10: old and rusty, no black soot marks and no holes** (*owner*) —
  what a leak leaves; **its joint to the head, seen from
  below, nothing visibly wrong** (*owner*); the part under its heat
  shield and the joint from above not seen. The second zone cannot give
  032's idle cell or the dips.

**Against, read 15/11 (*the owner's* reading, agreed)**: **032's idle
cell at −6 to −9 %** — the ECU takes fuel away at idle, where air drawn
in ahead of the front probe would read lean and make it add fuel; **the
front loop holds through 3's swells** (`50`'s 001, `49`'s 033; S1, *8h's
plain idle and its loads*), so the swell is not made in the exhaust;
**the rear probe's sinking was the old probe's**: the new one flat for
18 minutes (10/11), the rear probe switching about 0.45 V through a
whole stop on `53`. What none of it reaches: a crack that opens only
hot, and the manifold under its heat shield.

**1/12 (`56`, S29)**: the new rear probe swings with the front, 0.3 s
behind it, from the third minute of a warm stop and at once at short
stops, steady 0.5–0.7 V driving — what the second zone gives at idle's
low pressure, and what a converter with a small store gives as well;
not shown which.

**Test:** none planned. **The warm tailpipe test was dropped 15/11**
(*the owner*): the cold one and the smoke test found nothing, and the
readings above speak against a leak in either zone. A leak in the
first zone would mean a new manifold; in the second, that joint or the
boss resealed.

**After the probes, 10/11** (H11, *The reading after the swap*, now `refuted.md` C32;
*reasoned*): the new rear probe held flat for 18 minutes of idle and
then switched to the front's swing, rich peaks included. Air drawn in
between the probes would feed a steady excess from the start and show
the lean side only, so **the reading after fits the second zone less
well than 9/11's did**; it does not rule it out. The new probes were
tightened by hand without a torque wrench (`vehicle-history.md`), and a
probe seated loose is a leak in this zone of its own making, hence
their check (*Kept for later*, 8e).

### H4. Weak spark from what feeds the parts (earth, wiring, coil feed)

**Re-read 10/12, the review** (S1, *Thirty-two minutes level*):
**against, for the floor as well.** What was left of this entry for 3
was fuel short by a fixed amount through its injector's wire or driver
— the floor at most. On `58` 3 came up from −14…−19 % to level within a
minute and the lambda controller's mean did not step (−0.49 → −0.37 %,
about 3 % expected); through `65`'s swell and its fall the same. A wire
has no way to cost 3 a fifth of a stroke without leaning the four's
mean, and the floor itself comes and goes (`58`, 5/12, `65`), which a
resistance at rest does not. **Last of list B since 10/12**, below H20;
6n is not worth the ECU's plug off for the idle's sake (`roi-plan.md`).

**The coil's two ends — proposed 17/12, set aside the same night at
the owner's decision** (S1, *2 against 3, minute by minute*; for *the
owner's* question why one of 2 and 3 goes down as the other comes
up). The form: a leak to earth on one end of the twin-spark coil's
secondary takes the spark from that end's plug and leaves its mate's,
so one of 2 and 3 is down and the other not. **Against, and why it
is not tested** (*the owner*): the coil is itself one of the new
parts (25/6/2026), and the trouble was there on the coil before it —
the form needs the same leak on two coils; with it the A/C's larger
charge helping 3 at once and the idle better with the electrical
loads on. The test — leads 2 and 3 exchanged on the towers for one
drive — is **declined** and has left the plan. As it stood:
`refuted.md` A3. What moves between 2 and 3 alone stays *not known*.

**Re-read 12/11, the third research** (S1, *Every stroke named*): what
is left of it is read **for 3**: the injector loom where it reaches 3
(6m, flexed while measured). 3 alone carries the deficit and the
misfires since the VW leads; 4's share went with the leads. A wire has
no reason to cost a steady 9 % in every state, so weak.
**12/11 evening** (S1, *The swell's shape*): against, for the swell —
the mixture and the injection time do not move with it, and a load
masks it at once, where a load makes a weak spark worse.

**Much weakened, kept last of the electrical side.** Measured clean: the
coil's ground and supply for a gross fault, the engine's earth under load,
the charging; the battery is new (8/2026). **The idle is better with the loads
on, when the coil's supply sits 1.25 V lower** — a spark limited by supply
would go the other way. The weak cylinder is 3, through three sets of
leads and plugs, and its coil output also fires 2, the strongest, so
neither the coil nor its feed can pick it (*this said "the dips sat on
3 and 4 … on different coil outputs" until 12/11*). **What is left**:
the injector loom where it reaches 3 (and 4), taped and oily — its wires at 4 whole outwardly (*owner*,
19/10; tape renewed). The plug-end side moved to H15, refuted 4/11 (`refuted.md` C24).
**The alternator renewed at Step 1 — a new one, 8/12** (*the owner*):
12.72 V at idle under load on 26/9, 13.56 V after it with the lights
and heaters (`63`); **the idle, 3's part and the common part did not
move with it** (S1; `refuted.md` D16 for S25).

**The supply as the ECU sees it, against the battery** (15/11 evening,
*the owner's* observation and measurement; S25 from 27/11, closed 8/12,
`refuted.md` D16). The MFD read 14.2 V after the start
and 13.5–14.0 V with the loads, never near the 12.6–13.4 V that 004
read at `53`'s stop. **A multimeter on the battery's terminals beside
the MFD**, warm, the engine running, about 20 minutes after the drive:
**13.57 V with the MFD at 14.0; 13.50 V with main beam, the MFD at
13.7** — so **the MFD reads 0.2–0.4 V high**, and the battery itself
dropped only 0.07 V for main beam. At `53`'s stop main beam dropped
004 by 0.54–0.63 V. *Reasoned*, the two not measured at the same
moment: most of that step is lost between the battery and the ECU, in
a path main beam's current shares — which fits the loss the owner
measured in September, **about half of the headlights' drop before the
fuse box (~0.09 Ω)**, with the chafed main positive cable at the
battery (`vehicle-history.md`, *Electrical work, 2026*): about 9 A of
main beam through 0.09 Ω is 0.8 V. Whether the ECU's supply (the main
relay) is fed through that same part is *not known* (the wiring
diagram is not in these files). **The MFD, calibrated against the
battery the same evening** (`mfd15`, DisplayVolt's column 17 = 27.3; 12.4
against 12.36 V, 13.7 against 13.7), **then read 11.7 V with main beam,
the engine stopped, against 12.12 V at the battery** — 0.4 V lost
between the battery and the dashboard's feed for main beam's current
alone (*measured*), the same shape as 004's step. **It does not pick a cylinder**: the
same supply feeds all four, and the idle is calmer with the loads on.
**Measurable cheaply**: with main beam on, the drop from the battery's
plus to the ECU's supply pin and from the battery's minus to the ECU's
earth, then to the fuse box's input — tenths of a volt on either side
names the side.

| S1 | S1s | S2 | S3 | S4 | S5 | S11 | S12 | S14 | S17 | S19 | S22 | S29 |
|---|---|---|---|---|---|---|---|---|---|---|---|---|
| ~ | ~ | ~ | ~ | ~ | ~ | — | ✔ | ~ | — | ✘ | — | — |

- **9/11** (S1, *The clean of 9/11*): 3's floor kept after the clean,
  its swell gone for a day: for 3's own circuit in the floor (its supply side and coil since measured sound, 6m of 17/11; the control wire is 6n's); with
  the gas flowing no dip at all — hydrogen lights on less energy
  (*general*): for in kind. *This read "4's steady deficit kept, 3's
  gone: for 4's own circuit" until 12/11.*
- **One cylinder, 3** (S1, *Every stroke named*): weakly for at 3.
- **4/11** (S1, *Load smooths it*): 45–50 with the A/C and the rear
  window on at about 12.4 V against 90–110 without — a higher cylinder
  pressure needs more voltage at the gap and the supply is lower, so
  anything on the spark side, plug 3's gap included, predicts the
  opposite (*general*). **Against.**
- **12/11 night, off idle** (*Naming the cylinder*, *Off idle*): **at
  full load 3 is within 1–3 % of 2, and no stroke of 100,000 there
  misfires** — where the spark is hardest to make. **Against** the
  spark side on 3; the injector-branch form (short only at the
  smallest quantities) is not touched by it.
- **5/11, the steady pattern over the cylinders**, re-read 12/11 (S1,
  *Every stroke named*): **3 alone gives 10–20 % less** warm, 4 level;
  a raised resistance in 3's branch would give a steady deficit, but no
  reason for it to swell and mend in a step (*reasoned*). Against the
  spark side as above. *It read "3 and 4 give 3–4 % less alike — the
  pair the loom feeds; for the loom" until 12/11.*
- **Why load would help** (5/11, *reasoned*, *general* for the physics): a
  raised resistance slows the current's rise in the injector's coil, so it
  opens later by a fixed delay; at idle the pulse is shortest and that
  delay costs the largest share of the fuel, under load a smaller one.
  **H4 predicts "worse only at idle, load helps"** on its own. And the
  trims before a dip (S1, *The dips ride a swing of the idle loop*) fit a
  cylinder that is lean already and fails when the mixture is trimmed —
  as much for H3.
- **Against, 5/11** (*reasoned*): **032's idle cell is negative** (−6 to
  −8 %): a cylinder lean by its deficit would make the mixture lean, the
  probe would see it and the trim would add fuel, not take it away — the
  same against H3. Medium: the trim carries other inputs (the purge, the
  MAF). **The calm after revving** needs heat to reach the joint, a weak
  link. **3 is the borescope's worst** (3 > 4 > 2 > 1), so H13 explains
  it without a wire. *"3 and 4 do not behave alike … where a shared
  loom would expect them close" is moot since 12/11: 4 is level warm.*
- **5/11 evening, the first look** (*owner*, plenum on): only 1's and 4's
  connectors reachable. **From one pin of 4's connector to a pin of the
  loom's own 3-pin connector** (at the end of the loom, by cylinder 1):
  **about 2 Ω, at times 1.9, at times 3.4** — against the manual's 1.5 Ω
  for a whole wire; the meter's probes touched together read 0 (*owner*),
  so the figure is the path's or the probe's seating, which wandered —
  **injector 1's contact 1 to the same pin** tells which: alike, the shared
  part (T3 or D95); 4 alone higher, 4's own branch. **Flexing the loom at
  injector 4 while reading did not move the figure** (*owner*, engine off
  and cooling): no intermittent joint there that a hand can find — against
  a loose contact in 4's branch, at least cold and still. **Then, the
  probes re-zeroed: injector 1's and injector 4's contact 1 to the same
  T3 pin both 0.001–0.002 Ω** (*owner*); the 1.8–3.4 Ω before was the
  probes, not the wire. **The supply to 1 and 4 is sound and alike**; 2
  and 3 and the control wires not measured (the intake on). **That 3-pin connector's latch
  is worn**: it holds, but comes off by pulling without pressing the
  tongue (*owner*). **The beeper joins one of its pins to contact 1 of
  injector 4** (*owner*) — the supply side, so the 3-pin connector carries
  the injectors' supply at least.
- **The wiring, from VW's diagram for this engine** (Golf/Bora 2.0 AQY,
  sheet 55/6; the text of the diagram read only in a garbled preview,
  eserviceinfo.com and portal-diagnostov.com, 5/11): **one supply for all
  four** — fuse S232 (No. 32, 10 A), 1.5 mm² red/violet, connection A101
  (relay terminal 87), connector T10a/5 (10-pin, cable channel left in the
  engine bay), 1.0 mm² red/violet to the splice **D95** in the harness and
  on to **contact 1 of each injector**, all red/violet. **Contact 2 to the
  ECU**, 1.0 mm²: cylinder 1 pin 73 violet, 2 pin 80 violet/green, 3 pin 58
  violet/red, 4 pin 65 violet/blue — the manual's pins (above). The sheet
  also lists **T3, a 3-pin connector near the intake manifold**, beside the
  engine speed sender G28 and the sender earth 220; which of its pins
  carries what the garbled text does not show, and the owner's beeper puts
  the supply on one. **So the supply is not split by pairs** (*reasoned*):
  a poor joint in it, the worn T3 included, would starve all four alike,
  not 3 — **against H4 through the supply**; what is left for 3 is its
  own branch after D95 and its control wire (pin 58).
- **What the loom can and cannot do unseen** (5/11, *reasoned*, at the
  owner's question). An **open** circuit — the plug off on 3/11 — is
  stored at once: P1240, injector 4, open circuit, sporadic. **No
  P1237–P1240 has ever been stored without a cut**, so a contact that
  drops out completely, even briefly, is unlikely. **A raised
  resistance is not stored**: as long as enough current flows for the
  output stage not to see an open, the ECU finds the circuit good while
  the injector opens late and short and the cylinder runs lean. That is
  what is left of H4, and only a measurement shows it.
- **6m measured, 17/11** (*owner*, `plan.md` 8z's night, the rail and
  the loom off, cold, the meter's leads 0.1 Ω to be taken off):
  **each injector across its pins 16.1, 16.1, 16.0, 16.0 Ω** in the
  order 1-2-3-4 — inside VW's 14–18 Ω and alike to the meter's last
  digit; **contact 1 to contact 1, all six pairs, 0.2 Ω** — 0.1 Ω of
  wire, against VW's 1.5 Ω at most. **The shared supply side of the
  loom and the four coils are sound and 3 is no different**, cold and
  at rest. **The loom flexed with the meter on: no change.** *Also
  read by him*: from "the common connector" to contact 1 of each
  injector connector, the same on all four — **3.05 kΩ to one of its
  pins, 0.8 kΩ to the other**; to contact 2, open everywhere. **The
  connector is T3**, the loom's 3-pin one by the regulator (*owner*;
  the 5/11 entry above, where one of its pins read 0.001–0.002 Ω to
  contact 1), **and on 17/11 that third pin 0.2 Ω, as the pairs**
  (*owner*). *Reasoned*: kilohms are not a
  wire but a path through other parts on J17's supply, the same for
  all four because their contacts 1 are one node (0.1 Ω apart), and
  contact 2 runs only to the ECU, so open is what it should read.
  **It says nothing of 3.** Not measured by this: contact 2 of each
  connector to the ECU (6n).
- **17/11, the fourth research** (S1, *The advance, the cold fast idle,
  a warm engine-off and a coast-down*; *What the forums say*, searched
  again 17/11): the advance does not exclude it — a lean cylinder burns
  slowly too; weakly against (*reasoned*): the cold idle after the
  fast idle, enriched and on longer pulses, is worse at matched load
  than the warm, where a fixed opening delay would cost a smaller
  share. **For the floor, 17/11 evening** (S1, *The floor and the
  common part read apart*): at idle speed 3's loss is a fixed amount
  that load does not shrink — what fuel short by a fixed amount gives,
  and a leak does not; the swell is H1's, the floor may be this. **The direct test is the injector's voltage and current, 3
  against 2, warm and running**: a raised resistance or a weak output
  stage shows as a late opening and a higher on-voltage, and an output
  stage of the TLE6220 kind diagnoses no raised resistance — closer to
  the fault than 6n's ohms at rest. **Dropped 26/11 night** (*the
  owner's decision*, at the engine): contact 2 sits towards the middle
  and on 2 and 3 cannot be reached with the upper intake on, and the
  intake off to lead a wire out is not worth the small chance of a
  finding; back-probing 3's wire at the ECU's connector was not taken
  up (*Kept for later*, 6r). 6n is what is left.
**Tests:** **the circuits measured** (among themselves on 17/11, above; *Kept for later*, 6n to the ECU; VW's repair manual, Golf Mk4, *Motronic injection and ignition system (2.0 ltr. engine)*, *Checking injectors* (workshop-manuals.com, read 5/11/2026)):
the injector itself 14–18 Ω at about 20 °C; each wire, connector to
connector, at most 1.5 Ω; contact 1 of the 2-pin connector is the
supply from the fuel pump relay J17, shared by all four, contact 2 the
ECU's output, at the 80-pin connector **pin 73 for cylinder 1, 80 for 2,
58 for 3, 65 for 4** (test box V.A.G 1598/22, whose sockets carry the
connector's numbers; the manual's, not yet checked on this car). Three of
four alike and one tenths of an ohm higher is the reading.
The injector loom flexed at 3 and 4 at a warm idle — **done by
the owner on 24/10, part-warm, during the first phone recording, above all
the repaired wire at injector 4, judged by ear only: no change heard**
(reported 28/10). Weaker than the planned
read (dips per minute in a capture), which was dropped with it. What
is left: VCDS 004 (the ECM's supply) beside 014.
VW's TSB 01-08-27 (the coil's ground wire, US sister engines) is the joint to
look at first if the spark side ever comes back.

### H5. Something in cylinder 4's knock window that is not combustion (S4, S5)

The ECU books anything at cylinder 4's crank angle to cylinder 4: G66, its
torque or connector; a loose ancillary part buzzing in a speed band; **an arc
at lead 4's plug end** (`refuted.md` C24). Injector 4's click is settled against (B7).

| S1 | S1s | S2 | S3 | S4 | S5 | S11 | S12 | S14 | S17 | S19 | S22 | S29 |
|---|---|---|---|---|---|---|---|---|---|---|---|---|
| — | — | — | — | ✔ | ✔ | — | — | — | ✔ | — | — | — |

**Tests** — *Kept for later*, 8w since 15/11 (*the owner*; not scheduled from
9/10): G66's torque and connector; S17's resonance placed by a slow
sweep in neutral to about 3,500 rpm, the flex first (asked of the
garage at Step 1, 8/12, which found nothing else; *the owner*, 27/11); after the VW leads, the neutral 026 holds and a 020
drive against `vcds/vcds-step2c-020-026-003.csv`.

### H6. Knock control relearning after the battery disconnects

Explains how S4 changed between logs, not S5. **Test:** 020 + 026 after a few
hundred km without a disconnect.

### H7. Fuel delivery at idle: rail pressure, one injector

**17/11: the one-injector form refuted** (`refuted.md` C29; S1, *The
first stop on the new gasket*): injectors 2 and 3 swapped, and on the
first stop after it 3 was −12 % and 2 +6 % as before. **What is left
of H7 is the rail's pressure** (list A, A4; S19), read only by a gauge
(*Kept for later*, 8u). The text below is kept as it stood for that form; its
injector parts are history.

**Re-read 12/11, the third research** (S1, *Every stroke named*):
the one-injector form would be injector 3's — 3 gives 10–20 % less at
every warm idle, in every state, which a short injector does. **But 3
was the weak one before the injectors were changed too** (`09`, `12`,
`17` of August, −11 to −23 %, seconds each), **so the injector itself
is unlikely: the same place would have to be bad in the old set and in
the new** (*the owner's argument*, 12/11; **15/11**: by the crank wheel
the weak cylinder of `17` was 2 or 3, and read as 2 the whole pattern
would have turned half a cycle with the injectors — *Naming the
cylinder*, *The names before the injectors*). An exchange of injectors 3
and 2 was agreed earlier that day as its test and **withdrawn
on this** (`plan.md` 6o, removed). What stays with the cylinder through
a change of injectors is its wiring and the ECU's driver (H4, 6m, 6n).
**12/11 evening** (S1, *The swell's shape, and what the common part
follows*): **against both forms.** One injector: the swell moves
neither the loop's regulation nor the injection time, so it is not
3's fuel. The rail's pressure: the common part is the same after high
revs as after none and the same on every day, within 5 %.

| S1 | S1s | S2 | S3 | S4 | S5 | S11 | S12 | S14 | S17 | S19 | S22 | S29 |
|---|---|---|---|---|---|---|---|---|---|---|---|---|
| ~ | ~ | ~ | ~ | — | — | — | ~ | ~ | — | ✔ | ~ | — |

- **3 the one cylinder throughout, P0303 four times** (S1, *Every
  stroke named*; S3) — one injector in reach by the cylinder; 25/10
  night's "the dips then sat on all four alike" (`40`, `41`) was a count
  that slipped: 3 led there too. **Against, by the owner** (3/11): the
  injectors are new (9/2026); **no swap** (*his decision*, agreed 12/11
  and withdrawn the same day, above), so this stayed untested — **until
  16/11: injectors 2 and 3 to be swapped in 8z** (*the owner's offer*;
  `plan.md` 8z, its reading). **Done 17/11** (*owner*): the injector from 3 is in 2,
  the one from 2 in 3, each on its own old ring; 1 and 4 where they
  were. *The
  owner's history of 3/11 — "on the new VW leads the dips were on all
  four alike and 3 came back only later; a bad injector would never
  have been even" — rested on those shares; by `cylscan.py` 3 was never
  even, and the argument that stands is 12/11's: 3 weak on the old set
  too.*
- **Against:** four new injectors and a new filter changed nothing in S1; the
  trims near zero; full-load pulls reach ~85 kW, where a weak pump shows first;
  the regulator (6/2026, 3 bar) dry at its hose, **no fuel and no smell at
  the hose's end when it came off on 25/10** (*owner*) — against a leaking
  diaphragm, not against one that does not answer its reference; injector tips clean on the
  borescope (19–20/10).
- **A plug washed clean by fuel** (a forum extract on the AEG/AQY, 20/10:
  *"#3 was much cleaner … replaced #3 injector as it was washing that plug"*):
  plug 3 is the cleanest here too. Weak, for the reasons above; a reason not
  to read plug soot as combustion quality.
- **12/11 night, off idle** (*Naming the cylinder*, *Off idle*): 3's
  deficit is not a share of its fuel — a fifth of a stroke at idle,
  1–3 % at full load. **Against** an injector on 3 that flows short in
  proportion; **not against** one short only at the idle's smallest
  quantities (or its wiring, H4).
- **For, since 24/10: S19.** A dripping injector or a regulator that does
  not hold gives a rich code and a start that floods after standing; the
  only hypothesis that predicts both. Every lean-side one (H2, H3, H4,
  H15: unburnt air reaches the probe) predicts P0171 or nothing, not
  P0172. **Since 24/10 not the only one**: a purge valve that does not
  seal predicts both as well (H16), and its test is cheaper.

- **The regulator's vacuum reference** (*the owner's question*, 25/10).
  The regulator holds the rail a fixed 3 bar above the intake through a
  hose to a narrow tube on the intake; the old hose was well perished when
  he replaced it in 6/2026, so crumbs of it could sit in that tube. **A
  blocked or open reference leaves the rail at the no-vacuum pressure at
  idle**, VW's 3.0 bar instead of 2.5 (`vcds.md`): about half a bar more
  across the injectors, roughly 8 % more fuel at idle and less and less as
  the throttle opens and the vacuum falls (*reasoned*: flow goes with the
  square root of the pressure across the injector). **That is the shape of
  this car's 032**, low at idle and normal at part load, and VW's "fuel
  pressure too high". Only a full blockage or a leak does it; a partly
  blocked tube only slows the response. **Tested 25/10 night** (6e,
  `idle-log.md`), cold, the hose off at the intake end twice: **the
  regulation went to −8.6 and −10.2 % within seconds** and came back
  when it went on, **no fuel at the hose** — the regulator answers its
  reference and its diaphragm holds (`refuted.md` C20). **Not tested**:
  its base pressure, the pump's non-return valve and the injectors, which
  only a gauge reads.
- **Found 25/10** (*owner*; `photos/fpr-vacuum-hose-2026-10-25-end.jpg`,
  `-side.jpg`): that hose's **intake end is breaking up** — on the photo
  the wall has come apart into layers with voids between them and a crack
  runs from the bore outwards *(this said "split" until the photo)*, after
  the many times it came off with the intake work, **no clip on it since
  6/2026**, and **at least once left on when the intake came off, so it
  was stretched and pinched** — the likely start of the crack, **from
  about September** (*owner*, 25/10; *this said "left off at least once"
  until he corrected it*). It blows through freely. The timing fits 032:
  low at idle at every reading since 24/9, the first after the MAF. **A split at the joint
  pushes rich, not lean** (*reasoned*): the narrow tube on the intake
  limits what the split can let into the engine, while the hose behind it
  fills from outside, so the regulator sees less vacuum than the intake
  has and holds the rail higher. How much depends on the split against the
  tube, unmeasured. **The first part found on the car that fits the shape
  of 032 and VW's "fuel pressure too high"**; its weight is not known.
  **Its own figure, 25/10**: 032 relearnt from zero since 24/10's
  clearing, about 10 km of driving on it, **−8.6 / +3.9 %** — **the most
  negative idle value on record** (before: −6.3), the part load positive
  as always (`photos/vcds-032-055-2026-10-25-before-new-fpr-hose.jpg`;
  055 −1.25 g/s; fault memory empty). **Read after a few seconds of idle
  with the old hose pulled off**, so it may carry them (*the owner*,
  25/10; *reasoned*: a fraction of a point at 6i's relearning rate, and
  the open hose pushes both ways — `idle-log.md`). **Replaced the same evening** with
  clips at both ends; 032 after some drives says the rest.
  **The first idle on the new hose, the same afternoon**: the live
  regulation **+6.5 % loads off for the first minute and a half**, and
  032's idle cell already **−4.7** from −8.6 — **the hose was carrying
  fuel**, so the rich idle trim is at least partly answered. **Partly**:
  two minutes in, the regulation fell to −10 % and settled near zero, the
  engine wanting about −5 % in all (idle cell plus regulation, an
  approximation) against about −2 % before — **about 3 points of fuel
  arriving on their own at a warm idle**, which fits the purge starting
  (H16; *reasoned*) — left unmeasured by the owner's decision (25/10), and
  6e's cold start showed no such step (`idle-log.md`). `IdleHealth` loads off **about 90
  at 80 °C of oil**, where it has sat before: the roughness is not shown to
  have gone with it (`idle-log.md`).
  **A drive later, the same evening (6j): 032 −7.8 / +6.3 %** — the idle
  cell back to about where it stood on the cracked hose, the part load
  higher than ever. So the rich idle trim is **not** answered by the hose;
  what it answered on 6i's first minute and a half did not last a drive
  (`idle-log.md`).
  **Its size, then** (25/10, *reasoned*): from −8.6 on the cracked hose
  to −7.8 a drive later on the new one is under a point, against the
  roughly 8 % a fully open or blocked reference would give — and the −8.6
  was read with the old hose already off for a few seconds. **The hose
  was at most a small share of the extra fuel**; the rest comes from
  elsewhere (H16, H17, or the regulator or an injector itself). **Since
  6e** (25/10 night) not H16 and not the regulator's reference: with the
  canister cut off the regulation sat near zero on top of −7.8 (H16), and
  the regulator answered its hose. Left: **an injector** (H17 refuted
  29/10, `refuted.md` C21) — a
  regulator holding a high base pressure would scale the fuel alike at
  every load, not take it away at idle alone (*reasoned*).

- **15/11 night, the old logs** (S19, *The old logs re-read for the
  split's form*): on 8n's relearn drive the idle's correction stood at
  −2.4 % for the first 80 s of a warm stop and at −5.9 % a minute and
  a half later. **Against a rail pressure that is simply high as the
  whole of the idle cell** — it would be there from the first second;
  not against it as the −2 to −3 % under the step, nor against a
  pressure that rises only at idle through the return (8u reads both).

- **3's place on the rail** (9/12, the sixth research; *reasoned*, a
  form not raised before): fuel short at cylinder 3's position — heat
  or vapour in that part of the rail at a long hot idle, which the swap
  of injectors would not have moved and which would fit a swell that
  builds with the heat soak. **Against it, the same measurement as the
  one-injector form**: a swell moves neither the loop's regulation nor
  the injection time (12/11), where a charge short of fuel on one
  cylinder leaves its oxygen in the exhaust and the front probe would
  read lean. Not taken further.

**Tests:** a rail pressure gauge (*Kept for later*, 8u, *the owner*, 15/11;
not bought from 10/10 until then; VW's figures: 2.5 bar at idle, 3.0 with the regulator's hose
off, **2.0 bar or more ten minutes after switching off**, the last being
S19's question — `vcds.md`). The swap of injectors 2 and 3 (17/11)
cleared the injector form (`refuted.md` C29).

### H8. Idle air control and the throttle body

| S1 | S1s | S2 | S3 | S4 | S5 | S11 | S12 | S14 | S17 | S19 | S22 | S29 |
|---|---|---|---|---|---|---|---|---|---|---|---|---|
| ~ | ~ | — | ~ | — | — | — | ✔ | — | — | — | — | — |

**The throttle body's plug** (8/12 late evening, *owner*; the album
22:25–22:45, `idle-log.md`): its rear wire seal crumbled black round
the wires, dirt or a dead insect between them, the six terminals clean
and the insulation whole; cleaned, sprayed, sealed with tape. A contact
there would reach S12 and the governor (*reasoned*); predicted in
`plan.md` (*After a change*). **Read on that evening's capture** (`65`,
`changecheck.py check 65 --record "throttle plug"`): **the throttle
plate 2.49° (003) against 2.48, met; the slow swing of engine speed
3.44 rpm rms against 4.07, a shift of −0.8 in its own noise — H8's
`hunt_rpm-` not shown**; H0's `common=` and `grade=` met (2.76 rpm rms,
46). No effect, as the owner expected; S12 on the drive not reported.

**The new throttle body against the ECU's throttle model** (16/12;
H23, *The low state is the load's cap*; *measured*, `tools/altfactor.py`):
since the body was renewed on 2/10 the engine takes about 0.6–0.7 of
the air the ECU's model expects at 20–35° of throttle, where on the
original body it took 0.97–0.99 on 24/9 (through the old air mass
meter) and 0.93–0.94 on 25/9 (the new one; 53 samples) — the two logs
before; both ends
of the travel agree. The ECU learns its altitude factor from that
ratio, so the factor stands at 0.60–0.78 where about 0.96 belongs, and
with it the cap on the load (H23) and the model's own load wherever
the code uses it. **For the idle: not shown** — the plate stands at
1.7–2.6° there, under the model's first point, and the idle's figures
do not follow the factor (H23). **16/12, the factor's readers
traced** (H23, *What the factor reaches*; *read in the code*): **one
path does reach the idle** — the idle air demand, the regulator and
the adaptation with it, is scaled by 128 / factor, so the governor's
air works at 1.45 times its calibrated gain with the factor at 0.70
or below, and the pre-control over-serves every step by 1.29;
**whether that gain is in the swings is not shown** (the regulator
holds through 3's swells, below; the slow swing does not follow the
factor on the captures). The model's load replaces the meter's only on
a fault or a collapsing reading at a wide throttle, so S12 ~ at a
light pedal has no path from it in the code.

**Against, the swell** (15/11, S1, *8h's plain idle and its loads*):
the idle regulator (055 field 2) holds through cylinder 3's swells and
falls on 18 warm stops, r 0.02 within a stop.

**For: S12's wandering speed (S20 until 25/11), by its timing** (*owner*, 26/10): the speed has been hard
to hold at a steady pedal since the job of 1–2/10, which fitted this
throttle and took up its cable's slack. Not measured; a capture with the
throttle held still would show whether the plate or the engine moves.

**Against, the target** (10/11, 0x288 b5; S1, *The idle speed
target*): the ECU's idle speed target is 780 rpm at every warm idle on
record and the engine holds 15–18 rpm above it every time; raising the
target to 830 left `IdleHealth` at 66. The governor's set point is
steady and met.

**Against:** a dip is one firing that fails and recovers in a quarter of a
second (three in four; one in five is two firings in a row, and warm
those lean to cylinder 3 too — S1, *How many strokes make a dip*, 5/11);
the dips do ride a 0.8 Hz swing of the idle loop (S1, 5/11), but as the
moment a marginal cylinder fails, not as a hunting loop of its own; the plate angle in every VCDS log is steady and
the misfires do not ride on it (27/9); the potentiometer track has no dead
spot or dropout on the bus; the throttle is **new since 2/10** (Pierburg
`7.03703.13.0`) and the idle fault outlived it; it acts on all four. Kept
because it is in the idle air path, not because anything points here.

**The owner's hypothesis, 26/10: the idle regulation itself.** 055's
learnt value has been negative on this engine since September, so the
ECU idles it on less air than its base model; **less air is a smaller
charge, and a smaller charge is nearer the edge S1 reads the idle at**
(*Load smooths it*) — more air, from a load or from the learnt value set
aside (S1, *A second reading*), calms it (*reasoned*). **For**: on 26/10
`IdleHealth` off the display fell as the value relearnt from −2.78 to
−0.90 (`idle-log.md`); 014's counting was read then as following the
value (`refuted.md` C19, refuted 2/11); S12's wandering speed dates from this throttle (*owner*). **Against**: in the same
log **014 counted about as often at −1.0 as at −2.8** (no trend,
`idle-log.md`); the display readings were single figures across changing
temperature, loads and time, with no `IdleHealth` in the VCDS log to set
against the value; and a dip is one failed firing (S1), which a
regulator can bring nearer but not cause.
**The A/C stop of 27/10** (6k; S1, *A second reading*): **for** — the A/C
sets the learnt value aside and the idle calmed at once, 014 silent for
eight minutes, and with every other load on the grade improved as the
learnt value walked from −1.04 to −0.77; **against** — in the A/C's sixth
minute, the learnt value still aside, the grade climbed back to 56–75.
One stop; it supports the regulation narrowing the margin, not as the
whole.

**The sum of 055's two fields does not move** (27/10, re-read over
every VCDS log with 055 and 014). Field 2 (the live regulator) plus
field 3 (the learnt value) sits at **−0.9 to −1.35 g/s at every warm
idle on record**, whether field 3 was 0.00 (2/10, 4/10 after 098),
−1.2 (settled) or −2.78 (26/10, when field 2 stood at +1.46). After a
reset the live field carries the whole correction at once and hands it
to the learnt one over **two to three minutes of warm idle**; the
learnt value always ends at about −1.1 to −1.3. On 27/10 the A/C did
the same bookkeeping: **everyday −1.07, A/C −0.98, A/C with the loads
−1.10** — the learnt value set aside, the correction the same.
So **zeroing 055 does not give the warm idle more air** beyond its
first minutes (*measured*, VCDS 003 on 4/10: 3.1–3.3 g/s and a plate at
2.6–2.8° in the quiet phase after the reset, as on settled sessions),
and 6k's calm with the A/C is the A/C's load, not the value set aside.
The one state that moved the sum was every load but the A/C: −0.69,
the ECU giving more air than its model. Against the regulation half of
H8 as "less air"; the −1.1 reads as what this engine needs at a warm
idle (`refuted.md` C19).

**Do 055 and 032 belong together?** (*the owner's question*, 26/10): the
ECU takes away both air (055) and fuel (032's idle cell). *Reasoned*, not
measured: **not through one cause**. Air the MAF did not see would push
055 negative but 032 *positive* (lean); extra fuel — vapour from the
breather or N80, fuel in the oil — pushes 032 negative, but the lambda
loop brings the mixture back to λ = 1, which leaves the idle's torque and
so 055 where they were. And both are answers, not causes: undone, the
idle would run rich and fast, not better. **The exception was 26/10**,
when 055's −2.78 was learnt wrong against the stick, and undoing it did
help.

**Tests**: **6g, done 29/10** — 032's idle cell back at −8.6 with 055 at
−1.11, so the two are independent and the rich idle has its own source
(H7, H16; H17 refuted, `refuted.md` C21). **5a, done 3/11** (`42`,
`vcds-step5a-warm-014-055-003.csv`): the learnt value walked from −0.28
to −1.24 over the warm stop, **only after a throttle blip** — each one
started it about 22 s later and moved it about 0.27 g/s over about
20 s (*owner*, seen in the log) — while field 2 gave the difference
back, the sum at −1.2 to −1.4 throughout. **`IdleHealth` fell as it walked**: 93
at −0.3 to −0.6, about 84 at −0.6 to −0.85, 41–67 from −0.85 to −1.25;
014 zero throughout. **Against the regulation narrowing the margin**
on its face, since the idle calmed as the learnt value went down; but
the stop came straight after the motorway, and the first minutes after
high revs read rough on their own (`tools/afterpull.py`), so time and
the value cannot be told apart on one stop (*reasoned*). Not a test
any more: 5b's stops are on a settled value.
**12/11 evening, 003 alone at three rows a second** (`50`; S1, *The
queue drive, and what the ECU sees through a swell*): the scatter of
the advance in a 10 s window does not go with the common part in it
(r +0.08, 48 windows) but with the scatter of engine speed (+0.75);
only its row-to-row jitter leans that way (+0.45), as a governor
answering would give too. Nothing for the regulation narrowing the
margin; the order of spark and speed step is finer than VCDS reads.

### H13. Deposits after years of gentle driving — inlet valves, chambers, ring lands

**10/12 evening, the level states** (S1, *What the level states tell
apart*; *agreed with the owner*): 3 level for 32 minutes on `58` with
its chamber's crust and its ring grooves as they were — **against the
chamber's hard deposit and a ring stuck in its groove as 3's floor**,
both fixed; **for the deposit that moves at a seat's edge**, the form
read with H1.
**Re-read 12/11, the third research** (S1, *Every stroke named*):
**for.** Cold, the weak strokes fall 3 > 4 > 1 > 2 and 4 is weak beside
3 — the borescope's order of the deposit (3 > 4 > 2 > 1) but for the
last two — and warm it is 3 alone, the cylinder with the most. A
deposit that soaks fuel cold fits both cylinders cold; a seat or a
stem that carries it fits 3 warm, its swell and its step (H1).
Against: the clean left 3's floor where it was (−9 % before its cut at
stop 3's end and −7 to −9 % at stop 7) and 3 led again a day later.
**12/11 evening** (S1, *The swell's shape*): the swell read as a seat
on 3 fouling at idle and burning itself clean (H1) is this entry's
deposit at work — it fits the clean taking the swell for a day and
`46`'s stops showing no growth at all; against "a flake moved", the
fall takes 30–45 s.
**17/11, the fourth research** (*What the forums say*, searched again
17/11; S1, *The advance, the cold fast idle, a warm engine-off and a
coast-down*): CARB's 2006 staff report gives a car whose intake valve
deposits on one cylinder made it rich by an EGR effect, the front
probe weighting it, the loop leaning all four and the rear probe lean
throughout — the first source tying one cylinder's deposit to the sign
of 032's idle cell; its size here a point or two of the cell
(*reasoned*). Read with H1, as what holds a seat off. The cold form
splits: 4's cold weakness fades steadily with the oil, 3's deficit
does not follow temperature after the fast idle.
**14/11 night, every cleaner set against the bus** (S1, *Before and
after each repair*): **against** — the DFI can, both 44K tanks and the
hydrogen left 3's weak strokes in a swell where September had them
(21–30 per 1000 at −16 to −23 %) and the grade's mean at 61–67 since
12/10; the hydrogen gave one afternoon of shallower swells. For: 014's
share halved in the week of the 44K tanks — with the regulator's hose
and the oil in the same week. *Another can was not planned until
17/11 evening*: the time 3 spends on its floor rose from 0–20 % to
21–81 % across that same week, and not after the Liqui Moly can of
15/10 (S1, *The floor and the common part read apart*), so **two more
cans of BG 44K Platinum** (`plan.md` 6t, *the owner's decision*).
**2/12, the fifth research** (S1, *From the beginning*): **against the
slow clean** — the time in 3's swells has fallen since October, but with
the stop's length and the high revs held it follows the day's
temperature, not the date and not the 44K Platinum's tank (t 0.1 as a
step); the swells an hour, their depth, 3's floor and 014 are flat. What
a deposit going a little at a time would have shown is not there.

**The ring form, for the floor** (17/11 evening, *the owner's
question*; *reasoned*): carbon in 3's ring grooves keeping a ring
sluggish. A ring seals by gas pressure, so it leaks most at the idle's
low pressure and less under load — a share that falls with load, which
can read as the fixed amount the floor is (S1, *The floor and the
common part read apart*); the EPR flushes, aimed at ring-groove
deposit, fell in the week the time on the floor rose. Against: 12 bar
even cold, little oil burnt, the plugs dry; it gives no swell. **Its
test**: the leak-down hissing at the oil filler on 3 (item 9), a dry and
a wet compression on 3 against the others; its cure an EPR flush or
the ring soak of Kia/Hyundai's TSB 23-EM-007H — **an EPR flush rides
with `plan.md` Step 3** (*the owner*, 10/12), read with the chambers'
clean and not told apart from it.
*Added 15/10 at the owner's request.* The engine seldom saw more than
3000 rpm for at least nine years (*owner*). Gentle use builds deposits where
hard use burns them off (*general*).

| S1 | S1s | S2 | S3 | S4 | S5 | S11 | S12 | S14 | S17 | S19 | S22 | S29 |
|---|---|---|---|---|---|---|---|---|---|---|---|---|
| ✔ | ✔ | ~ | ✔ | ~ | — | — | ~ | ~ | — | ~ | ~ | — |

- **11/11, the second research**: the clean's relief lasted a day
  (`47`), and **no source gives seat deposit forming again in a day** —
  the one time base found is about 200 hours for inlet-valve deposit
  (SAE 922263) — so a flake moved, or lodged and burnt away, fits better
  than regrowth (SAE 2000-01-2858: flakes trapped by chance, water the
  strongest trigger); and **the rough start after a hot drive is 3's**
  (S1, *The rough start of a warm stop*), read with H1's exhaust seat.
  *Reasoned*.
- **9/11, the clean** (S1, *The clean of 9/11*): **after it 3's swell
  was gone at stop 7** — its weak strokes 25 → 5 per 1000, the rough
  first minutes and 014's storm absent — **for, on 3**; **3's floor
  (−8 to −9 %) and the settled level kept**, and the swell back a day
  later: against H13 as the whole story. *This bullet read "its share of
  the dips 48 % → 23 %, its steady deficit 7–14 % → 0–3.6 %, 4's
  deficit kept" until 12/11.* **With its gas flowing
  the idle had no dips at all**: the weak strokes are a burn that fails,
  which deposit makes (*general*) but not it alone. ⚠ One stop each
  side; straight after the clean 3 was still short for minutes.
- **3 the weak one at every warm idle** (S1, *Every stroke named*; `43`
  −13 %), the one ranked first inside (3 > 4 > 2 > 1): for, though
  deposits act on all four in kind. **A hydrogen decarbonisation was
  done before**, 10/8/2021 (`vehicle-history.md`), its effect not
  remembered; the deposits of 10/2026 built up since. **The owner's
  reading of 3/11** — every cylinder dips, 3 the most, so a cause on
  all four with 3 worst; all four alike just after the VW leads and
  plugs, 3 worse again two weeks later, a cylinder that burns badly and
  wears its new plug down — **keeps its first half and loses its
  second**: the small unevenness is on all four (the common part) and
  3 is worst, but 3 was not even on `40`–`41` (−14 %, 64 % of the
  weak strokes on `40`), so nothing grew worse on 3 after the leads
  (*re-read 12/11*). The plug 3 beside the others would still show
  whether it wears (the 10/10 plugs read 3 the
  cleanest after nine days, `vehicle-history.md`), and **its gap with a
  wire gauge** at the same time (`refuted.md` A2, reopened for plug 3
  alone, 3/11). It costs the plenum off; **not for now** (*the owner*,
  3/11).
- **The look inside, 19–20/10** (H13 test 3, `idle-log.md`): **no inlet valve
  back is coked** — thin lacquer on all four, so no walnut clean; **the
  chambers carry it** — thin layers on every crown, a crust on 4's bowl edge,
  and **on 3 a layer breaking up, crown and exhaust valve alike**. Ports and
  chambers rank **3 > 4 > 2 > 1** — 3 the weak one warm, 3 and 4 cold.
- **The common part's form, list A2** (8/12 evening, *the owner's
  question*; *reasoned*): the deposit is on all four in its own measure
  (3 > 4 > 2 > 1), and so are the stroke-to-stroke scatter
  (3 > 4 ≈ 1 > 2) and each cylinder's floor — so H13 may make the
  common part as well as 3's share. Against: no cleaner moved the
  common part; the inlet valves carry only lacquer. Read by `plan.md`
  Step 3 (in the spring; since 10/12 evening repair A, the soak through
  the plug holes, 3 and 4 first) only if 1 and 2 are soaked too.
- **Consequence more than cause** (*the owner's reasoning*, 20/10): every
  cause put forward for deposits acts on all four alike, and 3 and 4 are
  worse — so their extra deposit reads as **years of poorer combustion on 3
  and 4**, from something that touches those two only (`refuted.md` C24). Once there, the
  deposit adds to it: a flake under a seat (18/10, `refuted.md` D10), heat and compression for
  knock on 4 (S4).
- **The inlet side, 7/11** (*the owner's reading*, H1): the crust at the
  seat ring's edge in the ports of 3 and 4, a lump standing out of it on
  3, 1 and 2 thin and even. **What the clean of 9/11 can reach**
  (*reasoned*): hydrogen burns in the chamber; the port above a closed
  inlet valve sees only the incoming charge, so deposit on the inlet
  side, the seat ring's upper edge included, is the least likely to go. The gas does pass the ports — it goes in behind the MAF
  (*owner*) — but cold, hydrogen and oxygen do nothing to carbon; what
  can clean is the flame and its steam, in the chamber (*general*; the
  vendors' chemistry above).
  So if 3 stays weak after 9/11, the inlet seats are left standing
  (H1), and the leak-down is the test. **9/11: 3's floor kept at stop
  7, its swell gone for a day** (S1, *The clean of 9/11*) — the inlet
  seat left standing is 3's. *This read "3 not weak at stop 7, 4 still
  is — the inlet seat left standing is 4's" until 12/11.*
- **4/11, the two patterns on their own** (S1; *reasoned*, agreed with
  the owner): with H1's exhaust seat on 3, **the one reading that fits
  both** the calm under load and the calm that lasts after revving
  (H1). **What 9/11 should then show**: loads off nearer loads on, and
  queuing nearer the drive after revving. *Not read 9/11: no stop after
  the clean had the A/C or a queue; the display's stops will.*
- **4/11, the owner reads coarse deposit up to the edge of 3's exhaust
  seat** on the photos of 20/10 (H1): for, the contact line itself not
  seen.
- **With a cleaner in, the idle after high revs starts calm and worsens
  over minutes; without one, the reverse** (S1, *After high revs*): one capture and two display evenings, so far (the second 18/11, on 6t's first can: 40–50, then 70–90 within a minute). 19/11 evening on the same can, after high revs at light load (not brisk), one stop to 62 at most, the next after the same kind of drive at 90–110 (*owner*: no correlation, not predictable): neither for nor against. 20/11 on the same can, a queue at 80–100 before the revs and mostly 60–89 after them (*owner*): the reverse of the pattern, against, one evening; the stop then 40–45 after about five minutes.
- **The end of 6t's first can, 22/11 evening** (S1, *The swell's shape*):
  3 on its floor for the first ~24 minutes of a warm stop, then swells
  every 6–7 minutes as before; the drive's warm idle Health 48, Misf 2.5
  a minute, the weakest −11.0 % against `54`'s 67, 7.1, −12.0. Weakly for
  (the floor held longer and the misfires fewer), one stop: `53` held ten
  minutes with no swell before any cleaner, and the swells' depth did
  not move. **The next stop, on the second can the same night, swelled after
  about 12 minutes**, as before (S1, the display table): the late swell
  did not repeat. The first capture after the tank reads it (below).
- **The end of 6t's second can, 30/11** (the display, 4.7 l left; S1,
  the display table): two short drives, the second's warm idle 75 / 6.5
  / −12.0 over 8.4 minutes, as 23/11 morning's 74 / 6.2 / −11.5 over
  11.5, 3 at −10.5 and −11.5 % at the drives' ends, 1 less 4 +7 and +8;
  the afternoon's three to the fill and after it alike (stops of a
  minute or two): neither for nor against, stops this short. **The first capture after
  the treated tank reads it** — 8e's, with the new rear probe (*the
  owner's decision*, 30/11; `55` was the capture on the second tank); `--expect floor_share+@H13
  swells_h-@H13 swell_depth+@H13` (`plan.md`, *After a change*).
- **18/10 has not come back** in six days of hard driving, a strong 44K
  tank among them (`refuted.md` D10) — what a flake that burnt off does.
  Weak: one episode, and its absence.
- **The steady pattern over the cylinders, re-read 12/11** (S1, *Every
  stroke named*): warm 3 alone gives less, 4 level, 2 and 1 above; cold
  4 weak beside 3, the weak strokes 3 > 4 > 1 > 2 — the borescope's
  order but for the last two; and 3's swell moves over minutes, as
  deposit that soaks and gives back fuel would (*reasoned*): for. *It
  read "warm 3 and 4 give the least", and "cold both spread over all
  four", until 12/11.*
- **25/11, load in finer steps** (*Naming the cylinder*, *Off idle*,
  F): 3's deficit follows the load, not the speed nor the lambda
  control; a crust that dilutes or wets the small charge fits it as
  H1's dilution does, and 1, 2 and 4 show no such step — **no change
  to its marks**.
- **Against:** a detergent premium fuel since 2017; compression even;
  **the strong first 44K tank changed nothing** (23–24/10, *owner*): about
  450 km on it, hours above 4000 rpm, and `IdleHealth` at the warm stops
  70–80 as before (S1, the table). The owner now expects the cleaner to do
  nothing for the idle (24/10).
- **14/12, the spark series** (S1, *The spark series read*): **the
  slow-burn form for 3 settled against** (`refuted.md` C37) — 3's floor
  flat, −0.13 ± 0.09 points a degree over 14° of spark, against the
  +0.4 a burn 4.5° late would give; **for A2, weakly**: the common part
  on all four followed the spark (−0.046 rpm rms a degree), about a
  quarter of what the lever did. Its dilution form for 3, deposit
  holding a valve off, is H1's and stands with it.
- **14/12 night, cylinder by cylinder** (S1, *The spark series,
  cylinder by cylinder*): at a late spark 4's scatter rose by over a
  quarter, 1's by a fifth, 2's by a seventh, 3's by a twentieth, and
  the cylinders parted as 2 over and 4 under — **not the deposit's
  order** (3 > 4 > 2 > 1); the "for A2, weakly" above does not hold by
  cylinder.

**Tests:** the cleaner and hard driving (a tank from 15/10, done; two tanks of
BG 44K, **the second run out 29/10, the idle no calmer at its end** —
everyday about 70 on 27/10 and 70–100 on 28/10 (S1's table); the
EPR flushes and fresh oil, done 26/10).

### H18. Oil past the valve-stem seals, drawn in at idle

**10/12 evening, the level states** (S1, *What the level states tell
apart*; *agreed with the owner*): **its one-valve form on 3 weaker** —
the idle's vacuum and the oil's supply to the guide are as steady
through `58`'s 32 level minutes as through any floor.
**12/11 evening** (S1, *The swell's shape, and what the common part
follows*): **for one valve, 3's inlet, as the swell's second reading** —
oil gathering at idle's vacuum and drawn in at once is a trap that
fills and empties, the sawtooth's shape; against, no blue smoke, the
plugs dry, and a load lifts the swell at once. **Against it as the
common part's cause**: the common part does not grow with the time
into a stop (r −0.09), which this entry's "worse after idling" asks
for.

*Added 26/10 at the owner's request*, from his reading of 26/10 (S1,
*Temperature*): the warm idle stays at 90–110 through a gentle warm-up
and calms only after a drive in which the engine works, and stays calm
for the next 15–20 minutes of idling. **The mechanism** (*general*;
owners' forums, not a manufacturer): a worn or hardened stem seal lets
oil run down the valve guide, and the intake's vacuum, highest at idle,
draws it into the cylinder, where it costs combustion; under load the
vacuum falls, the flow stops, and what collected burns away.

| S1 | S1s | S2 | S3 | S4 | S5 | S11 | S12 | S14 | S17 | S19 | S22 | S29 |
|---|---|---|---|---|---|---|---|---|---|---|---|---|
| ~ | ✘ | — | ~ | — | — | — | — | — | — | — | — | — |

- **For: the shape of 26/10**, worse after idling and gentle driving,
  calmer after work, the calm lasting — what oil collecting at a small
  charge and burnt off under load would give (*reasoned*).
- **For: the small unevenness on all four** (S1, *Every stroke named*,
  *The small steps are on all four*): the seals age together, and that
  part of the idle is common. **Against: the misfires and the steady
  deficit are 3's**, at every warm idle on record. *Until 12/11 this read
  "for: since the VW leads the dips sat on all four alike; against since
  3/11: one cylinder again" — those leads never spread them (Naming the
  cylinder).*
- **For, weakly: what the screen showed** on 19–20/10 (`idle-log.md`):
  a thin lacquer on the back of every inlet valve and wet patches on
  every crown. Oil from the guide would leave both, but so would the
  breather's oil mist, fuel or condensed water; a cheap screen with the
  engine stopped cannot tell them apart.
- **For, 12/11 night** (the one-valve form on 3): load helps, measured
  — 3's deficit a fifth of a stroke at idle and with the pedal light,
  1–3 % at full load (*Naming the cylinder*, *Off idle*); H3 and H20
  predict the same.
- **For, 17/11, the first direct sight of it** (`plan.md` 8z, the
  lower manifold off; H3, *Oil soaked into the joint*, *The lower
  manifold off*): **a dark brown liquid standing round the backs of
  inlet valves 2, 3 and 4**, there before anything was washed
  (*owner*; the album, 01:44:27–01:45:06), none seen at 1's. Oil down
  the stem onto a shut valve is what this entry claims. **It does not
  pick 3**: 2 and 4 stand in it too; and oil through the lower joint
  (H3) leaves the same. **What tells them apart** (*reasoned*): the
  joint is new from 17/11 — the swell gone on the stop after is the
  joint's oil, the swell as it was is not. **17/11 (`54`): the swell
  as it was** (S1, *The first stop on the new gasket*), so not the
  joint's oil (`refuted.md` C28); the stems, or 3's seat, are left.
- **Against: no blue smoke seen**, ever (*owner*, 26/10), and the plugs of
  20/10 dry black, not oily. The oil on every plug's thread is from the
  cover side and says nothing about the chamber.
- **Against: 26/10 itself.** The calm came after engine braking downhill,
  when the vacuum is at its highest and a leaking seal passes the most;
  the drive's load after it would have to burn off more than the coast
  drew in.
- **Against, 4/11** (S1, *driving does*): the calm after revving — the
  overrun on the way draws the most oil past a seal.
- **Against: the dipstick** (*Routine*, the oil level): no loss can be read between
  top-ups. **How much oil it burns is not known.** **5/11, the first
  reading** (*owner*; `photos/dipstick-2026-11-05.jpg`): **0.5–1 mm under
  the top mark at 155,546 km**, 522 km after it stood at the mark —
  within what the angle of the car and the draining time can make, so not
  a consumption by itself. **11/11 evening, the second** (*owner*, given
  12/11; the album 20:51:55, the car standing in the garage): **about
  another 0.5–1 mm lower**, the film ending a few millimetres short of
  the mark, at between 155,853 and 155,969 km — **some 850–950 km since
  the mark, two readings falling the same way: a small consumption**
  (*owner*: "it eats a little oil, nothing terrible"). How much in
  litres is not read off a dipstick without its span, which is not
  recorded here; no top-up yet. **The owner's reading**
  (5/11): oil past the rings, held by deposit (H13), which the wet-looking
  patches of the borescope photos might be — against it so far, the plugs
  dry, no blue smoke, compression even.
- **Against, 17/11** (S1, *The advance, the cold fast idle, a warm
  engine-off and a coast-down*): 3's deficit in the first 15 s after a
  coast-down — the deepest vacuum, where a seal passes the most — is
  what it is a minute later; nothing of 3's own is drawn in on the
  overrun.
- **S3 ~** for the same reason as S1: misfires at idle, on all four.

**Tests:** **the oil consumption on the fresh oil** after the change of 26/10,
read on the dipstick from a photographed level (*Routine*, the oil level) — oil
burnt lowers the level, fuel in the oil would raise it (`refuted.md`
C21); **the plugs** (*Kept for later*, 8v) at the next
change, for oily deposit on the firing end. A compression or leak-down
test does not reach the seals.

---

### H20. Coolant into cylinder 3 — a weep at the head gasket or the head

**10/12 evening, the level states** (S1, *What the level states tell
apart*; *agreed with the owner*): **weaker still** — a weep under the
coolant's steady warm pressure does not stop for 32 minutes (`58`) and
start again the next day.
**Re-read 12/11, the third research** (S1, *Every stroke named*): 3 is
the cylinder by every measure, which this entry needs; a weep would be
worst after a hot drive, as the swells often are, but they also start
minutes into a stop and end in a step (`40`, `47`), which pressure
falling slowly does not give. Its test stands (the CO₂ test, item 9).
**12/11 evening** (S1, *The swell's shape*): steam fits the mixture
not moving and every stroke weaker; nothing in a weep fills and empties
by the minute, and `32` grew three times over in one long idle.

*Added 4/11/2026 at the owner's request*, as a weak candidate after `43`
named cylinder 3. **The claim** (*general*): a millilitre a day past the
gasket or a hairline in the head next to 3 enters where the cylinder's
pressure is lowest, at idle vacuum, and steams the charge — a misfire
at idle on that cylinder, eased by load, and a plug kept clean.

| S1 | S1s | S2 | S3 | S4 | S5 | S11 | S12 | S14 | S17 | S19 | S22 | S29 |
|---|---|---|---|---|---|---|---|---|---|---|---|---|
| ~ | ~ | ~ | ~ | — | — | — | — | ~ | — | — | — | — |

- **For:** one cylinder at idle; load helps (a higher manifold pressure
  draws less in, *reasoned*); **plug 3 the cleanest** of the 10/10 set
  after nine days (`vehicle-history.md`, the photos), on the cylinder
  that misfires most; S2's puffs could be steam as well as unburnt
  charge.
- **For, 12/11 night**: load helps, measured — 3's deficit −21 to
  −26 % of a stroke at idle and with the pedal light, −1 to −3 % at
  full load (*Naming the cylinder*, *Off idle*); H3 and H18 predict
  the same.
- **Against:** **the level does not visibly fall** (*owner*, 4/11) —
  weak against a weep this small, which is why it is kept; **no
  emulsion** under the cover, on the cam or the dipstick (1/10,
  `refuted.md` C13); compression even (A4, cold); the borescope shows
  **no steam-cleaned crown** on 3 — its crown carries the most deposit,
  not the least (*What the forums say*, the photos read again, 4/11); the warm-up to
  99–100.5 °C holds; no white smoke reported; **the calm after revving**
  (S1, 4/11; *reasoned*): the coolant's pressure is highest after a hard
  drive, so a weep should be worst then, not best.
- **17/11, the fourth research** (S1; *What the forums say*, searched
  again 17/11): weakly against — with the warmer coolant of the fan's
  cycle 3 is a little better, not worse (+0.18 % of a stroke per °C),
  where a weep driven by the system's pressure would go the other way
  (*reasoned*); one AQY forum lead, 3 missing under about 800 rpm after
  a coolant stop-leak (not read to its end; no stop-leak ever put in
  by the owner, *owner*, 17/11). **The CO₂ test can miss a small weep** and tests the
  other direction; the system held at the cap's pressure for hours and
  the borescope in 3 read it better (a lead).
- **Test:** **a combustion-gas (CO₂, "block") test of the coolant**,
  warm — a few hundred Kč at a garage or a kit; `refuted.md` C13 never
  had one. A leak-down (H1's test) watched at the expansion tank for
  bubbles on 3 says the same.

---

### H22. The ECU sees a lower supply than the injectors get — their opening delay over-allowed, rich at idle (S19, S25)

*Added 27/11, agreed with the owner* (his question where the supply's
voltage is lost, and whether it touches the engine; the research of
27/11). **The mechanism** (*general*; HP Academy's injector dead-time
course and forum, SAE 2025-36-0174): an injector opens late by a time
that grows as its voltage falls, and an ECU adds that time to every
pulse from the voltage it measures — on its own supply pins. **Here the
two are fed apart** (*reasoned*, from the fuse card and VW's manual):
the ECU from fuses 10 and 29 (VW's *Checking control unit voltage
supply*, Golf Mk4 2.0: 004 field 2 at least 11.5 V; terminal 30 on the
test box's sockets 2+3, terminal 15 on 1+2), the injectors from the
fuel pump relay J17 through fuse 32. **If the ECU sees less than the
injectors get, it allows too long a delay and over-fuels**, most at the
shortest pulses — idle — by a fixed time, an additive error: what 032's
idle cell learns, and it takes fuel away there (−6 to −9 %, S19). Main
beam took 0.07 V off the battery and 0.54–0.63 V off 004 (15/11, H4),
so a load would widen the gap and enrich more (*reasoned*).

| S1 | S1s | S2 | S3 | S4 | S5 | S11 | S12 | S14 | S17 | S19 | S22 | S29 |
|---|---|---|---|---|---|---|---|---|---|---|---|---|
| — | — | — | — | — | — | — | ~ | — | — | ✔ | — | — |

- **For:** 004 sits 0.4–0.5 V under the battery with no large load
  (13.1 against 13.57 V, 15/11) and loses most of a load's step on the
  way (S25); 032's idle cell is additive and negative, as a fixed
  over-allowance at short pulses would make it; S12 ~ where a load or
  the pulse changes at a crawl.
- **Against:** it acts on all four alike, so **it does not pick 3**
  (S1, S3); whether M5.9.2 corrects the delay from its own supply pins
  is *not known* (the manual and the flash images not read for it);
  the gap at the injectors themselves never measured; H7's pressure
  and H11's probes (`refuted.md` C32 since 1/12) explain S19 as well.
- **Water in the ECU's bay** (9–10/12 night, *owner*, the album 10/12
  00:30; `idle-log.md`): standing water round the ECU after the car
  stood outdoors, the looms and the ECU wet, leaves and dirt beside the
  ECU's tray; **the ECU's two connectors clean and dry inside** (*owner*,
  10/12), so the water reached the earth point, not the pins. **It gives the earth point by the ECU, in the same bay,
  a cause for the verdigris found on 16/11** (*reasoned*), and the
  ECU's two connectors a way to take water. **Not a symptom** (*the
  owner's decision*, 10/12): recorded with Step 2's repair
  (`idle-log.md`). **The loom by the ECU has stood in water for a long
  time, not this once only** (*owner*, 10/12, from Step 2: the loom,
  not its connector; the small connector's earth wire black along its
  stripped length, the dried tide mark under the leaves) — for the
  meter's wires through it, H23, *A wet loom*. What it would cost the idle is not known: a damp
  contact on the ECU's supply or earth is H22's kind of loss, and it
  would come and go with the weather (*reasoned*).
- **The bus cannot show it** (9/12, the sixth research; *measured*,
  every 2-s window of steady running on `19`–`65`): the fuel counter
  (0x480) follows the injection time (0x288 b6) in proportion, with no
  offset of a dead time between them (the fit's intercept 0 to −0.6 ms on
  the cleanest drives, where a counter of the effective time alone
  would leave about +0.5 to +1 ms) — so the ECU's allowance for the
  opening delay is not readable off the bus, and H22 is read on 004
  and the voltages alone.
- **27/11 evening, measured** (8ab's 2c, `idle-log.md`; S25): with the
  ignition on and no current, 004 0.09–0.11 V under fuses 10 and 29 —
  taken as 004's own offset; **running with a seat heater only, 004
  0.18 V under fuse 32, about 0.1 V once the offset is taken off;
  running with every consumer on, 004 12.1 against fuse 32's 12.7 —
  about 0.5 V** — and fuses 10 and 29, the ECU's, 0.3–0.4 V under fuse
  32, the injectors', the lights making most of it. **The premise holds
  and grows with the load as H22 needs** (*measured*); the loss is
  mostly ahead of fuses 10 and 29 — a feed they share with the lights
  and fuse 32 does not — and only about 0.1 V more between those fuses
  and 004. **What it would cost the mixture is not known**: an
  injector's opening delay grows by a fraction of a millisecond per
  volt (*general*, not this injector's figure), against an idle pulse
  of a few milliseconds, so a few per cent at most at idle with the
  lights on (*reasoned*), the sign of 032's idle cell; and the lights
  are on in every everyday drive.
- **What the gap does to the mixture, read on 15/11's logs** (27/11,
  *an ad-hoc script, not kept*; `vcds-step8h-loads1*-004-033-036.csv`,
  the loads switched one at a time, 004 from 12.67 to 13.38 V at idle):
  033's lambda controller against 004, ten-sample means — **+0.4 to
  +0.7 % per volt, r 0.17–0.20**: lower 004, a controller taking fuel
  away, H22's sign, but weak. *This said "small — half a per cent or
  less for a 0.5 V gap — so H22 explains at most a small part of S19"
  until the owner's objection the same evening*, which holds: the logs
  were not made for it — the regression is against 004's level, not
  against the gap, which was not measured then and is only part of
  004's change; each load also changes the air and the idle control,
  which the controller follows too; and an effect of the size the
  mechanism predicts sits inside that scatter. **Not shown either
  way.** The size from the mechanism (*general*, not this injector's
  figures): an injector's opening delay changes by roughly a tenth of a
  millisecond per volt near 12–14 V, so a 0.5 V gap over-allows some
  tens of microseconds — **about 1–3 % of an idle pulse of a few
  milliseconds**, against an idle cell of −6 to −9 % (*reasoned*).
  Whether M5.9.2 corrects the delay from its supply pin at all, and how
  much it filters that reading, is *not known*. **Searched 27/11** (the
  owner's request): the original image (SW 1037352075, the private
  artifact *Beetle AQY ECU flashes*, its SHA-256 checked) scanned for a
  voltage axis of 5–16 points from about 6 to 16 V beside a falling
  table, as bytes and as 16-bit words, with a count byte and without,
  under several scalings — **nothing found**; without the software's
  map definitions (a damos for 1037352075) the table, if it is shared
  by axis or stored otherwise, cannot be named. The web gave nothing
  for M5.9.2 itself; a Bosch injector's correction quoted at about
  0.12 ms per volt (an HP Academy forum post, *general*).
- **The common part** (27/11, *the owner's question*): a poor joint
  need not be steady — **a flicker faster than a multimeter or VCDS
  shows** (both average over a fraction of a second or more) would
  vary each pulse's fuel on all four, which is the common part's form
  (*the owner's reasoning*, not excluded). **Against** (*reasoned*):
  the gap is largest with every load on, and **the idle is calmest with
  the loads on** (S1, *Load smooths it*), where a flickering joint
  carrying more current would make it rougher; and an ECU usually
  filters its supply reading (*general*, not known for M5.9.2), so a
  flicker in what it sees would mostly be averaged away — a flicker on
  the injectors' own feed (fuse 32) would act directly, but that feed
  read steady and near the battery. Measurable only fast: the
  analyser across the drop itself (8-bit, about 0.08 V a step, coarse).
- **More fuel, a calmer idle?** (30/11, *the owner's question*, his own
  "many assumptions"): the gap widest with the loads on, when the idle
  is calmest — so does the engine idle better with the fuel the gap
  adds, the idle being lean-limited? An engine does idle steadier a
  little rich of λ 1 (*general*), and "the true idle mixture lean" is
  H11's idle form (`refuted.md` C32); **but here, against** (*reasoned*, on readings
  already in these files): (1) **the loop takes it back** — a warm
  idle is closed-loop, the controller returns the mean to λ 1 within
  seconds and 032 learns a steady offset within a minute or two
  (`lambda-adaptation.md`), and the 15/11 logs show the controller
  taking a little more away as 004 falls (above, H22's sign), so the
  1–3 % the mechanism allows, alike on all four, does not stay in the
  charge for the minutes a loads-on calm lasts; (2) **what calms is the
  charge a stroke** (S1, *Load smooths it*): the A/C alone calmed it
  more than every other load together on 27/10 (35–50 against about
  57), though the lights and the heaters make most of the gap (27/11;
  the A/C's own share of the gap not measured), and off idle 3's step
  lies at the same b7 with the loop closed and open (S1, *Off idle*,
  F); (3) **the provider's gas calmed it most** (14–29, 9/11) with no
  fuel added — a charge easier to light, not a richer one. Not a new
  hypothesis (*not added*; the owner decides).
- **5/12, after the earth point C** (renewed 4/12, its crimps corroded
  through; the battery's clamps cleaned with it; "plan C", `idle-log.md`;
  `vcds-stepplanC-battery-004.csv`, *measured*): at a warm idle, a
  multimeter on the battery's posts, **every consumer on but the A/C:
  the battery 12.9 V, 004 12.2–12.5 V — about 0.5 V under; one seat
  heater: 13.95 V against 13.71–13.75 — 0.2–0.25 V**. 27/11's gaps
  (0.5 and about 0.2 V, then against fuse 32) **unchanged**: the
  prediction (004 nearer the battery, `plan.md` Part 2) not met. **The
  gap is not this earth's**, as 27/11 put most of it on the positive
  side ahead of fuses 10 and 29; H22's premise stands as it was. 004
  steps by about 0.07 V and fell 0.3 V over the two minutes under full
  load (the battery with it, read once), so the gap is good to about
  0.1 V.
- **7/12, at the garage** (*measured*, no multimeter): 004 12.18 V
  beside the MFD's 12.5 with every load on, the A/C included, and
  13.65 beside 13.9 with everything off (S25) — the MFD 0.3 V over 004
  both times, as on 27/11; and
  032 over the three drives after the earth point C −3.1, −2.3, **−4.7**:
  back in its band, so the earth point C moved neither 004's gap nor
  the cell H22 would make (`lambda-adaptation.md` M3).
- **10/12, Step 2's captured drive** (`66`; the earth point by the ECU
  renewed the same night, its drop not measured, *the owner*;
  *measured*): **004 at the warm idle 13.3–13.7 V** (the new
  alternator's charging; the battery not read, so the gap not), **at
  the pulls 13.37–13.86 V against 13.79 at part load** — the ECU's
  supply and earth hold at a pull's current to a few tenths, alike in
  the meter's two states (median 13.72 V at the first nine pulls, low,
  and at the next six, high); **032 from zero to −3.1 / +7.0 %**, as on the
  first drive after 4/12's reset (−3.1 / +2.3): not nearer zero on
  the first drive, so **`a032_idle_after+` not shown**, `grade=` met
  (`changecheck.py check 66`); **the drives after it, −6.3 and −5.5
  (10/12), back in the band** — the renewed earth by the ECU did not
  move the idle cell (`refuted.md` C27; `lambda-adaptation.md` M3).
- **Tests:** another day, *Kept for
  later*, 8af — the branch the ECU's fuses share with the lights found,
  and 2c's readings again after the fuse holder and the cables are
  renewed (the owner's intention) or the branch mended.

### H23. The ECU's throttle model against the throttle body fitted 2/10 — its altitude factor learnt low: through the cap to the load at a wide throttle, through the idle air's density term to the governor (S19)

*Reworded 16/12/2026 at the owner's decision.* Until then: "A poor
connector at the air mass meter, or its signal otherwise off — through
the fuel to 032, through the governor's model to the idle". What the
data left of that: the signal's forms are settled against (`refuted.md`
C35, C36, C38), the renewed plug neither made nor cured the two states
(8ae), and the states themselves are the ECU's cap on the load (*The
low state is the load's cap*, below). **What it is now** (*read in the
code*, *measured* on the logs): since the body of 2/10 the engine takes
0.6–0.7 of the air the ECU's throttle model expects at 20–35° of
throttle; the ECU's altitude factor is learnt from that ratio and
stands at 0.60–0.78 where about 0.96 belongs; and that factor reaches
the load at a wide throttle through the cap, the idle through the idle
air's density term, the start and four diagnoses (*What the factor
reaches*, below). **Why the body and not the meter is the cause of the
ratio is reasoned, not measured**: two logs before the body — 24/9's
through the old meter, 25/9's on the new one with 53 samples at
20–35° — and the
meter reading the model's air within 3 % at full throttle whenever the
cap is clear (4/10, 9/10). Everything below the next paragraph is the record as it
was written under the old name.

*Added 28/11 at the owner's request*, general on purpose: whatever is
wrong between the meter's film and the ECU's reading — a contact, a
crimp inside the old plug, the meter's earth (contact 3, which carries
its heater current as well as its signal's reference), the broken lock
of the car's half (`refuted.md` C27) — and not a flicker or a drift,
which the data do not show. **Why it is here at all: the idle calmed
when the meter was renewed (24/9)**, more than a meter's corrected
error explains. *(For a few hours of 28/11 that was a symptom of its
own, S27; removed at the owner's decision — the symptoms are what he
sees or feels — and its reading is here.)*

**What was seen at 24/9** (*measured*; S1, *Before and after each
repair*; `refuted.md` C2): the old meter in the morning (`19`, `20`)
and the new one the same afternoon (`24`), both on fresh adaptations —
**`IdleHealth` 113 → 91, the dips a minute 26 → 12, cylinder 4 up from
−9 to −4 % and the other cylinders' weak strokes halved, while 3 did not
move (25 → 30 weak per 1000) and the common part did not (3.3 → 3.2 rpm
rms)**. A meter's error is corrected for the mixture by the lambda loop
and learnt into 032 (−16.4 / −13.3 % on the old meter), so the idle
should not have moved with it. **Not the rough start after high revs**
(S1s): no stretch above 4,000 rpm came before any of `19`'s or `20`'s
idles (`tools/afterpull.py --all`, 28/11).

**Read again 28/11** (*measured*; every warm standing idle with oil at
93 °C or more, the A/C off, the pedal at rest, in minute windows; 0x280
and 0x288 of `19`, `20`, `24`, `26`, `28`–`32`, `40`, `44`, `47`, `49`,
`53`–`55`; *an ad-hoc script, not kept*):

| | the old meter (`19`, `20`) | every capture since (14) |
|---|---|---|
| b7 at a warm idle | **41–49** (29 at `19`'s first, cooler idle) | **19–27** |
| engine speed's slow swing, 0.5–1.2 Hz, rms | **5.7–6.4 rpm** | **3.3–4.2 rpm** |
| engine speed, 1.2–4 Hz, rms | 4.9–5.2 rpm | 4.0–6.0 rpm |
| injection time (b6) | 52–57 | 33–41 |
| b6's slow swing, 0.5–1.2 Hz, of its value | 1.0–1.2 % | 0.7–1.5 % |

**The old meter's idle swung more at the idle loop's own frequency**
(about 0.8 Hz, the swing the dips ride, S1, *What comes before a dip*),
**by about 60 %**, and nowhere else — not faster, not stroke to stroke —
**while the commanded fuel's relative swing was the same**: not the
lambda loop's swing (C2's first candidate, answered against) and not a
flicker (C2, 28/11). **And the ECU's torque byte at idle stood about
twice as high**, with the same throttle plate and fuel per stroke (C2):
the ECU believed in a load it did not have.

**The claim** (*reasoned*; how M5.9.2 governs the idle is not
documented here): **the meter's reading goes into the ECU's load and
torque model, not only into the fuel**. The idle governor works through
that model — its spark and air corrections are reckoned from the torque
the model says they make — so a model wrong by a third of the air
changes the governor's loop gain, and a loop with the wrong gain hunts
at its own frequency. The lambda loop and 032 correct the fuel;
**nothing corrects the governor's model** (055 learns air, not the
model's gain). The dips ride that hunt, so they halved with it, most on
the weaker cylinders (4 beside 3), with neither 3's own deficit nor the
common part's stroke-to-stroke scatter touched. **So the engine is
sensitive to the meter at idle through the governor, not through the
mixture**, and a reading off by a few per cent now — a contact, the
earth — would reach 032 (S19; `lambda-adaptation.md` M2) and, in its
measure, the idle's hunt.

| S1 | S1s | S2 | S3 | S4 | S5 | S11 | S12 | S14 | S17 | S19 | S22 | S29 |
|---|---|---|---|---|---|---|---|---|---|---|---|---|
| ~ | — | — | — | — | — | — | ~ | — | — | ✔ | — | — |

- **For:** 24/9's calmer idle and its reading above; the meter's own
  reading **4–6 % lower on all three logs since 8y** cleaned the plug and
  the ECU's earth (`lambda-adaptation.md` O9); the plug's lock broken
  with pieces inside (C27); **the old plug taken apart at 8ae** (2/12,
  *the owner*): the housing brittle, the lock falling to pieces as it
  came out, **the terminals loose in the housing** though not corroded,
  the wires undamaged — the plug, not the wiring, was worn (felt, not
  measured: no resistance read across it); the swap of 24/9 renewed the meter's half of
  every contact too, so its change was a contact's as well as a
  sensor's (*reasoned*). S12 ~: the same model sets the torque at a
  crawl.
- **Against:** **no flicker and no drift** on the bus, before or after
  8y (C2, 28/11); the ECU's injection the same for every cylinder to
  0.2 %, so not 3 (C2); **since 8y nothing in b7 (21–25) or the slow
  swing** (3.4–4.2 rpm before, `44`–`53`; 3.3–3.6 after, `54`, `55`);
  one drive after 8y put 032 back at −5.5 (C27). The common part and 3
  did not move at 24/9's far larger change, so S1 at most through the
  dips' rate. **Caveats** on the reading: one morning on the old meter,
  seven minute windows; fresh adaptations on both sides; the intake
  hose off and on with the swap; b7's meaning at idle is the dbc's
  (*Fahrerwunschmoment*), not read for this ECU.
**8ah, the meter unplugged, 1/12** (*measured*; `56`, the end of 8e's
27-minute warm stop, oil 98 °C, the everyday state; VCDS 003 alone,
set by the stall at the pull, +3,463.3 s; *ad-hoc scripts, not kept*).
The plug came off at 3,480.7 s (01:41:10 on VCDS's clock) and went
back at 3,620.9 s — **140 s**; the engine fell to 571 rpm half a
second after the pull (VCDS 560; the owner's "nearly stalled") and
caught within a second:

| | the meter in, 2 min before | **the meter off** (from 4 s after) | in again, before the restart | 2–4 min after the restart |
|---|---|---|---|---|
| `IdleHealth` | 42 | **199** | 57 | 45 |
| speed's slow swing, 0.5–1.2 Hz, rms | 3.4 rpm | **6.5** | 4.5 | 3.5 |
| speed, 1.2–4 Hz, rms | 4.3 rpm | **11.1** | 4.8 | 4.4 |
| 3, 1, 4, 2 against the four's mean | −10, +7, +3, 0 % | **−30**, +11, +10, +10 % | −13, +5, +1, +8 % | −8, +5, +1, +3 % |
| weak strokes per 1000: 1 / 3 / 4 / 2 | 0 / 9 / 3 / 0 | **52 / 134 / 65 / 34** | 0 / 12 / 3 / 0 | 6 / 4 / 0 / 1 |
| b7 | 22.0 | **17.1** | 24.8 | 22.7 |
| injection, 0x288 b6 | 36.1 | **31.3** (−13 %) | 38.8 | 36.7 |
| the ECU's fuel counter, 0x480, a second | 309 | **334** (+8 %) | 319 | 302 |
| 003: air, g/s | 3.05 | **2.74–2.80** (its substitute) | 3.75–3.89 at once, 3.06 after 90 s | 3.27–3.40 |
| 003: throttle plate | 2.6° | **4.3–4.8°** | 3.5–3.9°, 2.6° after 80 s | 3.0° |
| 003: advance, mean | 1.7° | 2.5° | 2.2° | 2.4° |

- **The ECU's substitute under-reads the air by about a third.** The
  idle actuator opened the plate from 2.6° to 4.3° at the pull and held
  it there; when the plug went back the meter read **3.75–3.89 g/s**
  with the plate still at 3.5–3.9°, falling to 3.06 over 90 s as the
  plate closed. So the engine took **about 3.8 g/s or more** without the
  meter — a quarter more than with it — while the ECU reckoned 2.77
  (*the air at 4.3° reasoned from the readings at 3.5–3.9°*).
- **b6 is the meter's own child; the fuel counter is not.** b6 fell
  from 35 to 23 within 0.1 s of the pull and rose from 33 to 53 in one
  10-ms frame when the plug went back, and it kept to the ECU's air
  figure throughout (b6 ÷ g/s 11.8, 11.3, 11.6 before, without, after):
  **b6 is fuel reckoned from the air figure, before anything slow acts
  on it** (*measured*). The fuel counter rose 8 % while b6 fell 13 %:
  something on top of b6 added about a fifth — the lambda loop most
  likely (*reasoned*; 033 was not logged at 8ah).
- **Why the lambda loop did not mend it** (*the owner's question*,
  1/12; the same data in 2–10 s windows): the fuel on top of b6 (the
  counter ÷ b6 × rpm) rose **from ×1.00 to about ×1.20 within 5–10 s
  of the pull and then stayed flat for two minutes** (13.1–13.5 against
  11.0–11.1 before), while the plate settled at 4.3° by 20 s and the
  grade sat at 171–212 in every window to the end — **no further
  correction and no recovery**. The loop trims the fuel reckoned from
  the meter; without the meter that base was a third short, and the
  correction stopped at about a fifth: **either the controller at its
  limit, or the ECU running its substitute open-loop with a fixed
  enrichment** — which, is not known (033 not logged; *general*: Bosch
  limits the controller's reach, this ECU's limit not read). **The
  governor could not help either**: the air it added (2.6° → 4.3°) did
  not bring fuel with it, the substitute hardly moving with the plate
  (2.77 g/s), where the meter would have — the air path and the fuel
  path were cut apart. **The plug back joined them at once**: b6 up in
  one frame, the extra correction gone within 5 s (the ratio back to
  10.0–10.3), the plate closed over about 50 s.
- **So the idle ran lean** (*reasoned*): about 8 % more fuel for a
  quarter or more more air, λ roughly 1.15–1.2 if the counter is the
  fuel injected. **The moment the meter came back the fuel rose (b6 31
  → 53, the counter +12 %) and the engine ran up to 890 rpm on the same
  plate** — more fuel giving more torque, which only a lean mixture
  does. The governor made up the torque with air, not spark (the
  advance as before), which is why the plate opened.
- **Every cylinder misfired, 3 first and most**: weak strokes from
  almost none to 34–65 per 1000 on 1, 2 and 4, and to 134 on 3, its
  deficit trebled to −30 %; the roughness grew most from stroke to
  stroke (1.2–4 Hz ×2.6) and less at the governor's own frequency
  (×1.9). **It is a lean misfire, not a governor's hunt**: what H23's
  claim needed to show — the 0.5–1.2 Hz swing following the meter — is
  drowned by it, so **8ah reads H23's governor form neither way**. What
  it does read: **b7 follows the meter** (22 → 17 with the substitute's
  lower air; to 30 when the meter came back reading the extra air), so
  the ECU's torque figure is built on the meter, as the claim said.
- **On the bus**: 0x280 b0 bit 7 set for exactly the 138 s the ECU had
  no meter (3,483.1–3,621.1 s; never otherwise in the capture), and
  **the brake unit's ASR lamp** (0x1A0 b1 bit 1, the dbc's lamp bits)
  lit 2.4 s after the pull and **stayed until the restart** — the amber
  lamp the owner photographed at 01:42:34 (a triangle in a circle of
  arrows; the album). **The engine lamp did not light** with the engine
  running. The fault memory after: **P0102 (G70) and P0112 (G42), both
  "too low", sporadic** — so **G42, the intake air temperature, is in
  the meter and on its plug**, and contact 1's 4.6 V with the plug off
  (15/11, `refuted.md` C2) is most likely G42's line held up by the ECU
  (*reasoned* from the code).
- **After the restart** 3 read −20 % for two minutes and −8 % after;
  b7 25 and 003's air 3.3–3.4 g/s at 3.0° for the first minutes, then
  as before.

**What it means for 8ae** (*reasoned*): **the engine has little margin
to lean at idle, and 3 the least** — any leaning reaches 3 first, which
fits every form in list B and tells none of them apart. But a contact's
error is a few per cent (8y's step was 4–6 %), not a third, and **at a
steady idle the lambda loop takes a few per cent out within seconds and
032 learns the rest** — the meter's error today is what 032's idle cell
holds (−4.7 %). **A poor earth (contact 3) lifts the signal**, so the
meter reads *more* air and the ECU fuels richer, which the loop then
removes: the negative idle cell, the side of λ the idle tolerates;
8ah showed the other side. So 8ae is predicted, as written, to move
032's idle cell and 003's air, not the roughness (`plan.md`, *After a
change*). **Two things 8ah gives 8ae**: **b6 at 10 ms shows the meter's
signal unfiltered**, so a contact that flickered would show there —
C2 found none on 20 captures, and a capture after the renewal reads
the new plug the same way; and **a terminal not home shows at once** —
the engine nearly stalling, the ASR lamp, P0102/P0112 — as at the pull.

- **Tests:** **`alt1` done** (16/12; *`alt1` read*, above): 006.4
  read directly through a drive, the reading of the code held.
  **`alt2` and `alt3` done** (16/12 night; *`alt2` and `alt3` read*,
  above): both fit the recipe's curve, held out.
  **Step 4**, the
  plug measured from behind with the engine running (*the owner*,
  3/12), **dropped 16/12** (*the owner*): the two states are the ECU's
  cap (`refuted.md` C38), not the plug. **The throttle model fitted to
  the body of 2/10** (*the owner*, 16/12, later: the new body stays —
  it works well, its stop is better and its idle switch can be heard):
  a recipe that brings the model to the measured air, **built 16/12
  night** (*The model fitted*, next; `plan.md` Part
  2, *The throttle model's fit*); its drive reads
  whether the factor then stands near 0.96 through a drive, and
  whether the idle's air at its calibrated gain moves anything.
  **The model fitted** (16/12 night, *measured*; `tools/altfactor.py
  --fit`, 92 logs with 003 and a load field since 3/10, 103,016
  steady samples off the cap): by the map's cells the air over the
  model reads 0.98–1.00 at 10°, 0.82–0.96 at 15°, 0.69–0.81 at 20°,
  0.56–0.76 at 30°, 0.73–0.84 at 35°, 0.94–1.01 at 40°, deeper the
  higher the engine speed — **and read along each speed's own row it
  is one angle everywhere: 15.2° reads as 14.3°, 20.0° as 16.9°,
  29.9° as 20.8°, 35.2° as 27.3°, 39.9° as 38.2°**. With those five
  columns read at the body's angles every covered cell from 1,840 to
  4,000 rpm at 10–45° stands at 0.93–1.06 (all but two at
  0.97–1.04), two drives held out at 0.95–1.05, and the factor the
  adaptation would settle at inside its window at 0.95–1.02 where
  the original model gives 0.60–0.80. *Reasoned*: **the body of 2/10
  opens, or reads, differently through the middle of its travel** —
  up to 9° at 30° — which is the whole of "the factor is low": no
  pressure, no leak, no meter. Whether the potentiometer or the bore
  does it the logs cannot say. **The transient fuel follows the same
  map** (`plan.md`, *The transient fuel, before and after*): today a
  tip-in to 30° is dosed for 83 counts of load where the air rises
  by 52, and from 30° to 40° for 8 where it rises by 38. **Proposed, not planned**
  (`roi-plan.md`, *The review of 16/12*): the two throttle bodies on
  the bench, the original refitted for one captured drive — kept there
  unless the factor is shown to reach the idle (*the owner*, 16/12).
  **8ae** — **the plug renewed the night of 1–2/12**
  (*the owner*; the test start without a fault; the new terminals
  are closed tubes, not gold-plated, and grip tighter than the old
  split springs); **its captured drive done 2/12** (`60`, *8ae read*,
  below); 032 over the days after it. **8ah
  done 1/12** (above). **The 2018 meter cannot be refitted** (C2's
  test): the owner has thrown it away (*owner*, 28/11).
**8ae read** (2/12, `60`; *measured*; `changecheck.py check 60
--record 8ae`): **as predicted on the grade (66), 3's floor (−6.5 %)
and the common part (2.70 rpm rms)**; **the idle air and 032's idle
cell not shown** — 003 at the warm stop 3.07 g/s, as on `54` and `55`,
and 032 −6.3 cold, −4.7 at the end, both as on `56`–`58`. The fault
memory empty, no near-stall, no lamp: every terminal home. **Not
predicted — 003 at full throttle 15–25 % lower than to 17/11 at every
speed** (388–432 mg a stroke against 460–535), its highest 87.4 g/s
against 89–93, while the fuel and the acceleration did not weaken; on
the second drive (`61`) back at 508–525 mg. **Not the cold**: colder
air is denser and fills more a stroke (*general*), and `58`'s night at
−3 °C had the highest b7 and fuel at full throttle of all.

**The low state is the load's cap — read 16/12** (*the owner's
session on the altitude factor*; *measured* with `tools/altfactor.py`
on every VCDS log that holds a load field and 003, the code *read* in
`ecu/README.md`, *The altitude factor, the throttle model and the cap*).
- **The code**: the meter's load is filtered and then **cut off at
  `CA92`** — a map on engine speed and throttle (`0x8D26`) × the
  altitude factor × the intake air's factor — before it becomes `A6`,
  the load every map reads; VCDS's load field is 256 × `A6` over that
  same cap, so **a field at its top, 99.5 %, is the load standing on
  the cap**. The factor `C00C` is learnt: inside a throttle window (25°
  to 50–80° at about 1,900–4,500 rpm; full throttle is outside it) it
  moves by the meter's load less a throttle model's (`0x8E08` × the
  same two factors), so it settles at **the measured air over the
  model's in that window**. Its reset value is 0.898; the cap's map
  stands about 1.3 × the model's at full throttle.
- **The load field at full throttle** (2,500–5,300 rpm, the throttle
  at 80° or more): on the cap in **142 of 145** samples on `60`, **48
  of 48** on `65`, **52 of 56** on `66`'s log, **129 of 129** on `81` —
  the low drives, 415–442 mg a stroke — and in **none of 207** on 24/9
  (the field 75.7–87.0 %, 517 mg; `19`, the morning's drive on the old
  air mass meter, which was changed that afternoon — until the audit's
  A008.4 this log was read here as the new meter's); `61`, a high drive, 7 of 20 at
  520 mg, the cap just above the air. The low state's marks all follow
  (*reasoned*): only with the throttle open (the cap's map starts at
  40° and the model has headroom below), the same shape over speed
  (the map's), **three times the smoother** (a product of two tables,
  not a flow), the lambda loop closed and adding 6–22 % (the fuel
  reckoned on the cut load), more advance, the car pulling the same.
- **The factor rebuilt, minute by minute** (the load field, 003's air
  and the cap's map give the factor × the air's factor): **0.99 on
  24/9**; **0.85–0.90 at the start of every drive after a reset** (`66`
  0.897, `81` 0.868, `63` 0.852 — the reset value); falling to **0.60–
  0.65 within 6–12 minutes** once the drive reaches the window (`66`
  0.88 → 0.595 over minutes 3–12, 435 window samples, 385 under the
  model), its pulls then on the cap; and **rising again when the
  throttle is held wide inside the window** (`66` 0.60 → 0.73 over
  minutes 21–27, the pulls turning high; `81` 0.65 → 0.77). `loop1`'s
  006.4, 0.648, is the same figure read directly. So the state switches
  both ways within a drive, with nothing on the bus going with it: the
  cap clears the engine's air at about 0.75 and cuts it below.
- **`alt1` read** (`82`, 16/12; **006.4 logged beside 003 and 014
  through a whole drive**, `plan.md`'s predictions written before it):
  - **Before the start −34.4 %, with 032 at 0.0 / 0.0** after the
    owner's fault clear at midday, and −23.4 % after his clear at the
    end (−22.7 before it): **a fault-memory clear does not reset the
    factor** — the reset is the kept memory's whole clearing
    (`ecu/README.md`), which an ECU write and a battery disconnection
    do.
  - **It moves as the code reads**: 45 steps of 006.4 in the drive, 30
    up and 15 down — **14 of the 15 down with the throttle at 20–35°**
    (the other at 18°, the row before a wide throttle), **22 of the 30 up at 35° and wider** (5 at
    20–35° on the way through to it, 2 under 12° and 1 at 12–20°, the
    row after a wide throttle or the second writer's one count on a
    338 s overrun, `ecu/README.md`); **not a count in 57 minutes of
    standing idle** (−24.2 %) nor in the idle after the start. Over the
    drive −34.4 → −35.2 at 30° (minute 7), up to −28 % by minute 15
    and to −22 to −26 % through the pulls of minutes 29–45; down
    again by 1.5–3 points in each stretch at 25–32° (2,492–2,498 s,
    four steps in six seconds).
  - **The pulls stood at the cap's edge**, not clear of it: with 006.4
    at −21.9 to −27.3 % the load field read its top code in 22 of 27
    full-throttle samples (97.5–98.3 % in the rest, at 3,160–3,450
    rpm), 477 mg a stroke, b7 182 — **high by the bus (`HH`), cut by
    about 3 %** (`79` and `80`, clear of it: 495–514 mg, b7 188–190).
    The plan's line "under 99.5 % through a pull begun above about
    −28 %" **missed**: it left the intake air's term out — the product
    of the two on the cap was 0.716, under the 0.75 at which the cap
    clears (above). **Not against the reading of the code** (its mark:
    a pull on the cap with 006.4 above −20 %; none), and the owner's
    "at 2,000 rpm in fifth, foot to the floor, 99.5 % at once" is the
    same edge at 006.4 −25.8 %.
  - **The rebuild holds** (`altfactor.py --direct`, the tolerance set
    before the reading, A008.5): the factor from 006.2 and the same
    row's 003 less 006.4 × the intake air's term from 006.3 — **all
    100 stable minutes within 0.02** (medians −0.019 to +0.020); of
    the 6,879 single samples off the cap 2,790 outside it, median
    +0.002 (reported, not judged). So a drive without 006 reads **the
    factor times the intake air's term** to 0.02 from the load field
    and 003 — **not the factor alone** (the audit's A009.3): paired
    from 014 and 003 the product holds in all 100 stable minutes, the
    factor by itself misses by over 0.02 in 59, up to −0.057; at the
    stop the product went 0.705 to 0.752 with 006.4 still at −24.2 %.
  - **The idle beside it**: the factor at −24.2 % through the stop
    (`loop1` −35.2 %; its product with the air's term at idle 0.72,
    `81` 0.76, `79` 0.79), and 2, not 3, the weak one (S1) — one more capture in which the idle's picture and the
    factor do not go together.
- **`alt2` and `alt3` read** (`83`, `84`, 16/12 night; 006 before and
  after each, 014 033 003 between): **006.4 −23.4 → −26.6 % through
  `alt2`, −26.6 → −18.8 % through `alt3`** — the factor kept across the
  1½ hours between, as the code reads (no reset without the memory's
  whole clearing); the pulls high in both (b7 186, `HHHHH` and
  `bHHHH`), the pulls' torque over b7's 1.09 and 0.98 — **and the
  load field at its top code in all fourteen** (A010.1, 17/12: 11 of
  12 and 15 of 16 paired full-throttle samples by `altfactor.py`; 68
  and 59 of 014's own samples at 2,500–5,300 rpm at 99.5 %; the
  auditor's count pull by pull, 31 of 32 and 42 of 45 direct, eight
  pulls with no paired sample): **high b7 and the cap's top code
  together — the cap's edge, as `alt1`**; how much air stood above
  the cap those fields cannot say. **Held out of
  the throttle model's fit and read against the recipe's own curve
  before the write** (`altfactor.py --check`, nothing fitted; run on
  the laptop at 23:34 and **reproduced in the cloud to the digit**):
  **`alt2` fits** — 10 cells 0.96–1.02 from 2,000 to 3,040 rpm at
  10–35°, the factor in the window at 25–35° 0.966 (93 samples);
  **`alt3` fits** — 11 cells 1.00–1.05, the window 0.987 (56); **the
  40° column covered by neither**. So the curve stands on two drives
  it never saw, from 10° to 35°; at 40° and wider it rests on the
  fit's own logs.
- **`image` read** (`85`, 17/12; the fitted model's first drive,
  `fuel134-adv8-swing6-throttle.bin`; 032 055 006 before and at the
  stop's end, 014 033 003 between). **006.4 −10.2 % before the start**
  (the reset's value, as predicted) **→ −1.6 % at the end of the warm
  stop** (predicted −6 to +3; the gauge's −10 to +5 met). **Rebuilt
  from the logs** (`altfactor.py --image` the new image): the load
  over the model inside the adaptation's window **0.94** (0.65 against
  the original model), 0.92–0.98 by band of throttle, 1.04 at 80–95°;
  the factor times the intake air's term at the idle 0.971–0.975.
  **Every pull high** (24 by the bus' count; b7 192, the air a stroke
  525 mg, the highest of 38 drives), the load field 79–84 % through
  them; **six full-throttle samples at 99.5 %**, each the first sample
  after the throttle reopened on an upshift (the one before at
  26–88°), none in a pull's steady part — the gauge asked for none,
  so it is said as it reads: the load passing the model for a sample
  as the manifold fills, not the cap holding a pull. **The factor
  standing still** — the gauge that needs 006.4 through a drive —
  has no drive of its own (dropped 17/12 evening for the next image);
  006 at the start and end of the sessions after that write reads
  it. 055's learnt air −1.14 g/s at the stop's end
  (predicted up by 0.5–0.9 from `alt3`'s −1.49: up 0.35), −0.88 at
  the end. The idle's load field 20.3 % where it read about 30: the
  scale (D follows the factor), not the charge — the air 2.90 g/s as
  `81`'s.
- **The pulls after the fit** (17/12, for *the owner's* report that
  `85`'s pulls felt less willing above about 5,000 rpm and his
  question whether the fit took fuel away under load; the bus and 003
  at full throttle, `60`, `65`, `66`, `79`–`85`; `ecu/README.md`,
  *Full throttle on the fitted model*). **Not less fuel: the most of
  any drive** (54.0 µl a stroke at 4,500–5,000 rpm in 3rd; `81`, on
  the cap, 49.6; the injection byte 195–201 against 161–162) and the
  richest front probe (0.865 V; `81` 0.68–0.74 with the loop closed).
  **What differs from the days on the cap is the spark: 21.8 / 22.5 /
  24.4° at 4,500 / 5,000 / 5,500 rpm against `81`'s 24.0 / 25.9 /
  29.6°** — the map read at the load the engine really has, where it
  is 3.5–5° later; `alt2` and `alt3`, at the cap's edge on the old
  model (the load field at its top code, b7 high; A010.1), read as
  `85`. **The torque the acceleration needs** puts `85` with
  `alt2` and `alt3` and the middle of the original's drives, 0–5 %
  under `81` above 5,000 rpm — inside what the method tells apart
  (36 l more fuel aboard than on `81`). So the low state's pulls ran
  on about 4° more advance than calibrated, near λ 1, and were at
  most a few per cent stronger for it at the top; whether the knock
  control allowed all of it is not known (020 never logged in that
  state). *Reasoned*: the fit took nothing away — it ended a state
  that happened to favour the top end. **17/12 evening** (*the
  owner*): a symptom — **S8 reopened** — and the spark there goes
  back 2.2–3° in the next image (the corner moved onto the pulls'
  load, 17/12 night), read on 020 (`plan.md`
  Part 2, *The spark at the top*). **Where the pulls stand on the
  map** (17/12 night, the audit's A011.2): `A6` 140 / 137 / 132 / 121
  at 4,500 / 5,000 / 5,500 / 6,000 rpm and over, by 003's air and by
  014.2 × the cap × the factor alike; 003.4 there is the main spark
  map at that speed and load less 22.0°, to 0.63° rms over 362
  samples — the second map the code can blend in carries no weight
  at full throttle (`ecu/README.md`, *Full throttle on the fitted
  model*).
- **Why the factor is low: the air against the plate's angle** (steady
  samples, 1,800–4,500 rpm, `A6` from 003's air over the model at 003's
  angle): **on 24/9 1.02 at 12–20°, 0.99 at 20–25°, 0.97 at 25–35° and
  1.01 at full throttle** (273, 128, 103 and 164 samples); **on every
  log since 3/10 0.82–0.88, 0.67–0.72 and 0.56–0.67** (0.73 once, 19
  samples), 0.79–0.94 at 35–50° and 0.97 at full throttle with the cap
  clear (4/10, 9/10). The model
  fitted the engine to 3 % on 24/9 and has been a third over it in the
  middle of the plate's travel since. **24/9's log is `19`, the
  morning's drive, still on the old air mass meter** (changed that
  afternoon; it over-read, by about a third at a hot idle, `refuted.md`
  C2) — so its 0.97–1.02 is that meter's air, not a clean reference
  (the audit's A008.4, accepted: until then this section took it for
  the new meter's). **The one log on the new meter and the original
  body is 25/9's** (`vcds-knock-020-026-003.csv`: 020, 026 and 003, no
  load field, no capture): every sample at 1,800–4,500 rpm, `A6` from
  003's air over the model, **0.90 at 12–20° (59 samples), 0.94 at
  20–25° (36), 0.93 at 25–35° (17, all inside the adaptation's
  window), 0.99 at full throttle (11)**; the quartiles at 20–35°
  0.92–0.94; its steady samples are too few to stand alone (4–9 by the
  rule). Whether the cap stood at its pulls is not known. Without the
  intake air's term, as the figures beside it. **So the step is still
  there, between 25/9 and 3/10 — 0.93–0.94 to 0.70–0.72 at 20–35° —
  on one thin log before it**; 24/9's figure stands about 4 points
  above 25/9's there, the old meter's over-reading or the day's, not
  told apart. **Between the two logs the
  throttle body was renewed** (2/10, Pierburg `7.03703.13.0` for the
  VDO original, which is kept; `vehicle-history.md`) — with the valve
  cover, the breather and the plenum gasket, none of which sets air
  against plate angle (*reasoned*). **Not a leak and not the meter**:
  either would put a third into 032's part-load cell, which reads +2
  to +9.4 %. *Not known*: whether the new body's bore or its
  potentiometer's curve differs from the original's; both ends agree
  after 098's adaptation, only the middle does not. Two logs stand
  before the change, one through the old meter and one of 53 samples
  (above); the step falls in the days of the October work and the
  body is its only part that sets air against angle — it is not
  isolated by a measurement.
- **003's air is the load after the cap** (*read in the code*, the
  audit's A008.4, 16/12 evening; `ecu/README.md`): 003.2 is reckoned
  from `CA90`, the load already cut off at the cap, times the engine
  speed. **So on the cap 003 shows the cap's air, not the engine's** —
  the low drives' 415–442 mg a stroke is the cap, and how much air
  the engine really took at those pulls is in no log (b7 follows the
  cut load too); `A6` "from 003's air" is the ECU's own load to the
  display's rounding, not a second measurement of it. The factor's
  rebuild holds on the cap for that reason. For the fit: no sample at
  or near the top code is a target (`plan.md` Part 2, *What is
  fitted*).
- **The idle against the factor** (`captures.csv`: the factor from each
  stop's `air`, `rpm` and `load014`, 0.60–0.86 on 38 captures;
  Spearman, the 17–20 captures from 12/10 to `66`): the grade +0.04 to
  +0.22, the time in swells −0.27 to +0.04, 3's deficit and weak
  strokes within ±0.21, 014's rate −0.20 to +0.06 — **nothing shown**;
  032's idle cell −0.39 to −0.42 (n 16–17, under what counts). The lead
  of 4.5 misfires a minute on the low drives against 1.4 (S3) does not
  hold on the factor itself.
- **What measures the factor — nothing does** (*the owner's question*,
  16/12: a sensor somewhere, the barometric pressure's?; *read in the
  code*, `ecu/README.md`, *The adaptation*): the code has a pressure
  sensor's path (`C010` copied into `C00C`) behind a switch (`0x6D80`)
  this calibration leaves at 0 — **the car has no barometric sensor,
  and the factor is reckoned**: the meter's load against the throttle
  model, a map on the engine speed and **the throttle's angle from the
  potentiometer in the throttle body**, times the intake air's term.
  Three sensors feed it. **The meter** (G70): a third low at 20–35°
  would stand in 032's part-load cell, which reads +2 to +9.4 %, and it
  reads the model's air to 3 % at full throttle. **The intake air's
  sensor** (G42): it reads the outside air (`refuted.md` C35), and its
  whole term spans 0.95–1.08. **The throttle's potentiometer — new with
  the body of 2/10**: an angle read 3–5° larger than the plate's in the
  middle of its travel would give the 0.6–0.7 (*reasoned*, a plain
  plate's geometry: the air through a part-open plate goes with its
  open area, which at 30° is a third less about 5° lower); so would a
  bore or a plate of another shape. Either is the body, and the logs
  cannot tell the two apart (`roi-plan.md`, step 4, does). Read as a
  pressure, 0.60–0.65 would be an altitude of about 3,500–4,200 m
  (*general*, the standard atmosphere), where about 300 m is true.
- **What the factor reaches — every reader traced 16/12**
  (`ecu/README.md`, *Who else reads it*; *read in the code* unless
  marked otherwise):
  - **The warm idle, one path: the idle air.** The pre-control × a
    curve on the factor (0.89 at 0.70 or below), then pre-control,
    adaptation (055.3) and regulator (055.2) together × the air's
    density term, 128 / factor — 1.45 at 0.70 or below, 1.12 at the
    reset value. So with the factor at 0.60–0.70 **the pre-control
    stands at 1.29 times and the governor's air works at 1.45 times
    what a factor of 1 gives** — 1.2 and 1.3 times what the first
    minutes after a reset give. The regulator takes the level back
    within seconds; what stays is the gain, and a pre-control that
    over-serves every step (*reasoned*; H8).
  - **Measured beside it** (every log with 055): the learnt air −1.0
    to −1.5 g/s on an idle of 3.1–3.3 g/s since October (`loop1`:
    −1.51 with the regulator at −0.11, the factor 0.65), −0.73 on 11/9,
    before the body; in 22 settled windows of logs with 003, 014 and
    055 together the regulator and the adaptation sum to −1.03 to −1.34
    g/s over a factor × air term of 0.74–0.88 — a slope the predicted
    way, about a third of the predicted size: **neither shown nor
    excluded**.
  - **Not reached**: the idle's spark; the warm idle's fuel (the load
    there is the meter's, far under the cap); the lambda controller's
    maps; and **014** — no reader of the factor, nor of what the
    readers store, writes its counter or its state.
  - **The start and the cold phase**: the cranking fuel × 0.89 at 0.70
    or below (0.96 at the reset value); the phase after a start with
    the coolant between about 10 and 40 °C (the idle 100 rpm up, its
    own spark and mixture terms) **is ended when the factor is under
    0.70** — so the same cold start runs with it or without it by where
    the last drive left the factor.
  - **Four diagnoses stand still under 0.72–0.74**, each only at a
    standing closed-throttle idle: the tank ventilation's check, by its
    shape (it steps an output and watches the lambda controller and
    the idle air move); the idle speed's own check; one that takes hold
    of the lambda controller; one not read. With the factor at
    0.60–0.72 most warm stops since October ran without them.
    **Whether a stop differs with them**: the captures split at 0.72
    read 014 at 8.4 a minute under it (13 captures) against 1.9 over
    (23) — **gone without the image-change days of 12–15/12** (5.8
    against 4.2, 8 and 15 captures, z 0.6); the grade, 3's weak
    strokes and the dips the same — *not shown*.
  - **The model's load in the meter's place** (`D0CC` bit 1): only on
    a meter fault or a collapsing reading at a wide throttle — not at
    an idle, not at a light pedal.
  **So a factor of 0.65 where about 0.96 belongs reaches the idle
  through the governor's air alone**; 032's idle cell has no path from
  it but that air (the −0.4 above is not explained by the code).

**Not one night: the meter's two states** (3/12 and 9/12, *the owner's
questions*: "the ECU sometimes shows a lower b7 — does it go with a
worse idle?", and whether the lower reading must be the wrong one;
*measured*, ad-hoc scans of every capture with pulls, kept as figures
in `captures.csv`'s `wot_mg` and `pull_ratio`, and since 9/12 the state
itself, `wot_b7`, for every capture; not made a symptom, *the
owner's decision*, 3/12). **b7 at full throttle falls in two groups**:
on the remap (to 3/11) all nine drives high, b7 185–194 at 4,500 rpm;
on the original map six high (183–194: `42`, `46`, `51`, `58`, `61`,
`62`), **eight low (153–172: `43`, `49`, `55`, `56`, `60`, `63`, `64`,
`65`)**, two between (`53`, `54`), and **`66` both** (below). On the low drives b6 and the fuel a
stroke off the counter fall with it (about a tenth), 003 reads 13–17 %
less air at full throttle and about 4 % less at idle (3.05–3.10 g/s
against 3.14–3.38) — **an error at full throttle, part throttle
reading alike** (*Only with the throttle open*, 10/12; *until then
this said "an error that grows with the flow"*; the idle's few per
cent did not follow the state within `66`) — while
**the acceleration does not weaken** (*the owner*: "the car pulls
exactly the same"). **The garage's three** (`63`–`65`, 8/12) are all
low; on `63` it set in during the drive (b7 183–191 on the first seven
pulls, 151–167 from the thirteenth), `65` the lowest of 28 drives (b7
157, 418 mg); what the garage did near the meter is not recorded, and
the owner guesses nothing (9/12) — five low drives came before it.
**Step 2's drive went the other way within itself** (`66`, 10/12, on
adaptations just reset; *the owner*, 10/12: "the last pulls before the
end showed 80+"; *measured*, pull by pull): **the first nine pulls low**
(03:05:44–03:11:11, b7 149–160 at 4,500 rpm, 003 at most 68–73 g/s,
397–425 mg a stroke), **every pull from the tenth high** (03:15:35 on,
b7 181–186, 76–88 g/s, 442–488 mg; the last five at 04:05–04:06, after
the stops, too). **Pull by pull over every drive** (`wot_pulls`, filled
in for every capture 10/12; a pull read with two seconds in 3rd or 4th
at 3,500–5,300 rpm): the remap's nine high in every pull but one
between (`28`); on the original map **six of the seventeen read both
states within the drive** — `43` LLbH, `49` LLLLLLLLHL, `53` LHHH, `54`
HHbbLLbbHH, `63` HHbbbLLLLLLLL, `66` LLLLLLLLHHHHH — the rest in one state,
a pull between now and then (`60` LLLLLLL, `65` LLLLLLLLLLLL, `55`
LLLLLbL, `61` HHH, `62` HHHH). It changed within four minutes of ordinary driving
at 85–100 km/h and 2,200–3,800 rpm, no stop, G42 the same 7.5–9 °C,
004 the same 13.72 V. The drive's median (b7 157, 426 mg) read it low
because the first pulls were long (10–24 s) and the late ones short
(3–8 s); `changecheck.py check` now prints the state pull by pull
(`wot_pulls`). **The idle did not follow** (*measured*, one drive): the
stops after the change read 3.07 g/s on 003 (3.06 the long one, 2.92
the second), the low state's idle figure, with the fuel a stroke as
always (1.10 l/h) — on adaptations learning from zero, the throttle
open 2.68° against 2.34–2.54 since 26/11 (055's learnt air at −0.80);
watched, not read.
**The drive home the same afternoon** (VCDS 014 003 020 only, no
capture; 003 at full throttle, pull by pull, against `step2`'s pulls
whose state the bus named — low 397–425 mg a stroke at 3,000–4,500 rpm
and 68–74 g/s at 5,200–5,800, high 442–488 and 84–88): **all thirteen
pulls high**, 463–502 mg and 83–90 g/s, from the first at 16:20 to the
last at 17:02 — the state `66` ended in, still there twelve hours and
four drives later. **Its 13-minute warm stop again read the low
state's idle figures**: 3.06 g/s and 3.6° of advance — and 014 counted
as on the low drives (S3, *Against the air mass meter's state*).

**Not the warm-up, and not a step met once in the drive** (10/12, *the
owner's question*: are the first pulls always low, soon after the
warm-up or before something in the drive has happened, and right after
it — a quirk of the ECU's software?; *measured*, every pull of the
nineteen drives on the original map with a pull read, against its
minutes since the engine's start or restart and its oil): **the first
pull read was high on nine drives and low on ten** — high at 11–17
minutes with the oil at 85–103 °C on `42`, `46`, `58` and `62`, low at
9–18 minutes with the oil at 83–92 °C on `43`, `49`, `53`, `55`, `56`,
`60`, `65` and `66` — and **low late as well**: `44` at 35 minutes,
`63` from 31 to 40, `56` thirteen minutes after its restart. High
pulls: 4 of 14 under 12 minutes, 8 of 14 at 12–15, 8 of 34 at 15–20,
8 of 29 at 20–25, 8 of 16 at 25–35, 5 of 12 later; within the drives
b7 against the minutes ρ +0.11 and against the oil +0.20 (116 pulls) —
a lean towards high later, carried by `43`, `53` and `66`, not a rule.
**It turns both ways with no key-off between**: low to high on `43`
(13 → 19 minutes), `49` (13 → 16), `53` (9 → 14) and `66` (24 → 28);
high to low on `63` (29 → 31, through three pulls between), `54` (21 →
25) and `49` (16 → 20, back again). A condition the ECU meets once in a
drive and then reads right by would not undo itself before the next
key-off (*reasoned*). Pulls seconds apart read alike; a change shows
across one to four and a half minutes without a pull, or slides over
three (`63`).

**Nothing on the bus or in VCDS switches with it** (10/12, *the
owner's question*: does the switch within a drive go with anything?;
*measured*, the six drives that switched — `43`, `49`, `53`, `54`,
`63`, `66` — from their raw captures, every byte and bit of the
fourteen identifiers on the bus while driving, and every VCDS field
logged on them, 001, 003, 004, 014, 020 and 033, at each pull and over
the minute before it, against the pull's b7 within the drive, Spearman):
on the bus **only what the ECU reckons from the air follows it in all
six** — 0x280 b1, b4 and b7, its torque figures (ρ +0.79 to +1.00), and
0x288 b6, the injection time (+0.81 to +1.00); **nothing else does in
all six** — no flag, no status, no temperature, no other unit's byte;
0x488 (the altitude factor, 0x8D), 0x5D0 and 0x5D8 do not move at all,
and over the minute before the pulls nothing follows it consistently.
In VCDS likewise only what follows from the reading: 003's air and
advance and the lambda loop at full throttle (*What the maxima follow*,
the ECU's own lambda loop, below); 020's retard, 014's misfire
recognition and 001's status bits do not go with it. `66` alone logged
004 across a switch: G42 1.5 K warmer and the supply 0.07 V lower after
it, both drifting with the drive rather than stepping, and on 2/12 at
−5 °C `60` read low and `61`–`62` high, so no temperature divides them.
**Within a drive as between drives, nothing measured switches with it
but the reading's own consequences.**

**What the maxima follow, and which reading is right** (9/12, *the
owner's question*; *measured*, every full-throttle second of the 27
captures with pulls, 3rd and 4th at 3,500–5,300 rpm, b7 brought to
4,500 rpm at 2.5 bits a 1,000 rpm, the torque the acceleration needs as
`drivescan.py --pulls` reckons it, the fuel a stroke off 0x480, the
hour's weather at Ruzyně from Open-Meteo's archive):

- **Two states, not a drift**, as above. The map's five tables cannot
  move the meter's reading (`refuted.md` C33: no MAF curve among them),
  so the date is read as the season or anything since November, not
  the map (*reasoned*).
- **Nothing measured goes with it**: not the outside temperature
  (−5.0 to +9.2 °C at the hour), the pressure (956–989 hPa), the air's
  density (1.18–1.29 kg/m³) or its humidity (68–97 %); not the hour,
  the oil at the pulls (86–107 °C), the minutes since the start (pull
  by pull as well, 10/12, *Not the warm-up* above), the
  tank or 032; **nor the ECU's altitude factor on the bus** (0x488 b3,
  read in the raw captures, 9/12, the sixth research: 0x8D throughout
  `60` low, `61` high and `65` low); **nor a reset of the adaptations**
  (9/12, *the owner's question*: the battery off, the ECU unplugged, a
  fault clear or the reflash; *measured* against `idle-log.md`): after
  a reset the next drives with pulls read high (`42` after the reflash,
  `58` after 8ah's clear, `63`'s first seven pulls after the garage's),
  between (`54` after 8z's battery, 8aa after the ECU's hour) and low
  (`49` after 12/11's clear), and **it switches both ways with no reset
  between** — `42` → `43` the same day, `58` → `60` → `61`–`62` over 8ae
  (nothing cleared), `63` within the drive; all nine drives on the
  remap, resets among them, high. **It switches within a day** in
  the same weather — 3/11 `42` high, `43` low; 12/11 `49` low, `50`
  high; 1/12 `56` low, `58` high; **2/12 at −5 °C and 989 hPa `60` low
  at 03:30, `61` and `62` high at 09:00–10:00** — **and drifts within a
  drive over minutes, either way**: `63` 188 → 153 in six minutes, `60`
  150 → 172 and `43` 165 → 184 in five to seven.
- **The engine's torque does not follow it.** Within drives the torque
  the acceleration needs moves 0.33 Nm per bit of b7 where b7 claims
  1.06 (r 0.14, 716 seconds); between drives −0.3 (r −0.32, 25
  drives); on the original map the low drives need 5 % more than the
  high ones, not 13 % less. **`60` against `61`–`62`**, hours apart in
  the same air: 161 Nm against 174 and 158, at b7 153 against 194 and
  193.
- **The fuel follows it about half-way**: on the original map the low
  drives 49.3 µl a stroke against 53.8 (−8 %) at b7 −13 %. The counter
  agrees with the pump to 0.6 % over a tank (`docs/firmware/
  fuel-check.md`), and it shows **the remap's leaner top**: the
  original map's high drives 7 % more fuel than the remap's at the
  same b7, where C33 has the remap taking 3–7 % away — so the method
  reads a few per cent.
- **By the ECU's own figures the low reading is impossible at the
  outside air's density.** 003's air against the counter's fuel (0.745
  kg/l, stoichiometric 14.6): λ 0.83–0.97 and a filling of 81–88 % of
  the cylinder's outside air on the high drives — what a two-valve
  engine at full load does — but **λ 0.73–0.87 and 64–73 %** on the low
  ones, a fifth of the engine's breath gone that the acceleration does
  not show. *(Reasoned, 9/12: unless the air at the meter was that much
  warmer — The intake's temperature, below.)*
- **The ECU's own lambda loop says the same** (10/12, *the owner's
  question*: does anything in VCDS change with the switch?; *measured*,
  001's correction on `53` and `63` and 033's on `49`, every
  full-throttle sample of every pull): **in the low state the loop stays
  closed at full throttle** — the correction changing from sample to
  sample at +6 to +22 % (`63`'s eight low pulls a median of +10.9, `53`'s
  +6.3, `49`'s two deepest, b7 155–157, +2 to +15) with the probe
  switching (0.08–0.78 V) — **where every high pull reads 0.0 throughout
  and the probe stands at 0.79–0.82 V**: the map's enrichment, the loop
  open (it opens at about b7 180, S1's *The lambda control does not set
  it*; `49`'s low pulls at b7 163–170 mostly 0 and rich, so the line
  lies near 160–170 in b7). A loop adding 6–22 % is the ECU's own probe
  finding more air than the meter read, the torque's answer from inside
  the ECU; and it is why the fuel follows only half-way: the low state
  runs about λ 1 under the loop where the high one enriches (*reasoned*).
  It cannot tell the meter from the ECU's handling of its signal — the
  probe sees the mixture either way.
- **Not the pedal: the loop opens on load** (10/12, *the owner's
  question*: is the low state only the foot short of the floor, the
  loop running because the ECU does not see full throttle?; *measured*,
  0x280 b5 at every pull of the seventeen drives on the original map,
  003's plate on `53`, `63`, `66`, and the loop against b7 and b5 on
  `49`, `53`, `54`, `63`). **The throttle is on its stop in both
  states**: b5 a median of 218 (the stop, `docs/firmware`'s pedal
  calibration) at the low pulls and at the high; of 71 low pulls 42
  hold 218 for nine-tenths of their seconds or more, of 43 high pulls
  16 — the low pulls the deeper if anything — and `65`'s ten low pulls,
  `56`'s seven and `66`'s five sit on 218 throughout at b7 151–172;
  003's plate 88.3–89.8° low, 87.7–89.8° high. **The loop's opening
  follows b7 with the throttle on its stop**: open (0.0) in 8–19 % of
  the full-throttle samples below b7 160, 50 % at 160–170, 65 % at
  170–175, 90 % at 175–180 and all but one of 150 above 180, the line
  lower at the highest speeds (5,500–6,500 rpm: 37 of 103 open below
  b7 170). The throttle is a condition as well: at b7 180 or more with
  b5 150–180 the loop stayed closed in 28 of 36 samples, with b5 180 or
  more open in 231 of 238 (`53`, `54`). So the ECU sees the pedal
  floored in both states and **withholds the enrichment because the
  load it computes from the meter stays under its line** — the loop is
  the meter's reading's consequence, not the foot's (*reasoned*).
- **Only with the throttle open** (10/12 evening, *the owner's
  question*: could it be in the ECU after all — damp, the flash, a
  learning still settling?; *measured*, 003's air by engine speed and
  throttle angle: `60` (low) against `61` and `62` (high), one day,
  2/12, with `65` (low, 8/12); and within `43`, `53`, `54`, `63` and
  `66` the samples between two pulls of the same state). **Up to about
  35° of throttle the two states read the same air**: the low drives
  against the high 0.98–1.08 in every cell of 3–35° at 2,000–4,000 rpm,
  hundreds of samples a cell; within the switching drives a median of
  1.04 over sixteen cells, ±10–15 % from cell to cell. **The deficit
  appears only where the throttle stops throttling**: 0.84 at 35–50°
  and 3,000–4,000 rpm, 0.84–0.88 at 70–95° and 4,000–5,000; at full
  throttle 0.83–0.91 in every 500 rpm from 2,500 to 6,500 — 356–429 mg
  a stroke against 409–509, the same shape over speed, the g/s still
  rising with speed in both states (37 to 74 g/s low, 41 to 85 high),
  so no ceiling on the signal. **At one reading it is there or not by
  the throttle**: about 35 g/s reads alike in both states at 35–50° and
  2,000–3,000 rpm, and 9 % low at full throttle at 2,500–3,000. **And
  the low state is the smoother**: frame to frame at full throttle, b7
  scatters 0.12 % about its half-second median on the original map's
  low pulls against 0.41 % on its high (0.53 % on the remap's), b4 and
  the injection time alike, b1 less so (0.41 against 0.51), and the
  same within the drives that switched (0.11 against 0.40); a low pull
  holds two to six values of b7 from end to end. Its tip-in is no
  slower: b7 reaches nine-tenths of its rise in 0.53 s low, 0.38 s
  high, not significant (Mann–Whitney p 0.19), with no overshoot in
  either.
- **The ECU's advance follows its reading** (003): at full throttle
  **20.3–21.8° at 3,000–3,800 rpm on the five low drives with 003,
  18.8–19.5 on the fourteen high ones** (20.3–24.0 against 18.8–20.3 at
  3,800–4,500); `53` and `54`, between in b7, 18.0, with the most
  retard in 020 (S4). A lower load read, more advance taken from the
  map (*reasoned*).

**So the lower figure is the wrong one** (*measured* as above; the
rated 170 Nm and 85 kW set b7's scale at 185–191 on `19`, and the road
confirmed it at 0.95, `docs/firmware/frames.md`, *The scale*): the
engine takes the same air in both states, and the reading of it is
13–17 % low at full throttle in the low one. **What it costs**: the
fuel follows half-way, so full throttle in the low state runs about
8 % leaner — λ about 0.95 instead of 0.87 at the high drives' air, as
lean as the remap ran its top for eight years (*reasoned* from the
above); no loss of pull, as the owner feels; above 5,300 rpm the low
drives' 020 retarded more, the weather mixed in (S4, *Against the
meter's two states*). **What switches it: the altitude factor, moving the cap** (16/12, *The
low state is the load's cap*, above; *until then this said it was not
known*). Not the
meter's earth as this hypothesis has it: a drop on contact 3 in the
heater's current lifts the signal, so it would read *high*, more at
more flow (8ae's prediction, above). **A reading low only with the
throttle open, and right at part throttle at the same reading**
(*Only with the throttle open*, above), in two states with drifts
between, **is not the meter's supply, reference or the signal's
path**: a fault on the voltage reads alike at one voltage whatever
the throttle (*reasoned*; Bosch's curves had already left them short
of the pattern, *What the literature says*, below). It fits what
changes with the throttle wide open — the air the sensor sees, a
pull's pulsation reaching it unthrottled, read low by a film a
deposit or water has slowed — or the ECU's handling of full throttle
(*The ECU's own software?*, below; *reasoned*, none measured; *until
9/12 this named the supply, the reference, the film and the signal's
path alike; until 10/12 evening it read "low by more per cent at
more flow"*); a meter that drifts out
of calibration towards lean, rather than failing outright, is the VW
four-cylinder's known pattern, healthy ones reading about 90–110 g/s
at full throttle (MOTOR magazine, *Foreign Service*, 11/2007, *general*).
**Unmetered air between the meter and the throttle** reads the same way
(9/12, *the owner's question* "how do we explain it now?"; *reasoned*,
with two checks on `captures.csv`): the engine gets its air, the meter
sees only part of it. A fixed gap there takes about the same share at
idle as at a pull, both flows being turbulent, so it would have to
open under load — the engine rolling on its mounts at full torque, a
gap of a few cm² at a pull (the duct's depression there not measured
here) — and **at idle a leak makes the throttle close a little to hold
the speed**: on the low drives it is 2.34–2.54° (`43`'s 1.93 apart,
the day of the reflash), on the high 2.44–2.63° — the direction,
not apart. **The idle's air from the fuel** (1.09 l/h at λ 1 in both
states, 0.745 kg/l, 14.6): about 3.29 g/s — the high drives read it
(3.16–3.38), the low ones 6–7 % under (3.05–3.10), the same "reading
low, not the air" as at a pull — though `66` read 3.07 after its pulls
had turned high, and part throttle reads alike in both states, the
reading low only with the throttle open (*Only with the throttle
open*, above), which a gap opening at full torque would also give —
a little against it, the 35–50° cells at 2,000–3,000 rpm, near full
load, read alike (few samples; `refuted.md` C36, *What would revive
it*). The meter's joint to its hose smoked
once (9/10, cold, its clamp changed then); **a look at that hose and its
clamps, and whether the garage moved them at Step 1, costs nothing.**
**Not the plus's level, and not 8ae** (*the owner's questions*, 9/12):
the low state came with the old alternator (12.72 V with the loads)
and stays with the new one (13.56 V, 8/12); H22's gap at the ECU (004
0.3–0.6 V under the battery or the injectors' feed with every load on)
read alike on 27/11, 5/12, 7/12 and 8/12, while the state switches
from one drive to the next; no log has read a voltage during a pull of
known state (15/11's with 014 and 004, `52`, its state not known, held
13.37–13.51 V over twelve seconds at full load at 2,300–3,000 rpm). A
contact on the meter's supply that gives way only at a pull's current
would fit, as would the others (*reasoned*) — though **Bosch's HFM 5
sheet gives a supply range of 8–17 V at under 0.1 A** (*What the
literature says*, below; *until 9/12 this was general knowledge, no
datasheet here*), so tenths of a volt would not move it: such a
contact would have to lose whole volts, which would rather show as
dropouts. The renewed plug (8ae, 2/12) neither made nor cured it:
low on 3/11, 12/11, 26/11 and 1/12 before it, both states after it.
**Step 4 as written** (dropped 16/12; `git show
d177ba4:docs/engine-health/plan.md`) read the earth's drop and the pins at rest and
at 3,000 rpm in neutral, about a tenth of a pull's flow, so a supply
that sags only at a large flow would have passed it unseen (*reasoned*); kept
as it was (*the owner*, 9/12). **A meter on a lead into the cabin during
a drive is not done** (*the owner*, 9/12).

**The intake's temperature — read on `step2`, 10/12: the outside air's**
(the sixth research, 9/12, until then never read against the two
states). Everything above held the *outside* air; G42, the
intake air's temperature, sits in the meter itself (contact 1, 8ah)
and is 004's fourth field, and no log of a pull in a known state has
it. **What the logs show** (*measured*): on 15/11 (`52`, a day of
0.5 °C, its state not known) 12–31.5 °C at the meter over the drive and
**19.5–21 °C through its one full-load pull**; on 8/12 (`63`, low) 51 °C
at the idle after the 25-minute stop. **Why it matters** (*reasoned*):
air 40–50 K warmer is 13–17 % thinner, so an intake that draws
warm air in some drives would lower the real air at full throttle by
the low state's amount — the meter then right, the filling against the
outside air "impossible" only because the air was not the outside
air's, and the acceleration figure what is wrong; it would not explain
the idle's 4 %, where the engine needs the same mass of air whatever
its temperature. **No warm-air intake on this car** (*the owner*,
9/12, off the car): **the air box draws outside air from the front of
the car, by the driver's headlight**, and nothing leads to it from the
exhaust manifold. *This said until then that VW lists a warm air trap
on the exhaust manifold, `06A 253 041 AD`, for the AQY*: VW Classic
Parts files it under the exhaust manifolds and its New Beetle rows
group the 2.0 with the 1.6 (AQY among them), but its own engine-code
line names only 1.6 engines (AWH, AYD, BFS, APF, AVU, AUR, BCD) — the
1.6's preheating, not this engine's. **So the warm intake is unlikely**;
what is left is the air box and the meter warming in the bay at a stop
(51 °C on `63`), which a pull at speed flushes in seconds (*reasoned*).
**Read on `step2`'s pulls** (10/12, `66`, VCDS 014 003 004; *measured*):
on a drive whose meter read low for its first nine pulls and high from
its tenth (*Not one night*, above), **G42 7.5–10.5 °C through every
full-throttle pull of the first half** (03:05–03:18, to 5,500–6,300
rpm) — the outside air of a December night: **7.5–9 °C at the low
pulls, 9–10.5 °C at the high ones** — and 16.5–25.5 °C at the pulls
after the standing idles (04:05–04:06, high), the bay not yet flushed;
at the standing idle it climbed from 11 to 45 °C over 26 minutes, as on
`63`. **So the low state is not warm air drawn in**: the meter read low
on air as cold as the outside's, and both states came on the same air
within one drive (`refuted.md` C35). What is left is the meter's own
reading (*What the literature says*, below).

**Not the ECU's earth either** (9/12, *the owner's question*;
*reasoned*): contact 3 runs to the ECU's pin 12 (0.2 Ω, measured at 8y,
15/11), so the meter takes its earth from the ECU and the ECU reads the
signal against that same earth; a poor ECU earth (Step 2's brown rings)
lifts the meter and the ECU's reference together, and it cancels in the
reading. It would show instead in 004, which the ECU reads against its
own earth (H22), and the more at a pull's current — so 004 logged at a
pull sees the ECU's earth and the supply as a whole, not the meter's
own +12 V or its contacts; **`step2` logged it** (10/12, `66`, a low
drive): 13.37–13.86 V at the pulls against 13.79 at part load, a few
tenths, so neither the supply nor the ECU's earth sags at a pull's
current (H22). **A fixed loss in the
signal's volts does not read low by more per cent at more flow**
(9/12, Bosch's curves, *What the literature says*, below): the curve
is flatter at the top, so one loss in volts is a larger error at full
throttle in g/s but a smaller one in per cent — two to three times
smaller than at idle. *Until 9/12 this said that a fixed loss — a leak
to earth inside the plug, the film — is a small error at idle and a
larger one at full throttle, which holds in g/s only.*

**A wet loom, and the old meter's high reading — one cause?** (10/12,
*the owner's question*: the old meter read high and the new one reads
in two states — could both be one cause in the meter's wiring, the
loom by the ECU having stood in water for a long time (not its
connector, *owner*, 10/12; *Water in the ECU's bay*, H22) and the small
connector's earth wire black inside at Step 2?; *reasoned*, with what
the data hold):
- **Which way a corroded wire moves the reading depends on where it
  is** (*reasoned*, Ohm's law; no source says it for this meter —
  Bosch's sheet gives only the pins' roles and the meter's current,
  under 0.1 A, *What the literature says*): resistance in **the meter's
  earth** (contact 3) lifts the meter against the ECU's reference by
  that current times it, so it reads **high** — the claim of 8ae's
  prediction and Step 4, above; in **the ECU's own earth** (Step 2's
  brown wires) it lifts the meter and the ECU's reference together and
  cancels (*Not the ECU's earth either*), showing in 004 instead; in
  **the signal wire** (contact 5) it does nothing unless the ECU's
  input draws a current (whether M5.9.2's does, not known), and then
  reads low by a fixed share — short of the pattern, as above. **A
  leak between two wires** through a wet loom's insulation, which is
  not a resistance along a wire, pulls the signal towards the other
  wire's voltage: towards earth low, towards the 5 V reference or
  +12 V high, and towards a wire at a middle voltage — G42's, contact
  1, with its pull-up in the ECU (4.6 V with the plug off, 15/11; not
  read running) — high below it and low above it, so most at a pull's
  4–5 V. That is the one electrical form found here that reads low by
  more per cent at more flow; against it, the low state reads about
  4 % low at idle too, where such a leak would read high unless G42's
  wire sits lower than the idle's 1.3–1.7 V.
- **What was measured**: contacts 3, 4 and 5 end to end at 8y (16/11),
  0.2–0.5 Ω with the leads alone 0.2–0.5 Ω, inside VW's 1.5 Ω — a wire
  corroded along its length would have read there, and none did.
  Contacts 1 and 2 were not measured, nor any wire against another or
  against the body: **a leak is not measured**.
- **Against one cause for both**: the old meter's high reading at idle
  and part load (032 −16.4 / −13.3 %, *What was seen at 24/9*, above) went
  with the meter and its plug half on 24/9 while the loom stayed — so
  not the loom; the old plug's loose terminals (8ae) on the earth
  contact fit it, an earth reading high (*reasoned*). **The low state
  came only on the original map**: none of the nine drives on the remap
  from 24/9 to 3/11, on the same loom through a wet October, eight of
  sixteen since; a loom would have had to start on the day of the
  reflash (*The ECU's own software?*, below). It outlived the new plug (8ae)
  and Step 2's rings (`66`'s first nine pulls).
- **What the data can say** (*measured*, `66`'s 004 aligned on the
  bus): a leak towards G42's wire would pull G42 colder at the pulls,
  in the low state only; **G42 dipped 0–1.5 K at the pulls in both
  states alike**, in its 1.5-K steps — too coarse to see a small leak.
  G42 alone neither shows one nor rules it out.
- **Against every form on the wire, since 10/12 evening** — settled,
  `refuted.md` **C36**, with the owner's agreement (*reasoned*
  on *Only with the throttle open*, above, *measured*): a leak between
  two wires, a corroded contact or a damp board in the ECU acts on the
  signal's voltage, and so reads alike at one voltage whatever the
  throttle — but part throttle reads the same in both states and full
  throttle low at the same reading. The leak towards G42's wire, the
  one form above that read lower per cent at more flow, falls with the
  rest; and a fault on the voltage passes the flow's own scatter
  through, where the low state is three times the smoother. **The wet
  loom stays H22's** (*Water in the ECU's bay*), not the two states'.
- **What would show it**: with the ECU's and the meter's plugs both
  off, each of the meter's five wires against each of the others and
  against the body, on the multimeter's highest Ω range — open is
  sound, kΩ to MΩ is a leak; at the ECU's plug as on Step 2. *Proposed
  10/12; kept as a note here, not for the plan (the owner, 10/12).*
  Since the evening it would test H22's water, not the two states
  (above). The loom's long standing in water is a note to H22's *Water in the
  ECU's bay*, not a symptom (*the owner*, 10/12).

**What the literature says — the meter's research** (9/12, *the
owner's request*: the meter and its two states alone, any engine;
Ross-Tech, VW, Bosch; searched in English, German and Czech):

- **No hot-film meter reading in two states was found** — not on
  Ross-Tech's wiki (P0101, P0102) or forum, not in VW's or Hella's
  bulletins, not in the forums. What the trade knows is a meter that
  **slowly loses its reading, often with no fault code**: Ross-Tech's
  tech tip (2013), a meter "dying a slow death and under reporting air
  flow, but … not off enough to trigger a fault code"; Ross-Tech's wiki
  (P0102), VW diesels' G70 losing performance from dirt, "not a matter
  of defective"; Hella's bulletin of 10/9/2001 (VW TDI), a faulty meter
  that "does not cause the MIL lamp to illuminate every time", read
  under load only. A university study of Bosch's HFM 5 and 6 (F. Wolff,
  Rostock with IAV, 2012) has the curve change after about 80,000–
  100,000 km from oil, particles, humidity and deposits, and marked
  changes "very rare" — this meter is eleven weeks old.
- **The one temporary error documented is water.** Hella's bulletin of
  9/10/2007 for the **Golf IV TDI** (this car's platform): after a long
  drive in the rain the air filter saturates, "humidity can penetrate
  through to the measuring element", the reading goes wrong and the
  engine loses power (on a diesel, a reading low; *reasoned*), and
  "once the humidity has evaporated, the measuring element is
  completely functional again" — check the filter for humidity and a
  correct fit. Bosch's patents say the same of the meter: its output
  "can be corrupted briefly or permanently" by oil, water, particles or
  salt carried in (US 7,487,034, 2009), and oil mist settling in the
  bypass after shut-down drifts the signal (WO 2006/108734); neither
  gives the direction. **Not the rain, at least not alone** (*measured*,
  9/12, Open-Meteo's hourly archive at Ruzyně, each drive's hours and
  the 48 before): over 1 mm in the 24 hours before only on `49` and
  the garage's day (`63`–`65`) among the low, on `54` (between), on
  none of the high — but `55`, `56` and `60` read low with no rain in
  48 hours, and **the three days with both states (3/11, 1/12, 2/12)
  were dry**, `60` against `61`–`62` hours apart in the same frost; the
  humidity during the low drives a median of 87 % against 80 % on the
  high (p about 0.3).
- **Bosch's sheet for the HFM 5** (Bosch's sensor catalogue, English,
  about 2003, pp. 56–57, a copy at
  `w124performance.com/docs/Bosch/Bosch_HFM_MAF_sensors.pdf`;
  *manufacturer*): supply 8–17 V at under 0.1 A, output
  0–5 V; pins 1 the temperature sensor, 2 the supply, 3 the signal
  earth, 4 the 5 V reference, 5 the signal (as `plan.md` Step 4 had
  them, dropped 16/12); accuracy ≤ 3 % of the reading; the hybrid detects return flow
  in pulsation; and **"only part of the air-mass flow is registered by
  the sensor element"**, the total "determined by means of calibration"
  — anything that changes the air reaching the plug-in sensor changes
  the reading while the engine's air stays, this hypothesis's "reading
  low, not the air". 13–17 % is four to five times the tolerance. This
  meter (housing `0 280 218 002`, `vehicle-history.md`) is not among
  the sheet's five part numbers; their five curves share one shape.
- **What the curves leave** (*reasoned*, the five curves at the idle's
  11.8 kg/h and a pull's 324): the signal about 1.3–1.7 V at idle and
  3.8–4.8 V at a pull; one per cent of the air is 3–5 mV at idle and
  11–12 mV at a pull. The low state's 4–6 % at idle is about 20 mV,
  its 15 % at a pull 170–190 mV — **an error in volts growing much
  faster than the signal**. A fixed loss of 0.17–0.19 V would read the
  idle about 30 % low (beyond the tables on two curves); a loss in
  proportion to the signal (a leak to earth behind a poor contact, or
  a reference the output follows) 12 % or more. So **no plain loss on the signal's wire, the
  earth or the reference makes the pattern alone**, and the supply is
  out of it above 8 V. What does give an error in per cent that grows
  with flow is the meter's own measurement: **the air at the sensor**
  — its partial flow and the profile ahead of it (Wolff: no
  undisturbed profile forms at a car's meter, about ten diameters of
  straight pipe being needed; VW of America's tech tip TT 26-13-03,
  2013, for diesels: non-factory filters "can cause the MAF sensor to
  not read accurately", the system being calibrated with factory ones)
  — **a pull's pulsation and return flow** (none at a throttled idle),
  or **a layer on the film** (in series with the heat the air carries
  away, it matters more the more it carries; *general*). **Since 10/12
  evening the data say it the stronger way**: part throttle reads
  alike in both states and full throttle low at the same reading
  (*Only with the throttle open*, above), so the error is not a
  function of the signal at all, whatever the curve. **Pulsation reads
  low on a slow film**: a hot film's thermal inertia makes it read too
  little air in a pulsating flow, the averaged signal skewed below the
  true mean, which is why meters are corrected for it (US 5,668,313,
  "Method for correcting the output signal of an air mass meter";
  US 6,556,929; *general*); a layer or water on the film slows it
  (*reasoned*: more heat capacity between the heater and the air), and
  a slower element would also smooth the signal, as the low state's is
  (*Only with the throttle open*).
- **Ross-Tech's rule** (the tech tip; its forum, 2018): a healthy meter
  peaks at about 0.8 × the rated horsepower in g/s at full throttle in
  2nd or 3rd — **about 91 g/s for 85 kW** — and an under-reading meter
  shows in 032 as a positive part-load (multiplicative) cell with the
  idle cell in spec. The high drives peak at 89–94 g/s, but `60`, low,
  still touched 87.4: **the peak would not tell the states apart**; the
  stroke at 3,000–4,500 rpm does. The part-load cell is +3 to +9 in both
  states, inside VW's ±10 % (`vcds.md`; `lambda-adaptation.md`, *Off
  idle*), so neither does that.
- **Weighed** (*reasoned*): the meter's own flow fits the two states
  better than the electrical path this hypothesis was added for; no
  ranking change. The cheap places to look are where the air meets the
  sensor: **the meter's inlet screen and the plug-in sensor's opening,
  the air box's clean side just ahead of it — the crack sealed with
  putty on 12/10 — and the filter's fit**, beside the hose and clamps
  above; a look with the meter off the box costs nothing — **not
  planned** (*the owner*, 9/12: no real effect, the engine runs the
  same and only 014 reads differently). On 12/10 the
  screen was clean (`photos/airbox-2026-10-12-outlet-maf.jpg`), and the
  remap's drives after the putty and the new filter (`37`, `40`) and
  `42` read high, so neither started it at once.

**The ECU's own software?** (9/12, *the owner's question*: is it in the
ECU after all; *reasoned* from the figures above, nothing new measured):
- **For**: the low state only on the original map (none of nine drives
  on the remap, eight of sixteen since); **inside the ECU the low
  reading reaches the advance and b7 in full but the fuel only half at
  full throttle** (−8 % at b7 −13 %) **and not at all at idle** (the
  same 11.4 µl, the loop's mean and 032 alike, *The idle in the two
  states*) — a meter whose voltage reads low would cut the base fuel
  by its whole share, at full throttle in open loop with nothing to put
  it back (*general*: Motronic reckons the injection from the air a
  stroke); and a correction in software, a factor of rpm and load such
  as a pulsation correction, would give a per-cent error growing with
  flow, which no plain loss on the wire does (*What the literature
  says*; M5.9.2's functions are not known here). **Since 10/12
  evening**: the deficit only with the throttle open, part throttle
  alike (*Only with the throttle open*), is where an ECU's handling of
  full throttle would act; and the low state's smoothness is what a
  value modelled or filtered in software would show. **Bosch's own
  patent describes such a switch** (EP 0 485 418 B1, priority 1989;
  *general*, an M-Motronic-era patent): in the ranges where the hot
  film's signal is spoilt by return flow — a large throttle angle,
  above a full-load line, below about 3,000 rpm — the air is taken from
  a map of throttle angle and engine speed instead of the meter,
  multiplied by a height factor learnt where the meter is trusted and
  held from just before the switch.
- **Against**: both flashes carry the same code and identification, 205
  bytes in five tables of the high-load corner and no meter curve among
  them (`refuted.md` C33), so a function that switches would sit in
  both and the remap's tables would have to hide it; it drifts over
  minutes within a drive, as a physical change does (a learnt value
  could too), **and from high to low as readily as from low to high**,
  which no step met once in a drive does (10/12, *Not the warm-up*,
  above); no fault code and no reset goes with it (above). The patent's
  range ends at about 3,000 rpm and the low state runs to 6,500 at one
  share, 0.83–0.91 (*Only with the throttle open*); the altitude factor
  on the bus (0x488) holds through the switch (*Nothing on the bus or in VCDS switches with it*; 16/12: the byte on the bus is not the factor the ECU works with, `C00D`, which does move — *The low state is the load's cap*); and the
  low pulls' level wanders more than the high's (b7 at 4,500 rpm
  149–173, a spread of 8–22 within a drive, against 181–197 and 3–9),
  where a map of throttle and speed with a held factor would repeat
  itself pull to pull unless the factor moved (*reasoned*).
- **The owner's three forms** (10/12 evening, *the owner's question*;
  *reasoned* with what the data hold, the web searched):
  - **Damp in the ECU** (the bay has stood wet, H22's *Water in the
    ECU's bay*): a damp board leaks between tracks and pins, which
    acts on the signal's voltage like a wet loom — against it as
    *Against every form on the wire* (*A wet loom*, above). Water in
    these ECUs is known to make them misbehave in many ways (vwvortex,
    *Water inside ECU Case*; *general*); nothing in the data reads as
    the board.
  - **The original written back wrong on 3/11**: a wrong byte is fixed
    and cannot by itself turn the reading low and back within a drive
    and on the next; it would have to sit in a function that switches
    and then sits in both flashes (*Against*, above). The two files the
    tuner sent are what was written, not read back out of the ECU;
    **a read-back by the tuner compared with the original's SHA-256**
    (the owner's private artifact *Beetle AQY ECU flashes*) would close
    it. Not planned.
  - **A learning still settling, a thousand km or so**: 155,357 km at
    the reflash, 157,316 on `66`, about 1,960 km; **the low state came
    on the reflash's own day** (`42` home from the tuner high, `43` the
    same day low, then high),
    and both states turn up all through with no trend — of the
    eleven days with pulls since, high pulls on all but 26/11, low ones
    on all but 14/11 — and both ways within a drive (`63`, `66`). The learnt
    values this ECU shows, 032 and 055, cleared with an hour unplugged
    (24/11, 10/12, `idle-log.md`), and the state did not follow the
    clears (*nor a reset of the adaptations*, *What the maxima
    follow*). No adaptation of M5.9.2 that learns over a thousand km was
    found; those named (032, 055, the knock and misfire adaptations)
    learn in minutes to a drive (*general*; NefMoto's M5.9.2 threads:
    its documentation leaked and incomplete, close to M3.8.3). So
    not this.
  - **And the flash images cannot answer it**: they hold the code and
    the calibration, the same code in both (C33), and without a map
    definition a table cannot be named in them; what the remap's diff
    showed stands — no meter curve among the five tables.
- **What would decide it** *(decided another way 16/12: the states
  are the ECU's cap, *The low state is the load's cap*; Step 4, cited
  here, left the plan the same day, `git show
  d177ba4:docs/engine-health/plan.md`)*: **the meter's voltage beside 003 at a warm
  idle, standing, in each state** — Step 4's point 3 (the signal against
  003) done on two days, the state read off 003 itself (3.05–3.10 g/s
  low, 3.16–3.38 high) and the drive's pulls: the voltage about 20 mV
  lower with 003 is the meter, the same voltage with 003 lower is the
  ECU. Standing, so no lead into the cabin. Not planned (*the owner*,
  9/12: no real effect). **`66` (10/12) read the idle's 3.07 g/s after
  its pulls had turned high** (*The idle did not follow*, above), so the
  idle's 003 does not name the state and a standing reading cannot be
  told which one it caught (*reasoned*); **the signal logged through a
  drive's pulls beside 003** would — **only full throttle shows the
  state at all** (*Only with the throttle open*, 10/12 evening) — the
  LHT00SU1 on the signal pin as
  in Step 4's point 4, through a drive, the volts at full throttle at
  one engine speed against 003's g/s, pull by pull — stepping down with
  003 is the meter, holding while 003 falls is the ECU. Its step is
  78 mV (Step 4, Part 2); how many steps the two states lie apart at
  full throttle is not known here, this meter's curve not being in the
  repository. A lead into the cabin on a drive. *Proposed 10/12;
  declined by the owner the same day: the plug too cramped to drive
  with the probes on it.* Neither reading is planned, so this stays
  open.

**The idle in the two states** (9/12, *the owner's question*: is there
any link with the idle — 014, the common part, any property of 3's
swell? *measured*, `changecheck.py`'s figures of the sixteen drives on
the original map with five seconds or more of full throttle, against
b7 at full throttle: Spearman, with the seconds above 4,000 rpm before
the stop and the date held out; Mann–Whitney, the eight low against
the six high, medians given low against high):

- **Nothing on 3 or the common part.** The common part 2.89 against
  2.94 rpm rms; 3's level −12.0 against −11.3 %; its floor, its swells
  an hour, their depth, the first swell, the longest floor, its weak
  strokes — none apart (p 0.2–1.0); the time in swells 22 against 12 %
  and 3's deepest half minute 2 points deeper on the low drives, both
  within chance (p 0.2); the grade 54 against 64 (p 0.6).
- **014 apart**: its misfires a minute at the warm stop **4.5 against
  1.4** (p 0.013), **3's share of them 91 against 71 %** (p 0.011),
  holding with the high revs and the date held out (ρ −0.59, −0.56)
  and before the garage alone (4.0 against 1.4, p 0.05, five against
  six). Over all 24 drives, the remap's included, they do not follow
  (ρ −0.13): the remap's drives, all high, counted 4–12 a minute.
  014's load, 30.3 against 28.7 %, goes with the revs before the stop
  (ρ 0.52), not with the state once they are held out (−0.30).
- **4's level** +2.0 against −0.6 % (p 0.013); **the injection's slow
  swing** 1.05 against 0.86 % (p 0.03); the dips 6.3 against 3.6 a
  minute (p 0.06).
- **What the ECU reckons at idle follows; the fuel does not.** 003's
  air 3.05–3.10 g/s on all six low drives with 003 against 3.16–3.38
  on the five high, the advance 3.4–4.1° against 2.6–3.2 (p 0.004
  each); b7 and the injection byte low on all eight low drives (b7
  21.0–22.8) but on two of the high ones as well (`58`, `62` 21.8–21.9,
  the other four 24.6–27.4) — while **the fuel off the counter is the
  same, 11.4 µl a stroke** (1.09 l/h at 797 rpm in both; `43` alone
  10.4), and so are the loop's mean (001) and, before the garage's
  reset, 032's idle cell (−4.7 to −7.0 low, −3.9 to −8.6 high). The low reading does not reach the idle's mixture
  (*measured*); what reaches the idle is the load and torque the ECU
  reckons from it and the advance it takes — this hypothesis's road
  through the governor's model (*reasoned*).

**Weighed** (*reasoned*): 28 figures on sixteen drives would give one or
two such differences by chance; besides the air and the advance, which
the reading makes itself, two pass — 014 with 3's share, and 4's level
— so **014 is a lead, not a finding**. Two readings, not separable
here: the low state reaching the idle through the reckoned load and the
advance, or whatever makes the low drives making the misfires too —
they are the drives with the most full throttle (ρ −0.60 with its
seconds) and the most high revs before the stop (−0.64). **Checked
9/12** (the sixth research; S3): it holds with `42`'s zero on fresh
adaptations left out, and on the long stops alone every low drive
counted more than every high one. **Per weak stroke of 3's on the
bus, 014 counts twice as many on the low drives** (S3, *Against the air
mass meter's state*): half the difference is the detector's ruler, as
on 24/9, not the engine — but the remap's high drives counted like the
low ones. The ranking and the fit tables are not changed (*a lead; the
owner's to weigh*).

## Naming the cylinder

The bus carries no cylinder identification and 014 has no per-cylinder
counter. Two things name cylinders: the **injector cuts** (one connector off
at a warm idle), which mark their slot through a long run, and
the fault codes they leave; **and since 12/11 a third, with no cut: the
strongest slot is cylinder 2's** (*The count that does not slip*,
below; `tools/cylscan.py`). **The cuts, eight in all**: **10/10**
(`31`) 1, 4, 4, 1; **24/10** (`41`, cold) one on 4; **3/11 evening**
(`43`) one of 57 s on 4; **9/11** (`44`, `46`) one of 30 s on 4 at each
stop. No cut is asked for any more to name the cylinders (*the owner*,
12/11; `CLAUDE.md`) — **except on the fuel factor's images**, where
the strongest slot is not 2: one cut of 4 at the end of `fuel134`'s
warm stop (*the owner*, 15/12; `plan.md`). **Off idle** the names are carried through a
whole drive by one stroke count (*Off idle*, below; `tools/drivescan.py`).
**A fourth, since 17/12, with no cut and on any image: VCDS block 202**
(`vcds.md`, *202, 203, 204*; `tools/name202.py`) — the ECU's roughness
of each cylinder by name, set against the bus' strokes: on `85`'s one
minute of it the names of the cut of 4 (r −0.48, every other naming
above −0.21). **Since 17/12 night the strongest slot names nothing on
any capture from `76` on** (`cylscan.RULE_UNTIL`; the audit's A011.1):
with the cut withheld that rule read `85`'s first 25 minutes with 2's
−10.8 % on 3 and 1's +8.2 % on 4, the pairs' totals unmoved, so a run
there is named by a cut, by 202's stroke bound to it
(`cylscan.NAMED_202`, `name202.py --bind`: the whole log, its two
halves and the crank wheel's pair agreeing, no look at which cylinder
is strong) or not at all; `drivescan.py` carries either through the
whole engine run (on `85` 202's stroke alone names every one of the
drive's 267,658 strokes as the cut does). **The stored tables were
brought to it the same night** (`captures.csv`, `cylinders-share.csv`,
both figures; rows `76`–`85` read again): **`76`'s and `78`'s figures
by name are withdrawn** — they were the rule's, on images where it
does not hold (*The fuel series by pair*); `77` loses the two its
short stops had; **`80`'s and `85`'s no longer pool the stops the rule
named in other engine runs, a slot out** — `80` 1 +9.5 → +10.2, 3 −6.5
→ −7.0, 4 +4.3 → +5.8, 2 −7.2 → −8.9 %, its floor's level of 3 −3.9 →
+1.4; `85` 1 +9.0 → +9.5, 3 +0.5 → +0.9, 4 +2.2 → +1.9, 2 −11.7 →
−12.3 %, 3 less 2 at a light throttle −3.2 → −7.8 %; `79` within 0.1
point; the cold idle by cylinder (`cold_d3`, `cold_d4`) is blank on
`79`–`81`, where no cut names the cold run. A figure quoted from
those rows in a dated reading above stays as it was read; the rows
are what the next drive is set beside. **From the next captured drive
two minutes of 202 in the warm stop name the stop and the cut is not
asked for** (*the owner*, 17/12: no reaching into the engine for a
diagnosis); the first such drive is read by `name202.py`'s three
checks — not against what five cuts found on the image in the ECU,
which the next image is predicted to change — and a cut is asked for
only where 202 names nothing.

**The leads' order on the coil** (*owner-read off the car, 1/10/2026*):
**1, 4, 2, 3, clockwise from the top tower** — 1 and 4 side by side, 2 and 3
side by side, the two pairs the coil fires together in the firing order
1-3-4-2. Which tower the coil itself calls which cylinder is not read.
*Dropped by the condensation of 20/10 and put back 21/10, when the leads
were changed.*

### The count that does not slip, the wheel, and the spread

*12/11, the third research; `tools/cylscan.py`, kept, and
`tools/test_cylscan.py`.* Three corrections to how a stroke is put to a
cylinder; **the dip shares read before them are withdrawn** (*What the
dip shares said, and what stands*, below; S1, *Every stroke named*; S3,
*What 014 counts, by cylinder*).

- **The count.** `cutscan.bridged_runs()` (removed 12/11) counted
  strokes by how long a value was held and lost one at two equal
  neighbours or a missing frame — the slips of 9/11. Engine speed integrated over time is crank
  angle, one stroke per 180°; `cylscan.track()` rounds that to a stroke
  index and lets every change of 0x280's value correct the phase a
  twentieth of its error. The rounding error stays under half a stroke
  (99.9 % of changes within ±0.42 on `09`, `31`, `43`); **on `31` one run of 883 s holds the four
  cuts (1, 4, 4, 1) on their own two slots**, and no run slips.
- **The crank wheel alternates, and it is not combustion.** Successive
  strokes read alternately high and low: cylinders **2 and 3 high, 1
  and 4 low** — the two pairs that share a half of the wheel.
  **Measured where nothing burns**, on the overrun with the fuel
  counter standing (`--wheel`, 850 windows of 40 strokes): **0.216–0.226 %
  of engine speed in each of thirteen captures** from 24/9 to 10/11
  (0.216–0.222 in the ten with twenty windows or more), and the same in every band
  from 1450 to 2500 rpm (3.2 rpm at 1500, 5.4 at 2400) — proportional
  to speed, as an angle error of about 0.2° of crank is and a
  combustion difference is not. The neutral holds of August (`10`,
  `15`: 0.22–0.23 %) and the clean's 55 minutes at 1,850 rpm (4.1 rpm,
  steady to ±0.05 from window to window) read the same. **Named** (`--wheel`, its last lines): thirteen
  overruns run into a standing idle in one stroke count, and by that
  idle's names the overrun's steps read **−0.219, +0.217, −0.218 and
  +0.219 % of engine speed for 1, 3, 4, 2** (±0.004, some 530 strokes
  each) — 2 and 3 high, and **nothing left on any cylinder with the
  alternation out** (0.02 rpm at most at idle). *This said "ad-hoc
  script, not kept" until the owner asked for it in the tool, 12/11.* At idle it is **1.7 rpm** — as large as the pattern over the
  cylinders it sits under. It lowered 4 and 1 and raised 3 and 2:
  **"4 weak, 3 hardly" was 3 weak, 4 level.** VW says the ECU learns
  the same error on the overrun for its own misfire detection (SSP 175,
  `vcds.md`); the speed it sends on the bus is not corrected.
- **The spread.** A stroke's loss shows in two values: about a quarter
  in the one before its own slot. The first dead stroke of each cut
  reads −7 to −18 rpm and then −24 to −33 (`31`, `41`, `43`, `44`,
  `46`); 6,000 isolated weak strokes read 0.22–0.33 of their own step
  already in the value before. In a steady cut the three live cylinders' gain
  hides it, which is why the cuts never showed it.
  `cylscan.deviation()` undoes it with the wheel.
- **The names.** With no cut in a run, the strongest slot is taken for
  2 (*the owner's idea*, 9/11) — **through capture `75` only; after it
  a cut or a log of 202 names a run, or nothing does** (*Naming the
  cylinder*, above; `cylscan.RULE_UNTIL`): it is 2's at all eight cuts, and it
  puts 014's rises on the cylinder the ECU's own P0303 names.
  **When 3 is nearly level the names can fail** (*the owner's
  question*, 23/11): 3's slot is raised by the wheel as 2's is, so with
  little loss it comes as close; on the captures' blocks it was the close
  second in 32 of 37 unnamed blocks, and warm blocks were named 99–100 %
  with 3 at −7 % or deeper, 88 % at −7 to −5 and 56 % at −5 to −3
  (ad-hoc script, not kept). A wrong name there swaps 2 with 3 and 1 with
  4, so 3's own value is one of the two middle readings and the strong
  slot is 1 or 4 (`docs/firmware/frames.md`, 0x605). **`65`'s stop** (*the owner's question*, 8/12 night: `livewatch`'s
  lines unnamed from the tenth minute while "3" read −12 to −24 % and
  "4" +13 to +15.5 %, a slip by a slot suspected; *ad-hoc script, not
  kept*): **one stroke count through all 28.7 minutes**, named by its
  first eight, where 2's slot stood 3.5–5.3 rpm clear; the raw steps
  never rotate (1's slot the lowest in all 57 overlapping windows,
  every change gradual); and **the overrun just before the stop, in the
  same count, puts the weak slot and the one named 2 in the wheel's
  high pair** (+0.209 and +0.217 % of engine speed against −0.210 and
  −0.217 for 1 and 4) — so the weak cylinder is 3 or 2, never 4, and
  the rule names it 3. `livewatch` names each minute's block alone:
  from about the ninth minute 2's slot stood under 1.4 rpm clear of
  4's, so the blocks went unnamed (their figures flipping between the
  right names and the swap below as 2's or 4's slot led) while the
  stop's names held; **the blocks it did name, 23:55–23:57, it named
  wrongly**: in the level minutes 3's slot, raised by the wheel, stood
  1.7–2.0 rpm the strongest, and the line of 23:56:07 read "3 −5,
  4 −1.5" where the stop's count has 3 −0.4 and 4 +7.3 — the swap
  above, 2 read as 3 and 1 as 4 (`idledips.cylinder_blocks()`
  replayed over the stop).
- **The names before the injectors** (*the owner's question*, 15/11:
  every cut is from 10/10 on, on the new injectors — could the pattern
  have lain otherwise on the old set; ad-hoc script, not kept). The
  wheel is the one name that owes nothing to combustion, injectors or
  seals: 2 and 3 read high. **`17` (August, the old injectors) is the
  one capture before 23/9 where a drive and a standing idle share a
  stroke count** — `09`, `11` and `12` are idles alone, the holds `10`,
  `13`–`16` have no idle. `cylscan.track()` over the whole 360 s: **75
  windows of 60 strokes above 1,300 rpm, the same two slots high in all
  75** (0.20 % of engine speed), so the count does not slip. With
  those two slots taken for the wheel's high pair, the standing idle at
  the start (217 strokes, three parts of it alike) reads, slot by slot
  in firing order, **−22, +3, +1, +18 % of a stroke, the weak slot one
  of the high pair**. So **the weak cylinder of August was 2 or 3 and
  not 1 or 4**, on the wheel alone. Between the two the wheel cannot
  choose: as **3** the pattern is 1 +18, 3 −22, 4 +3, 2 +1 — the one
  of `24`–`31` on the new injectors (1 +6 to +13, 3 −11 to −18, 4 −7 to
  +1, 2 +1 to +13); as **2** it is 2 −22, 1 +3, 3 +1, 4 +18, and the
  change of injectors would have had to mend 2, break 3 by the same
  depth and exchange 1 and 4 on one day (*reasoned*: unlikely, not
  excluded). ⚠ One capture, some ten seconds of idle; the short stops
  later in it pooled with the first read the same way round (−17, 0,
  +4, +14, 730 strokes). By the deviation the strongest there is 1,
  not 2, as in several captures since; the rule takes the strongest
  slot of the raw steps, wheel in, and it took 2's.
- **What it changes**: `41`, cold, is not "all four alike" — 3 has
  56 % of its weak strokes and 36 of 014's 49 rises; `40` to `47` put
  58–73 % of the weak strokes on 3 where the dips' shares read 41–48 %;
  the old pattern in per cent of a stroke carried the wheel (4 too low,
  3 too high by about 5 % of a stroke each, 2 too high and 1 too low
  likewise). The rest is in the table below.


### Off idle — the count through a whole drive, and what the cylinders give under load

*12/11 night, at the owner's questions after the third research;
`tools/drivescan.py`, kept, and `tools/test_drivescan.py`. Sixteen
drives, `19`–`50`; warm (oil 80 °C and over).*

- **The ceiling of about 2,800 rpm was the method's, not the bus's.**
  `cylscan.track()` corrects its phase by *when* 0x280's value changes;
  0x280 comes every 10.65 ms, so from about 2,820 rpm a stroke is
  shorter than a frame and the moment of a change says nothing. One
  count from one standing idle to the next held in **38 of 38** drives
  that stayed under about 2,850 rpm and slipped in **16 of 28** above
  3,000 (by one or two strokes; moving off, gear changes, queues and
  the overrun were never the problem — speed was). **What a frame
  *reads* still names its stroke**: the crank wheel's alternation (2
  and 3 high, 1 and 4 low) grows with engine speed — 6 rpm between
  neighbours at 3,000, some 25 at 5,000 — so every frame says whether
  its stroke is an even or an odd one. `drivescan.track_drive()` lets
  the integral of engine speed carry the count, corrects it by the
  timing below 2,600 rpm and by that parity above, and learns the
  parity's sign where both work. **Cylinder 2 is on the same slot at
  every named standing idle of every engine run: 124 idles in sixteen
  captures, to 6,440 rpm, none slipped** (`--count`); in `35`, which
  has too little above 1,900 rpm to learn the sign, the count is
  restarted past 2,850 rpm instead of trusted. And the sign learned
  under load agreed with the idle's name in 16 of 16: **the pair that
  reads high at 2,000–2,500 rpm is the pair of the idle's strongest
  cylinder**, the wheel's.
- **What can be read off idle: two differences.** On the overrun, with
  nothing burning, the alternation left after `cylscan.WHEEL_ALT` is
  nothing up to about 2,400 rpm and then grows — 0.04 % of engine
  speed at 2,600, 0.13 % at 3,800, 0.27 % at 5,000 (13 rpm) — so the
  wheel is not one number at speed, and the pair 2 and 3 against the
  pair 1 and 4 is not read above 2,400. **3 less 2 and 1 less 4 carry
  none of it** (the wheel moves each pair alike): on the overrun they
  read −0.04 to −0.5 and +0.03 to +0.25 rpm in every band to 5,200
  (5,700 windows of 40 strokes), which is the floor of what follows.
- **The scale.** A whole stroke is 34 rpm of step at idle
  (`cylscan.STROKE_RPM`); the same work lifts a faster crank less and
  a loaded cylinder does more of it, so off idle it is taken as
  `34 × (b7 / 25) × (800 / rpm)` — 60 rpm at 2,950 rpm and b7 160, 42
  at 4,700 and 180. **A decision, good to about a quarter**: b7 is the
  ECU's model (at idle it reads 26–29 with the friction byte at 21),
  and the crank inertia that standing revs give (0.2–0.3 kg m² by b7
  less b6) is the idle figure's only to that. Every per cent of a
  stroke below carries it; the rpm of step do not.
- **A. The idle's pattern off idle: 3's deficit fades with load, 4's
  does not.** Per cent of a stroke, `19`–`37` | `39`–`50`:

  | | b7 | **3 less 2** | **1 less 4** |
  |---|---|---|---|
  | standing idle | 26 | −25.8 \| −20.6 | +10.2 \| +5.0 |
  | moving, to 1,150 rpm, the pedal light | 27 | −20.5 \| −23.9 | +8.5 \| +6.7 |
  | the same, pulling (moving off, a crawl uphill) | 57 | −8.6 \| −8.9 | +6.1 \| +2.9 |
  | 1,150–1,600, light | 20 | −22.1 \| −25.4 | +12.5 \| +6.8 |
  | 1,150–1,600, part load | 62 | −3.3 \| −4.8 | +1.9 \| +0.9 |
  | 1,600–2,600, part load | 62 | −1.8 to −4.0 \| −2.2 to −3.6 | +2.6 to +3.5 \| +2.6 to +2.7 |
  | 1,600–2,600, b7 90–140 | 105 | −1.5 to −2.0 \| −0.9 to −2.3 | +2.2 to +2.5 \| +1.5 to +2.2 |
  | 2,100–3,300, b7 140 and over | 160 | −1.8 to −1.9 \| −1.1 to −1.3 | +1.8 to +2.1 \| +1.2 to +2.5 |
  | 3,300–4,200, the same | 175 | −2.1 \| −1.6 | +3.2 \| +2.6 |
  | 4,200–5,200, the same | 185 | −0.3 \| −3.0 | +4.4 \| +3.8 |

  (errors ±0.2 to ±0.7 under load, ±1 at the top in `19`–`37`; the
  light-pedal bands above 1,600 rpm read −6 to −15 and +5 to +13, on a
  scale of 10–15 rpm with a noise of a quarter to a half of a stroke —
  not to be leaned on.) **Cylinder 3 is the idle's and the light
  pedal's**: a fifth to a quarter of a stroke under 2 standing,
  crawling and to 1,600 rpm with the pedal light; **under 9 % as soon
  as the engine pulls at idle speed, 2–5 % at part load, 1–3 % at
  full**, at every speed to 5,200 and in both periods. In rpm of step
  it goes from −7 to −8 at idle to −0.4 to −1.5 under load; as work
  (step × speed) from the idle's to a quarter to a half of it through
  the middle. **So it is not a share of the charge that 3 loses** — a
  cylinder short of compression or of fuel in proportion would stay a
  fifth short — **and load at the same speed lifts it** (idle speed,
  b7 27 → 57: −24 → −9 %), which a leak past a seat, set by time and
  pressure, would not do. *Load helps*, measured. **Cylinder 4 is the
  other way round**: 2–4 % under 1 from 1,600 rpm up at every load
  from part to full, in both periods, growing a little to the top
  (+0.8 to +2.1 rpm of step at full load against the overrun's +0.03
  to +0.25) — **a share, not an amount** (S4).
- **B. What weak strokes cost at full throttle: nothing that shows,
  and the standing difference about 1–2 %.** `--weak`: every stroke's
  step against its neighbours, 100,000 strokes at b7 140 and over.
  Noise is as often over as under; a misfire is only ever under. The
  noise there is 3–5 % of a stroke (2 rpm against a stroke's 45–70),
  so half a stroke lost would stand out twenty-fold: **strokes a half
  under 0.1–6 per 1,000, a half over 0.7–6 per 1,000** in every band
  (most of both are gear changes and the pedal coming on inside a
  window); **the excess under is −0.1 to −0.8 % of the work — none**.
  At part load the same (±0.2 % in every band of 10,000 strokes and
  more; the one small band that stands out — `19`–`37`, 2,820–4,200
  rpm at b7 90–140, 72 strokes of 4,456 a half under against 10 over —
  is bursts inside single seconds on all four cylinders, the driveline
  at a gear change or the pedal lifting, not a cylinder). At a standing idle the same measure
  reads +0.4 to +0.5 %: 17–27 strokes per 1,000 a quarter under
  against 8–14 over. **So at full throttle no stroke misfires or
  half-fires, on any cylinder**, to within about 0.3 % of the power.
  What is there is the standing difference: if 3 gave what 2 gives and
  4 what 1 gives, the engine would give (1 to 3 + 2 to 4) / 4 =
  **about 1–2 % more**, on the scale above. *What all four might lack
  alike cannot be seen this way* — D.
- **C. Against 014** (`--vcds`, 24 driving logs beside their captures;
  the pick's control 5 s before and after each rise, S3, *Against
  chance*): **moving at up to 1,200 rpm** — crawling, moving off —
  **014 counts what it counts standing**: since the VW leads 24 of 36
  rises on 3 (67 %, the control 36 %), 4 22 %, 1 and 2 6 % each; up to
  18/10 3 and 4 alike (17 and 16 of 38), as at the idles then.
  **Above 1,200 rpm it hardly counts**: 59 rises in all the logs, 20
  of them with the engine pulling (b7 45 and over), **one above
  2,820 rpm**. The 20 are real — the stroke before them 40–57 % of a
  stroke down, the control's 16–18 % — and they are nobody's: 8 on 1,
  7 on 3, 2 on 4, 3 on 2. So the ECU's count and the bus agree off
  idle too: next to no misfire under load. (*The session before's "smears
  onto 1 above 1,200 rpm" was 82 rises on a cruder measure; with the
  scale and the count above it is 4 of 9 since the leads — too few to
  name.*)
  **On the fuel factor's images** (`79`–`82`, 16/12 night, each run
  named by its cut of 4; S3, *The four fuel drives whole, by
  cylinder*): moving at up to 1,200 rpm 3 has 3 of 15 rises (4 six,
  2 five) — the crawl's count left 3 as the idle's did; above 1,200
  rpm 19 rises, 13 of them on 1 and 3, as here.
- **D. Whether b7's maxima are a healthy engine's** (`--pulls`). b7
  cannot say: it is the ECU's model from air and spark, and its scale
  here was *set* so that the full-throttle plateau reads the rated
  torque (`docs/firmware/frames.md`, *The scale*). **The car's own
  acceleration can**: 76 full-throttle pulls in 3rd and 4th, each
  second's acceleration turned into crank torque against b7 less the
  drag line × 1.06. **The car's mass is the registration
  certificate's, 1,303 kg in running order** (*the owner's photograph*,
  12/11 night; by the EU's definition with a 75 kg driver and the tank
  nine tenths full; *1,400 kg was assumed until then, and read 1.00*);
  the rest is assumed, none read off this car — CdA 0.84 m², rolling
  0.012, driveline 0.92. **The median pull needs 0.95 of what b7
  claims, half of them 0.89–1.04** (the spread is the road's slope; by
  capture 0.82–1.15); band by band 147–156 Nm at 2,000–5,000 rpm,
  130–137 at 5,000–6,000. Every 50 kg the car carries over the
  certificate (a heavier driver, the laptop, the boot) is 3.5 % more,
  and the assumed resistances are worth some 5 % either way. **So the
  engine gives its rated torque to within a tenth, and nearer a
  twentieth under than over; a fifth missing would show.** With B:
  nothing found that a healthy AQY would do better at full throttle
  beyond the 1–2 % of 3 and 4 — a few per cent common to all four is
  neither shown nor excluded. *What would tighten it*: the car on a
  weighbridge as driven, and a pull each way on the same stretch.
- **E. Over time, capture by capture** (*the owner's question*, 18/11:
  the car feels better at high revs than in the summer; `drivescan.py`
  default and `--weak` on every capture with pulls, `19`–`54`; group
  003 at full throttle in every VCDS log): **nothing moves from 24/9 to
  17/11.** 3 less 2 at b7 140 and over −4 to +1.5 % of a stroke in
  every capture and band but one (`37`, above 4,200 rpm, +5 ± 1.6),
  `19` (24/9) −1.4 to −2.8, `54` (17/11) −2.7 to −3.7; 1 less 4 +1 to +3, a few +5 to +10 above 3,300 rpm on
  windows of ±1–2; the excess of weak strokes at full load −0.8 to
  +0.03 % of the work in every capture — none; `--pulls` 0.82–1.15 by
  capture with no trend (`19` 1.04, `54` 0.99; **`55` 1.18**, seven
  pulls in 3rd and 4th, the motorway's slope not known — the car
  accelerating harder than b7 claims, not weaker; **by era** (26/11
  evening, *the owner*: the car pulls better and better, uphill it used
  to stick at about 5,000 rpm and now goes willingly to the limiter,
  on the same route each time; perhaps the weather, about 0 °C now):
  24/9–3/11 `24`–`42` 0.82–0.96, median 0.89; 3/11–17/11 `43`–`54`
  0.90–1.15, median 1.00; `55` 1.18 — **up by about a tenth since
  November**; **the fuel per revolution at full throttle**, which follows
  the air (0x480 over 0x280, the map's enrichment the same), **did not
  move**: 96–110 µl at 4,000–5,000 rpm in every capture from `19`, `55`
  100.7; **020's retard at the limiter fell** — the four's mean over full
  load above 5,300 rpm 2.2 °CA on 17/11, 1.3 on 12/11, 0.9 on 26/11 (0.4
  on 3/11's original map) — *reasoned*: so not more air but less of it
  wasted to retard at the top, which cold air helps (*general*: knock
  falls with the intake's temperature) and which is where the owner
  feels it; a few per cent, inside what slope and wind move. The owner's
  feeling reads S8's closed symptom from the other side (`refuted.md`
  D3); not a symptom); **the air at full
  throttle 495–528 mg a stroke at 4,000–5,000 rpm** in the 003 logs
  from 24/9 (the new MAF) to 17/11, 85–93 g/s at the top (two short
  logs lower, 3/11 `step5b-pull` and 9/11 `step8-home-2`, 441–444). **What
  cannot be read is the summer**: the first pull on the bus is `19`
  (24/9), after the blocked converter (10/9), the plugs (17/9) and the
  injectors (23/9), and August's 002/003 logs (`vcds-01`, `vcds-ride`,
  the old MAF) hold no full throttle. So the owner's feeling and the
  record agree as far as the record goes: whatever came back at high
  revs came back before 24/9 — the converter the likeliest by size
  (*reasoned*) — and nothing since has moved it either way.
- **What it bears on** (*reasoned*; **no fit-table symbol changes**;
  **the ranking: H4 above H20, agreed with the owner the same night**,
  *The idle's candidates, ranked*): **H3** (a leak at
  runner 3) and **H18** (oil at idle vacuum) predict exactly this
  fading with manifold pressure; **H7**'s one-injector form fits if
  the injector is short only at its smallest quantities, not if it is
  short by a share; **H1** (a seat on 3) fits the fading with speed
  but not the lift by load at idle speed — unless the seat acts by
  dilution, an exhaust seat that lets burnt gas back at the idle's
  vacuum, rather than by lost compression, which 12 bar on all four
  already spoke against; **H4**'s weak spark on 3 is
  against — the spark is hardest to make at full charge, where 3 is
  within 1–3 % of 2 — **and its injector branch gains the most**: an
  injector that opens late loses the same fuel at every injection, a
  large share of the idle's and next to none of full load's, which is
  the shape measured, where "a steady 9 % in every state" had been
  held against it; **H13** stays as it was (a flake on a seat acts
  like H1's leak; a crust that dilutes the idle's small charge fades
  with load). Cylinder 4's 2–4 % is S4's to carry.
  **List A is not read by any of this** (*the owner's question*, 12/11
  night): the timing belt, H0 and the rest of the common part act on
  all four alike, which a comparison between cylinders cannot see.
  D alone touches the belt, weakly against (no tilt of the full-load
  torque from low speed to high; H24, `refuted.md` C34).

- **F. Load in finer steps, each cylinder by itself, and the lambda
  control** (*the owner's questions*, 25/11: is the trouble wherever the
  lambda control runs — the engine runs well at full throttle, on its
  map — does part load sit nearer full load or the idle, and does the
  common part show on 1 and 2, the healthier pair; `drivescan.py
  --cylinders` on `19`–`54`, warm, some 110,000 windows; the lambda part
  on the 001 logs beside `35`, `39` and `40`, about 1,800 windows,
  *an ad-hoc script, not kept*).
  - **3's deficit is set by load, hardly by speed.** 3 less 2, per cent
    of a stroke (default scale, warm, moving):

    | b7 | to 1,150 rpm | 1,150–1,600 | 1,600–2,100 | 2,100–2,600 | 2,600–3,300 |
    |---|---|---|---|---|---|
    | 10–27 | −24 to −31 | −26 to −30 | −11 to −12 | −14 to −20 | −19 |
    | 27–35 | −20 | −15 | −9 | −17 | −15 |
    | 35–45 | −17 | −9 | −6 | −9 | −7 |
    | 45–55 | −12 | −6 | −3 | −6 | −4 |
    | 55–70 | −7 | −3 | −2 | −4 | −1.5 |
    | 70–140 | −5 | −2 to −3 | −2 | −1.3 to −2.3 | −1 |
    | 140 and over | | | −2.6 | −1.7 | −1.6 |

    (standing −22; errors ±0.1–0.5 from b7 45, ±1–3 below.) **The step
    from the idle's pattern to the loaded one lies between b7 35 and 55
    at every speed.** Where the car is driven (warm, 1,150–3,300 rpm,
    b7's quartiles): 26/47/66 at 3–30 km/h, 36/54/76 at 30–60, 50/68/96
    at 60–90, 55/72/89 above — a third of the time at 30–60 km/h under
    b7 45. **A light pedal in town is on the idle's side, a steady
    cruise out of town on full load's.**
  - **The lambda control does not set it.** 001's correction changes
    from one sample to the next in 70–90 % of the samples at b7 20–180
    and stands still in 71 % at b7 180 and over — the closed loop and,
    above it, the map's enrichment (*reasoned*: where M5.9.2 opens the
    loop is in no source here). At the same speed 3 less 2 reads −1.6 to
    −3.4 % at b7 140–180 and −1.5 to −2.2 % at 180 and over (2,100–5,200
    rpm, every warm capture) — **the same with the control on and off** —
    while within the control's range it goes from about −25 to −2 %.
    Nor does 3 follow the correction's swing: at part load (b7 35–115)
    −1 to −4 ± 1–2 % in each bin of the correction from under −2.5 %
    to over +2.5 %, at a standing idle −22 to −24 ± 0.6–0.8 (the
    leanest bin, 28 windows, −16.5 ± 2.4). **So "wherever the lambda
    runs" coincides with where 3 is weak because the control runs at
    the low loads; what 3 follows is the load, the manifold's vacuum**
    (*reasoned*).
  - **Each cylinder's level** (below 2,400 rpm, against the four's mean;
    3's deficit lifts the other three by a third of it): **only 3 moves
    with load** — −13 standing, −17 to −20 at b7 10–27 up to 1,600 rpm,
    −2 to −3 at b7 90 and over. **1 and 2 stay within about 3 % of each
    other at every load, with no step at b7 35–55** (2 the stronger
    standing, by 3.4; 1 by 2–4 from b7 55 at 1,150–2,400 rpm, within
    what the wheel's remainder allows, not leaned on). 4 −1 to −3 at
    light loads up to 1,150 rpm and at 2,100–2,400, level from b7 55
    (A's 1 less 4 above 2,000 rpm stands).
  - **The stroke-to-stroke scatter is the four's alike.** Each
    cylinder's steps, the overrun's scatter at the same speed taken out,
    per cent of a stroke — at every band to 3,300 rpm the four within a
    point or two: at 1,600–2,100 rpm **60–63 at b7 10–27, 29–30 at
    27–35, 27–28 at 35–45, 18 at 45–55, 10–11 at 55–70, 7 at 90–140**;
    the same fall at every speed. **Standing it is 1 9, 2 7, 4 9, 3 12**
    — the only place 3 scatters more, with most of the weak strokes (a
    quarter under less a quarter over: 3 +17 per 1,000, 4 +12, 1 +8,
    2 +5). In rpm the scatter moves far less (about 7 at a light load
    to 2–3 at full, beside the overrun's 2–2.3): an unevenness about one
    size in rpm, large against a light stroke.
  - **What it bears on** (*reasoned*; **no fit-table mark changes, the
    ranking as it was**): **3's part** is out of the lambda control's
    reach and fades with vacuum, as A–E read it — for the forms set by
    the charge (H1's dilution, H13's crust, H18, H4's injector branch).
    **The common part off idle is read here for the first time, and 1
    and 2 carry as much of it as 3 and 4** — so it belongs to all four
    (list A), largest at the light pedal where the owner feels the
    hopping (S12). A mixture thrown about by the probes or their wiring
    (H11, `refuted.md` C32; H21, the probes' wiring, until 26/11, `refuted.md` C31) would do that; so would an engine's ordinarily slower,
    more diluted burn at a light charge and the driveline's play at a
    small torque (H0, S30). No healthy AQY's figure is here to set it
    against. **What would split them**: **this table read again after
    8e's sockets** (renewed 25–26/11 night), the before being
    `19`–`54`, beside 032's idle cell — **not read on 8ac** (26/11,
    VCDS only, no capture; `refuted.md` C31); **read
    on 8ad's captured drive the same afternoon** (`55`): the four alike
    as before, 47–51 % at 1,600–2,100 rpm and b7 10–27, 22–23 at 27–35,
    24–27 at 35–45, 13–16 at 45–55, 7–8 at 55–70 — inside `54`'s and a
    little under the corpus's; standing 1 8, 2 6, 4 9, 3 11. **The
    sockets moved neither side** (`refuted.md` C31). 3 less 2 by load as in the table (−22 at b7 10–27 to
    1,600 rpm, −3 to −4 at 45–90). *VCDS on 001 or 033 alone was
    proposed and dropped* (*the owner*, 25/11): at about a sample a
    second it sees only a probe that switches slowly, which this one
    does not (`refuted.md` C31).

### What the dip shares said, and what stands

From 9/10 to 11/11 the cylinders were named by **the share of the dips
on each firing slot** — `cutscan.py --shares`, `--name` and `--pairs`,
`dipshape.py --name`, and on 9–10/11 an ad-hoc naming by the strongest
slot on the same count. **Removed 12/11 at the owner's decision**: the
count slipped and the crank wheel's alternation was left in (*The
count that does not slip*, above). Their tables, capture by capture,
are in git (`git show 296a5d7:docs/engine-health/open.md`, the
subsections *One cylinder or two* and *The dips keep to one slot*);
nothing here rests on them. What they concluded, against `cylscan.py`
(S1, *Every stroke named*; warm unless said):

| read with the dip shares | by `cylscan.py`, 12/11 |
|---|---|
| two thirds of the dips on two neighbours, **4 first, then 3** (`31` named by its cuts; `09`–`38` pooled) | **3 alone**: `31` 3 −15 %, 54 % of the weak strokes; 4 −3 % |
| **all four alike after the VW leads** (`40` 58 %, p 0.77; `41` cold, named, 31 % on 3) | 3 −14 % with 64 % on `40`; 56 % on `41` cold |
| one slot again on the original map (`42` 45 %); `43` named, **43 % on 3** | 3 −10 to −18 % with 58 % on `42`, −13 % with 62 % on `43` |
| `44` 48 % on 3 before the clean, **`46` all four alike after it** (p 0.01) | 58 % → 38 %, 4's weak strokes as many as 3's at stop 7; **3's deficit −11 % → −10 %**, its floor kept |
| `47` 3 leads again, 41 % | 73 %, the swell back |
| a steady pattern, **3 and 4 weak, 2 strong** | **3 weak, 4 level warm since October**, 2 and 1 strong; 1.7 rpm of the old pattern is the wheel |
| before 24/9: 4 and 3 weak, cold 4 most (`18`) | `09` 3 −19 %, `12` −11 %, `17` −23 %; `18` cold 4 −14 %, 3 −5 % |

**So the one conclusion that changed is the pair**: there was never a
second weak cylinder warm since early October, and never "all four
alike" — every reading that used one (H3 runner 4, H4 the loom at 3
and 4, H15's ends on 3 and 4, the 24/10 demotions for "the dips no
longer keep to 3 and 4") is re-read in its own entry.

**What stands unchanged: P0303 at `43`'s cut** (3/11 evening; the
dips in the cut named at the cut's own phase, where the dead slot
holds the count and nothing slips). 3 dipped on its own in the cut, 5
of the 7 dips there and none on 2 — 5 in about 375 of its strokes,
twice its rate outside, but 1.3 %, under the 2 % VW sets for a code
(`vcds.md`). **Where it came from** (3/11, at the owner's question):
the last read before it was empty, at the start of the warm VCDS run
(17:19, VCDS clock), after the pulls; between it and the cut came 16
minutes of driving with full-throttle runs to 6,258 rpm (the capture,
17:20–17:24) with **014 at 0 through them and to 17:28**, then 12–24 at
the town stops and the crawling between them, and the warm stop's idle
counts — counts like these never stored a code in any session before.
So it came with the cut, not with hard driving. **Not the ECU charging
4's misses to its neighbour by habit**: the same cut on 4 twice on
10/10 (warm) and once on 24/10 (cold) stored no P0303 (`idle-log.md`).
*Reasoned*: with 4 dead the total ran far over 2 %, and in that window
the ECU named the cylinders it had counted, 3 among them — real
misfires on 3, named because 4's pushed the window over; on its own 3
would not have set it. The lamp at the cut is 4's. **This ECU stores
no freeze frame** (*owner*, 3/11), so the fault memory holds only the
codes and their status. *On 12/11 and on 16/11 P0303 was stored
without any cut* (S3).

**After every captured session** each cylinder's deficit, weak strokes
and 014's rises are reported to the owner from `tools/cylscan.py`
(`CLAUDE.md`).

---

## What the forums say about this idle

Searched 27/9, 9/10 and 20/10, in German, Polish, Czech and English (forums
and search extracts; leads, not sources). **The finding is the pattern:
almost nobody reports a fix.** Every AQY thread with this picture that could
be read to its end stops unresolved after the same parts list this car has
been through. What was reported as fixed: a new battery, a new Bosch coil, a
new lambda probe, **original VW leads instead of aftermarket ones**, rings
and a head going-over, a sticking bucket tappet, the timing belt a tooth out.
Most of these are already done here; the belt's marks were read 13/11
(the full-throttle air against 30–60°); the belt renewed 8/12, the timing found right (`refuted.md` C34).

**A remap that made the idle worse** (searched 28/10 at the owner's
request, Czech and English): **no AQY, 2.0 8v or Motronic M5.9.2 case
found**, and no thread where going back to the stock map was the fix on
such an engine. What there is, all general and none a source: Czech
tuners' own pages say a poorly made map can give an uneven idle
(raziteam.cz, radyprovsechny.cz); a flash clears the adaptations, so the
idle can read worse for a few drives until they relearn
(nefariousmotorsports, "Rough idle after remap"); and **HP Tuners'
material on MAF scaling says a scaling error shows most at idle, where
the flow is lowest** — the mechanism H19 rests on — with owners of tuned
cars reporting idle trouble after a MAF of a different make, gone with
the original. **The owner's recollection** (28/10, uncertain, nearly ten
years back): the tuner may have warned that the idle could get worse.

**P0172 and a negative idle trim on this engine** (searched 25/10, the
same languages): **no AQY thread with a reported fix.** The general
lists agree with VW's (`vcds.md`, block 032): a leaking injector, fuel
pressure too high, a purge valve stuck open, the MAF, the probe, **and
fuel in the oil** — Mazda SA-026/18 and GM PIP5647A, both for
direct-injection engines and both with the oil level rising (`refuted.md` C21). New Beetle forum leads, unread to their end (the
pages refuse automated reading): the short vacuum hose to the fuel
pressure regulator, N80. Overfilling the tank past the first click is
named as a way to flood the canister (*general*; H16).

**The idle air regulation, 055 and P1582** (searched 26/10, English and
German, for H8): **no source gives typical values of 055's learnt value
on this engine, and none relates it to 014** — the one specification is
still VW's own, −1.50 to +1.50 g/s and negative on a run-in engine
(`vcds.md`), which every reading here except the stick's has kept inside.
A German overview gives 055 in per cent for other ECUs, so the g/s scale
is this ECU's label file and not general. **P1582 on an AQY**, in one
motor-talk thread read only in search extracts: a cracked vacuum hose to
the brake servo, unmetered air, with the additive lambda learnt value
high (the opposite sign of this car's 032), cured with the hose and the
adaptations reset. The general P1582 lists name air leaks, the injectors,
the fuel pressure regulator, the throttle and oil dilution. Throttle
cleaning and a relearn are the usual advice; one AQY extract says the
stutter got *worse* after a relearn. **One more AQY thread with this
picture** (golf4.de, 2012, read in full): a warm idle that stutters now
and then, dipping from 800 to 760 rpm only in the stutter, driving fine,
the probe, plugs, leads, coil, coolant sender and MAF replaced and the
throttle cleaned and adapted — **unresolved**, like the rest.

**Pictures of the inside of this engine family** (searched 21/10, the same
languages): **none found** that would compare — no borescope or head-off
photo set of an AQY, AEG, APK or AZJ with its mileage. The one general
reading that bears on it is ExxonMobil's borescope guide for gas engines
(*A Basic Guide to Borescopic Inspection*, §3): some crown deposit is
normal and *"should be evenly distributed. Uneven deposit distribution is a
sign for non-homogeneous thermal dissipation"* — the amount on this
engine is not judged against anything, its **unevenness, 3 > 4 > 2 > 1**,
is the finding (H13).

**Searched again 4/11** (DE, PL, CZ, EN; VW's manual as transcribed,
Ross-Tech; the notes are not kept here): **still no AQY/AEG thread with a
confirmed fix for an idle-only misfire on one cylinder**; the confirmed
idle-only cylinder-3 fixes on other engines were all at the valve (lash,
a burnt valve, a broken spring; *forum leads*). **VW, read**: compression
new 10–13 bar, wear limit 7.5, **largest difference 3 bar** — so 12 even
excludes only a gross loss (`refuted.md` A4); 014 is the total only,
specified 0–5 at 740–820 rpm and 15–35 % load, with no per-cylinder
group; **misfires from an ignition output are stored in pairs** (1+4,
2+3), which no code on this car has done, so neither the coil nor its
output stage; **P1300 / 17708 is a misfire put down to an empty tank**,
so captures run above reserve; P1237–P1240 are injectors N30–N33. **Not
found**: an AQY TSB on the idle, a crank-wheel adaptation procedure.
**A generic OBD-II read** (VCDS's OBD-II mode, read only) after a stored
P030x may show mode 02's freeze frame or mode 06's misfire results
though the VW view shows none; whether M5.9.2 supports either is not
known. **The photos read again** (the same 37): 3 the only crown whose
layer has broken into sharp-edged islands (flaking), a raised rim on its
exhaust valve face; no burnt margin, no steam-clean crown, no oil-wet
deposit anywhere; 4's crown-line mark undecided (a deposit edge or a
crack) — one frame of it again whenever the borescope goes in.

**Hydrogen decarbonisation, searched 4/11 evening** (*the owner's
request*; EN, DE, PL, CZ; H13, `plan.md` 8). **What the machines make**:
water split by electrolysis into hydrogen and oxygen, 2 : 1, fed to the
intake — from about 280 l/h (a German workshop's figures, about 0.8 % of
hydrogen in the intake air) to 30 l/min, about 1 kg an hour. **The
vendors' chemistry does not hold** (*general*, *reasoned*): hydrogen
taking up the carbon as methane (C + 2H₂ → CH₄) needs a catalyst, a
hydrogen pressure of tens of bar and minutes of contact, where the
cylinder offers a hundredth of a bar for milliseconds, and at flame
temperature the equilibrium runs the other way; the water-gas reaction
(C + H₂O → CO + H₂) needs the carbon at about 600 °C and more, which the
workshop itself gives as its limit, against a chamber wall of a few
hundred. **What can act**: hydrogen's flame burns closer to the walls
than petrol's, and its water may flake deposit (SAE 2000-01-2858); the
carbon that does leave goes as CO₂ and CO, as from any burning, and
the ash of the oil's additives, which the deposits carry, does not burn
at all — it can leave only as flakes. **Independent evidence**: one
study (Sci. Rep. 2026, s41598-026-54105-y): a 2001 Škoda Fabia 1.4,
about 1 kg of HHO in an hour, idle alternating with 3,000 rpm — **no
change** in power, fuel per kWh (287.2 → 287.0 g/kWh), cranking current or
the idle's HC; deposits not measured. It cites one diesel tractor whose
exhaust valve's carbon cover went from 65 to 15 % (not read). No ADAC or
magazine test found; Polish owners split, some mechanics against it on
engines over 20 years old (a seal may start to leak); the rest is the
sellers'. **Read for this car** (*reasoned*): the hours above 4000 rpm
on the 44K tanks heated the chambers more than an hour at 2,000 rpm
without load and moved nothing, so what the clean adds is hydrogen's
flame at the wall and the water — expected small, cheap to try, and
still the one repair that reaches 3's crown without the head off.
**Done 9/11** (an 800 l/h machine at about 60 %, about 8 l a minute of
the mixture): 3's excess gone at the stop after it, 4's and the settled
level kept (S1, *The clean of 9/11*) — not "no change", one stop each
side. **At idle the gas itself made the idle the calmest on record**,
which the study's idle HC could not show.

**Searched again 11/11** (*the owner's request*, the second deep
research; DE, PL, EN, Czech not reached; manufacturers' and SAE pages
read as abstracts, forums as leads; the notes are not kept here).
**Still no AQY/AEG/AZJ/APK/AVH/AZG case of an idle-only misfire on one
cylinder with a confirmed fix**; the one family case with a confirmed
cause is an AEG timing belt a tooth out, and it stored a code. What is
new:
- **Deposit flakes on the exhaust seat** (Shell, SAE 2000-01-2858,
  2002-01-2833, 2003-01-3187): trapped by chance, a leak that switches
  on sharply once enough deposit is lost (about 55 µm), **water the
  strongest trigger of flaking**, harder driving less of it. No source
  gives how fast seat deposit forms again; the one time base found is
  about 200 hours for inlet-valve deposit on a port-injected engine
  (SAE 922263) — so **a day's relief fits a flake moved, not deposit
  regrown** (H13, H1).
- **The tappets** (VW's procedure for the 2-valve 2.0, read from its
  SEAT and Škoda pages): **"irregular valve noise on starting is
  normal"** — the clatter of 8/11 at −2.5 °C is VW's normal. The check:
  the fan in once, 2,500 rpm for 2 minutes, the cover off with the cam
  up, more than 0.2 mm of play renewed, else the tappet pressed with a
  plastic wedge and a 0.2 mm feeler tried. It finds a soft tappet, not
  one stuck pumped up, which only a leak-down or a warm compression
  shows (H1).
- **The timing belt**: VW's fault table has **16725 / P0341, G40
  implausible signal**, and Ross-Tech names a misaligned timing among
  its causes; an AEG forum case with a tooth off set P0340/P0341. So an
  empty fault memory is weak evidence against, not proof: whether this
  M5.9.2 runs the check is not confirmed. **Read again 13/11**
  (*the owner's questions*: could 30° be misjudged, which way a belt
  slips, would an engine like this keep its power more than a tooth
  out): **Motor magazine on the 2.0 ABA, the same family** (8/2003 and
  9/2003, VW specialists interviewed): an engine with the belt one or
  two teeth off "may still run smoothly", but "will lack power, and both
  emissions and fuel economy will be terrible", and it is "very likely
  to trigger a P0341" — one shop puts nine in ten P0341 on these engines
  down to a stretched or misfitted belt. Forum reports on the ABA and
  AEG agree in kind: a tooth advanced, "lots of low end, no top end"; a
  tooth retarded, a bog at low speed; a tooth given as about 8° of cam
  (*on the AQY 6.92° of cam, 13.85° of crank: searched again 17/11,
  below*).
  **No measured case of two teeth or more was found**, on a dynamometer
  or otherwise. **The marks**: the same article names the camshaft
  sprocket's OT against the arrow on the rear cover and **the flywheel's
  mark in the gearbox window** as the marks to set; the crank pulley's
  notch is on the ABA set against a chisel mark on the intermediate
  shaft's sprocket, and forum posts on the AEG set it against a raised
  line on the lower belt cover — whether the AQY carries a mark on the
  block as well was not confirmed either way (*the owner*: the web
  shows the notch on the pulley and one on the block, as he found).
  *Answered 17/11 (below): VW's procedure for the AQY names the lower
  belt guard's mark and the flywheel's, none on the block.*
  **Which way a belt slips** (*reasoned*; the search gave anecdotes both
  ways): the crank drives, so a belt that jumps or stretches leaves the
  cam behind — retarded, the pulley's notch past its mark with the cam
  at OT; **8i read the notch short of it, the cam advanced, which a slip
  does not give — only a belt fitted so in 10/2017**, or a misread.
  So what is left is a misjudged angle (*the owner's own doubt*: the
  borescope and a finger in a cramped place) or a belt a tooth out
  since 2017; the flywheel's mark with the cam at OT would have read it
  to a few degrees with no plug out, but the owner found no window at
  the gearbox (14/11; `plan.md` 8r dropped), so the mechanic's count
  before the old belt comes off (8q) reads it. A tooth acts on all four alike
  and cannot by itself part 3 from 4. **SAE 972936** (idle, the overlap
  moved 10° later): less residual but a longer burn and *more* cyclic
  variation — the effective compression ratio, not the residual alone.
- **A leak at one runner** (trade sources): the lower gasket the usual
  cause of a one-cylinder idle misfire; its signature a trim positive at
  idle and falling with speed. This car's negative idle cell rules out a
  leak large enough to move the whole trim, not a small one at 4; at
  idle vacuum the leak is choked, a fixed flow against a charge that
  grows with load (*reasoned*), and a smoke test pushes the other way.
- **The idle's physics** (Heywood; SAE 972936; Ji and Wang, *Int. J.
  Hydrogen Energy*): residual gas, burn duration and the early flame
  kernel set the idle's cyclic variation; a higher manifold pressure
  lowers the residual (the calm under load); **hydrogen at idle halved
  COV of IMEP at 6.5 %** and moved the lean limit far — studies at 1 %
  and less were not found. A faster flame rescues borderline strokes
  but cannot supply a missing quantity of air, fuel or compression,
  which is why the gas took the dips and left the steady pattern (S1,
  *The gas idle taken apart*). Bosch's crank-speed misfire detection
  (SAE 930399) is built for full misfires; partial burns at idle are
  its hardest case, so 014 is a lower bound (S3).
- **The probes** (Bosch, Denso, SSP 175 German edition): contact spray
  forbidden on their connectors (S23); the signal earth a wire of its own
  to the ECU, so a cracked earth shifts the reading only through a
  leakage current; **the rear probe's failure leaves the front loop
  running** and could push only rich; the rear loop not documented at a
  warm idle. **VW's list for a low learnt value** puts *"low at idle,
  part load normal: possible oil dilution"* first, then a leaking
  injector, high fuel pressure, N80 stuck open and the probe — oil
  dilution was settled against on 26/10 (`refuted.md` C21). The grey-
  beige crust of the old front probe matches no chart entry cleanly:
  coolant (green-white, grainy), oil (dark), fuel additives (red or
  white) — the cleaners explain it as well as coolant does.

**Searched again 17/11** (*the owner's request*, the fourth deep
research, after H3 and injector 3 went out; DE, PL, CZ, EN; motor-talk.de,
vwvortex, golf4.de and forum.newbeetle.pl refused automated reading and
vwaudiforum.co.uk was outside the session's network, so forums are
search extracts and leads; the notes are not kept here). **Still no
healthy M5.9.2 log** of 014, 032, 055 or 001 at a warm idle, no VW or
dealer statement that this family idles unevenly by design, and no
count of P030x by cylinder that singles out 3 (H0). What is new:
- **VW's own belt procedure for this engine** (Škoda's Octavia Mk1
  workshop manual, *2.0 ltr./85 kW engine*, engine codes AEG, APK, AQY,
  AZH and AZJ, the AQY there with M5.9.2, 10.5 : 1 and no cam
  adjustment; its text and drawings A15-0024 and S13-0164 read on
  workshop-manuals.com — the New Beetle's own edition not read). Three
  references at TDC of cylinder 1: **the cam sprocket's mark against
  the cylinder-head cover's** (the camshaft chapter: the arrow on the
  belt guard), **the vibration damper's mark against the mark on the
  bottom part of the belt guard**, at the top of the damper in the
  drawing, and **the flywheel's TDC mark in the gearbox's window**,
  checked before the belt comes off and again after it is on. **No mark
  on the block anywhere.** The damper, the crank sprocket and the
  flywheel fit one way only (holes offset), the cam sprocket sits on a
  Woodruff key — so **a pulley bolted on turned is excluded by design**;
  what can move the damper's notch alone is its outer ring slipped on
  the rubber (a newbeetle.org lead) or a damper that is not the
  original. **The window on the 02J** (forum leads): on top of the bell
  housing under a rubber plug about 25 mm across (02A 301 115 A), often
  under hoses or the air box.
- **A tooth is 13.85° of crank**: the cam sprocket has 52 teeth (Topran
  118 512 / 06A 109 105 D, listed for the AQY and AZJ by parts sellers;
  about 52 counted on VW's drawing), so the crank sprocket 26 and the
  belt 06A 109 119 C 138 (Gates' listing, 1,104 mm). 8i's 30–60° by eye
  is 2.2–4.3 teeth, its 2–5 cm along a rim of 14–16 cm (the diameter
  a guess) 1.0–3.0; with the cam's mark set the error is a whole number
  of teeth, so **the two readings meet only at two** (27.7°), which the
  full-throttle air, the acceleration and the empty fault memory argue
  against (*reasoned*; H24, `refuted.md` C34).
- **The ECU compares the cam's phase with the crank's**: VW's fault
  table for the family lists **16724 / P0340 and 17748 / P1340,
  "Camshaft position/crankshaft position sensor – Incorrect
  assignment"**, beside 16725 / P0341 (Ross-Tech names a misfitted belt
  for 17748); the table covers M5.9.2 and ME7.5 together and gives no
  tolerance, and VW's list of measuring blocks has no phase. *SSP 175's
  "G40 only identifies cylinder 1" (H24, `refuted.md` C34) did not say the ECU
  never compares them.* An empty memory weighs more against two teeth
  than against one (*reasoned*).
  **Read again 29/11** (*the owner's question*: when does VW say the
  fault is set?): **nowhere found.** VW's repair manual for the Golf IV
  2.0 Motronic (workshop-manuals.com, the same family, no engine code
  named) lists for G40 only **16725 / P0341 "implausible signal"**
  ("Check Hall sender"), 16726 / P0342 "signal too low" and 16727 /
  P0343 "signal too high", and its check of the Hall sender is
  electrical only (at least 4.5 V, at most 1.5 Ω a wire, no short) —
  no window, degrees, speed or mark. **Neither 16724 nor 17748 is in
  that table**, so the rows above stand on the joint M5.9.2/ME7.5
  table alone and may be ME7.5's (*not known* which). Ross-Tech's
  16725 names "timing misaligned" among the causes, its 17748 a
  misfitted belt but with notes only for engines with variable cam
  timing (1.8T, VR6, V6); neither page gives a tolerance. One forum
  claim, unsourced and on another engine, has a stock Motronic take
  two teeth before an "incorrect correlation"; another case on a 2.0
  set P0341 one tooth out. **The window the G40 edge must fall in is
  in the calibration** (a fixed-cam engine needs it only to tell the
  two crank turns apart, so it may be wide; *reasoned*): **the empty
  memory rules out a large error only — not one tooth, perhaps not
  two.** Against two teeth stand the full-throttle air and the
  acceleration, not the memory. The phase itself is read by 6r (G28
  against G40) or by the marks at 8q.
- **What a tooth does at idle**, the direction only (Ford's work on cam
  timing, Jankovic and Magner, IFAC 2002): retarded, more residual at
  low load, a worse idle and a higher manifold pressure for the same
  air; advanced, exhaust back into the inlet and more charge trapped at
  low speed. **No measured idle figure for a whole cam moved 14° or 28°
  on a fixed-cam 2-valve engine.** The idle control would show a
  changed trapped volume as air — the throttle, the manifold's vacuum,
  055 — not in 032, since the fuel follows the MAF (*reasoned*).
- **The head's modes** (INA, *Valve Train Components*, failure
  diagnosis): "the exhaust valve sucks in exhaust gas" through a seat
  that closes improperly "when the engine is warm" — H1's dilution form,
  driven by the idle's vacuum and so an amount that fades with load; a
  hydraulic element pumped up sinks over minutes (2–10 min at ambient)
  after a sudden onset, **the mirror of 3's swell** (H1's lifter form,
  against). Valve rotation small even at speed and falling with hotter
  oil (Jelenschi, 2012), none on one bucket-tappet rig at about 600
  engine rpm (Al-Jeboori, 2018): a spot on a seat may stay where it is
  at a hot idle (*reasoned*).
- **A maker's case of one leaking seat**: Mercedes LI01.30-P-072328
  (2/2026, M260/M264): rough running, per-cylinder mixture codes
  ("cylinder 3 is irregular" among them), and "it is possible that no
  fault codes are stored"; the gate is a cylinder leakage test naming
  inlet or exhaust, then a new head. **GM PIP5029F**: diagnosis may miss
  sticking valves "depending on whether the intake/exhaust valves are
  sticking at the time of the diagnosis" — item 9's switch-off in a
  swell. GM's cleaner procedure (PIP5029F, 16-NA-383: cleaner drawn in
  warm at about 2,000 rpm, a hot soak of 2.5–3 h, repeated if improved;
  too much at low speed can hydrolock) is the one documented aim at
  valve carbon short of the head; no maker gives a recovery rate. *The
  Kia/Hyundai TSB 23-EM-007H quoted in H1 aims at the ring grooves and
  oil consumption, not the seats.*
- **One cylinder's deposit setting the whole engine's trim**: CARB's
  staff report for the 2006 OBD II amendments (pp. 17–19) — intake valve
  deposits on one cylinder gave it an EGR effect and made it rich, the
  front sensor was "oversensitive to the malfunctioning cylinder", the
  loop leaned all four, and the rear sensor read lean throughout. The
  mechanism is in patents (hydrogen from a rich cylinder reaches the
  probe's electrode faster than oxygen: US 8,600,647, WO 96/35048,
  US 5,492,612). **Its size here is small** (*reasoned*, a model not
  kept): one cylinder 15–20 % short of fresh air at the same fuel moves
  the loop by about −2 to −3.5 %, a slow but complete burn by under 1 %
  — a point or two of 032's idle cell, not −6 to −9 % (S19); and the
  loop does not move with the swell (S1).
- **S19's return, re-reckoned** (*reasoned*; the pump's delivery not
  read): a return system's pump delivers an order more than the engine
  burns at idle or at part load, so a restriction in the return or a
  high base pressure raises the rail nearly alike at both and would pull
  **both cells negative**, not −7 / +7. And how M5.9.2 combines the
  additive idle cell with the multiplicative part-load factor at idle
  is not documented; if both act there, the net learnt correction at
  idle is near zero (S19).
- **Tests that read the cylinder with the head on** (Pico's guided
  tests; Bernie Thompson's rules on diag.net; Motor magazine 7/1999,
  1/2005, 2/2007): **an in-cylinder pressure transducer** (WPS500X) in
  plug 3 with the engine running on three — the expansion pocket and
  the exhaust ramp read 3's sealing unfired, the ramps the cam's timing
  ("a 1-tooth exhaust cam error is hard to see during cranking… check
  the idle exhaust plateau ramps"; Motor read a tooth as 21.5° on
  another engine), best the same reading before and after the belt;
  **an injector's voltage and current, 3 against 2, warm and running**
  — a resistance fault delays the opening (one case 1.9 ms, "one-third
  the fuel"), a MOSFET switch drops 0.2–0.3 V, and an output stage of
  the TLE6220 kind diagnoses open load, a short and overload, not a
  raised resistance (that M5.9.2 carries it is not confirmed);
  **secondary ignition per lead** — a high, short spark line lean or
  diluted, low kV with hash a leaking valve, each power spark against
  its own waste spark; **G28 and G40 on two channels** before and after
  the belt. The CO₂ test may miss a small weep and tests the other
  direction; the cooling system held at the cap's pressure for hours and
  the borescope in 3 read a weep better (a lead). In the Czech Republic
  Bosch Car Service's FSA carries the ignition scope, the secondary
  pickups and a leak-down tester (EFAW 210 A); no workshop was found
  offering the running in-cylinder test, so it is asked for by name.
- **One AQY lead with 3's shape** (vwaudiforum.co.uk, a search extract
  only): P0303 and P0300 at idle in traffic, 3 missing under about
  800 rpm and never above, from about six months after a coolant
  stop-leak and a new radiator; unresolved (H20). None was ever
  put in by the owner (*owner*, 17/11).

**Searched again 9/12** (*the owner's request*, the sixth research;
English and German, short): **still no AQY/AEG case of an idle-only
misfire on one cylinder with a fix**. Two things for H23's two states:
**a VW/Audi four-cylinder's meter usually drifts out of calibration
towards lean rather than failing outright, and reads about 90–110 g/s
at full throttle when healthy** (MOTOR magazine, *Foreign Service*, 11/2007;
a snap test may not show it — log 003 through a pull, as Ross-Tech's
wiki for G70 says); and **VW lists a warm air trap on the exhaust
manifold, listed with the AQY's New Beetle** (`06A 253 041 AD`, VW
Classic Parts) — but its engine codes are the 1.6's, and this car's air
box draws from the front by the driver's headlight, nothing from the
manifold (*the owner*, 9/12; H23, *The intake's temperature*).

---

## The idle's candidates, ranked

**A judgement, not a measurement**, for S1, S2, S3 and S14. **Mirrored in
Czech on the owner's private page *Pořadí hypotéz volnoběhu***, republished
with every change here (`CLAUDE.md`, the currency pass). Re-read after
every test and whenever the symptom list changes. **Each cell says why the
hypothesis stands where it does now and what is left to settle it**; how
it got there — every re-read and every move up or down, 14/10–15/11 — is
in git (`git show 1780e07:docs/engine-health/open.md`, this section; the
re-reads before 12/11, `git show 296a5d7:docs/engine-health/open.md`).

**One list since 15/12** (*agreed with the owner*, below, *One list*);
**two lists 12/11–15/12** (*the owner's decision*, the lists proposed by
Claude), kept below as the evidence by hypothesis: the idle is two things on top of each other, measured apart
(*Where it stands*). **Cylinder 3's part** — its steady deficit, its
swells and 014's misfires — is about a third of `IdleHealth`; **the
crank wheel's own alternation** is about an eighth more, not
combustion; **the rest, a little over half, is the common part**, with
no pattern over the cylinders (S1, *What `IdleHealth` is made of*). A hypothesis goes in the list whose part it can make; H7 had
a form in each until 17/11. List B before list A (*agreed with the
owner*, 12/11): S3 and the grade's swings are B's.

**How it got here, 17/11–8/12** (each re-read *agreed with the owner*;
the full text of every re-read is in `git show
d8cbf35:docs/engine-health/open.md`, this section): **17/11** the lower
gasket and the injector swap took H3 and H7's injector 3 out of list B
(`refuted.md` C28, C29) and H16 out of A (C30); the fourth research put
H1 above H13 and H0 above the belt. **1/12** H11 left A (C32); the belt
went back above H0 the same day and was numbered H24. **2/12**, the
fifth research: unchanged. **8/12** H24 left A (C34: the garage found
the timing right and `63` moved neither the common part nor the grade);
S25 closed (D16); **the same evening H13 entered A as A2**, deposit on
all four in its own measure (the borescope's order 3 > 4 > 2 > 1 close
to the scatter's 3 > 4 ≈ 1 > 2), the owner's question and decision.
**Re-read 9/12, the sixth research — unchanged.** What moved in the
arguments: **the time in 3's swells no longer follows the cold** (S1,
*From the beginning*), so the 2/12 reading for H1's warm seat ("shorter
on a cold day") and against H13's slow clean both lapse — the swell's
course is unexplained by anything measured, which reads for none of
list B; **H23's 014 lead holds its two checks** (S3) and gains a test
at no cost, G42 at `step2`'s pulls (H23, *The intake's temperature*;
read 10/12: the outside air's, `refuted.md` C35);
H7 gains and loses at once a form for 3's place on the rail; H22 is
read on 004 alone (the bus cannot show the dead time). `changecheck.py
score`: H0 4 as predicted; H8 1 as predicted, 1 not shown; H22 1 as
predicted (on a probable reset; the earth point C's, read by hand
without a capture, not met); H23 3 as predicted, 1 not shown, 1 not
read; H13 1 not shown, 2 not read.
**Re-read 10/12, the review** (*the owner's request*: is the order
right, and are the closures; `roi-plan.md`): **list B — H1 and H13
stay first and second, H4 goes last, below H20**; **list A unchanged**.
Why: with the air metered and the mixture's mean unmoved while 3's
deficit comes and goes (S1, *Thirty-two minutes level*), 3 is not short
of fuel, which was all that H4 had left; H20's steam is at least a
diluent of the kind the evidence asks for. H1's forms in order: a seat
with deposit on it or a stem dragging in its guide first (S18 of 18/10,
`refuted.md` D10, was a valve of 3 hung outright), a tappet holding
its valve off last. **Every closure in `refuted.md` read again and
agreed with** (H23's own entries and §D's long ones in their summaries
only). List A is not worth a step for S1 and S3 (*the review's view;
the owner decides*): its engine share is about 7 % of a stroke, inside
ordinary cycle-to-cycle variation at an unloaded idle (*general*:
Heywood, §9.4.1, driveability above about 10 % of IMEP), and 014
counts next to nothing of it — with 3 level on `58`, ten single
misfires in 34 minutes on 4, 1 and 2, about 0.3 a minute against the
usual 3–5 (S3, *What 014 counts, by cylinder*); so 3 mended brings 014
to a few tenths a minute, not by itself to the zero of *When S3
closes* (*reasoned*; whether that residue is 4's own or the common
part's tail is not known).

**Re-read 14/12, the spark series** (`70`–`73`; S1, *The spark series
read*) — **the order unchanged** (*agreed with the owner*, 14/12):
H13's slow-burn form for 3 is settled against (`refuted.md`
C37), which leaves B2 its dilution form beside H1's and moves neither;
list A's common part followed the spark on all four, weakly for A2.
`changecheck.py score`: H0 4 as predicted; H1 3 as predicted, 8 not
shown; H8 1 and 1 not shown; H11 3, 1 against, 1 not shown; H13 1
against, 6 not shown, 2 not read (its one "against", `71`'s weak strokes
falling, a single capture, the curve read whole instead); H22 2 and 1
not shown; H23 3, 1 not shown, 1 not read; H24 1 against, 2 not shown.

**Re-read 14/12 midday, `ecu7`** (`74`; S1, *`74`, the steep spark,
read*) — **the order unchanged** (a proposal; nothing in it moves a
place): H1's `floor_d3=` read against (3's floor −9.4 % against the
original's −6.9), its first "against" — but the image that lowered it
multiplied every cylinder's weak strokes by over-correcting from cycle
to cycle, and the floor counts 3's; not a reading of 3's valve. The
fast band and the seat are the governor's, list A's A3 (H8) at most —
an image's, gone with it. `changecheck.py score`: H1 now 3 as
predicted, 1 against, 8 not shown.

**Re-read 14/12 evening, `ecu8`** (`75`; S1, *`75`, the idle at 860
rpm, read*) — **the order unchanged** (a proposal; nothing in it moves
a place): the prediction met but the advance, listed under no
hypothesis; nothing on 3 predicted; 3's floor a little deeper and 4
lower on one drive, watched. `changecheck.py score` unchanged for the
hypotheses.

**Re-read 14/12 night, the series cylinder by cylinder** (`67`–`75`;
S1, *The spark series, cylinder by cylinder*; *the owner's question*:
what is being missed) — **the order unchanged** (nothing in it moves
a place): 3's floor is flat against every yardstick, so
C37 stands; the late spark parted the others, 2 over and 4 under —
no hypothesis's prediction and not the deposit's order, so A2's "weakly
for" of the same day does not hold by cylinder; 3's floor has now lost
the fuel, the spark, the charge and the idle speed as levers, which
reads for a cylinder short of mixture at the spark and so, within B1,
for the valve late onto its seat over the seat that dilutes
(*reasoned*). **B1's opening wording changed to that form the same
night** (*agreed with the owner*; the wording of 17/11 is quoted in
the cell); **2 over and 4 under is not a symptom** (*the owner's
decision*). `changecheck.py score` not run again: no capture added.

**Re-read 14/12 night, an independent review** (*the owner's
decision*: "as the review proposes") — **H4 from B4 to B2, as the
injector's drive at 3; H13 and H20 one place down; list A unchanged.**
Why (the review's argument, taken): the injector swap of 17/11
(`refuted.md` C29) moved the injector and left its wire, the ECU's
output stage and the air round the nozzle with cylinder 3; the 10/12
argument against — the lambda controller's mean unmoved as 3 goes from
its swell to level — weighs a steady fuel shortfall and little against
short drop-outs of one injection, which a single wide-band mean barely
sees; and the scope that settles it, injector 3's current against 2's
warm and running through a swell, comes before anything at the head.
H1 stays first; its "about 72 %" in `roi-plan.md` has no calibrated
basis (the review), and is read as an order, not odds.

**Re-read 15/12, the fuel factor series** (`76`–`78`; S1, *The fuel
factor series, read by pair*) — **lists B and A merged into one** (*the owner's
request*, 15/12 night: one symptom read cylinder by cylinder;
proposed by the cloud, *agreed with the owner* 15/12). What the series says: **3 answers fuel at the factory's idle** —
three warm stops with 3 fed (+3.8 to +11 % after the loop) and no
swell, pair 2/3 at 1.5–3.5 weak strokes per 1000 against 2.5–15, and
3 the weak one on none of them whichever naming (`cylscan.py`'s floor
−0.8 to +0.7 % against the original's −6.9; turned by 360°, 3 the
strongest) — which is what `fuel3`'s prediction gave **H4 and against
H1's charge-loss form** (`floor_d3=@H1` missed, and missed on either
naming; `predictions.csv`); more fuel also makes up for a weak
ignition, a local mixture or residual gas, so it is no proof of fuel
short at the valve (an independent review, 15/12);
**and the cylinder of 1/4 left without the factory's share goes weak**
(read by the small scatter; `cylscan.py`'s names read 4 as weak
whatever it is fed). **A response to fuel says a cylinder burns
close to its lean limit at this idle, not why**: a deposit that holds
fuel or residual gas at a valve (H13), a drive that gives 3 less than
it asks (H4), a runner that gets less mixture (the factory's own
end-cylinder correction exists for 1 and 4) read the same.
`changecheck.py score` after `76`–`78`: H1 3 as predicted, 2 against
(`74`'s floor and `76`'s), 8 not shown; H4 2 as predicted; H13 1
against, 6 not shown, 2 not read; H0 4 as predicted. *The fuel factor's
recipes moved the unrest between the pairs: `fuel3` from 2/3 to 1/4,
`fuel13` and `fuel34` part of it back* (this said "fuel3 mended 3 and
took 1 down", the naming of 15/12 night, until the series was read by
pair).

**One list, read cylinder by cylinder** (since 15/12, *agreed with the
owner*; it replaces lists B and A, whose rows stay below as each
hypothesis's evidence). The symptom: **each
cylinder's margin of stable combustion at the factory's idle**, spent
first where the mixture is leanest — 3 most (its floor and swells,
85 % of 014 on the original), the unfed one of 1/4 next (on the
fuel images), 2 least (never the weak one through `76`–`78`) — **but
`79`** (`fuel134`, 15/12 midday, named by the cut of 4) **gave 2 5.5 %
less fuel than the mean and 2 was the weak one for half the stop**:
2's margin is a few per cent as well, not large (S1, *`fuel134`
read*). Read with the owner before the order moves; nothing reordered.

| rank | hypothesis | what it explains, cylinder by cylinder | against | the next reading |
|---|---|---|---|---|
| 1 | **H13** deposits, each cylinder in its own measure | 3 and 4 the dirtiest (the borescope's 3 > 4 > 2 > 1) and the two most fuel-sensitive; a fuel response on 3 and on 1/4; 032's negative idle cell (CARB's case: one valve's deposit, the probe over-reading, the loop leaning all four); the common part as the kernel's scatter at a lean margin | `58`'s 32 level minutes; the hydrogen clean and the cleaners moved nothing; the valve backs only lacquered; causality perhaps the other way | `fuel134` read (`79`: 1 and 4 need their share together, 2 at −5.5 % and 3 at +1.8 % at their margins — the margin, not the cause); Step 3's soak of 3 and 4, a leak-down before it, both read on the original |
| 2 | **H1** a valve of 3 that does not seat cleanly — the seat's dilution form first since 15/12 | 3's floor and swells as one moving fault | **its charge-loss form predicted 3 unmoved by fuel; 3 weak on none of `76`–`78`**, whichever naming; a seat's dilution form fits a fuel response (more fuel makes up for a diluted charge) | the warm leak-down with 3 twice (item 9) |
| 3 | **H4** the injector's drive at 3 | 3 answers fuel, its swells gone with +3.8 % | explains 3 alone, not 1/4's need; the supply steady through swells; fuel answers a dilution as well (down to third 15/12, *the owner*) | the scope on injector 3 against 2 through a swell, on the original |
| 4 | **H0** the margin is this engine's at the factory's idle | the factory's own end-cylinder factor; 2 the strongest on `76`–`78`, **the weakest on `79` at −5.5 %** — every cylinder's margin a few per cent of fuel; the common part flat since 24/9 | 014 far above VW's 0–5 on the original | 014 on a healthy AQY |
| 5 | **H20** coolant into 3 | one cylinder, at idle | nothing in it answers fuel | as before |
| 6–11 | **H8**, **H7**, **H2**, **H18**, **H22**, **H23** | all four alike, the governor, the rail, a leak, oil at the stems, the supply, the throttle model | none of them parts the cylinders as the fuel did | as in their rows below |

**The evidence, hypothesis by hypothesis — list B until 15/12** (one
cylinder, what makes 3 worse than the rest; its B ranks are history,
the rank is the one list's above):

| rank | hypothesis | why here | what settles it |
|---|---|---|---|
| B1 | **H1** a valve of 3 that does not close cleanly — a stem, a seat, last a tappet | **A valve of 3 late onto its seat — a stem dragging in its guide, or deposit at the seat's edge, pressed home as the pressure rises — losing charge in the compression rather than diluting at the idle's vacuum** (*agreed with the owner*, 14/12 night; until then "a seat on 3 that fouls at idle and burns itself clean, diluting at the idle's vacuum rather than losing compression"): 3's floor is an amount, not a share, that neither the mixture's mean nor the spark moves, and the swell is the same valve seating worse (with H13; S1, *The swell's shape*) — 3 is within 1–3 % of 2 at full load (*Off idle*), where the pressure seats it at once; the port photos show crust broken round 3's inlet seat (*the owner's reading*, 7/11). Against the lifter: no once-per-cycle tick at 3's place on the cam cover (15/11) and S22's tick at its usual size (12/11); a seat that leaks need not tick. **17/11**: with the joint and the injector cleared, the first of B. **17/11, the fourth research**: for the dilution form — 3 gains more from the governor's spark (a later burn), the swell survives a warm engine-off, INA's warm exhaust seat that "sucks in exhaust gas", Mercedes' one leaking seat with no code; against the lifter, whose pump-up runs the swell's course backwards (INA); against in part, the cold fast idle levels 3 within a minute **10/12, the review**: 3's deficit comes and goes with the mixture's mean unmoved (S1, *Thirty-two minutes level*) — what a valve that seats better and worse gives, and not a fuel fault; the forms in order: deposit on a seat or a stem dragging in its guide (S18, 18/10: a valve of 3 hung outright, `refuted.md` D10), a tappet last **10/12 evening, the level states** (S1, *What the level states tell apart*): 3 level for minutes after every fall and 32 minutes on `58` — a fixed fault cannot, so the moving forms (deposit at a seat's edge, a stem) up, a burnt or worn seat face down; floor and swell one mechanism **14/12, the spark series** (S1, *The spark series read*): 3's floor flat over 14° of spark and 25 % of charge — a dilution's slope (−0.08 a degree) inside its error, but flat is too; for, weakly, by ruling out the slow burn beside it **14/12 night, cylinder by cylinder** (S1): flat against 1 alone and with each image's own spread as well; with the fuel (10/12) and the burn's speed both out, 3 is short of mixture at the spark — which reads for the form that loses charge in the compression (a valve late onto its seat, a stem dragging; S18's kind) over the one that dilutes, a diluent slowing the flame as well (*reasoned*, not measured) | item 9: the warm leak-down with 3 twice, the engine switched off in a swell, at the tester's lowest pressure first (14/12 night); the stethoscope above 3, hot; VW's tappet check (*Kept for later*, 9); the session and what comes before it by return, `roi-plan.md` |
| B2 | **H4** the injector's drive at 3 — the loom, the ECU's output, the mixture at the nozzle | 3's deficit is an amount at a small charge, not a share — what an injector opening late through a raised resistance gives; the wiring is what stays with the cylinder through a change of injectors. Against: the supply steady through a whole stop, no step at a swell (004, 15/11); a wire has no reason to swell and mend, so the floor at most; the spark side against, 3 level at full load. **17/11, the fourth research**: weakly against, the enriched cold idle worse at matched load than the warm **10/12, the review: last of B** — the lambda controller's mean does not step when 3 goes from −14…−19 % to level (`58`: −0.49 → −0.37 %, about 3 % expected of fuel short on 3) nor through `65`'s swell, and the floor itself comes and goes; a wire can do neither (S1, *Thirty-two minutes level*) **14/12 night, an independent review: up to B2** — the swell and level states argue against a fixed fault in the wire, not against a drive that fails now and then; the injector swap cleared the injector, not its wire, its ECU output or the air round its nozzle; a single mean is little evidence against brief drop-outs of one injection | **6m, 17/11**: each injector 16.0–16.1 Ω, the supply side 0.2 Ω on every pair, flexing moved nothing — the coil and the supply cleared, cold and at rest. Left: the control wire to the ECU's pin 58 (*Kept for later*, 6n); injector 3's voltage and current against 4's, warm and running (the fourth research, 17/11), closer to the fault, dropped 26/11 night (*the owner*: 3's contact 2 not reached with the upper intake on); **not worth the ECU's plug off for the idle** (the review, 10/12; the owner decides). **First, with no spanner, `fuel3`** (14/12 night, `plan.md`): 3 alone given the ECU's per-cylinder fuel factor at +15.6 % — a 3 that mends is fuel-limited (this, or H7's local mixture), a 3 unmoved is not. **14/12 night, B2** (an independent review, *the owner's decision*): **injector 3's current against 2's on the scope, warm, running, through a swell and out of it** (`tools/injscope.py`, the LHT00SU1, a current clamp or the control wire through a divider; how it reaches 3's contact with the upper intake on is the step to plan) — a pulse that shortens, sags or drops when 3 worsens names this; the same pulse as 2's through a swell takes it off the list |
| B3 | **H13** deposits | Fits 3 by every measure: the borescope's most deposit on 3 (3 > 4 > 2 > 1), cold 4 weak beside it in that order; the clean of 9/11 took 3's swell for a day and left its floor, which a flake moved fits better than deposit regrown (SAE 2000-01-2858). Against: no cleaner and not the hydrogen moved 3's swell or the grade's mean (S1, *Before and after each repair*); the deposit reads as a consequence as much as a cause. **Where it came from, perhaps** (16/11): the original cover gasket leaked onto the lower joint at 3 and 4 for at least ten years (*owner*), the order of the deposit (`refuted.md` C28, *Oil soaked into the joint*); **17/11**: the joint renewed and the swell as before, as a deposit laid by that oil would stay (*reasoned*). **17/11, the fourth research**: CARB's 2006 case of one cylinder's intake-valve deposit making it rich and the loop leaning all four — the sign of 032's idle cell, a point or two in size here. Read with H1 **10/12 evening** (S1, *What the level states tell apart*): the level states weigh against the chamber's hard deposit and a stuck ring as 3's floor (both fixed) and for the deposit that moves at a seat, H1's form **14/12, the spark series**: **its slow-burn form for 3 settled against** — 3's floor flat over 14° of spark where a burn 4.5° late would have moved it 0.4 points a degree (S1, *The spark series read*; `refuted.md` C37); the deposit holding a valve off, H1's dilution, stands **14/12 night**: at a late spark the cylinders part as 2 over and 4 under, not in the deposit's order — nothing for the deposit as what sets each cylinder's burn (S1, *The spark series, cylinder by cylinder*) | with H1, item 9's warm leak-down with 3 twice (*Kept for later*, 9); `plan.md` Step 3, repair A — the soak of 3's and 4's chambers and inlet ports (in the spring): 3's floor nearer zero, the swells fewer |
| B4 | **H20** coolant into 3 | Fits one cylinder at idle, where the cylinder's pressure is lowest, and the fading with load; plug 3 the cleanest of the 10/10 set (*the owner*, 4/11, weak). Against: the level holds (*owner*), no emulsion, no steam-cleaned crown in the photos; nothing in it fills and empties; **17/11**: 3 a little better, not worse, with the warmer coolant of the fan's cycle (weak) **10/12, the review: above H4** — steam is a diluent that leaves the mixture's mean where it is, as 3's deficit does; still weak, nothing in it comes and goes within a minute **10/12 evening**: weaker still — a weep under the coolant's steady warm pressure does not stop for 32 minutes (`58`) | the CO₂ test of the coolant (it can miss a small weep, 17/11); bubbles at the tank in the leak-down (*Kept for later*, 9); the system held at the cap's pressure and the borescope in 3 (a lead, 17/11) |

**The evidence, hypothesis by hypothesis — list A until 15/12** (the
common part, what makes every cylinder alike rougher; its A ranks are
history, the rank is the one list's above; the
small unevenness on all four, most of `IdleHealth`'s floor and nothing
014 counts):

**Every cylinder has a floor of its own** (18/11, *the owner's
reading*; S1, *Every cylinder at 3's floor and in its swell*). On 3's
floor, against the mean of 1, 2 and 4: **3 −9.7, 4 −4.4, 1 +1.6,
2 +2.8 %** of a stroke, and the stroke-to-stroke scatter 3 > 4 ≈ 1 > 2
— nearly the borescope's order of deposit (3 > 4 > 2 > 1). Only 3
swells. So the floors may be **one cause on all four in different
measure** — deposit everywhere, most on 3 and 4 — or a different thing
on each; part of 1's and 4's place is the crank wheel's. **Kept as two
lists** (*agreed with the owner*, 18/11): 3's swell, and what puts its
floor below the others' spread, is B; the spread itself, and the
scatter on all four, is A. *Proposed the same evening and dropped: a
list C for 3's floor apart from its swell — the floor reads as A's in
3's measure as much as B's.*

| rank | hypothesis | why here | what settles it |
|---|---|---|---|
| A1 | **H0** normal for this engine | A common part that no repair, day or drive has moved, and that answers only to the charge, is what an engine's own scatter looks like; a fixed fault reads the same, and no healthy AQY says which. Against: 014 far above VW's 0–5 — but that is 3's, list B. **17/11, the fourth research**: still no healthy M5.9.2 log found; it gains only as the belt loses | 014 on a healthy AQY, VCDS only (a capture is not obtainable) |
| A2 | **H13** deposits on all four, each in its own measure (the common part's form; *added 8/12 at the owner's question*) | **The borescope** (19–20/10): a thin layer on every crown, a crust on 4's bowl edge, 3's breaking up — ports and chambers **3 > 4 > 2 > 1**; **each cylinder's stroke-to-stroke scatter 3 > 4 ≈ 1 > 2** at every capture (S1, *Every stroke named*; `cylinders-share.csv`), and each its own floor on 3's floor (3 −9.7, 4 −4.4, 1 +1.6, 2 +2.8 %; 18/11) — nearly the deposit's order; nine years seldom above 3,000 rpm (*owner*), where deposit builds (*general*); the common part is the flame kernel's scatter at the lowest load, which the bottled gas's faster burn took nearly all of (9/11), and chamber deposit can slow and unsettle an early burn (*general*, not measured here). **Against**: no cleaner moved it — the DFI can, Liqui Moly, two 44K Platinum tanks, the hydrogen — flat at 2.6–3.2 rpm rms since 24/9 and flat with the date (S1, *From the beginning*); the inlet valves' backs carry only lacquer, so not the mixture's preparation at the valve; H0 reads the same. A cleaner too weak for the chamber's hard layer reads as both. **13/12, weakly against the slow-burn form**: Stage Z 4's 15–22 % stronger lever left the common part where it was, so it is more how much of a charge burns than when (S1, *What Stage Z 4 changed, measured*) — a deposit that only slows the early burn would have grown with the lever. **14/12, the spark series**: **the common part followed the spark** — −0.046 rpm rms a degree of advance, about +25 % from +9.8° to −4.4° while the lever grew some 2½ times: part of it the burn's timing or the edge of stability at a late spark, most of it not (S1, *The spark series read*); a deposit's slow early burn on all four, weakly for. **14/12 night, cylinder by cylinder**: the late spark roughened 4 by over a quarter, 1 by a fifth, 2 by a seventh and 3 by a twentieth — not the deposit's order (3 > 4 > 2 > 1), so the "weakly for" does not hold by cylinder (S1, *The spark series, cylinder by cylinder*). Its form for 3 is B2 | `plan.md` Step 3, repair A, in the spring — reaches list A only if 1 and 2 are soaked as well as 3 and 4: then `--expect common-@H13`, the scatter's order 3 > 4 ≈ 1 > 2 kept |
| A3 | **H8** throttle and idle control | The air and the idle regulation act on all four alike, and S12's wandering speed (S20 until 25/11) dates from this throttle (*owner*). Against: 055's two fields sum to the same correction at every warm idle (27/10), so a reset or the A/C gives no more air; the advance's scatter does not go with the common part (003, 12/11); 014 does not follow 055's learnt value (`refuted.md` C19); the regulator holds through 3's swells on 18 stops (15/11) | no test left for the idle; S12's wandering speed keeps it |
| A4 | **H7** the rail's pressure | A hot rail after a hot drive fits the time of the rough start, not its one cylinder; S19 fits it (shared with H16 until 17/11, `refuted.md` C30). Against: the regulator answers its reference (`refuted.md` C20); a high base pressure does not fit 032's positive part load; **17/11**: nor a return restriction, which would pull both cells negative (S19, *re-reckoned*); the common part is the same after high revs as after none; never gauged | a rail gauge (*Kept for later*, 8u): 2.5 bar at idle, 3.0 with the regulator's hose off, 2.0 or more ten minutes after switching off (`vcds.md`) |
| A5 | **H2** a leak ahead of the converter | Widened 10/11 to the zone between the probes (the joint, the flex, the plugged boss), which gives a lean rear probe at idle but not 032 or the dips; S2, S11 and S14's air; **27/11** S17's knock on the exhaust, the flex behind the manifold suspected (*owner*; weak, a rattle is not a leak). Against: the cold tailpipe and smoke tests found nothing; the visible manifold has no soot and no holes (31/10); 032's idle cell takes fuel away, where air ahead of the front probe would add it; the front loop holds through 3's swell; the rear probe's sinking was the old probe's; cannot pick a cylinder. Untested: a crack open only hot, the part under the heat shield | none planned (the warm tailpipe test dropped 15/11, *the owner*) |
| A6 | **H18** oil past the stem seals | All four alike: worse after idling, calm after a working drive; for one valve it is the swell's second reading (list B's matter, S1, *The swell's shape*). **For, 17/11**: a brown liquid stood round the backs of inlet valves 2, 3 and 4 with the manifold off, there before the wash (*owner*) — the first direct sight of oil at the valves, though the old joint left the same and it does not pick 3; **17/11 (`54`)**: the joint new and the swell as before, so the joint's oil was not it (`refuted.md` C28). Against: it does not grow with the time into a stop; **no blue smoke ever**, the plugs dry; **17/11**: 3 no worse in the first seconds after a coast-down, the deepest vacuum **10/12 evening**: the one-valve form on 3 weaker — the vacuum and the oil's supply are steady through `58`'s 32 level minutes | the oil level on the fresh oil (*Routine*, the oil level); the plugs at `plan.md` Step 3 (8v) |
| A7 | **H22** the ECU's supply below the injectors' | **Measured 27/11**: 004 about 0.5 V under fuse 32 with every consumer on, 0.1 V with a seat heater only; **5/12, after the earth point C and the battery's clamps: the same, about 0.5 V under the battery** — not that earth's, and 032 back at −4.7 on its third drive (7/12); the mechanism's size about 1–3 % of an idle pulse (*reasoned*), 15/11's logs not able to show it either way; the common part only through a fast flicker, against it the idle calmest with the loads on. Not the common part: S19's idle cell and S25 — a fixed over-allowed opening delay where the ECU sees less voltage than the injectors get (*reasoned*; the dead-time mechanism, HP Academy, SAE 2025-36-0174); 004 0.4–0.5 V under the battery with no load, 0.54–0.63 V more with main beam. Against: all four alike, not 3; whether M5.9.2 corrects from its supply pins not known; **Step 2's earth by the ECU (10/12): 004 holds at the pulls, 032 −3.1 from zero on the first drive** (as after 4/12's reset). Added last, *agreed with the owner*, 27/11 | 032's idle cell over the three drives after Step 2 (`plan.md`); the shared branch found and mended (*Kept for later*, 8af) another day |
| A8 | **H23** the ECU's throttle model against the throttle body of 2/10 (until 16/12: the air mass meter's connector or signal) | **The new meter of 24/9**: the engine is sensitive to the meter at idle through the governor's model (the old meter: b7 twice, the 0.8 Hz hunt 60 % larger, the dips doubled, the common part and 3 unmoved). Against: no flicker or drift on the bus, the same injection for all four; it cannot make 3 or the common part's scatter; 8ah (1/12) drowned its governor form in a lean misfire on all four; 8ae's renewed plug (2/12) moved neither the idle nor the idle's air or 032. **Two states since 3/11** (*Not one night*, *What the maxima follow*): eight of sixteen drives on the original map, all three since the garage, read 13–17 % low at full throttle while the car pulls the same — the reading low, not the air, by the outside air's density; **only with the throttle open**: part throttle reads alike, full throttle low at the same reading, the low state three times the smoother — not the wire, a wet loom or a damp ECU board (`refuted.md` C36), and not a learning still settling (1,960 km, the low state on the reflash's own day) (10/12 evening); not the weather, the plus, 8ae, the ECU's earth or its altitude factor; **Bosch's curves (the meter's research, 9/12): no plain loss on the signal's wire, earth or reference gives 4–6 % at idle with 13–17 % at a pull — the meter's own flow does** (the air at the sensor, a pull's pulsation, a layer on the film); **on the low drives 014 counts 4.5 a minute at the warm stop against 1.4**, 3 and the common part alike — a lead, holding its checks of 9/12 (S3); **G42 at the pulls the outside air's, in both states** (`step2`, 10/12: low for nine pulls, then high, on the same 7.5–10.5 °C; warm air at the meter settled, `refuted.md` C35); **not the warm-up**: the first pull high on nine drives and low on ten, and it turns both ways with no key-off (10/12); **nothing on the bus or in VCDS switches with it** but what the ECU reckons from the air, and at full throttle the low state's lambda loop stays closed and adds 6–22 % — the ECU's own probe finding more air than read (10/12); the throttle on its stop in both states, the loop opening on the load read, not the pedal (10/12). **A wet loom** (10/12): the meter's wires sound end to end at 8y; a leak between two wires, not measured, falls with every form on the voltage (10/12 evening), and the remap's nine high drives on the same loom stand against it; the wet loom stays H22's. **16/12 — the two states are the ECU's cap on the load, not the meter** (*The low state is the load's cap*; `refuted.md` C38): the load field at 99.5 % through the low pulls, the altitude factor that moves the cap learnt from the meter against a throttle model and standing at 0.60–0.78 since the throttle body of 2/10 (0.99 on 24/9); the meter sound at full throttle with the cap clear; **the idle's figures not following the factor** (17–20 captures), the 4.5 against 1.4 not holding on it. Added last, *at the owner's request*, 28/11 | the meter's inlet screen, the air box's putty and the filter's fit — a look, costs nothing, **not planned** (*the owner*, 9/12: no real effect, only 014 reads differently); **`alt1`**, 16/12: VCDS 014 006 003 on an ordinary captured drive (`plan.md` Part 1); the factor's readers **traced 16/12** — the idle air the one path into the warm idle; Step 4, the plug measured from behind, **dropped 16/12** (*the owner*); 032 at the end of drives; **proposed, not planned** (`roi-plan.md`): the two throttle bodies on the bench, the original back for one drive, a recipe that holds the factor up |

**More than one at once** (*the owner's point*, 12/10): each repair may help
only in part; a partial improvement is read as a share, not a miss.

### How the vacuum gauge is read

*General*, the classic readings; read the needle against itself. Read on
14–15/10 (H3): **steady at idle, a little higher at 2500** — no valve fault or
large leak the gauge can see.

| the needle | reading |
|---|---|
| steady at idle, rises a little at 2500 | no valve fault, no large leak |
| an occasional sharp flick at idle, gone at 2500 | the misfires themselves; names nothing |
| a regular flick every cycle | one valve that never seals |
| low and steady at idle, normal at 2500 | air in behind the throttle (H3) |
| low at idle and at 2500 alike | a late cam, or an exhaust restriction |
| a fast flutter, worse at 2500 | weak valve springs or worn guides |
| slow wandering at idle | mixture or idle control hunting (H8, H7) |

---

## The plan, the routine, and what is kept for later

**The steps by return, as a review reads them** (10/12, *the owner's
request*): `roi-plan.md` — a proposal beside this section, not part of
the plan.

**The order of work is `plan.md`**, and since 2/12 it holds only
confirmed steps (*the owner*): **the next image,
`fuel34b-adv8-swing6-throttle-gate-wot`** — the fuel factor on 3 and
4 at 134, misfire detection's load gate and the spark's
full-throttle corner — and its captured drive with VCDS 014 003 020
and 202 in the warm stop (17/12 evening; `plan.md` Part 1, *Next*);
`calm1`, no date; **Step 3, repair A —
the cleaner soaked in 3's and 4's chambers and inlet ports, the upper
intake off — with a BG EPR oil flush, in the spring** (*the owner*,
10/12 evening; Step 4, the air mass meter's plug measured from behind,
dropped 16/12), Step 3 read by a captured
drive by the protocol (Step 1, the belt, the pump and the alternator, done
8/12 and read on `63`; Step 2 on `66`). Everything
below is routine or kept for later; none of it is a step until the
owner puts it into the plan. The full steps of each item, as they stood
on 2/12, are in `git show fc201d5:docs/engine-health/plan.md`, under its
number.

**A higher idle was tried, 12/10, and does not help**: raised to 830 rpm
specified (VW's procedure, login 01283), 014 kept counting and `IdleHealth`
rose slightly; put back the same day (`refuted.md` D9).

### Routine — every drive and every session

- **The display after every drive with the MFD in**: each of its three
  pages photographed into its own album, the summary page above all
  (*the owner*, 25/11 and 29/11); read in every cloud session
  (`tools/displaylog.py`).
- **`IdleHealth` and `Misfires` only in the everyday state** — blower on
  1, one seat heater on 2, the lights on (*the owner*, 8/11) — at warm
  stops that come anyway (oil 95–100 °C, neutral, no throttle), with the
  oil temperature; any other state is named, and no stop is made or
  lengthened to read it; MisfAvg too whenever StartCrank shows a value.
  One state because every load on read calm every time and 014 counted
  nothing in it (*the owner*, 28/10); `Misfires` is an estimate of 014
  off the bus (`docs/firmware/can-decoding.md`, question 11).
- **The engine lamp**: **flashing** — ease off at once, stop where
  safe, engine off, into the chat (the ECU's converter-damage rate, the
  one real converter risk); **steady** — drive on, the memory read when
  VCDS is next connected. At any lamp the odometer, the tank's needle
  and the outside temperature into the chat, and 032 read before the
  code is cleared (8a: this ECU keeps no freeze frame).
- **Idle as the day brings it**: minutes are fine, hours are not — the
  idle's misfires heat the converter by tens of kelvin at most (S3,
  *What it costs the converter*); hours cost wear and fuel.
- **With VCDS connected**: **032 for 20 s at every session, read before
  any code is cleared** (8f; the clear resets it); on a logged drive 001
  in place of 055, and 014 always; the fault memory read and saved after
  every session and cleared by the owner by hand, never after a plain
  drive; **a code in the memory before a logged drive pauses it** until
  it is cleared or repaired (*the owner*, 11/11). **032 and 055 at the
  end of every drive** since 8ae (2/12; the earth point C's three
  drives done 7/12); a near-stall, a rough run or the amber ASR lamp
  means a terminal not home — engine off, the plug checked, the memory
  read.
- **A captured drive**, whenever the laptop rides along: VCDS 014
  always (020 and 033 on a drive with pulls), 032 and 055 before and
  after; two or three full-throttle pulls once the oil is at 90 °C; no
  injector cut (`tools/cylscan.py` names the cylinders); **"konec"**
  into the chat ends it; a stop of about five minutes when Claude asks
  for one; **"teď"** at once at a hard jerk at a crawl (S30) or the hopping
  at a light pedal (S12: only the time lets a capture be read at that
  moment).
- **The oil level about every 500 km** (6i; H18, S28): level ground, at
  least 5 minutes standing, the dipstick photographed with the
  odometer; any top-up in litres. A falling level reads oil burnt (H18)
  only once S28's leak is mended; a rising one is fuel in the oil
  (`refuted.md` C21). The readings: the top mark at 155,024 km (27/10),
  about 1 mm under on 26/11, about 2 mm under on 29/11 and 0.2 l added.

### Kept for later — by opportunity, or when a step asks for it

- **The catalyst's temperature** (*the owner*, 13/12): VCDS's
  reckoned catalyst temperature logged at a warm stop on one image of
  the spark series against another — the late spark heats the
  exhaust. **On this ECU only groups 034 and 046 carry it** (the
  label file, 13/12), both basic settings — the probe's ageing test at
  2,200–2,800 rpm and the converter test at 2,800–3,200 — and it is the
  ECU's modelled figure, not a sensor; there is no idle reading of it.
  So it is read by the owner, in neutral at the test's speed, the same
  way on two images (Claude starts no basic setting, *Sessions at the
  car*); whether the model counts the spark at all is not known.
  *Reasoned*, given at the car: 8 steps later the catalyst some 30–70 K
  warmer at idle.

- **9, by what the belt leaves** (H1, H13, H20, list B): a CO₂ test of
  the coolant; a stethoscope on the cam cover above 3 and 4, hot, at
  idle and at about 2,400 rpm in neutral; **one garage session with the
  upper intake off, straight after a drive** — a leak-down on all four
  (3 twice, two turns apart, at the tester's lowest pressure first,
  14/12 night; the engine switched off in a swell, *agreed with the
  owner*, 12/11), a warm compression test, and VW's
  tappet check under the cam cover; a generic OBD-II read (modes 02 and
  06) after a stored P030x. Further off: a running in-cylinder pressure
  trace on 3, and the secondary ignition lead by lead. **No head off**
  (*the owner*, 4/11, leaning): a seat named by the leak-down most
  likely closes S1 as acceptable, cause known.
- **8af, the ECU's supply branch** (S25, H22; *the owner*, 27/11): with
  every consumer on and the black lead on the battery's plus, fuses 12,
  9, 25, 26, 20, 21, 28, 10, 29 and 32 mapped (those that sag with 10
  and 29 share their feed); on the minus, bare metal on the body and on
  the block; the flicker fuse against fuse with the LHT00SU1 (GND on
  32's pad, 1ACH on 10's then 29's, 10 kΩ in each lead, nothing else
  joining the laptop to the car). Why: 2c (27/11) put 10 and 29
  0.3–0.4 V under 32 with every consumer on and the fuse holder at
  20–40 mV, so the loss lies in a feed the ECU's fuses share with the
  lights (S25). **The owner's intention**, the date not set: the fuse
  holder on the battery (`1C0 937 549 A`), the main positive cable and
  the cable to the alternator renewed, then 2c again and a captured
  drive; **narrowed 8/12 evening** (*the owner*): perhaps only **two
  cables made by himself — alternator to battery, and battery to the
  cabin's fuse box** (the main cable likely as old; the chafed piece at
  the battery is inside 27/11's 20–40 mV to the holder's outputs, so
  any loss lies after the holder), 25 mm² copper
  (4 AWG is about 21 mm²), crimped rings, the existing fuse holder kept;
  read before and after with every consumer on, main beam included:
  the alternator's B+ to the battery's plus, the battery's plus to the
  cabin box's feed, and to fuses 10 and 29; its prediction, written 27/11: `--expect a032_idle_after+@H22
  grade=@H22 b7=@H22`.
- **8u, the fuel pressure** (H7; *the owner*, 15/11): a gauge with a
  shut-off tap at the rail's supply joint; from the cold start to the
  fan, three warm minutes untouched, the regulator's hose off and on, a
  blip, and engine off at once, after one minute and after ten. VW: 2.5
  bar at idle, 3.0 with the hose off, 2.0 or more ten minutes after
  switching off (`vcds.md`).
- **8v, the plugs at their next change** (H18): the four old ones
  photographed close on their firing ends in firing order, plug 3
  beside the others — **rides with `plan.md` Step 3**, where they come
  out anyway (10/12 evening).
- **8w, the cylinder 4 knock window** (S4, S5, H5; *the owner*, 15/11):
  G66's connector looked into and its bolt torqued to VW's figure; 020
  logged with 014 through a warm stop of ten minutes or more, for 4's
  spells. Its exhaust part (S17) was asked of the garage at Step 1,
  which found nothing else (8/12).
- **8ag, the breather test** (`lambda-adaptation.md` M1; *the owner*,
  28/11): after a short cold drive, warm, VCDS 001 and 032 logging, the
  breather hose's cuff off the intake hose behind the meter (the port
  closed, the hose's end open in the bay), a minute each way, twice;
  whether the hose's end smells of fuel. Never on the day of another
  change.
- **6n, the injector circuits to the ECU** (H4): the ECU's 80-pin plug
  off (032 and 055 read first), contact 2 of each injector's connector
  to pins 73 (1), 80 (2), 58 (3) and 65 (4) through one extension lead
  whose own resistance is taken off — three alike and one higher names
  the joint; the probes' wires to the ECU the same time. **10/12, the
  review**: the mixture does not move with 3's deficit (S1,
  *Thirty-two minutes level*), so for the idle this reads nothing
  that could explain 3 (`roi-plan.md`).
- **6r, the scope on G28 and G40** (H4; H24's until it was settled 8/12, `refuted.md` C34; *the owner*, 17/11): the
  cam's phase against the crank's wheel, 30 s of warm idle — the belt
  renewed 8/12 without it, so a reading of the new belt only; the LHT00SU1 under sigrok through
  the breadboard divider (ratio 10.94), run by `tools/injscope.py`.
  Injector 3 against 4 on the scope dropped 26/11 night (3's contact 2
  not reached with the upper intake on).
- **6s, the valves' carbon, GM's way** — moved into `plan.md` as Step
  3 (*the owner*, 8/12 evening), then **replaced there by repair A**,
  the soak through the plug holes and the runners with the upper intake
  off (*the owner*, 10/12 evening; `roi-plan.md`). GM's drawing-in
  through a vacuum hose is no longer planned.
- **7, the high-voltage side in the dark** (H4; `refuted.md` C24), only
  if Claude asks: a damp evening, a warm idle, the lights off, the
  leads and the coil watched for a glow, then a fine mist one lead at a
  time.
- **8e's checks when the car is next up** (H2; `refuted.md` C26): both
  probes' harness followed towards the ECU and every earth point met on
  the way (tight, clean, photographed); whether either new probe turns
  further at its fitting effort; if P0137 returns, the signal wire for
  continuity and a leak to earth with the plug off. **Nothing sprayed or
  greased into either probe's connector, and the probe's own lead never
  sealed airtight**: the probe takes its reference air along it
  (`refuted.md` D13).
