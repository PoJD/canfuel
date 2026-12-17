# Engine health — the next steps by return, for S1 and S3

**A review, not the plan** (*the owner's request*, 10/12/2026: an
independent read of everything so far, and the next steps ordered only by
what they cost against what they settle). `plan.md` stays the order of
work and holds only what the owner confirms; `open.md` stays the evidence.
Nothing here is a step until he moves it into `plan.md`. When a step
below is done or declined it leaves this file, and the file is deleted
when it is empty.

**The aim**: S1 and S3 — and S3 closes when cylinder 3 stops misfiring
(`open.md` S3), so **this file is about cylinder 3**. The common part
(list A) is read once, below, and left.

**What mending 3 would and would not give** (*measured* on `58`, where
3 stood level for 32 minutes; `open.md` S1, S3): **the grade** from
61–67 to about 36–42, without the swells' 80–130 — the common part
stays, as the frequent small shudders of a calm stop; **014** from 3–5
misfires a minute to about 0.3 (ten single ones in 34 minutes, on 4, 1
and 2), **not by itself the zero of *When S3 closes***. And it is all
of 3's deficit that has to go, the floor with the swells: 014 counts
about one a minute on the floor too.

**Marks**: *measured* — on this car's recordings; *general* — engine
knowledge; *reasoned* — the review's inference. **Every price and every
probability is the review's estimate** (*reasoned*), not a quote and not
a measurement; the prices are parts and tools for work done at home.

---

## Where the review lands

1. **Cylinder 3's part is inside the engine — in the head, at one of 3's
   two valves, most likely.** The owner's reading (10/12: "it is almost
   only inside the engine") is the review's too. Everything that can be
   moved off the cylinder has been moved or renewed and 3 stayed 3: three
   sets of plugs and of leads, the coil, both sets of injectors and the
   swap of 17/11, the lower gasket, the meter, the map, the purge, the
   belt, every earth.
2. **Not fuel short on 3, by measurement** (10/12, this review; `open.md`
   S1, *Thirty-two minutes level*): when 3 came up from −14…−19 % to
   level within a minute on `58`, and through `65`'s swell and its fall,
   **the lambda controller's mean stayed within a few tenths of a per
   cent**, where fuel short by that much on one cylinder moves it by
   about 3 %. With the air metered and the fuel right, what is left is
   **what 3 keeps and how it burns**: burnt gas held or drawn back past
   a valve, charge lost past a valve or the rings, an inert liquid, or
   the deposit itself. **That takes the injector's wire and driver (H4)
   off the list of things worth a session**, 6n included.
3. **The decisive readings all sit behind the upper intake** — the
   plugs, the leak-down, the borescope with 3's valves open, any soak
   aimed at 3. So the return is highest for **one well-prepared session
   with the upper intake off, at home**, and before it only what costs
   next to nothing.
4. **The common part is most likely this engine's own** (H0). Its
   engine share, about 2.3–2.4 rpm rms or 7 % of a stroke, is ordinary
   cycle-to-cycle variation for a two-valve port-injected engine at an
   unloaded 780 rpm (*general*: Heywood, *Internal Combustion Engine
   Fundamentals*, §9.4.1 — driveability suffers above about 10 % of
   IMEP), and nothing done since 24/9 has moved it. **No more money on
   list A for S1 and S3's sake.**

**The review's odds for what makes cylinder 3 short** (*reasoned*):

