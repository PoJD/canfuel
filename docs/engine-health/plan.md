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

## Next — `ecu2`, the original written back, then Stage Z

`ecu1` done (both cables read the original; OBD 13 safe; the black
cable bridged 11/12 night, measured). **With the bridged cable**
(`ecu/README.md`, *The bridge*: the black one bridged 13–16 for good,
labelled "PIN 43 — FLASH ONLY", the blue one plain; every `flash_m59.py` with
`--exe` the source build, *The ecuflash that reads*) and
**the car in the garage on the battery charger, the laptop on mains**
(*the owner*, 11/12). "The switch ON" below is the bridged cable in
the socket, "OFF" the plain one, changed with the ignition off. The
laptop, `ecu/README.md`, *At the car*, steps 1–6:
1. 032 and 055 for 20 s and the fault memory, cold. USB selective
   suspend off; nobody opens a door or the boot while the tool runs.
2. The read with the plain cable, then **the probe** with the bridged
   one (step 4).
3. **The original written** (`flash_m59.py write original.bin`) and
   read back: equal.
4. **Stage Z, 4 steps, written** (`stagez-4.bin --steps 4`) and read
   back with `--expect stagez-4.bin`: equal. **The plain cable in, or
   none, before the start.**
5. Started; idled; the fault memory.
6. **A captured drive by the protocol** (below), the same day or the
   next; 003 at the warm stop.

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

## `ecu0`, `ecu1` and `ecu2` — why, and how they are read

