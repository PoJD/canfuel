# Engine health — the planned fixes, in order

**Part 1 is what to do, in order, with no explanation.** It is what goes
to the car. **Part 2 is why, and how the results are read.** Keep it that
way (*owner's decision, 8/10/2026*). An instruction goes in Part 1 and its
reason in Part 2, never mixed. Why each step exists at all lives in
`open.md`; what was done lives in `vehicle-history.md` and `idle-log.md`.
**A step that is done is removed from both parts in the commit that
records it**, and the file is deleted when it is empty.

**Only confirmed steps** (*the owner*, 2/12/2026): the routine of every
drive and every VCDS session, and every test kept "by opportunity" or
"one day", live in `open.md`, *The plan, the routine, and what is kept for later*.
The plan as it stood before that, every item with its full steps:
`git show fc201d5:docs/engine-health/plan.md`; before the condensing of
20/10, `git show d327332:docs/engine-health/plan.md`.

---

# Part 1 — what to do

## Next — the image `fuel34b-adv8-swing6-throttle-gate-wot`

Confirmed by the owner, 17/12 evening, and again that night after the
audit's A011: the spark's full-throttle corner stays in this image —
**and on his word after that, moved onto the columns of load the
pulls read** (Part 2, *The spark at the top*); no further drive on
the image in the ECU is asked for first.
1. **Build and verify on the laptop** (`--recipe
   fuel34b-adv8-swing6-throttle-gate-wot`, **218 cells from the
   original, SHA-256 `e16cf98e…3d82`** — *not* `f9f57f23…d5fc`, the
   corner as first built, which was never written), the write over
   the image in the ECU, 098 by hand.
2. **Before the start: 032 055 204 for 20 s and the fault memory.**
3. **The captured drive by the protocol. On the way out VCDS 014 003
   204** and **the crank wheel relearned**: in 4th or 5th from about
   2,700 to under 1,500 rpm, no pedal, no clutch, no brake, a few
   times — **until 204.1 shows a 1 as its fifth digit from the right**
   (`xxx1xxxx`; the session says when).
4. **From then to the end of the warm stop the engine is not switched
   off**, and VCDS logs **014 003 020**.
5. **Five full-throttle pulls in 3rd from about 3,000 rpm**, the oil
   at 90 °C or over, where it is safe: **three to 6,000 rpm, two
   carried on to about 6,300**. **A pull is lifted at once if the
   engine is heard to pink**, and no more are made on that drive.
6. **The warm stop of 25 minutes**, then **202 203 204 for two
   minutes** — the engine left idling and nothing touched from the
   stop's first minute to the end of those two. No injector is
   unplugged.
7. 032 055 006 for 20 s and the fault memory at the end.
8. **020 rides with the pulls of every captured drive on this image**
   until two drives have read the rule (Part 2, *The spark at the
   top*).
9. **020 with the pulls once more on the first captured drive at
   about 20 °C outside or over.**

## Every captured drive with a warm stop from now on — 202 in place of the cut

1. **In the warm stop, after its 25 minutes, the capture running:
   VCDS 202 203 204 for two minutes** (`--groups 202 203 204
   --seconds 120`), then the drive's groups again. **The engine left
   idling and nothing touched from the stop's first minute to the end
   of those two. No injector is unplugged.**
2. A cut of 4 is asked for only if the cloud session says 202 named
   nothing on that drive.

## Until it is written — the image in the ECU

`fuel134-adv8-swing6-throttle.bin` stays until the next image goes on.
1. **The MFD back in**; after each drive its pages photographed into
   the display's album, as before.
2. **Cylinder 2 is watched** (Part 2, *Which image stays*, *Cylinder
   2*): the fault memory read at each session, **any return of P0302
   said to him at once, the lamp lit or not**; a cylinder is named
   only in a run that a cut or 202 names (A008.3).

## Later, no date — `calm1`, a gentle drive and a long stop

The laptop session, the MFD out:
1. 032 and 055 for 20 s and the fault memory, cold, before the start.
2. The USBtin capture from before the ignition, **VCDS 014 001 003
   throughout**.
3. **A gentle drive, never above 3,000 rpm, no pulls**, until the oil
   reads 85 °C.
4. **A warm stop of at least 25 minutes** in the everyday state, the
   A/C off, the parking brake on, nothing touched.
5. 032 and 055 for 20 s and the fault memory at the end.

## Step 3 — repair A: the cleaner soaked in 3's and 4's chambers and inlet ports, the upper intake off

**In the spring** (*the owner*, 10/12), **the oil flushed
with BG EPR the same day**; half a day for each cylinder soaked. The
cleaner's label wins on the product's own limits.
1. **Before**: 032 and 055 for 20 s, cold.
2. A drive of 20 minutes or more; then, the engine still warm, **the
   upper intake off** at once, the runners' mouths covered.
3. **The injectors' connectors and the coil's plug unplugged**.
4. **The plugs out in firing order and photographed** close on their
   firing ends, plug 3 beside the others; the holes covered.
5. **Cylinder 3**: the crank turned by hand, the engine's way, at the
   crank bolt — **never backwards** — until 3's piston is at the top
   **on compression**: a finger on 3's plug hole feels the air pushed
   out, then a wooden skewer in the hole rises to its highest.
   - **The chamber**: the cleaner poured through 3's plug hole **until
     it stands at the plug's thread** (about 50 ml); the amount noted.
   - After the first interval, the amount needed to top it back up to
     the thread noted, and **whether any has come out into 3's inlet
     port**.
   - **The inlet port**: then the cleaner poured down runner 3 onto the
     closed inlet valve, **only until it covers the valve's back**.
   - **Left for the label's time**, the chamber topped up to the thread
     and each top-up noted.
   - **Out**: the port and the chamber drawn empty with a syringe and a
     hose, **each round into a clear jar of its own**, labelled, and
     photographed against white paper.
   - **Again** while what comes out is visibly darker than the fresh
     cleaner, at most four rounds a cylinder.
6. **Cylinder 4 the same way**, its piston at the top on compression
   (half a turn of the crank on from 3's, the engine's way), **only once
   3 is drawn empty**.
7. **Cylinders 1 and 2 the same way only if the day allows**, each a
   round of its own; never two cylinders filled at once.
8. **At the very end, before anything is started**: every plug still
   out, **2–3 ml of engine oil into each soaked cylinder**, rags over
   the holes, the crank turned two turns by hand — if it stops hard,
   liquid is left: drawn out again, never forced — then the starter
   for a few seconds, the injectors and the coil still unplugged,
   goggles on. **No liquid may be left in a cylinder.**
9. The plugs in, the connectors on, **the upper intake on with a new
   gasket**.
10. Started (smoke is expected), idled two minutes, then **a brisk
    drive of 20 minutes or more**, the revs used.
11. **The oil flushed with BG EPR and changed, as on 26/10**: two cans,
    each run 30 minutes at about 1,250 rpm, drained hot, a Bosch filter
    between; then the VW filter, a new VW drain plug at about 30 Nm and
    the oil, about 4 l.
12. **055 and the fault memory** (`--groups 032 055 --seconds 20`): 055
    outside ±1.50 g/s → a warm standing idle, nothing touched, until it
    is back inside (26/10: about 13 minutes); the codes cleared only
    after that reading.
13. **A captured drive by the protocol** (below), another day.
14. The top-ups, the plugs' photographs and the jars' photographs into
    the chat.

## The protocol after every change

One captured drive, the laptop session, the MFD out (*the owner*,
29/11):
1. 032 and 055 for 20 s and the fault memory, cold, before the start.
2. The USBtin capture from before the ignition, **VCDS 014 001 003
   throughout** unless the step names other groups.
3. A drive of at least 20 minutes to oil 90 °C, with a motorway stretch
   and **three to five full-throttle pulls in 3rd or 4th** to about
   5,500 rpm, where it is safe.
4. **A warm stop of at least 25 minutes** in the everyday state, the
   A/C off, the parking brake on, nothing touched.
5. 032 and 055 for 20 s and the fault memory at the end.

---

# Part 2 — why, and how it is read

## The rule — the owner's decision, 27/9/2026, amended 18/10/2026

**The idle comes first**: the unsettled idle (S1) and the misfires 014
counts at idle (S3). **Fix, then look**: each step is a repair, and the
only readings taken are the ones that decide the next step. **Idle
solved → stop and record** (`open.md`, *When S3 closes*; S1 closes with
it since 26/11 night; each drive with the air mass meter's state beside
it, from a few pulls, *the owner*, 9/12). `open.md`'s tests are reference, **not a to-do
list**; what goes into this plan is the owner's choice. Run the engine
as the day needs it: the idle's misfires heat the converter by tens of
kelvin at most (`open.md` S3, *What it costs the converter*).

## The captured drives with nothing changed — why, and how they are read

**Since 10/12** (*the owner*): `first1` done (`65`); Step 2 came after
it and `first2`'s groups rode on its captured drive (`step2`, `66`,
read 10/12); Step 2's reset ends the reading of the garage's reset
below, and the drives after Step 2 read 032's idle cell back in its
band (−6.3 after the fourth, −5.5 after the fifth, 10/12;
`refuted.md` C27); `first3` (014 003 020) **left the plan 17/12**:
the low state it was to log 020 in was the cap on the load, gone with
the throttle model's fit, and 020 now rides with the next image's
pulls (*The spark at the top*). What follows is the reading as written for the
three.

**The owner's decision** (8/12 evening, after Step 1's drive): the MFD
stays out and a few drives are captured before anything else is
touched — **032's idle cell has not gone back to its usual band since
the earth point C and the garage** (8/12: −1.6 cold, −0.8, −1.6;
`lambda-adaptation.md`), and **the idle is watched more closely** with
the belt settled (`refuted.md` C34). The first of them came the same
evening, after the owner cleaned and sealed the throttle body's plug,
and read that as well (`changecheck.py check 65 --record "throttle
plug"`: H0's `common=` and `grade=` met, H8's `hunt_rpm-` not shown —
no effect, as the owner expected). **Nothing else is changed, so
nothing is predicted.**

**How they are read** (`first1` read 8/12 night, `65`):
- **032's idle cell, drive by drive**, with that day's cold starts, the
  minutes of oil above 90 °C, the last warm idle's length and the
  outside temperature (`lambda-adaptation.md` T2). **Back to −4 to −9
  within these drives**: 8/12 was the garage's reset relearning, as on
  1/12 and 5–7/12. **Above C27's band (−3.9 to −9.4 since 16/11 but
  25/11's −1.6) at the end of all three**: the causes are read again
  with the owner, the new alternator first (13.56 V where the old one
  gave 12.72; M3, H22), the earth point C second. *`first1`*: −1.6 cold
  → −2.3 after 43 minutes of oil above 90 °C and a 28.7-minute stop.
- **The idle**, each capture through the whole cloud reading
  (`changecheck.py check`, `cylscan.py`, `cylshare.py`) against every
  capture since 24/9: the common part and the grade (H0); 3's floor and
  swells, **the time in swells read raw** — since the sixth research
  (9/12) nothing measured predicts it, the day's temperature and the
  high revs before the stop included (`open.md` S1, *From the
  beginning*); 014 by cylinder, pooled over 30 days.
- **Figures nobody predicted, watched until a second drive repeats
  them**: after Step 1's drive, the full-throttle air low (442 and
  439 mg) — **repeated on `first1`** (418 mg, b7 157), so it counts
  (`open.md` H23, *Not one night*); `step2` low for its first nine
  pulls and high from its tenth (03:15), so **read pull by pull**
  (`changecheck.py check` prints `wot_pulls`, 10/12); the
  spark's gain on `64` and the stroke-to-stroke coupling — back in
  their ranges on `first1`, not repeated. From `first1`: **4's level at
  the warm stop +8.2 %**, above every capture since 24/9 — **not
  repeated on `step2`** (+1.5 %); **014's load 33.5 %**, the highest —
  part of S3, not a symptom of its own (*the owner*, 9/12); back to
  28.9 after Step 2's reset (`open.md` S3). From `step2`: **1 at −10 to
  −14 % for the first two minutes of the stop after the pulls**, and
  **3 less 2 at a light pedal −27 %**, below every capture (`open.md`
  S1, *After high revs*).
- **The groups of `first2` and `first3`** (*the owner*, 9/12): VCDS
  logs three groups at once, so 001 gives way — to 004 on one drive and
  to 020 on the other — and the pulls are asked of both so that the
  groups have something to read. **004 at each pull**: the ECU's supply
  as it reads it (does the supply or the ECU's earth sag at a pull, and
  alike in the meter's two states; `open.md` H23, *Not the ECU's
  earth either*) and **G42, the air's temperature at the meter** (the
  same in both states, as expected — the air box draws from the front
  by the driver's headlight, nothing from the exhaust manifold, *the
  owner*, 9/12 — leaves the meter's reading at fault; markedly warmer
  air at the low state's pulls would reopen the intake; `open.md` H23,
  *The intake's temperature*). **020 at each pull**: does the low
  state retard more above 5,300 rpm (`open.md` S4, *Against the meter's
  two states*; none logged from 2/12 to the drive home of 10/12, all of its pulls high). Each read against the drive's
  own state, from b7 at full throttle; **nothing predicted** — nothing
  is changed and the state switches by itself. What the two drives
  lose: 001's lambda controller (`changecheck.py`'s `lambda` and
  `lambda_sd` blank for them). **`first2`'s, read on `step2`** (`66`,
  10/12, low for nine pulls, then high): 004 13.37–13.86 V at the pulls
  against 13.79 at part load, the same in both states — no sag; G42
  7.5–10.5 °C, the outside air's, in both states — **the warm intake
  settled** (`refuted.md` C35).
- **The display** is out, so these drives have no 0x606; the captures
  read the same figures from the raw frames (`idledips.py`).

## `fuel34b` — the four cylinders by pair: confirmed 17/12 evening (*the owner*), with the spark at the top

*For the owner's question after `85`: a way to level the cylinders at
the idle, without 3's swells and without 2's dropouts; the recipe to
carry misfire detection's load gate. Proposed 17/12; **confirmed by
him that evening as the next step, the spark's full-throttle corner
in the same image** (*The spark at the top*, below; Part 1, *Next*).
His question with it — was this not tried already? **Its split was,
once, at the full step**: `fuel34` (`78`, 15/12), 138 on 3 and 4 on
the original's spark and swing, read without a cut; this one is three
fifths of that step, for the reason under *Why this one*.*

**What the images say, read together** (`open.md` S1, *The four
against their fuel*): a pair's level follows the pair's fuel — about
3 to 3.5 points for a per cent — and **2's −12 % is pair 2/3's
shortage against pair 1/4** (3.7 % of fuel on every 138 image),
sitting on 2 since `82` and on 3 before; the pairs stood level on the
one image that fed them alike, `fuel34` (`78`), where pair 2/3 was
its calmest (2.1 weak strokes a thousand, no swell) and the cost fell
on 1, 7.5 % under 4 (−9.7 %, pair 1/4 7.0). Levelled, the four would
take about 1 −1, 4 +1, 3 +3, 2 −3 % after the loop: three numbers,
and the mask with its one map has one.

**The image**: `fuel34b-adv8-swing6-throttle-gate` — today's image
with **the factor on 3 and 4 alone (mask `06`) at 134** and the gate's
two cells; against today's 18 cells differ (the mask, sixteen fuel
cells 138 → 134, and the gate's two less — 199 cells from the
original, SHA-256 `cf9e15fc…a434`, built and verified in the cloud
17/12 with its test). After the loop **3 and 4 +2.3 %, 1 and 2
−2.3 %**:

| | 1 | 3 | 4 | 2 |
|---|---|---|---|---|
| today, 138 on 1, 3, 4 | +1.8 | +1.8 | +1.8 | −5.5 |
| **the next image, 134 on 3, 4** | **−2.3** | **+2.3** | **+2.3** | **−2.3** |
| `fuel34` (`78`), 138 on 3, 4 | −3.8 | +3.8 | +3.8 | −3.8 |
| levelled, by the model | −1 | +3 | +1 | −3 |

**Why this one**: the pairs fed alike, which is what took the pair's
shortage off 2/3 on `78`; **3 above today's +1.8 %**, so nothing is
taken from what keeps it off its swells; 2 back from −5.5 to −2.3 %,
inside the −3.8 % where it held on `77` and `78`; and 1 — the
strongest of the four on every image, +8 to +12 % — pays three fifths
of what it paid on `78`. **134 and not 132 or 133**: the code keeps
2 × floor(m / 2), so 133 runs as 132; 132 (±1.5 %) is the flattest by
the model (all within ±3 points) but puts 3 under today's fuel, and
his condition is 3. **Not 138 on 3 and 4 again**: `78` showed 1 the
weak one at −3.8 %.

**What it cannot do**: it moves the shortage, it does not remove it —
by the model 1 goes from +9 to about −5 % and 4 to about +5, and pair
1/4's weak strokes rise from today's 1.2 a thousand. Whether the four
together read calmer is the drive's to say; the model says the levels
will, and promises nothing for the count of weak strokes.