| cause | odds | named by |
|---|---|---|
| a valve of 3 that does not close cleanly — deposit on a seat, a lump at the inlet seat's edge, a stem dragging in its guide (H1 with H13; S18 of 18/10 its extreme) | about 72 % (65 until 10/12 evening; an order, not a calibrated probability — an independent review, 14/12) | the leak-down; the borescope with the valve open |
| chamber or ring-groove deposit on 3 with the valves tight (H13) | about 6 % (10) | the leak-down at the oil filler; the soak's before and after |
| a tappet of 3 holding its valve off (H1's lifter form) | about 8 % | the leak-down, then VW's tappet check |
| oil down one stem or guide of 3 (H18, its one-valve form) | about 3 % (5) | plug 3 beside the others; the borescope |
| coolant into 3 (H20) | about 2 % (3) | the CO₂ test; bubbles at the tank in the leak-down |
| injector 3's wire or driver (H4) | 2 % at most | — (item 2 above) |
| something not on the list | about 7 % | — |

**Re-read 10/12 evening** (*agreed with the owner*; `open.md` S1,
*What the level states tell apart*): 3 runs level for about two
minutes after every swell's fall and once for 32 minutes (`58`), 014
agreeing. A fixed fault cannot, so the forms that move gain — a
deposit at a seat's edge, a stem that drags and frees — and the fixed
ones lose: the chamber's hard deposit and a stuck ring as the floor,
oil down a stem, a weep; within the first row, a burnt or worn seat
face loses to the deposit. Floor and swell are one mechanism.

---

## The order after the independent review (14/12 night)

*A proposal, not the plan* (Claude's, at the owner's request after an
independent review of the whole folder; the review's own order is
quoted where it differs). The stages below keep their text.

1. **`fuel3`** — the ECU's per-cylinder fuel factor given to 3 alone
   (`ecu/README.md`, *The per-cylinder fuel factor*): 0 Kč, one write
   and one captured drive, and it parts B1 from B2 on "is 3 short of
   fuel", which no reading so far could. **Taken into `plan.md` as the
   next step** (*the owner*, 14/12 night).
2. **0b**, the pulse pickup on the gauge's tee (200–500 Kč): the one
   step that reads 3's valve with nothing taken off; it answers what
   `fuel3` leaves (a 3 unmoved by fuel). The review agrees: "one of the
   best ideas in the plan".
3. **0a and 0c** — time only, low yield.
4. **6n reshaped, the six resistances** (the review's proposal): with
   the ECU's plug off and the injectors left on, each pair of control
   pins measures two branches in series; six pairs give the four
   branches, `R13 − R12` and `R34 − R24` each 3's branch less 2's. 0 Kč,
   **at the next time the ECU's plug comes off for something else**
   (the plug off resets the adaptations; the pins, T80 73 / 80 / 58 /
   65 for 1–4, are from a Golf's diagram, not confirmed on this car).
   **The injectors' current at the fuse** (the review's other proposal,
   one clamp round S232's feed for all four): not with the LHT00SU1 —
   at 78 mV a step a 100 mV/A clamp gives one step for 0.8 A.
5. **Stage 1, the leak-down with the intake off** — after 1, 2 and 4,
   on what they show; **Repair A's soak only after a leak-down** (the
   review: "certainly a leak-down first").
6. **0d**, the coolant's CO₂, put back while the level holds (the
   review's view, agreed); **more spark images** for the seat's comfort
   only — the series has given what it can on 3 (the review).

**Where the review disagrees with this file** (kept as it stands
above): H4's "below 2 %" rested on the lambda mean not moving with
3's deficit, which assumes 3's lost work is lost fuel in proportion —
not measured (`open.md`, *The idle's candidates, ranked*, 14/12 night:
H4 to B2).

## The steps, by return

Cheapest and most telling first. **Stage 0** needs no disassembly and
can be done on any warm evening; **Stage 1** is the session that names
the cause; the rest depends on what Stage 1 says.

### Stage 0 — next to nothing, before any spanner

| # | step | cost | time | what it settles | chance it tells |
|---|---|---|---|---|---|
| 0a | **the vacuum gauge again, filmed through a swell** | 0 (the MAR-POL gauge is there) | 30 min | a regular once-a-cycle flick that comes with the swell and goes with its fall names a valve of 3, with nothing taken off | low (about 1 in 4 if it is a valve); a steady needle says nothing |
| 0b | **a pulse pickup on the gauge's tee**, recorded as sound beside a capture | 200–500 Kč | an evening to build, one captured stop | **inlet side or exhaust side**: 3's own pull on the manifold against the other three's, on the floor and in a swell; a pressure pulse at 3's compression or burn | medium to good (about 1 in 2) |
| 0c | **the plenum looked into through the throttle** with the borescope, after a drive | 0 | 10 min | a pool of oil or condensate on the plenum's floor that one runner could sip | low; costs nothing |
| 0d | **the CO₂ test of the coolant** | 500–900 Kč the kit | 15 min | H20, in the direction it can see | low (H20 is about 3 %); a clear test does not clear a small weep |
| 0e | **leads 2 and 3 exchanged on the coil's towers**, one captured drive, the leads back after (17/12; `open.md` H4, *The coil's two ends*; `plan.md` Part 2, *Leads 2 and 3 exchanged on the coil*) | 0 | a minute at the coil, one drive by the protocol | whether what moves between 2 and 3 alone sits on the coil's side of the leads: 3 down by about 12 points and 2 level after it, a state the image in the ECU has not shown | low (the A/C's charge helping 3 is against a spark short of voltage); a clear "no" closes the last unchanged part of the spark's path |

