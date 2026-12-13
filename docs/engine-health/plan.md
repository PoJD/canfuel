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

## Next — the spark series: `ecu3` (8 steps later), `ecu3b` (10 later) only if `ecu3` passes, then `ecu4` (4 earlier), `ecu5` (8 earlier)

One image at a time, each after the one before is read, every image
**idle rows only** (`--idle-only`, the cranking rows as the original's).
Each flash in the garage on the charger, the engine cold, the laptop
with the images unpacked and verified (`ecu/README.md`, *Before the
day*).

Two KKL cables, no switch: **the blue one reads, the black one
(bridged, OBD 13) writes**; a cable is changed only with the ignition
OFF, and **the blue one is out of the socket before the engine is
started**. No read before the write: each write is read back, so the
ECU holds the image the last flash verified (*the owner*, 13/12).
1. VCDS: the fault memory, then 032 and 055 for 20 s.
2. **Black cable**, ignition ON: `flash_m59.py write` the new image
   `--orig original.bin --out DIR` with its flags; ignition OFF a
   minute, **blue cable**, ignition ON, `read --orig original.bin
   --out DIR --expect` the new image — equal.
3. Ignition OFF, the blue cable out; start; idle; the fault memory.
4. **The captured drive by *The protocol after every change***, then
   **a few days' drives on the MFD** before the next image.

| step | image | flags | in the ECU before |
|---|---|---|---|
| `ecu3` | `stagez-8-idle.bin` | `--steps 8 --idle-only` | `stagez-4.bin` |
| `ecu3b` | `stagez-10-idle.bin` | `--steps 10 --idle-only` | `stagez-8-idle.bin` |
| `ecu4` | `advance-4-idle.bin` | `--steps 4 --advance --idle-only` | `stagez-8-idle.bin` or `stagez-10-idle.bin` |
| `ecu5` | `advance-8-idle.bin` | `--steps 8 --advance --idle-only` | `advance-4-idle.bin` |

`stagez-10-idle.bin` is not in the private artifact: built on the
laptop with `python m59img.py stagez original.bin stagez-10-idle.bin
--steps 10 --idle-only`, then `verify` with the same flags — OK.

**`ecu3b` only if `ecu3`'s drive and its days on the MFD show all of
these**; otherwise straight to `ecu4`:
- no engine lamp with the engine running, and no new fault;
- 014 no higher than on Stage Z 4, on 3's floor and level above all;
- 003's advance at the warm stop as asked (about −2.7°);
- the idle fuel as the curve says (about 1.18–1.22 l/h);
- no dip of engine speed under about 700 rpm, the slow swing no larger.

The way back at any time is the original, written the same way. **The
engine lamp flashing**: stop, and the image before goes back.

## Later, no date — `first3`

A captured drive with nothing changed, VCDS 014 003 020, a few
full-throttle pulls and a warm stop of at least 10 minutes (*the
owner*, 10/12: "the 020 another time").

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

## Step 3 — repair A: the cleaner soaked in 3's and 4's chambers and inlet ports, the upper intake off

**In the spring** (*the owner*, 10/12), after Step 4, **the oil flushed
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
`refuted.md` C27); `first3` (014 003 020) has no date — 020 was
logged on the drive home of 10/12, VCDS only, every pull in the
meter's high state, so `first3` is still wanted for the low state. What follows is the reading as written for the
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

## The spark series — why, and how it is read