**The owner's decision** (11/12, after `roi-plan.md`'s *Stage Z* and
the tools in `ecu/`; the bridge a KKL cable bridged for good in place of
a switch, the same day): Stage Z done at home with NefMoto's ECUFlasher,
**the read first, as a session of its own** — the black FTDI KKL cable,
the tool and the ECU's session proven on a step that changes nothing —
and **the write when the OBD 13–16 bridge is built**. **Then three
sessions** (*the owner*, 11/12 evening): `ecu0` both cables on the
laptop alone, so that a driver is never settled at the car; `ecu1` the
read with each, where the car stands; `ecu2` the write **in the garage
with the battery on the charger and the laptop on mains**, a write
lasting minutes with the ignition on and a flat battery during one
being the one failure the procedure cannot afford. **The cables**
(the owner's photographs, 11/12): both plugs open with screws and
**both carry all sixteen contacts** (as many cheap shells do, the
unused ones not wired), so the bridge is a wire from 16 to 13 at the
back of the insert, once 13 is seen to be connected to nothing inside.
`ecu0` cannot prove the K-line itself: the cable's interface takes its
supply from OBD 16, which only the car gives; it proves the drivers,
the chip and the tool. **A test write of the same map comes before Stage Z** (the
original, `ecu2` step 3): the whole path proven on a file known to run
the car, and the way back proven before it is needed. **`ecu0` ran on
11/12 evening**: both cables listed by `ecuflash usb` (`ecu/README.md`,
*The owner's choice*), the images unpacked and verified on the laptop.

**`ecu1` as the owner set it** (11/12 evening): **no VCDS** — 032 and
055 were read that morning after the drives, and a read changes
neither; **the car outside, no charger** (a read is short and the
ignition alone draws little; *reasoned*), moved to the garage if it
runs long; **OBD 13 measured in `ecu1`**, not `ecu2`, on the bare
socket before the black cable is opened (*the owner*, 11/12 night:
the car's pin known before the cable is changed). **Read outside on 11/12 evening**: the
blue cable read the calibration whole and it equals the original
(`calcheck`, the two windows the held read does not return skipped —
`ecu/m59img.py`, `HELD_READ_WINDOWS`), Stage Z's tables and the
checksum word among it; the black cable reached the ECU every time
(the ident read about ten times) but never held the session for the
read — on the release it fell at 0x1B00, the first window, on the
source build it never got past the second wake (`ecu/README.md`,
*The ecuflash that reads*). Its read moved to the garage with the
charger, before the bridge is made on it. **`ecu1` done 11/12 night**,
in the garage on the charger (12.4–12.9 V on the MFD): the black
cable held the session at its fifth connect (ten allowed) and read
the calibration whole, 22:23–22:35 — equal to the original, the two
windows as the blue cable's. The two reads differ in 51 bytes, every
one in 0x0000–0x01FF, 0x04F2–0x04F7 or 0x1F60–0x1FFF: values that
change between reads are not flash (*reasoned*), so the second blue
read was not needed. **OBD 13 on the bare socket**: 13 to 4 **1.413
kΩ** with the ignition off, **2.3 mV** with it on (16 to 4: 13.36 V
off, 12.9 V on) — not a short, not driven, and not open: something
with about 1.4 kΩ to earth is on it, which an ECU input with its own
pull-down would read as (*reasoned*; the probe in `ecu2` settles that
it is pin 43); bridged, about 9 mA flows. **A second blue read**
(22:52–23:0x, the owner at the car's boot meanwhile) lost the session
twice (0x6830, 0x8B60; the laptop failing to write to the cable
first), woke again each time and finished equal to the original: the
three reads agree byte for byte outside the windows. **Before `ecu2`**:
Windows' USB selective suspend was found on, on mains and battery
(`ecu/README.md`, *Before the day*, wants it off), and nobody touches
the car — doors and boot included — while the tool runs. With
suspend turned off and the car untouched, **a third blue read**
(23:24–23:38) held its session from start to end, equal to the
original.

**`ecu2`, its first half, 12/12 after midnight** (the garage, the
charger on, the laptop on mains, USB suspend off). 032 −3.9 % / +7.0 %,
055 −1.04 g/s, the fault memory empty before and after
(`test/fixtures/vcds/vcds-ecu2-adaptations-*`). **The probe** (the
bridged black cable in, then the ignition): the coolant on the bus
went to zero and the throttle body stayed silent — the engine's
program not running. **Fast init went unanswered** at 0x01, 0x11 and
0x10, two runs of three rounds, where NefMoto's `docs/M5.9.2.md` has
the OTP boot answer it; **slow init at 0x01 answered** at once as that
page describes the OTP boot otherwise: key bytes 6F 0F, `10 81`
refused 7F 10 12, idents 1A 94, 95 (1037352075), 9B (06A906018EJ) and
9C, the flash status `00 00 00 00` (no attempt counted). **Decision**:
the write with `--slow` (`flash_m59.py`), since ecuflash wakes the
write the way it connected (`KWP2000Interface.WakeForFirstWakeFlash`);
everything before the erase is harmless if it fails, and the OTP boot
is not erased by the write. **The original written** 00:25–00:41: slow
init at 0x11 answered first time, the speed byte 0x50 (38400)
accepted, the erase refused for security, the key accepted, the
erase, 256 KB sent, checksum 4F1E matched, "Writing ECU flash memory
succeeded". Ignition off, a minute, the blue cable in, ignition on:
the throttle body heard again, the MFD's figures back (its trip
distance kept). **Read back** 00:48–01:0x with the blue cable: equal
to the original (one session lost at 0x6720, woken again, nobody at
the car). Started on the blue cable: it ran; the fault memory empty,
032 and 055 at zero (`vcds-ecu2-after-original-*`). The flash status
then read `00 01 01 00` — one attempt, one success: the OTP boot counts
writes. **Stage Z, 4 steps, written** 01:06–01:23 the same way (the
same checksum 4F1E, as built: `m59img.py stagez` keeps the byte sum),
**read back with `--expect stagez-4.bin`**: equal (one session lost at
0xB940, woken again; a first try had no echo from the blue cable, not
pushed home). `vcds_log.py --faults --unit NN` reads other units' fault
memory (*the owner*, 12/12: the ECU silent on the CAN bus while it was
written), measuring blocks still 01's alone.

**Why the read is worth a session**: it is the owner's route for any
car (11/12) — the map read out of the car, changed beside it with
`m59img.py`, written back — and it checks the ECU's calibration
against the tuner's original before anything is built on it. **Its
limit** (*reasoned*, from ECUFlasher's README and `ecu/README.md`):
the held session reads the calibration only, `0x0000`–`0xBFFF` of the
256 KB, and **no whole read exists for M5.9.2** (NefMoto's source,
11/12: `kwp read full` is refused in the write session, and the held
session serves the calibration alone); the full write takes the whole
image, so the rest has to come from a whole image of the same software
number — here the tuner's. **A calibration-only write** (`kwp write
cal --slow`, `0x0000`–`0xBFFF` with the pin 43 bridge off) **entered
NefMoto's code on 8/12**, after its last release (v1.9.9.3, 7/12): it
needs the ECU's own program to answer a programming wake, which is not
known for this one, and it still asks a whole 256 KB image to check the
sum. Not used here; it would make the route work on another car with
the read alone once it is released and proven.

**The rows changed** (*the owner*, 11/12: "only up to about 1,500 rpm,
where the cold idle runs"): the images change `0x0B87B`'s rows up to
1,000 rpm and `0x0B850`'s up to 1,200 rpm and nothing above; between
the rows the ECU interpolates, so `0x0B850`'s change is gone by 2,400
rpm, while `0x0B87B`, with no row between 1,000 and 9,640, keeps most
of it at a closed throttle above 1,500 (*reasoned*: 3.8 of 4 steps at
1,500, 3.1 at 3,000). Above idle its rows run only with the throttle
closed — the first second or two of engine braking before the fuel is
cut, the fuel's return at 1,400–1,750 rpm, the revs falling with the
clutch in — so the images are kept as built (*decision*, 11/12: to end
the change at 1,500 the table's last rpm point would have to move, which
alters the original's own shape above 1,000 by up to 3 steps).

**How `ecu1` is read**: the read equal to the original (`calcheck`,
0x0200–0xBFFF but the 0x0400–0x04FF block ECUFlasher fills), with each
cable — the cable, the tool and the ECU as expected; not equal — the
difference listed and read before anything is written. **Both cables
reading** decides the bridge (`ecu/README.md`, *The bridge*): the black
one bridged, the blue one plain; the blue one failing keeps the black
one plain and the bridge a switch. **The probe moves to `ecu2`**: it
answering in the write session — OBD 13 reaches pin 43; silent — the
wire from OBD 13 to pin 43 (`ecu/README.md`, step 4).

**How `ecu2` is read**: by its prediction (*After a change*, below),
against the captures since 24/9. **The flash resets 032 and 055**, as
the tuner's of 3/11 did, so the capture after it reads fresh
adaptations (`adapt_fresh`), as `66` did. **It is a cover, not a
repair** (`roi-plan.md`): a repair read after Stage Z is read on Stage
Z's map, so Step 3 reads either on Stage Z with captures after `ecu2`
as its baseline, or on the original written back before it.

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
  The text as it stood: `git show d8cbf35:docs/engine-health/plan.md`;
  *Step 2's three drives*, `git show 0f4f552:docs/engine-health/plan.md`.
- **Step 3, repair A — the soak of 3's and 4's chambers and inlet
  ports, and the EPR flush**: `--expect floor_d3+@H13 swells_h-@H1
  grade-@H1`, with `common-@H13` if 1 and 2 are soaked too (*Step 3 —
  why*, above).
- **`ecu2`, Stage Z at 4 steps** (11/12): `--expect advance- air+
  throttle+ inj+ fuel_lh+ rpm= weak3-@H1 misf014-@H1 swell_share-@H1
  grade-@H1`. The first six are the mechanism, not a
  hypothesis (`ecu/README.md`, *Why more air follows*): 003's advance
  at the warm stop lower by about 3° (4 × 0.75°), the air higher by
  roughly a fifth and the throttle open further with it, the injection
  and the fuel at idle up with the air (about 0.2 l/h, `roi-plan.md`),
  the speed held at the 780 target. **The advance
  and the air both unmoved** say neither table runs the warm idle, and
  Stage Z is read no further. The last four are the cover: 3's weak
  strokes live at the lowest load only (b7 21 and under, none above 25)
  and are gone with the A/C on (`roi-plan.md`, *Stage Z*), so a larger
  charge thins them, 014's count and 3's swells with them — on H1 or
  any of list B, the loss a fixed amount and the charge larger. `@H1`
  stands for list B as a whole; **the common part (`common`) is not
  predicted** (list A, no reason the charge moves it). b7 is watched,
  not predicted. **The flash resets the adaptations**: 055 relearns
  from zero, so it is watched, not predicted, and `66` read 014 at zero
  after Step 2's reset (the misfire detection's, not the engine's;
  `open.md` S3) — **`misf014-` counts only on a drive with 014 counting
  again**, the second capture if the first reads zero.

**Between captures, the display** (*the owner*, 29/11): every drive's
summary (0x606) is photographed into an album of its own and written into
`docs/engine-health/display.csv` by `tools/displaylog.py`; `compare` sets
the drives before a change against the drives after it. Ten drives a side
read a move about three times smaller than one capture; the display has
no phases, no VCDS and no governor, so the capture stays the reading of
what moved, the display how far it holds.