**0a.** The gauge of 14–15/10 read steady (`idle-log.md`), but the swell
was not known until 12/11 and nobody watched which state 3 was in. The
same gauge on the same tee, the engine warm, the MFD in and showing 3's
share (0x605); the needle filmed in slow motion from 3's floor through a
swell and its fall. *How it is read*: `open.md`, *How the vacuum gauge is
read*; what counts is a difference between floor and swell on one stop.

**0b.** The gauge is too slow for one cylinder at 6.5 cycles a second; a
pressure sender is not. A manifold-pressure sender from a breaker's yard
(three pins: 5 V from a power bank, earth, signal) or a piezo disc on a
hose stub, on the tee where the gauge goes; its signal through a
capacitor of about 10 µF and a divider into the phone's or the laptop's
microphone input, **recorded beside a capture and set on it as the
tailpipe recording of `50` was** — the capture names every stroke
(`cylscan.py`), the sound gives each cylinder's pull. The LHT00SU1 is no
use here (78 mV a step on a signal of tens of mV). *How it is read*
(*general*, the pressure-pulse method of Pico's and Thompson's guides,
`open.md`, *What the forums say*; *reasoned* for this car):
- **3's pull smaller than the other three's, and smaller still in a
  swell** — 3 takes in less fresh charge because it is part-filled from
  the exhaust side: **the exhaust valve**.
- **a pulse of pressure into the manifold at 3's compression or burn,
  growing in a swell** — **the inlet valve**.
- **3's pull like the others' in both states** — the charge goes in and
  is lost or spoilt afterwards: the rings, the deposit, a liquid; the
  valves less likely.
The same pickup on the dipstick tube reads the rings (a pulse at 3's
burn), at no further cost. No maker's figure exists for any of it; it is
read as 3 against 1, 2 and 4 and as floor against swell.

**0c.** *Reasoned*, new with this review: a liquid that gathers and is
then drawn into one runner is the one thing outside the head that could
make a sawtooth with the air and the fuel right — the breather's oil and
condensate reach the plenum with the intake air, and on 17/11 a brown
liquid stood at the backs of inlet valves 2, 3 and 4 (`open.md` H18).
Against it: the lower manifold was washed that day and the swell came
back at once. The throttle held open, the engine off, straight after a
drive with pulls.

**0d.** Kept because it is cheap and H20 has never had it
(`refuted.md` C13).

### Stage 1 — one session with the upper intake off, at home

