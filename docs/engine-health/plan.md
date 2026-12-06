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
"one day", live in `open.md`, *Routine, and what is kept for later*.
The plan as it stood before that, every item with its full steps:
`git show fc201d5:docs/engine-health/plan.md`; before the condensing of
20/10, `git show d327332:docs/engine-health/plan.md`.

---

# Part 1 — what to do

## The earth point C — renewed 4/12, its readings

"Plan C" was done 5/12 (`idle-log.md`), the second drive 6/12; what is
left:
1. **The drive to the garage, 7/12**: 032 and 055 for 20 s at its end,
   at the garage, before the car is handed over.

## Step 1 — the timing belt at a garage, 7/12

**Before the garage**, warm, a multimeter on the battery's posts:
- **The charging**, at idle and at about 2,000–3,000 rpm, twice: with
  the headlights, the rear window heater and the blower on; and with
  **every consumer usually on at once** (those three, the seat heater,
  the wipers if it rains). **The MFD's reading beside the
  multimeter's** each time.
- **The ripple**: the same multimeter on **V~ across the posts** —
  first with the engine off (near 0; if it reads volts, the meter
  cannot make this reading), then at idle with every consumer on.
- **VCDS 004 logged beside both** (the owner drives VCDS), the log
  uploaded afterwards.

**At the garage** (agreed with them by phone, 27/11):
- **The timing belt, its tensioner and idler, and the water pump.**
- **Before the old belt is loosened**: the crank set to TDC of
  cylinder 1 **by the flywheel's mark in the gearbox window or the
  piston at plug 1, not by the pulley's notch**; how many teeth the
  camshaft sprocket's mark is off its mark, which way, and both marks
  photographed; **then where the pulley's notch sits against the
  groove on the block**, photographed.
- **The alternator to the refurbisher next door**; a new one only if
  it proves really faulty. What was renewed (brushes, regulator,
  bearings, rectifier) into the chat.
- **The ribbed belt** looked at when it comes off (glazed, cracked,
  worn ribs: renewed); its tensioner and idler, the A/C compressor's
  and the power steering pump's pulleys turned by hand.
- **Asked of them, the car on the lift**: the exhaust's resonance and
  metal knock (S17) — the flex behind the manifold first, then the
  heat shields, hangers and brackets, the exhaust moved by hand, and
  warm in neutral the revs raised slowly to about 3,500 rpm while a
  mechanic listens; the slow puffing on engine braking downhill (S14);
  the oil leak at the sump, the oil cooler's line under the old rubber
  (S28): where, and what it would take; the squeal now and then, often
  as the A/C comes on (S26).
- Everything found into the chat.

**After the garage**: **a captured drive by the protocol** (below), a
laptop session, Claude running the capture and VCDS; **at its end,
after the warm stop and before the last 032/055**: the charging and the
ripple on the battery's posts as before the garage, **VCDS 004 logged
beside them** (the supply the ECU sees), the MFD's reading each time.

## Step 2 — the air mass meter's plug measured from behind

After Step 1's captured drive, any day before Step 3; nothing on the car
is changed. The plug's rear cover off, the plug left on the meter;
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
   earth point by the ECU (the dashboard's top off, as for Step 3).
   Each figure into the chat.
3. **The signal**: at a warm idle, the multimeter on **the signal pin**
   (from 1, about 1–2 V) against the battery's minus, VCDS 003 running
   at the same time; the multimeter's figure and 003's g/s read
   together, three times a minute apart.
4. **The scope**: the LHT00SU1's input straight on the signal pin, **no
   divider**; `injscope.py capture --label maf --count 40` at a warm
   idle, then 40 more held at about 3,000 rpm in neutral.
5. 032 and 055 for 20 s and the fault memory.

## Step 3 — the earth point by the ECU renewed

Another day after Step 1's captured drive, never on the day of another
change. The dashboard's top off; the battery stays connected for the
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
4. The battery on; **the same readings as in 1**, and Step 2's
   reading 2 again.
5. **A captured drive by the protocol** (below); 032 and 055 for 20 s
   at the end of the next three drives after it, the date and the kind
   of drive with each.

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
it since 26/11 night). `open.md`'s tests are reference, **not a to-do
list**; what goes into this plan is the owner's choice. Run the engine
as the day needs it: the idle's misfires heat the converter by tens of
kelvin at most (`open.md` S3, *What it costs the converter*).

## The earth point C — why, and how it is read

