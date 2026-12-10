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

## First — three captured drives, nothing changed

The MFD stays out; three ordinary drives on three different days, each
a laptop session:
1. 032 and 055 for 20 s and the fault memory, cold, before the start.
2. The USBtin capture from before the ignition, VCDS throughout:
   **`first2` 014 003 004, `first3` 014 003 020**.
3. The drive as the day needs it, the oil to 90 °C, **with a few
   full-throttle pulls in 3rd or 4th** where it is safe; **a warm stop
   of at least 10 minutes** in the everyday state (a petrol station if
   the traffic gives none).
4. **One of the three by the protocol** (below): the pulls and the
   25-minute warm stop — done on `first1`.
5. 032 and 055 for 20 s and the fault memory at the end ("konec").

Between them, 032 and 055 for 20 s at the end of every other drive, the
date and the kind of drive with each.

**On the laptop, "jedeme plán" starts the next of them** (*the owner*,
8/12): the laptop session as `CLAUDE.md` gives it (*Sessions at the
car*), the MFD out, VCDS `--groups` as step 2 names them (`first1`
had 014 001 003), the session named
`first1`, `first2`, `first3` in turn, the fixture the next
free `NN_firstK_z1.txt`; the oil at 90 °C and the stop's ten minutes
called. Done: `first1`, 8/12 23:02–00:02 (`65`), by the protocol.
**Step 2 was taken ahead of `first2` and `first3`** (*the owner*,
9–10/12 night); where they go now is his to say.

## Step 2 — the earth point by the ECU renewed

**Under way, 9–10/12 night** (*the owner*), after `first1`; the light
switch renewed the same evening. **1 and 2 not done**: the ECU was
unplugged first, so 032 and 055 reset; `first1`'s end (−2.3 / +4.7,
8/12) stands as the reading before (*the owner*), with only about three
minutes' driving since. **4 not done either** (*the owner*, 10/12: the
whole loom is probably corroded, the end at least is renewed); the rings
crimped 10/12 and 5 is what is left. The dashboard's top off; the battery stays connected for the
readings.

1. **Before**, warm, every consumer on, the engine running; the
   multimeter's black lead **on the battery's minus post**: bare metal
   beside the bolt, each ring's barrel, and the copper just behind each
   crimp; then the same with the ignition on and the engine off. The
   figures into the chat.
2. **032 and 055 for 20 s**, then the battery's minus off.
3. **Both brown wires' rings renewed**: the old rings cut off, each
   wire cut back to bright copper if it reaches (how far the green
   goes into it, photographed), **new crimped ring terminals for the
   same bolt — crimped with a ratchet crimper, never soldered** —
   heat-shrink over each barrel; the bolt, its flange and the body
   under it to bare metal; the rings back as found (the smaller
   connector's the lower), tightened, nothing between the faces.
4. The battery on; **the same readings as in 1**.
5. **A captured drive by the protocol** (below); 032 and 055 for 20 s
   at the end of the next three drives after it, the date and the kind
   of drive with each.

## Step 3 — the combustion chambers decarbonised (6s)

No date: **a warm day** (*the owner*, 8/12 evening), after Step 2's
captured drive. The cleaner's own label wins on amounts and times.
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
6. **The oil and its filter changed.**
7. **A captured drive by the protocol** (below).

## Step 4 — the air mass meter's plug measured from behind

No date (*the owner*, 8/12 evening: kept, moved back; kept there 9/12
after the full-throttle reading); after Step 3, any
day; nothing on the car is changed. The plug's rear cover off, the plug left on the meter;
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

## First, the three captured drives — why, and how they are read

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
  (`open.md` H23, *Not one night*); the spark's gain on `64` and the
  stroke-to-stroke coupling — back in their ranges on `first1`, not
  repeated. From `first1`: **4's level at the warm stop +8.2 %**, above
  every capture since 24/9; **014's load 33.5 %**, the highest — part of
  S3, not a symptom of its own (*the owner*, 9/12).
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
  `lambda_sd` blank for them).
- **The display** is out, so these drives have no 0x606; the captures
  read the same figures from the raw frames (`idledips.py`).

## Step 2 — why, and how it is read