**About 1,500–3,000 Kč** (a leak-down tester 900–1,800 Kč if none can be
borrowed, a small compressor needed with it; a chamber cleaner 300–700
Kč; the upper intake's gasket), **half a day**. A garage's leak-down on
four with the intake off is its two to four hours of labour on top and
cannot be timed to a swell.

**Why this one session is the best return**: it is the only way to the
plugs, and through the plug holes to everything that names the cause —
and it can carry the cure's first try in the same sitting, with a
reading before and after. **The cure's try is now `plan.md` Step 3**
(the soak, *the owner*, 10/12 evening, with no reading before it); the
readings below are what the same session could add, the owner's
decision.

In order:
1. **The drive and the stop first**: a drive with pulls, then a warm
   stop with the MFD in until 3 is **in a swell**; the engine switched
   off there (*agreed with the owner*, 12/11). The swell outlasts a
   warm engine-off of minutes (`open.md` S1); whether it outlasts the
   time the intake takes to come off is not known, so the intake comes
   off at once and cylinder 3 is read first.
2. **The plugs out in firing order, photographed** on their firing ends
   (8v): 3 beside the others — oily (H18), washed clean (H20), sooted
   (a diluted or rich burn), or like the rest.
3. **The leak-down, 3 first and twice** (two turns apart), then 1, 2,
   4: the loss in per cent and **where it hisses** — the throttle (the
   inlet valve), the tailpipe (the exhaust valve), the oil filler (the
   rings), bubbles in the expansion tank (the gasket). **At the lowest
   pressure the tester holds first** (*reasoned*, 14/12 night;
   `open.md` S1, *The spark series, cylinder by cylinder*): what the
   spark series left of 3's floor fits a valve late onto its seat
   (H1's first form since, *agreed with the owner*), which several bar
   press shut and would read tight.
4. **The borescope in 3 with each valve open** — the crank turned by
   hand until the inlet, then the exhaust valve stands off its seat:
   the seat's face and the valve's, which no frame of 19–20/10 shows
   for 3 (`open.md` H1); then cylinder 2's the same way, for a sound
   one beside it.
5. **The soak** — **moved into `plan.md` as Step 3, repair A** (*the
   owner*, 10/12 evening: in the spring, with no reading before it);
   one cylinder at a time, 3 and 4 first. If the readings above are
   ever taken, they ride on that same session, before it.
6. **The leak-down on 3 again**, after the soak — the before and after
   on the spot.

**How Stage 1 is read, and what it leads to:**

| the leak-down on 3 | reading | next, by return |
|---|---|---|
| hisses at the **throttle** | the inlet valve of 3 | the port soak (5) and the reading after; if it stays — Stage 2 |
| hisses at the **tailpipe** | the exhaust valve of 3 | the chamber soak (5) and the reading after; if it stays — Stage 2, or S1 closed as *acceptable, cause known* (*the owner*, 4/11: no head off) with Stage Z |
| hisses at the **oil filler**, more than 1, 2, 4 | 3's rings (H13's ring form) | the ring soak, and the EPR flush that rides with `plan.md` Step 3 |
| **bubbles** at the tank | the gasket or the head (H20) | cause known; the owner's decision |
| **3 like the others** | the fault shows only running and hot, or it is the deposit's burn (H13) | the soak's capture decides; then a running pressure trace in 3 (below) |

### Stage 2 — only if Stage 1 names a valve and the soak does not hold

**The camshaft out, the head on** — about 1,500–4,000 Kč in parts and a
day (*general*): with the cam and the tappets out and the cylinder held
on air, **3's tappets renewed** (the lifter form, cured), **its stem
seals renewed**, the valve let down a few millimetres onto the piston to
**clean the stem and feel the guide's play**, and turned and tapped on
its seat to break a deposit there. It reaches everything of H1's but a
burnt or worn seat face, which needs the head off — and the leak-down
after says which it was. Not worth doing before Stage 1 has named the
valve.

### Stage Z — done 12/12, and the spark series after it (13–14/12)

**Written 12/12 at 4 steps** (`plan.md`'s `ecu2`; `idle-log.md`,
12/12): the idle's spark 3° later as planned, **its charge up about
4 %, not "about a fifth"** (the air and the fuel each 3.8 %, read 13/12
against December's long stops: `open.md` S1, *What Stage Z 4 changed,
measured*) — the figure this section gave had no reckoning behind it,
and at the idle's 4° before top dead centre three degrees cost only a
few per cent of the charge's work. b7 fell 2 % and 014's load did not
move, so the larger charge the cover counted on (3's weak strokes
gone above b7 25 and with the A/C) was not made; 8 steps later was
reckoned at 7–11 % and gave 12 % (`71`), 10 later 16 % (`73`); the
first drive's warm stop had no swell, the stops after it swelled
again, and the second drive's (`69`, 13/12) swelled in its first ten
minutes. **The spark series** (13–14/12, −4.4° to +9.8° at the warm
stop; `open.md` S1, *The spark series read*) left 3's floor where it
was — the slow burn on 3 settled against (`refuted.md` C37) — and
moved the governor and the others; the owner kept `stagez-10.bin`
(14/12; `plan.md`, *Which image stays*), then tried `steep.bin`
(`ecu7`, `74`), not kept, and the idle at 860 rpm (`ecu8`, `75`), no
calmer; `ecu9`, 4 earlier, next (14/12 evening). **What the series
says of the charge** (14/12 night; `open.md` S1, *The spark series,
cylinder by cylinder*): 12–16 % more air left 3 where it was, as
`53`'s electrical loads had; the charge that helps is the A/C's, twice
the work a stroke, out of any image's reach — so an image tunes the
idle around 3 and is no step towards 3's cause. The section
as it stood — the case, the lambda controller's answer, doing it at
home, the tables found in the image: `git show
ca9ab29:docs/engine-health/roi-plan.md`; the tables and the tools stay
in `ecu/README.md`.

### Stage Z further — what else the ECU could hide (14/12, *the owner's question*)

**Moved into `plan.md`** (*the owner*, 14/12): the steep spark (`ecu7`,
`0x0B850` alone tilted about the idle) and the idle speed at 860 rpm
(`ecu8`) — the steps in Part 1, the images cell by cell and their
predictions in Part 2, *`ecu8` — why*. **`ecu7` done and read 14/12**
(`74`; `plan.md`, *`ecu7` read*): the slow swing calmer, a faster swing
at 2–3.5 Hz and the seat worse — not kept; `ecu8` on `stagez-10.bin`'s
spark. **`ecu8` done and read 14/12 evening** (`75`; `plan.md`,
*`ecu8` read*): the 860 rpm idle as calm as `73`, in the seat and on
the bus, for a seventh more fuel and a hotter stop — `stagez-10.bin`
back proposed. What they rest on:
`ecu/README.md`, *How an axis is stored* (the image's axes read anew;
the warm idle runs on `0x0B850`, with the A/C on too (`75`); where
`0x0B87B` runs is not known) and
`open.md` S1, *`70` read as what it was*.

**Left here, not proposed.** *The steep spark about `stagez-10.bin`'s
level* — `ecu7` has been felt (`74`): the tilt past `70`'s moved the
swing to where the seat feels it worse, so a steeper `stagez-10.bin`
is not worth asking; *a gentler tilt*, no steeper than `70`'s, is the
only form left, and it rests on one 8.5-minute stop. *The lambda loop
at idle* — its lean half holds twice the weak strokes of its rich half
(`open.md` S1), so a loop held a little rich or swinging less at idle
would be the aim; its tables are not identified in this image, and
finding them is the work the spark tables took (a change, then 001 and
033 at the warm stop). *The misfire detection's threshold* — it would
quiet 014 and nothing else; S3 closes on what 3 does, not on what the
ECU counts (`open.md`, *When S3 closes*).

### The repairs beyond it, with no reading first (10/12, *the owner's question*)

*The owner's question*: the cheapest repairs aimed at 3's valves (or
all eight) if the leak-down and the other readings are left out.
**Repair A**, the soak, is `plan.md` Step 3 (*the owner*, 10/12
evening). What would come after it, by price; **the chance each mends
3 is the review's estimate** (*reasoned*), read off the odds above:

| | repair | parts and tools | time | reaches | chance it mends 3 |
|---|---|---|---|---|---|
| A | the soak, chamber and port (`plan.md` Step 3) | 500–1,000 Kč | half a day a cylinder | deposit on a seat or in the chamber | about 30–40 % (20–30 until the level states were read, 10/12 evening) |
| B | **the camshaft out, the head on** (Stage 2 above): all eight tappets, 3's (or all) stem seals, the stem cleaned, the guide's play felt | 2,000–4,500 Kč (tappets, seals, the cover's gasket, the cam's seal, a spring compressor for a head on the engine, an air adapter for the plug hole) | a day to a weekend | a tappet, a stem dragging, oil down a stem | about 15–20 % more than A |
| C | **the head off**: all eight seats lapped or recut, the stem seals, the guides checked, the chambers and crowns cleaned | 6,000–10,000 Kč at home (the gasket set, the head bolts, a machine shop's valve work); 15,000–25,000 Kč at a garage | two weekends | every form of H1, a burnt seat face included, H13, H18, a head gasket (H20) | about 70–75 % |

- **B takes the timing belt off the camshaft's wheel** (*general*) —
  the belt renewed on 8/12 can go back on if it is marked first, and
  the timing is set again.
- **A and B together cost about half of C** and cover about half of
  the odds; **C alone** is the single repair most likely to mend 3,
  against *the owner*'s leaning of 4/11 (no head off) — and **less
  likely to be needed since the level states** (10/12 evening): what C
  alone reaches, a burnt or worn seat face, is a fixed fault, which 3's
  half hour level on `58` weighs against.
- **Between A and B, a reading at a few hundred crowns**: a compression
  tester's hose with its valve core out, in 3's plug hole on a
  compressor's air — no per cent, but where it hisses (the throttle,
  the tailpipe, the oil filler) says whether B or C is the one that
  can reach it. Not in the plan; *the owner* decides.

### Further off

- **A running pressure trace in cylinder 3** (a WPS500X or a cheap
  300-psi sender with a plug adapter; 1,500–6,000 Kč; the intake off and
  on twice): reads 3's valves and its residual gas while it swells —
  the best single reading there is (`open.md`, *What the forums say*),
  and the next step only if Stage 1 leaves 3 like the others.
- **The secondary ignition, lead 3 against lead 2** on one coil: a
  foil pickup on each lead into the LHT00SU1 reads the spark's length
  (time, not volts), shorter in a diluted or lean cylinder — it would
  say again that 3 burns badly, not why.

---

## The review of 16/12 — after the fuel maps, and the altitude factor

*The owner's request* (16/12): everything since the fuel maps read
again, the cylinder-2 misfire code and the altitude factor with it, and
the next steps proposed; the aim first of all that no cylinder
misfires. **The owner's word the same day**: the trace of the factor's
readers at once (done, below); the swing's recipe at once (built, in
`plan.md` as *Next*); VCDS 014 006 003 on the drive home (`alt1`, done
and read the same evening: `open.md` H23, *`alt1` read*); `plan.md` Step 4 dropped; the two throttle
bodies on the bench and the original refitted **stay here, out of the
plan, unless the factor is shown to bear on the idle as well** — by
the trace, he said the same day: it found the path in the code and the
data do not show it, so they stay; **the swing's place and its rule
confirmed** (the rule his again that evening, after A008.1: the data
first, the seat only on his outright word; `plan.md` Part 2, *After a
change*). **Later the same day: the new body stays and the
model is fitted to it** (*the owner*) — step 6 of this table left for
`plan.md` (built 16/12 night: *The throttle model's fit*); 5 stands behind it, and A is answered by
its drive. What
is left below is a proposal: none of it is in `plan.md`.

**What the fuel maps' days hold up to** (`open.md` S1, *The fuel factor
series, read by pair*, *`fuel134` read*, *`fuel134b` read*,
*`fuel134-adv8` read*; one drive an image, read against one baseline
each):
- **Held**: extra fuel on 3 takes its swells away (three images, three
  stops); the cylinder the factor leaves out goes weak; `81`'s stop the
  calmest on record by the grade and by the seat; the weak strokes of 2
  and 3 sit in the lambda loop's lean half, 2.5–3.8 to one.