**The owner's own work** (4/12, before the belt): an earth point in the
engine bay under the battery tray, two thin brown wires, **both crimps
corroded through** (`idle-log.md`, 4/12). Whose earth it is, the
wiring diagram says; until then it is read as an earth the ECU, a
sensor or the injectors may share. **Read 5/12** ("plan C"): 004 as far
under the battery as on 27/11 (`open.md` H22) and 003's idle air as on
`61`–`62` — neither moved; 032's first reading from zero −3.1. **What
is left to read**: C27's threshold — the idle cell nearer zero than
the −3.9 to −9.4 % of every drive since 16/11 but 25/11's −1.6, over
three drives, since the battery reset it and a first drive from zero
reads near zero anyway — the first 5/12 (−3.1), the second 6/12
(−2.3, about ten minutes round the house from a cold start), the third the drive
to the garage, read there before the car is handed over. **No captured
drive before the belt** (*the owner*, 6/12: none fitted in): Step 1's
captured drive reads the earth with the belt, the pump and the
alternator, and the earth is told apart there only on 004 (read 5/12,
unmoved) and 032.

## Step 1 — why, and how it is read

**The belt** (*the owner's decision*, 13/11, after 8i; `open.md` H24):
8i read the cam's mark set and the crank pulley's notch 30–60° of crank
from a groove on the block (2.2–4.3 teeth of 13.85°; 1.0–3.0 by the
owner's fingers), but the groove is not one of VW's references, and the
air at full throttle and the flat pulls argue against more than about a
tooth. The belt is from 10/2017, so renewing it loses nothing either
way. **What makes it a test**: the mechanic's count before the old belt
comes off is the only reading of the true marks left. **Why the
flywheel or the piston, not the pulley**: VW sets the crank by the
damper's mark against the bottom belt guard and checks it by the
flywheel's (`open.md`, *What the forums say*); the damper's outer ring
can slip on its rubber, so the notch alone could carry 8i's error into
the count. **A friend of the owner's** who had the same engine timed it
himself by the pulley's notch against the same groove on the block
(*the owner*, 6/12, hearsay; `open.md` H24), so the groove may be a
real reference. Hence the notch against the groove at true TDC: **the
cam's mark on and the notch off the groove is the damper's ring slipped
on its rubber** (a damper for the garage, *reasoned*), **the cam's mark
off is the belt**, both on is 8i's misreading. The captured drive after it says whether the common part
(list A) moved — a clear step down if the cam was out, nothing if it was
not (H0 then gains) — and whether 3's floor, its swells and 014 moved:
a tooth changes the burnt gas kept on all four alike, but a cylinder at
its edge may answer more than the rest (*reasoned*).

**The alternator the same visit** (*the owner's decision*, 27/11): on
26/9 it gave 12.72 V at idle with the headlights, the rear window heater
and the blower on, 13.4 V at 2,000–3,000 rpm (`vehicle-history.md`) —
low for a 14 V machine (*general*), most likely the original of 1999. It
bears on the idle only through the supply and the torque it takes at
idle (*reasoned*). **What it costs**: the belt's before-and-after reads
the belt and the alternator together; the charging separates the
voltage, not the torque, so a step in the common part cannot be given
to the belt alone. Accepted by the owner: the alternator is due either
way. **Every consumer on, with the MFD beside the multimeter, is S25's
reading** (the MFD showed 12.1 V, *the owner*, 27/11), and the battery's
own figure closes S25 or keeps it.

**The readings after the garage at the end of its captured drive**
(*the owner*, 6/12), not at the start: the engine and the battery
warm, as the readings before the garage are taken on arrival; 004
beside them, before and after alike (*the owner*, 6/12), puts the ECU's
own supply on the same moments (H22), and
032/055 before the start reads what the garage's work left — a reset
if they disconnected the battery.

**The ripple** (S25; *general*): a sound alternator leaves about a
tenth of a volt AC; **a failed diode drops a phase**, the ripple rises
towards half a volt or a volt and the output falls — which would fit
S25 too. A cheap meter's V~ reads the kilohertz ripple low and roughly,
so **the same meter before and after** is the reading, not its figure.

**The squeal and the exhaust** (S26, S17, S14, S28): a squeal that
follows a load switched on is most often the ribbed belt slipping as
the torque it carries steps up (*general*); the visit reaches every
candidate but the compressor and the steering pump, which are only
turned by hand. A squeal gone after 7/12 is not given to one part; the
owner expects it gone, and S26 stays open if it is not. The car is on
the lift anyway, so the exhaust and the oil cooler's line cost nothing
to look at.

## Step 2 — why, and how it is read

**The owner's decision** (3/12): the plug's rear cover comes off (found
at 8ae), so its pins can be reached from behind with the meter running.
**Why**: H23 and `lambda-adaptation.md` M2 claim a contact on the
meter's earth (contact 3, which carries the heater's current as well
as the signal's reference) that lifts the signal, more with more air;
five captures of twenty-five read 10–15 % less at full throttle with
the same acceleration (H23, *Not one night*); and the idle has been
worse on the display since 8ah and 8ae (S1, *3's swells more frequent
since 8ae*), while 003's warm idle air (3.07 g/s), 032's idle cell and
b6 did not move — so a fault there would be faster than VCDS and b6
average, or come and go. **No change, so no `--expect`.**

**Which pin** (*general*, Bosch's five-pin meter as VW fits it; not
from a datasheet): 1 the intake air temperature (G42; 4.6 V with the
plug off, 15/11), 2 +12 V, 3 the earth to the ECU (its pin 12), 4 the
5 V reference, 5 the signal — **hence reading 1 first**; the step
names the pins by what they read, not by number. **Why from behind and
the clip on the battery**: a probe slipping from +12 V onto the
reference or the signal puts 12 V into the ECU's input.

**How it is read**:
- **The earth's drop** (2): a few mV is a sound contact; **tens of mV
  rising with engine speed** is the contact M2 describes, its size the
  heater's current times its resistance — and the drop from the meter to
  the ECU's earth is the one the signal carries. Read again after
  Step 3's rings (Step 3, 4).
- **The signal against 003** (3): one point of the meter's curve, kept
  beside 003's g/s for the next time; no healthy figure for this meter
  is in this repository.
- **The scope** (4): eight bits over ±10 V is a step of 78 mV, about 5 %
  of an idle signal near 1.5 V — **too coarse for an offset of a few per
  cent**, which 2 measures; it is for **dropouts and spikes**, a
  contact breaking for milliseconds that b6's 10-ms frames and 003
  would smooth over. A steady trace with the intake's pulsing is sound;
  a drop towards 0 V or a jump of a step or more that is not the
  pulsing is a contact.

## Step 3 — why, and how it is read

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
the rings, and 032 over three drives. **And H22** (`open.md`): on
27/11 004 read about 0.5 V under fuse 32 with every consumer on, and
0.1–0.2 V of it entered between the fuses and 004 — the earth side; an
ECU that sees less voltage than the injectors get over-allows their
opening delay and runs rich at idle (*reasoned*), the sign of 032's idle
cell. The supply's branch at the fuse panel (8af) stays for later
(`open.md`, *Routine, and what is kept for later*).

**Why after the belt**: one change at a time, so each captured drive
reads one of them; the belt is booked, the earth is the owner's own
work. **Why ratchet-crimped**: a crimp seals the copper against the
barrel cold; solder wicks into the strands and leaves a stiff point
that cracks with vibration (*general*). **Why the battery off**: the
work is beside the ECU's own earth; it resets 032 and 055, so they are
read first.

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
acceleration needs are where a belt a tooth out would show (H24), with
003 logged through them; 014 001 003 because they give 014's misfires,
the lambda controller, the air, the advance and the spark's gain
together. **One capture shows only a change larger than the spread
between drives** (*Where it stands*, `open.md`: the grade over minutes
2–10 of a long warm stop has run 48–70 since 12/10 with nothing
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

- **Step 1, the belt, the pump and the alternator**: for the belt a
  tooth out, `--expect common-@H24 grade-@H24 wot_mg+@H24`, and 3's
  floor and swells watched beside them — **the time in swells read with
  the day's temperature and the high revs held**, never raw: it follows
  the outside air (`open.md` S1, *From the beginning*); if the belt was
  right, nothing moves (`common=@H0 grade=@H0`). The pump: the coolant's highest and
  lowest at the stop (the fan's cycle). The alternator and the ribbed
  belt: b7 and the fuel at idle, and `a032_idle_after+@H22`. Three
  changes at once — four with the earth point C, which had no capture
  of its own (6/12) — are told apart only where a figure belongs to one
  of them.
- **The earth point C** (4/12, the owner's own, written before any
  reading): `--expect a032_idle_after+@H22 grade=@H22`; 004 nearer the
  battery with every consumer on than 27/11's 0.5 V under fuse 32 —
  *read 5/12: not met, about 0.5 V still* (`open.md` H22);
  032's idle cell over three drives against C27's threshold; 3's floor
  and swells, the common part and 003's idle air watched, predicted by
  nothing — *5/12: 003's idle air as on `61`–`62`*. The display's drives
  (`displaylog.py compare --at 2026-12-04`) read it, as no capture came
  before the belt (6/12) — *5/12, two drives after: unmoved*.
- **Step 3, the earth point's rings**: `--expect a032_idle_after+@H22
  grade=@H22`, and 032's idle cell over the three drives after it
  against C27's threshold — nearer zero than the −3.9 to −9.4 % of
  every drive since 16/11 but 25/11's −1.6; the common part and 3's
  floor watched, predicted by nothing.

**Between captures, the display** (*the owner*, 29/11): every drive's
summary (0x606) is photographed into an album of its own and written into
`docs/engine-health/display.csv` by `tools/displaylog.py`; `compare` sets
the drives before a change against the drives after it. Ten drives a side
read a move about three times smaller than one capture; the display has
no phases, no VCDS and no governor, so the capture stays the reading of
what moved, the display how far it holds.