**The prediction** (*reasoned*, 17/12, before any write):
`changecheck.py check NN --expect d2+ d1- weak23- weak14+ cover014+
lambda_sd= fuel_lh= rpm= advance= air= --before 85 --record
"fuel34b-adv8-swing6-throttle-gate"`. In figures, over the warm stop
by the cut's names: **2 between −6 and +6 %** (−11.7), **3 between
−6 and +6 %** and their sum within ±5 (−11.2); **1 between −8 and
−1 %** (+9.0), **4 between +1 and +8 %** (+2.2); pair 2/3's weak
strokes **2–4.5 a thousand** (6.5), pair 1/4's **2.5–5** (1.2), all
four's no more than today's 3.9; no swell of 3 (no five minutes of 3
under −10 %); recognition on for 95 % or more of the stop; the
swing's detrended spread as `85`'s (0.70–0.91 %), the fuel, speed,
advance and air unmoved; 032's idle cell a point or two less negative
(the factors' sum 524 against 542: 3.4 % less fuel written in).
**Against it**: pair 1/4 above 6 a thousand or 1 under −10 % — 1's
margin is as thin as the others' and two levels cannot serve the
four; 2 still under −10 % for five minutes on end — its weakness is
not the pair's share of fuel; 3 into a swell — 3 needs more than
2.3 %. **The rule it is read by** (a decision, his to change): the
image stays if 2 and 3 both end inside −8 %, no swell, and pair 1/4
reads under 6; on any "against" `fuel134-adv8-swing6-throttle-gate-wot`
goes on — today's fuel with the gate and the same spark — and the
next step is the factor for each cylinder (*the rule made exhaustive
and the image that follows set by both readings: "How it is scored"
below and* The spark at the top, *17/12 night*). **The names**: this image moves the factor between
cylinders, so the strongest slot names nothing — two minutes of 202
in the warm stop name them (*202 in place of the cut*, below), a cut
of 4 only if 202 names nothing.

**How it is scored — amended 17/12 night, before the write** (the
audit's A011.6 and A011.1, accepted, `audit-responses.md`; the
prediction above stays as first written, and its ranges stand):
- **The window** is the first 25 uninterrupted minutes of the warm
  stop, from its first engine-speed step, on both drives; 202's two
  minutes and whatever follows are outside it. **`85`'s first 25
  minutes** (2,051–3,551 s of the capture; the cut's names, and
  202's, which are the same): **1 +8.2, 3 +1.0, 4 +1.7, 2 −10.8 %**;
  weak strokes a thousand **pair 1/4 1.40** (28 of 19,935), **pair
  2/3 7.07** (141), all four 4.24. The figures quoted in the
  prediction (−11.7, 6.5, 1.2, 3.9) are `captures.csv`'s — 2's level
  pooled over every warm window, the pairs over the 30 minutes before
  the cut, and not what the new drive is set beside. (*The row's
  level of 2 read −11.7 when the prediction was written: it pooled
  the stop at home, in another engine run, which the old rule named a
  slot out; read again 17/12 night by the cut alone it is −12.3* —
  `open.md`, *Naming the cylinder*.)
- **A level and a rate are said apart**: on `85` 2 read −5.5 % with
  14 weak strokes in the stop's first five minutes and −13.4 % with
  11 in minutes 21–25.
- **`--expect` describes, it does not decide**: by the history's own
  noise through `85` (`changecheck.needs`) `weak23-` cannot score at
  all (it would need a rate below zero), `weak14+` only from 14.1 a
  thousand — past the 6 that reads against the image — `d2+` only
  from −1.0 %, `d1-` already from +2.8 %, `cover014+` from 76 % where
  the target is 95. It is printed and recorded as before; **the
  decision is on the counts and levels below**.
- **"Ends"** means minutes 21–25 of the 25.
- **Against** — any one of these, wherever in the 25 minutes, and a
  later recovery does not undo it: pair 1/4 at **6.0 a thousand or
  over**; 1 under −10 % over the 25 minutes; 2 under −10 % for five
  minutes on end; 3 under −10 % for five minutes on end.
- **Stays** — none of those, and 2 and 3 both at −8 % or over in
  minutes 21–25.
- **Undecided** — everything else: 2 or 3 ending between −10 and
  −8 %; or **no names** (202 names nothing by `name202.py`'s three
  checks, and no cut) — then only the pairs are read, pair 1/4 at 6.0
  or over still reads against the image, anything else is undecided.
  An undecided drive changes no image; the next captured drive
  repeats the stop with a cut of 4 at its end.
- **014's rate and 014 by cylinder are read only where 204.1 showed
  the wheel's first band learnt before the stop**, the engine not
  switched off since (*Misfire detection's load gate*); otherwise
  recognition's cover and the bus' figures are read and the rate is
  left out, as on `85`.

**The step** is Part 1's *Next*, on `…-wot` — this image with the
spark map's nineteen cells (218 cells, SHA-256 `e16cf98e…3d82`). **Its
`--expect` is the one above with `--record
"fuel34b-adv8-swing6-throttle-gate-wot"`**: the spark's corner is
read on the pulls and on 020, which no figure of the warm stop
touches (*The spark at the top*), and the two are read apart. **033
gives way to 020 on this drive**, so the swing's spread is not read
on it (`lambda_sd=` is left out of the reading, never counted as
met); 006 is read at the end only. **Which image follows which
reading** is *The spark at the top*, *Fuel and spark, decided
apart* — the fuel's verdict and the spark's each pick their own
half of the next image.

**Behind it — a factor for each cylinder** (`ecu/README.md`, *A
factor for each cylinder*; read 17/12): the factor's loop can be
rewritten inside its own 28 bytes to weigh the map for each cylinder
from four bytes of erased flash — the levelled split above, with
nothing traded. **It is a change to the ECU's code, the first**; a
design read back through the disassembler, not built, and three
things to prove before it is (the registers free, `0x80` as "no
factor", the weights' range). Only on the owner's word, and after
this image has shown whether the model holds. **A richer mean** (the
bias map) stays where *The three, and their order* left it: not
measurable on a narrow-band probe.

## 202 in place of the cut — why, and how it is read

*The owner*, 17/12: no reaching into the engine to pull a connector
for a diagnosis. Block 202 is the ECU's roughness of each cylinder by
name, and on `85`'s one minute of it the bus' strokes fit it under
one naming only, the cut's (`vcds.md`, *202, 203, 204*; `open.md`,
*Naming the cylinder*). **Read**: `tools/name202.py CAPTURE LOG
--base S --bind` (S the log's header clock on the capture's time).
**"Named" needs three things, none of which looks at which cylinder
is strong** (the audit's A011.1, accepted 17/12 night): the whole
log's naming at r −0.30 or under with every other above −0.25; each
half of the log, on its own, picking the same naming on the same
clock to 0.10 s (a half need not pass the two limits: `85`'s halves
read −0.46 and −0.57 with their runners-up at −0.28 and −0.26); and
the crank wheel's pair on the overrun before the stop
(`pairscan.py`), where it reads, putting 1 and 4 on the strokes 202
puts them on. `85` passes all three. **Then the names are bound to
the run**: `--bind` prints one stroke of the run and its cylinder,
that line goes into `cylscan.NAMED_202`, and every tool that reads
the stop through `cylscan.idle_runs()` — the minutes, the weak
strokes, the shares, 014 by cylinder, `changecheck.py` — has 202's
names, for the run that holds that stroke and no other. **So the two
minutes of 202 are logged in the same unbroken idle as the 25
minutes they name** (Part 1). **"Not named"** binds nothing: the
stop has the pairs' figures only, and a cut is asked for on the next
drive. **And with neither a cut nor 202 a run of any capture from
`76` on has no names at all** (`cylscan.RULE_UNTIL`): the old rule,
the strongest stroke is 2's, would read `85`'s first 25 minutes with
2's deficit on 3 (+1.7 / −10.8 / +8.2 / +1.0 for 1, 3, 4, 2 where
the cut and 202 give +8.2 / +1.0 / +1.7 / −10.8) and the pairs'
totals would never show it. `drivescan.py`'s count through the
drive takes the same stroke and names its whole engine run, as a
cut does (on `85`, the cut withheld, every stroke as the cut names
it). **Two minutes, not one**: one minute's halves
pick the naming but pass the limits only together. **No veto by the
expected pattern** (*as first written: "on the image in the ECU five
cuts found 1 the strongest by 8–12 % and 2 the weakest; 202 naming
it otherwise … that drive is not named"* — the next image is
predicted to put 1 at −8 to −1 %, so a change that worked would have
thrown out its own names; A011.1). *Not known*: what 202 reads with
the wheel learnt (`85`'s minute was unlearnt) — the first drive
shows it, by the three checks.

## Which image stays — why, and how it is read

**Cylinder 2 — watched, not chased with the factor** (*the owner's
question and decision*, 16/12: wait and see what the swing does, or
move to 134 or 136?; `open.md` S1, *`fuel134` read*, *`fuel134b`
read*, *`fuel134-adv8` read*). **134 has been driven and did not help
2**: for 2.1 points more fuel on 2 (−5.5 → −3.4 % against the four's
mean) its level read −9.1 % on `80` against −7.8 on `79` and −7.0 on
`81`, its deepest state of the three (to −18 %); its weak strokes 3.4
a thousand against 6.4 and 5.2, with 3's up (6.4 against 4.7; `81`
8.9) and 3's level down (−6.7 against −3.9) — the pair's weak strokes
4.9, 5.5 and 7.5, **the weakness moved inside the pair, not out of
it**; one drive each, so 134 against 138 is inside the spread. 136
lies between and has no drive. **Why the factor cannot do it**
(*reasoned*): it moves fuel between cylinders and the loop takes the
mean back, and 2 and 3 are both at the lean edge. **What can**: the
smaller swing first (both have 2.5–3.8 times the weak strokes in the
loop's lean half), a richer mean behind it, the three-level factor
last. And the swing is read against `81`: a change of the fuel before
it would leave it no baseline. **So**: 2 is watched through `alt1`
(the fault memory cleared 16/12, so one drive says whether P0302
returns) and the swing's drive. **`alt1` read** (16/12 evening;
`open.md` S1, *`alt1` read*): **no P0302**, the lamp only with the
cut — **and 2 the weak one of the stop by the cut's names: −13.7 %
over 57 minutes, under −10 % from its minute 5, 69 of 014's 91
rises**, 3 level; a steady deficit, 4 weak strokes a thousand, not
concentrated in the loop's lean band (24 / 40 / 17 low, middle and
high of 81; low over high 1.35, 3's 2.11) — **so on this drive the
smaller swing has less to take from 2 than `81` promised** (3.8 ×
there, on 14 strokes). `alt2` repeats it. **What those drives can and cannot
say of 2** (A008.3, accepted; *as first written: "014 by cylinder
through the drive says whether 2 misfires only at an idle"*): a
stored P0302 names the cylinder and nothing else — not when in the
drive, not how often, and not which of 014's rises were its; so its
return is read on its own (stored or not, its status, the lamp from
the bus), and **any return is said to the owner at once, the lamp
lit or not**. 014's rises are counted **at a standing idle and off
it, each over the time recognition was on** — that much says whether
the counter runs only at an idle. **Which cylinder a rise belongs to
stays open on this image without a cut**: `cylscan.py` and
`drivescan.py` take the strongest slot for 2, which this fuel factor
undoes (*The cut of 4*, below; **with a cut `drivescan.py` names the
whole engine run by it since 16/12 night**, the driving too —
`open.md` S3, *The four fuel drives whole, by cylinder*), the wheel names only the pair
(`pairscan.py`), and without a cut no run is named (*as written before `alt1`, which
was to have none; its stop was made and cut*); the swing's drive has
one, which names its warm stop's run. **Back to 134 with this
spark only if P0302 returns with the lamp lit**; the seat's turn for
the worse is his to weigh then against the spark's own rule (Part 1).

**136, asked again** (*the owner*, 16/12 evening, after `alt1`: "134
did not help 2, but that was one drive only; 3 runs well at 138 — 2
could be looked for with the fuel too, 136 in the same image?").
**134 against 138 for 2** (*measured*; `open.md` S1, *134 against 138,
state for state*): the four stops hold two states — 3 level with 2
low, 3 down with 2 higher — and 134 read no better than 138 in
either: with 3 level 2 stood at −16.5 % on `80` (134) against −10.7
(`79`) and −14.4 (`82`); with 3 down at −6.6 against −4.8 (`79`) and
−6.7 (`81`). **The cloud's view: 138 stays in the image of the swing and the fit**
(*reasoned*). 136 gives 2 one point more fuel (−5.5 → −4.5 % against
the four's mean) where two points showed nothing, and takes 0.4 from
3, which on 134 spent 18 of 26 minutes down at −11.6 %, its deepest
of the four. With nothing changed 2 read −7.0 and −13.7 % a day
apart, so one drive cannot show one point; and unlike the fit, the
fuel has no gauge of its own — it is read on 2's and 3's levels, the
figures the swing's rule reads, so a third change there leaves "2 no
worse" answerable to neither. **What the two states point to**: the
weakness is the pair's and its sum did not follow the split of the
fuel (−10 to −14 % at 138, −14 to −18 at 134) — the lever that gives
both more is the richer mean, already next behind the swing (*The
three, and their order*). **If 2 is to be looked for with the fuel**,
it is an image of its own after this one, with two drives.
**Decided: 138 stays for now** (*the owner*, 16/12 night: "agreed,
we stay at 138 for now").

**The spark series is read** (14/12; `open.md` S1, *The spark series
read*; `idle-log.md`, 13/12 and 13–14/12): five spark settings at the
warm stop from −4.4° to +9.8° left 3's floor where it was — **the spark
is not 3's cause** and no image mends it (`refuted.md` C37: not a slow
burn); a dilution and "flat" stay alike. What the image does change is
the idle around 3 (*measured*, per degree of advance, thirteen
captures): the charge 1.7 % and the fuel 2 % less, the slow swing of
engine speed +0.11 rpm rms (the lever weaker), the others' scatter
−0.046 and the grade −3.6 (finer steps) — **the grade overstating the
late images** (14/12 night, `open.md` S1, *The spark series, cylinder
by cylinder*): with the spark after top dead centre 2 stands 15–18 %
of a stroke over the mean, a steady pattern and not rougher strokes,
and makes most of their higher grade; the scatter alone reads 28–40
on the original and `72` and 48–52 on the three late images. So
**later spark** — what the
owner felt as calmer on `73`, "no jerking in the seat" — **costs fuel
and fine steps; earlier spark** — the display's best grade, `72` — **a
larger slow swing** he felt as unrest. Which matters more is his
(*decision*, 14/12: not a step of the investigation; the series' text
as it stood, `git show 8a72062:docs/engine-health/plan.md`): **he kept
`stagez-10.bin`** (14/12), `ecu4` to be seen after its days — and
the same day decided against driving on it: **`ecu7` straight away**
(*the owner*, 14/12), `ecu4` not run. **`ecu7` read 14/12** (`74`,
*`ecu8` — why*, *`ecu7` read*): `steep.bin` does not stay by the rule
written before it; `ecu8` on `stagez-10.bin`'s spark, **read 14/12
evening** (`75`, *`ecu8` read*): no calmer than `73`; `stagez-10.bin`
back proposed. **The owner chose `ecu9` instead** (14/12 evening,
`advance-4.bin`, 4 earlier in every row): `stagez-10.bin` can always go
back, but **the exhaust's heat at 10 later sits badly with him**; and
`72` (+8) showed its larger slow swing, not harm to 3, so the half-way
image is the untried one. **Rejected with it, the reverse tilt** (less
spark under the target, more over: the mirror of `steep.bin`;
*reasoned*, 14/12, *the owner*: "unnecessary"): over 31 captures a
weaker spark gain goes with a larger slow swing (rank −0.58; `64`
−0.15° a rpm 4.04, `72` −0.19 4.68, `74` −0.33 2.71), so a gain pushed
towards zero lands past `72`, where no capture has been, in the swing
the seat feels; a correlation, not a trial.

**On the exhaust's heat** (*reasoned*; no gas temperature is
measured): later spark burns later and hands more of the charge's heat
to the exhaust; at −4.4° (`73`) the fuel still burns in the cylinder
and an idle's flow is small, so tens of kelvin at the manifold, not a
hazard (*The safety past top dead centre*, below), and the coolant and
the oil on `73` sat inside the original's (99.4 and 98 °C at most).
`advance-4.bin` goes the other way: about 3° earlier than the original
at the stop, the exhaust a little cooler, less fuel.

**Every candidate has its captured drive already** (the original's
December stops, `67`/`69`, `71`, `72`, `73`), so writing one back is
read on the MFD's days, not on a new capture (*decision*, 14/12); its
prediction is its own capture's figures. **How the MFD's days are read**: `displaylog.py compare --at` the
day the image went in, DrvHealth (the grade's scale) and DrvMisf
against the original's drives of December; DrvHealth follows the fine
steps, so on `stagez-10.bin` it should read worse than on the
original (*reasoned*, the grade's slope), not a fault. **The safety
past top dead centre** (*reasoned*, 12/12): at −4.4° the fuel still
burns in the cylinder, the exhaust some tens of kelvin warmer at an
idle's small flow; a misfire is what harms the converter, so 014 and
the lamp are watched — both lower or unchanged on −8 and −10 so far.
**The start**: the crank was 768 ms on `70`, whose image kept the
first two rows, and 1,120–1,440 on Stage Z 4's (`67`, `69`) — read
14/12 as inside the original's own cold starts (1,152–1,376 ms on four
at 13–20 °C; `69` started at 4.5 °C), and those rows are the idle's 600
and 760 rpm, not cranking rows (`ecu/README.md`, *Which rows the idle
runs on*): a longer crank from the image is not shown. The series'
three later drives started warm, so the cold crank on `stagez-10.bin`
has no reading of its own (watched on the MFD's `Start`, against the
original's cold starts at the same coolant).

## One image or two — the swing and the throttle model's fit

**Read 17/12** (`85`; *After a change*, the image of both): **both
halves kept** — the swing's gauge met, 2 not worse, no fault stored
by a diagnosis, 006.4 inside its band and every pull high; the fit's
second gauge, the factor standing still, **has no drive of its own**
(*the owner*, 17/12 evening: the next image goes on instead, and a
write resets the factor) — it is read on 006 at the end of the next
image's drive and at the start and end of the sessions after it. What follows is how the one image was decided and
the rules it was read by.

**The owner's leaning** (16/12 evening): "I would almost not be afraid
of several changes in the map at once — the throttle's map and the
lambda's swing." Until then the swing went alone and the fit had its
own image after it (*decisions* of 16/12 morning). **Decided: one
image** (*the owner*, 16/12 evening: "agreed", to the cloud's view
and its four conditions below, and to the measure for 2 in the
swing's rule, *After a change*).

**Asked again the same night, and kept** (*the owner*: he would
rather write after tonight's drive than stand long on this image once
more; told that only the swing alone could be written at once — the
fit's recipe not built, one reader of the model not read through, the
drive that checks the fit the one he was about to make — **he waits
for the image of both**: `alt2` on the way out, the desk step
meanwhile, the write after his return if the image is ready).

**For one image** (*reasoned*): each change has a gauge of its own
that the other does not touch — the swing's is the detrended spread of
033.1 at the stop and the strokes by the loop's phase; the fit's is
006.4 settling near −4 % and standing still, the load field under its
top code at every pull, the pulls high. One ECU write and one drive
by the protocol fewer.

**What it costs** (*reasoned*): both reach the warm idle — the swing
through the mixture's cycle, the fit through the idle air's gain (1.45
→ about 1.05; `open.md` H23, *What the factor reaches*) — so a move
of the grade, the weak strokes, 2's or 3's level or 014 on that one
drive is the image's, not either change's: whether the factor reaches
the idle (`roi-plan.md`, step A) gets no answer of its own, and the
swing's rule keeps or drops both together. An image that misbehaves
by the fit's own risks — a lean tip-in, the phase after a cold start
back, a diagnosis that stores a fault — takes the swing back with it
until the two are split; the split is the one more write and drive
that the separate order costs anyway.

**`alt1` moved the ground under both orders**: with nothing changed
2 went from −7 to −14 % and 3 from −5.7 % to level between two drives,
so the levels and the weak strokes of one drive after a change decide
nothing either way; the two gauges above do.

**The cloud's view**: one image is sound on four conditions — `alt2`
for a second baseline with 033; the drive after the write logged 014
033 003 with 032 055 006 for 20 s before and after (the rebuild reads
the factor through the drive); the swing's rule read on its own gauge
and its measure for 2 written again before the drive (*After a
change*); and agreed beforehand that an idle that moves is "the
image's". **The fit's recipe is built** (16/12 night; *The throttle
model's fit*, *What was fitted*): the image of both was not written
before `alt2` had been read against it — **`alt2` and `alt3` both fit**
(16/12 at 23:34; `open.md` H23, *`alt2` and `alt3` read*). **`alt2`
gave no second baseline with 033 at a stop** (no stop, *the owner's*
choice): `81` stands in for 2, and `alt3`'s part-warm idle read the
swing's spread as `81`'s (detrended 1.25 % against 1.16).

**The order of the rules** (A009.7; the decisions below put in one
place, none changed). **On the one image this list comes first; a
sentence in *After a change* that says `fuel134-adv8.bin` back for the
swing's own figure was written for the swing alone and means here the
swing's cells back, the fit's kept.**
1. **Both halves back, `fuel134-adv8.bin`**: his outright word; 2
   worse by its rule (its level over the whole run to the cut, or
   P0302 in the memory read **before** the cut — what the cut itself
   stores does not count); a fault stored by a diagnosis.
2. **Otherwise the swing on its own gauge**, the first 1,500 s of the
   stop, unrounded: 0.97 % or under met, 1.14 % or over not met (its
   cells back: `fuel134-adv8-throttle`), between them one more stop
   with 033.
3. **And the fit on its own** (*After a change*): not met, its cells
   back and the swing's kept.
4. **Not enough evidence is said as that** — a range no sample
   covers, a pull without a paired sample, a dip of the rebuilt
   product alone — and takes nothing back. If the second drive logs
   033 again, the factor through a drive on 006.4 stays owed.

What moves with neither gauge — the grade, the weak strokes, the
levels, 014 — is the package's: one image cannot say which half did
it, nor that the factor reaches the misfires.

**How one image is read** (*a decision*, the cloud's, 16/12 evening,
before the image exists; the owner's to overrule): **each half on its
own gauge**. The swing's rule (*After a change*) is read as written,
on the detrended spread of 033.1, and keeps or drops **the swing's
cells**; the fit is kept or dropped on its own — 006.4 near −4 % and
still, no pull on the load field's top code — by the rule the desk
step writes with its `--expect`. **Dropping one half is the image
with the other alone** (the swing alone is built; the fit alone the
desk builds beside the image of both): the one more write the
separate order would have cost. **2 worse, a fault stored by a
diagnosis, or his outright word take both back** — `fuel134-adv8.bin`
— and what is tried next is discussed then. A move of the grade, the
weak strokes, the levels or 014 on that drive is **the image's**, put
down to neither half.

**A warm write and start** (*the owner*, 16/12 night: the engine will
not have cooled; he drives the image the same night and again in the
morning). **Nothing read on the drive needs a cold start**: the
protocol's pulls wait for the oil at 90 °C and the stop is a warm one
either way, and the two drives it is read against started part-warm
after their own writes (`80` at 42 °C, `81` at 37 °C). The write's
"cold" (`ecu/README.md`) is a decision that means no fan running on,
and the writes of the last days were made as the engine arrived.
**Not read that night**: the phase after a cold start (the idle 100
rpm higher with the coolant at 10–40 °C) and a cold start's cranking
— left to the first cold start that is captured for another reason
(*as planned 16/12: a morning's drive on this image with 006 in place
of 033; dropped 17/12 evening for the next image*).

## The throttle model's fit — why, and how it is built

**The owner's order** (16/12, after his questions on what measures the
altitude factor and why it moves within a drive; `open.md` H23, *What
measures the factor*, *Why the factor is low*): **the throttle body of
2/10 stays** — it works well, its stop is better than the worn
original's and its idle switch can be heard (*owner*) — so the ECU's
model is fitted to it, where `roi-plan.md` had the original refitted
for a drive. "We have the data and the ECU now: change the values the
map expects, so that the middle of the travel fits and makes no wrong
corrections."

**Why, the idle apart** (*the owner*; `open.md` H23, *What the factor
reaches*): while the factor is wrong the ECU's own corrections are —
the load cut at a pull, and its fuel and advance with it; the cranking
fuel; the phase after a cold start; four diagnoses; the idle air's
gain. **And the display**: 0x280's b7 follows the cut load
(`changecheck.py`'s `wot_b7`), so the MFD's torque and power read low
at a pull whenever the factor stands under about 0.75. **014** (*the
owner*: "it bears on 014's counting at least"): **not shown at an
idle** — the load there is the meter's, far under the cap, no reader
of the factor writes 014's counter, and the captures do not follow the
factor (H23); **at a wide throttle the load 014 is read against is the
cut one**, so there its counting can differ (*reasoned*). The fit is
not predicted to stop a misfire; it is made so that the ECU reckons on
the air the engine takes.

**What was fitted, and how** (16/12 night, at the desk while the
owner drove `alt2`; `tools/altfactor.py --fit`, `ecu/m59img.py`'s
`THROTTLE_REMAP`, `ecu/README.md`; *as planned that morning: "factors
on the image's own cells, cell by cell, blended to 1 at the edge of
what is covered" — changed for the reason below*):
- **The misfit is an angle, not a factor.** By the map's cells the air
  over the model reads 0.98–1.00 at 10°, 0.82–0.96 at 15°, 0.69–0.81 at
  20°, 0.56–0.76 at 30°, 0.73–0.84 at 35°, 0.94–1.01 at 40° and 1.0
  from 45° — deeper the higher the engine speed, as the first desk
  look had it. **Read along each speed's own row, every one of those
  is the same angle**: where the throttle reads 30° the engine takes
  the air the model holds at about 21°, at 1,840 rpm as at 4,000
  (*measured*; whether the potentiometer or the bore does it the logs
  cannot say, and the fit does not need to). **So one curve is
  fitted, for every engine speed**: the `B9` a column stands at → the
  `B9` whose air the body lets in there — **15.2° → 14.3°, 20.0° →
  16.9°, 29.9° → 20.8°, 35.2° → 27.3°, 39.9° → 38.2°**; 10° moves by
  a tenth of a degree and is left, 45° has 9 samples and is left, 3°
  and 5° are the idle air's and the overrun's and are left, and from
  45° to 80° nothing is changed (at 80° the air over the model reads
  1.02–1.07).
- **Why this and not cell by cell** (*reasoned*; a decision): five
  numbers where the other had some sixty, each held by 370 to 7,400
  samples; **and it reaches the rows no log covers** — under 1,800
  rpm at a throttle past 15° and above 4,000 — with the body's own
  shape, where cell by cell would have left them at the original
  beside fitted neighbours.
- **The data**: 92 logs with 003 and a load field since 3/10, 103,016
  steady samples off the cap (the load field under 97 %; a sample
  whose air gives an `A6` over a byte dropped — one log holds 181
  such rows). The model's value a sample asks for is `A6` ÷ the
  intake air's term ÷ 0.96; **the term is 006.3's where a log has
  006, 0.98 elsewhere** (`alt1`'s median through its drive, 0.984;
  10th to 90th percentile 0.977–1.000) — a decision, as 0.96 is.
  Fitted on the samples from 1,500 rpm and 8° to 52° that lie on the
  model's rise, each inverted along its own speed to the `B9` that
  gives its air; a column's value the weighted median around it.
- **How the check is read** (16/12 night, A009.1; `altfactor.py
  --check`). The limits — from 1,800 rpm, 10.0 to 45.0° — are put to
  **the measured speed and angle, unrounded, before a sample is given
  its cell**; what they leave out is printed apart. The column printed
  as 10° stands at 9.98° and its cell reaches below 10°, where the map
  stands on its floor: read by the printed labels `81` fails on three
  such cells (0.73 / 0.64 / 0.51) of whose 24 / 48 / 22 samples 0 / 6
  / 4 are at 10° or over. A cell needs 8 samples and 0.93–1.07, a bin
  of the window 20 and 0.90–1.05. **Fits**: at least one of each, all
  inside; **does not fit**: any outside; otherwise **insufficient
  evidence**, as `alt1` is (its one bin holds 19). A fitted column a
  drive does not cover is named. **Chosen after `alt2` had been read
  both ways, with the same verdict either way, and before `alt3`'s
  log was opened.** A drive used to fit again is no longer a check.
  **The reader corrected the same night** (A009.2): 006.3 is taken
  wherever a log has 006, and a reconnected log is read by each
  section's own header — `s18-home` gives 720 steady samples where it
  gave ten, the input 103,726 where it was 103,016, **and the same
  five whole counts come back**.
- **Checked** (*measured*). **After the fit every covered cell from
  1,840 to 4,000 rpm at 10° to 45° reads 0.97–1.04**, 1.06 in one of
  57 samples, 0.93 in one of 51 (5,040 rpm 1.04, 1.05; 3,040 and
  4,000 rpm at 10° apart, where the map stands on its floor of 26–27
  and reads 0.70 and 0.61 before and after). **Two drives
  held out** (`alt1` and `81`, with the fit made without them): their
  cells 0.95–1.05; **the factor the adaptation would settle at inside
  its window 0.95–0.96 at 25–35° and 1.02 at 35–50°, where the
  original model gives 0.60–0.62 and 0.80**. **Two disjoint halves of
  the logs** (the fuel images', `alt1`'s and `ecu`'s 15 against the
  other 79) give the same curve to one count of `B9` at four columns
  and within 1.5 at 40°. **`alt2` is the drive it has never seen**:
  read against it before the write (Part 1).
- **The recipe**: those five columns of both twins read off their own
  rows at the remapped throttle — 68 cells a twin, each lower or
  equal; `fuel134-adv8-throttle` (193 cells), and with either swing
  `fuel134-adv8-swing-throttle` and `fuel134-adv8-swing6-throttle`
  (197). Built and verified against the original in the cloud:
  SHA-256 `3c548758…`, `688ef9f1…` and `34aa1829…`. No byte of the
  image is in it.
- **The cap's map is left**: at 0.96 and an air term of 0.95 no
  steady sample from 1,200 rpm stands within a tenth of it (27,759
  samples, the misread log apart).

**Who else reads the model** (step 2 of the desk, ended 16/12 night;
`ecu/README.md`, *`D0D2`'s other readers*): thirteen readers of the
three bytes. **One reaches the fuel — the transient term** on
`D0D2`'s change a pass (*sized* below). The four that were unread are
read as far as their use: two feed `D0D2` to lookups in one module of
conditions and counters, one is a condition in the lambda
controller's bank (`D0D2` above a threshold, off idle, held for a
count), one a steady-state gate on `D0D2`'s change — **none adds to
the injection time or the spark**; what the two modules are is *not
read*. *Reasoned*: each takes `D0D2` as the load the throttle stands
for, and the fit gives it the load this body really has there.

**The transient fuel, before and after** (*computed* from the two
maps; `ecu/README.md`, *The transient fuel term, sized*: about 300 µs
for each count of the model's step, less a dead band of 6 a pass).
At 2,000 rpm the model reads, at 10 / 20 / 30 / 40°: **35 / 84 / 118
/ 126 before, 35 / 66 / 87 / 125 after**; at 3,000 rpm 27 / 60 / 108
/ 126 before, 27 / 46 / 64 / 124 after. So a pedal moved from 10° to
30° was dosed for 83 counts of load where the air rose by 52 — **the
acceleration's fuel there falls by about a third to its calibrated
measure**; and from 30° to 40° it was dosed for 8 where the air rises
by 38 — **there it grows to its calibrated measure, by how much is
not known**. *As first written: "nearly fivefold"; that is the ratio
of the two map steps, not of fuel* (A009.4): the term takes off a dead
band of 6, adds what it carried from the pass before (`CFD6`) and
subtracts what it last gave (`CFEC`), so a step spread over several
passes and the same step in one are dosed differently. **Reasoned,
not measured**: that today's tip-in is rich to 30° and lean beyond,
and that the fit ends both — a reason to read the tip-ins second by
second, no more.

**What will change with it** (*reasoned* from the trace; its
`--expect` and its own gauges are in *After a change*, the image of
both):
- 006.4 between about −6 and +3 % and still through a drive (*as
  first written, before the fit: "−3 and −8 %"*); the load
  field under 99.5 % at every pull; every pull high (`wot_b7`,
  `wot_pulls`); at a pull the fuel reckoned on the whole air, the
  enrichment, and 1–2.5° less advance — the calibration as written.
- **The idle air at about 1.05 times its calibrated gain where 1.45
  stands**: 055's learnt air up by 0.5–0.9 g/s after its relearn —
  the question of `roi-plan.md`'s step A, answered by the same drive.
  3's floor, the weak strokes and 014 at a standing idle predicted
  unmoved; if they move on the image of both, that is the image's
  and no proof that the factor reaches the misfires (A009.7; *this
  line still said "the factor reaches the misfires" until 17/12,
  A010.4*).
- **The cranking fuel back** (0.89 → about 0.99); **the phase after a
  cold start runs again** with the coolant between about 10 and 40 °C
  — the idle 100 rpm up, its own spark and mixture terms: the owner
  will see and hear it, and it is said to him before the drive.
- **Four diagnoses run again at a warm standing idle** — the tank
  ventilation's by its shape, the idle speed's, two more: **a check
  silent since October may store a fault of its own**, read as that.

**What the desk found first, 16/12 evening** (on the laptop during
`alt1`'s stop; a scratch script, superseded by the fit above):
- The dip by throttle at 2,500–3,600 rpm (0.57–0.60 at 27–33°) and
  the transient term's size. The session first proposed holding the
  factor still instead (the recipes `…-alt`). **The owner chose the
  fit** (16/12 evening): the ECU's own behaviour stays, the altitude
  followed. The `…-alt` recipes stay as the fallback only.
- **The owner's hope: the hopping and the jerk at a light pedal**
  (`open.md` S12, S30) **may ease with it**, the transient term being
  wrong today. The audit's A008.4 found the path and asked for its
  conditions and its effect; it claims no link to a symptom. **What the
  data allow** (*reasoned*): a chance at a tip-in from about 10° up;
  **little at the crawl's flicks** — there the map is at or near its
  floor (26–28 of 3–6° at 2,000 rpm), under the term's dead band of 6
  a pass, and the injection time held through every flick (S12, `50`).
  Predicted so in the `--expect`: the tip-ins read, the flicks unmoved.
- **The fit's risk, to be checked on the first drive**: a tip-in gone
  lean (a hesitation, weak strokes in the second after the pedal moves).
- **The cap clears the engine under it**: at 0.96 and an intake air
  term of 0.95 the cap is 154–169 from 2,000 to 5,000 rpm where the
  logs' `A6` at full throttle is at most 147 (those on the cap show the
  cap's air); at 5,500 and 6,000 it is 156 and 142 against 139 and 129.
- **At the car**: after the write and the owner's clear, 006 for 20 s
  before the start (006.4 −10.2 %, the reset value) and for 20 s at
  the end, the factor rebuilt through the drive from the load field
  and 003 (within 0.02 of 006.4 on `alt1`; the drive's three groups
  are 014 033 003, 033 for the swing in the same image): the factor
  settling near 0.96 is the fit's own proof.
  (The fallback would need 006.4 −3.9 % there before any drive: a
  factor the write had not reset would be held where it stood.)

**Its place**: in one image with the swing (*the owner*, 16/12
evening; *One image or two* — *as decided that morning: "never with
the swing; its own image and its own captured drive, after the
swing's drive is read"*), one captured drive by the protocol. **Behind it, if the logs cover too little**:
the adaptation's window closed and the reset value set near 0.96 —
a few cells, the cap and the idle air right, the model left wrong
where only a meter fault reads it. **The limits**: two logs stand
before the body, **neither a clean reference** (A008.4): 24/9's (`19`)
was read through the old air mass meter, changed that afternoon, and
25/9's — the new meter on the original body — holds 53 samples at
20–35°, no load field and no capture (`open.md` H23, *Why the factor
is low*); the intake air's term is known only on a log with
004 or 006; nothing in the logs tells the potentiometer's curve from
the bore's shape, and the fit does not need to.

## The lambda loop in the code — why, and how it is read

*16/12/2026, the audit's A006 answered* (`audit-responses.md`, A006.1–3).

**What the code is** (`ecu/README.md`, *The lambda controller*, every
address read in `m96dis.py`'s listing): a switching controller on the
front probe at a fixed threshold (raw 125), a **jump** of 16 × the map
`0xA5D3`'s value on each accepted crossing and a **ramp** of the map
`0xA57F`'s value each update between them — both quantised to
2 × floor(raw / 2) — with a **wait** on one side set by the bias map
`0xA627` (123 at the idle's corner, plus a `C539` of 0–16 whose source
is *not known*) and by the rear loop's term `C874`. At the warm idle
the corner cells are I 11 / P 35 → **10 / 34** effective: **`A6` sits
at 27–33** (`loop1`, below), under the maps' second load point.

**Why the operating point first**: the gain maps' load axis is `A6`,
and VCDS never shows it — 014.2 and 006.2 show 256 × `A6` / D, with D
moving with the altitude factor `C00F` and `D0D5` (the intake air).
**006 alone carries `C00D` (006.4), `9A` (006.3) and the load field
together**, so one warm-idle window with 003 lets D be rebuilt and `A6`
inverted — the audit's method, kept with its own rejections (an
inconsistent reconstruction is not used, A007.3), over the whole warm
stop and reported by window (A007.2).

**Where the idle sits on the gain maps — `loop1` read** (16/12;
`tools/loadaxis.py`, `ecu/README.md` *The load field*): a 25-minute
warm stop, 2,728 samples of 006 with 003. **006.4 read −35.2 %
throughout** — `C00D` 83, inside the clamp, so `C00F` 83, not the 128
the earlier reading assumed; the intake air at the sensor rose from 24
to 58 °C over the stop. **D is 99 at the start and 95 at the end, and
`A6` 27–33**: 28.7 mean over minutes 0–5, 28.4, 28.7, 28.8, **29.1 over
minutes 20–25**, 29.3 to the end; 2,723 samples kept, **5 rejected**.
The rebuild has teeth: with `C00D` one count either way over 2,000
samples admit no `A6`, with the curve rounded rather than floored 539,
with any constant D from 90 to 160 at least 402 — only the ECU's own
arithmetic on the values 006 shows reads the log. **The later stop's
higher displayed load is the intake air, not the load**: 006.2 rose
28.9 → 30.6 % while `A6` moved 28.7 → 29.3, D falling with `D0D5` as
the air at the sensor warmed. `A6` follows 003's air a revolution (`A6`
≈ 8.1 × g/s ÷ rpm × 1000, intercept ≈ 0, r 0.92 over 15-sample means):
on `81`'s stop that reads **`A6` 29–32 by window, D about 115–120**
(*reasoned*: the same `A6` from the same air; `C00D` was then about 98,
006.4 about −23 %, so it moved between the two days — it is learnt
inside a throttle window and falls within minutes of driving at 20–35°
of throttle, so the morning's drives account for it whether or not the
owner's fault clear of 15/12 evening reset it; `open.md` H23, *The low
state is the load's cap*, traced the same day). **So the 25 % on `81` was not `A6` 35–39**, as this
section read it before `loop1`: both stops ran in the first column.

**What it settles for a recipe**: at 720–800 rpm and `A6` 27–33 both
maps sit on their first row and between their first two load points
(30, 35), whose cells are equal — **the ramp 11 and 11, the jump 35
and 35, so 10 / 34 effective over the whole stop**, whatever minute.
**The edit: those two cells of each map's first row** — `0xA57F` at
800 rpm, `A6` 30 and 35, 11 → 8; `0xA5D3` at 840 rpm, 30 and 35,
35 → 28 — 8 / 28 effective at every `A6` the stop reads (a fifth and
a sixth smaller; 9 and 8 act alike, 2 × floor(raw / 2)). One cell
alone (30) would act fully only up to `A6` 30 and fade towards 35:
on `loop1` 51 of the 2,723 samples lie above 30 and 494 at 30 or
above (*corrected 16/12, the audit's A008: this said "which half the
samples pass"*), and `81`'s stop sat a count or two higher
(*reasoned*, above) — the second cell covers that. **Its reach off the idle**: the ramp's
second row is 1,400 rpm (25, 28) and its third column 46 (18), the
jump's 1,400 rpm (51): interpolation carries part of the edit into the
creep and queues at 1,000–1,300 rpm and up to `A6` 46, none above —
the same reach the edit was assessed with (A007.3), now at the load
it was meant for.

**The recipe, built 16/12** (*the owner*: at once;
`ecu/m59img.py`, `fuel134-adv8-swing`; `ecu/README.md`): `fuel134-adv8`
and those four cells, 61 cells in all, verified against a fresh build
like every shaped image. **Alone on the image that is in the ECU**, so
the drive's only change is the two gains; read against `81` (*After a
change*, its `--expect` written before the image is built on the
laptop), and against `alt1` if that drive ends in a 25-minute stop.

**The gain's other input** (A007.5): the ramp and the jump are also
scaled by the curve `0xA82F` on `CF70`'s high byte, 64 only from 0.90;
no group shows `CF70` (its handler, selector `0x19`, is in no group
001–255; 032.2 is `C825`, another term), so its warm-stop value is
assumed, not read — below 0.90 both gains are larger, up to 83/64.

**What a smaller swing is for, and what it is not** (`open.md` S1,
*The swing measured*, *The ECU's own command, off the bus*): on `81`
3's weak strokes run 18.3 a thousand in the loop's low band against
4.6 in its high; on the factory's fuel the same split was mild and on
all four; **against `79`** (the same 138, A007.1) it is 3's low band
that rose, 6.1 to 18.3 a thousand (deep weak strokes 9 to 21), its
high band unmoved (4.3, 4.6), 2's low band down (9.2 to 6.5) — with
the spark, the meter's state and the air all changed between the two.
The recipe is read against `81`, never against `79`. A smaller swing tests whether the low band's excursions are
what take 3 and 2 over the edge. **Read on**: the detrended spread of
033.1 over the stop's first 1,500 s, the time below −1 %, switching
kept, 3's deep weak strokes (≥ 15 rpm) and 2's apart; the seat only
on the owner's outright word (the figures, their references and the
rule in *After a change*, the swing's item). **The period is not read on this drive**:
014 033 003 gives a sample every 0.9 s, under the cycle's 1.2–1.5 s,
so "the cycle only slower" cannot be told from this log — **the three
minutes of 033 alone at the stop's end read it** (0.3 s a sample;
A008.1, *the owner*, 16/12 evening: yes; Part 1): the jump, the ramp
and the period against the three logs of 001 alone on the factory's
gains (about 1.6 % a jump, 0.8 % each 0.3 s, 1.2–1.5 s; `open.md` S1,
*The swing measured*) — **predicted: the jump about 1.4 % (0.78 % a
step of the display, so one or two steps where two stood), the ramp a
fifth lower, the period as it was**; a period a fifth or more longer
with the peaks as high is the cycle only slower. Three minutes read
the shape, not the spread: the 25 minutes before them do that. **Against it**: the detrended spread no smaller (a cycle
only lengthened, the same amplitude slower, would read so and cannot
be told apart on this log), the low tail stays, or 2 worsens. A step 20 %
smaller is not an amplitude 20 % smaller, and the scenarios (95 → 63
on 3 with the low band at the middle's rate) are an association within
one stop, not a prediction (A006.1).

**What the swing can take, said plainly** (16/12 night, *the owner's
question*: what is expected of it if 2 does not answer fuel;
`open.md` S1, *2 and 3 by the fuel command*). **2's level is not
expected to move** — it is a steady deficit that followed neither 134
nor the loop's phase, and which state the pair stands in is not the
swing's. **The weak strokes are another matter, and 2's follow the
command as 3's do**: over the four fuel drives 5.7 a thousand with
the command low, 4.7 in the middle, 2.9 high (3: 8.6, 5.1, 3.4; 1 and
4 1.2, 1.2, 1.0). Were the whole low band at the middle's rate — more
than a jump a fifth smaller can do — the pair's 521 weak strokes
would be 457, an eighth fewer, most of that 3's on `81`; **with the
high band brought to the middle's rate too, as a smaller swing would
bring it, 508, 2.5 % fewer** (A009.6). **Both are scenarios, not a
ceiling** (*as first written: "a tenth of the pair's weak strokes at
the most"*): what 6 / 20 does to the bands is not known, and on `82`
2's low band is no worse than its middle (4.0 against 4.6 a
thousand). Either way inside one drive's spread; **the image is
judged on 033.1's detrended spread, as written.** **Not on
the original's fuel** (his second question, the same night: the fuel
factor out, the swing alone over the original). There 3's weak
strokes fall evenly from band to band (22.2 / 18.0 / 13.3 over nine
long stops, × 1.7), so a smaller swing takes from the low band about
what it gives the high one; 2 is not the weak one there; 3's swells
fill 6 to 62 % of a stop from one day to the next, which no change
of a tenth reads through; and the extra fuel is what took those
swells away (`open.md` S1). **What the bands point at more than at
the swing is the mean** — the pair's weak strokes with the command
high are under half of those with it low — which stays behind the
swing for want of an instrument (below).

**A larger step, asked** (*the owner*, 16/12 night: "we go very
conservatively, a ramp about a fifth shorter — can we not try a
larger change, a shorter ramp and a higher frequency?"). **What the
recipe does**: two numbers in the two cells of each gain map that the
warm idle runs between — the ramp 10 → 8 effective and the jump 34 →
28 (1.66 → 1.37 % of the controller's unity); the period, the mean
and the probe's threshold are not touched. **What sets the cycle**
(`ecu/README.md`, *The lambda controller*, *The hold after a
crossing* and *The cycle at the idle*; `open.md` S1, *What sets the
cycle*): the gas takes about 0.6 s from the injection to the probe at
the idle, the code's own hold after a crossing is about as long, and
the half cycles measure 0.68–0.76 s, uneven — the cycle runs on the
gas's time. **So a higher frequency is not to be had from a map**
(the half cycle is within a tenth of that time already; a larger jump
against the ramp buys that tenth and no more), **and the swing's
height is the ramp × the gas's time**: both gains lower in one ratio
make it smaller by that ratio with the period kept. **The steps the
maps allow** (they act as 2 × floor(raw / 2); the jump over the ramp
kept at the factory's 54 updates):

| ramp / jump | the swing | the detrended spread, `81` 1.17 % | an error taken back at |
|---|---|---|---|
| 10 / 34, the factory's | — | 1.17 % | 2.6 %/s, measured |
| 8 / 28, `fuel134-adv8-swing` | −20 % | 0.94–1.03 % | 2.1 %/s |
| **6 / 20, `fuel134-adv8-swing6`** | **−40 %** | **0.70–0.91 %** | 1.6 %/s |
| 4 / 14 | −60 % | 0.5–0.8 % | 1.0 %/s |

(*Reasoned*: the spread's lower end is the whole of it scaling with
the gains; the upper end the cycle alone scaling — a saw of ±1.6 %
has a spread of 0.92 % — with the rest of `81`'s 1.17 %, 0.72 %,
left as it is: the display's steps of 0.78 % and what the five-second
detrending leaves of the wander. By the same reckoning the first
recipe's "0.94–0.98 %" reaches 1.03, a hair under its own "met" line
of 1.05.) **The cloud's view: 6 / 20.** The first recipe's prediction
lies between its "met" line and the lowest stop on record (1.14 %):
a drive could leave it not shown; 6 / 20's lies under every stop on
record by a margin no drive-to-drive spread closes. **What a larger
step costs**: the loop takes a disturbance back more slowly — the
purge valve, the A/C, a load switched — 5 % in 3.2 s where it took
1.9, read on the plain spread and the time under −1 %; the same reach
off the idle as the first recipe (the creep and queues to 1,300 rpm
and `A6` 46), larger there too; and the diagnoses that watch the loop
are not read in the code — the period is kept, which is what a probe
diagnosis would time (*general*), and one write takes it back.
**4 / 14 is not proposed for a first step**: its jump, 0.68 %, is
under one step of the display, so the three minutes of 033 alone
could not read the shape, and the loop is 2½ times slower. **What a
larger step does not change**: what it is worth above — a few per cent of the
pair's weak strokes by either scenario, nothing for 2's level; it buys a
clear answer to whether the swing does anything. **Built**:
`fuel134-adv8-swing6`, the same four cells at 6 and 20, verified
against the original (61 cells). **His word, the same night: 6 / 20**
— the image of both is `fuel134-adv8-swing6-throttle`; its `--expect`
is written with the image of both (*After a change*).

**The three, and their order** (*reasoned*; the owner decides):
1. **The smaller swing** — two map cells, the only one
   `81`'s data speak to.
2. **A richer mean** through the bias map — not measurable on this car:
   no wideband probe, the front probe only switches, and `C874` and
   `C539`, which can take it back, are not read. Behind 1 until an
   instrument exists.
3. **A three-level fuel factor** (136 / 128 / 138 / 136 in physical
   order: 2 and 3 each 0.74 % more than on `81`, 1 and 4 0.72 % less) —
   the code computes one factor and a mask (`0x1F095`–`0x1F0CF`), so
   this is a patch to the ECU's code, not a map: last, and only on the
   owner's word.

## `fuel134-adv8` — the owner's order, why, and how it is read

**The order** (*the owner*, 15/12 night): **138 stays** as the fuel
image; the spark **8 steps earlier at once** — `m59img.py --recipe
fuel134-adv8`, `fuel134`'s 17 cells and the 40 cells `stagez --steps 8
--advance` raises, the series' `advance-8` (`72`) on 138, nothing else.
The plan of the same evening put 4 first (`fuel134-adv4`, its recipe
kept; the audit's A003.1 proposed the repeat of 138 before it); **he
takes 8 for the finer steps it gave on `72`**, knowing the seat may
still dislike it at a lower IdleHealth — **then the spark is dropped**,
not stepped back to 4. +8 was driven once, on the original's fuel
(`72`, 14/12: the seat more unrest than −8); +4 never.

**What leaving out the repeat and the step costs** (*reasoned*, a
decision written before the drive): 138 has one drive, `79` (`80` is
another fuel), so the spark's drive has one baseline and no measure of
138's own spread — `80` showed how large it can be inside one stop.
The drive reads the spark's own figures (the advance, the air, the
fuel, the throttle, the slow swing) and the seat, **not** whether the
spark moved the fault: a pair, 2's level or 3's floor that moves is
attributed to neither change. With 8 in one step there is no point
between to say where the seat turns, so a "no" drops the spark whole.

**The figures per degree** (on the early side: `72`, +6.4° at the
stop, against the original's December stops `60`–`66` at about 3.3°;
one drive, so a straight line through one point): the air about
−1.5 %, the fuel about −1.5 %, the throttle about −0.08°, the slow
swing about +0.15 rpm rms, the four's scatter about −0.03 — `72`
2.78 g/s, 0.99 l/h, 1.99°, 4.68 and 3.21 against 3.05–3.20, 1.08–1.10,
2.3–2.7, 3.3–4.1 and 3.2–3.8. The regulator gave none of the 6° back.

**Predicted** (against `79`, written 15/12 night before the recipe
reaches the car): `changecheck.py check NN --expect advance+ air-
fuel_lh- throttle- rpm= hunt_rpm+ common_all- grade- weak14= weak23=
floor_d3=@H1 --before 79 --record "fuel134-adv8"`:

| figure | `79` | predicted | why |
|---|---|---|---|
| advance at the stop | 2.2° | about 8.6° (8–9.5) | +6.4° as on `72` |
| air | 3.16 g/s | about 2.86 (2.8–2.95) | −1.5 % a degree |
| fuel at idle | 1.07 l/h | about 0.97 (0.95–1.00) | −1.5 % a degree |
| throttle | 2.83° | about 2.3 | −0.08° a degree |
| slow swing (`hunt_rpm`) | 3.76 | **about 4.7 (4.3–5.1)** | `72`'s 4.68, above every original stop |
| the four's scatter (`common_all`) | 3.41 | about 3.25 | finer steps on all four |
| IdleHealth (the grade) | 43 | about 35–42, likely inside one drive's noise | `72` 46.8 against the original's 46–78 |
| pairs 1/4, 2/3 | 1.45, 5.50 | under 3, about 5–6 | `72` 2.66 / 9.88, the original's |
| 3's floor, 2's level | −2.3 %, −7.7 % | unmoved | C37; `72` left 2 where the original has it |
| 014 | 1.9 a minute | not lower, possibly higher | a lower load, a lower threshold |

**Against**: the advance not up (the regulator took it back — the drive
tested nothing); the slow swing not up (then `72`'s was its fuel's);
the pairs calmer (the spark helping the margin, never seen on the
original). **The owner's own question** (*reasoned*): if `72`'s unrest
was partly the original's imbalance (pair 2/3 9.88 there, about 5 on
138), the seat will be calmer than `72`'s at the same slow swing — no
figure tells this; the seat does.

**The seat decides** (A003.1, accepted, kept for 8): its word is
written **before any figure is read**, the queues and the warm stop
apart and the stop again after minute 20, against `79`'s (the calmest
idle and drive yet). **Kept**: the seat no worse than `79`'s in the
queues and at the stop, the lamp off with the engine running, no new
fault, 014 not up beyond its noise. **Dropped** — `fuel134.bin` back:
the seat worse, **whatever the grade** (*the owner*: a lower IdleHealth
felt as unrest is unrest); or a new fault or the lamp. Where the late
state or the load is not matched (a stop under 20 minutes, the A/C, a
load on), that part of the seat's comparison stays open and is asked
again on the display's days. **Reported beside the score**, as for
`80` (A002.2): the time in each of the stop's two states, the minute of
the first sustained crossing (2 five full minutes under −10 %), and
each cylinder's weak strokes in the same windows on `79`, `80` and this
drive; the advance minute by minute against 2's level at a comparable
load; **2 and 3 apart** (A004.1): each one's weak strokes and strokes in
the controller's lean, middle and rich phase, by the stop's state and
by load (`swingscan.py phase`), beside all four's rates; a cell of a few
strokes is reported and left open.

**Read** (the cloud, 15/12 night, on `81`; `open.md` S1,
*`fuel134-adv8` read*). **The cut of 4 named the stop** (`KNOWN_CUTS`,
about 3,346.5–3,393.5 s); the wheel could not read it, the pairs from
the cut's names. `changecheck.py check 81 --expect advance+ air-
fuel_lh- throttle- rpm= hunt_rpm+ common_all- grade- weak14= weak23=
floor_d3=@H1 --before 79 --record "fuel134-adv8"`: **as predicted**
the advance (9.3° against 8–9.5), the air (2.84 g/s), the throttle
(2.11°), the idle speed (798), pair 1/4 (1.13, below every capture)
and pair 2/3 (7.47, inside 5–6's noise as the tool reads it, above
the figure written); **not shown** by one drive's noise, each in the
direction written: the fuel 0.95 l/h (predicted 0.95–1.00), the slow
swing 4.76 (about 4.7), all four's scatter 3.18 (about 3.25), **the
grade 33** (35–42; the second lowest of 53, minutes 2–10 and 10–25 the
calmest on record); **against**: 3's floor −5.5 % (`79` −2.3) — one
baseline, so by what was written attributed to neither change (`80`,
on 134, read −6.5). **None of the *against* above**: the advance up
and held (about 10° for twenty minutes, 7.3–8.4° in the last eight
as the regulator opened the throttle), the slow swing up as on `72`,
the pairs not calmer than `79`'s on 2/3. **Reported beside the score**
(A002.2, A004.1): **no second state** — 3 on its floor the whole stop,
2 at −1…−4 % for seven minutes, −8…−12 in minutes 7–9, then
−7.5…−10.3 % from minute 12; **2 never five full minutes under −10 %**
(minutes 8, 9 and 25 only); weak strokes per 1000 (3 / 2) minutes 0–10
11.3 / 6.5, 10–20 10.5 / 4.8, 20 to the cut 5.6 / 3.0 — `79` 6.5 /
5.8, 7.8 / 7.3, 0.6 / 4.0; `80` 7.5 / 3.3, 8.8 / 3.5, 0 / 3.6; the
advance does not follow 2's level minute by minute; **2 and 3 apart
by the loop's phase** (`swingscan.py phase 81`, the whole idle run,
the 213 s after the cut included): 2 11 lean / 7 middle / 3 rich, 3
12 / 10 / 5 of about 840, 1,920 and 870 strokes; to the cut alone 2
10 / 6 / 3, 3 12 / 10 / 5 (A005.2), descriptive; the cells by state
0–9 strokes, left open; the cycle itself unchanged
(detrended sd 1.16 %; `79` 1.30, `80` 1.32 by `swingscan.py shape`). **The seat** (*owner*, written before any figure; `open.md`
S1): the cold idle "beautifully calm"; at the stop a gentle tapping in
place of the big dip, no jolt in the seat, one wave at minute 11,
the same after minute 20 — **no worse than `79`'s; he likes the map**.
014 4.1 a minute at the stop (1.85 on `79`) over the 43 % of it
recognition was on (`79` all of it; `cover014`, A005.1 — on both
images with the idle's spark 8 steps earlier, and no other, the ECU
switched it off for most of the stop), inside its range (0–15.8)
— the meter's low state and the lower load each raise it (`open.md`
S3); **while `fuel134-adv8` stays, 014's rate is quoted with its
coverage and read as the ECU's own sample**; no new fault, the lamp only at the start and the cut. **By the
rule written before the drive: kept.** The queues were not reported
apart from the cold idle; that part of the comparison is read on the
display's days.

**No further advance** (*the owner*, 16/12): +10 or +12 steps
considered and declined. Per degree they would give about 1.5 % less
air and fuel and finer steps, and cost the governor's fast lever (the
slow swing, +0.11–0.15 rpm rms a degree and likely faster than that
nearer the best spark; `81` already the largest at 4.76, and the
advance falling to 7.3–8.4° late in the stop as the throttle opened)
and possibly more of 014's coverage (43 % on the +8 images); nothing
for 3 (`refuted.md` C37); `stagez` stops at 10 steps. The spark stays
at +8 and `loop1` is read on it (*reasoned*, a decision).

## The choice after `fuel134` — B chosen, why, and how it is read

**Why a choice and not a step** (*reasoned*, 15/12, on `79`; `open.md`
S1, *`fuel134` read*): the mask gives one value to every cylinder it
names, so no image gives 3 more than 1 and 4 without taking it from 2
(*`fuel134`*, *Each cylinder against the original*: on `fuel134` 3
+2.6 %, 1 and 4 +1.1 %, 2 −4.8 % against the original). `79` showed
where each margin lies: 1 and 4 need their share together (pair 1/4
1.45), 2 held at −3.8 % (`77`, `78`) and not at −5.5 %, 3 at +1.8 %
against the mean sinks three times without a swell. What to trade is
the owner's. **He chose B** (15/12), with the order an independent
review proposed: the fuel value first, settled by a second drive, then
the spark on top of it, one change at a time.

**A — keep `fuel134.bin`** (the cloud's recommendation, not chosen): the calmest
idle on record (the grade 43, minutes 2–10 41, the lowest of 36 long
stops; the light pedal's scatter the lowest of 29 drives), and the
weak one it leaves — 2, 6.4 weak strokes per 1000 over the stop — is
under 3's on the original's December stops (13.7 over minutes 2–10).
Nothing is changed, so nothing is predicted; **the days are read** with
`displaylog.py compare --at 2026-12-15`, DrvHealth and DrvMisf against
the original's December drives. 2 at −5.5 % is lean, not starved
(about λ 1.06 at the idle, *reasoned*): its weak strokes are the cost,
the catalyst sees no unburnt fuel from it.

**B — `fuel134b`, 134 on the mask `07`** (`m59img.py --recipe
fuel134b`, the sum 530): after the loop 1, 3, 4 +1.13 % and 2 −3.40 %
against the four's mean (*reasoned*, one map for all three) — 2 back
where it held on `77` and `78`, 3 0.7 points below `79`; **against the
original** (*`fuel134`*, *Each cylinder against the original*, the same
arithmetic) 1 and 4 +0.35 %, 3 +1.92 %, 2 −2.64 %, where `fuel134` gives
+1.06, +2.64 and −4.80 (136 would give +0.71, +2.29 and −3.73). **The cut of 4
at the end of the warm stop names the cylinders**, as on `79`; its
interval goes into `cylscan.py`'s `KNOWN_CUTS` before anything is read.
**Predicted** (against `79`, written 15/12 before any drive):
`changecheck.py check NN --expect d2+@H0 weak23-@H0 weak14=@H0
d3-@H13 deepest-@H13 fuel_lh= rpm= a032_idle_after+ --before 79
--record fuel134b`: 2's level above −6 % (`79` −9.3 against 1, 2 and 4)
and pair 2/3 under 4 per 1000 if 2's weakness on `79` was its fuel;
pair 1/4 kept under 3; **3 lower and its sinks deeper — a swell
possible — if fuel is what holds it** (the margin; every form that
answers fuel, H13 first); the fuel 1.05–1.10 l/h; 032's idle cell
about 2 points nearer zero (−4 to −5, the sum 530 against 542).
**Against**: 2 still at −10…−15 % through the stop's second half — 2's
weakness is not its fuel; 3 no deeper — 3 does not need the 0.7
points. **Read like `79`**: the stop whole and minute by minute on the
cut's names, the pairs, `swellscan.py`, the light pedal and the creep
(`drivescan.py --cylinders`), the seat's word. **Kept if** (the
review's terms, the owner's agreement): pair 1/4 under 3 and pair 2/3
under 4 per 1000, 2 with no long stretch under −10 %, no swell of 3,
the grade at about 50 or under, the seat as calm as on `79`.

**How the terms and the command are read** (15/12, the independent
audit's A001, accepted and checked in the code: `audit-responses.md`).
The prediction and its `--expect` stay as written; the drive is
reported in **three columns kept apart** — the figure, the term above
(met or not) and `check`'s noise verdict — and a term is never read off
the verdict. **The verdict cannot judge the pairs from one drive**:
with `79` alone as the baseline the noise needs a move of 17.4 per 1000
in pair 2/3 and 15.5 in pair 1/4 (2 × 1.4826 × the median of the only
five unchanged pairs), so `weak23-` is "not shown" even at zero (z
−0.63 from 5.50), and `weak14=` reads "as predicted" for any value
under about 17 — no movement detected, never "kept under 3". The
pairs are read on their limits alone. **2's level has two
baselines**: the limit "above −6 %" is `cylinders-share.csv`'s `a2`
(panel A, the median warm window against 1, 2 and 4; `79` −9.32), the
number the prediction quotes; `d2+@H0` scores `captures.csv`'s `d2`
(the named windows' mean against all four; `79` −7.69) and is reported
on that baseline, as its own line. **"A long stretch under −10 %"**
(a decision, written before the drive, the owner's to overrule): **five
consecutive full minutes or more** of `cylscan.py --minutes` with 2
under −10 % in the warm stop before the cut — the measure the
"−10…−15 %" on `79` was read on — **on the unrounded value** (the
listing rounds to 0.1, so a printed −10.0 is read on `deviation()`
itself) and **no minute marked "cut in it"** (the audit's closing note
on A001, accepted: `audit-responses.md`). On `79` 2 held it for eight
(21–28: minute 20 is −9.995, minutes 29 and 30 hold the cut); before
minute 20 it dipped to −8…−10 for a minute or three whenever 3 rose
out of a sink, never under −10. **A case the rule below leaves open**: 2 recovered and 3 with
no swell, but a term missed (pair 1/4 at 3 or over, the grade over
50, the seat worse) — **undecided**: neither 134 kept nor a fuel
value moved on it; a repeat drive is discussed with the owner before
the result is put down to the fuel. The noise threshold is not retuned
for this drive.

**The scatter is read on all four** (15/12, the review's finding,
checked in the code): `common` is the scatter of cylinder 2's strokes
alone (`swellscan.py`), the right reference while 2 was the steadiest
and its fuel the factory's; on `79` 2 is the leaned one, so its 3.71,
the highest of 50, is 2's own weakness. **`common_all`**, the median of
the four's scatter (no names needed), and each cylinder's, `e1`…`e4`,
are in `captures.csv` since 15/12 for every capture (back-filled; `56`
and `63` were measured with `--until` and keep only `common_all`
blank): `79` 3.41 against 3.17–3.76 on the original's December stops
— **all four's scatter not raised**; 3's own 3.51, at the low end of its
3.29–4.61. Every reading of this series uses `common_all` and the four,
never `common` alone.

**The fuel value settled** (*reasoned*, written before `fuel134b` is
driven): **134 stays** when its terms above are met; **136**
(`fuel134c`, mask `07`, 136 — 1, 3, 4 +1.49 % and 2 −4.48 % against
the mean) when 2 recovers at 134 and 3 swells again; **138 back** when
2 stays under −10 % at 134 — 2's weakness was not its fuel, and 3 is
better fed; **undecided** in the case above. The second drive on the value settled is predicted to read
like the first within one drive's noise; a pair moving by more than its
noise without a change makes every one-drive reading of the series that
much weaker.

**The spark on top** (*reasoned*, 15/12; the spark series, *Which image
stays*, and the per-degree figures there). On the original the series
found per degree earlier: the air −1.7 %, the fuel about −2 %, the
others' scatter −0.046 rpm rms, the grade −3.6, the slow swing +0.11
rpm rms; `72` (+8, 9.8° at the stop) the grade 46.8, 0.99 l/h, the
slow swing 4.68 felt as unrest. 4 steps are 3° in the tables (0.75° a
step); at the stop the regulator gives back part of it. **What is new
is the engine under it**: the series ran on a 3 short of fuel; on the
settled fuel image the four are evener, and whether earlier spark then
helps 2 and 3 burn is what the drive asks. **`79`'s own stop** (VCDS
003, 15/12): the advance fell from +3.3° (its first ten minutes) to
+0.7° (the last ten before the cut) and −0.5° in the last two and a
half, the air 3.12 → 3.15 → 3.38 g/s and the throttle 2.63 → 2.99 →
3.50° with them (014's load 26.7 → 29.9 %: a load came on); minute by
minute 2's level goes with the advance (r +0.79) — but both go with
the time into the stop (−0.80, −0.88), and with the time held the link
is +0.28, and 2 is weak whenever 3 is not (r −0.85 between their
levels). **Not a cause on one stop**; read again minute by minute at a
comparable load on the next drives. **Predicted at 4 earlier**
(against the settled fuel image's drives, written before the recipe is
built; on 138 with `--before 79`, superseded by 8 at once, *`fuel134-adv8`*): `changecheck.py check NN --expect advance+ air- fuel_lh-
throttle- rpm= hunt_rpm+ common_all= weak14= weak23= floor_d3=@H1
--before FUEL --record "fuel + advance 4"` — the advance at the stop
about 3° up, the air and the fuel about 5–6 % down (about 1.00–1.03
l/h from 1.07), the slow swing about a third of an rpm rms up, likely
inside its noise, so **the seat decides**; the pairs and 3's floor
unmoved (C37). **Against**: the seat as on `72` — the slow swing felt
from a few degrees early on this engine too; or the pairs calmer — the
spark helping the margin, which the original never showed. **8
earlier only if** the seat at 4 is no worse than the fuel image alone,
the slow swing not above the fuel image's drives by more than its
noise, the lamp off with the engine running and no new fault, 014 not
up; predicted then on the same keys, the slow swing about 0.7 rpm rms
up (`72` 4.68).

**The spark on top, read again** (15/12 night, *the owner's question*:
is it worth it on 138 at all; `captures.csv`, the spark series `67`–`75`
against the original's December `58`–`66`, *reasoned* where not
measured). **What it would give**: the finer steps (`72` the grade 46.8
against the original's 42–67, a decrease of about 3.6 a degree), about
5–6 % less fuel at idle, and the slow swing up (`72` 4.68 rpm rms, the
highest of the series, felt as unrest). **What it would not**: 3's
floor is flat with the spark (C37; `72` −8.5 against the original's
−6.8 to −9.1), and the pairs did not answer it (`72` 1/4 2.66, 2/3
9.88 — the original's upper end). **2, the weak one on 138**: the late
spark lifts 2 (about 0.9 points a degree: `71` +12.8, `73` +16.3,
`75` +15.6), but the one early drive left it where the original has it
(`72` +3.6 against the December mean +3.8): no sign that 3° earlier
costs 2 anything, and none that it helps. **Against it, by mechanism**
(*reasoned*): the same torque on less charge — the series showed the
charge from the spark map helps no cylinder, the A/C's charge does —
and a lower load lowers 014's threshold, so 014 may read higher with
nothing worse. **So**: a comfort and fuel change, not a test of the
fault; its prediction above stands. **Its place against the lambda
loop** (*Next*): the loop's swing is the one lever
the data tie to every cylinder's weak strokes (twice as many in the
lean half, `open.md` S1, *The lambda controller's swing and the weak strokes*),
so if the code gives it, a smaller swing is the stronger candidate and
the spark waits behind it; the order is the owner's. **Measured since**
(15/12 night, `open.md` S1, *The swing measured*): the lean part holds
a third of 3's weak strokes on the original's maps, and the scenarios
built on it (about 14 % with that part at the middle's rate, 8–9 % for
half the swing) are conditional, for 3 alone (A004.1) — the lever looks
smaller than "twice as many in the lean half" suggested, unmeasured
for 2. **He chose the
spark first** (15/12 night, after A003.1): nothing of the loop was
found in the code then (found 16/12, *The lambda loop in the code*), the spark was ready, and the swing goes to the car
alone afterwards (*`fuel134-adv8`*: later that night 8 at once in place of 4).

**`fuel134b` read** (`80`, 15/12 evening; `open.md` S1, *`fuel134b`
read*), in the three columns A001 asked for — the figure, the term,
`check`'s verdict against `79`:

| figure | `80` | the term | met | `check` |
|---|---|---|---|---|
| pair 1/4 per 1000 | 1.82 (by the cut's names; the wheel unreadable) | under 3 | **yes** | as predicted (z +0.05) |
| pair 2/3 per 1000 | 4.92 | under 4 | **no** | not shown (z −0.07) |
| 2's level, `a2` | −11.5 % (`79` −9.3) | above −6 % | **no** | — |
| 2's level, `d2` | −7.2 % (`79` −7.7) | (`d2+`) | — | not shown (z +0.09) |
| 2 under −10 %, five full minutes before the cut | **six** (minutes 19–24, −11.8 to −18.1 unrounded) | none | **no** | — |
| a swell of 3 (`swellscan.py`) | none (deepest half minute −14.9) | none | yes | — |
| the grade | 43 (minutes 2–10 40) | about 50 or under | yes | not moved |
| the seat | "better than some earlier maps", the queues calmer than `79` | as calm as `79` | yes (*owner*) | — |
| 3's level, deepest (`d3-`, `deepest-`) | −6.5 %, −14.9 % (`79` −4.1, −15.0) | — | 3 lower, no deeper sink | not shown |
| the fuel at idle | 1.15 l/h | 1.05–1.10 | **above** | as predicted (z +1.0) |
| 032's idle cell, last | −4.7 % | −4 to −5 | yes | not shown (z +1.9) |

**By the rule written before it, 138 goes back**: 2 stayed under
−10 % at 134 — 2's extra relative fuel did not prevent its sustained
weakness (2.1 points more than on `79`, `d2` +0.48, z +0.09; 2's own
factor unchanged, the other three lowered; one drive each with unequal
time in the two states, so a fuel share in 2's weakness is not
excluded — A002.2), and 3 sank lower with 0.7 points
less. Not the undecided case: that case needs 2 recovered. The
weakness moved within pair 2/3 in one step at about 18:08:20, 3 to
+2 %, 2 to −18 %, nothing on the bus or in VCDS moving with it
(`open.md` S1). The seat preferred `fuel134b` in the queues (*owner*);
the stop's figures are `79`'s. **The second drive on `fuel134` is
predicted** (against `79`, written 15/12 evening before it):
`changecheck.py check NN --expect weak14= weak23= grade= fuel_lh= rpm=
a032_idle_after= --before 79 --record "fuel134 second"` — pair 1/4
under 3, pair 2/3 about 5–6, the grade about 43, the fuel 1.05–1.10
l/h, 032 −6 to −8; **against**: pair 2/3 under 4 with 2 not under −10 %
for five minutes (then 138 settles as kept) or a pair moving by more
than its noise with nothing changed (then every one-drive reading of
the series is that much weaker, *The fuel value settled*). The cut of
4 names the stop as before (`KNOWN_CUTS`); where the wheel cannot read
it, the pairs come from the cut's names (`pairscan.rates_by_cut()`).
**Reported beside the score** (A002.2, accepted 15/12 night): the time
in each of the stop's two states — 3 sinking (2 near the others) and
the late one (3 level, 2 under −10 %) — the minute of the first
sustained crossing (five full minutes under −10 %; `79` minute 21,
`80` minute 19), and each cylinder's weak strokes in the same windows
on `79`, `80` and the repeat; a drive whose stop ends before the late
state improves the average with nothing changed inside either state,
so the averages are not read alone. **Not run** (*the owner*, 15/12
night): 138 goes back with the spark 4 steps earlier at once
(*`fuel134-adv4`*, then 8 at once, *`fuel134-adv8`*); this prediction is kept unscored, and is the one
read if `fuel134.bin` alone goes back.

**C — back to `fuel34.bin` or `fuel13.bin`**: each leaves one of 1 and
4 without its share (pair 1/4 7.0 on `78`, 9.1 on `77`, against 1.45),
and 2 at −3.8 %. Only if the owner weighs 2's weak strokes over 1/4's.
Each has its captured drive (`78`, `77`), so the choice is read on the
display's days, `displaylog.py compare --at` the day of the write.

## `fuel134` — chosen (*the owner*, 15/12), the value the cloud's

**The value, a decision** (the cloud, 15/12): **138**, the map of
`fuel13.bin` and `fuel34.bin`. With one map for every masked cylinder
the three fed share one factor, and after the loop (*reasoned*, λ = 1
on the four's mean) a fed cylinder gets `4v / (3v + 128)` of the mean
— rising towards +33 % only as `v` goes without bound, while 2 alone
pays about three points for each one the fed gain (an odd value is
taken down to the even one below: the code keeps 2 × floor(m / 2), so
143 runs as 142):
| v | sum | 1, 3, 4 after the loop | 2 after the loop | 3 against 2 |
|---|---|---|---|---|
| 134 | 530 | +1.1 % | −3.4 % | +4.7 % |
| **138** | **542** | **+1.8 %** | **−5.5 %** | **+7.8 %** |
| 143 | 557 | +2.7 % | −8.1 % | +11.7 % |
| 148 | 572 | +3.5 % | −10.5 % | +15.6 % |

Chosen over 134 because 138 keeps 3 against 2 exactly as on `77` and
`78`, where 3 did not swell, and changes the mask alone against `78`
— one change, read straight against it; over 143 and 148 because each
step above buys the fed cylinders under a point and takes two to three
from 2, which no image has run leaner than −3.8 % (`77`, `78`). **What
it costs**: 3's own mixture after the loop +1.8 % against +3.8 % on
`77` and `78` (+11 % on `76`) — about half the extra under which it did not swell,
the original's −0.8 % the other side. **If 3 swells again** on
`fuel134` it is read as 3 needing more than 1.8 % above the mean,
which a mask shared with 1 and 4 cannot give; the image after it is
then `fuel34`'s or `fuel13`'s again, not a higher `07`.

**Why** (`open.md` S1, *The fuel factor series, read by pair*): every
image fed 3 and 3 swelled on none of the three; every image left 1 or 4 or both
without the factory's share and pair 1/4 went from the original's
1.4–8.4 weak strokes per 1000 to 11.8, 9.1 and 7.0. Read by the small
scatter, the unfed cylinder of 1/4 was the weak one each time (4 on
`77`, 1 on `78`): **1 and 4 both need their share and 3 its fuel** —
mask `07`. Read by `cylscan.py`'s names, 4 is weak fed or not and its
fault is not its fuel. **One image tells the two apart**, with 3 kept
fed. **What it changes**: on the original, mask `05` → `07` (1, 3, 4),
the 800 and 1,000 rpm rows at 138 — `fuel13.bin` and `fuel34.bin`'s
map, only the mask and the balance byte differ. The sum 542 against
532: after the loop (*reasoned*, λ = 1 on the mean) 1, 3 and 4 about
+1.8 % and 2 about −5.5 %, against the original's 1 and 4 +0.8, 2 and
3 −0.8, and `fuel34`'s fed +3.8, unfed −3.8. **3 equal with 1 and 4**,
as it was with 1 on `77`, where it did not swell. **2 leaner than on
any image** — the owner's rich-2 question read at the same time: a 2
that holds at −5.5 % had the margin. Its recipe is `m59img.py`'s
`fuel134` (15/12, with its test); built from `original.bin` it is
`d7c98f6b…37dd` (15/12, checked in the cloud).

**The prediction** (*reasoned*, 15/12, written before the choice and
unchanged by it), and **against for pair 2/3** besides: pair 2/3 above
4 per 1000 — 3 at +1.8 % or 2 at −5.5 % short of margin at this split;
**which of the two, the wheel does not say** (it names the pair only;
an independent review, 15/12), so it is read as the pair's, not as 2's
or 3's:
`changecheck.py check NN --expect weak14- weak23= grade- fuel_lh=
rpm= --before 58-66 --record "fuel134"`, and against `78`: **pair
1/4's weak strokes 1.5–4.5 per 1000** (`78` 7.0; the original's own
1.4–8.4, median 3.4) if both need their share; pair 2/3's 1.5–3.5
(`78` 2.1), no swell of 3 in the warm stop; the grade 45–65; the
small scatter's two phases of 1/4 within 0.4 rpm of each other (`78`
2.93 against 3.97); 2 not the weak one; the fuel 1.05–1.12 l/h; 032's
idle cell a point or so leaner than `78`'s −3.9 at the end (the extra
2 %). **Against** (4's fault is not its fuel, the names `cylscan.py`'s
way): pair 1/4 still 6–9 per 1000 with one phase of it clearly the
weaker; then the leak-down and the targeted clean of 3 and 4 come
before any image (`open.md`, *One list*, H13). **Both pairs calm and
the grade still about 60**: a part of the unrest apart from the
margins between cylinders (the common part, H0). **014** is read
beside the pairs, never deciding (`77` counted once in a drive). The
protocol's pulls stay (*The protocol after every change*), though the
fuel134 reading needs none of them; the mask acts beyond the idle's
two rows too (the factory's map, 128–130, on 1, 3 and 4 — *read
short: it reaches 133 at 1,480–2,000 rpm and 132 on its last row,
4,000 rpm*, The spark at the top, *Cylinder 1 at full load*), so the image
is a diagnostic step, not one to keep unread. **The cut of 4** (*the owner's decision*, 15/12; **since 17/12 block 202 names the stop instead and the cut is the fall-back**, *202 in place of the cut*): on an image that
moves the fuel factor `cylscan.py`'s rule (the strongest slot is 2)
does not name the cylinders, and the wheel names only the pair; one
injector cut names them for the whole standing run it falls in — the
dead slot is 4, the stroke after it 2, two after it 1 (its pair), three
after it 3 (the firing order 1-3-4-2) — all four named by one cut. It
comes **at the end** of the warm stop and in the same run, because a
cut ends a swell of 3's and the stop before it is the reading; 30 s as
on `44` and `46` (9/11). Read with `cutscan.py --scan` on the capture
(the cut's slot), then the stop's figures under those names and
against `cylscan.py`'s. A cut cylinder burns no fuel, so the converter
gets air, not fuel; the loop enriches the other three for those
seconds and 014 counts the cut — both are left out of the reading.
**The second drive on it** (*the owner's decision*, 15/12): the fuel
series has three images and no repeat; one drive passes no rule for
the pairs (the noise between drives 4.0 and 8.4 per 1000, `open.md`
S1), so a calm result is read once more on the same image with the
adaptations learnt, before anything else changes. **Prediction**: the
first drive's figures within the noise between drives — `check NN
--expect weak14= weak23= grade= fuel_lh= rpm= --before NN1 --record
"fuel134 repeat"`, NN1 the first drive's capture; **against**: a pair moving by more than its noise
with nothing changed, which makes every single-drive reading of the
series weaker by as much. If the first drive's pairs are not both
calm, the second drive is not run and the plan is read again.
**Its pair figures are
read against the captures before it with `weak14` and `weak23`
filled** (`captures.csv`, back-filled 15/12 for every capture since
24/9; `--before 58-66` read nothing for them until then).

**Read** (the cloud, 15/12, on `79`; `open.md` S1, *The fuel factor
series, read by pair*, *`fuel134` read*). **The cut of 4 named the
whole stop** (`cylscan.py`'s `KNOWN_CUTS`), **and the wheel's pairs
agree with it**. `changecheck.py check 79 --expect weak14- weak23=
grade- fuel_lh= rpm= --before 58-66 --record fuel134`: `fuel_lh=`
(1.07 l/h), `rpm=` (798) and `weak23=` (5.5 against 6.4, in the noise)
as the tool reads them; `weak14-` (1.45 against 2.9) and `grade-` (43
against 59) **not shown** by one drive's noise, both at the calm end
(the pair the 2nd lowest of 22, the grade the 3rd of 51, minutes
2–10 the calmest of 36). **Against the figures written above**: pair
1/4 1.45 — **met** (1.5–4.5, at its edge): **1 and 4 both need their
share**, the reading on `cylscan.py`'s names (4's fault not its fuel)
**not borne out**, 4 +2.6 % fed; **pair 2/3 5.5 — the *against* (above
4)**, and the cut's names say whose: **2's (−7.8 %, 6.4 per 1000, 21 of
014's 58 rises) as much as 3's (−3.9 %, 4.7, 32)** — 2 the weak one
for the stop's last ten minutes at −10 to −15 %, below every capture,
3 sinking three times to −12…−15 % and back; **no swell of 3** by
`swellscan.py` (none at −15 % for a half minute) — met, narrowly; the
grade 43 — better than the 45–65 written; the small scatter
(`scatterscan.py`, the first 24 minutes, the cut's names) 1 3.19, 4
3.19, 3 3.47, 2 3.53 rpm — **1/4's two within 0.4, met** (`78` 2.93
against 3.97), the least-fed 2 the roughest; **2 the weak one —
against**; the fuel 1.07 — met; **032 −7.0 against "a point or so
leaner than −3.9"** — three points, the image's extra 5 % taken back
in full (about −2 without it, a reset's first drive;
`lambda-adaptation.md`). **So**: 2 held at −3.8 % (`77`, `78`) and not
at −5.5 %; 3 at +1.8 % sinks short of a swell where at +3.8 % it did
not sink; 1 and 4 need the factory's share. **What a next image would
ask** (*reasoned*, the table above; one map for every masked cylinder):
at **134** on `07` 2 gets −3.4 %, inside what it held, and 1, 3, 4
+1.1 % — 3 nearer the original's −0.8, so its sinks would deepen if
fuel is what holds it; **keeping `fuel134.bin`** keeps the calmest
idle on record, 2's weak strokes (6.4 per 1000) under 3's on the
original's December stops (13.7 over minutes 2–10); a mask cannot give
3 more than 1 and 4 without taking it from 2. *The owner's choice*:
Part 1, *Next* (A, B or C), and *The choice after `fuel134`*.

**Each cylinder against the original** (*reasoned*, 15/12, the owner's
question: the +7.8 % is the map, not what the cylinder gets). The map
gives 138/128 = +7.8 % to 1, 3 and 4 and 1.0 to 2; the original gives
130/128 to 1 and 4 (taking the idle on the 800 rpm row's first load
column; 129 there runs as 128) — 3 +7.8 %, 1 and 4 +6.2 %, 2 0 against
it before the loop, the sum 542 against 516, **+5.0 %, which the loop
takes back** (032 −7.0, about −2 without the image;
`lambda-adaptation.md`). After it, against the mean of the four,
`fuel134` gives 1, 3, 4 +1.85 % and 2 −5.54 %, the original 1 and 4
+0.78 % and 2 and 3 −0.78 %; **so against the original: 3 +2.6 %, 1
and 4 +1.1 %, 2 −4.8 %** with the correction multiplying every
cylinder, 3 +2.8 %, 1 and 4 +1.2 %, 2 −5.1 % if it adds the same time
to each (032's idle cell is additive; where the ECU applies the factor
against it is not known). Were the idle on a column where the original
holds 128, the original is even and the mean figures are the answer.

## `fuel34` — why, and how it is read

**Read** (the cloud, 15/12, on the whole of `77` and `78`; `open.md`
S1, *The fuel factor series, read by pair*): **`changecheck.py check
78 --expect d4+ weak_others- grade- fuel_lh= rpm= --before 58-66
--record fuel34`**: `fuel_lh=` and `rpm=` as predicted; `grade-` not
shown (61 against 59; against `77`'s 83 it is the calmest of the
three images); **`d4+` and `weak_others-` against — on `cylscan.py`'s
names**, which put the weak one of 1/4 on 4 (−9.7 %) and the strong
one on 1 (+8.9 %). The wheel names the pair and not the cylinder in
it; turned by 360°, as the small scatter reads it (the fed cylinder
calmest, as on `76` and `77`: 2.93 rpm against 3.97), 4 is +8.9 %,
fed, and 1 −9.7 %, unfed — the prediction's 4 −6 to +3 % overshot,
its 1 "back to about +2" missed. **The pairs**: 1/4 **7.0** weak
strokes per 1000 (predicted 2–5; "against" from 7), 2/3 **2.1**
(about 3.5); **the small scatter** 1 / 2 / 3 / 4 by `cylscan.py`'s
names 2.93 / 3.25 / 3.13 / 3.97 (predicted 1 3.4–3.9, 2 3.1–3.5, 3
3.1–3.6, 4 3.0–3.6), turned 3.97 / 3.13 / 3.25 / 2.93; IdleHealth 61
(predicted 45–70); the fuel 1.08 l/h (1.05–1.12); 014 3.6 a minute,
on the weak one of 1/4; 032 −3.9 / +4.7. **`77` read again on the
whole capture** (`check 77 --expect floor_d3+ d1+ fuel_lh= rpm=
--before 58-66 --record fuel13`): its 25-minute stop unnamed, so
`floor_d3+` and `d1+` not read (`changecheck.py` `NAMED_SHARE`: the
3.5 named minutes around it would stand for the drive); `fuel_lh=`,
`rpm=` as predicted; the pairs 1/4 9.1, 2/3 3.5; the grade 83; 014
nothing at the stop. The section below is the reading of 15/12 night
on the live capture, kept as it was written.

**Why** (`77`, fuel13, read on the laptop at its warm stop, 15/12
night): `fuel13` gave the real 1 (bit 0) its share of 3's fuel and the
weak cylinder of pair 1/4 stayed weak — `pairscan.py` 9.6 weak strokes
per 1000 on 1/4 (`76` 11.8), 2/3 3.5 (`76` 1.5); `cylscan.py` names the
weak one 4 (−14.5 %, 150 of 221 weak strokes) and the strong one 1
(+13.7 %). Of the three namings only one has the fuel act as moved: on
`76` the weak one was 4 too, named 1 (the strongest slot only 2.2 rpm
clear), and the real 1, fed on `77`, rose from about +2.5 to +13.7
while 4, unchanged, stayed at about −14. So 4 has not yet had the
factor; 3 keeps `77`'s share. 014 counted nothing in 22 minutes of the
warm stop with its detection shown active (`76`: 183 in 21.5), and
that is **not** shallower strokes: an independent review (15/12 night)
counted over the same active minutes 216 weak strokes of 12 rpm and
over (`76` 225), 7 dips of 20 rpm against their own median (7), 47 raw
falls of 20 rpm (48) — the detector's state after the flash and the
reset of the adaptations is suspected (as on `42` and `66`), its
reason not known; 014's zero is not read in choosing the map. The
same review set the four cylinders of `76` turned by 360° against
`77` over 24 minutes of each warm stop: 1 +12.3 points (fed), 3 −14.1
(its share halved), 2 +1.9, 4 −0.1 (unchanged) — the fuel acting as
moved, the strongest argument for the naming so far, though the
naming is chosen by that very response. The owner felt
the seat calmer than on `76`. **The owner's reading**: the deposits were
worst on 3 and 4 (Step 3, the cleaner soaked in those two).

**Watch**: the same naming slip — `77`'s last block named the weak
stroke 3 one slot over; the pair figures need no names.

**Also open** (*reasoned*, 15/12 night, the owner's question): 2 has
been the strongest through every image and 032's idle cell lies
negative (S19); a 2 running rich (its circuit, the purge or crankcase
vapour reaching its runner, the probe seeing the cylinders unequally)
would make the loop lean the other three. Mask `07` is that test —
1, 3, 4 up by one value is, after the loop, 2 alone down. And 032's
idle cell at −7.0 on `77` against −4.7 on `76`, the same sum of
factors: one reading in its scatter (−9.4 to +0.8 since 24/9), or 3
not taking its whole share (H4); watched.

**The prediction** (*reasoned*, 15/12 night, before the write):
`changecheck.py check NN --expect d4+ weak_others- grade- fuel_lh= rpm=
--before 58-66 --record "fuel34"`, and against `77`: pair 1/4's weak
strokes 2–5 per 1000 (9.6), 2/3's as on `77` (about 3.5); 4's level
−6 to +3 % (about −14.5), 1 back to about +2 (`76`); the grade 50–70
(`77` about 80); 014 at a standing idle near zero as on `77`; the fuel
1.05–1.12 l/h; the loop as on `77`. **Against**: pair 1/4 still above
7 per 1000 (then 4's fault is not its fuel, or the naming is the other
way after all and 1 the weak one — then `fuel13` would have helped it,
and it did not).

**The small scatter** (the review's, 15/12 night, during the write;
`scatterscan.py`, the first 24 minutes of the stop, large dips and two
strokes either side removed, rpm RMS; `76` and `77` on the naming
above): 1 / 2 / 3 / 4 / all — the series `54`–`66` 3.29 / 2.82 / 3.79 /
3.23 / 3.31, `76` 3.66 / 3.25 / 2.82 / 4.22 / 3.53, `77` 2.90 / 3.26 /
3.40 / 4.12 / 3.46: the fed cylinder becomes the calmest (3 on
`fuel3`, 1 on `fuel13`), so the fuel moves the small scatter too, not
the large dips alone; on the series 3's scatter rises in its swell in
11 of 12 stops (+0.66 rpm; the others +0.09, −0.03, +0.18). **Its
prediction for `fuel34`**: 1 3.4–3.9, 2 3.1–3.5, 3 3.1–3.6, 4 3.0–3.6;
the review's level ranges besides ours: 1 0 to +5 %, 2 −3 to +5, 3 −5
to +3, 4 −6 to +2, pair 2/3 2–5 per 1000, IdleHealth 45–70.

**What it bears on** (*reasoned*, for the cloud's ranking with the
owner): the large dips and A's scatter of all cylinders look like
degrees of one thing — each cylinder's margin of stable combustion at
the factory idle, spent first by a leaner mixture — which raises H13
(deposits: at the valve seats and the residual gas they keep, the
local mixture, the chamber) in both lists, the review ranking H1 + H13
first for 3 and H13 next to H0 for A. A response to fuel says a
cylinder is sensitive to its mixture, not why (H13 and H4 alike);
`fuel34` settles 4's sensitivity, not the cause. Against H13: `58`
(3 level within a minute, for 32 minutes), the hydrogen clean (3 stayed
weak), the endoscope (thin layers on the valve backs), and causality
the other way round (3 and 4 dirtiest because they burn worst). The
CARB case (one valve's deposits acting as EGR, the probe over-reading
that cylinder, the loop leaning all) fits 032's negative idle cell and
the owner's rich-2 question. The review would raise the targeted clean
of 3 and 4, a leak-down test before it while the intake is off, and
both read on the original image.

**Also in the cloud** (*the owner*, 15/12 morning, after `78`): read
the full-throttle pulls of `76`, `77` and `78` against the captures
before (`drivescan.py --pulls`, `changecheck.py`'s pull figures: the
torque the pulls need over b7's, the air a stroke, `wot_b7`) — the
owner felt the pulls better on `78`, possibly placebo. The factor's map
rows above 1,000 rpm are the original's on every recipe, so a change at
full throttle is not expected from the map (*reasoned*): a difference
would point elsewhere (the meter's state, the adaptations, the day).
**Read 15/12**: the torque the pulls need over b7's **1.05** (`76`, six
pulls), **0.96** (`77`, seven), **1.03** (`78`, three; the range since
24/9 0.81–1.28); the air a stroke at full throttle 433, 503 and 511 mg;
**the meter low on `76` (b7 163 at 4,500 rpm) and high on `77` and
`78` (191, 190)**. `78` is not stronger than `77` on any figure; what
differs from `76` is the meter's state, which reads 13–17 % more air
in the high state at the same pull (`open.md` H23) — nothing from the
map. The feel is not borne out by the bus (one drive each, few pulls).

## `fuel13` — why, and how it is read

**Why** (`76`, read on the laptop 15/12 night; *read by pair since,
15/12*: `fuel3` moved the unrest from pair 2/3 to pair 1/4 — `open.md`
S1, *The fuel factor series, read by pair*; the naming below is the
night's): `fuel3` mended 3 (floor
−0.8 % against −6.9, no swell in 24.5 minutes, 014's share on 3 6 %
against 83 %) and took 1 down (−14.3 % against +4.7; 61 % of the weak
strokes, 014 1: 130 of 174): 1 and 4 lost the factory's +1.6 % and the
loop's share, and 1 shows it, 4 by its weak strokes (28 %). **What is
known of 1 is that it stands a leaner mixture badly**, not that more
than the original's helps it (an independent review, 15/12: 1's weak
strokes three times as many in the loop's leaning phase of 033 as in
its enriching one). The map is one value for every cylinder the mask
names, so 1 and 3 take the same.

**Why 138** (the same review, the owner agreed): the four factors sum
to 532, as on `76` (148 + 3 × 128), so the loop takes the same back:
**2 and 4 run exactly as on `76`** (about −3.8 % against λ = 1, the
exact ratio), 1 and 3 both at about +3.8 % — **part of 3's fuel moved
to 1, nothing else changed**, `76` the control. And it is even: the
code keeps 2 × ⌊m / 2⌋ (`0x1F0A6`: `7C 1D F0` MULUB the map by the
coolant curve's 128, then `74 F1 F1` ADDB F1,F1; the bytes checked in
the original), so an odd value is one lower — 141 would have been 140,
and the factory's 130 / 129 cells 130 / 128. 141 (1 and 3 +4.5, 2 and 4
−4.5) was set aside for 4's sake; mask `07` would leave 3 too little.

**Watch**: `cylscan.py` names the cylinders by the strongest slot as 2,
only 2.2 rpm clear on `76`; with fuel moved between cylinders the
naming may slip, so the figures that need no names (the grade, the
weak strokes of all four, 014's rate) are read beside the named ones.

**The prediction** (*reasoned*, 15/12 night, before the write; the
review's figures for 141 taken down to 138): `changecheck.py check NN
--expect floor_d3+ d1+ fuel_lh= rpm= --before 58-66 --record "fuel13"`,
and against `76`: 3's floor about −3 to −7 % (worse than `76`'s −0.8,
better than the original's), its weak strokes 5–13 per 1000 (`76` 2.9);
1's level about −6 to +3 % (`76` −14.3), its weak strokes 4–10 (16.5);
4 and 2 as on `76` (4's weak strokes about 7.6); the grade 50–75 (85);
the fuel 1.05–1.15 l/h; the loop (033 + 032's idle cell) as on `76`.
**The verdict** is the weak strokes of all four together and the grade,
and the seat. **Against**: 1 still below −8 % (then 1's fault is not its
fuel), or 3 back on its swells (then 3 needed more than +3.8).

## `fuel3` — why, and how it is read

**Why** (*the owner's question*, 14/12 night: can the ECU give 3 more
fuel, instead of hours at the intake for an uncertain answer): B2 (H4,
the injector's drive at 3) and B1 (H1) part on one question — **is 3
short of fuel?** A 3 that burns better with more fuel is fuel-limited
(H4, H7's local mixture, or H1's diluting form, which a richer mixture
partly covers); a 3 that does not move is short of charge, not of fuel
(B1's form, a valve late onto its seat). The scope on injector 3 asks
it at the intake; this asks it with one write.

**What the image changes** (`ecu/README.md`, *The per-cylinder fuel
factor*; found by an independent review, its code read again here):
the ECU multiplies each cylinder's injection by a factor from the map
`0x092CC` (rpm × load, 128 = 1.0), **but only for the cylinders whose
bit is set in the mask `0x06D8C`**; the others get 1.0. The original's
mask `05` gives the factor to cylinders 1 and 4 (+1.6 % at idle, up to
+3.9 % at 1,480–2,000 rpm: the factory's end-cylinder correction).
**Both are changed because the map is one value per rpm and load, shared
by every cylinder the mask names**: the mask `02` gives it to 3 alone,
and the map's 800 and 1,000 rpm rows at 148 (+15.6 %, every load column,
since where the idle's load falls on this axis is not read) make it big
enough to read. Above 1,000 rpm the map is the original's, so 3 there
takes the factory's +1.5–3.9 % and 1 and 4 lose it (*reasoned*: inside
the full-throttle enrichment, the knock control covers it; the pulls as
usual).

**Whether it works at idle at all is not known**: the code uses the
factor only with bit 6 of register `0x7B` set and bit 2 of `0x88`
clear, flags not named. **The lambda loop tells**: with the factor
live, one cylinder 15.6 % richer and 1 and 4 1.6 % leaner make the four
3.0 % richer on the mean, and the controller takes it back **whatever
3 was short of** (*reasoned*, 15/12, on the owner's question whether a
3 starved by its wiring would only be made up and leave 033 at zero):
the probe sees the four together, so 3.0 % more fuel at the same air
is 3.0 % to take back; a 3 that stops misfiring lean also stops
sending its unburnt oxygen, so the probe sees richer still and the
shift is larger, not smaller. **But the shift may sit in 032, not in
033**: the write zeroes the adaptation and it relearns on the drive, so
by the warm stop part or all of it can be learnt and 033 back near
zero. Read therefore **033 + 032's idle cell together**: 033 at the
warm stop, 032 from the 20 s at the end, the sum against the
original's stops (033 about −0.3 %, `58`; 032's idle cell,
`lambda-adaptation.md`) — about **3 points leaner** with the factor
live. Sum unmoved: the factor does not run at the idle.

**What 3 does is read apart from the loop**, on the bus (its floor,
its weak strokes, the swells), four ways:
- **factor live, 3 better**: 3 was short of fuel — **H4**, the drive
  at 3 (its wiring or the ECU's driver; H7 is no longer a 3-alone
  cause: its one-injector form is refuted, `refuted.md` C29, and the
  rail's pressure is shared). More fuel only makes up for the fault;
  the fault stays, and the original goes back.
- **factor live, 3 unchanged**: 3 is short of charge, not of fuel —
  **H1**'s form (B1).
- **factor not live, 3 unchanged**: nothing is learnt about 3.
- **factor not live, 3 better**: no hypothesis predicts it; watched,
  not read, until a second drive repeats it.

**The prediction** (*reasoned*, 14/12 night, before the write):
`changecheck.py check NN --expect lambda- fuel_lh= rpm= advance=
floor_d3+@H4 weak3-@H4 floor_d3=@H1 --before 58-66 --record "fuel3"`,
against the original's December stops. In figures: **033 + 032's idle
cell** about −3.3 % (−2.5 to −4; refined 15/12 before the drive: 033
alone may read less, the rest learnt into 032, so `lambda-` on 033
alone is not the verdict); the fuel at idle as before (the controller
holds the mean); with the factor live, **H4 (or any fuel-limited 3)**: 3's floor from about −7 % to −3
or better and its weak strokes halved or less, the swells shallower;
**H1's charge-loss form**: 3's floor and swells where they were; 1, 4
and 2 about 3 % leaner each, a little rougher (their levels, the
grade's common part), whichever it is. 014 follows 3. **Against
everything**: 033 down and 3 worse — then more fuel drowns 3, which no
hypothesis predicts. **Back to the original** after the drive, whatever
it shows; a 3 that mends is a reading, not a repair.

## `ecu8` — why, and how it is read (with `ecu7`'s groundwork)

**Asked by the owner** (14/12, after the cloud's review of the series:
"prepare S and N, the groundwork into the plan"; **built 14/12** at his
request, "the new binaries by the last session"). The case is `open.md`
S1, *`70` read as what it was*; the tables and how their axes are
stored, `ecu/README.md`, *The tables*; the builder, `ecu/README.md`,
*Shaped images*.

**What the steepness is.** `0x0B850` gives the idle's base spark by
engine speed. In the original its rows from 760 to 1,280 rpm hold the
same 39 (4.25° BTDC): the table is flat about the idle, and all the
spark's answering of engine speed is the governor's own, on top (003:
about 4.5° at 760 rpm, 1.5–2.3° at 800, 15° at 720 — the original, a
warm stop). `ecu7` tilts the table itself: more spark under the target,
less over it. When the engine slows, the very next firing gets more
spark and more torque; when it runs ahead, less. Nothing else is
changed — not the level at the idle within about a degree and a half,
so not the air or the fuel by more than a few per cent.
**Why it should help** (*measured*, one stop): `70`'s image did the
upper half of this by accident (flat to 760, 6° less from 960) and read
the lowest slow swing of 54 captures on the original's air and fuel.
**What it costs** (*measured*, the same stop): the strokes a little
rougher on all four (the common part 3.16 rpm rms against 2.70–3.01) —
a spark that answers each stroke harder makes the next cycle
over-correct.

**Why the idle speed** (`ecu8`, *general* and *reasoned*): a weak
stroke takes a fixed slice of energy from the flywheel; at a higher
speed the flywheel holds more (it goes with the square of the speed),
so the same slice is a smaller dip, the next strokes come sooner, and
the governor has more in hand. The cost is about a tenth more fuel
standing still. **What it does to cylinder 3 itself is not known**: no
warm, unloaded standing idle above 800 rpm has been read.

**The images cell by cell** (decision; values are the image's bytes,
0.75° a step, 39 = 4.25° BTDC; all four load columns alike):

| image | `0x0B850` rows 600 / 760 / 960 / 1,280 rpm | idle curves at −30 / 0 / 20 / 85 °C | base |
|---|---|---|---|
| original | 40 / 39 / 39 / 39 (5.0 / 4.25 / 4.25 / 4.25°) | 1,170 / 950 / 820 / 780 rpm | — |
| `steep.bin` | **48 / 39 / 27 / 27** (11.0 / 4.25 / −4.75 / −4.75°) | the original's | the original |
| `idle860-steep.bin` | **53 / 44 / 32 / 27** (14.75 / 8.0 / −1.0 / −4.75°) | 1,170 / 950 / **860 / 860** | the original |
| `idle860-z10.bin` | `stagez-10.bin`'s: 30 / 29 / 29 / 29 (−2.5 / −3.25°) | 1,170 / 950 / **860 / 860** | `stagez --steps 10` |

- **SHA-256** (*measured*, the builds of 14/12; each `verify` OK, the
  `0xBF00` word 0xA808 unchanged, NefMoto sends each unchanged):
  `steep.bin` `7cee391c…450f`, `idle860-steep.bin` `4094663c…edea`,
  `idle860-z10.bin` `fd6cbf0e…daae`; `stagez-10.bin` rebuilt in the
  cloud to the laptop's `87270dba…da77` byte for byte. The whole
  hashes are in the private artifact.
- `steep.bin`: 0.045° a rpm added from 760 to 960 rpm, 0.042 from 760
  down to 600 (`70`: 0.03 above, none below).
- **Against `70`'s image** (`stagez-8-idle.bin`), cell by cell: above
  the idle half again as steep (960 and 1,280 rpm at −4.75° against
  −1.75°); **below it a tilt `70` never had** (600 rpm at 11° against
  5°: a dip under the target gets more spark at once, where `70`'s
  table stayed flat); the level at the idle's 797 rpm 1.7° under the
  original against `70`'s 1.1°; and `0x0B87B` the original's, where
  `70` lowered its rows from 960 rpm up by 6° too. **`0x0B87B` is the
  original's on purpose**: the warm idle runs on `0x0B850` (`70`), and
  wherever 003 then reads the original's spark where `stagez-10.bin`
  read 7.5° less, `0x0B87B` runs — the minutes after the start, the
  A/C's two minutes. **The A/C's part read otherwise** (`75`, *`ecu8`
  read*): it ran on `0x0B850` on both images.
- **`idle860-steep.bin` moves the tilt with the idle** (decision,
  14/12, at the build): left as `steep.bin`'s, the table at 860 rpm
  would give 33 — 3.6° later than `steep.bin` gives at its idle, a
  second, unasked change of level. So every row of the tilt is moved
  80 rpm up (+5 steps from 600 to 960; 1,280 stays at 27, where
  `steep.bin` holds it from 960 up anyway): the table at 860 gives 38
  as `steep.bin` does at 780, the same slope about the new target.
  Rejected: the tilt left in place (the level change above); a new
  axis (the rows are the ECU's, not the image's to move).
- **The idle curves**: the 20 °C and 85 °C points both to 860, so the
  idle is 860 rpm from 20 °C warm; under 20 °C it rises to the
  original's 950 at 0 °C and 1,170 at −30 °C (decision of 14/12: the
  cold idle is not the question, the warm one is).
- **The balance**: as `stagez`, in `0x0BD00`–`0x0BE00`, one pass for
  every change of an image (−64 in `steep.bin`, +44 in
  `idle860-steep.bin`, −352 in `idle860-z10.bin`).

**What the builder refuses** (`m59img.py shaped` and `verify
--recipe`): any source but the original (SHA-256); a cell whose
original value is not the one the recipe expects; a byte changed
outside the recipe's cells and the balance block; the whole-image and
`0x0000`–`0xBFFF` sums, the `0xBF00` word or the ident changed; an
image NefMoto's preparation would alter; a file not equal to a fresh
build of the same recipe. `flash_m59.py write --recipe NAME` sends
nothing `verify` has not passed, and refuses a shaped image without its
recipe or under another's (`ecu/test_flash_m59.py`).

**The tools at 860 rpm** (*checked* 14/12, the code read): every
standing-idle window takes 860 — `idledips.py`'s lowest bands 700–900
and 600–900 rpm, `cylscan.py` 550–1,150 (its resting throttle from
700–900), `livewatch.py`, `misfshare.py` and `weakcontext.py`
600–1,000 — and the converter's idle gate is standstill and the pedal
at rest, no engine speed (`src/config.h`, *The idle gate*); the torque
rule shows a hard zero standing at any speed. **What does not carry
over is every figure in rpm** (*reasoned*: a weak stroke's slice of
energy is a dip of about 1/speed): `IdleHealth` and the grade (in rpm
steps, less a 3-rpm deadband, so they fall by more than the speed
rises), the slow swing and the common part in rpm rms, 3's weak strokes
(a fixed rpm threshold) and the cylinder shares (`STROKE_RPM`, 34 rpm
at 780) all read about a tenth lower at 860 for **the same engine**.
Decision: no tool is rescaled; `ecu8` is read on the figures that are
not rpm (the air, the fuel, the advance, 014, the seat), and the rpm
figures only with that tenth taken back, never as an improvement.

**Predicted** (*reasoned*, 14/12, before either is written; read on
the shift against the original's December stops `58`–`66` and beside
`stagez-10.bin`'s `73`; the bus reads the original's 780 as about 797):
- **`ecu8`** (`idle860-z10.bin`, `ecu7` read): `--expect rpm+ air+
  fuel_lh+ advance= spark_gain= --before 73 --record "ecu8 idle 860"`,
  set against the image it follows, `stagez-10.bin`'s `73` (not `74`,
  the last change: `--before`). In figures:
  860–880 rpm at the warm stop on the bus; the air and the fuel about
  a tenth up — `idle860-steep.bin` about 3.3–3.5 g/s and 1.20–1.25
  l/h, `idle860-z10.bin` about 3.8–4.0 g/s and 1.40–1.47 l/h; the
  advance where its base image put it (`steep.bin`'s 2.2–3.0°,
  `stagez-10.bin`'s −4.4°). **What it does to cylinder 3 is not
  predicted** — its floor in % and 014 a minute are the figures to
  watch; the grade, the slow swing and the common part are read with
  the tenth taken back (*The tools at 860 rpm*). **Against it**: the
  seat no calmer at 860 — then the flywheel was not the lever; a
  higher speed with 014 up — 3 worse when hurried.
- **Which reading decides**: the owner's seat at the stop (step 6),
  with the slow swing beside it — the series' two felt readings (`73`
  calmer, `72` more unrest) went with the slow swing, not the grade;
  **`74` added a third band** (*`ecu7` read*): the seat follows the
  swing between about 0.5 and 3.5 Hz, so the 2–3.5 Hz band is read
  beside the slow swing.

**`ecu7` read** (14/12, `74`; *measured*, `changecheck.py check 74
--before 58-66`, the minute windows' spectrum of engine speed at the
warm stop by a scratch script; `open.md` S1, *`74`, the steep spark,
read*). Against the original's December stops, as predicted: the
spark's gain −0.33° a rpm, the advance 2.0°, the air 3.16 g/s, the
fuel 1.13 l/h, the throttle 2.75°, the common part up (3.71 — more than
the 3.1–3.3 reckoned, the highest of 46). **The slow swing 2.71 rpm rms,
the lowest of 45**, but −1.6 in its noise, not shown by one drive.
**Against it**: 3's floor −9.4 % (−6.9; −2.6, `floor_d3=@H1`).
**And what the rule written before it named** — "a swing growing at
one steady beat, the gain past what the governor bears": the swing
moved up in frequency rather than away — 2–3.5 Hz half again to
nearly twice the original's (`70`, half the tilt, half way), a stroke
against the one a cycle before −0.47 (the lowest of 47), 3's weak
strokes 43 per 1000 and the others' 9.8 (both the most of 46), 3 weak
after a strong stroke 27 times as often as after a weak; **the owner
felt it "rocking really unpleasantly", more than nearly every image
of the night before**. A broad hump, not one line; the governor and
the steep table over-correct from cycle to cycle. **So `steep.bin`
does not stay**, and `ecu8` builds on `stagez-10.bin`. 014 9.5 a
minute at the stop, the most of any drive with the meter high (0.5–5.1
before); its rises while driving at a light pedal (17, 51 an hour)
inside the original's 33–96 an hour — the series' images had 5–20.
The prediction as it stood: `git show 76487c5:docs/engine-health/plan.md`.

**`ecu8` read** (14/12 evening, `75`; *measured*, `changecheck.py
check 75 --before 73 --record "ecu8 idle 860"`, the band spectrum in
the slow swing's minute windows by a scratch script; `open.md` S1,
*`75`, the idle at 860 rpm, read*). Against `73`, as predicted: the
idle 878 rpm on the bus, the air 4.02 g/s and the fuel 1.50 l/h up (a
little over the 3.8–4.0 and 1.40–1.47 reckoned), the spark's gain
−0.20° a rpm. **Against it: the advance −6.1°**, 1.7° under
`stagez-10.bin`'s −4.4 on the same table — the ECU's own, *not known*
why. With the tenth taken back (*The tools at 860 rpm*), **the slow
swing 3.07, the 2–3 Hz band 2.38 and the common part 3.44 read as
`73`'s** (3.05, 2.37, 3.27); **the seat "about the same as `73`",
better than `74`** (*the owner*) — **the sign against it written
before: the flywheel was not the lever.** On 3, not predicted: its
floor −9.0 % (−9.9 back; `73` −7.0), 014 1.2 a minute at the stop
(`73` 1.0) — the "higher speed, 014 up" sign not shown; 4 low beside 3
(−6.4 %, watched). The cost: the fuel a seventh over `73`'s, **the
coolant 101.9 °C and the oil 106 °C at the stop, both the highest of
47**. So `idle860-z10.bin` earns nothing its fuel and heat pay for;
**the proposal was `stagez-10.bin` back**; the owner chose `ecu9`
(*Which image stays*).
The prediction as it stood: `git show f2665c6:docs/engine-health/plan.md`.

## `calm1` — why, and how it is read

**Asked by the owner** (11/12, after two short gentle drives that read
the display's roughest idles: "a gentle drive and the protocol's 25
minutes standing, with VCDS and the bus"). It is the test `open.md` S1,
*After the pulls and after a calm drive*, names as the one that would
tell: on `66` the stop after twenty pulls sat in 3's swell and the stop
after five calm minutes on 3's floor, and nineteen long stops say the
high revs before a stop predict nothing (t −1.3) while *How the
symptoms relate* rates "after high revs a stop starts rough" medium.

**Decided here, not by a datasheet**: the drive runs **until the oil
reads 85 °C** (0x606's warm gate, `HIST_WARM_OIL_C100`), however long
that takes gently, so that the stop is a warm stop like the nineteen it
is set against — today's two idles warmed while they idled, which none
of those did. **001 in place of 020 or 004**: `66` left its confound
unread — its first stop was the first warm idle on fresh adaptations
and 001 was not logged (S1, *After the pulls*); 001 reads the lambda
controller beside 3's weak strokes (*The lambda controller's swing*).

**On Stage Z's map since 12/12**: `67`'s stop after four pulls had no
swell at all (`open.md` S1, *On Stage Z*), so `calm1` is read against
`67` as well as the stops after pulls.

**How it is read** (the whole cloud reading, `changecheck.py check`,
`cylscan.py --minutes`): **3's state minute by minute through the 25
minutes**, the time in swells against the long stops after pulls.
- **A swell within the 25 minutes, as after pulls** → `66`'s difference
  was the stop's length, not the pulls; the S1 ↔ the drive before
  relation weakens.
- **3 on its floor for all 25 minutes** → the pulls before a stop feed
  its swell; the relation firms, and the next question is what the
  pulls leave behind (the oil's and the head's heat, the deposits
  stirred, the adaptations).
- Either way one drive: a swell's first minute has ranged 0–17 into a
  long stop (median 2), so a calm 25 minutes is weaker evidence than a
  swell in it.

**Nothing changed, so nothing predicted** (`changecheck.py check`
without `--expect`). The air mass meter's state is read from its idle
figures only (003), there being no pulls.

## Step 3 — why, and how it is read

**Read on Stage Z's map** (since 12/12, `ecu2`; *decision* of 11/12):
a repair read after Stage Z is read with the captures after `ecu2` as
its baseline, or on the original written back before it.

**The owner's decision** (10/12 evening, after the review's
`roi-plan.md`): Step 3 is **repair A** — the cleaner soaked in the
chambers and inlet ports through the plug holes and the runners, the
upper intake off — **in place of the cleaner drawn in through a vacuum
hose** (GM's way, `open.md` 6s, in the plan since 8/12), **with no
leak-down or other reading before it** (*the owner*: the readings
skipped, the repair aimed at 3's valves). What it was: `git show
58982d9:docs/engine-health/plan.md`.

**Why this way** (*reasoned*, the review): drawn in at 2,000 rpm the
cleaner goes to all four as a mist, most of it burnt or blown out as
it goes, and what soaks for the hours is a film; poured in, about
50 ml stand on **3's chamber roof, both valves' heads and the edges of
their seats** and on the inlet valve's back in the port, where the
crust and the lump of the port photos sit (`open.md` H1, 7/11) — many
times the dose, on the cylinder that needs it, and **the place a
valve of 3 that does not close cleanly would be cured** (the review's
odds about 65 % for that cause, `roi-plan.md`; chamber deposit about
10 %). **Filled to the plug's thread** with the piston at the top on
compression, because a soak at mid-stroke lies on the crown only and
never reaches the roof (`open.md` H1, *How the seat is reached*).
**3 and 4 first**: the ports and chambers rank 3 > 4 > 2 > 1, 3 and 4
carry the crust at the inlet seat; **one cylinder at a time** because
only the cylinder at the top on compression has both valves shut — the
one beside it in the pair is at the top of its exhaust stroke with
both valves a little open, and the other two are at the bottom with a
valve open (*general*, the four-stroke's timing), so filling any of
them runs the cleaner into the ports. Hence about half a day per
cylinder. **No maker's procedure for this engine**; Kia/Hyundai's TSB
23-EM-007H and GM's bulletins are the pattern; **no recovery rate** is
known (`open.md` H13).

**What it cannot mend** (*reasoned*): a seat face burnt or worn, a
guide worn, a tappet that sticks (the review's ~8 %), oil down a stem,
coolant — those want the camshaft out or the head off
(`roi-plan.md`, *The repairs beyond it*).

**The top-ups, a reading at no cost** (*decided* with the procedure):
the chamber stands at the plug's thread with both valves shut, so what
it loses goes past a seat or the rings. **Cleaner in 3's inlet port
before any was poured there** names its inlet seat; **3 needing more
than 4 to stay full**, with nothing in the port, points at its exhaust
seat or its rings. No maker's figure; it is read only as 3 against 4.
The plugs' photographs are `open.md`'s 8v, plug 3 beside the others
(H18, H20).

**The rounds, the jars and the end** (*the owner*, 10/12 night: the
soak repeated while what comes out is dark; the crank and the starter
only at the very end). **The colour is no proof by itself** (*reasoned*):
the first round comes out dark whatever the seat does — it dissolves
the oil film on the bore and the soft soot on the crown — so what is
read is **round against round**: still black on the second and third,
still dissolving; clear, done. The jars, one a round, are that record.
**At most four rounds a cylinder** (*decided*): each sends a little
solvent past the rings into the sump and washes the bore's oil off, so
the oil change follows and **a few millilitres of oil go into each
soaked cylinder before the first turn** — the usual practice after a
solvent soak (*general*). **Each cylinder drawn empty before the crank
moves on**: turned, its valves open and what is left runs into the
ports and the exhaust; harmless with the plugs out, but it is lost to
the soak and smokes at the start. **The port only to the valve's
back** (*reasoned*): the stem seal sits above the guide, and solvent
standing in the port for hours is kept away from its rubber. **What
others found** (searched 10/12 night): GM's bulletins tie P030x to
carbon on the inlet and exhaust valves and sticking valves and prescribe
the clean, Kia's TSB 23-EM-007H the chamber's soak — **neither gives a
recovery rate, and no owner's report of one cylinder's idle misfire
cured by a soak was found**; a forum report of exhaust valves too coked
for a week's soak on the bench (`roi-plan.md`'s Stage 2 and C are what
follows if it moves nothing). **Which product**: the owner's choice;
XADO VeryLube Anticarbon is made for the plug hole (its label: 10–20
minutes a round), Sea Foam's maker allows hours; the label wins.

**Why the drive and the oil after** (*the owner*, 10/12): a few tens
of millilitres reach the sump past the rings, and the step changes the
oil anyway with BG EPR as on 26/10, aimed at ring-groove deposit
(H13's ring form). **The capture after reads the soak and the flush
together and cannot tell them apart** (*decided*: one oil change);
26/10's flushes moved nothing known on the idle (`idle-log.md`).
**Why item 12**: on 26/10 the half hour held at 1,250 rpm left P0507
after each flush and P1582 after the second, 055 at −2.78 g/s against
VW's ±1.50, and the engine nearly stalled after two warm starts; 055
learns only at a warm standing idle and came back inside the limit
after about 13 minutes of it
(`vcds/vcds-step6a-055-relearn-014-055-001.csv`; −0.97 after 37). The
capture is read on an idle air adaptation that has relearnt.

**What mending 3 would give, measured** (`58`, 3 level for 32 minutes;
`roi-plan.md`): the grade about 36–42 instead of 61–67, 014 about 0.3 a
minute instead of 3–5 — **not by itself the zero of *When S3 closes***.

**Predicted before it is made** (`changecheck.py check NN --expect
floor_d3+@H13 swells_h-@H1 grade-@H1 --record "Step 3 soak 3 and 4,
EPR flush"`): a deposit on 3's chamber or seat that the soak takes
brings 3's floor towards zero (H13); a valve of 3 that now closes
cleanly ends or thins the swells (H1), and the grade falls with them.
**Nothing moving** reads against the deposit forms the cleaner
reaches — a burnt seat, a stem, a tappet are left, and the review's
Stage 2 (the camshaft out) is next by return. **H1's first form is
now a valve late onto its seat, a stem dragging in its guide**
(*agreed with the owner*, 14/12 night; `open.md` B1): the port soak
wets the inlet valve's stem where it enters the guide and does not
reach an exhaust valve's, so nothing moving would not read against
H1 — Stage 2 is what cleans a stem and feels its guide. **With 1 and 2 soaked as
well** the list-A form of H13 adds `common-@H13` (`open.md` A2). 032,
055 and the full-throttle air are watched, predicted by nothing.

## Misfire detection's load gate — why, and how it is read

*Read on the laptop, 17/12 at night, from the original image with
`ecu/m96dis.py`; **checked in the cloud the same day, address by
address, and written into `ecu/README.md`, *Misfire detection***,
which has the code. One thing corrected: why the gate bites.*

- **Why 014 read zero all of `image`'s first drive**: a write forgets
  the crank wheel's adaptation, and until its first band is learnt
  again (the overrun fuel cut, 1,520–2,520 rpm, engine speed falling
  slowly) the idle's roughness threshold is 10 where it is 4 to 5 — a
  dead cylinder reads about 7, so **the cut of 4 that night stored no
  P0300/P0304**. The bus' own count of slow overrun cycles from the
  owner's restart to 204.1's first bit, about 435, is of the order
  the code asks; the restart threw away the first half hour's.
- **The load gate**: detection counts only with `A6` at or above 30
  at 800 rpm, 32 at 1,000 (the curve at `0x9376`). **It is not the
  throttle model's fit that put the idle under it** (*corrected*; the
  laptop's note said so): the fit moved the scale 014.2 shows `A6`
  on — about 19.5 % now for the `A6` that read about 29 % — and not
  `A6`. **It is the spark 8 steps earlier**, with its tenth less
  charge: recognition was on for 98–100 % of every warm stop before,
  31 % of `72`'s, 43, 56 and 74 % of `81`'s, `82`'s and `85`'s. So the
  gate has been cutting 014 out of part of every stop since
  `fuel134-adv8` — the part with the smaller charge.
- **The change**: 30 and 32 → **26** — about 17 % on today's 014.2,
  under `85`'s lowest idle minute (17.6 %); the threshold map already
  has its row there (4 at load 24, 5 at 36). Nothing the engine does
  is changed.
- **Expected** (`--expect cover014+`, with the image that carries it):
  014.4 `aktivováno` through 95 % or more of a warm stop in the
  everyday state (`85` 74 %). **014's rate is then read per minute of
  recognition and not scored against the +8 images** — they counted
  only the stop's stronger part, so more counts are expected from the
  wider window alone; against the images before the spark (98–100 %
  recognition) it reads as it stands.
- **The learnt wheel is read off 204.1's fifth digit from the right**
  (the audit's A011.5, checked in the code 17/12 night: the test at
  `0x125D4` is bit 0 of `C012`, and 204.1 shows `C012` shifted four
  places with `C013`'s low four digits beside it — those flicker and
  are no band). On `85`'s way home `00000001` and `00000010` came and
  went from 400 s of the log, and **the band's digit first stood at
  441.8 s, `00010001`** — about 4,989 s of the capture (*as first
  written: "its first bit at 01:29:03, about 5,013 s"*, which took a
  low digit for the band). **So the wheel is checked before the
  scored stop, not after it**: Part 1 logs 204 through the relearning
  and goes on only with the digit standing, the engine not switched
  off before the stop is over. Without that reading the stop's
  recognition cover and the bus' figures are read, and 014's rate and
  014 by cylinder are left out. *Not known*: whether a restart
  loses a learnt band (`85`'s restart came before any was learnt);
  the instruction does not lean on it.
- **When the gate goes back — by exposure over two drives, never on
  one count** (*as first written: "if 014 counts at a load where the
  bus shows no weak stroke at all … read stroke by stroke on the
  first stop"*; A011.5). **That happens on the old gate too**: on
  `85`'s stop at home, the wheel learnt, 014 rose at 988.4 s of the
  log with recognition on at both samples, the load 22.6 → 21.1 %,
  and the weakest stroke of its interval read −10.3 rpm, over the
  −12 that makes a weak stroke (`cylscan.py --vcds`, the offset
  4,547.4 s; one of that log's four rises, the others −17 to −22).
  So each stop's rises are split by 014.2 of the sample before them —
  **the band the new gate lets in** (from about 17 % to under 19.5 %
  on today's scale) **and the band both gates count** (19.5 % and
  over) — and for each band are given the seconds of recognition, the
  rises, and the rises with no weak stroke on the bus. **The gate
  goes back** only if on each of two drives the new band holds three
  or more rises with no weak stroke and their rate a minute of
  recognition is over twice the shared band's. A rise the bus cannot
  match says nothing by itself about a false count (a decision, his
  to change).

## The spark at the top — why, how it is built and how it is read

*The owner*, 17/12: `85`'s pulls felt less willing above about 5,000
rpm; the part-load cell no longer above +5 — did the fit take fuel
away under load? **Read** (`open.md` S8; H23, *The pulls after the
fit*; `ecu/README.md`, *Full throttle on the fitted model*): no — the
most fuel a stroke and the richest probe of any drive; the torque by
the acceleration as `alt2`'s and `alt3`'s, 0–5 % under `81`'s above
5,000 rpm, inside the method's spread; **the spark 3.5–5° later at
4,500–6,000 rpm than on the days with the load on the cap**, because
the map is now read at the load the engine has. The part-load cell
is lower because the cap no longer clips the load at a half-open
throttle (`lambda-adaptation.md`).

**His order, 17/12 evening**: the next image brings the spark at the
top back towards what it was, "or a little more" — a tune made to
this car, since the map is being written anyway — and knock and the
knock control's retard are watched after it. **So the map is set by
what this engine's knock control has already said**, not by a
figure from elsewhere.

**What 020 has said** (`open.md` S4, eight drives): cylinder 4
retards at 3,000–4,700 rpm on every drive, whatever the spark; above
5,300 rpm the four drives that ran the extra advance of the capped
load read 1.7–8.7 °CA of retard summed over the four cylinders' means
(4 in 45–96 % of the samples, 2 in about half) and the four that ran
the map's own spark 0.0–1.4. So the capped days' advance was **at the
knock limit above 5,300 rpm on 4 and 2, and clear of it on 1 and 3** —
on a mixture near λ 1, the loop still closed on the capped load;
the fitted load runs open and rich (033.2 0.865 V on `85`), which
knocks later (*general*). 020 was never logged with the load deep on
the cap in its last weeks, nor on the fitted model.

**The cells** (`m59img.WOT_STEPS`; the main spark map `0x0B72C`,
engine speed × load `A6`, 0.75° a step) — **as moved 17/12 night on
the owner's word, before the write: each row's steps on the columns
its own pulls read** (*The load the pulls stand at*, below):

| rpm row | load 110 | 120 | 130 | 140 | 150 |
|---|---|---|---|---|---|
| 4,600 | 65 | 62 → 63 | 59 → 61 | 57 → 59 | 56 |
| 5,000 | 66 | 63 → 65 | 60 → 64 | 58 → 62 | 57 → 59 |
| 5,600 | 69 | 66 → 68 | 62 → 66 | 59 → 63 | 58 → 60 |
| 6,200 | 75 → 76 | 73 → 75 | 71 → 73 | 68 → 69 | 65 |
| 6,520 | 79 → 80 | 76 → 78 | 74 → 76 | 71 → 72 | 68 |

Nineteen cells, at most four steps (3°). **Why by row**: `85`'s pulls
stand at `A6` 138–143 at 4,500–5,000 rpm, 135–139 at 5,000–5,500,
127–135 at 5,500–6,000 and **117–125 above 6,000** (the tenth to the
ninetieth of each band's samples) — so the three rows to 5,600 rpm
go one column to the right and the two above stay where they were:
moved with the rest they would have given 0.9° above 6,000 rpm in
place of 1.5. **Left alone**: the rows under 4,600 rpm (4's retard at
3,000–4,700 is there on every drive, and the row at 4,000 fades the
change out below 4,600); **the cell at 4,600 rpm and load 150** —
nothing above 4,700 rpm needs it, and it is what the pulls read at
4,000–4,500 (`A6` 141–147), S4's band; the columns from 160, which no
pull reaches. Every row still falls with load. **A decision** on
eight 020 logs, none of them on the fitted model; the "little more"
is the second step, taken on what 020 reads, not now.

*As first built* (17/12 evening; 219 cells, `f9f57f23…d5fc`, never
written): all five rows on the columns 110–140, steps 1 2 2 1 at
4,600, 6,200 and 6,520 rpm and 2 4 4 2 at 5,000 and 5,600 — laid out
for "the pulls stand at load 120–128", which they do not.

**The load the pulls stand at, and what the cells give there —
corrected 17/12 night, before the write** (the audit's A011.2,
accepted; `audit-responses.md`). The map's load axis is `A6` (its
axis type, 166, is the register's address), and **`85`'s pulls stand
at `A6` 140 at 4,500–5,000 rpm, 137 at 5,000–5,500, 132 at
5,500–6,000 and 121 above 6,000** — rebuilt two ways that agree to
2: from 003's air a stroke (`altfactor.a6_of`; 518 / 505 / 486 / 447
mg) and from 014.2 times the cap's map times the factor. So below
6,000 rpm the pulls read the map **between the columns 130 and 140,
not at 120–128**: one of 246 samples at 4,500–5,500 rpm lies in
120–128. **And 003.4 at full throttle is this map and nothing else**:
on `85` it reads 0.75 × the map at (engine speed, `A6`) less 22.0°,
to 0.63° rms over 362 samples from 3,000 rpm; the second map the
code can blend in (`0x0B986`, slot `0x0448`, by the weight `D08D`,
`0x20F99`–`0x20FD4`) carries no weight there — fitted, its share is
−0.01 on `85` and within ±0.1 on `alt2`, `alt3` and the two logs of
10/12 — and the three-by-three map of slot `0x0454` (the branch at
`0x20F85`) is not what those samples show. **What the cells give at
the loads the pulls have** (each 003 sample at 80° or more, the new
map less the old at its speed and `A6`) — the corner as first built,
then as moved:

| rpm | samples | `A6` | 003.4 on `85` | as first built | **as moved** | meant |
|---|---|---|---|---|---|---|
| 4,000–4,500 | 19 | 144.5 | 18.8° | +0.1° | **+0.25°** (0–0.75) | — |
| 4,500–5,000 | 113 | 140.4 | 21.8° | +1.1° (0.3–2.9) | **+2.25°** (0.7–2.9) | +2.2° |
| 5,000–5,500 | 133 | 136.9 | 22.5° | +2.0° (1.5–2.4) | **+3.0°** (every sample) | +3.0° |
| 5,500–6,000 | 60 | 131.8 | 24.4° | +2.4° (2.1–2.8) | **+2.9°** (1.8–3.0) | +3.0° |
| above 6,000 | 27 | 121.3 | 32.3° | +1.6° (1.2–2.0) | **+1.5°** (1.2–1.75) | +1.5° |

**As first built the image gave back about half of what `81` ran
over `85` below 6,000 rpm** (+2.2 / +3.4 / +5.2°) and all of it
above, and the cells were left so that night — a first step half the
size, the cautious half on an image that also takes the fuel factor
off cylinder 1 (below), and the audit's own request was that the
cells are not raised to make the first forecast true. **The owner,
the same night, before the write: move the corner onto the columns
the pulls read.** So the image now gives what was meant from the
start — **`81`'s spark to 5,500 rpm and 2° under it above**, 3° at
most — and the audit's request is declined with his word
(`audit-responses.md`, A011.2). **What that costs, said once**: this
is the spark that stood at the knock limit on 4 and 2 above 5,300 rpm
on the capped days (S4), now on a richer mixture that nobody has
read 020 on, in the image that takes 1's fuel factor away; there is
no cautious half left in the first step, so the rule below and the
ear are the whole guard, and "back by half" is the first answer to
anything it reads.

**Predicted before the write — for the corner as moved, 17/12 night**
(003.4 at full throttle, each sample against 0.75 × the new map at
its speed and `A6` less 22.0°, the difference being what the knock
control took): the bands' medians, at `85`'s loads, **21.8 → 24.0°,
22.5 → 25.5°, 24.4 → 27.3°, 32.3 → 33.8°**, each within a step
(0.75°) and less the retard; at 4,000–4,500 rpm 18.8 → 19.1°, under
4,000 unmoved. (*For the corner as first built*: 22.9 / 24.5 / 26.9 /
33.9°.) **020, by the bus' throttle** (below), above 4,700 rpm: 4
retarding in a third to a half of the samples, 2 in under a third, 3
in under a tenth, **1 in under a fifth** (1 loses its factor); the
four's mean retard summed **1.5–5 °CA**, under the capped days' worst
(*for the corner as first built*: 4 in a quarter to a half, 1–4
summed). **The pulls** by the acceleration 2–3 % over `85`'s above
5,000 rpm
(*general*: about 1 % of torque a degree this far under the best
spark) — **under what the bus can tell apart**, so the torque is
said as it reads and is not the gauge; `wot_b7` and the air a stroke
unmoved. *The owner's* word on the pulls is asked for after the
drive, since the seat is what opened S8.

**Cylinder 1 at full load — the mask reaches there** (A011.3,
accepted). The factor's map is the factory's above the idle's two
rows: its last row, 4,000 rpm, held above it, reads 132 at load 110
and 130 — 3.1 % — and the pulls stand past its last column. The
image in the ECU gives that to 1, 3 and 4 (the original to 1 and 4);
**mask `06` takes it from 1: about 3.0 % less fuel on cylinder 1 at
full load, if the factor runs there** — it runs only with bit 6 of
`7B` set and bit 2 of `88` clear (`0x1F08A`), and what those are is
*not known*. (*The note under* `fuel134`, *"the factory's map,
128–130", read the range short.*) **What is known**: 1 has run
without it on `76` (mask `02`, eight pulls, the load on the cap — the
capped days' spark, near λ 1) and on `78` (mask `06`, six pulls), no
020 on either; the mixture at full load on the fitted model is open
loop and rich (033.2 0.865 V — which side of λ 1, not how far). **What
this image cannot tell apart**: a retard on 1 from the spark's corner
and one from 1's leaner mixture come together — there is no 020 on
the fitted model before either change. **The audit recommends the
fuel split and the gate first and the spark's corner later, for that
reason; the owner keeps both in this image** (17/12 night, with that
known). So 1 is read by name on 020, and a retard on 1 is answered as
the rule says whichever of the two made it.

**The rule** (a decision, his to change; **amended 17/12 night,
before the write** — A011.3, A011.4):
- **The samples**: every 020 sample set on the bus by its own time —
  each part of a log by its own fitted offset (`cylscan.align`; `85`'s
  two parts stand 143.4 and 1,825.1 s) — and kept where the bus'
  throttle is on the floor (`drivescan.PULL_THROTTLE`) and the bus'
  engine speed above 4,700 rpm. **Not 014.2 at 80 % or over** (S4's
  filter, *as first written*: "the samples at full load"): on the
  fitted model the load field reads 79–84 % through a pull, and that
  filter drops 99 of `85`'s 290 samples at 4,700–6,000 rpm. A sample
  with no bus frame within 0.2 s is counted as unpaired and said.
- **Said for every drive**, by pull and by band (4,700–5,300,
  5,300–6,000, above 6,000 rpm), for each of the four cylinders: the
  samples, the share that retard, the largest retard, the longest
  run of retarding samples on end, and the pulls it retards in.
- **Read at all** only with eight samples or more in each of the
  first two bands, from three pulls or more. **The rows at 6,200 and
  6,520 rpm are read only by samples above 6,000 rpm**, five or more
  — Part 1 carries two pulls on to about 6,300 for them; without
  them those two rows are *not read*, never passed.
- **Stays** if the summed retard is 5 °CA or under, no cylinder but 4
  retards in more than half of the samples, **no cylinder reaches
  12 °CA** (*as first written*: "4 never reaches 12"), **no cylinder
  but 4 reads 6 °CA or over in two samples**, and nothing was heard.
  The limits are for the bands read; **a single excursion, a repeat
  or a missing band outranks a low mean** (one sample of 12 °CA on 2
  in ten reads 1.2 summed, and is not a pass).
- **Goes back by half** (the steps halved, a recipe built then) on
  any of those, or at once on pinking heard — and the pulls stop for
  that drive.
- **Not read** (020 not logged, or too few samples): nothing is
  concluded, there is no second step, and the next captured drive
  logs 020 with its pulls before anything else. **Two captured
  drives on end without a reading and the corner goes back to the
  map's own** — it is not kept unread.
- **The second step** — the "little more", one or two steps on the
  same cells — only when two drives have read 1.5
  °CA or under summed with every band read, and on his word.
- **Whatever it reads, 4's retard below 4,700 rpm is S4's**, not this
  map's, unless it grows against the eight drives of S4's table.

**Fuel and spark, decided apart** (A011.3: the fuel's fall-back
carries the same nineteen cells, so going back to it undoes nothing of
the spark). The warm stop reads the fuel (*`fuel34b`*, "How it is
scored") and the pulls read the spark, and each picks its own half of
the next image:

| the fuel \ the spark | stays | back by half | not read |
|---|---|---|---|
| **stays** | this image stays | `fuel34b…gate` + half the corner | this image, 020 first on the next drive |
| **against** | `fuel134-adv8-swing6-throttle-gate-wot` (`768c2be3…c1e7`) | `fuel134…gate` + half the corner | `fuel134-adv8-swing6-throttle-gate-wot`, 020 first |
| **undecided** | this image, the stop repeated with a cut | `fuel34b…gate` + half the corner, the stop repeated | this image, both repeated |

The half-corner recipes are built when one is called for; the two
images without the corner exist (`fuel34b-adv8-swing6-throttle-gate`,
`cf9e15fc…a434`; `fuel134-adv8-swing6-throttle-gate`,
`9e93476a…35af`) and are what goes on if the corner is taken out
whole (pinking heard on the half step, or two drives unread).

**020 has no bus signal**: the retard is seen only in VCDS, so "020
with the pulls of every captured drive on this image" is Part 1's
step 8; the fault memory is read at every session as always.
**These drives read the rule on cool air**: 5–10 °C outside in the
week of the write (*the owner*, 17/12) — the kindest air for knock
(*general*: a cooler charge knocks later), so two clean drives now
say nothing of July. **A decision**: whatever spark stands in the
map then, 020 rides with the pulls again on the first captured
drive at about 20 °C outside or over and is read by the same rule;
a drive on 95 RON is outside what any of these read.

## After a change — why, and how it is read

**Every change on the car is read by every reading the tools make, not by
`IdleHealth` alone** (*the owner*, 29/11). `tools/changecheck.py` measures
the capture after the change — the idle, cylinder 3 and the others, the
governor on the bus, VCDS at the warm standing idle, 032, the cold start,
the drive off idle and the pulls, the temperatures; about sixty figures —
into `docs/engine-health/captures.csv`, and sets each against the same
figure of **every capture since 24/9** (*the owner's choice*, 29/11)
and of the captures before the last change, in their own drive-to-drive
noise. `docs/engine-health/captures.svg` draws the twelve that read a
change best, capture by capture, the changes marked.

**Why the protocol is fixed**: a figure compares only with the same
figure taken the same way. The 25 minutes because 3's first swell comes
12–24 minutes into a warm stop (`open.md` S1, *The swell's shape*); the
pulls because the air a stroke at full throttle and the torque the
acceleration needs are where the meter's two states show (H23; a belt
a tooth out would have shown there too, H24, settled 8/12), with 003
logged through them; 014 001 003 because they give 014's misfires,
the lambda controller, the air, the advance and the spark's gain
together. **One capture shows only a change larger than the spread
between drives** (*Where it stands*, `open.md`: the grade over minutes
2–10 of a long warm stop has run 45–70 since 12/10 with nothing
changed); anything smaller wants a second capture or the display's
days. **The circumstances are figures too** — the stop's length, the
high revs before it, the oil, the tank, whether 032 began at zero — and
**the longest stop is read in two fixed phases**, minutes 2–10 and
10–25.

**Each change is predicted before it is made**, and the verdict is read
on the prediction (`changecheck.py check NN --expect ... --record
CHANGE`): with some sixty figures, one or two shift by chance on any
drive, so a figure nobody predicted is only watched, and counts when a
second drive repeats it. *KEY+* and *KEY-* say which way a hypothesis
moves it, *KEY=* that it should not move, and *@H* which hypothesis says
so; each outcome is kept in `docs/engine-health/predictions.csv`, and
`changecheck.py score` gives each hypothesis's record, read when the
ranking is.

- **Done, their predictions and readings kept** in
  `docs/engine-health/predictions.csv` (`changecheck.py score`) and in
  `idle-log.md`: Step 1, the belt, the pump and the alternator (`63`,
  8/12: H0's `common=` and `grade=` met, H24's not shown, H24 settled);
  the earth point C (4/12, read by hand: 004's gap and 032's idle cell
  not met, `refuted.md` C27); the throttle body's plug (`65`, 8/12: H0
  met, H8's `hunt_rpm-` not shown); **Step 2, the earth point's rings**
  (`66`, 10/12, `changecheck.py check 66 --record "Step 2 ECU earth"`:
  H22's `grade=` met, `a032_idle_after+` not shown — −3.1 from zero, as
  after 4/12's reset; the drives after it, −6.3 and −5.5, back in the
  band, so `a032_idle_after+` not met and C27 stays settled, 10/12).
  **`ecu2`, Stage Z at 4 steps** (`67`, 12/12, `changecheck.py check 67
  --record "ecu2 Stage Z 4 steps"`): `advance-` met (0.4° against 3.5),
  `rpm=` met; `air+ throttle+ inj+ fuel_lh+` not shown — each 2–5 %
  up, inside the range, 055's learnt air −0.98 against −1.04 g/s: the
  mechanism ran, a few per cent and not the fifth reckoned; the cover's
  `weak3- misf014- swell_share- grade-@H1` not shown, inside the range,
  though the stop had no swell at all (`idle-log.md`, 12/12; `open.md`
  S1, *On Stage Z*). The prediction and its reasons: `git show
  ca9ab29:docs/engine-health/plan.md`, *After a change*; the session,
  *`ecu0`, `ecu1` and `ecu2`*, the same. **`ecu2b`, Stage Z's second
  drive** (`69`, 13/12, `67`'s `--expect` again, `--record "ecu2 Stage
  Z 4 steps, second drive"`): `advance-` and `rpm=` met again (0.3°);
  `air+ throttle+ inj+ fuel_lh+` not shown again (3.22 g/s, 2.93°, 38.0,
  1.16 l/h, each up and inside the range); the cover's four not shown —
  **`67`'s calm stop did not repeat**: a swell from the fifth minute to
  −25 %, then 17 minutes unbroken on the floor; the slow swing the
  lowest of 40 (`idle-log.md`, 13/12; `open.md` S1, *On Stage Z*).
  The text as it stood: `git show d8cbf35:docs/engine-health/plan.md`;
  *Step 2's three drives*, `git show 0f4f552:docs/engine-health/plan.md`.
- **The spark series** (12–14/12), each image read against the one
  before it (`changecheck.py check NN --record`; the predictions as
  they stood, `git show 8a72062:docs/engine-health/plan.md`; the three
  images of every row, not in the plan, predicted 14/12 in the cloud
  before `changecheck.py` read them, from that file's table *What each
  image does* and nothing measured since — the laptop's rough figures
  for their warm stops were in the session's commit message and were
  seen — their keys and outcomes in `predictions.csv`): **`ecu3`, idle
  rows only** (`70`, recorded
  on its mechanism only, *decision*: its H13 keys rested on a spark the
  image did not give): `advance-` against (2.8°), the air, throttle,
  injection and fuel not shown (the original's), `rpm=` and `common=`
  met — **the image did not reach the warm idle**. **`ecu3c`, 8 later,
  every row** (`71`): `advance- air+ throttle+ fuel_lh+ rpm= common=`
  met, `inj+` and `hunt_rpm-` not shown, `floor_d3-@H13` not shown,
  `floor_d3=@H1` met, `weak3+@H13` against. **`ecu5c`, 8 earlier,
  every row** (`72`): `advance+ air- throttle- inj- fuel_lh- rpm=
  common=` met, `hunt_rpm+` not shown (+1.9), `floor_d3+@H13` not
  shown, `floor_d3=@H1` met, `weak3-@H13` not shown. **`ecu6`, 10
  later, every row** (`73`): `advance- air+ throttle+ inj+ fuel_lh+
  rpm= hunt_rpm-` met, `common=` against (+2.6), `floor_d3-@H13` not
  shown, `floor_d3=@H1` met, `weak3+@H13` not shown. **Read as one
  curve** (`open.md` S1, *The spark series read*): 3's floor −0.13 ±
  0.09 points a degree, a slow burn's +0.4 six errors away (`refuted.md`
  C37). `ecu3b`, `ecu4` and `ecu5` as planned (idle rows only) not run.
- **`ecu7`, the steep spark** (`74`, 14/12, `changecheck.py check 74
  --before 58-66 --record "ecu7 steep spark"`, against the original's
  December stops as the prediction was written): `spark_gain- advance-
  common+ air= fuel_lh= throttle=` met, `hunt_rpm-` not shown (−1.6,
  the lowest of 45), `floor_d3=@H1` against (−9.4 %, −2.6); the fast
  band 2–3.5 Hz up, the seat worse — **not kept** (*`ecu8` — why*,
  *`ecu7` read*; `open.md` S1, *`74`, the steep spark, read*).
- **`ecu8`, the idle at 860 rpm** (`75`, 14/12, `changecheck.py check
  75 --before 73 --record "ecu8 idle 860"`, against `stagez-10.bin`'s
  `73` as the prediction was written): `rpm+ air+ fuel_lh+ spark_gain=`
  met, `advance=` against (−6.1° against −4.4, −4.1); the seat and
  the swings with the tenth back `73`'s — **the flywheel not the
  lever** (*`ecu8` read*; `open.md` S1, *`75`, the idle at 860 rpm,
  read*).
- **`ecu9`, the spark 4 earlier on the original — superseded** (15/12:
  the owner's order after `79` puts 4 earlier on the fuel image, and
  after `80` on 138 at once, 8 rather than 4, *`fuel134-adv8`*; its prediction as it
  stood, kept for the per-degree figures; `advance-4.bin`, every row;
  *reasoned*, 14/12 evening, before it is written, from the spark
  series read as one curve, *Which image stays*, and `72`, +8, read
  half way): `changecheck.py check NN --expect advance+ air- inj-
  fuel_lh- throttle- rpm= common= hunt_rpm+ floor_d3=@H1 --before 58-66
  --record "ecu9 advance 4"`, against the original's December stops
  (the image is the original's plus 4, not `idle860-z10.bin`'s, which
  it follows). In figures: the advance at the warm stop about 6–7°
  (the original's 2.7–3.5, `72`'s 9.8); the air about 2.9–3.0 g/s and
  the fuel 1.03–1.06 l/h (`72` 2.78 and 0.99); the throttle 2.1–2.4°;
  780 rpm, 797 on the bus (an independent review, 14/12 night, before
  the write, predicts the same on its own: 6–7°, 2.9–3.0 g/s, 1.02–1.06
  l/h, and 014 not lower). The slow swing about a third of an rpm rms
  above the original's (+0.11 a degree): **likely inside its own
  spread, so `hunt_rpm+` may read "not shown"** and the seat decides;
  the common part and the grade a little finer, inside the range. 3's
  floor where it was (`refuted.md` C37). **Cylinder by cylinder**
  (*reasoned*, 14/12 night; `open.md` S1, *The spark series, cylinder
  by cylinder*): on 3's floor 2 between −1 and +7.5 % and no minute of
  4 under −9 % — the pattern of the images after top dead centre not
  there, as on `72`, and the grade's steady part gone with it. **Against it**: the seat
  calmer than on `72` and no worse than on the original — then this is
  the image that keeps the fuel without the unrest; the seat as on
  `72` — the slow swing is felt from a few degrees early, and the
  choice is between the original and `stagez-10.bin`.
- **`fuel34b-adv8-swing6-throttle-gate-wot` — confirmed 17/12
  evening, its predictions written before any write**: the fuel's,
  *`fuel34b` — the four cylinders by pair*, above (`--expect d2+ d1-
  weak23- weak14+ cover014+ fuel_lh= rpm= advance= air= --before 85`;
  `lambda_sd=` not read, 033 giving way to 020); the spark's, on
  003.4 and 020 through the pulls, *The spark at the top*; the
  gate's own, *Misfire detection's load gate*.
- **The image of both — `fuel134-adv8-swing6-throttle`: read 17/12**
  (`85`; `changecheck.py check 85 --expect lambda_sd- weak23- weak3-
  weak14= fuel_lh= rpm= advance= air= wot_b7+ --before 81 --record
  "fuel134-adv8-swing6-throttle"`; `open.md` S1, *`image` read*, H23,
  *`image` read*): `lambda_sd-` and `wot_b7+` as predicted, `weak14=
  fuel_lh= rpm= advance= air=` as predicted, `weak23-` and `weak3-`
  not shown (out of one drive's reach, as written below). **The
  swing's gauge: met** — the detrended spread **0.78 %** (0.70–0.91
  predicted; met at 0.97 or under), the probe switching (1,005
  crossings), the three minutes of 033 alone 0.78 %, peaks +1.02 /
  −1.04 %. **2 not worse** (−11.7 % against −20.4; no P0302; the
  first 25 minutes' level, read beside it, −10.8 by the stop's
  minutes, as `82`'s) — **so the swing's cells stay**. **The fit's gauges**:
  (1) 006.4 −1.6 % at the end — **met**; (3) every pull high, the
  load field 79–84 %, and **six full-throttle samples at 99.5 %, each
  the first after the throttle reopened on an upshift**, none in a
  pull's steady part — said as it reads, the half not dropped for
  it; **(2), the factor standing still, is the one gauge still
  open**: its morning's drive was dropped for the next image (*the
  owner*, 17/12 evening), so it is read on 006 at the end of that
  image's drive and at the start and end of the sessions after it —
  met if 006.4 comes back to within 5 points of zero after the
  write's reset and is within 3 points between a session's start and
  its end. **Read beside
  them**: 055's learnt air up 0.35 g/s by the stop's end and 0.61 by
  the drive's (0.5–0.9 predicted); the cranking 704 ms; no fault
  stored but the cut's P1240; the plain spread 1.16 % (the lowest of
  39); the weak strokes as counts 3 77 of 11,713, 2 73 of 11,680, 1
  and 4 26 of 23,384 — inside the spread between `81` and `alt1`;
  **the tip-ins not read** (no tool reads them yet; *the owner*
  reports them cleaner). 014 at the stop not read at all: the crank
  wheel unlearnt (*Misfire detection's load gate*). **The prediction
  as it was written** (the swing at 6 / 20, *the owner*, 16/12 night;
  *reasoned*, the same night, before the image is built on the laptop; *The throttle model's fit* and *A
  larger step, asked*, above): `changecheck.py check NN --expect
  lambda_sd- weak23- weak3- weak14= fuel_lh= rpm= advance= air=
  wot_b7+ --before 81 --record NAME`. **Each half on its own gauge**
  (*How one image is read*).
  **The fit's**: (1) **006.4 at the drive's end between −10 and
  +5 %** (predicted −6 to +3: the two drives held out settle at
  0.95–1.02 inside the window; it starts at −10.2, the reset value);
  (2) **the factor standing still, read on 006.4 itself on the
  morning's drive** (014 006 003): from the tenth minute of driving
  its stable minutes within a band of 0.08, where `alt1`'s moved from
  0.63 to 0.90 within one drive; (3) **every pull high** (`wot_pulls`
  all H; `wot_b7+` against `81`'s 160 needs 180.2 — the
  prediction's figure, on the history through `82`; reckoned again it
  is 176.3 through `83` and 172.5 through `84`, A010.2; `85` read 192,
  over all three, and every pull's own class is H) and no paired
  sample of a pull with the load field at 99.5 %, **pull by pull with
  its samples counted** (`altfactor.py` prints 003's own and the
  unpaired: `alt1` 54, 27 of them unpaired) — a pull with no paired
  sample is not read, never clear. **Met** with all three; **not
  met** if 006.4 ends under −15 % or falls under it on the morning's
  drive after its tenth minute — the model still misfits and the half
  goes back; anything between is said as it reads, and a second drive
  settles it. **The night's trace, rebuilt from 014 and 003, is the
  factor times the intake air's term** (*corrected 16/12 night,
  A009.3: the band and an "under 0.85" were first put to it*): at
  `alt1`'s stop 006.4 stood at −24.2 % while the product went 0.705 to
  0.752 with the air, and against 006.4 alone 59 of its 100 stable
  minutes miss by over 0.02; a factor of 0.906 at 66 °C reads 0.843.
  It is shown and judges nothing. **Read beside them, not judged**: 055's learnt air
  after its relearn (predicted up by 0.5–0.9 g/s, the idle air's gain
  back at about 1.05 from 1.45), the cranking time, the phase after a
  cold start running, any fault a check stores, and **the tip-ins**
  — weak strokes and the injection time in the second after the
  pedal moves to 15–45°, against `81`'s and `alt1`'s (the fit's own
  risk is a lean tip-in; *the owner's* hope the jerk at a light
  pedal, S30 — the crawl's flicks are predicted unmoved).
  **The swing's**: the item below, word for word, with two changes
  for 6 / 20 — **the detrended spread predicted at
  0.70–0.91 %** where 8 / 28 has 0.94–1.03, **met at 0.97 % or under**
  (half-way from the prediction's middle to the lowest stop on
  record), not met at 1.14 % or over as before; and for the three
  minutes of 033 alone **the jump about 1.0 %** (one step of the
  display, seldom two), the ramp two fifths lower, the period as it
  was. **A third thing read, not judged**: the
  plain spread and the share of samples at −1 % or under of the
  plain value — the slower loop's cost, if it has one, shows there.
  3's floor, the weak strokes and 014 at a standing idle are
  predicted unmoved by the fit; **if they move with the swing's
  gauge unmoved, that is the image's, and no proof that the factor
  reaches the misfires** (`roi-plan.md`, step A; *reworded 16/12
  night, A009.7*). **The three minutes of 033 alone** carry no engine
  speed: that all of them is the standing idle is checked on the bus,
  then `swingscan.py shape LOG --standing` (A009.5); they never enter
  the 25 minutes' figure, which is `shape LOG --from S --to S+1500`
  (`81`: 1.17 %, 1,150 crossings).
- **`fuel134-adv8-swing`, the lambda controller's smaller swing**
  (*reasoned*, 16/12, before the image is built on the laptop; *The
  lambda loop in the code*, above): `changecheck.py check NN --expect
  lambda_sd- weak23- weak3- weak14= fuel_lh= rpm= advance= air=
  --before 81 --record "fuel134-adv8-swing"`. **The mechanism's own
  figure first** (*rewritten 16/12 evening, before the image is
  written; A008.1, accepted. As first written: "033.1's spread at the
  warm stop about a sixth to a fifth under `81`'s 2.2 %, about
  1.8 %" — 2.2 % is `lambda_sd`, the plain spread, most of which on
  `81` is the controller's mean wandering over minutes and not the
  cycle the gains set*): the controller's jump 16 × 28 in place of
  16 × 34 — 1.37 % of its unity where 1.66 % was — and the ramp a
  fifth lower, so **the detrended spread of 033.1 over the stop's
  first 1,500 s** (each sample less the mean of those within 5 s of
  it; before the cut) **about a sixth to a fifth under `81`'s 1.17 %:
  0.94–0.98 %** — under every warm stop on record (1.14–1.38 %, the
  original's and the fuel images' alike; `79` 1.21 over the same
  1,500 s) and under every five-minute window of `79` and `81`
  (1.14–1.25). **Met at 1.05 % or under, not met at 1.14 % or over,
  between the two not shown** (a decision: half-way to the prediction,
  and the lowest stop on record). Beside it, read and not judged: the
  samples at −1 % or under of the detrended value (`81` 384 of 1,669,
  23.0 %; `79` 24.7 %), and **033.2 still switching** (`81` 1,150
  crossings of 0.45 V in those samples). **The plain spread,
  `lambda_sd`, is reported apart and decides nothing of the
  mechanism by itself**: on `81` alone it read 3.05 % in minutes 0–5
  and 1.23 % in minutes 15–20 with the detrended 1.16 and 1.20 — it
  follows the mean's wander, and with the wander as on `81` a cycle a
  fifth smaller would bring 2.22 only to about 2.1, short of the
  1.89 its score needs. **The period is not read** (0.9 s a sample).
  **Then the claim**: 3's
  and 2's weak strokes fewer than `81`'s 7.5 a thousand on the pair
  (3: 8.9) — the low band's share of them down, 3's deep ones (≥ 15
  rpm; `81`: 21) and 2's read apart — with 1 and 4 where they were
  (1.1), and the fuel, the speed, the advance and the air unmoved
  (0.97 l/h, 780 rpm, about 8.6°). **`weak3-` and `weak23-` cannot
  score "as predicted" against `81` alone** (A008.2, accepted): with
  the drive-to-drive spread of those rates (4.8 and 6.2 a thousand) a
  move would have to pass −4.7 and −9.9 a thousand, under zero, and
  `check` now prints that; they stay in the `--expect` for the record
  and read "not shown" whatever the drive brings. **The weak strokes
  are read as counts**, over the stop's run to the cut under the
  cut's names (`swingscan.py command`), against `81`'s: 3 **95 of
  10,046** strokes (51 / 31 / 13 in the loop's low, middle and high
  band; deep 35), 2 **51 of 10,041** (18 / 26 / 7; deep 14), 1 and 4
  20 of 20,071 — strokes read, weak and deep, 2 and 3 apart; **one
  drive of them is a description, not a verdict** (the spread between
  drives on one image is as large as the whole rate), and the
  thresholds are reckoned again whenever `captures.csv` gains a row.
  032's idle cell and 014 are not
  predicted: the mean is not meant to move, and 014 reads with the
  load. **Two baselines for the weak strokes, and they disagree** (`81`,
  above; **`alt1`**, the same image, its 53 minutes to the cut: 3
  **77 of 20,512** strokes (31 / 32 / 14; deep 23), 2 **81 of
  20,526** (24 / 40 / 17; deep 18), 1 and 4 30 of 41,098 — 3's rate
  3.8 a thousand against 9.5, 2's 3.9 against 5.1, with nothing
  changed); for the loop's spread `81` and `79` over the
  same 1,500 s and every warm stop before them, and not `alt1`, which
  logs no 033: the
  drive reads the mechanism's figure and the seat, and a move of the
  weak strokes inside the spread between drives is watched, not
  counted. **Against it**: the detrended spread unmoved (the image
  did not reach the idle's cells, or the wait and not the gains set
  the swing); the low band's tail as on `81`; 2 worse.
  **The rule** (*the owner*, 16/12 evening, in answer to A008.1 —
  "the data first; the seat enters only when I say outright that I
  dislike it or that it is much worse; what I feel is secondary and
  very subjective". *As he had confirmed it that morning: "the seat no
  worse and `lambda_sd-` met — the image stays and the days read it
  on the display; the seat worse — `fuel134-adv8.bin` back"*):
  **read on the detrended spread, not on `lambda_sd`**.
  **Met (1.05 % or under) and 2 no worse — the image stays** and the
  days read it on the display. **Not met (1.14 % or over) —
  `fuel134-adv8.bin` back**: the image did not reach the swing and
  nothing is kept that does nothing. **Not shown (between) — the image
  stays for one more reading** of the same stop with 033, which
  decides; never a third. **2 worse — `fuel134-adv8.bin` back**,
  whatever the spread. **Worse is** (*the owner's agreement*, 16/12
  evening, to the cloud's proposal. *As written since `fuel134b`: "2
  under −10 % for five whole minutes on end where `81` had none" —
  overtaken by `alt1`, where on `fuel134-adv8.bin` itself 2 stood
  under −10 % for 48 minutes on end*): **2's level over the warm stop**
  (`cylscan.py --minutes`, the cut's names, the whole run with the
  cut's strokes out) **lower than the lower of `alt1`'s and `alt2`'s
  by more than those two differ** — `alt1`'s is −13.7 %; **`alt2`
  had no stop a cut names (nor `alt3`), so `81`'s −7.0 % stands in
  for it** (*a decision*, written before; reckoned 17/12): **worse is
  under −20.4 %** — **or P0302 stored on this drive** where `alt1` stored
  none (read before the cut); 2's weak strokes, one drive of counts,
  do not decide it. **Beside it, read and not judged** (A009.6): 2's
  and 3's level and weak strokes over the stop's first 25 minutes,
  the same length in every drive (2: `79` −6.7, `80` −8.1, `81` −6.6,
  `82` −10.8 %). A 2 that is not worse by this rule is not a 2 shown
  better. **On the one image** the rule keeps or drops the
  swing's cells (*One image or two*, *How one image is read*). **The seat overrides only on his outright word** — he
  dislikes it or it is much worse: then `fuel134-adv8.bin` back,
  whatever the figures; with no such word it is not weighed. The
  three cases the morning's rule left open (the seat no worse and the
  figure not shown; 2 worse with the seat unchanged; the wording of
  its second half) are closed by this.
- **Step 3, repair A — the soak of 3's and 4's chambers and inlet
  ports, and the EPR flush**: `--expect floor_d3+@H13 swells_h-@H1
  grade-@H1`, with `common-@H13` if 1 and 2 are soaked too (*Step 3 —
  why*, above).
**Between captures, the display** (*the owner*, 29/11): every drive's
summary (0x606) is photographed into an album of its own and written into
`docs/engine-health/display.csv` by `tools/displaylog.py`; `compare` sets
the drives before a change against the drives after it. Ten drives a side
read a move about three times smaller than one capture; the display has
no phases, no VCDS and no governor, so the capture stays the reading of
what moved, the display how far it holds.