- **The factor moves fuel between cylinders, it adds none at the idle**
  (*reasoned* from 032): the loop takes the image's mean back (−7.0,
  −4.7, −4.7, −8.6 on the idle cell), so with 138 on three cylinders
  the three run about 1.8 % richer than on the original and **2 about
  5.5 % leaner** (1.078 and 1 over their mean, 1.059). 2 is now the
  cylinder at the edge — under −10 % for six minutes at 134, low from
  minute 12 on `81`, **P0302 on 16/12** — as "every cylinder's margin
  is a few per cent of fuel" predicts. One value and a mask cannot
  feed all four: the three-level factor is a patch to the code.
- **Not shown yet**: that `81`'s calm repeats (one stop; 16/12's
  display read 40–60 where 15/12 read 30–40, on a reset's first day
  with 49 minutes of idle); which of the spark and the fuel made it;
  why 3's floor read −5.5 % on `81` against −2.3 % on `79`.
- **The cause is where it was**: the images treat the margin; what
  holds 3 under the others (H1, H13, H4 in the ranking's order) is read
  only with the intake off (*Stage 1*, above; `plan.md` Step 3 in the
  spring).

**The altitude factor, traced** (`open.md` H23, *The low state is the
load's cap*, *What the factor reaches*; `ecu/README.md`): the meter's
"low state" is the ECU's cap on the load; the factor that moves the
cap is learnt from the meter against a throttle model, and stands at
0.60–0.78 since the throttle body of 2/10 where 0.99 stood on 24/9
(that log still through the old meter; A008.4, `open.md` H23).
**The meter is sound.** What it costs at a pull — the fuel reckoned on
a load cut by a tenth or more, the enrichment withheld, 1–2.5° more
advance (S4) — stands. **Its readers, every one traced 16/12**: **one
path into the warm idle, the idle air** — the pre-control, the
adaptation and the regulator scaled by 128 / factor, so the governor's
air works at 1.45 times its calibrated gain at 0.70 or below; not the
idle's spark, its fuel, the lambda maps or 014's counting; the
cranking fuel 11 % down; the phase after a cold start ended under
0.70; four diagnoses at a standing idle not run under 0.72–0.74.
**The idle's figures do not follow the factor** on the captures (ρ
within ±0.3; split at 0.72, nothing once the image-change days are
left out), and 055's learnt air leans the predicted way by a third of
the predicted size — **a path in the code, not an effect in the
data**. So mending the factor is still not expected to stop a misfire;
the one thing that would say otherwise is the idle's air run at its
calibrated gain (step A).

**The steps left, by return**:

| | step | cost | what it settles |
|---|---|---|---|
| A | **A recipe that takes the factor out of the idle air**: the two curves on the factor in the idle air's chain flat at 128 (`0xA267`, slot `0x024A`, 186 / 161 / 143 / 128; `0xA41D`, slot `0x0292`, 114 / 119 / 123 / 128) — eight cells, on the image that stays; never with another change | one flash, one captured drive; *new 16/12, from the trace*; **answered by the model's fit's drive** (`plan.md`, *The throttle model's fit*) — taken only if that fit is not built | **whether the factor reaches the idle in the car and not only in the code** — the owner's condition for 4 and 5, read without a spanner: the pre-control 1.29 → 1.00 and the governor's air gain 1.45 → 1.00. `--expect`, to be written into `plan.md` Part 2 if he takes it: 055's learnt air up by 0.5–0.9 g/s after its relearn, the regulator's swing and `hunt_rpm` down, the air and the speed unmoved; **3's floor, the weak strokes and 014 predicted unmoved** — and if they move, the factor does reach the misfires |
| 4 | **The two throttle bodies on the bench**: the labels; the bore at the plate and 20 mm either side of it (straight, stepped or rounded); the plate's diameter; the potentiometer's volts against the plate's angle on both at 5 V — closed, about 10°, 20°, 30°, 45°, open | half an hour, no car; **kept here** (*the owner*, 16/12) | whether the bore or the potentiometer's curve differs — which of the two a remedy would have to mend |
| 5 | **The original body back for one captured drive** (its idle stop is worn 1–2 mm and its idle switch silent, so for the drive only): 098, the fault memory cleared (the factor to 0.90), the protocol with VCDS 014 006 003 | about an hour and a drive; **kept here** (*the owner*, 16/12), **behind the model's fit** (the new body stays): only if the fitted model does not hold the factor | `--expect`, to be written into `plan.md` Part 2 if he takes it: the air over the model 0.95–1.0 at 20–35°, 006.4 rising towards −3 to −8 %, the load field under 99 % at every pull, every pull high; the idle's air gain back to about 1.05; **the idle predicted unmoved** — and if it moves, that is the finding |

