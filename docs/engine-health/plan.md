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

## Next — 032 at the end of the three drives after Step 2

**032 and 055 for 20 s at the end of each of the next three drives**,
the date and the kind of drive with each.

**Later, no date: `first3`** — a captured drive with nothing changed,
VCDS 014 003 020, a few full-throttle pulls and a warm stop of at least
10 minutes (*the owner*, 10/12: "the 020 another time").

## Step 4 — the air mass meter's plug measured from behind

No date; **before Step 3** (*the owner*, 10/12), any day; nothing on
the car is changed. The plug's rear cover off, the plug left on the meter;
**every probe from behind, along the wire, never between two pins**;
the scope's earth clip and the multimeter's black lead **only on the
battery's minus post or bare body metal**.

1. **Which pin is which**, ignition on, engine off, the multimeter
   against the battery's minus: each of the five pins' voltage. The
   figures into the chat before going on.
2. **The earth's drop**: warm, the engine running, the multimeter on
   **mV DC** between **the meter's earth pin** (from 1, about 0 V) and
   the battery's minus post — at idle, then held at about 3,000 rpm in
   neutral; then the same with the black lead on bare metal by the
   earth point by the ECU (the dashboard's top off, as for Step 2).
   Each figure into the chat.
3. **The signal**: at a warm idle, the multimeter on **the signal pin**
   (from 1, about 1–2 V) against the battery's minus, VCDS 003 running
   at the same time; the multimeter's figure and 003's g/s read
   together, three times a minute apart.
4. **The scope**: the LHT00SU1's input straight on the signal pin, **no
   divider**; `injscope.py capture --label maf --count 40` at a warm
   idle, then 40 more held at about 3,000 rpm in neutral.
5. 032 and 055 for 20 s and the fault memory.

## Step 3 — the combustion chambers decarbonised (6s)

**In the spring, on a warm day** (*the owner*, 10/12), after Step 4,
**the oil flushed with BG EPR in the same day**. The labels win on
amounts and times.
1. **Before**: 032 and 055 for 20 s, cold.
2. The engine warm, the oil at 80 °C or more; the car standing, the
   parking brake on, a helper holding about **2,000 rpm**.
3. **The cleaner drawn in slowly** through a vacuum hose after the
   throttle (the brake servo's, or the intake's port that reaches all
   four), **over about 3 minutes**, the speed held; **never fast and
   never at idle** — it can stall the engine and lock it with liquid.
4. The engine stopped, warm, and **left to soak 2.5–3 hours**.
5. Started (smoke is expected), idled two minutes, then **a brisk drive
   of 20 minutes or more**, the revs used.
6. **The oil flushed with BG EPR and changed, as on 26/10**: two cans,
   each run 30 minutes at about 1,250 rpm, drained hot, a Bosch filter
   between; then the VW filter, a new VW drain plug at about 30 Nm and
   the oil, about 4 l.
7. **055 and the fault memory** (`--groups 032 055 --seconds 20`): 055
   outside ±1.50 g/s → a warm standing idle, nothing touched, until it
   is back inside (26/10: about 13 minutes); the codes cleared only
   after that reading.
8. **A captured drive by the protocol** (below), another day.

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
below — 032's idle cell is read from then on against C27, over the
three drives after Step 2 (*Step 2's three drives*); `first3` (014 003
020) has no date. What follows is the reading as written for the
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
  two states*; none logged since 2/12). Each read against the drive's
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

## Step 2's three drives — why, and how they are read