**The owner's decision** (12/12, after `67`): one more captured drive
on Stage Z 4 with nothing changed, then **two steps each way**: 8 steps
later, 4 and 8 earlier — the original left out, its captures before
`ecu2` standing for it (*the owner*). Five points from −6° to +6° make
a curve of 3 against the spark; **a sixth, 10 steps later (`ecu3b`), only
if `ecu3` passes** Part 1's conditions (*the owner*, 13/12: "only −10",
asking how far the series could go; *How far later*, below). The
cranking rows stay the original's
(*decision*, 12/12: `67` cranked 1,120 ms against 672 on `66`; a start
is not what is read; `69`, Stage Z's second drive, cranked 1,440 ms,
so the longer crank is Stage Z's cranking rows, two drives running).

**Stage Z 4 read twice** (`67`, `69`; `idle-log.md`, 13/12): `67`'s
calm stop did not repeat — `69`'s swelled from its fifth minute to
−25 % and lay level after it — so Stage Z 4 is one point of the curve,
not a cure; the slow swing of engine speed the lowest of 40 captures
on both, the lever's as reckoned.

**014 in the swell and out of it** (*the owner*, 13/12): at every
point 014's count is read **for 3's swells and for its floor
separately** — an image that leaves 014 at zero outside the swells is a
result too. On `69` it rose by 1,008 in the stop's first ten minutes
(the swell) against 108 in the 17½ after (3 on its floor or level);
the original map's December stops read 128, 31 and 3.0 a minute in
swell, floor and level (`open.md` S3, *What 014 counts, by cylinder*).

**The curve against the cold starts** (13/12): the warm-up's late
spark (−8 to 0°) against the minute after (+1 to +5°) on seven starts
needed +3 to +28 % air a stroke, median +19 %; `67`'s quadratic gives
+14 % on average — the shape holds, a few points under (the warm-up's
higher speed and friction); the upper half of `ecu3`'s +7 to +11 % is
the likelier (`open.md` S1, *What Stage Z 4 changed*).

**The cold idle's step** (*the owner*, 13/12): at each point the grade
of a cold start's settled idle over its raised warm-up idle — 0.86–2.13,
median 1.45 on the original map, 1.37 and 1.33 on Stage Z 4 (`open.md`
S1, *On Stage Z*); both parts lie in the images' rows, so it reads a
difference between them, and only a move of about half on two starts.

**What each image does to the engine** (13/12, fitted to `67`;
`open.md` S1, *What Stage Z 4 changed, measured*): Stage Z 4 took the
advance at the warm stop 2.9° down and the charge **3.8 %** up (the air
and the fuel alike), b7 2 % down. A charge's work falling with the
square of the spark's distance from its best, the pumping loss falling
as the manifold fills, fitted to that (*reasoned*; the figures hardly
depend on where the best spark lies, 20° or 35°):

| image | advance at the stop | charge | air (003) | fuel | the governor's lever | 3's floor, dilution | 3's floor, slow burn |
|---|---|---|---|---|---|---|---|
| original | 3.3° | — | 3.07 g/s | 1.10 l/h | — | −6.9 % | −6.9 % |
| Stage Z 4 (`67`) | 0.4° | +3.8 % | 3.18 (measured) | 1.14 (measured) | +15–22 % | −6.65 | −7.9 to −8.3 (measured −7.6) |
| `ecu3`, 8 later | −2.7° | +7 to +11 % | 3.29–3.40 | 1.18–1.22 | +33–48 % | −6.3 | −9.2 to −10.0 |
| `ecu3b`, 10 later | −4.2° | +8 to +16 % | 3.32–3.56 | 1.19–1.28 | +41–60 % | −6.2 | −9.8 to −10.8 |
| `ecu4`, 4 earlier | 6.3° | −2.5 to −4 % | 2.95–2.99 | 1.06–1.07 | −14 to −21 % | −7.1 | −5.6 to −6.0 |
| `ecu5`, 8 earlier | 9.3° | −4.5 to −7 % | 2.86–2.93 | 1.02–1.05 | −27 to −39 % | −7.3 | −4.4 to −5.1 |

*This said "13–15 % more charge" at 8 later, 4 % and 9 % less earlier,
until 13/12*, from a rule of thumb rather than `67`'s figure. **The
lever** is the torque one degree of spark buys: the slow swing of
engine speed fell with it on Stage Z 4 (12–14 % under what 3's state
predicts, on `67` and `68`), so it should fall further at 8 later (by
up to a quarter to a third) and rise earlier (by up to a quarter at 4
earlier, up to a half at 8 earlier) — "up to" because the spark loop
is not all of the damping. **The common part** stayed on Stage Z 4,
so it is not mostly the burn's timing: at 8 later a few per cent at
most, likely nothing.

**What the curve can show** (*reasoned*):
- **A dilution** (H1's seat, H13's deposit holding the valve; `open.md`
  S1, *Charge or burn*): a fixed amount of residual or leaked gas weighs
  less in a larger charge — **3 better towards 8 later, a little worse
  towards 8 earlier**. Against it already: `53`'s main beam lifted b7
  by a quarter and 3 did not move; only the A/C's doubling did. 15 %
  may show nothing.
- **A slow burn** (H13's deposit form): the late spark is the worst for
  a slow flame — **3 better earlier, worse later**. `67` (4 later, 3
  no worse) is against it, weakly.
- **The edge of stability**: 3's outright misfires stay under 1,200
  rpm, where the spark is the idle's (S1). If the low spark keeps them
  there, 8 later adds misfires on 3 and on all four (a spark into a
  falling pressure burns more unevenly — the common part up too), 8
  earlier takes them away; if the low speed does, the curve is flat.
- **Flat everywhere**: the spark is neither the lever nor the cause.
- **The limit is the noise**: 3's floor on a long warm stop ranges −7
  to −11 % and its swells come by chance, so one capture a point reads
  only a large effect; **the MFD's drives between flashes** (DrvMisf,
  DrvWeak) give each point several more.

**What is not noise** (12/12, `changecheck.noise()` over the captures
with nothing changed between them, against the means of `55`–`66`
less the short ones, eight captures; a move is 2 noises, the rule
`check` reads by):

| figure | before | one capture moves at | two captures at |
|---|---|---|---|
| 3's floor (`floor_d3`) | −6.9 % | ±1.8 | ±1.3 |
| 3 over the stop (`d3`) | −10.8 % | ±6.9 | ±5.1 |
| 3's weak strokes /1000 | 12.5 | ±10.3 | ±7.7 |
| time in swells | 21 % | ±66 | ±49 |
| 014 /min | 4.0 | ±6.9 | ±5.2 |
| grade | 53 | ±28 | ±21 |
| common | 2.86 | ±0.45 | ±0.33 |
| air (003) | 3.09 g/s | ±0.31 | ±0.24 |

**Dilution or a slow burn, in figures** (*reasoned*, the table above):
a fixed residual or leak weighs in inverse proportion to the charge, so
**a dilution moves 3's floor by about 0.08 points a degree** — +0.6 at
8 later, −0.4 at 8 earlier: under every threshold, flat within the
series' error, as `53`'s loads (a tenth to a fifth more charge) moved
nothing. **A slow burn on 3** — its burn some 4.5° behind the others',
which gives today's −6.9 % at today's lever — moves the floor with the
lever, **about −0.4 points a degree**: −9 to −10 % at 8 later, −4.4 to
−5.1 at 8 earlier. *This said "a dilution's slope, some 0.2 a degree"
until 13/12.* So the series tells a slow burn from no slow burn; a
dilution and "flat" look alike. `67`'s −7.6 % lies a standard error
from each. **In `changecheck.py`'s terms** each image is read against
the one before it, so the steps are 3° (`ecu3`), **9° (`ecu4` against
`ecu3`: a slow burn +3.2 to +4.4 points, three to five noises on one
capture)** and 3° (`ecu5`): `ecu4` is the step that reads. `ecu3b`
against `ecu3` is 1.5°, under every noise on its own (a slow burn −0.6
to −0.8 points): it adds the curve's far end, and `ecu4` after it
steps 10.5°.

**So the series is read as one curve, not step by step**: 3's floor at
each point (`67` and `69` at 4 later, one capture or two at the
others, the eight before as the original's), a straight line through
them against the steps. With one capture at 8 later, 4 and 8 earlier,
two at 4 later and eight at none, the slope's error is about 0.09
points a degree; a slow burn's, about −0.4 a degree, stands at four to
five errors, a dilution's, about +0.08, at one — it reads as flat. The
swells, the weak strokes and 014 count only
pooled with the display's drives (`displaylog.py compare` per image),
never on one capture. **`67`'s floor was −7.6 %, `69`'s −5.7**: the
two together −6.65 %, a dilution's figure, 1.3–1.7 points above a slow
burn's (−7.9 to −8.3) — at the two-capture threshold, a weak against a
slow burn, not a verdict (*reasoned*). `67`'s alone was inside the noise
and not the better side.

**How far later** (*the owner*, 13/12, after the cold starts): 10
steps is about −4.2° at the warm stop, 12 about −5.7°. **The ECU's own
warm-up** runs −8 to 0° after a cold start, −6° the median of seven
starts read with 003 (`19`, `25`, `27`, `31`, `60`, `63`, `69`), for
about 95 s at about 930 rpm — so up to about 14 steps (−7.2°) stays
inside what this ECU runs itself, briefly; beyond about 15 steps (the
deepest read, −8.0°, on `60`) nothing on this car has run. **The
image tool stops at 10** (`m59img.stagez()` refuses more), so anything
past `ecu3b` raises that cap first — a decision of its own, taken only
if `ecu3b` reads better than `ecu3` (*decision*, 13/12). What limits
it is the edge of stability and the fuel, not the heat: at 12 steps
the charge comes out 9–21 % over the original's (the quadratic of
*What each image does*, *reasoned*), and late spark at lambda 1 warms
the exhaust without feeding the converter fuel. **The coolant sensor
fault before 2020** (`vehicle-history.md`, *Notes to the table*) ran
the warm-up's enrichment all the time — about +45 % fuel a stroke on
the cold starts read — and unburnt fuel burning in a converter is
what burns one through; it is no measure of how late the spark may
go (*reasoned*).

**Safety past top dead centre** (*reasoned*): the fuel still burns in
the cylinder, late — the exhaust a few tens of kelvin warmer at an
idle's small flow; ECUs run 5–15° after top dead centre on purpose to
heat the catalyst after a cold start. A misfire is what harms a
catalyst (fuel and oxygen burning in it), so **014 and the lamp are
watched**, the ECU's own misfire monitor behind them; the fuel at idle
rises about a tenth of a litre an hour. No knock this way. Earlier:
the full-load spark is not these tables' (`ecu/README.md`, *The
opposite direction*), the knock control behind it. The ECU may clamp
the spark: 003 at the warm stop says what ran.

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
Stage 2 (the camshaft out) is next by return. **With 1 and 2 soaked as
well** the list-A form of H13 adds `common-@H13` (`open.md` A2). 032,
055 and the full-throttle air are watched, predicted by nothing.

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
- **The spark series** (12/12), each read against the captures before
  `ecu2` and every point before it (*The spark series*):
  - **`ecu3`, 8 steps later, idle rows only**: `--expect advance- air+
    throttle+ inj+ fuel_lh+ rpm= hunt_rpm- common= floor_d3-@H13
    weak3+@H13`. The mechanism (*The spark series*, the
    table): 003's advance about −2.7° (6° under the original's 3.3),
    the charge 7–11 % over the original's (3.29–3.40 g/s, 1.18–1.22
    l/h), about 5 % over Stage Z 4's, 780 held; the slow swing down
    with the lever, the common part where it is. The cover: a slow burn
    on 3 (H13) takes the floor 1.3–1.7 points under Stage Z 4's — about
    one noise, so read on the curve; a dilution (H1) moves nothing
    readable, so no key of its own here. `misf014` watched for the edge
    of stability. *Until 13/12 this read "the air some 13–15 % over",
    with `d3+@H1 weak3-@H1 swell_share-@H1`.*
  - **`ecu3b`, 10 steps later, idle rows only, only if `ecu3` passes**
    (*the owner*, 13/12): `--expect advance- air+ throttle+ inj+
    fuel_lh+ rpm= hunt_rpm- common= floor_d3-@H13 weak3+@H13`, read
    against the captures before `ecu2` as the rest. 003's advance
    about −4.2°, the charge 8–16 % over the original's (3.32–3.56 g/s,
    1.19–1.28 l/h), 1–4 % over `ecu3`'s; the slow swing down further
    with the lever. Against `ecu3` alone every key is under its noise
    (1.5°): a slow burn on 3 takes the floor 0.6–0.8 points under
    `ecu3`'s, read on the curve. `misf014` and the lamp watched for the
    edge of stability, Part 1's conditions again.
  - **`ecu4`, 4 steps earlier, idle rows only**: `--expect advance+
    air- throttle- inj- fuel_lh- rpm= hunt_rpm+ common= floor_d3=@H1
    floor_d3+@H13 weak3-@H13`. Against `ecu3`, 9° of spark (10.5°
    against `ecu3b` if it ran, the figures a sixth larger): the charge
    some 11 % less (2.95–2.99 g/s, 2.5–4 % under the original's), the
    lever 35–45 % weaker, the slow swing up. **The step that reads**:
    a slow burn lifts 3's floor 3.2–4.4 points (three to five noises
    on one capture), a dilution lowers it 0.8 (=).
  - **`ecu5`, 8 steps earlier, idle rows only**: `--expect advance+
    air- throttle- inj- fuel_lh- rpm= hunt_rpm+ common=
    floor_d3+@H13`. The advance about 6° over the original's, the charge
    4.5–7 % under (2.86–2.93 g/s); against `ecu4` a slow burn gives
    +0.9 to +1.2 points (under a noise: the curve's end, not a verdict
    of its own), a dilution −0.2. *Until 13/12 the two earlier images
    read "about 4 %" and "about 9 %" less air, with `d3=@H1` /
    `d3-@H1` and `d3+@H13`.*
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