**The order the review would take**: the swing first, as planned — it
is the one change aimed at the misfires of 2 and 3; then the model's
fit (`plan.md`, the owner's order of 16/12), whose drive answers A's
question; A itself only if the fit is not built; 4 whenever the old
body is at hand — it tells the potentiometer from the bore, which the
fit does not need; 5 only if the fitted model does not hold the factor.
**The owner's decision, 16/12 evening: the swing and the fit in one
image**, each read on its own gauge (`plan.md` Part 2, *One image or
two*) — so A's question, whether the factor reaches the idle, gets no
answer of its own from that drive. **Done 17/12** (`85`; `plan.md`
Part 2, *After a change*): the swing's gauge met, the fit's first
and third met (006.4 −1.6 %, every pull high), its second — the
factor standing still — read on 006 after the next image's write
(its morning's drive dropped, 17/12 evening); so 5 stays behind that
reading and A is not built. **The fuel factor moved to 3 and 4 at
134 left this review for `plan.md` on 17/12 evening** (Part 1,
*Next*, confirmed by the owner, with the spark's full-throttle
corner); a factor for each cylinder stays behind it, a change to the
ECU's code.
**Unchanged**: Stage 1 and the soak in the spring remain the best
return for cylinder 3 itself.

---

## What the review would not spend on, for S1 and S3

*The owner decides; `plan.md` is unchanged.*

- **6n, the injector circuits to the ECU** (H4): item 2 above — the
  mixture does not move when 3's deficit comes and goes, so no reading
  of that wire can explain it, and the ECU's plug off costs the
  adaptations and days of a blind 014.
- **`first3`'s 020** (S4): it reads cylinder 4's knock window, which
  cannot touch 3. Worth doing for S4's own sake, not for the idle's.
  *(Step 4, the meter's plug from behind, stood here until 16/12: the
  owner dropped it once the two states proved the ECU's cap, `refuted.md`
  C38.)*
- **8u the rail's gauge, 8af the supply's cables, 8ag the breather, 8e's
  checks, H2's leak, H8's throttle** — list A or the mixture; none can
  pick a cylinder.
- **More cleaner in the tank, another hydrogen clean**: five tries,
  nothing kept (`open.md` H13).

---

## What this review changed elsewhere (10/12)

- **10/12 evening**: the odds re-read on 3's level states (above the
  steps; `open.md` S1, *What the level states tell apart*, with H1,
  H13, H18 and H20 and their rows in the ranking).
- **10/12 evening**: Stage 1's soak moved into `plan.md` as Step 3,
  repair A, in place of the cleaner drawn in through a vacuum hose
  (*the owner*); the repairs beyond it priced (*The repairs beyond
  it*).

- `open.md`, *The idle's candidates, ranked*: **H4 last of list B**,
  below H20 (the mixture's evidence, item 2); H1's forms put in order;
  list A's order kept, with the note that it is not worth a step for S1
  and S3.
- `open.md` S1, *Thirty-two minutes level*, and H4: the lambda
  controller's figures through `58`'s step and `65`'s swell.
- **The closures read again** (`refuted.md` §A–§D against `open.md`'s
  evidence; H23's own 900 lines and §D's long entries read only in
  their summaries): **the review agrees with every one**. Three it
  would keep in mind rather than reopen: **A4** (12 bar on all four)
  excludes only a gross loss, as the entry says itself; **D10** (S18,
  3 out cold with a tick at camshaft rate) is closed as a symptom and
  is the strongest single sign that a valve of 3 has hung before, so it
  weighs for H1; **A15** settled the breather as a leak of air, never
  as a carrier of liquid into the plenum — Stage 0c looks, at no cost.