**The owner's decision** (2/12): the earth point by the ECU — two brown
wires, one from each of the ECU's connectors, on a flanged bolt — was
found corroded on 16/11 (verdigris on the crimps and the wires behind
them, one ring white), sanded to bare metal that night and brushed on
24/11, but **its crimps were never renewed**: no spare rings at home,
and solder-type rings stiffen the wire where it vibrates (*general*;
`idle-log.md`, 16/11 and 24/11). **What it can show**: the first drive
after the brushing put 032's idle cell at −1.6 %, nearer zero than any
reading before or since, and it was back at −6.3 by the next day
(`refuted.md` C27, not revived on one drive, *agreed with the owner*).
C27 named what would revive it: **the idle cell nearer zero after the
crimps are renewed, or a voltage under current at that earth of more
than a few tens of millivolts** — hence the readings before and after
the rings, and 032 over three drives. **The voltage was not read**
(*the owner*, 10/12), so 032 over the three drives decides alone. **And H22** (`open.md`): on
27/11 004 read about 0.5 V under fuse 32 with every consumer on, and
0.1–0.2 V of it entered between the fuses and 004 — the earth side; an
ECU that sees less voltage than the injectors get over-allows their
opening delay and runs rich at idle (*reasoned*), the sign of 032's idle
cell. The supply's branch at the fuse panel (8af) stays for later
(`open.md`, *The plan, the routine, and what is kept for later*).

**The light switch the same evening** (9/12): the plan kept Step 2 off
the day of another change; the switch sits on the lamps' side of the
feed the ECU's fuses share with the lights (H22, 27/11), so it changes
the lamps' voltage, not the ECU's, and **nothing is predicted for it**
(*reasoned*). **Water in the ECU's bay** (9–10/12, `open.md` H22): the
rings sit in it; the ECU's two connectors were found clean and dry
inside (*the owner*, 10/12). **Why after the belt**: one change at a time, so each captured drive
reads one of them; the belt came first (8/12), then three captured
drives with nothing changed (above); the earth is the owner's own
work, and the next he means to do (*the owner*, 8/12 evening). **Why ratchet-crimped**: a crimp seals the copper against the
barrel cold; solder wicks into the strands and leaves a stiff point
that cracks with vibration (*general*). **Why the battery off**: the
work is beside the ECU's own earth; it resets 032 and 055, so they are
read first.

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

**Predicted before it is made** (`changecheck.py check NN --expect
common-@H13 grade-@H13 floor_d3+@H13 --record "6s decarbonisation"`):
H13's list-A form moves the common part and the grade down, the
scatter's order 3 > 4 ≈ 1 > 2 kept; its list-B form brings 3's floor
nearer zero; nothing moving reads against both forms or for a cleaner
too weak — told apart only by a second application, which GM allows.
032 and the full-throttle air are watched, predicted by nothing.

## Step 4 — why, and how it is read

**The owner's decision** (3/12): the plug's rear cover comes off (found
at 8ae), so its pins can be reached from behind with the meter running.
**Why**: H23 and `lambda-adaptation.md` M2 claim a contact on the
meter's earth (contact 3, which carries the heater's current as well
as the signal's reference) that lifts the signal, more with more air.
What the captures show since is the other way: eight of the sixteen
drives on the original map read 13–17 % *low* at full throttle with the
same acceleration — the reading low, not the air (H23, *What the maxima
follow*, 9/12), which an earth lifting the signal would not do. The
step as written reads the earth and the pins at rest and in neutral,
so a supply that sags only at a pull's flow would pass it unseen
(*reasoned*; kept as it is, *the owner*, 9/12); `first2`'s 004 reads
the air's temperature at the meter at the pulls first (*First*,
above). **No change, so no `--expect`.**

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
  3–5 mV there — so the two states differ by about 20 mV at idle
  (H23, *What the literature says*), within one meter's reading but
  not between two days' without the same 003 beside it.
- **The scope** (4): eight bits over ±10 V is a step of 78 mV, about 5 %
  of an idle signal near 1.5 V — **too coarse for an offset of a few per
  cent**, which 2 measures; it is for **dropouts and spikes**, a
  contact breaking for milliseconds that b6's 10-ms frames and 003
  would smooth over. A steady trace with the intake's pulsing is sound;
  a drop towards 0 V or a jump of a step or more that is not the
  pulsing is a contact.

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
  met, H8's `hunt_rpm-` not shown). The text as it stood: `git show
  d8cbf35:docs/engine-health/plan.md`.
- **Step 2, the earth point's rings**: `--expect a032_idle_after+@H22
  grade=@H22`, and 032's idle cell over the three drives after it
  against C27's threshold — nearer zero than the −3.9 to −9.4 % of
  every drive since 16/11 but 25/11's −1.6; the common part and 3's
  floor watched, predicted by nothing.
- **Step 3, the decarbonisation (6s)**: `--expect common-@H13 grade-@H13
  floor_d3+@H13` (*Step 3 — why*, above).

**Between captures, the display** (*the owner*, 29/11): every drive's
summary (0x606) is photographed into an album of its own and written into
`docs/engine-health/display.csv` by `tools/displaylog.py`; `compare` sets
the drives before a change against the drives after it. Ten drives a side
read a move about three times smaller than one capture; the display has
no phases, no VCDS and no governor, so the capture stays the reading of
what moved, the display how far it holds.