**Step 2, done 9–10/12** (*the owner's decision* of 2/12;
`idle-log.md`): the earth point by the ECU — two brown wires, one from
each of the ECU's connectors, on a flanged bolt, found corroded 16/11
and brushed 24/11 with their crimps left — given new rings, crimped
and heat-shrunk; **the drop not measured** (*the owner*, 10/12). **Why
three drives**: C27 named what would revive it — **the idle cell
nearer zero after the crimps are renewed** (the first drive after the
brushing, 25/11, put it at −1.6 %, back at −6.3 by the next day;
`refuted.md` C27) — and with the voltage not read, 032 decides alone;
**and H22** (`open.md`): an ECU that sees less voltage than the
injectors get over-allows their opening delay and runs rich at idle
(*reasoned*), the sign of 032's idle cell. **Its captured drive**
(`step2`, `66`, 10/12; *After a change*, below): from zero to −3.1 /
+7.0, as the first drive after 4/12's reset — one drive from a reset
says nothing yet. **How they are read**: the idle cell at the end of
each, with that day's cold starts, the minutes of oil above 90 °C and
the last warm idle's length (`lambda-adaptation.md` T2): **nearer zero
than −3.9 at the end of all three** revives C27's earth form, read
with the owner (H22, `lambda-adaptation.md` M2, M3); **back to −4 to
−9** leaves it settled. **On fresh adaptations** 014 stays silent at
idle for a drive or more (`66`, 5/12, `54`, `42`; `open.md` S3), so
these drives' 014 is not a reading of the idle. The light switch the
same evening sits on the lamps' side of the feed (H22, 27/11): nothing
predicted for it (*reasoned*). The water in the ECU's bay is part of
this repair (H22, *Water in the ECU's bay*).

## Step 4 — why, and how it is read

**The owner's decision** (3/12): the plug's rear cover comes off (found
at 8ae), so its pins can be reached from behind with the meter running;
**before Step 3 since 10/12** (*the owner*), Step 3 waiting for the
spring.
**Why**: H23 and `lambda-adaptation.md` M2 claim a contact on the
meter's earth (contact 3, which carries the heater's current as well
as the signal's reference) that lifts the signal, more with more air.
What the captures show since is the other way: eight of the seventeen
drives on the original map read 13–17 % *low* at full throttle (and
`66` low for its first nine pulls, then high) with the
same acceleration — the reading low, not the air (H23, *What the maxima
follow*, 9/12), which an earth lifting the signal would not do. The
step as written reads the earth and the pins at rest and in neutral,
so a supply that sags only at a pull's flow would pass it unseen
(*reasoned*; kept as it is, *the owner*, 9/12), and **the signal on
the scope through a drive** (proposed 10/12, `open.md` H23, *ECU
software*) **is declined** (*the owner*, 10/12: the plug too cramped
to drive with the probes on it); `first2`'s 004, read
on `step2` (`66`, 10/12, in both states), found neither a sag at the
pulls nor warm air at the meter (`refuted.md` C35). **No change, so no
`--expect`.**

**Which pin** (Bosch's sheet for the HFM 5, pp. 56–57 of its sensor
catalogue, `open.md` H23, *What the literature says*; *until 9/12
general knowledge, not from a datasheet*): 1 the intake air
temperature (G42; 4.6 V with the plug off, 15/11), 2 the supply,
+12 V (8–17 V at under 0.1 A), 3 the signal earth, to the ECU (its
pin 12), 4 the 5 V reference, 5 the signal — **hence reading 1 first**; the step
names the pins by what they read, not by number. **Why from behind and
the clip on the battery**: a probe slipping from +12 V onto the
reference or the signal puts 12 V into the ECU's input.

**How it is read**:
- **The earth's drop** (2): a few mV is a sound contact; **tens of mV
  rising with engine speed** is the contact M2 describes, its size the
  heater's current times its resistance — and the drop from the meter to
  the ECU's earth is the one the signal carries. Taken after Step 2's
  rings since 8/12 (*the owner's order*), so it reads the renewed earth.
- **The signal against 003** (3): one point of the meter's curve, kept
  beside 003's g/s for the next time. This meter's own curve is not in
  the repository; Bosch's five published HFM 5 curves give about
  1.3–1.7 V at the idle's 3.3 g/s, one per cent of the air being
  3–5 mV there (H23, *What the literature says*). **It does not read
  the two states**: part throttle reads alike in both and only full
  throttle low (H23, *Only with the throttle open*, 10/12 evening;
  *until then this said they differ by about 20 mV at idle*).
- **The scope** (4): eight bits over ±10 V is a step of 78 mV, about 5 %
  of an idle signal near 1.5 V — **too coarse for an offset of a few per
  cent**, which 2 measures; it is for **dropouts and spikes**, a
  contact breaking for milliseconds that b6's 10-ms frames and 003
  would smooth over. A steady trace with the intake's pulsing is sound;
  a drop towards 0 V or a jump of a step or more that is not the
  pulsing is a contact.

## Step 3 — why, and how it is read

**The owner's decision** (8/12 evening): `open.md`'s 6s, kept for later
since 17/11, enters the plan after the earth point, with no date — a
warm day — and the owner sceptical: every cleaner so far (the DFI can,
Liqui Moly, two 44K Platinum tanks, the hydrogen) moved neither 3's
part nor the common part (`open.md` H13). **Why this one differs**: the
others were fuel additives or a gas, diluted in the charge; this puts
the cleaner itself on the crowns and valves and **leaves it there hot
for hours**, the one documented aim at chamber and valve carbon short
of the head (GM PIP5029F, bulletin 16-NA-383, *general*; `open.md` H1,
the fourth research). **No maker gives a recovery rate**; GM repeats it
if the first improved. **Which product**: not settled — GM's own Top
Engine Cleaner (ACDelco) is the one the bulletin names; a petrol intake
cleaner sold for running through the intake does the drawing-in but not
necessarily the soak (*decided*: the soak kept whatever the product).
**Why a vacuum hose**: the cleaner reaches every cylinder only after
the throttle; how evenly it divides among the four is not known.

**In the spring, with the oil flush, after Step 4** (*the owner*,
10/12): the cleaner thins the oil and the step changes it, so it waits
for a warm day in the spring rather than put the oil changed on 26/10
out early; the flush is BG EPR as on 26/10, aimed at ring-groove
deposit (H13's ring form, `open.md`). **The capture after reads the two
together and cannot tell them apart** (*decided*: one oil change, the
owner's choice); 26/10's flushes moved nothing known on the idle
(`idle-log.md`), so the prediction stays H13's. **Why item 7**: on
26/10 the half hour held at 1,250 rpm left P0507 after each flush and
P1582 after the second, 055 at −2.78 g/s against VW's ±1.50, and the
engine nearly stalled after two warm starts; 055 learns only at a warm
standing idle and came back inside the limit after about 13 minutes of
it (`vcds/vcds-step6a-055-relearn-014-055-001.csv`; −0.97 after
37). The capture is read on an idle air adaptation that has relearnt,
not on the flush's speed held.

**Predicted before it is made** (`changecheck.py check NN --expect
common-@H13 grade-@H13 floor_d3+@H13 --record "6s decarbonisation and
EPR flush"`): H13's list-A form moves the common part and the grade
down, the scatter's order 3 > 4 ≈ 1 > 2 kept; its list-B form, and its
ring form with the flush, bring 3's floor nearer zero; nothing moving
reads against both forms or for a cleaner too weak — told apart only
by a second application, which GM allows. 032, 055 and the
full-throttle air are watched, predicted by nothing.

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
  after 4/12's reset; the three drives after it decide, *Step 2's three
  drives*). The text as it stood: `git show
  d8cbf35:docs/engine-health/plan.md`.
- **Step 3, the decarbonisation (6s) and the EPR flush**: `--expect
  common-@H13 grade-@H13 floor_d3+@H13` (*Step 3 — why*, above).

**Between captures, the display** (*the owner*, 29/11): every drive's
summary (0x606) is photographed into an album of its own and written into
`docs/engine-health/display.csv` by `tools/displaylog.py`; `compare` sets
the drives before a change against the drives after it. Ten drives a side
read a move about three times smaller than one capture; the display has
no phases, no VCDS and no governor, so the capture stays the reading of
what moved, the display how far it holds.
