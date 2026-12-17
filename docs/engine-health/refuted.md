# Engine health — refuted hypotheses and answered questions

The companion of `open.md`. **Every idea about this engine that was
put forward and then settled against**, with what settled it, and the
questions that were simply answered. It exists because each entry here was a
plausible idea once, and plausible ideas come back: read this before
proposing a cause.

The same two rules as `docs/firmware/refuted.md`, which covers the firmware, the board and
the toolchain: **only settled things go in**, and **nothing is deleted**. If
new evidence un-refutes an entry, say so inside the entry and move the
hypothesis back to `open.md`.

The entries are short on purpose. The full reasoning behind them was the
long version of `open.md`, which is in git:
`git show 7c69883:docs/engine-health.md`.

**Strength of each refutation**, because they are not all equal:

- **measured** — a measurement on this car contradicts it
- **replaced** — the part was replaced and the symptom stayed
- **argued** — a measurement makes it very unlikely, but does not exclude it
  outright. Say what would revive it

---

## A. Causes of the idle stumble and the misfires

### A1. "The old injectors were dribbling, and that is the idle fault" — replaced

**Believed:** for most of the investigation; the leading explanation after the
burned-through converter, the −4.7 % idle trim and the cold overrun burble.
**Refuted by:** four new Bosch injectors (23/9) and the stumble and the
misfire counter both stayed (post-repair drive, 24/9).
**What survives:** the old injectors probably did cause part of the bad
cold start (C3). *Until 4/10/2026 this read "the old injectors probably
did cause the cold-overrun burble and part of the bad cold start (C1,
C3)": the burble is back on the new ones, warm (C1, `open.md` S14).* They were never bench-tested; they are
kept, but **not labelled by cylinder** (this said "labelled" until
28/9/2026). By inspection at removal, cylinder 1's nozzle was the dirtiest and
cylinder 4's the cleanest (*owner*, numbering confirmed 28/9/2026); the loose
injectors can no longer be matched to those cylinders.

### A2. "Fouled plugs or tired leads" — replaced

Plugs and leads new on 17/9, misfires unchanged. The old plugs were worn out
after ~1,500 km, one visibly worse than the rest — **from which cylinder is
not known**, since they were not labelled. (This said "1 and 4 the worse pair"
until 28/9/2026; nothing recorded that pair. See A9.)

**The gap** (*the owner's question*, 2/11/2026: never measured, taken as
set in the box). How it would act (*general*): a gap closed up leaves a
small flame kernel that the thin, diluted idle charge lights badly — an
idle misfire; one opened up needs more voltage and fails under load
first. **Why it is not the idle** (*reasoned*): three sets from three
sources — Dakuma's of 17/9, NGK's box of 10/10, VW's of 21/10 — all the
same `BKUR6ET-10`, whose `-10` is NGK's code for a 1.0 mm gap set at the
factory (*general*), and the idle the same on every one of them (S1);
one wrong box is possible, three are not. And the `T` is NGK's code for
three ground electrodes, a plug made to be fitted as it comes, not bent
(*general*). Measuring one with a wire gauge would cost the plenum off
again for a doubt this small; not done. **3/11 evening, asked again by
the owner**, after `43` named cylinder 3 (`open.md` S1, *Every stroke
named*: 3 the weak one at every warm idle on record): the three-boxes argument covers a set, not **one plug on 3**
closed up in the fitting or knocked on the way in, which would act on
that cylinder alone; *reasoned*. Still not measured; it would be read
with plug 3 itself whenever the plenum comes off (`open.md` H13); no
plug change for now (*the owner*, 3/11).

### A3. "The ignition coil" — replaced

New in 6/2026, and the idle misfires outlived it. (The historical full-load
misfire it was changed for is gone — C4.)

**One form of it came back and was set aside, 17/12/2026, at the owner's
decision**: a leak on one end of the new coil's secondary, proposed for
what moves between cylinders 2 and 3 alone (`open.md` S1, *2 against 3,
minute by minute*). **The owner**: every part of the spark's path is
new, and the trouble was there before this coil — so the leak would
have to be on two coils. The test (leads 2 and 3 exchanged on the
towers, one captured drive; predicted 3 down by about 12 points and 2
level) was declined and never run: **settled by the history, not
measured.** Not read by it: the stroke-by-stroke picture exists only
since 24/9, on the new coil; what is known from before it is the idle
misfiring as the owner knew it.
**As it stood in `open.md` H4 when it was set aside:**

> **The coil's two ends** (S1, *2 against 3, minute by minute*; *the
> owner's* question why one of 2 and 3 goes down as the other comes
> up). This entry set the coil aside because "its coil output also
> fires 2, the strongest" — which takes a fault at the coil to weaken
> both plugs alike. **It need not** (*general*): a twin-spark coil's
> secondary has plug 2 on one end and plug 3 on the other, in series
> through the head, one firing with its centre electrode negative and
> the other positive; a leak to earth on one end — in the coil's tower
> or its casting — takes the spark from that end's plug and lets the
> other fire through the leak without the second gap. That gives one
> cylinder of the pair down, its mate not, on no other cylinder, coming
> and going with heat and damp, and answering fuel (a richer charge
> lights from a weaker spark). **For**: the exchange between 2 and 3
> alone on five stops of thirteen; 3 the weak one through three sets of
> leads and plugs, which leaves what they plug into; the coil
> is the one of 25/6/2026, never changed since. **Against**: the larger
> charge of the A/C helps 3 at once, where a spark short of voltage
> gets worse; no fault stored for a pair of cylinders; the idle is
> better with the electrical loads on; the towers and leads never
> watched in the dark (*Kept for later*). Weak, and not ranked on it:
> the ranking is unchanged. **The test costs a minute and no tool**:
> leads 2 and 3 exchanged on the coil's towers (they stand side by
> side, the coil fires both at once, so the engine runs the same) and
> one captured drive by the protocol — `plan.md` Part 2, *Leads 2 and
> 3 exchanged on the coil*.

### A4. "A per-cylinder mechanical fault: burnt valve, broken rings, head gasket between cylinders" — measured

**Refuted by:** compression 12 bar, even on all four (garage, 17/9). The
evenness is the result; the absolute figure is weak. **Does not cover** a valve
that seats at cranking speed but not on a hot idle — that is H1 in
`open.md`, and a warm leak-down test is its test. **Weaker than it reads**
(4/11): VW allows 10–13 bar new and **3 bar between cylinders**, the reading
was cold, cranking, in whole bar, and taken on 17/9, before the cleaner,
S18 and the deposit on 3 seen breaking up — so it excludes a gross loss and
nothing finer.

### A5. "One bad cylinder dominates the idle roughness" — measured

**Refuted by:** the per-cylinder periodogram of engine speed (`idledips.py
--cylinders`). The period-4 line is just as strong in the smooth recordings as
in the rough ones (13.4× against 13.1×), and the four phase slots differ by
3.5–5.9 rpm with no consistent outlier. The unbiased per-cylinder spread
(`sd_true`) is 1.95 rpm rough against 1.09 smooth, a weaker separation than
the idle grade gives, and confounded with temperature.
**Limit:** four cylinders equally bad leave nothing periodic, so "all four
together" is neither confirmed nor refuted.
**Partly un-refuted, 9/10/2026** (`open.md`, *Naming the cylinder*,
*What the dip shares said, and what stands*). The slot **means** still show no outlier, and that
stands. But the **dips** — the events this hypothesis was about — keep to
one slot: 256 of 720 pairs of dips in one phase-intact run fall on the same
slot, against a quarter by chance (p ≈ 2×10⁻¹⁰). A cylinder that stumbles
on a few per cent of its strokes hardly moves its mean, which is why the
periodogram could not see it. Not "dominates" — roughly 45 % of the dips on
one cylinder, by a model fit — but not four alike either. Back in
`open.md` as the question `plan.md` step 3.5 answers. **17/10/2026**:
the pair figures above were read on runs seconds long and run high; on
minutes-long runs the dips put about two thirds on **two** neighbours in
the firing order, and on `31`, where the cuts name the slots, those are
cylinders 4 and 3 (then `open.md`, *One cylinder or two*; withdrawn
12/11, below). Still not four
alike, and still no outlier in the means. **5/11: an outlier in the
means after all, once the cuts name the slots** (`open.md` S1, *A steady
pattern over the cylinders*): warm, on `31` and `43`, 3 and 4 give 3–4 %
of a stroke less and 2 about 6 % more, and the pattern is about a third
of `IdleHealth`; the unnamed slot means could not show it because their
phase is lost between runs. **12/11: one cylinder after all, and it is
3** (`open.md` S1, *Every stroke named*; `tools/cylscan.py`): with a
stroke count that does not slip and the crank wheel's own alternation
taken out, **3 gives 10–20 % of a stroke less than the mean at every
warm idle since 24/9, has 35–77 % of the weak strokes and 80 % of
014's rises since the VW leads**; 4 is level warm. The dip shares
above ("two thirds on two neighbours", "4 and 3", "3 and 4 give 3–4 %
less") came from a count that slipped with the alternation left in,
which read 4 low and 3 high; the tools behind them were removed 12/11.
"Dominates" still overstates it — the common part is most of
`IdleHealth` — but the outlier this entry denied is there.

### A6. "The evaporative purge" — measured

Block 070: TEV OK, lambda deviation 0.0 %. Also purge runs warm, while the
stumble was worst mid-temperature and present cold. *(9/10/2026: the
stumble is in fact roughest cold and present warm — `open.md` S1. The
refutation stands on block 070.)* *(24/10/2026: **partly reopened.** 070 commands the
valve open and reads the response, so it shows a valve that **opens**; it
cannot show one that **seals** without power, and 0.0 % says only that the
canister gave nothing at that moment. A leaking valve is back in `open.md`
as **H16**, for the rich idle trim and S19, not for the stumble. For the
stumble the refutation stands, on other grounds now: a dip is one firing,
and vapour reaches all four as an even flow — H16.)*

### A7. "A large intake (unmetered) air leak" — argued

**Refuted by:** the idle trim reads −3.1 %, slightly rich, on the new MAF. A
leak big enough to misfire a cylinder, and the misfires themselves (oxygen
through an unburnt cylinder), would both push it positive: one runner
leaking dilutes to a quarter at the one sensor, but a cylinder has to run a
long way lean before it misfires. **A small leak at one runner is not excluded** and is
H3 in `open.md`. *(25/10/2026: **stronger since.** P0172 stored on 24/10
says the ECU ran out of room taking fuel *away*, and VW's evaluation of
032 for this engine reads unmetered air from **high** idle values, never
low (`vcds.md`, block 032). A small leak still hides if a larger rich
source outweighs it: the trim is their sum.)*

### A8. "The secondary-air combination valve or N112 open at idle — air or exhaust between intake and exhaust (an uncontrolled EGR)" — measured

**Refuted by:** two owner tests on 25/9. Test 1: pump hose pulled off the valve
at a warm running idle, nothing pulsed out — the valve seals. Test 2: the thin
hose between N112 and the valve pulled off, cold — neither end passed air, and
the ECU set a secondary-air fault, which is the system behaving as designed.
From the owner's photographs the small hose on the valve runs to a second
module with its own connector, read here as N112 (SSP 233 p. 20 diagram);
its part number was not legible. The P0411 of 11 August was a hose that
came off during the heater work, refitted since.
**Test 3, owner-reported 27/9/2026:** the line from N112 to the valve pulled
off at a running idle — the state of every August recording — and
`IdleHealth` did not change. Date and oil temperature not noted. It closes
the one route by which the refitted line could have made September's idle
worse than August's (`open.md` S1).

### A9. "Plugs 1 and 4 worse means injectors 1 and 4 were leaking" — argued

**Weakened past use.** The AQY has two twin-spark coils (SSP 233 p. 5), so 1
and 4 share one coil output and its leads; the old coil was probably original
and those plugs spent 3½ of their 4 years on it. Cylinder 4's old injector had
the cleanest nozzle. **The pair names a coil output, not two injectors.**

**Premise withdrawn, 28/9/2026:** the old plugs were never labelled by
cylinder, so "plugs 1 and 4 worse" was never an observation — only that one
plug was worst, and not which. The entry stays refuted; there is now no pair
for either reading to explain.

### A10. "Knock control is causing the idle stumble" — measured

No retard on any cylinder at idle in either knock log (0 of 443 idle samples
on 24/9), and group 026 sits at its floor at idle. The ECU changes nothing at
idle on account of the knock sensors, and misfire detection uses crank speed.

### A11. "The MAF swap made the idle worse" — measured

It came from the 014 counter, which read more at the hot idle after the swap.
**Refuted by:** engine speed. Dips at a standstill idle fell 51–65 % at every
oil temperature band; the counter was counting five to fifty times more per
dip. The ruler changed, not the engine. Dips a minute at a standstill idle,
morning (old MAF) → afternoon (new MAF): 22.1 → 10.9 at 57–84 °C of oil,
14.5 → 5.1 at 84–92 °C, 21.4 → 8.7 at 92–111 °C.

*Added 3/10/2026 — why the ruler changed, reasoned rather than measured:*
in Bosch's misfire detection the roughness threshold depends on load
(`vcds.md`, block 014, *What the number is*), and this ECU computes load
from the MAF. The new MAF reads less air than the over-reading old one
(C2), so a lower load, a different threshold, and the same dip crossing
it more often.

### A12. "Misfire detection's 20 % load threshold masked the morning's misfires" — measured

Real in kind, small in size: re-running the morning as if on the new MAF
loses at most a tenth of detection time. It does not explain the change of
counts per dip.

### A13. "The exhaust leak behind the converter affects the mixture or causes misfires" — argued

The rattling joint is downstream of both lambda probes, so nothing drawn in
there reaches either probe; this ECU meters fuel from the MAF's air mass, so
back pressure does not move the fuelling; and a leak outside the cylinder does
not stop it firing. Tightening the clamp did not move `IdleHealth`.

### A14. "A contaminated fuel supply is still feeding the injectors" — measured

Lines from the tank flushed with the filter off, and through the new filter:
clear petrol at every stage (23/9). The filter that came off was sound. The
older chain (dirty tank → holed filter → spoiled injectors) is **unresolvable
now**: the tank's replacement date is unknown and the old injectors went
untested. Parked, not refuted. *Added 10/10/2026* (*owner*): until the
summer of 2026 the tank held fuel about three years old, from before the
lay-up — a plausible source for what spoiled the old injectors, and not
one that is still there: the lines ran clear on 23/9.

### A15. "The crankcase ventilation or the cover gasket causes the idle" (`open.md` H9) — measured

**Believed:** 26/9/2026, when oil was found at the back of the head: a
breather or a cover joint open to the outside lets the crankcase draw air
past the MAF at idle.
**Half right, and settled for the idle.** The cover gasket *was* S10's
leak — first a hardened original, then a wrong part with an open arch —
and it is repaired (`open.md` S10, closed). But the breather was replaced
on 2/10 and the cover sealed with the right gasket on 4/10, and the
misfires were still counted that day, on a joint that stayed dry hot and
cold. **What is left of it** — the original breather hose and its plastic
connector — is an ordinary unmetered-air point, H3's, and the intake
smoke test covers it (`plan.md` step 2a). **What would revive it:** smoke
at the breather's own seat or the new gasket's joint.

**The original breather hose seen off the car, 12/10/2026** (*owner,
photographed*: `photos/breather-hose-2026-10-12-*.jpg`): `06A 103 493 N`,
its larger end on the breather, its cuff on the intake hose behind the
MAF (*owner*). **The cuff's moulding seam has opened into a split at its
end**, the cuff's edge is torn in places, the outside of the bend by the
tee is crazed, and the inside carries oil and deposit — **a black,
sticky layer about 0.5 cm deep round the inside, oil with dust or other
dirt, not oil alone** (*owner*, 12/10/2026). Where the dust came from
was not established; the airbox crack let unfiltered air in ahead of
the MAF, and this hose's cuff sits in that stream (*reasoned*, not
shown). A split under a
clamp can open with heat and movement. **It does not revive this
entry**: the cuff sits on the intake ahead of the throttle, at
intake-pipe pressure, where a split draws little at idle (*reasoned*, as
C9), and whatever it draws reaches all four cylinders alike. **Blown
through with the far end stopped, it holds** (*owner*), so the split
seam does not go through. **Replaced with a new one all the same**
(*owner's decision*, 12/10/2026): cleaning would not take out years of
deposit inside, and the hose is worn. *This entry first said it was
kept and cleaned, a new one being too slow to come.*

---

## B. The cylinder 4 knock window

### B1. "Cylinder 4 really knocks" — measured

**Refuted by:** the neutral test (25/9). Standing in neutral with a tenth of
full-throttle air, cylinder 4's 026 voltage still reads 40–70 % above cylinder
1 above ~2700 rpm. Knock needs cylinder pressure (*general*). Also argued
against by 100-octane fuel, five points above the RON 95 SSP 233 specifies.
**Not excluded:** a little real knock at full throttle on top of the noise;
the retard is within VW's 0–15 °CA either way.

### B2. "Cylinders 1 and 4 reading twice 2 and 3 means something wrong in both" — measured

The pair is the crank-symmetric one: pistons 1 and 4 move together, so a noise
once per crank revolution lands in both windows. The ratio is the same fired
and unfired, at every speed. How this engine's sensors hear its crank, not a
fault. Only 4's excess over 1 is open (`open.md` S5).

### B3. "An exhaust leak ticking at cylinder 4's runner is what knock control hears" — measured

A leak needs exhaust pressure, and the excess is there with the throttle shut.
A crank-locked puff stays in one window at every speed, while the excess moves
to cylinder 1 above ~3350 rpm. And tightening the rattling clamp left it
unchanged.

### B4. "The rattling clamp under the driver's seat is the cylinder 4 noise" — measured

Same engine speed, so worth testing. Clamp tightened, neutral 026 holds
repeated (`vcds/vcds-neutral-026-003-clamp.csv` against
`vcds-neutral-026-003.csv`): cylinder 4 still 25–60 % above cylinder 1 at the
same speeds.

### B5. "The camshaft sensor G40" — argued

SSP 233: on a G40 fault the advance is retarded for all cylinders as a
precaution. One cylinder retarding is not that.

### B6. "A dead or open knock sensor" — argued

It would set a fault code and retard all cylinders to be safe. No code, and
three cylinders read zero retard.

### B7. "Injector 4's click, coupled into the block while only it was seated, is what knock control hears" — measured

**Believed:** 27/9–9/10/2026 (`open.md` H5): every knock log was taken
while only cylinder 4's injector was fully home, and a rigidly coupled
injector's click would reach the sensor strongest. **Refuted by** step 2c,
9/10/2026, the first knock log with all four seated
(`vcds-step2c-020-026-003.csv`, `30_step2b_z1.txt`): 020 retarded
**cylinder 4 alone** while driving — 9.5 % of samples, up to 13.5 °CA,
against 2.1 % and 5.2 °CA on 25/9, on a harder drive (to 6,010 rpm) —
with cylinder 1 at five samples above 4000 rpm and 2 and 3 at zero; and
in the neutral holds 026 still read cylinder 4 **19–28 % above cylinder 1**
from 1400 to 3350 rpm (the 25/9 holds 25–57 % by the same cut), handing
over to cylinder 1 above ~3350 rpm as before. Neither moved nor spread.
**Not excluded:** that seating 1–3 took some of S5's excess away, which the
smaller ratio would allow; it did not take it off cylinder 4.

---

## C. Other things that were suspected and are settled

### C1. "The ECU does not cut fuel on a cold overrun, so the cold burble was commanded fuel" — measured

**Refuted by:** `coastscan.py` on `19_postfix_drive_z1`: the first coasts of the
morning, on oil at 21–33 °C, cut the injectors 1.20–1.34 s after the lift
exactly as warm: in `17_drive_property_z1` the four warm cuts shut
1.19–1.30 s after the lift and gave fuel back at 1700–1754 rpm. So the burble was fuel arriving with none commanded — the old
injectors — and it has not been heard since. Gap: coolant below ~60 °C, the
first two minutes of driving, has no coast recorded.

**Un-refuted in part, 4/10/2026** (`open.md` S14): the measurement above
stands — the ECU does cut fuel cold — but **the conclusion drawn from it
does not.** The owner hears the same sound, warm, on the new injectors,
on a downshift without a blip, one to two seconds after the clutch comes
up. The cut comes 0.78–1.39 s after the *pedal*, so that can fall before
it, where the bang is a fuelled charge that did not fire rather than
fuel nobody commanded. "The old injectors, and not heard since" was
wrong on both counts.

### C2. "The rich trim is from new injectors of a different flow class, from fuel in the oil, from a leaking seat, or from rail pressure" — measured / argued

**Answered: it was the MAF.** Swapping it took the trim from −16.4 / −13.3 %
to −3.1 / +4.7 % and air per commanded fuel back to August's value.
Separately: old and new injectors are the same part (`06A 906 031 C`, Bosch
`0 280 155 791`); fuel in the oil would need most of a litre of dilution and
the dipstick smelt of nothing; a seat leak is additive and the error was
multiplicative. **Rail pressure was never measured** — it is simply no longer
needed to explain the trim. It survives for the cold start as H7.

**What is known about the old MAF, and what is not** (*the owner's
question, 11/10/2026*). The over-read rests on **one morning**: the
drive of 24/9 on the new injectors, compared with the new MAF the same
afternoon. **The same MAF had 032 at −5.5 / 0.0 % on 20/8 and −4.7 / +1.6 %
on 10/9** — fine (*this said "in August" for the second, until the
owner's photo dated it*).
So either it began to over-read between August and 24/9, or it already
did and the old injectors were delivering correspondingly less fuel per
millisecond, which hid it (*reasoned*: air per commanded fuel is the MAF's
error times the injectors' flow, and both changed that week). The data
cannot tell those apart, so **"the old MAF always over-read" is not
established**. And **an over-reading MAF is not a rich engine** while the
lambda loop is in control: a trim of −16 % is the ECU taking that fuel
back out, keeping the mixture at λ = 1 (*general*). It could have run
rich only where the loop is not in charge — warm-up before the probe is
hot, and after a battery disconnect until the trims were learned again.

**What the bus says about the old MAF — 11/10/2026** (*the owner asked
for more*; `tools/fuelratio.py`). The ECU's fuel counter (0x480) divided
by the injection byte (0x288 b6) integrated over the strokes, at a warm
standing idle. ~~A reading of how much the ECU takes away from the fuel
its MAF asks for~~ — *refuted the same day by the injector cuts of `31`:
both fields carry the lambda correction, so the ratio is not it.* What
is left is that the two fields part only on that morning, on the old MAF,
and why is not known:

| warm standing idle | MAF | injectors | ratio |
|---|---|---|---|
| August, `09`, `11`, `12` | 2018 | old | 0.30–0.32 |
| 24/9 morning, `19`, the first 35 min | 2018 | new | 0.27–0.29 |
| 24/9, the end of `19` and all of `20`, after the full-throttle pulls | 2018 | new | **0.20–0.23** |
| every capture since, `24`–`31`, hard drives included | new | new | 0.30–0.34 |

VCDS 003 agrees, at the same throttle plate (2.2°): **the old MAF read
3.5 g/s at a hot idle early in `19` and 4.75 g/s at its end**, against
about 3.2–3.3 on the new one. The fuel per intake stroke on the counter
did not move — 11.7 µl in `19`, 11.3 in `20`, 11.4 in `24`. **Same fuel,
same throttle, a third more air on the gauge.**

*Reasoned* (from the VCDS air and the counter, not from the ratio):
**on 24/9 the old MAF over-read, by about a third on the hot idle after
hard driving** — it drifted with heat — while the lambda loop kept the
fuel where it belonged; the counter carries the loop's correction (the
cuts of `31` show it), so the same fuel per stroke is the same mixture. The new one does not drift
(`28` and `30` are hot idles after hard drives). **August reads normal**,
and cannot say more: either the sensor was still fine, or the old
injectors' under-delivery cancelled it; and no August capture has a hot
idle after hard driving, which is where the fault showed. The second
reading has one thing for it: **it explains why the trims appeared the
day after the injectors** without a coincidence — new injectors that
deliver what they are told uncover a MAF the worn ones had been hiding.

**Why it was the MAF and not the injectors** (*the owner's question,
11/10*): the injectors were already in for the morning drive, and **the
same injectors** gave −16 % in the morning and −3 % in the afternoon,
with the MAF the one part changed between. And the injectors did not
calm the idle either — the morning, the first drive on them, is the
roughest warm idle on record (S1).

**What it does not explain is why the dips halved with the new MAF.**
*Read 28/11 in `open.md` H23: the old
meter's idle hunted about 60 % more at the governor's 0.8 Hz with the
same relative swing of the fuel, and the ECU's idle torque byte stood
twice as high — the meter reached the idle through the governor's model;
the first candidate below (the lambda loop's swing) is answered against
by it.*
The fall held: standing warm idle, dips a minute by oil band
(`dipcontext.Capture.dips()`), 13–19 on the old MAF (`19`, `20`) and
6–14 in every capture since (`24`–`31`). **Everything else the bus and
VCDS show of a dip is the same on both sensors** (11/10/2026): the
fuel per stroke; the dip's depth and shape, and the trim before it
(`dipcontext --profile`, `19` against `26`–`31`); the injection byte's
spread within 2 s and its wander within 10 s; VCDS's scatter of the
air; the advance at a warm idle (0.8–1.5° on both). And the dip rate
inside `19` did not follow the size of the correction. So the old MAF
changed **how often** the margin was crossed and nothing visible about
**how**. Two candidates, *reasoned*, neither shown:
- **the lambda loop's swing scaled up.** The correction multiplies the
  fuel the MAF asked for (*general*), so with the base a tenth to a
  third too large, a swing of the same few per cent is that much larger
  in real fuel — a deeper lean swing, which is where the dips sit
  (S1, *What comes before a dip*). It needs the probe on the scope
  (H11 test 2) to see.
- **the load the ECU computes from the MAF** feeds the idle governor's
  torque model and the misfire thresholds — and 014 did count
  differently after the swap (A11).
Neither excludes a third: the swap took the intake hose off and on. **A test, if wanted:** the 2018 unit is kept; refitted
for one session (hot idle, a hard drive, hot idle, VCDS 002 and 033) it
says whether that sensor drifts with heat or the morning had another
cause. *(28/11: the unit is thrown away, the owner; the test cannot be
made — `open.md` H23.)*

**28/11, read again: how a meter can reach the idle at all** (*the
owner's question*: a meter's steady error the loop corrects, so what of
the idle could it make — a flicker, as G62 gave with oil in its plug?).
*Reasoned*: **a steady offset** is learnt away (032) and leaves the
idle as it was; **a drift** — an error that moves within a drive — is
chased by the loop, which always lags it, so the mixture swings about
λ = 1; **a flicker** — a contact that breaks and makes within strokes —
gives each stroke a different fuel, which the loop is far too slow to
follow. Only the last two can touch the idle's smoothness, and only on
all four alike (one meter); none can pick cylinder 3.
**The bus, 0x288 b6** (the injection time, 0.08 ms a bit, about 2.3 %
of the idle's pulse, every 10 ms; every warm standing idle with the A/C
off, oil at 85 °C or more, pedal at rest, of `19`, `20`, `24`, `26`,
`28`, `30`–`32`, `40`, `42`, `44`, `47`, `49`–`55`; each sample against
its own two-second median; *an ad-hoc script, not kept*):
- **The old meter's injection time a good third longer** (b6 51–53
  against 33–39 on every capture since), the base it computed from its
  own high reading.
- **No flicker on either meter**: the sample-to-sample scatter 0.8–0.9
  bit on the old, 0.5–0.9 on the new — **1.4–2.4 % of the pulse on
  both**, the same share; samples two bits or more off their median 7–21
  % on both. **Nothing changed with 8y** (`54` 0.78, `55` 0.76) either.
  What scatter there is goes mostly with engine speed — a dip's slower
  stroke takes more air per stroke, and b6 follows it within 0.1–0.3 s
  (r −0.15 to −0.36), the physics of air per stroke, not the meter.
- **A drift on the old meter, none on the new**: the old read 3.5 g/s
  early in `19` and 4.75 at its end (above); the new one's minute
  medians at a 28-minute warm stop (24–25/11) stay 2.92–3.33, with the
  loads, and the live regulation at every warm stop since stays within
  half a point (`lambda-adaptation.md`, *How it learns*).
- **What the old meter's going changed** (`open.md` S1, *Before and
  after each repair*): the grade 113 → 91, the dips halved, **cylinder 4
  up from −9 to −4 % and the others' weak strokes halved — and the
  common part not at all (3.3 → 3.2 rpm rms), nor 3**. And b6's coupling
  to engine speed was stronger on the old meter (−0.35 against −0.15 to
  −0.25 since).
**Read** (*reasoned*): **the old meter drifted with heat**, so the loop
was chasing a moving base all the way through a hot idle: larger lean
excursions, crossing the margin on the weaker cylinders (4 beside 3)
more often — the dips — without making every stroke uneven. That is
C2's first candidate, the loop's swing, given its cause. **The new
meter shows neither drift nor flicker** at the bus's resolution (a
flicker under about 2 % a stroke, or one the ECU filters within a
stroke, would not show), before 8y and after it, so it is not the
common part's source on this evidence; what is left of it is M2's
steady offset (`lambda-adaptation.md` O9), which reaches 032, not the
idle.
**And not one cylinder's fuel** (28/11, *the owner's question* — could
something about the meter or its plug, such as a spark's interference
on the signal wire in one cylinder's window, give one cylinder a
different fuel?): b6 sampled at every stroke of every named warm idle
run (`cylscan.py`'s naming; `19`, `24`, `44`, `49`, `53`–`55`, 1,569 to
16,601 strokes a cylinder) and at 0, 10, 20 and 30 ms after it, averaged
by cylinder: **every cylinder within 0.08 bit of the four's mean, most
within 0.03 — under 0.2 % of the pulse**, on the old meter and the new,
before 8y and after. The ECU computes the same injection for each
cylinder to that resolution, so a meter-side cause cannot give 3 its
deficit — **if b6 is each injection's own time**, which is not known
(it could be a mean the ECU sends; *an ad-hoc script, not kept*).
**What else of the plug is not known**: its contact 1 read 4.6 V with
the ignition on (15/11), not in VW's figures as this repository has
them; and contact 3, the meter's earth to the ECU (pin 12), carries the
meter's heater current as well as its signal's reference, so a contact
resistance there would offset the signal by the heater current times
that resistance, more with more air (*reasoned*, not this meter's
data) — a steady form, M2's; 8ae renews it. **1/12** (8ah, `open.md`
H23): the plug pulled with the engine running stored P0112 (G42) beside
P0102 (G70), so the intake air temperature sender is in the meter and
on this plug — contact 1's 4.6 V is most likely G42's line held up by
the ECU (*reasoned* from the code). And **b6 follows the meter's
signal within one 10-ms frame** (it rose from 33 to 53 in one frame as
the plug went back), so b6 is no slow mean: a flicker on the meter's
side would have reached it within a frame, which narrows the "if" on
b6 above to whether each injection gets its own value.

### C3. "The bad cold start is the pump's check valve, or still there" — answered: it was the old injectors

| | stand | injectors | crank to first firing | after first firing |
|---|---|---|---|---|
| `18_coldstart_z1`, 11/9 | ~10 h | old | 1.24 s | 451 → **311** rpm, nearly died |
| `19_postfix_drive_z1`, 24/9 | ~19 h, 10 °C | new | 0.83 s | 450 → **331** rpm, caught |
| 25/9 morning, display | ~12 h | new | 0.77 s | clean |
| **26/9 morning, display** | **~10 h, cold fog, `StartClt` 14 °C** | new | **0.93 s** | **`StartDip` 74 rpm**, clean |
| **3/10, `25_sessionA_cold_z1`** — after the injector refit and the new throttle | **27 h**, coolant 17 °C (`StartClt`) | new | **0.77 s** | **`StartDip` 15 rpm**, clean |

*`18`, `19` and 3/10 are measured through `idledips.health_summary()`; the
display rows are owner-reported.* **3/10 is the closest like-for-like with
`18` there is**: nearly the same coolant (raw 88 against 86) and a stand
almost three times as long, and it fell 15 rpm where `18` fell 141. The near-stall has not come back on the new
injectors in any cold start, and the 26/9 start matches `18`'s ~10 h stand
at a similar temperature. **So the rail bleed-down was the old injectors'
seats, and the pump's check valve is not needed as an explanation** — it was
never measured, so "not needed" is the strength of this, not "refuted". A
residual fall of 74 rpm on a cold engine has no healthy reference to be
judged against; `StartDip` over many mornings is the instrument
(`docs/firmware/frames.md`, 0x604).

### C4. "The historical full-load misfire and warning lamp" — answered

The lamp used to come on after minutes above ~4500 rpm on the motorway. On
25/9, ~100 km with five minutes held at 4500 and bursts to 5000 on all the new
parts: no lamp, no hesitation. *Owner-reported.* Cleared on the new parts.
**15/10/2026, harder still**: about 10 minutes held at ~5000 rpm in 6th at
full throttle on the motorway, pulls to the 6500 rpm limiter in 2nd, no
lamp (*owner*). **The lamp was on the remap**, after 6/2018 (*owner*,
18/10/2026), so the remap had not switched off misfire detection under
load (C33, route 6).

### C5. "The oxygen sensors failed again" / "the new converter is failing" — measured

034, 036, 037 and 046 all OK on 24/9; readiness all complete. The rear
probe is an independent witness against a front probe lying rich. The jingle
on the overrun was the clamp (B4); the knock test on the cold converter can is
still worth a tap next time the car is up, but nothing points at it.

**The front probe at a standing idle, 4/10/2026** (033's voltage in
`vcds-sessionB-014-055-033.csv`, 685 samples below 900 rpm, one every
0.9 s): it **swings the full narrowband range**, 0.075–0.725 V between
the 5th and 95th percentile, **53 % of samples lean and 47 % rich** — a
probe switching evenly about its set point, not a lazy one stuck in the
middle or on one side. 41 crossings of 0.45 V a minute is at the
sampling's own limit, so it switches at least that fast. **The 83 rises
of 014 fall on both sides**: the voltage just before them was lean
(< 0.45 V) for 42 and rich for 41, and the live correction ran −7 to
+7 % — so the misfires do not wait for a lean swing. *Sharpened 11/10/2026*
(`open.md` S1, *What comes before a dip, and what a dip is*): timed against the
dips on the bus instead of 014's rises, the correction just before a dip
is about 0.8 % lower than in quiet idle — a slight lean-going side,
on two sessions. *Read again 29/11* (`open.md` S1, *Around a weak
stroke, by cylinder*): over 553 of cylinder 3's weak strokes in 22
captures, 0.37 points (±0.09) lower in the 0.3 s round the stroke and
nothing in the seconds before. Still nothing against the probes themselves. *What this does not
show:* a shift of the switching point itself, which an even swing hides;
that is what the rear probe (0.665–0.725 V at a hot idle, H2) and 032
near zero on a new MAF and new injectors guard against. Both probes date
from 10/2017, about 27,600 km (`vehicle-history.md`) — nine years of a
misfiring idle behind them, few kilometres.

**The rear probe is a witness only against the front one alone.** Both
shifted the same way would pass every test above; that case is open as
`open.md` H11 (10/10/2026), bounded there by the trims rather than by the
probes.

### C6. "A thermostat stuck open, or a coolant sensor reading low, drives a warm-up enrichment" — measured

The coolant on 0x288 — the ECU's own figure — warms up to 99–100.5 °C like a
healthy engine. The oil channel feeds only the cluster and is not an ECU input.

### C7. "The throttle or pedal is being limited" — measured

The throttle reaches its mechanical stop, 85.1–85.5°, under load and with the
engine stopped.

### C8. "The MAF is badly under-reading" — measured

Volumetric efficiency at full throttle comes out at a normal 84–93 %. (It
turned out to be over-reading at idle, which is C2.)

### C9. "The cracked hose to the injector air shrouds" — argued

The shroud air is taken downstream of the MAF and is metered (SSP 233); the
hose runs near intake-pipe pressure; the cracks are in the surface rubber only.

**Seen again at the job, 1/10/2026** (*owner, photographed*): the shroud
rail out of the car, its four rubber sleeves printed `06A 133 264`, **deeply
crazed and cracked** on cylinders 2, 3 and 4 alike, cylinder 1's in the
best state (*owner*), worst where they bend over the nipples — further
gone than "surface only", though whether any crack goes through was not
established. The argument above still stands: the supply is taken from the
intake hose ahead of the throttle, so the rail sits near that
pressure and a crack in it admits little that is not already metered
(*reasoned*). **The owner replaces the sleeves rather than refit them**
(*owner's decision*) — cheap, and it ends the question. The genuine
sleeve was not in stock anywhere in Prague on the day; **the old sleeves
measure 15 mm outside, 8 mm inside, 47 mm long** (*owner-measured,
1/10/2026*), so a length of 8 mm bore vacuum hose cut to four 47 mm
pieces is the stand-in if the original does not come; the nipples on the
injectors and on the rail are 8 mm at their narrowest, with a barb that
holds the sleeve (*owner-measured*). **Fitted 1/10/2026**: 8 mm bore
vacuum hose cut to four 47 mm pieces, onto the injectors first and then
the rail into them, oiled; soft against the old ones' hardness, and they
hold firmly over the barbs (*owner*) — *a decision, not
VW's part*. *What would revive
this entry:* a sleeve split through on the injector side, where the nipple
opens to the port.

**Seen again 12/10/2026, the supply hose** (*owner, photographed*:
`photos/shroud-supply-hose-2026-10-12-*.jpg`): the thin hose from its
own port on the intake hose just behind the MAF to the rigid shroud
pipe (*owner*, 12/10/2026; *this read "from the breather's connector
behind the MAF"* — it does not join that connector), the one
the sleeves hang off, original (moulded date 1999). Clean inside, **its
surface crazed with fine crossing cracks**, one of them darker and more
open. Blown into with the far end stopped, **a little air may have gone
out somewhere** — the owner cannot say it was not imagined, and if it
was real it was very little. Whether any crack goes through was not
settled; the owner reads the damage as surface, the rubber porous with
age. **The argument above stands**: the hose sits at intake-pipe
pressure ahead of the throttle, on air the MAF has already metered.
Replaced (*owner's decision*) — no VW number readable on it, the white
print is smeared, so a hose of the same bore: **8 mm inside**
(*owner-measured*), the same 8 mm hose the sleeves were cut from.

### C10. "Group 014 is a lifetime total" — measured

It is a current count, specified 0 to 5: **the misfires counted in the
current window of 200 crank revolutions, 12 each at idle**, reset at the
window's end, about 15 s at idle (5/11, `vcds.md`; this said "holds about
three seconds" until then). The label `(celkovy)` is wrong.

### C11. "The engine is down on power" / "the torque display under-reads" — answered

The torque scale was measured off the full-throttle plateau and the firmware
now ships it (`docs/firmware/can-decoding.md` question 8). The low peak on the display was
the old scale, not the engine.

### C12. "A warm idle that feels calmer is evidence" — method

A warm idle counted zero dips before any repair, so an impression formed there
has nothing to be calmer than. Compare only at matched oil temperature, with a
number.

### C13. "A cracked head, or a head gasket leaking, behind the oil leak, the smoke and the idle" — argued

**Believed:** never strongly; asked about on 26/9 as the one cause that could
sit behind S10, S11 and the idle together (it was H10 in `open.md`).
**Refuted by**, each on its own weak, together decisive:
- **the coolant level has held for weeks** (*and still, 4/11/2026, the
  owner*: no fall seen; a weep into cylinder 3 too small to show is
  `open.md` H20 since 4/11, at his request; a combustion-gas test of the
  coolant was never made), and **no milky emulsion** has
  ever been seen. (*Removed 30/9/2026, the owner's correction:* this also
  read "the underside of the oil filler cap is clean (*owner-observed,
  27/9/2026*)" — the cap was most likely not looked at that day, so it was
  never an observation.);
  *Added 23/10/2026, the owner:* **at the oil change of 6/2026**, after
  about three years and nearly a year standing outdoors, **the cap's
  underside was slightly brown with condensed water**, which he reads as
  condensation and not coolant. So "never seen" stands for coolant
  emulsion only; condensation under the cap of an engine that stood
  outdoors is the ordinary case (*general*), and the job of 1/10 found
  none;
- compression 12 bar and even on all four (A4); the coolant warms to
  99–100.5 °C and holds it; the cold start is clean (C3), where coolant in a
  cylinder shows worst (*general*);
- the dipstick sat at atmospheric with the engine running (`open.md` H9
  test 3, cold) — combustion gas into the crankcase would push there;
- and nothing is left for it to explain: S10 is the valve cover gasket,
  found and photographed on 26/9, and S11's smoke is most likely that oil
  on the manifold.

**Strengthened at the job, 1/10/2026** (*owner, photographed*): with
the valve cover off, **no emulsion anywhere** — not under the cover, not
on the cam or the caps; the dipstick and the filler cap's underside
clean of it the same day. The cover's underside carries only a thin
golden-brown film, the ordinary varnish of hot oil (*general*).

**Not done:** a combustion-gas (CO₂) test of the coolant and a warm
leak-down. **What would revive it:** coolant going down, emulsion under the
cap or the valve cover, bubbles in the expansion tank, or a garage smoke test
that places S11's leak at the head-to-block joint.

### C14. "The breather sits on no seal, and neither does the filler cap" — measured

**Believed:** preliminarily, 30/9/2026, from a quick look before anything
came off (`open.md` S10, H9), as a concrete door for unmetered air and for
the oil on the breather's lower body.
**Refuted by** the job itself, 1/10/2026 (*owner, photographed*): a flat
ring (VW item 5) under the breather, notched on its inner edge, and the
cap's seal built into the cap's body. *Corrected 2/10/2026 by the owner's
photograph: the cap's seal is a separate plain ring seated in the cap,
not part of its body — it was there either way.* **What would revive it:** nothing —
the parts were in hand. The door H9 now points at is the breather's body.
*2/10/2026: not the patch on it, which is original — C15.*

### C15. "The patch on the old breather's body is a past repair" — measured

**Believed:** 1/10/2026, from the old breather out of the car (`open.md`
H9 test 4): a black patch where the body meets the hose spigot, askew and
lifting at the edge, read by the owner as not original and so as the
cover over an earlier breach — the concrete door for unmetered air.
**Refuted by** the new part, 2/10/2026 (*owner*): **the new `32452`
carries the same patch, looking exactly the same**, so it is how the part
is made. **What would revive it:** nothing about the patch as such; a
patch on the old part that came away from the body, or a crack found
under it, would be a fault of that patch rather than a repair.

### C16. "The throttle's routine at every ignition-on is a fault of the old part" — measured

**Believed:** 28/9/2026, as symptom S13 (`open.md`): VW's manual gives
the adaptation at most 10 s and repeats it only after an interrupted one,
so a 20–30 s routine at every ignition-on looked like an adaptation that
never completes, or a worn unit.
**Refuted by** the new throttle, Pierburg `7.03703.13.0`, 2/10/2026
(*owner-timed*): after its own 098 ended *ADP OK*, it ran **the same 20 s
routine** at the next ignition-on, as the old part did before and after
its completed 098 on 29/9. It is how these parts behave. **What would
revive it:** a throttle of this family that stays silent at ignition-on,
or a routine that lengthens.

### C17. "Elring `325.070` is the valve cover gasket for this engine" — measured

**Believed:** 27/9/2026, when the parts were ordered: the shop's catalogue
matched it to the car, a Golf IV 2.0 / 85 kW, and it went on 2/10.
**Refuted by** the part itself, 3/10/2026 (*owner, photographed*): at the
half-moon it has an open arch where this head needs a solid half-moon, so
it leaked a stream of oil at cylinder 4's end on the first warm run, and
it lacks the metal sleeves the old gasket has. Catalogues list it for
AZJ, BER, AZG and AEG, not AQY (D5). **The general
lesson:** a match by vehicle is not a match by engine code. **What would
revive it:** nothing about this head; it is a different part.

### C18. "The open cover joint cost 18–30 % of torque under load" — measured

**Believed:** 4/10/2026, from session A (`open.md` S10, *Under load it did
bear*): at b5 80 and above, 0x280 b7 on 3/10 read 18–30 % below `19` and
`24` at the same engine speed and b5, and the 1 cm hole into the crankcase
was taken to be air the MAF did not see.
**Refuted by** the run after step 1b, 4/10/2026 (`27`/`28`, the same bins,
driving, oil above 77 °C, at least 30 frames each), **with the joint
sealed and dry**: b7 reads where 3/10 read, not where `24` did — 94 against
92 at 1500 rpm and b5 80–89, 96 against 96 at 2000 and 90–99, 82 against
94 at 2500 and 90–99. **What the comparison missed:** the throttle body
was replaced between `24` and `26`, and **b5 is its own sensor** — at
idle it reads **35 on the new part and 38 on the old** in every log either
side of the swap. So equal b5 is not equal opening across the swap, and
the deficit belongs to the new part's scale, not to the hole. At full
throttle, where b5 saturates and the scale cannot matter, b7 is 175–183
against `24`'s 177–185. **The general lesson:** a byte read off a part
compares only while the part stays the same. **What would revive it:** a
part-throttle deficit between logs taken on the same throttle body.


### C19. "Why 014 is quiet on some idles and counts on others" (`open.md` H10) — answered at the owner's decision, 9/10/2026

**The question:** raised 4/10/2026 from sessions A and B. 014 read zero
at idle after some starts and counted after others, at the same oil
temperature.
**The answer, accepted:** **it follows 055's learned idle air value**
(field 3). While the value sits above about −0.93 g/s — freshly after a
battery disconnect and 098 — 014 reads zero; from about −0.95 on it
counts, warm or cold. In every session but one: 4/10 A at 0 to −0.92 and
zero counts, then counting from −0.95 after the hard drive; 4/10 B at
−1.17 and counting on a part-warm idle; 9/10 (step 2b, the first session
on kept adaptations) at −1.07 to −1.33 and **counting on the cold idle
straight after the start** and at every stop. No session on fresh
adaptations has ever counted on a cold idle; none on settled ones has
been quiet.
**How strong:** a correlation in time, not tested. **Closed by the
owner** (9/10/2026, "more or less confirmed" by the count straight after
the start), without the battery-off test that would have shown it
directly (refused 6/10/2026: it says how the ECU comes to count, not
where the air comes from). What stood against it is kept: 3/10 counted
at −0.28 with the 1 cm hole open in the cover (S10, a cause of its
own); every quantity that grows with running time grows with the
learned value; the mechanism — the live regulator answering from a
narrower base, or the plate resting where this throttle's air is least
even — is reasoned and not shown.
**What it does not answer:** the fault. **Why the ECU learns air away**
stays open, with the candidates that could cause it — H3 (air the MAF
did not see) and H8 (a new throttle passing more at rest than the ECU's
model) — and most of the −1.1 g/s is not a leak at all: that much
unmetered air would make the idle about a third lean, against a trim
near −3 % (*reasoned*, 6/10/2026; VW: a run-in engine sits negative
anyway).
**The rule it leaves:** **a quiet 014 after a battery disconnect is not
evidence of a repair** until 055's learned value has walked past about
−0.93 again. Compare 014 only on settled adaptations. *Superseded 2/11
(below): the threshold is refuted; a reset does not reliably quiet it.*
**What would revive it:** a session with the learned value above about
−0.93 and 014 counting all the same (other than with a cause of its own,
as on 3/10), or one with it well past −0.93 and 014 at zero on an
unrepaired engine.
**A second explanation fits the same data — added 9/10/2026, after the
close** (`vcds.md`, *What VW says about the same detection*). The ECU
also learns the crank wheel's tooth errors, on the overrun, for misfire
detection itself. If a disconnect clears that too (not known for this
ECU), 014 would stay quiet after a disconnect until enough fuel-cut
overrun has been driven — and every session above fits that as well:
4/10 A had 13 cuts, mostly at 2,000–3,000 rpm, and counted only after
the hard drive added cuts from 3,500–5,300 rpm; **3/10 counted at its
first warm stop after 17 cuts**, which explains H10's one exception
without the hole. The captures cannot tell the two adaptations apart.
**5/11, the mechanism in print**: Bosch and Audi's patents on this
detection (US 5,696,316: the threshold "must be increased relatively
sharply" until the tooth tolerances are adapted, per speed range; US
5,955,663: a "comparatively large" threshold until the first stage,
learnt on the overrun, is done), and on `42` — the map written, every
adaptation reset — the bus predicts 55–80 counting windows where 014
showed none (`open.md` S3, *What it counts*). Whether a battery
disconnect resets the tooth adaptation on this ECU is still not known.
**The rule above holds either way** — a quiet 014 after a disconnect
is no evidence — but *which* adaptation turns the counting on is open,
and "it follows 055's learned value" is the less certain half of this
entry.
**26/10/2026 — evidence for the 055 half** (`idle-log.md`, 26/10;
`test/fixtures/vcds/vcds-step6a-055-relearn-014-055-001.csv`). After a
disconnect of about a minute, **032 was at 0.0 / 0.0 but 055's learnt
value still −2.78 g/s**, and **014 counted within the first 30 s of the
warm idle** and at every value down to −0.97. So **zeroed lambda
adaptations do not quiet 014** — "fresh adaptations" in the rule above
means 055's, not 032's. It does not test the tooth-error reading: a
disconnect that left 055 alone may have left that adaptation alone too.
The threshold itself — quiet above about −0.93 — is still untested from
the other side; the log ended at −0.97.
**27/10/2026 — the 055 half loses its mechanism** (re-read of
`vcds-sessionA2-003-014-055.csv` against the settled logs). In 4/10 A's
warm idles, with field 3 walking from −0.3 to −0.92 and **no count at
all**, VCDS 003 read **3.1–3.3 g/s of air, the plate at 2.6–2.8° and
2–4° of advance** — what the settled sessions read while counting
(`step2b-a3`, `step2c-home`, `step5`), with field 2 + field 3 at −0.9
to −1.2 in both (`open.md` H8). Same air, same plate, same ignition:
the engine was not being run differently while 014 was quiet. Nor was
it smoother: `IdleHealth` 72–74 on `28` (`open.md` S1's table) against
63–89 on the settled sessions around it. **So the quiet after a reset
reads as the detector's own state, which is the tooth-error half**, and
it ended in 4/10 A's hot stop after the hard drive's overrun cuts.
Still a correlation; **what separates them**: after a real reset, warm
up and settle 055 at idle with no overrun cut above about 2500 rpm
(clutch down on every lift), then 014 at a warm idle — quiet with 055
settled says the tooth errors; then a few cuts from 4000+, and counting
again confirms it.
**2/11/2026 — the 055 half refuted, and the quiet day an exception**
(*the owner's question*: a week ago, on zeroed adaptations, 014 counted
as before). Re-read of 27/10's drive home after hours off
(`vcds-step6l-2-014-055-003.csv`, `vcds-step6l-settle-014-055-003.csv`),
which the 27/10 entry above had not used: **field 3 at 0.00 to −0.28 the
whole 44-minute drive, and 014 counting all the same** — on the road from
the sixth minute, and **21 times in 11 minutes of idle**, about 120 an
idle hour; then **7 more on the settling stops at −0.56 to −0.99**. The
settled sessions count about 90 to 1,400 an idle hour, most 100–400
(every 014 log in `test/fixtures/vcds/`). So the condition under *What
would revive it* is met: **055 above −0.93 does not quiet 014.** Of the
three sessions on fresh idle air, **3/10 counted** (the hole, S10),
**27/10 counted**, and **only 4/10 A was quiet** — the owner's reading,
accepted: an exception, whether the tooth-error adaptation or something
not known; 27/10 cannot test the tooth errors (no capture, so its
overrun cuts before the sixth minute are not known). **The rule, now**:
a reset neither quiets 014 nor makes a counting one worse — 014 on fresh
adaptations compares with settled drives (*reasoned*, from these
sessions). *Its first half superseded 5/12 (below): a reset can quiet
it.*
**4/10 A looked at again** (*the owner's question*, 2/11; captures `27`,
`28`, VCDS `sessionA2`, `sessionA2-hot`). **The detection was on**:
VCDS read *aktivováno* on 1,069 of 1,084 idle samples of the quiet part,
as on every counting session. **The engine was not cleaner**: at the
quiet A3 stop (oil 96–98 °C) dips of 35 rpm and more — about a whole
stroke lost (`open.md` S1, *What one dip is worth*) — came 0.4 a minute,
25 and more 2.4; after the hard drive, counting, 1.7 and 4.7; but **on
12/10 (`32`) and 21/10 (`40`) 014 counted with fewer deep dips than
4/10 A had while quiet** — 0.06 and 0.00 a minute of 35 and more, 0.9 and
1.2 of 25 and more (`idledips.py --thresholds 15,25,35` over each hot
idle). So the quiet was the detector, not the engine. **Nor do the
overrun cuts separate it**: 3/10 counted at its first warm stop after 17
cuts, all shut at 2,000–2,900 rpm (`coastscan.py` on `25`), much like 4/10
A's 13 at 2,000–3,000 that left it quiet; only the hard drive's cuts from
3,500–5,300 rpm came before 4/10 A counted. What switched it on is not
known; it stays the one exception.
**5/12/2026 — a second quiet session after a disconnect** ("plan C",
`open.md` S3; `vcds-stepplanC-*-014-001-003*.csv`): the battery out
4/12 (032 and 055 reset, 098 run), then **014 at zero through 28
minutes of warm idle, full pulls in 2nd to the limiter with engine
braking, and two restarts**, *aktivováno* throughout, while the
display's estimate read 8–13 misfires a minute live and 5.9–9.7 over
its drives — as on the drives before 4/12, so again the detector, not
the engine. 055 −1.18 at the end, past −0.93, which the refuted
threshold would have counted. **Against the overrun's tooth-error
adaptation as the switch**: the cuts from the limiter that preceded 4/10
A's counting did not switch this one on within 15 minutes (the cuts not
seen: no capture; at 96–99 °C coolant and from the limiter, *reasoned*).
"It often does not count after a battery disconnect" (*the owner*).
**So the rule of 2/11 holds only in its second half**: a reset does
not make a counting 014 worse, **but it can quiet it** — 4/10 A, 17/11
(`54`, zero until a restart after the pulls) and 5/12 — so **a quiet
014 on fresh adaptations is again no evidence of a repair**, as `open.md`
S3's closing rule asks for settled adaptations anyway. 4/10 A is no
longer the one exception; what turns the count on stays not known.
**10/12/2026 — a third, and counting off idle** (`step2`, `66`, with a
capture; `vcds-step2-drive-014-003-004-2.csv`; `open.md` S3): the ECU
unplugged for Step 2 (032 and 055 from zero), then **014 at zero
through 34 minutes of warm idle in three runs**, *aktivováno*
throughout but for the seconds after a restart, while 3 sat at −8 to
−23 % and the bus's estimate read 5.1 a minute — again the detector.
**A restart after twenty pulls did not switch it on** (17/11's did).
**But off idle it counted** — six times at 2,080–3,320 rpm, among them
84 in five seconds of steady cruising at 2,080 rpm — after **seventy
overrun cuts, every one at 1,500 rpm and over** (`coastscan.py`). That
is the per-speed-range form of the patents (US 5,696,316: the
threshold "must be increased relatively sharply" until the tooth
tolerances are adapted, per speed range): detection back where the
cuts were, not at the idle's 800 rpm, where no cut ever happens
(*reasoned*; it fits, and fits 5/12's limiter cuts not switching the
idle on). Which range the idle reads with, and whether unplugging the
ECU clears the tooth adaptation, stay not known. After 4/12's reset
014 counted again by `63` (8/12, nothing logged between).

### C20. "The fuel pressure regulator does not answer its vacuum reference, or leaks through its diaphragm" (`open.md` H7) — measured

**Believed:** 25/10/2026, from 032's shape (low at idle, normal at part
load) and VW's "fuel pressure too high", with the regulator's vacuum hose
found cracked at its intake end.
**Refuted by** `plan.md` 6e, 25/10/2026 night, on a cold start with the
lambda regulation active (`idle-log.md`;
`test/fixtures/vcds/vcds-step6e-cold-2-001-032-033.csv`): the hose off
at the intake end, the tube closed, twice for about 40 s — **the
regulation stepped to −8.6 and −10.2 % within seconds and back to +3 to
+8.6 % when it went on**, the roughly 8 % step a regulator owes its
reference; **no fuel at the hose's free end** either time (*owner*),
nor on the warm idle earlier that day.
**What it does not refute:** the regulator's base pressure, the pump's
non-return valve and the injectors — the rest of H7, which only a rail
gauge reads.
**What would revive it:** fuel or its smell at that hose, or a repeat with
no step in the regulation.

### C21. "Fuel in the oil, boiled off through the crankcase ventilation, is the rich idle trim" (`open.md` H17) — measured

**Believed:** 25/10/2026, from VW's evaluation of block 032 for this
engine (`vcds.md`): a low idle learnt value with part load normal names
oil dilution first, and it goes away after a motorway drive or an oil
change — this car's 032, on oil about three years old.
**Refuted by** the oil change of 26/10 (two EPR flushes, fresh oil,
`idle-log.md`): **032's idle cell relearnt from zero to −8.6 % the next
evening, and read −8.6 / +5.5 % at about 200 km on the new oil**
(29/10), where it stood before the change (−8.6 / +7.8 % on 26/10);
the oil level has not risen on the dipstick either (`plan.md` 6i).
Moved here at the owner's decision, 29/10.
**What it does not refute:** a little fuel in the oil that moves no trim,
or a source that refills the oil within a day — the dipstick would show
the second. **28/11** (`lambda-adaptation.md` M1): *the dipstick would
show the second* holds only for large amounts; the daily form — the
light ends each cold start puts into fresh oil, boiled off by each hot
drive, a few tens of grams — comes back within a day and does not show
on the stick, so this entry does not reach it; it is ranked there.
**What would revive it:** the level rising on the new oil (`plan.md`
6i), or the idle cell moving towards zero after a later change.

### C22. "The remap's MAF scaling against the new MAF splits the trim and roughens the idle" (`open.md` H19) — measured

**Believed:** 28/10/2026, at the owner's request: 032's idle cell
negative and part-load cell positive since the genuine MAF of 24/9 read
as a MAF curve the remap was scaled for in 2018, with the 2018 sensor in
the car; ranked second for the idle from 28/10.
**Refuted by** the tuner's two whole flashes, original and remap,
compared byte for byte on 3/11: **the remap changed five tables, all at
high speed and the highest load, and no other byte** (C33, the remap's tables) —
no MAF curve; and by the drive on the original map (`42`): **032's idle
cell back at −6.3 % after one drive**, the full-load air the same on
both maps. Moved here at the owner's decision, 3/11.
**What it does not refute:** the MAF itself reading off its own true
curve, on any map — which is not this hypothesis but a sensor fault, and
the halved dips of 24/9 (C2) stand as measured.
**What would revive it:** nothing on the map side; the files settle it.

### C23. "The remap of 6/2018 roughens the idle or narrows its margin" (`open.md` H14, its idle half) — measured

**Believed:** 16/10/2026, at the owner's request, with his recollection
of a warning from the tuner; ranked first for the idle from 24/10, when
the dips spread over all four.
**Refuted by** the same files (C22): **the idle region of every changed
table untouched**, and the idle speed, the idle advance, the misfire
detection, the limiter and the overrun cut not touched at all — the
tuner's "the map should not affect the idle" (*owner*, 3/11) is what the
bytes say. The drive on the original map agrees on every channel the
map could move (C33, the table). **014 at zero on that drive
is therefore not the map's** (S3): the fresh adaptations or the day.
Moved here at the owner's decision, 3/11; **H14 stays in `open.md` for
full load** (S4, S19's part-load cell), which the remap did change — closed there 2/12, C33.
**What it does not refute:** an effect at idle through the adaptations
learnt on the remap — which the reset of 3/11 cleared anyway.
**What would revive it:** a read of the ECU showing it does not hold
the original after all.

---

### C24. "The NGK leads' plug ends grip loosely, on 3 and 4 above all, and make the idle" (`open.md` H15) — measured

**Refuted 4/11/2026, at the owner's decision.** **The VW leads went on
21/10** (`vehicle-history.md`), so no NGK plug end has been on the car
since; on them the dips spread at first (`40`, `41`, all four alike) and
then **went back onto one cylinder** (`42` 45 % on one slot; `43` named,
**cylinder 3, 43 %**). What the hypothesis names is gone and the symptom
stayed. Its own test said a returning *pair* would refute it; what came
back is one cylinder, on parts it does not describe. **Left over** and
kept elsewhere: plug 3 itself (its gap, `refuted.md` A2, reopened for
plug 3 alone, 3/11) and the high-voltage side in the dark (`plan.md`
item 7, H4). The VW plugs are the same NGK `BKUR6ET-10`; only the leads
and their ends changed.
**Re-read 12/11 with `tools/cylscan.py`** (`open.md` S1, *Every stroke
named*): the dip shares above ("spread at first", "45 % on one slot")
came from a count that slipped and are withdrawn, **but the refutation
holds, on firmer ground**: cylinder 3 gave the same deficit on the NGK
leads and on the VW ones (`31` −15 %, `40` −14 %), so the leads were
never 3's cause. What the NGK ends may have cost is **4's**: its weak
strokes fell from 38 per 1000 on `19` (24/9) to 5–16 on `24`–`31` and
2–7 from 12/10, when lead 4 was re-seated — gone with the leads, so
nothing of it is left to test.
**The VW leads' plug ends after 26 days** (*owner*, 16/11, the leads off
for `plan.md` 8z; one photographed): **all four equally clean inside,
none black** — where the NGK ends of 3 and 4 came off with black ends.
What blackened those two ends has not come back on the VW leads.

**As it stood in `open.md` when it was refuted** (heading: *H15. The aftermarket leads (and plugs) — NGK plug ends that grip loosely, on 3 and 4 above all*):

*Added 17/10 at the owner's request; retitled 20/10* (it read *a set that fits
all four slightly wrong*). **The claim**: not one bad lead but **the NGK
design's fit on these plugs** — every set on the car since at least 12/2022
has been NGK (the invoice; `vehicle-history.md`), and the owner believes all
of them since 2018 were. A genuine VW set has never been on the car in his
time.

| S1 | S2 | S3 | S4 | S5 | S11 | S14 | S19 | S20 |
|---|---|---|---|---|---|---|---|---|
| ~ | ~ | ~ | ~ | ~ | — | ~ | ✘ | — |

**What it rests on:**

- **The plug ends of 3 and 4 came off far more easily** (*owner*, 19–20/10):
  by grip **2 > 1 > 3 ≈ 4**, 2 the tightest this time and on 10/10, 3 and 4
  almost without force. Oil was on all four threads, so oil does not explain
  it. The NGK ends click like rubber, with only a faint metallic click
  (*owner*). Lead 4 felt the least firm on 10/10, 12/10 and 15/10; re-seated
  on 12/10 it held better, "though not as a lead should", and was loose again
  by 19/10 (*owner*).
- **The old plug 4's terminal burnt black and pitted** (1/10), and the old
  lead 4's insert scored, its terminal set back (10/10) — what arcing at a
  loose end leaves.
- **The deposits on 3 and 4 need a cause of their own** (H13): the coil cannot
  pick them (outputs 1+4, 2+3), nor the crankcase gas (common intake); the
  plug ends are the only evidence of one.
- **Forum and search** (leads, not sources): one AQY owner cured by going back
  to "thick VW originals" (forum.vwgolf.pl t=522030); `06A 905 409 L`, the set
  ordered, a later revision of the factory `F`, thicker, with extra silicone
  by the intake (a vwvortex AEG write-up, not confirmed in a catalogue); a
  Beetle 2.0's Bosch plug end that arced and burnt out (newbeetle.org).

**Why it can still be wrong** (*general* and this car's):

- **The idle-versus-load argument holds only against a voltage fault.** At
  idle the manifold sits at about 0.35–0.4 bar absolute (the gauge's 18–19
  inHg), so the gap needs few kV but the thin, cool, diluted charge is hard to
  light: what it needs is spark **energy and duration**. Under load the gap
  needs tens of kV and the dense charge lights from almost any spark. So **a
  voltage fault** (cracked insulation, a damp boot) shows under load and in
  the damp; **an energy fault** (a loose contact, high resistance) at idle
  and cold. A loose end is the second kind.
- **The pattern outlived three NGK sets** — which H15 survives only as the
  design's fit, not a bad lead. Why the design would fail on 3 and 4 and not
  on 1 and 2 is not known.
- **The plug soot does not follow the pair**: 1 and 4 sooted, 2 lighter, 3 the
  cleanest (*owner's reading*, 20/10).
- **A once-per-cycle sound on the NGK set, none on the VW one** (*reasoned*,
  24/10, from two phone recordings): the gauge clip of 14/10 carries a
  strong component once every 720° (7.7 % of the level, steady across its
  two halves) besides an eight-per-cycle one; the recording of 24/10, on the
  VW leads, has neither — only one click per firing, all four alike. An
  arcing plug end clicks once per cycle (S18's reading). **Not a
  comparison**: other place, 924 against 810 rpm, a clip of 10 s.

**The idle against every time the leads were handled** (the like-with-like
table in S1): the calmest settled idles, **12/10 and 15/10, came in the days
after the new set and lead 4's re-seat**, and it worsened from there — the
shape of a fresh grip working loose, and also of the cleaner and the
episodes, on the same days. A hint, not a test.

**The relief after each plug change, and how long it lasts.** *The owner's
reading*: new plugs help while good, and the poor combustion spoils them (the
12/2022 set came out eroded at ~1,500 km). *The second* (*reasoned*): every
plug change re-seats the leads, and a fresh end grips, then works loose.
**They are told apart by how long a relief lasts.**

**Test:** **the VW set `06A 905 409 L` with VW plugs `101 000 033 AA`**,
21/10, **the only change on the car** (`plan.md` 6b): at the refit, for each
cylinder the force each end takes and whether it clicks metal or rubber; the
first drive captured from the laptop, with the two states at its warm idle;
then more drives. Read against 19/10 (loads off ~100, on ~50) and 12–15/10
(~60):

- **calmer, the dips off 3 and 4 (towards a quarter each), 014 counting less,
  lasting weeks** → it was here; the ends are checked by hand after a few
  drives;
- **calmer for a few days, then back**, as after 10/10 → the relief was the
  seating, not the design: H3 next;
- **the same** → H15 refuted, and H4's spark side with it.

**Fitted 21/10/2026** (*owner*). **The VW plug is the same NGK
`BKUR6ET-10` as the set of 10/10** — its box says so — so the plugs are
only new, not different, and **the leads are the one real change**. The VW
leads are much stiffer than the NGK
set, and **each VW plug end carries a small rubber ring inside**, where it
seats on the plug; the NGK ends have none. A difference in exactly the
part H15 is about, seen before any drive; what it does to the grip is the
refit's measurement, not this.
**The refit** (*owner*, 21/10): every VW end on with about the same
force, an audible click, and **no play at all**, where the NGK ends had a
slight play on 3 and 4, perhaps 1 — the cylinders whose dips and deposits
stand out. The leads routed clear of the plenum, 3's above all.

**The least it predicts** (*owner*): the idle back at least where it was
before the episodes, loads off about 70–90 at 95–100 °C.

**Read 21/10 (`40`, one drive): not the main cause** (*owner*, 21/10).
Loads off 67 ± 2 hot, **level with 12–15/10 and not better**; 014 next to
15/10; loads on and cold the calmest recorded. The least it predicted is
met, the *calmer* is not. **One thing is not yet read the same way**: the
dips spread out, top two 58 % at p 0.77 — the first capture since 11/8
where the pair does not show; but 157 dips, one drive, and `24` read
p 0.4 once before. **`41` (24/10) spread too** (55 %, p 0.77). **The upper plenum gasket was renewed the same day**, so
the leads were not the only change. **Kept, demoted**, for a share: if the
captures after item 6 keep the dips spread, the leads took the pair away
and left the level — a part, not the whole (*More than one at once*); if the
pair comes back, H15 goes to `refuted.md`. **`42` (3/11, the original
map) did not spread**: 45 % on one slot, top two 68 %, p 0.023 — one
capture, on a changed map, and one slot fitting a little better than a
pair (*The dips keep to one slot*); not the pair this asks for. **`43`
named the slot** (3/11 evening): **cylinder 3, 43 %**, 4 at 18 % — one
cylinder on the VW leads, not the pair; against H15's NGK ends (none
fitted), not against what sits at 3's plug end anyway.

### C25. "The ECU's own purge phases time cylinder 3's swell" (`open.md` H16, its reading of the swell; the fourth of S1's four) — measured

**Settled 15/11/2026 on `52`** (`open.md` S1, *The second drive on the
new N80*; Claude's reading, as `plan.md` 8o left it to that drive's
070; accepted by the owner the same day). The purge was the one thing
the ECU is known to run as a slow ramp with a quick shut-off, the
swell's shape, and until 15/11 its phases were on no measuring block
read on this car. **Group 070 logged as a measuring block shows them
in field 1**, the valve's opening. At a warm stop of 18½ minutes the
ECU purged twice, and **cylinder 3 swelled on arrival with the valve
shut (to −20 %), held −10 to −14 % through the whole first ramp, fell
from −24 to −4 % with the valve held at 20 %, began its third swell
at a constant 20 % and deepened to −24 % after the valve shut**; r
+0.06 between the opening and 3's deficit over 55 windows of 20 s.
One onset, the second swell's, falls in the same quarter of a minute
as a ramp's first step. With 14/11's two readings (`51`: a new valve
and the same swells; 070's run, 7.8 % rich, and 3 unmoved) nothing of
the purge is left for the swell. **`plan.md` 8o, two drives with N80
unplugged, dropped with it.** ⚠ One stop; field 1 is the commanded
opening, not the flow. **Set against 15 more stops the same day**
(`plan.md` 8s, at the desk; `open.md` S1, *The purge's phases on the
older captures*): `52` showed the purge in 0x280 b7 (a shut b7 up by
2–4 within 10 s), and on the 15 of 40 warm stops in `24`–`51` where
b7 shows a shut apart from the radiator fan, 3's deficit read −12.5 %
with the purge open and −15.3 % with it shut, no fall came within 30 s
of a shut and one onset came 15 s after one, with the swell already
growing. ⚠ Read from b7, not 070; 25 stops show no phase. **Left over** and kept in `open.md`: H16 for
S19 and S21 (S21 closed 15/11, D14); in list A it went from fifth to last the same day (*the
owner's decision*).

### C26. "One earth shared by the probes' signals and the ECU's senders shifts them with every load, and ties the probes to H4 and the idle" (`open.md` H21, its shared-earth form) — measured

**Settled 15/11/2026 on `53`** (`open.md` H21, *8h, the loads at a warm
stop*; `plan.md` 8h; Claude's reading, accepted by the owner the same
evening). At a warm stop the A/C, the rear window heater, main beam and
the blower on 4 were switched one at a time, three rounds, VCDS on
004 033 036, 004 060 002 and 004 026 041. **Only the supply stepped
with every load** (−0.25 to −0.63 V). The ECU's coolant sender moved
only with the cluster's own sender beside it, a separate circuit, their
difference within a bit and no step at a switching edge; the throttle's
second sensor moved only against the first as the idle control opened
it; the air mass and the knock sensors only with the A/C's load; the
front probe not at all (under a quarter of its sample scatter, either
sign). 041's front heater figure moved one count with the supply, as a
figure reckoned from it would. ⚠ VCDS's one sample a second: noise
faster than that is unseen; the rear probe's +0.02 to +0.07 V, upwards
in all five steps, was not resolved either way. **Left over** and kept
in `open.md`: H21 for the front probe's damaged signal-earth wire
(S19's idle cell, S12's ~), from fifth to eighth in list A the same
evening (*settled against 26/11 when the sockets were renewed, C31*); H4's ~ for S4 and S5 on its other paths.

### C27. "The air mass meter's plug, or the earth point by the ECU, makes S19's idle cell" (`open.md` S19, its electrical form) — measured

**Believed:** 15/11/2026 night, at the owner's question: an offset on
the meter's signal against the ECU — a contact resistance in the
plug, or an earth the ECU's reference moves with — reads more air than
the engine takes, a fixed amount, largest against the idle's small
flow: 032's shape, and shared by both meters. Weighted by the owner's
recollection that the bad cold starts went for two weeks after the
plug was cleaned in 7/2026.
**Found** (`idle-log.md`, 15–16/11 night; `plan.md` 8y, done): the
car's half of the plug with its red lock broken and pieces in the
meter's half (out but one), every contact holding; VW's plug-off
readings met (4 at 5.002 V); the meter's three wires to the ECU 0.2–0.5
Ω with the leads' own 0.2–0.5, whole; **an earth point by the ECU
corroded**, cleaned to bare metal (not re-crimped).
**Refuted by** 032 from zero: the battery was disconnected for the
earth, and after the plug and the earth were cleaned **one gentle drive
of about 30 minutes put the idle cell back at −5.5 % (+5.5 at part
load; 055 −1.11 → −1.22 g/s)** (the album, 16/11 03:18–03:19), as
after every reset before — so neither made the cell. Moved here at the
owner's report, 16/11.
**What it does not refute:** a part of the cell under a point; the
earth's crimps, green outside and not renewed (*24/11*: the verdigris
brushed off the crimps with a fine wire brush, tiny bits left under the
strands; the crimps still the original ones, `idle-log.md`); a contact that
flickers, which moves the mixture faster than 032 learns.
**What would revive it:** the idle cell nearer zero after the crimps
are renewed, or a voltage under current at that earth of more than a
few tens of millivolts.
**25/11** (the relearn drive, 8aa; `idle-log.md`, 24–25/11 night): after the crimps were brushed and the
ECU unplugged an hour, one brisk drive and 30 minutes of warm idle put
the idle cell at **−2.3 %, −1.6 after the blips and at home** (+3.9 at
part load) — nearer zero than any reading before, on the same tank and cleaner
as 22/11's −4.7. Not revived on one drive (*agreed
with the owner*, 25/11): the crimps were brushed, not renewed, and the
cell has moved by a few steps between drives before. The owner renews
the rings (`plan.md` 8ab); 032 over the drives after it settles it.
**26/11** (the cold reading before 8ac, `idle-log.md`): after 25/11's
drives on the brushed crimps, **−6.3 / +7.8 %**, the cell back where it
had stood before — so 24–25/11's −1.6 was the reset's, not the
earth's (*reasoned*); C27 as it was, 8ab's renewed rings still its test.
**26/11 evening, read again** (*the owner's objection*: a reset does not
always give so small a cell, and it usually comes back within one
drive, here not): **the reset alone is not shown.** The first reading
after each earlier reset: 3/11 −6.3 (one drive), 10/11 −6.3 within 37
min and −3.9 at the end, 11–12/11 −3.9 / +2.3 then −7.0 / +8.6 after a
brisk drive, 14–15/11 −8.6, 16/11 −5.5 — **−3.9 to −8.6, never under
−3.9**; 8aa's −2.3 after 30 minutes of warm idle and −1.6 at home lie
below all of them, after the longest warm idle of any first drive, so
not for want of idle to learn on. Two readings remain (*reasoned*),
neither measured: **(1) the first drive after a reset learns only part
of both cells** — 11/11 did it too (−3.9 / +2.3, then −7.0 / +8.6), and
8aa's part-load cell was low as well (+3.9 against +5.5 to +8.6), so
the whole correction was small that night, not the idle cell alone;
**(2) the earth helped for about a day** — the crimps brushed with bits
left under the strands and the ECU's connectors sprayed the same night,
either of which may have held for a few hours of heat and vibration.
**Where it went back is not known**: 032 was not read on 25/11's three
drives. Hence 8ab reads 032 after every drive for a few days, not
after two (`plan.md` 8ab).
**28/11** (`lambda-adaptation.md` O9): the meter's own reading at a
warm idle (003) is 3.06 g/s on all three logs since 8y, against 3.19–3.47
on every log from 3/11 to 15/11 but one — about 4–6 % lower — while the
idle cell's median moved only from −6.3 to −5.5, inside its swing. Not a revival by the rule
above (three logs, long hot stops, which read low on their own); kept
in `lambda-adaptation.md` M2, and 8ae reads it.
**27/11 evening** (8ab's 2c, `idle-log.md`; `open.md` S25, H22): the
rings were not renewed — under current, 004 stood only 0.1–0.2 V under
the ECU's fuses with every consumer on, the gap growing about 0.1 V
with the loads, under 8ab's 0.2 V rule; the earth point by the ECU was
left untouched and nothing reset (`plan.md` 8af kept it, behind the
body's own reading; since 2/12 the earth point is `plan.md` Step 2, and
8af is in `open.md`, *Kept for later*). C27 as it was; what would revive it stands.
**4–7/12** (`idle-log.md`; `lambda-adaptation.md`): **the earth point C
in the engine bay**, another earth with both crimps corroded through,
renewed 4/12 with the battery out, read on this entry's threshold over
three drives from the reset: **−3.1, −2.3, then −4.7** at the garage
(7/12) — the third back in the band; not a revival, by this earth or
by the meter's plug renewed 2/12 (8ae). C27 as it was; the rings by the
ECU (`plan.md` Step 2) still its test.
**9–10/12** (`idle-log.md`; `lambda-adaptation.md`): **the rings by the
ECU renewed** (`plan.md` Step 2; the small connector's wire corroded
black, the large one's cut back to clean copper), the ECU unplugged, so
032 from zero: **−3.1 at the end of its captured drive** (`66`), **−6.3
after the four drives of the next morning, −5.5 after the drive home**
(10/12) — back in the band, not a revival. **C27's last named test is
done**: neither earth point nor the meter's plug moves the idle cell.

### C28. "A small unmetered air leak at runner 3 — the lower manifold's gasket — makes cylinder 3's floor" (`open.md` H3) — replaced

**Believed:** from 9/2026, in one form or another (runner 4's torn
edge, then runner 3's when 12/11 named the cylinder); the one cause
that predicted *load helps* directly. Brought forward by the owner on
16/11 after the second P0303 without a cut.
**Replaced, 17/11** (`idle-log.md`; `open.md` S1, *The first stop on
the new gasket*): the lower manifold's gasket renewed (Elring
`165.210`), the manifold washed, the old lower rings back, sound. On
the first warm stop after it (`54`, captured the same morning) **3's
floor −8.6 % of a stroke and its swell to −21.9 %**, against −6.3 to
−8.2 and −22.5 to −26.2 on `49`–`53`; 3 −12 and −10 % at the two stops;
014's rises 72 % on 3, 18 of 25 (*this said 88 % until 14/12*, when an
independent review's recount and `cylscan.py`'s agreed; the refutation
rests on the floor, not on the share). Its test, written beforehand (`plan.md` 8z,
Part 2): **the floor gone or halved is H3, the floor as before refutes
it whole**. **The leak on all four, its common-part form**, read on the
same stop: 2.96 rpm rms against 2.63–3.16 — no step, refuted with it.
**S11's hiss** still there on the new gasket (*owner*), so not this
joint either. Moved here at the owner's agreement, 17/11.
**What it does not refute:** 3's own lower ring and its bore (the old
rings went back, though they moved with the injectors and 3 stayed 3);
oil that the old joint drew in for years and laid as deposit, which
stays when the leak stops (`open.md` H13, H1). The joint's oil at the
valves is H18's evidence still.
**What would revive it:** 3's floor falling on a later stop with
nothing else changed, as a joint that beds in might; or air found
entering at runner 3 with the new gasket in.

**The entry as it stood in `open.md` until 17/11**, moved whole (its
heading was *H3. A small unmetered air leak at one intake runner*):

**Re-read 12/11, the third research** (S1, *Every stroke named*): **the
runner is 3's, not 4's.** "4's steady deficit", which runner 4's torn
gasket edge was held to explain, was the crank wheel's alternation;
warm, 4 is level. What is left is what this entry already names: **the
lower manifold's gasket at runner 3, never renewed.** For: 3 short in
every state and nearest the edge at the smallest charge; cold, 4 weak
beside it — two neighbouring runners and a joint that closes on one
as it warms (*reasoned*). Against: 032's idle cell is negative where
a leak asks for fuel, the smoke test showed nothing (9/10), and a
leak has no reason to swell over minutes and mend in a step.
**12/11 evening** (S1, *The swell's shape*): **against, for the
swell**: a cylinder 18 % short through its air would be a fifth lean
and move the loop's regulation by about 5 %, and it read the same in
the swell and on the floor; the injection time did not move either.
What is left for a leak is 3's floor.

Air past the MAF leans one cylinder at idle, where air flow is smallest.
*General.* **The only candidate that predicts *load helps* directly.**
*Widened 4/11/2026 to a line entering the plenum near runner 3, and
withdrawn the same day* (*owner*, off the car): **every line joins the
intake in its common part, none nearer one runner than another**, so
whatever enters by a line reaches all four alike; what is left of H3 is
the lower manifold's gasket at runner 3, never renewed.

| S1 | S1s | S2 | S3 | S4 | S5 | S11 | S12 | S14 | S19 | S20 | S22 |
|---|---|---|---|---|---|---|---|---|---|---|---|
| ✔ | ~ | ~ | ✔ | ~ | ✘ | ~ | ~ | ✔ | ✘ | — | — |

- **9/11** (S1, *The clean of 9/11*): **3's floor kept after the clean**
  (−8 to −9 % at stop 7): for, on 3; **the gas cured the weak strokes
  outright**, as a richer, quicker-burning charge would in a lean runner
  (*reasoned*): for in kind. *This bullet read "4's steady deficit kept"
  until 12/11.*
- **One cylinder throughout, and it is 3** (S1, *Every stroke named*):
  never "all four alike" on `40`–`41` (3 −14 %, 64 % of the weak strokes
  on `40`), so **the demotion of 24/10 had no ground**: **for**, at
  runner 3.
- **4/11, the two patterns on their own** (S1; *reasoned*, agreed with
  the owner): **load, the best of all** — the leak's flow is about fixed
  at idle vacuum, so its share falls as the charge grows; **the calm after
  revving, not at all** — a leak does not know what the engine did a
  minute before. **Against**, on that half.
- **For:** the regime; S14 at the thinnest charge; a leak at one runner acts
  on one cylinder, and 3 and 4 are neighbours on the lower manifold.
- **For, 12/11: the steady pattern is 3's alone** (S1, *Every stroke
  named*): 3 gives 10–20 % less warm, 4 level — one runner; cold 4 weak
  beside it. *This read "names 3 and 4 alike", a leak between their
  runners, until 12/11.*
- **5/11 evening, the lower manifold's gasket seen from below** (*owner*;
  `photos/lower-manifold-gasket-2026-11-05-*.jpg`): **at runner 4 torn,
  and looked at closely the tear may reach into the sealing face; at
  runner 3 not torn but bent, straightened by the owner the same night;
  whole at 1 and 2** (*owner*; the
  first look read both as torn outside the face, cosmetic, perhaps from
  his own hands reaching for the plugs). The gasket old, perhaps
  original. *Reasoned*: from
  below a tear at the outer edge cannot be told from one that runs in
  across the face, and only a smoke test or the manifold off says which;
  for H3 in place, not in proof. **The smoke test of 9/10 showed no smoke
  there** (*owner*, 5/11: nothing smoked below; *Against* below) — against
  a tear that passes air, with the limit that a smoke test pushes a few
  kPa outward on a cold engine, while a warm idle pulls about two thirds
  of an atmosphere inward (*reasoned*).
- **For, 12/11 night: *load helps*, measured** (*Naming the cylinder*,
  *Off idle*; `tools/drivescan.py`): 3 less 2 is −21 to −26 % of a
  stroke standing, crawling and to 1,600 rpm with the pedal light, −9 %
  pulling at idle speed, −2 to −5 % at part load, −1 to −3 % at full,
  at every speed to 5,200 rpm — a deficit that follows the manifold's
  vacuum, as a leak at the runner does. H18 and H20 predict the same.
- **The owner's reading, 12/11 night: two causes at once** (*owner*;
  the rest *reasoned*). A leak at runner 3 **and** something that
  makes all four rich at idle (N80 passing vapour, H16; or whatever
  S19's is): the ECU trims the idle 6–8 % lean for the four together,
  and 3, already lean by its leak, is leaner by that again — at the
  edge where it misfires. **It answers the strongest point against
  H3**: 032's negative idle cell no longer speaks against a leak at
  3, because the trim is the other cause's; one cylinder's leak asks
  for about a quarter of its own size the other way and would be
  buried in −6 to −8. **And it fits the load**: both the leak and a
  fixed flow of vapour are large against the idle's air and nothing
  against full load's. **His second half, the swell as N80 letting
  vapour through in waves, is not what VCDS showed**: the regulation
  (001, three rows a second, `50`) read −0.4, −0.5, −0.3 and +0.2 %
  at −23 %, through the fall, at −5 % and growing again, swinging the
  same throughout, and the injection time moved 1.5 % (S1, *The queue
  drive, and what the ECU sees through a swell*) — a wave of vapour
  under all four would have pushed the regulation lean by its own
  size, since the learnt value (032) is too slow to take it. *The one
  way round that*: vapour reaching mostly runner 3, which the single
  front probe sees a quarter of. **What tells**: 8a's new N80, its 070 runs at a
  warm stop (**14/11: 3 swelled as before on the new valve, and the one
  run, 7.8 % of the mixture in vapour, did not move its deficit**; S1,
  *The first drive on the new N80*; **15/11: 032's idle cell −9.4 % after a gentle drive on the new valve, so the rich idle trim did not go with the valve, and 3 swelled with the purge shut and open alike**, *The second drive on the new N80*) — had the rich idle trim gone with the valve, 3 would have lost
  the second cause and should have calmed even with its leak; 001 and 032
  beside 014 at every one of those stops, as planned (8f).
- **Against, 5/11** (*reasoned*): a cylinder running lean would pull
  032's idle cell positive; it reads −6 to −8 % (H4, the same argument;
  medium, the trim carries other inputs). *It said "two cylinders" until
  12/11*; one cylinder's leak pulls it a quarter as far, so this is
  weaker than it was — **and weaker again with a second cause for the
  trim** (*The owner's reading, 12/11 night*, above).
- **Against:** a large leak is refuted (`refuted.md` A7): idle air 3.1–3.5 g/s
  against VW's leak mark of 2.0, 055 inside ±1.5, 032's idle cell negative.
  **The intake smoked tight cold** (9/10) after the dipstick guide and the
  MAF clamp were put right; **the vacuum gauge** on the tee by the runners
  steady at 18–19 inHg cold and warm, higher at 2500, no flick (14–15/10) — a
  gauge on the common plenum cannot see a leak at one runner. The lower
  gasket looked alike at all four (*owner*, 20/10). The crankcase gas enters
  the common intake, so it cannot pick out 3 (*owner*).
- **Parts renewed in its name:** the upper plenum gasket (each time it came
  off), the breather and its hoses (12/10), the throttle and its gasket (2/10),
  the injectors re-seated (1/10).

**Test: none without dismantling.** Brake cleaner at each runner's head
joint and injector seat was the plan, and it **cannot be done in place**
(*owner*, 24/10): no room past the coil at 4, the runners of 2 and 3 out of
reach. What is left is the plenum and the lower manifold off, **the lower
gasket renewed** and the injector O-rings looked at — a repair that tests
by its result. **Decided 16/11** (*owner*; VW's own gasket and lower
rings, the part numbers from the dealer): he does it himself before the
belt of 7/12. **Done 17/11** (`idle-log.md`; what the open joint
showed is under *Oil soaked into the joint* below). `plan.md` 8z has
how the captured stop after it is read: **3's floor
gone or halved is H3; the floor as before refutes it**; the swell is
not H3's either way.

**The injectors' lower O-rings** (*the owner's question*, 15/11). What
is fitted (*owner*, 15/11): at the rail, four new rings; **in the
manifold, the rings the new injectors came with** — new, under plastic
caps, how long in stock not known — **on 1, 3 and 4, and on 2 a ring
off one of the old injectors**, put there on 1/10 when the second look
found 2's pinched. His question: is 2 the strongest only because it
alone has a ring that is known to seal? *Reasoned*: **not as a set** —
1 and 4 sit on the same supplied rings as 3 and give as much as 2 (`50`:
+5, +4, +7, 3 −16); **3's own ring could still leak**, and nothing in
place tests it (above). **No new lower rings were to be had, so the
old ones went back with the new gasket on 17/11**, looked at first:
**all four sound, none replaced, each oiled; injector 4's collar
sound** (*the owner*; the split Claude read off the frame of 00:43:45
was not one). The bores: an oil film,
most in 4's, then 3's (*Oil soaked into the joint*, below).

**A leak on all four runners, the common part** (*the owner's
question*, 16/11: the gasket is original at every runner, so it could
harm all four). *Reasoned*: **against, more than against 3's form** —
a leak shared by the four leans them alike, the front probe sees it
whole (not a quarter), and 032's idle cell would add fuel where it
takes 6–9 % away; the vacuum gauge on the plenum sees the sum of all
leaks and read 18–19 inHg steady (14–15/10); idle air 3.1–3.5 g/s
against VW's leak mark of 2.0 (`refuted.md` A7). And the common part is
an unevenness from stroke to stroke with no pattern over the
cylinders, where an even leak makes a mixture the loop corrects. Not
excluded: a leak small and uneven between 1, 2 and 4. **8z's stop
reads it** (`plan.md` 8z): the common part against `52` and `53`; a
clear step down would put this form in list A. Not ranked until then
(*the owner*, 16/11).

**The swell with a leak** (*the owner's question*, 16/11: is there no
logical way a leak at 3 gives the swell?). *Reasoned*, on what is
measured (S1, *The swell's shape*; *The queue drive, and what the ECU
sees through a swell*):
- **The leak cannot be what changes in a swell.** Any way the leak
  itself grows — the joint opening as the manifold heat-soaks at a
  standstill, the leak's jet disturbing injector 3's spray, fuel
  stored in a film in runner 3 and released — changes 3's mixture,
  and the regulation (001, three rows a second, `50`) did not move
  through a swell of −23 % (−0.4 to +0.2 %), nor did the injection
  time; a fifth lean on one cylinder would move it about 5 %.
- **It can be what makes 3 the one that swells.** In the swell every
  stroke of 3's is weaker, not a few missing — a slower burn at the
  same mixture. A cylinder kept a little lean burns more slowly and
  is far more sensitive than the others to whatever slows a burn
  (*general*): burnt gas left in it, a film or deposit on its valve,
  its chamber's temperature. So a fixed leak and a slow change that
  reaches all four, or 3's own seat, would show as a swell on 3 alone.
  *A conjecture*: nothing measured tells it from H1/H13 on their own.
- **Against it**: straight after a fall 3 is nearly level (−1 to −5 %)
  before settling to −7 to −9 % in two minutes, so for that time 3
  runs as well as the others with the leak in place — the leak's own
  share is small, and the floor may be the swell's first stage; and
  3 is deeper after high revs (r −0.32), which a leak does not know.
- **8z tells**: floor and swell both smaller or gone is the leak as
  the swell's condition; the floor gone alone is two causes; both as
  before refutes H3 (`plan.md` 8z, Part 2).
- **Oil soaked into the joint** (*the owner's suspicion*, 16/11: oil
  from the valve cover onto the lower gasket, S10; he cleaned round it
  at the cover's change, the gasket itself out of reach; could a
  soaked gasket, working with heat, give the swell?). **The hardened
  original cover gasket leaked onto the lower gasket for years — at
  least the ten of his ownership, never changed — and only at 3 and
  4** (*owner*, 16/11, his clarification the same day; the wrong
  gasket of 2–3/10 leaked there too,
  `photos/cover-leak-2026-10-03-cyl4-end.jpg`). *For a while that day
  this read "before 2/10 not known", a misreading of his words.*
  *Reasoned*: **as air, no** — a joint that breathes with heat changes
  3's air, which the regulation would have shown (above). **As oil,
  it is the swell's second reading** (S1, *The swell's shape*, 2: a
  liquid that gathers at 3's inlet valve and is drawn in at once, the
  commonest sawtooth there is): oil drawn through the joint at the
  idle's vacuum and pooling in runner 3 slows 3's burn without
  moving the mixture the probe sees — a few milligrams are nothing
  to lambda and much to a flame (*general*). **Against**: the cover
  has been dry since 4/10 (`refuted.md` D5), its nuts found tight
  and its joint dry, no fresh oil, on 16/11 with the upper intake off
  (*owner*), and the swells are as
  they were six weeks on (a soaked joint may hold oil long after);
  no blue smoke ever, the plugs dry; a load should not lift a pool at
  once, and it does. **For, and the stronger point** (*reasoned*):
  **The injectors out, 17/11** (`plan.md` 8z; the album, 00:31–00:43,
  each set in the order 1-2-3-4, all before any WD-40 went on the
  manifold's bolts at about 01:00): *owner* — nothing suspect anywhere,
  the injectors a little oily, which may be the oil he wiped on their
  rings when they went in. *Claude's reading of the frames, not yet
  checked by him at the part*: **an amber film on the wall of the
  manifold's injector bores, most in 4's (00:42:11), less in 3's
  (00:42:05), pale in 1's, 2's dry**; the lower rings of 3 and 4 wet
  and dark, 1's and 2's less so; and on injector 4 (00:43:45) what
  looked like a split in the grey collar that holds the lower ring
  (**not one**: the collar and all four rings sound at refitting,
  *owner*).
  **It is oil** (*owner*, at the part, 17/11), **perhaps what ran
  down from the wrongly fitted cover gasket of 2–3/10** (*his
  reading*); the bores wiped dry by him. Whether it lay above the
  lower rings only or below them too is not known.
  **The lower manifold off, 17/11** (the album, 01:28–01:59, each set
  1-2-3-4): *owner* — **no finding of consequence**; the old gasket
  certainly the original and much worn, black composite, **torn only
  at its lower strap**, so 4's ring held about half on once the
  manifold was off; **layers of oil with sludge in places on the
  manifold, at 2 and 3**; the one thing 3 may have worst, by eye, is
  **the gasket's imprint in the flange by the upper bolt**; all washed
  in benzine; inlet valve 3 stood open and its seat, as far as it
  shows, looks sound (01:47:08). *Claude's reading of the frames*:
  before the wash, **a yellow-brown line of oil along the outer edge
  of the flange at every runner, and at 4 a streak across the land
  from the edge to the port** (01:32:13), **brown oil running down
  the head below port 4** (01:29:58); the sludge in the runners is on
  all four (01:32:20–30), not on 3 alone. After the faces were
  washed, **a dark brown liquid stands round the backs of inlet valves
  2, 3 and 4** (01:44:27–01:45:06) — **not from the wash, it was there**
  (*owner*, asked the same night). Nothing in the frames marks 3
  out from 4. *Owner, as it went back together*: **the layers on the
  flange at 2 and 3 caught a nail** before they were cleaned off;
  **every bolt came undone stiffly, none loose; a steel rule sits
  everywhere on the flange**; the old gasket dirty with oil all over
  and flaking in places, so small leaks are imaginable and cannot be
  judged from the part — tenths of a millimetre are not to be seen.
  **Corrected by him minutes later**: the rule is a square's blade,
  and laid along the manifold's flange to the head **it may not sit
  quite flat — it rocks in the middle, 2 and 3 a hair proud of 1 and
  4, "not even a tenth" of a millimetre**; too small for him to
  judge, no feeler gauge put in it. *Reasoned*: proud in the middle,
  2 and 3 clamp first, so it does not account for the layers at 2 and
  3. *For a few minutes this entry had the gap at 2 and 3, Claude's
  misreading of his words.* **The liquid at the valves is evidence for
  this entry and for H18, not a new symptom** (*the owner's decision*,
  17/11): oil in the inlet ports of 2, 3 and 4, by the joint or down
  the stems; the crankcase breather would wet all four alike.
  **the oil fell on 3 and 4, and 3 and 4 are where the engine is
  worst inside** — the borescope's deposit 3 > 4 > 2 > 1 (H13), the
  inlet seats' crust thick and broken on 3, beaded on 4, an even
  band on 1 and 2 (H1), cold 4 weak beside 3. Ten years of oil drawn
  through the joint at 3 and 4 at every idle would lay that deposit
  where it lies — **a cause for H13 and H1's crust**, which until now
  had none but gentle driving, the same on all four. If so, the swell
  can outlive the leak: the deposit the oil laid stays when the oil
  stops.
- **The soaked gasket as a seal** (*the owner's question*, 16/11:
  could the oil in it have sealed the joint, so that it leaks more
  since it dried?). *General*: oil filling a soft gasket's pores does
  seal small paths, and a soft gasket that dries shrinks. *Reasoned*:
  **one finding fits it** — 3's weak strokes inside a swell fell after
  10/10 (13–14 per 1000 on `31`, `32`) and came back to September's
  21–30 between `40` (21/10) and `42` (3/11), *a finding not
  explained* (S1, *Before and after each repair*), some weeks after
  the leak stopped on 4/10, which is when a joint would have dried.
  Weak: the same weeks also brought the 44K tanks, the hose, the
  flushes, the oil and the original map, and nothing on the bus
  dates the change closer. The new gasket is metal with a coating
  and seals without oil. **8z saw it** (17/11, above): oil along the
  flange at every runner, across the land at 4, not at 3 alone. Against that too: 3 was 10–20 % short in
August on the old injectors and their rings (S1, *Every stroke
named*), so two different rings would have had to leak in the same
bore — which points at the bore or the runner rather than the ring.

### C29. "Injector 3 itself makes cylinder 3 short at idle" (`open.md` H7, its one-injector form) — measured

**Believed:** as a form of H7 since 9/2026; ranked last of list B on
12/11, because 3 was the weak cylinder on the old injectors in August
too (*the owner's argument*).
**Refuted by** the swap of 17/11 (*the owner's offer*, 16/11; `plan.md`
8z): the injector that was 3's into 2 and 2's into 3, each on its own
old lower ring. On the first warm stops after it (`54`) **3 −12.4 and
−10.3 % of a stroke, 2 +6.4 and +5.4 %** — 2 still the strongest with
3's injector in it, 3 short with 2's; the pattern of every warm idle
since 24/9 (`53`: +7 / −11 / −2 / +5 for 1 / 3 / 4 / 2). An injector
short at idle, or its ring, would have taken the deficit to 2
(`plan.md` 8z's reading).
**What it does not refute:** the rail's pressure (`open.md` H7, list A
A4, `open.md`, *Kept for later*, 8u), which reaches all four; the injector's wiring and
the ECU's driver for 3, which stayed with the cylinder (`open.md` H4,
6n).
**What would revive it:** the deficit moving to 2 on later stops, as
a fault that took a drive to show might.

### C30. "The purge valve N80 does not seal, or the ECU's purge, puts fuel vapour into the intake and makes the idle or S19's split" (`open.md` H16) — replaced

**Believed:** from 24/10 as the one cheap cause that predicted both
P0172 and the rich idle cell; P0440 stored since 1/2018.
**Replaced:** the canister found bypassed and plumbed back (11/11),
N80 renewed (14/11; `refuted.md` D14). **Measured on the idle**: neither
moved the common part nor 3's swell (`49`–`54`); the purge opened on
purpose did not deepen 3 (14/11); the ECU's own phases do not time the
swell (C25); the valve's pulses do not set the dips (6/11). **On S19**:
032's idle cell −9.4 % on the new valve after a gentle drive (15/11)
and **learnt to −7.0 % with 070's valve shut** on `54` (17/11) — the
split is not the purge's. `TEV OK` by the ECU itself on 15/11.
Moved here at the owner's word, 17/11 ("everything changed, several
drives and tests, and no correlation with the purge found").
**What it does not refute:** a new valve that fails in its turn; a
rich start after a long stand, which no running test sees (none seen
on the new valve).
**What would revive it:** P0440 or P0172 back, or 032's idle cell
moving with the purge's state in a log of 070 beside it.

**The entry as it stood in `open.md` until 17/11** (condensed the same
day; the long form in `git show 5e1ddf2:docs/engine-health/open.md`):

*Condensed 17/11*; the owner's readings of 12/11, the slug variant, the
pulses against the dips and every drive's figures are in `git show 5e1ddf2:docs/engine-health/open.md`, this
heading.

| S1 | S1s | S2 | S3 | S4 | S5 | S11 | S12 | S14 | S19 | S20 | S22 |
|---|---|---|---|---|---|---|---|---|---|---|---|
| ~ | ~ | — | — | — | — | — | ~ | ~ | ✔ | ~ | — |

**The claim**: vapour from the canister, through a valve that does not
seal or through the ECU's own purge, is a fixed amount of fuel the ECU
did not meter — largest against the idle's small air, so a negative
idle cell with part load untouched (S19), and enough to tip the one
cylinder already short. Every line joins the intake in its common part,
so it cannot pick 3 by itself. **For**: S19 — VW's fault table names
N80 under both P0172 and P0440; P0440 stored from 1/2018 (the canister
found bypassed 11/11, `refuted.md` D14).

**What the idle has had of it, measured:**
- **25/10** (6e): engine off, a blow through N80 passed "really little";
  on the cold start no suction at its tank-side port and no liquid
  fuel; with the port closed the regulation still sat at −0.7 % on top
  of −7.8: **not the rich idle trim, cold**.
- **6/11**: the valve's pulses do not set when the dips come (engine
  speed's spectrum, the dips' timing).
- **The canister plumbed back, 11/11, and the new N80, 14/11**: neither
  moved the common part (2.7–3.1 rpm rms throughout) nor 3's swell
  (S1, *The first captured stop on the canister*, *The first drive on
  the new N80*); 3's floor read two points shallower for two days and
  was back on `52`.
- **The purge opened on purpose** (070, 14/11, 7.8 % vapour) did not
  deepen 3; **the ECU's own phases do not time the swell** (070 as a
  measuring block on `52`, b7 on 15 older stops; `refuted.md` C25).
  `TEV OK` by the ECU on 15/11.
- **032's idle cell is not the valve's**: −9.4 % after a gentle drive on
  the new valve (15/11); **learnt with 070's valve shut** on `54`
  (17/11, 8x; S19).

**What is left**: S19 only — a valve that passes vapour while the car
stands, which no running test sees, and the rich start after standing.
**Last in list A since 15/11** (*the owner's decision*); for the idle,
nothing planned; 032 at every VCDS session (8f).


### C31. "The probes' wiring and connectors on the harness side — the front probe's damaged signal-earth wire, the corroded sockets — make S19's idle cell, or reach the common part and S12 through the mixture" (`open.md` H21) — replaced

**Believed:** from 10/11 evening (*the owner's idea*): the probes were
renewed that day with their own leads and plugs, but the sockets, the
wires to the ECU and their earths were the car's; the front probe's
signal-earth wire was found worn and cracked in the harness box, the
rear's heater lead cracked beside its signal. A resistance there would
lift the front probe's reading at idle, where the heater runs most, and
give S19's rich idle cell; a contact that comes and goes would throw the
mixture of all four about — the common part off idle and S12's hopping
at a light pedal, largest where the lambda control runs (25/11). Eighth
in list A from 15/11, after its shared-earth form was settled against
(C26).
**Replaced:** both probes' sockets on the harness side renewed 25–26/11
night by the owner (new housings, every wire on VW repair wires, the
old rear probe left on so that the wiring was the only change); every
pin found corroded, the heater's worst, no earlier repair
(`vehicle-history.md`, `idle-log.md`).
**Measured after it** (8ac and 8ad, 26/11): both probes working, no
code at any read, the basic settings 034, 037 and 046 OK; **032
−6.3 / +7.8 % cold before, −3.9 / +4.7 after one drive, −4.7 cold and
−5.5 / +7.0 after the captured drive** — back towards the old wiring's
cells, not towards zero; **the stroke-to-stroke scatter by load the
four's alike and as on `54`** (`55`, `drivescan.py --cylinders`: at
1,600–2,100 rpm 47–51 % of a stroke at b7 10–27 to 7–8 at 55–70); the
common part 2.83 rpm rms; 3's floor and swell, 014 on 3, as before; the
hopping at a light pedal felt again on `55`. **Settled against by the
owner on that one captured drive** (26/11 evening), where two drives of
032 back at −6 % had been agreed: the cell was moving back and nothing
else had moved.
**What it does not refute:** the wires from the sockets to the ECU's
pins and their insulation (left to 6n, `open.md`, *Kept for later*, with the ECU's plug
off); a glitch shorter than VCDS's sample; both probes reading alike
off true (H11, settled 1/12 after 8e's new rear probe, C32).
**What would revive it:** 032's idle cell moving to near zero and
staying there with nothing else changed, or a probe code; the scatter
off idle changing at a light load after work on the probes' wiring.

**The entry as it stood in `open.md` until 26/11** — the fit table
(S1 ~, S12 ~, S19 ~, the rest —), every for and against, *Found at the
harness*, *Why a probe's fault shows most at a light load*, *8h, the
loads at a warm stop*, *Opened*, *The drive after the sockets* and *The
captured drive on the sockets* — is in `git show 1c9d9b8:docs/engine-health/open.md`,
the heading *H21*.

### C32. "Both lambda probes read alike off true — the front one rich in the idle's cool exhaust, so the idle's true mixture lean" (`open.md` H11) — replaced

**Believed:** from 10/10 (*the owner's request*, a weak hypothesis
written down so that it is not argued again; *the owner's suspicion*,
9/11, of its idle-only form): a front probe reading richer than the
mixture only at idle — the coolest, slowest exhaust — makes the ECU
lean the idle (032's negative idle cell) with part load untouched, and
the idle's true mixture lean; the rear probe would show it behind the
converter. Ranked A4 in list A from 17/11.
**Replaced:** both probes new on 10/11 (Bosch `0 258 006 978` front,
`0 258 010 032` rear); the rear one failed (D13) and the old rear went
back 12/11; both probes' sockets renewed 25–26/11 (C31); **a new rear
probe, the same part, fitted 30/11 night** (*the owner*;
`vehicle-history.md`).
**Measured after it:** on 10/11 the five marks set beforehand failed
(032's idle cell back at −6.3, `IdleHealth` 48–90, 3 the weak one
again; the second spoilt by D13); **on 8e's captured drive, 1/12**
(`56`, `changecheck.py check 56`, recorded under 8e): the new rear
probe healthy, 032's idle cell −4.7 % warm against −5.5 cold before —
inside its drive-to-drive noise, not towards zero — and **the idle as
before** (the grade 54 as on `55`, the common part 2.98 rpm rms, 014
88 % on 3; 3 as predicted on three figures, against on one, its floor
−9.4 % against −7.4, not shown on one). **Settled against by the
owner, 1/12** — his word of 26/11 that H11 is settled after 8e's new
rear probe, and Claude's proposal the same day.
**What it does not refute:** **the hydrogen form** — cylinder 3's
uneven burn making a new front probe read rich too, a point or two at
idle — kept as a cause of the idle cell in `lambda-adaptation.md` M4;
a probe slower from rich to lean than back (not compensated, SSP 175);
the rear probe's swing at a warm idle, which is `open.md` S29 (the
converter's store or air between the probes, H2's second zone).
**What would revive it:** 032's idle cell near zero after a new front
probe alone, or a four-gas reading at idle lean where the front probe
reads stoichiometric.

**The entry as it stood in `open.md` until 1/12** — the fit table
(S1 ~, S2 ~, S3 ~, S12 ~, S14 ~, S19 ~, S29 ~, the rest —), *What is
left: the idle-only form*, *How a probe can read rich at idle only*,
*Both probes replaced, 10/11*, *The rear probe's trim, and the idle*
and *8e read, 1/12* — is in `git show cd6675e:docs/engine-health/open.md`,
the heading *H11*; the full text before 17/11's condensing in
`git show 5e1ddf2:docs/engine-health/open.md`.

### C33. "The remap of 6/2018 makes cylinder 4's knock retard or S19's part-load cell" (`open.md` H14, its full-load half) — replaced

**Believed:** from 16/10 (*the owner's request*); its idle half went to
C23 on 3/11, and the full-load half stayed open for S4 and S19's
part-load cell, the corner of highest load being the only one the remap
changed.
**Replaced:** the original map written back at the tuner on 3/11
(`vehicle-history.md`).
**Measured after it:** **S4 on the original map on every drive since**
— cylinder 4 retarding at 3,000–4,700 rpm to 12.7° on 12/11 (`49`),
12.0 on 26/11 (`55`), 9.0 on 2/12 (`62`), against 11.2° on the remap
(`40`), mostly where the two maps' advance is the same (`open.md` S4);
**S19's part-load cell +6.3 % settled on the original map**, where the
remap's leaner corner should have left it at about +1 to +3; the
full-load air, advance and b7 the same on both maps (the table below).
**Settled against by the owner, 2/12/2026.**
**What it does not refute:** that the remap deepened 4's retard while
it was on (11.2° against 6.0° on 3/11, then 12.7° on the original map
on 12/11 — the depth reads as the day's, not the map's).
**What would revive it:** a read of the ECU showing it does not hold
the original after all (as C23).

**The entry as it stood in `open.md` until 2/12**, moved here whole:

*Added 16/10 at the owner's request as the idle's ignition or its margin;*
**the idle half refuted 3/11** by the tuner's files and the drive on the
original map (`refuted.md` C23, *agreed with the owner*). What is left is
what the remap did change: the corner of highest load.

| S1 | S1s | S2 | S3 | S4 | S5 | S11 | S12 | S14 | S17 | S19 | S22 | S25 | S29 |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| ✘ | — | ✘ | ✘ | ~ | ✘ | — | ✘ | ✘ | — | ~ | — | — | — |

**What the remap changed** (the two whole flashes from the tuner, 3/11;
compared byte for byte, the files not kept here; the tables with every
cell in the owner's private artifact *Beetle AQY remap diff*). Both
images carry the same identification, `06A906018EJ … 0261206327
1037352075 … M5.92`. **462 bytes differ**: 257 are erased flash (0xFF)
written 0x00 after the calibration, most likely the tuning tool's
checksum area, and **205 sit in five 16-point tables**, every one of them
only in its **last three or four columns and from the fifth row down**:

| table (address, size) | by its shape (*reasoned*, no map definition) | the remap |
|---|---|---|
| T1 (`0x09C03`, 16×16) | a fuel factor, values about 128 = 1.0 | **−6 to −7 counts, about −5 %** |
| T2 (`0x09E09`, 16×16) | a fuel factor on other inputs | **−4 counts, about −3 %** |
| T3 (`0x0B750`, 16×16) | ignition advance, rising with speed, falling with load | **+1 to +4 counts** |
| T4 (`0x0B8C6`, 16×12) | a smaller ignition table | **+1 to +3 counts** |
| T5 (`0x0B9AA`, 16×16) | a second ignition table, a little higher than T3 | **+1 to +5 counts** |

Taking the rows as engine speed and the columns as load, which is how the
advance tables fall: **less fuel and more advance at high speed and the
highest load, nothing anywhere else.** At Bosch's usual 0.75° a count,
+0.75 to +3.75° (*general*; this ECU's scale not read). **Not touched**:
the idle region of all five, and every other byte — so not the idle
speed, the idle advance, the misfire detection (route 6), the limiter,
the overrun cut or the MAF's curve (`refuted.md` C22). A classic mild
remap of a naturally aspirated engine. The axes are stored as
increments; no map definition for this software is public (searched
3/11; the image names its source `DAMOS39M / 39M02G3-S`).

**The axes, fitted** (3/11, *reasoned* from measurement): T3 laid over
the advance VCDS 003 read on the original map (`vcds-step5a-*`, 1,642
samples without knock retard, 16 full-throttle points at 2500–6250 rpm).
**Rows: 40 rpm a count** (the full-throttle line fits to 0.85–1.1° RMS;
part load alone gives 42). **Advance: 0.75° a count, offset about −25°**
(a free fit gives 0.8–0.9; 0.75 with −24 to −26.5 fits nearly as well,
and part load alone gives −25). **Load: full throttle sits at about 120
counts of the column axis** (115–130); at the usual 0.75 % a count
that is about 90 % relative fill, which is assumed, not fitted. Read
that way:

| table | the change begins at | full throttle at ≈120 | reached |
|---|---|---|---|
| T1 fuel −5 % | 1400 rpm, column 90 | between columns 110 and 130 | **yes, wholly** — and heavy part load (≈108) too |
| T2 fuel −3 % | other axis types, units not known | — | not known |
| T3 advance | 1880 rpm; column 130 (+1), 140 (+2), 160 up (+4) | just below 130 | **practically not**, half a count at most |
| T5 advance | the same columns | just below 130 | **practically not** |
| T4 advance | 1880 rpm; column 110 (+1), 120 (+2) | on 120 | **yes, +2 counts ≈ +1.5°**, if the ECU uses it |

So **the advance at full throttle reads the same on both maps because
the added advance lies above the load the engine reaches**; and **T1's
leaner fuel reaches full throttle and heavy part load**, where the
lambda loop runs and the multiplicative cell of 032 would learn it back
— the remap's +5.5 to +8.6 % (S19). T4's lower values fit a knock-safe
table that advance falls back to; raising it would let more advance stay
under knock, which fits cylinder 4's deeper retard on the remap
(*reasoned*, not settled).

**What the remap was worth** (*the owner's question*, 3/11; *reasoned*).
At full throttle the lambda loop is off, so T1's −5 % did reach the
mixture there — but **the learnt multiplicative trim (032's part-load
cell) is applied in open loop too** (*general*, Bosch Motronic), and on
the remap it had learnt +5.5 to +8.6 %, so at full throttle it gave back
most or all of what T1 took, as far as that cell was T1's and not the
MAF's. The added advance lies above the load the engine reaches (T3,
T5); only T4's +1.5° is reached, if that table is used. **Measured**:
the same full-load air, advance and b7 plateau on both maps. So **the
gain was small to nothing on any channel read here**; what is not read
is the full-load lambda itself (no wideband probe) and T2's inputs, and
there was no dynamometer.

**Where it still reaches** (*reasoned*):
- **S4**: more advance and less fuel at full load is what makes knock;
  on the remap cylinder 4 retarded to 11.2°, on the original to 6.0° on
  3/11 — **and to 12.7° on 12/11**, mostly at 3,500–4,600 rpm where the
  two maps' advance is the same (S4, *Since 12/11*). *This said "the
  remap deepened 4's retard" until 12/11*: the depth is not the map's;
  it did not make 4 the one that retards either.
- **S19's part-load cell**: +5.5 to +8.6 % on the remap, +3.1 after one
  drive on the original, +3.9 after two, **+6.3 on 6/11, settled**
  (S19). If T1/T2's leaner corner reached loads the lambda loop runs at,
  the cell would have fallen to about +1 to +3 on the original map; it
  did not, so **the map does not explain it**.
- **Against both**: VCDS 003 reads the same full-load advance on both
  maps (below), so either the engine does not reach those columns, or
  knock control takes the advance back.

**The pulls of the second drive, 3/11 evening** (`43`,
`vcds-step5b-pull-014-003-020.csv`; the pull in 4th asked for the
converter, `docs/firmware/can-decoding.md` question 8): two in 4th from
2,250–2,380 rpm to 5,760 at 91–97 °C of oil, then full-throttle runs in
2nd–5th at 101–105 °C. **The pulls in 4th were short of air**: 33.6 g/s
at 2,400, 66 at 4,500, 74 at 5,000 and **flat at 75–76 g/s from 5,000
up**, against `42`'s 76 / 82–83 / 85–87 and this drive's own later
runs, 79–81 at 4,500 and 86–89 at 5,200 (`vcds-step5b-warm-014-055-003.csv`);
the advance 1–5° higher, as a lower load asks. **b7 155 at 2,400 and
167–171 from 4,000 to 5,200**, against 169 and 183–187 on `42`'s first
pulls and 185 and 192–198 on `19`; the later runs read 192–196 at
4,500–5,000, as `42`'s and `19`'s did. So 2,400 rpm was held long enough
but not on full air: **the torque scale is neither confirmed nor moved**.
`42` showed the same in kind, smaller (its first runs 181–192 against
196–206 later, on 5–11 % more air, `idle-log.md`). **What admits less
air on the first pulls of a drive is not read**: no group logged has
the intake air temperature, and a MAF reading low would lower b7 the
same way, since the ECU computes b7 from its load (*reasoned*). **Not
pursued, not a symptom** (*the owner*, 3/11): perhaps the engine needs
to be warm for longer before it takes its full air; he felt the pulls
of this drive weaker too.

**The ECU** (`vcds.md`): Bosch M5.9.2, hardware `0261206327`, software
`1037352075` V04, 256 KB flash. No map definition is public.

**The drive on the original map, 3/11** — the measurements behind
`refuted.md` C23 (`42` and `vcds-step5a-*`, fresh adaptations), on
what the cleaner and the adaptations cannot move:

| | remap | original map, 3/11 |
|---|---|---|
| warm idle advance (`idleadvance.py`) | median 3.0–3.8°, p10 0–0.8, p90 6.0–6.8 | **3.0°**, 0.8, 6.8 |
| full-load advance, 3500 / 4500 / 5000 / 5500 rpm (003) | 19.5 / 21.8 / 22.5 / 23.6° (`40`) | **19.5 / 21.0–21.8 / 21.8–22.5 / 24.0–25.1°** |
| full-load air, the same speeds | 58 / 77 / 81 / 88 g/s | **55–56 / 76 / 82–83 / 85–87 g/s** |
| b7 at full throttle in 3rd, 4000 / 4500 / 5200 rpm | 187 / 192 / 187 (`40`) | **185 / 189 / 187** |
| the overrun cut (`coastscan.py`) | 0.8–1.6 s after the lift, back at 1,300–2,400 rpm | **0.76–1.39 s, back at 1,463–1,848** on the coasts that ran down to idle |
| 014 at idle / under load | counting / 15 in about 4,300 | **0 / 0 in 1,388** |
| 020, cylinder 4 at full load | 40 %, to 11.2° (`40`) | **41 %, to 6.0°** (S4) |
| `IdleHealth`, warm | 80–105 on the display (28/10–2/11), 61–67 on `40` | **54 ± 3** settled into a stop, 63–77 near home |

**Read** (*reasoned*): **the advance, the air, b7 and the cut are the
remap's to within a VCDS step**, at idle and at full load. **014's zero
and `IdleHealth` inside the stop are not the map's**: the files show the
idle region and the detection untouched, so they are the fresh
adaptations or the engine on the day; 5b read them again: **014 counted
on `43`** at `42`'s load, so its zero was the fresh adaptations (S3). The idle cell
of 032 came back at once (S19), so the split is not the map's either.

### C34. "The timing belt a tooth out — the valve timing sets the burnt gas kept at idle, on all four" (`open.md` H24) — replaced

**Believed:** from 13/11 (8i: the cam's mark set, the crank pulley's
notch 30–60° of crank short of a groove on the block by eye, 2–5 cm
along the rim by the owner's fingers): the cam a tooth or more out
makes the common part — the small unevenness on all four, the same at
every warm idle since 24/9 — through the burnt gas kept at idle, and
the lambda swing's weak strokes at the lowest load (a diluted burn).
Kept first in list A by the owner 13/11–17/11 and again from 1/12;
numbered H24 1/12.
**Replaced:** the timing belt, its tensioner and idler, the water pump
and the ribbed belt renewed, and a new alternator, at a garage 8/12
(`vehicle-history.md`). **The garage: "the timing was OK, only the
belts stretched"** (*the owner*); how they set TDC and the marks'
photographs not reported. The crank pulley has no rubber (*the owner*,
8/12: bolted and pinned), so a slipped damper ring was out before it.
**Measured after it:** **Step 1's captured drive, 8/12** (`63`, by the
protocol: 18 pulls, a 25-minute warm stop; `changecheck.py check 63`,
recorded as "Step 1 belt", the prediction written in `plan.md` before
the garage): **the common part 2.96 rpm rms against 2.82** on `60`–`62`
and the grade 50 against 64, both inside their drive-to-drive noise —
**H0's `common=` and `grade=` met, H24's `common−` and `grade−` not
shown**; the air a stroke at full throttle 442 mg against 468, against
H24's `wot_mg+` but within that figure's own spread (411 and 525 on
`60` and `61` the same morning); 3's floor and swells as before.
Before it, against more than about a tooth: the full-throttle air
(485–535 mg a stroke), the torque curve's shape from 135 pulls (no top
traded for bottom), the empty fault memory. **Settled against by the
owner, 8/12**, on Claude's question after the reading.
**What it does not refute:** that a stretched belt retarded the cam by
a fraction of a tooth before 8/12 (*reasoned*), which the capture would
not show; that the groove 8i read against is a real TDC mark — the
garage's count was not reported, so 8i's 30–60° stays unexplained (the
groove not at TDC, or the eye).
**What would revive it:** the common part or the grade moving clearly
on a drive after a future belt or cam-phase change, or 6r's scope
putting the cam's edge off the crank's by a tooth.

**The entry as it stood in `open.md` until 8/12** — the fit table, the
marks of 8i, VW's references, the torque curve, the hearsay, the
garage and the captured drive after it — is in
`git show dd9fb38:docs/engine-health/open.md`, the heading *H24*; its
row A1 in *The idle's candidates, ranked* the same.

### C35. "The air mass meter's low state is warm air drawn in — the reading right, the air thinner" (`open.md` H23, its intake form) — measured

**Believed:** 9/12 (the sixth research, `open.md` H23, *The intake's
temperature*): air 40–50 K warmer is 13–17 % thinner, so an intake
drawing warm air on some drives would lower the real air at full
throttle by the low state's amount — the meter right, and only the
acceleration figure wrong. Already unlikely the same day: **no
warm-air intake on this car** (*the owner*, off the car: the air box
draws from the front, by the driver's headlight); VW's warm air trap
`06A 253 041 AD` belongs to the 1.6 engines.
**Measured:** **`step2`, 10/12** (`66`, VCDS 014 003 004 through
twenty pulls; *measured*): **G42 — the air's temperature in the meter
itself — read 7.5–10.5 °C through every full-throttle pull of the
first half** (03:05–03:18, to 5,500–6,300 rpm), the outside air of a
December night; 16.5–25.5 °C only at the pulls straight after the
standing idles, the bay not yet flushed. **The meter read low on that
cold air and then high on the same air**: its first nine pulls low (b7
149–160 at 4,500 rpm, 397–425 mg a stroke) at 7.5–9 °C, every pull from
the tenth high (b7 181–186, 442–488 mg) at 9–10.5 °C (*corrected 10/12*:
first read as a low drive throughout, on the drive's median b7 157,
until *the owner* saw 80+ g/s at the last pulls). **Settled against at
the reading** (it was a reading of H23's, not a ranked hypothesis; H23
itself stands).
**What it does not refute:** that the air the meter sees differs in
some other way (its film, a pull's pulsation — H23, *What the
literature says*).
**What would revive it:** G42 at the pulls of a low drive markedly
above the outside air, or above a high drive's in the same weather.

### C36. "The air mass meter's low state is a fault on its signal's voltage — a corroded or wet wire, a leak between wires in the loom by the ECU, or a damp board in the ECU" (`open.md` H23, its electrical forms of the two states) — argued

**Believed:** 9–10/12 (`open.md` H23, *What the literature says* and
*A wet loom, and the old meter's high reading — one cause?*): a loss on
the signal's wire, earth or reference, and then — the loom by the ECU
having stood in water for a long time (*the owner*, 10/12) — a leak
between two wires through wet insulation, towards G42's wire the one
form that read low by more per cent at more flow; and (*the owner's
question*, 10/12 evening) a damp ECU whose board leaks the same way.
Bosch's curves had already left the plain losses short of the pattern
(9/12).
**Argued against:** **`open.md` H23, *Only with the throttle open***
(10/12 evening; *measured*, 003 by throttle angle and engine speed,
`60` low against `61` and `62` high on one day, `65` low, and the
samples between same-state pulls within `43`, `53`, `54`, `63`,
`66`): **up to about 35° of throttle both states read the same air**
(0.98–1.08; within the drives a median of 1.04), the deficit only
where the throttle stops throttling (0.83–0.91 at full throttle at
every 500 rpm to 6,500), and **at one reading, about 35 g/s, it is
there at full throttle and not at 35–50° and 2,000–3,000 rpm**. A
fault on the voltage reads alike at one voltage whatever the
throttle (*reasoned*). And it would pass the flow's own scatter
through, where the low state's b7 scatters 0.12 % frame to frame
against the high's 0.41 %. **Settled against with the owner's
agreement, 10/12 evening** (it was a set of H23's forms, not a ranked
hypothesis; H23 itself stands).
**What it does not refute:** H23's contact on the meter's earth
(contact 3) as the idle's governor form, which reads *high*, not low;
the old meter's high reading of September (its plug, 8ae); the wet
loom and a damp ECU as H22's (*Water in the ECU's bay*); and the two
states' other forms — the meter's reading of a wide-open flow, the
ECU's handling of full throttle, unmetered air opening at full torque
(`open.md` H23, *The ECU's own software?*).
**What would revive it:** a fault that comes only with the engine at
full torque — a contact or a leak the engine's roll on its mounts
works at a pull, smoothed by the ECU's input filter — would escape the
argument; against it, the 35–50° cells at 2,000–3,000 rpm, near full
load, read alike (few samples, 12 against 34) and the share holds at
one figure from 2,500 to 6,500 rpm while the torque falls. **The
signal's voltage at full throttle beside 003 holding while 003 falls**
would not revive it (that is the ECU); **the voltage stepping down
with 003 at full throttle and not at part throttle** would.

---

### C37. "Cylinder 3 burns slowly — its burn some degrees behind the others', so the late idle spark costs it most and earlier spark would mend it" (`open.md` H13, its slow-burn form for 3) — measured

**Believed:** 12–13/12 (`open.md` S1, *Charge or burn* and *What Stage
Z 4 changed, measured*; `plan.md`, *The spark series*, as of `8a72062`): deposit in 3's
chamber slowing its early burn, the form of H13 that reads as a burn
about 4.5° behind the others' — the size that gives 3's floor of −6.9 %
at the original's lever. It would move 3's floor with the spark's
lever, **about 0.4 points a degree of advance**: −9 to −10 % at 8 steps
later, −4.4 to −5.1 % at 8 earlier. The series was built to tell it
from no slow burn.
**Measured against:** **the spark series, 12–14/12** (`67`, `69`–`73`
and the original's long stops of December; `open.md` S1, *The spark
series read*): five spark settings at the warm stop from −4.4° to
+9.8°, the advance read off 003 at each. **3's floor −7.0 % at −4.4°,
−7.1 at −2.8°, −7.6 and −5.7 at 0.4°, −7.8 at 2.8°, −6.9 (seven
captures) at 3.3°, −8.5 at +9.8°**: over thirteen captures **−0.13 ±
0.09 points a degree** — six standard errors from the slow burn's +0.4,
and on its wrong side (3 a little worse with earlier spark). 3 over
the whole stop, its weak strokes and its swells' share flat as well.
With `58`'s level stop in, −0.08 ± 0.18, still 2.7 errors away. The
same spark moved the charge 1.7 % a degree, the governor's slow swing
and the others' scatter as reckoned, so the lever was there to read.
**Re-read cylinder by cylinder, 14/12 night** (`open.md` S1, *The
spark series, cylinder by cylinder*): on the images after top dead
centre 2 stood 15–18 % over the mean and 4 7–12 % under it, opposite
ways, so the mean the slope leaned on held; **3's floor is as flat
minute by minute** (a degree earlier −0.10 ± 0.28 over 23 captures),
**against 1 alone, and with each image's own spread of a stroke over
its two values**; 3's own scatter did not rise with the late spark
where 1's and 4's did. It stands.
**What it does not refute:** deposit on 3 in its other forms — at a
seat holding the valve off (H1's dilution, which the series reads as
flat and so neither confirms nor refutes), in the port, or as a cause
of the common part on all four (A2, which the same night read weakly
for: the common part followed the spark — by cylinder not in the
deposit's order, 14/12 night). **Settled with the owner**,
14/12.

### C38. "The air mass meter itself reads low in its low state — a film slowed by a deposit or water, a pull's pulsation read low, or unmetered air opening at full torque" (`open.md` H23, the two states' last forms) — measured

**Believed:** 9–16/12 (`open.md` H23, *What the maxima follow*, *The
ECU's own software?*): with the signal's voltage settled against
(C36) and warm air (C35), what was left for a reading 13–17 % low only
with the throttle open was the air the sensor sees at a wide-open flow,
a gap between the meter and the throttle that opens as the engine rolls
on its mounts, or the ECU's handling of full throttle.
**Refuted by:** **`open.md` H23, *The low state is the load's cap***
(16/12; the code *read* in `ecu/README.md`, *The altitude factor, the
throttle model and the cap*; *measured* with `tools/altfactor.py`).
The ECU cuts the meter's load off at a cap — a map on engine speed and
throttle × its altitude factor × the intake air's factor — and VCDS's
load field is the load over that same cap: **the field stands at its
top, 99.5 %, in 142 of 145 full-throttle samples on `60`, 48 of 48 on
`65`, 52 of 56 on `66`, 129 of 129 on `81`**, and in none of 207 on
24/9 (`19`, the morning's drive, still on the old meter, changed that
afternoon: noted 16/12, the audit's A008.4). The factor rebuilt from the logs starts each drive after a reset
at the code's reset value (0.90) and falls to 0.60–0.65 within minutes
of part-throttle driving, the pulls on the cap from then; `loop1`'s
006.4 read 0.648 directly. With the cap clear the meter reads the
throttle model's air to 3 % at full throttle (24/9, 4/10, 9/10). It is
the last of the three the section named: the ECU's handling of full
throttle.
**What it does not refute:** H23 as it was then worded (a contact or
the signal otherwise off, through the governor's model to the idle;
**reworded 16/12**, *the owner*, to the ECU's throttle model against
the throttle body of 2/10) and the old meter's high reading of
September; **that the factor is low for a
cause**: the engine takes about 0.6–0.7 of the throttle model's air at
20–35° of throttle since the throttle body was renewed on 2/10
(`open.md` H8, H23) — the model against the body, not the meter.
**What would revive it:** a low pull with the load field under its top
— 003's air down by a tenth or more against a high pull at the same
speed while 014.2 reads below 99 %.

---

## D. Symptoms closed

Moved out of `open.md` when it was condensed, 20/10/2026. Each was closed at
the owner's decision; the full entries, with every measurement, are in
`git show d327332:docs/engine-health/open.md`. **Heard or seen again → it
reopens in `open.md`.**

### D1. S6 — the exhaust is not tight — closed 12/10/2026
The joint behind the converter: the pipes read 54.2 and 55.0 mm against the
connector's 55 (*owner-measured*), so the narrower one moved in it even fully
tightened. Shimmed with thin stainless sheet and exhaust sealant on 12/10
(`photos/exhaust-joint-2026-10-12-*.jpg`) and not heard since; it lies behind
both probes, so it was never the idle (A13). Heard again → the hangers, then a
welded joint.

### D2. S7 — the cold start — closed 26/9/2026
Fixed by the new injectors (C3). Of 14 captured starts in `24`–`38`, 13 had
`StartDip` 0 and one 15 rpm, cold and warm alike; crank to first firing
0.69–1.38 s, a spread rather than a trend.
**24/10/2026, one bad start, kept closed** (*owner's decision*): after
about 4 hours parked outdoors, nose uphill, it caught and died at once, as
if without fuel; the next start and every other that day normal, the first
such in about a month. Not captured. A tank just filled to 51 l makes a
pickup starving on the slope unlikely (*reasoned*); a rail that lost its
pressure while standing fits (*general*), as does the first tank of Orlen
Verva 100 (`idle-log.md`, 24/10). **Another → S7 reopens.**
**25/10/2026: reopened** (*owner*): the cold start of the morning died at
once again, the second ran. Back in `open.md` as S7; this entry stays as
its history.
**31/10/2026: closed again, as the fuel** (*the owner's decision*,
30/10: one clean cold morning on OMV would close it). **Reopened**: of the
eight first starts after a stand on Orlen Verva 100 with the second can of
BG 44K (24/10 afternoon to 29/10 afternoon), six were bad — caught and
died (24, 25, 28/10 afternoon), carried by a held starter (26/10,
`StartDip` 218), did not fire at all in 3–4 s (29/10 morning), caught a
little (29/10 afternoon, `StartDip` 103) — one hesitant (27/10, primed)
and one about clean (28/10 morning). Primed and plain alike, so not a rail
draining while standing; after hours outdoors and out of the garage alike.
**On OMV MaxxMotion 100plus**, filled 29/10, four in a row without a fall:
30/10 morning after 16 hours (`StartCrank` 0.77 s, `StartDip` 0, coolant
20 °C; a slight hesitation, about 8 km of OMV in the lines), 30/10
afternoon (0.70 s, 0, coolant 38 °C, about 30 km on OMV) and evening
(clean, not read), and **31/10 morning after about 12 hours in the garage,
cold: about 0.7 s, `StartDip` 0, coolant 22 °C, oil 26 °C, 17 °C in the
garage, the battery 12.6 V** — in the 18–25 °C band where the Verva's
starts failed, and clean as before 24/10 (*owner*, album). At the Verva's
rate four clean in a row is a chance of well under one in a hundred
(*reasoned*). **The Verva or the 44K in it**: the OMV fill ended both, so
they are not split; the day on 44K in OMV (23–24/10) had no bad start,
which leans weakly to the Verva. What the fuel did is not known — the
reasoning offered while it was open (vapour through N80's small leak,
H16; deposits wetted by the cleaner, H13) is in the full entry. **Not
the cause**: the hose of 25/10, the oil of 26/10, the cable and pedal of
27/10, the clearing of 24/10 night (all after the first bad start); the
plugs and leads of 21/10 (clean starts until 24/10). The full entry, every
start with its figures: `git show 3a8121f:docs/engine-health/open.md`,
S7. **Another bad start on OMV → S7 reopens**, on the engine or the map
(H14, H7) — with one thing to read first: **5–6 l of the same OMV from a
can, filled 8/9 and so about eight weeks old, went in on 31/10** after
these starts (`vehicle-history.md`), about an eighth of the tank. Stored
petrol loses the light ends a cold start lives on (*general*), but eight
weeks in a closed can diluted eightfold is a weak suspect
(*reasoned*). **The first start with it in, 2/11**, after about 36 hours
in the garage at 16 °C (album, 08:22): **`StartCrank` 0.80 s, `StartDip`
78 rpm, `StartClt` 18 °C**, the battery 12.5 V — the first dip on OMV,
and inside the good month's own: 74 and 118 rpm on its clean starts after
10–19 hours at 12–14 °C of coolant (`idle-log.md`, 4/10, *The starts
measured from the capture*). The longest stand and the coldest coolant
on OMV so far. **Felt clean** (*owner*): a slight dip heard, which he
takes as normal; nothing near a stall, which is what the bad starts did.
S7 stays closed.

### D3. S8 — "loses breath above 5000 rpm" — closed 4/10/2026 (reopened 17/12/2026, `open.md` S8)
On the hard drive of 4/10 (`28`) b7 eased from 185 to 181 between 4,000 and
6,000 rpm rather than dropping, and the car pulled better at the top. Its
criterion — a held pull in 4th to 6,000 rpm with the display's `Power` — was
met only in part.

### D4. S9 — the rich lambda trim — closed 4/10/2026
032 at −16.4 / −13.3 % on the old MAF, −3.1 / +4.7 % on the new one and near
zero at every read since: the old MAF over-read (C2). The airbox, found cracked
ahead of the MAF and sealed on 12/10, is a possible cause of that over-reading,
not shown.

### D5. S10 — oil at the back of the head — closed 4/10/2026
The valve cover gasket: the hardened original, then a wrong part on 2/10
(C17), replaced on 4/10 by Elring `915.653`; dry since, hot and cold. Neither
the ventilation nor the gasket was the idle (A15). The re-tightening stays in
`plan.md`'s standing items. *(26/10: re-tightened again by the
owner in the week of 19/10, hundreds of km on the gasket by then; the item
left the standing items at his request.)* *(16/11, the upper intake off for
the lower gasket, `plan.md` 8z: the cover's nuts tried by the owner, all
tight, none turned.)*

### D6. S12 — a hesitation on tip-in and after a gearchange — closed 4/10/2026 (reopened 10/11/2026 in a new form, `open.md` S12)
Withdrawn by the owner after watching for it: in his judgement mechanical play
in the mounting or the driveline, and the hesitation itself no longer felt.
*Reopened 27/10 at the owner's request (`open.md` S12): felt all along,
and 014 counted on the road at such moments. Whether play or combustion
is open there.*

**Reopened 10/11/2026 night at the owner's request, in a new form**
(`open.md` S12): a sudden hard jerk now and then at a crawl and on
moving off, as if the throttle were let go — not the pedal. What
follows stays as it was.

**Closed again 27/10/2026 evening, by the owner: the accelerator pedal
was sticking, and greasing it cured the jerk.** On the drive after it
(`test/fixtures/vcds/vcds-pedal-drive-2-014-003-055.csv`) the throttle
could be fed in smoothly for the first time with this car; the play of
the engine mounts is still felt but is ordinary (*owner*). The pedal
measurement is in `idle-log.md`, 27/10 evening. **What it does not
close:** 014 counting on the road at steady 1800–2200 rpm and 25 % load
went on after the greasing, with no tip-in — that is kept in `open.md`
S3, not here.

What `open.md` said while it was open, kept as it stood:

> **Widened by the owner, 27/10 evening: both — after a gearchange and
> on a tip-in after engine braking.** *Briefly this said "not the
> gearchange, only after engine braking"; he corrected it the same
> evening.*
>
> *Closed 4/10 by the owner as play in the mounting or the driveline
> (`refuted.md` D6); reopened 27/10 at his request.* **A jerk or hesitation
> as the throttle goes back on in the next gear**, felt for a long time
> (*owner*). **On 27/10 he watched 014 on the road and saw it count at
> exactly those moments**, and reads it as misfires rather than play. The
> log (`vcds/vcds-step6k-2-014-055-001.csv`, the drive before the A/C stop):
> **two episodes counted in steps of 12 while driving, 12 → 24 → 36 at
> about 2100 rpm and 12 → 24 → 48 at about 1900 rpm, both at 25–26 %
> load**, detection `aktivováno`; and **four shorter ones, 12 (once
> 12 → 24), at 1160–1920 rpm and 25–30 % load**, also `aktivováno`, one of
> them at 06:45 with the coolant at 55 °C (*re-read 27/10*). The gear is not in the log, so that
> they were tip-ins after a change is the owner's, not the log's. ⚠ The
> other changes in that field at gearchanges came with detection
> `deaktiv.` and read 13–18, not steps of 12: not misfires (*5/11: they
are, one each at a load- and speed-dependent weight, `open.md` S3, What the
number is*) (one 13, at
> 07:03:44, came with detection still `aktivováno` and cleared 2 s later).
>
> **Not settled that it is combustion** (*reasoned*): misfire detection
> reads crank speed, and **play that lets the engine rock as the drive
> takes up again shakes the crank** — exactly what H12 says and what the
> owner first concluded. A misfire on tip-in after a lift is also
> plausible: the overrun fuel cut leaves the port walls dry, and the first
> firings after it run lean (*general*). **What tells them apart**: a
> capture (0x280's engine speed per 180°) across a few such tip-ins — a
> firing that fails shows as one short step, the rocking of a mount as a
> slow oscillation at the driveline's frequency; or the same tip-ins with
> the clutch slipped gently, which takes the driveline out.
>
> **A third, mechanical, measured 27/10 evening: the pedal stuck** exactly
> where a tip-in starts. Ignition on, engine off, the plate came off its
> 5.6° rest **in jumps of 1–4°** (5.6 → 8.7 → 10.0) through the band where
> the ECU switches from idle to part load (about 9.5°); **greased, it moved
> in 0.4–0.5° steps**, the sensor's own resolution, and felt smoother
> (*owner*; `idle-log.md`, 27/10 evening). A pedal that breaks free opens
> the plate in one lurch, which the foot cannot feather — a jerk with no
> misfire in it. **It does not explain 014 counting** at those moments, so
> it would be one cause beside the other two, not instead of them. **The
> next drives tell**: whether the jerk is gone or milder, and whether 014
> still counts at the tip-ins.

### D7. S13 — the throttle's routine at every ignition-on — closed 2/10/2026
20–30 s of the throttle seeking its stops at every ignition-on. The new
throttle body does the same after its own completed 098, so it is how these
parts behave (C16).

### D8. S15 — a constant sputter from the exhaust near the engine — closed 12/10/2026
Heard from 9/10, at every load. The cold tailpipe test of 12/10 found no leak,
and since S6's joint was shimmed the same day it has not been heard at all: in
the owner's reading it was that joint all along. *The entry used to say that
joint could not be the source; the owner's ear on the car outranks that.*

### D10. S18 — cylinder 3 dropped out, cold, with a tick at camshaft rate — closed 24/10/2026
**What happened, 18/10** (*owner*): on a short gentle drive cold the engine
ran on three cylinders for a while, with a tick that followed engine speed;
**P0300 and P0303** stored, the first cylinder the ECU ever named. The tick,
off the owner's video: once per 720°, camshaft rate, all four firing beneath
it (`photos/tick-2026-10-18-cold-spectrogram.png`). Cylinder 3 dropped out
again with the lamp flashing; after a restart all four ran. That afternoon,
warm, the tick came back for a few minutes and went by itself; **014 read
two bursts under part load, 270 and 351**, where sixteen earlier logs never
read above 72 driving. The cleaner's tank had just run out.

**Since**: **no tick, no three-cylinder running, no lamp** on any drive
from the evening of 18/10 through 24/10 (*owner*) — `39`, `40`, the first
44K tank driven hard with long stretches at 5000 rpm, full-throttle pulls
on most of them; fault memory empty after `39`, over 19/10 and on 23/10.
**And the hardest test the car can be given**, 24/10 (*owner*): about
340 km in the day, about an hour of it above 4000 rpm, much held at 5000,
with none of it — the misfires under load of the 18/10 afternoon
included.
**The look inside, 19–20/10**: on 3 alone a layer of deposit come away from
the exhaust valve and the crown (`idle-log.md`).

**Closed at the owner's decision**, on the run of clean drives that
`plan.md` Part 2 (*The S18 drives*) set as the reading: it faded, which
reads for **a flake of deposit under 3's exhaust seat** (`open.md` H13)
over a lifter or valve that hung (H1), and does not prove it. Not settled:
the cause. **Heard or seen again, above all cold → it reopens in
`open.md`**; item 5's drive rules in `plan.md` stay until the map goes back.
*(26/10: they left `plan.md` at the owner's request — he keeps them as a
habit until the map goes back, not as a step.)*

### D11. S22 — a tick once per engine cycle, heard during the hydrogen clean — closed 9/11/2026
**Closed at the owner's decision, 9/11 evening, as the clean's own
sound**: he heard it clearly only during the clean, before it only now
and then while driving, and standing it did not tick much before or
after; the once-per-cycle part of the sound is in every engine-bay
recording since 12/10 at about the size it had in the clean, and stood
out only on 18/10 (D10). *Reasoned*: oxyhydrogen in the charge burns
faster and peaks harder, so the cylinders' usual small difference
(`open.md` S1, *A steady pattern over the cylinders*) is heard louder.
**Heard again in normal driving, clearly → it reopens in `open.md`.**
**Reopened 11/11/2026 night** (*the owner's decision*): heard again at a
warm stop after a hard motorway run, no clean, "the same pattern, or
nearly, only quieter" — `open.md` S22. Kept here, as everything is.
The entry as it stood in `open.md`:

*Added 9/11 at the owner's request.* **During the hydrogen clean of 9/11**
(`plan.md` 8), oil 97–102 °C, the provider's machine holding the engine
at about 1,750–2,150 rpm, the bonnet open: **a regular tick from the
engine** (*owner*). **He hears it at other times too, more under load**,
and reads it as the valves (*owner*). It never stops; **only its
loudness changes** (*owner*, and the recordings agree).

**What the recordings show** (four phone videos at the engine bay,
album 10:25:26, 10:25:54, 10:31:22 and 10:39:18, 9–35 s each; the
envelope of the sound at 2–12 kHz against the engine speed on the
capture at the same moment; *an ad-hoc script, not kept*): **the
strongest rhythm in every one is once per two crank revolutions** —
17.1 Hz at about 2,050 rpm, 15.3 Hz at about 1,840 and 14.7 Hz at about
1,770, each the camshaft's frequency to within the engine speed's
reading. Following the engine speed, it is the engine, not the machine.
Across 3 s windows it stands **3 to 10 times above the spectrum's
median and never drops out**, rising and falling over seconds.
**It comes in bursts** (*owner*, 10:50: "in cycles, perhaps two a
second, audible in one and not in the next"): measured cycle by cycle
on the videos of 10:39 and 10:50 (a fifth, 33 s at about 1,960 rpm),
the tick is loud in about a third of the cycles, **in stretches of a
median 0.3 s (about five cycles) with quiet ones of 0.3–0.7 s between**,
and those bunch into episodes of several seconds; the stretches are
irregular, with no fixed period (the tick's strength correlates with
itself only out to about half a second).

**Read** (*reasoned*): **one source, once per cycle** — one valve's
lifter, one injector, one cylinder's exhaust port leaking at its
joint, or one cylinder's combustion different from the others (S1's
steady pattern, *A steady pattern over the cylinders*, gives that
rhythm too). The band, 2–12 kHz, is where a mechanical tick sits
rather than the exhaust's beat, which leans to a part, but the sound
alone cannot exclude combustion. **One microphone cannot say which
cylinder.** **Not the same as** S16 (in neutral, cold, gone with the
clutch pedal down: the gearbox side) or 8/11's cold clatter of the
first two seconds (H1); 18/10's tick (`refuted.md` D10) came with
cylinder 3 out and did not come back. **The hot recording of 26/10
found no lifter at idle** (H1); this one was off idle.

**After the clean** (9/11, stop 7, bonnet open, neutral, oil 101 °C;
album 12:06:57, 112 s at idle, and 12:09:20, 62 s, 13 s at idle then
about 45 s at **about 1,120 rpm** — not 1,800, the capture says; the
same envelope against the capture's engine speed; *ad-hoc script, not
kept*): **the once-per-cycle rhythm is still there, as strong** —
its amplitude at the camshaft's frequency **7.8 times the envelope
spectrum's median at idle and 8.2 at 1,120 rpm**, against **4.1–10.7**
in the eight videos of the clean at 1,770–2,060 rpm by the same
measure. **It is there at idle too**, which the clean's recordings did
not test. **The idle video moves the phone along the top of the plenum,
A-B-C-D twice** (read off the frames; the last place beside the throttle
body, as he described cylinder 4 at the clean's dictaphone recording,
so *reasoned* 1-2-3-4): the rhythm 10–17 times the median at every
place and the level within 2 dB — **no place louder**. The plenum sits
over the cam cover, so the phone was not on it (*reasoned*). **Read**
(*reasoned*): the tick did not go with the clean, which is a part's
(H1's lifter, H2's port) or one cylinder's steady difference in burn
(S1: 4 short and 2 strong were kept), not a deposit's; which cylinder
is still not said — the stethoscope on the cam cover, hot (`plan.md`
9), and at idle is enough now.

**Against the earlier engine-bay recordings at idle** (9/11 evening, *the
owner's question*; every album video with the bonnet open and a clear
firing line; the same measure, engine speed from the sound's own firing
line; *ad-hoc script, not kept*): the once-per-cycle part **7.1** on
15/10 (the vacuum gauge, warm, 3½ min), **1.7 and 4.9** on 14/10 (the
gauge, cold), **3.3–4.2** on 12/10 (the cold exhaust test), **16.4 on
18/10** (cylinder 3 out with its tick, `refuted.md` D10), and **7.8**
after the clean. **So the rhythm is in every recording, at about
today's size, and stood out once — 18/10**; the clean's videos at
1,750–2,150 rpm (4.1–10.7) are not above it either. ⚠ The phone's place
and distance differ from video to video, and with all four cylinders
firing a little unequally (S1's steady pattern) a once-per-cycle
part is expected in any recording; this measure cannot tell a tick
from that. **The owner** (9/11 evening): he heard the tick clearly during
the clean, before it only now and then while driving, and standing it
does not tick much now — nor did it before; **the clean's sound he takes
for an anomaly of the clean itself**, its extra hydrogen and oxygen in
the intake. *Reasoned*: a charge with oxyhydrogen in it burns faster and
peaks harder, so one cylinder's difference becomes louder; the
recordings neither confirm nor refute it. **Whether S22 stays a symptom
is the owner's to decide** (asked 9/11 evening).

**Tests**: the same recording **after the clean**, at the same engine
speed, against these four — a deposit's tick (H13) would change, a
lifter's would not; **the phone close to the cam cover above 1, then
above 4**, the same distance, engine at about 1,800 rpm, for which end
is louder; **the stethoscope above each cylinder, hot** (`plan.md` 9);
and the capture's crank speed at the same moments, which shows one
cylinder's combustion and not a lifter's tick.

**Heard again 9/11 night, standing** (*owner*; `plan.md` 8c's reading
before the swap, coolant 78–95 °C, not filmed): **the valves' ticking at
idle with every load off**, quieter than during the clean; **not with the
A/C on**; less, then probably again, in the loads-off minutes after it.
`IdleHealth` 130–140 loads off against 90–100 with the A/C on the
display at the same time. **Added here at the owner's decision, not
reopened** (it was standing, not in normal driving). *Reasoned*: it
follows the idle's roughness, as the combustion reading above would
have it; a lifter's tick would hardly change with the A/C's few rpm.

### D12. S24 — the coolant reading dropping fast, and P0118 sporadic — closed 12/11/2026
**Closed at the owner's decision, 12/11, to be reopened if it comes
back**: **old engine oil standing round G62's pins**, from the earlier
leak at the back of the head (S10, D5), found and cleaned 11/11 late
night; the drive after it (12/11 night) stored no P0118, read 39–100.5
°C with no step and the plateau back where every capture has it, and
**the sample-to-sample dither of 11/11's warm stop** — in VCDS's 001 and
on the MFD's video — **was gone**: a clean fan cycle, 96–99 °C, with no
reversal. *Reasoned*: the film carried the noise, the 4–6 °C higher
plateau and P0118; the thermostat and the fan are not in it. **It comes
back as the dither** (a step up and back between two 001 samples, or the
MFD's CLT flicking by degrees from second to second) **before any
code** — that reopens it, in `open.md`. 001 stays in the logged drives
(`plan.md` 8f).
**The entry as it stood in `open.md`:**

*Added 11/11 night at the owner's decision.* **On the drive of 8k**
(8k, `idle-log.md` 11/11 night, 21:24–22:29) **the MFD's coolant rose to about 110 °C in
places and fell back fast — once from about 107 to 90 °C within a few
seconds** (*owner*), faster than an engine's coolant cools (*general*).
**The fault memory after it: 16502 / P0118, G62, signal too high,
sporadic** (22:29, `vcds/vcds-step8k-drive-faults-after.txt`; not there
at 21:23) — a signal too high on an NTC sensor is the open-circuit
end, the ECU seeing a very cold engine (*general*).

**What VCDS saw at the warm stop after it** (001, 22:37–22:43,
`vcds-step8k-warmstop-001-033-014.csv`, `…-001-036-014.csv`, about one
sample a second): **99–106.5 °C, rising and falling smoothly in steps
of 1.5 °C over cycles of about a minute**, no jump — the radiator
fan's cycle (S1, *The radiator fan's cycle*), not a dropout. **Against
every capture**: the MFD's coolant is 0x288 b1, the ECU's own reading
(`docs/firmware/can-decoding.md`); **over all 41 `_z1` fixtures it
never read above 102.8 °C**, and at warm stops it cycles between 92–97
and 100.5 (*an ad-hoc script, not kept*). **So 11/11 night read about
6 °C higher than any capture before** — the cycle at 99–106.5 in VCDS,
about 110 on the MFD — as well as dropping fast.

**Read** (*reasoned*): **two things**. The fast drops and P0118 fit **a
contact resistance in G62's circuit** — its connector, its wire or the
sensor: a series resistance on an NTC divider reads colder, and an open
one reads the coldest and stores P0118. The higher plateau is not
explained by it (a contact reads colder, not hotter): **the engine
running hotter** — the coolant's level, the thermostat or the fan — or
the sensor's own curve. *Superseded 12/11: the plateau went with the
oil (below).* *Not known*: whether this car's fan is switched
by the ECU from G62 or by its own switch in the radiator. **The
cluster has no coolant needle** (*owner*: a blue lamp below about
62 °C, a red one when too hot or, flashing, when the coolant is low);
**its own sender**, a separate circuit, reads on 0x420 b4
(`docs/firmware/can-decoding.md`, question 10; 8.6–9.7 °C under the
ECU's on `47`, H21, *A second, on the bus*): a fault in G62's ECU
circuit alone steps their difference, which a capture reads.

**The owner's reading** (11/11 night): **perhaps all linked** — the
idle cell nearer zero takes less fuel away at idle, the mixture burns
better, the idle is calmer. *Reasoned*: it fits the second research's
"a mixture or dilution limit rather than a spark limit" (S1, *How the
weak strokes follow each other*), whichever moved the cell — the
canister or S23's second loop; it is read by setting 032's idle cell
against `IdleHealth` over the next drives (8f), and G62 adds its own
correction on top.

**What it touches**: the ECU corrects fuel, ignition and idle by G62,
so **a warm stop read while G62 reads wrongly is not a clean reading**;
and if the fan follows G62, a fan held on adds electrical load, which
calms the idle (S1, *load*). **8k's record warm stop (`IdleHealth`
25–40, everyday state, oil and coolant 100 °C) was read with that
open; 12/11's stop with G62 sound settled to 34–50 (below)**, so G62
made at most the last few points. Not in the fit tables (*The open hypotheses*).

**Tests**: *done 11/11 late night and 12/11*: the coolant's level,
cold (fine); G62's connector looked at, cold (the oil, below); 001 on
the next logged drive (12/11, below). **Left**: 001 on every logged
drive (`plan.md` 8f) — **the dither** (a step up and back between two
samples) is the early sign, before any code; **a capture on a drive
with the MFD out**, which reads 0x288 and 0x420 b4 far faster than
VCDS — a fault in G62's circuit is a step in their difference, a hotter
engine moves both. **Both codes cleared by the owner after the
session** (11/11 night, 032/055 read first); **on 12/11's drive
neither came back** (P0300 and P0303 did, S3).

**Found, 11/11 late night** (*owner*, the album 23:55–00:13): **the
coolant's level fine, as for weeks**; **old engine oil from the earlier
leak at the back of the head (S10) caked round G62's connector**, the
one place it stayed, and it softens and runs when warm (*owner*).
**Inside, on the sensor's own socket, a film of oil standing round the
pins** (23:55); on the harness side the four contacts bright and clean
but **a brown ring of oil round the purple seal and up the shroud**
(23:56, 23:59). No green, no loose terminal. **Cleaned** with a rag
and contact spray, both halves and the harness round it; the sensor
pulled from its housing to clean it (about 10 ml of coolant lost), its
O-ring whole and greased, back to its stop, the clip in, the connector
latched (00:11). **Read** (*reasoned*): oil between the pins is a leak
path across the NTC's divider that moves with heat — **it fits the
fast drops and P0118 better than a contact did**, which the photographs
do not show. *This added "the higher plateau it does not explain"
until 12/11*: a film is not one fault but a leak between whichever pins
it bridges — **across the sensor's own pair it lowers the resistance
the ECU reads, which an NTC reads as hotter; from a pin at a higher
potential into the signal it raises it, colder, up to P0118**
(*reasoned*; which of G62's four pins is which is not in this
repository). Both directions are open to oil round all four, so the
film can carry the plateau too — and the drive after took both away
(below).

**The first drive after the cleaning, 12/11 night** (001 over 52
minutes, `vcds/vcds-step8n-drive-032-036-001.csv`): **39–100.5 °C, no
step of 3 °C or more, the plateau back at 100.5** as in every capture;
**no P0118**; the sensor dry at 80 °C and after the motorway (*owner*).
**So the oil was it, and the 106.5 of 11/11 was G62 misreading, not a
hotter engine** (*reasoned*, one drive).

**The same sensor sample by sample, before and after** (12/11, a cloud
session; 001's coolant at VCDS's 0.9 s, *an ad-hoc script, not kept*).
**Before**, the warm stop of 11/11 (22:39–22:43,
`vcds-step8k-warmstop-001-036-014.csv`, 281 samples): 99–106.5 °C, **a
step of 1.5 °C in 86 of 280 intervals and 32 reversals** — the reading
**dithering a step up and back from one sample to the next** (100.5 102
100.5 …) on top of the fan's cycle; the stop before it
(`…-001-033-014.csv`, 62 samples) has 21 steps, 10 reversals and **two
steps of 3 °C**. **After**, the stop of 12/11 (01:52–02:00,
`vcds-step8n-stop-014-001-036.csv`, 516 samples): 94.5–99 °C, **24
steps and no reversal at all** — the fan's cycle, 96 → 97.5 → 99 and
back, each level held for tens of samples; the 52-minute drive before
it, 139 steps in 3,481 intervals. **The MFD at 22:33 on 11/11** (the
album, a 72 s video of the display at that stop, read once a second):
CLT 100–106, **flicking by 1–3 °C from one second to the next** (104
106 104 105 104 106), OilTemp a steady 100 — the same dither on 0x288,
where 0x288's step is 0.75 °C (`docs/firmware/can-decoding.md`), so
it is the signal, not the rounding. **Read** (*reasoned*): before the
cleaning G62's reading was noisy at every sample and 4–6 °C high; after
it, quiet and on its old plateau. **The film did all three — the
noise, the plateau, P0118 — and nothing points at the thermostat or
the fan.** A fault still in the circuit would show the dither again
before any code. **The calm stop is not G62's**:
the stop near home on 12/11, the same place and as long, read 90–120
→ **34–50, mostly about 40** with G62 sound (*owner*) — the settling of
a long warm stop, as on `43` and 10/11 evening, not a fan held on.

*Re-read 12/11 (a cloud session, the owner's question)*: the last
paragraph's "the settling of a long warm stop, as on `43` and 10/11
evening" holds for the level alone — **the length and 014 were new**
(`open.md` S1, the warm stops' table, 12/11 night).

### D13. S23 — the new rear probe's signal falls to zero under load, P0137 — closed 12/11/2026
**Closed at the owner's decision, 12/11, to be reopened if P0137 or a
zero at idle or under load comes back**: **the new rear probe's own
fault**. The old rear probe, refitted on the same harness 12/11 after
midnight, read healthy on two drives — 12/11 night (0.575 V at a warm
idle, zero only on the overrun's fuel cut) and the captured drive of
12/11 (`49`; at the long stop 0.59–0.61 V sinking towards 0.2 V as the
old probes always did, never zero) — with **no P0137** and the fault
memory empty before, between and after. The new probe goes back to the
seller and a new one replaces it (`plan.md` 8e) — **superseded 24/11**:
the warranty claim was refused (no company registration number for a
professional fitting), and the same part was bought elsewhere the same
day, due by 29/11 (*the owner*); the harness's broken
terminal and the cracked wires found on 10/11 stay as found and are
mended in 8e with the new probe: both sockets on new VW terminals, the
cracked lengths cut away (*the owner*, 25/11; first written to wait
for 8q). **It comes back as P0137, or 036 at 0.000 V outside the
overrun** — that reopens it, in `open.md`.
**The entry as it stood in `open.md`:**

*Added 10/11 evening at the owner's request.* **On the relearn drive of
10/11** (`47`, `vcds/vcds-step8d-drive-014-032-036-2.csv`, 036 field 1 at
VCDS's ~1 s), the rear probe fitted that morning:

| 10/11 (local) | at idle | under load (the highest in each minute) |
|---|---|---|
| 16:26–16:50, on the road | 0.5–0.6 V at the stops | **0.67–0.76 V** at every high load; 0.00 on every overrun (the fuel cut) |
| 16:51–16:56 | 0.48–0.54 V, flat | 0.59–0.63 V |
| **16:57–17:22** | **sinking, 0.39 → 0.24 V** at every queue stop | **never above 0.44 V**, even at 75–97 % load |
| **17:23–17:28** | — | 0.00–0.41 V, means 0.02–0.12 |
| **17:29 to the stop's end** | **0.000 V**, then 0.03–0.14 at 17:37 | **0.000 V at 93 % load** |

036 field 2 read `neOK` 17:29–17:30, then `OK` again. **The fault memory
after the drive (17:33:27): 16521 / P0137, bank 1 sensor 2, signal too
low, sporadic**. At the stop (17:37, `vcds-step8d-end-probes-030-033-036.csv`):
**the front probe switching 0.06–0.73 V**, 033's correction within
±2.3 %, **the rear 0.03–0.14 V**; 030 111 / 111; **041 25.5 / 22.9 Ω**,
both heaters on. **The owner cleared P0137**; then **034, 046 and 037
under basic settings, all OK** (the album, 17:44–17:48), **037 reading
the rear probe at 0.535 V and 036 at 0.575 V, `OK`** (17:47:45,
17:48:46) — back to normal within minutes of a cooler idle; the fault
memory empty at 17:50 (`vcds-step8d-end-faults-after-cattests.txt`).
The owner will look under the car at the rear probe's lead once it is
cold (`plan.md` 8e).

**What it is** (*reasoned*; the probe's behaviour *general*): a
zirconia probe in the rich gas of full load reads 0.7 V and more, so
**0.000 V at 93 % load is not the gas** — the signal did not reach the
ECU whole: **the signal lead shorted to ground or to its own earth, the
connector, or the new probe failing**. **The ceiling falling from
16:57**, with the idle sinking, reads as the same fault beginning, not
as the mixture. That it came back at a cooler idle points at heat: **a
lead too close to the exhaust**, the new probe's lead tidied by the
owner that morning (`vehicle-history.md`), or the connector. **The old
rear probe's sinking (9/11 night) was a different shape**: it rose back
to 0.6 V at 1,500 rpm and was never zero under load (H11, *The reading
before the swap*). **The switch of 10/11 morning to the front's swing**
(11:54:45, swinging to 0.78 V) **was not this either** — it passed rich
gas.

**What moved with it** (10/11 night, *the owner's question*: anything
in VCDS or on the bus; every 036 sample of `47` against engine speed,
b7, throttle, 014's load, the fuel flow, coolant, oil, the A/C, the
brake, 032 and time, and 30 s idle windows against `IdleHealth` and
the dips; *ad-hoc scripts, not kept*):
- **The A/C lifts it at idle.** Switched on at 17:06:13, the rear probe
  went from 0.28–0.38 to **0.50–0.56 V within 15 s** and held there
  while the compressor ran (b7 23 → 30–50, the fuel 290 → 340–530
  µl/s); switched off at 17:09:39, it slid back over about a minute to
  0.30. Over the A/C-off idles of 16:57–17:22 it leant a little lower
  with a higher coolant (r −0.32), nothing with the fuel or b7. **On 9/11
  night the old rear probe did not rise with the A/C** (H11, *The
  reading before the swap*).
- **The collapse came with the second A/C stretch and the brisk end**:
  the A/C on at 17:22:42, the rear probe's mean 0.27 → 0.10 V in the next
  minute while the drive turned brisk (to 97 % load), 0.000 from 17:29.
- **Nothing with the idle**: over 14 idle windows of 30 s before 17:23
  the rear probe and `IdleHealth` or the dips show no relation worth the
  name (if anything rougher with the probe higher, the opposite of a
  lean idle's prediction).
- **Read** (*reasoned*): a leak from the signal to earth reads more as
  the probe's own resistance rises, and a zirconia probe's resistance
  rises as it cools; **more load means hotter gas at the rear probe**,
  so a leak would pull it down less with the A/C on — as seen — and
  most at a long idle, which is where it sank. A heat-sensitive leak that later
  became a short fits all three phases; so would, on a sound circuit, a
  converter that passes lean gas at idle and less of it under load —
  except that no gas reads 0.000 V at full load. H21 (*A shared
  earth*) and `plan.md` 8g read it.

**Found at the harness, 10/11 evening** (*owner*, the album
21:32–21:36; the probes' leads and connectors under the black cover he
had tucked them into that morning, the old ones having hung loose):
- **On the rear probe's harness side, a blue wire's insulation cracked
  right behind the connector, with a pale green crust on the copper
  showing through** (verdigris, *general*: copper corroding in damp) —
  strands starting to show; perhaps a red wire beside it too (*owner*:
  hard to tell).
- **The rear probe's connector: one pin bent a little, and the pins of
  different colours** — yellow, silvery and copper-coloured — which may
  be oxidation (*owner*); contact spray went in that morning.
- **The front probe's connector did not latch fully** when it was put
  back that morning (*owner*).
- **Which wires** (*owner*, the album 21:49–21:50): the probe's own
  half is numbered 1–4 with **white, white, grey, black**; **the
  cracked blue wire meets the outer white — a heater lead of the rear
  probe**, not its signal. **A second damaged place: a brown wire to the
  front probe, its insulation worn dark and cracked, meeting the front
  probe's grey** — by Bosch's usual colours black the signal, grey the
  signal earth, white the heater (*general*, not read off this probe's
  sheet). Both lie inside the black plastic box the leads are tucked
  into.
- **Read** (*reasoned*): a cracked, corroding wire next to others is
  where a damp leak to a neighbour or to earth would be. **The rear
  probe's heater lead** reaches S23 only through a leak into the
  signal beside it — a heater lead carries 12 V switched, so a damp
  path from it would push the signal up, not down, unless the leak is
  from the heater's earth side; *not known*. **The front probe's
  signal earth** is H21's own mechanism: a resistance or a leak there
  shifts the front reading, most at idle where the heater draws most —
  **the one candidate here for S19's idle cell surviving the swap**.
- **A broken terminal, suspected** (*owner*, 10/11 night; the album
  21:32:45 bears it out): in the rear probe's harness-side socket **one
  outer terminal shows four pieces in a cross where every other
  terminal, in both sockets, shows the two springs of a V** — as if both
  springs had split. A broken spring presses weakly on its pin: a
  contact whose resistance moves with heat and shaking (*general*).
  **It is the cavity that meets the probe's black wire** (*owner*,
  10/11 night) — **the rear probe's signal**, by Bosch's usual colours
  (*general*). The front socket latched fully on the second try
  (*owner*).
- **Read** (*reasoned*): **the likeliest cause of S23.** A weak, broken
  contact on the signal itself explains the reading moving with heat
  and shaking; and **0.000 V exactly** is what the signal reads when it
  is joined to its own earth — the next terminal carries the signal
  earth (the probe's grey), so a loose piece of a split spring touching
  it, or corrosion bridging them, would give it, where an open contact
  would leave the ECU reading its bias, about 0.44 V (*the bias*:
  `plan.md` 8g's evidence). Not proven until the terminal is out.
  **Doubted by the owner, 11/11**: the split looked too symmetrical, as
  if made so, though odd that one socket's terminal had it and the
  other's not; and whether the falling voltage itself can be trusted.
  *Reasoned*: P0137 stored says the ECU's own input saw it, so the low
  reading was real at the ECU, wherever it came from — the probe, the
  spray, the terminal or the wire. **Left open**: 8e postponed to the
  end, 8g dropped (*the owner*); the rear probe watched through 036 at
  VCDS sessions (`plan.md` 8f) — it has no direct hand in the mixture
  (SSP 175), and no probe code was stored before 10/11.
- **The terminals after** (the album 22:18): a turquoise tinge on the
  springs of several terminals in both sockets, not only the broken one
  — verdigris starting, as far as a photograph shows (*reasoned*);
  cleaning does not undo it, new terminals do.
- **The contact spray, a second mechanism** (the research of 11/11):
  **Bosch, Denso and Saab all forbid contact spray or grease on a
  probe's connector** — Bosch: *"ambient air is required for the
  operation of lambda sensors"* (*Lambda sensors* brochure); a probe of
  this kind takes its reference air in along its own lead, between the
  strands and the insulation, and a solvent drawn in with it lowers the
  probe's whole curve, a false lean (*trade press*; the patents call it
  a characteristic shift down). It went into this probe's connector
  that morning: **it fits the sinking phase** — the ceiling falling
  under load from 16:57, back after cooling and the basic settings'
  revs — **and not the exact 0.000 V at 93 % load**, which VW's own
  table reads as the signal joined to earth: the broken terminal
  spring. So both may have acted. Whether these two Bosch parts breathe
  through their connector or only at the probe's own grommet is not
  known from the sources; **the tape over the harness side is not
  expected to starve them** (fabric tape, not a seal) — the rule from now
  on: nothing sprayed or greased into either probe's connector, and the
  probe's own lead and connector never sealed airtight (`plan.md` 8e).
  A rear probe that sinks slowly on a hot drive without reaching zero
  would point at the spray or the air; a zero at the terminal.
- **Why on 10/11** (*owner*, 10/11 night): that morning he tucked the
  new probes' spare lead into the box with the harness, where the old
  probes' leads had hung outside — so the wires were pressed together
  there for the first time, the cracked ones included. *Reasoned*:
  pressure that closes a crack against a neighbour, warmed by the
  drive, fits a fault that appeared on the first long drive after it
  and went at a cooler idle; S19's idle cell, older than that, would
  need the front signal earth to have been poor before.
- **The harness runs up through the engine bay into the cabin to the
  ECU, with no earth point on the way** (*owner*, 10/11 late night): the
  probes' signal earths close inside the ECU, at its plug. The battery
  taken out again that night, so 032 relearns from zero on the
  repaired harness (`plan.md` 8f).
- **The first start after the tape** (11/11 00:05, a cold start after
  about six hours, idling only; `vcds/vcds-harness-taped-cold-030-033-036.csv`,
  the album 00:06 and 00:10): the front probe read lean (0.015–0.025 V)
  through the secondary air's first 100 s, then switched 0.08–0.78 V
  with its correction within −5.5 to +2.3 %; **the rear probe at 0.425–
  0.44 V while its heater warmed (`vyp.` to 135 s), then rising flat
  to 0.535–0.575 V by 160–220 s — the healthy shape — and from 222 s
  moving between 0.31 and 0.61 V with the front's swing**, never under
  0.3 V; 030 111 for the front, 010 / 110 for the rear (ready, its
  heater cycling, its regulation not yet on — it read 111 at the hot
  stop of 10/11). **No zero** — no sign of S23 cold. 032 0.0 / 0.0
  (reset), 055 −1.12 / 0.00 g/s at 830 rpm; `IdleHealth` **64** on
  the MFD at 1–2 minutes (*owner*: about 70 with the secondary air,
  rising after), `Misfires` 1. **Not an exception**: every captured cold start
  reads calmer in its first two minutes than after — 58–98 at 60–120 s,
  then 110–160 at 2–5 minutes (`18`–`44`, coolant 10–27 °C; *ad-hoc
  script, not kept*) — the window H11, *The idle without the lambda
  loop*, already describes. The rear probe joining the front's
  swing on a converter a few minutes from cold is what a store not yet
  working gives (*reasoned*); the hot drives decide S23.
- **Taped by the owner the same night**, everything he could see
  (`plan.md` 8e), so the drives after are a before-and-after test: S23
  coming back or not, and where 032 relearns (`plan.md` 8f). A front
  connector not latched would let the front probe's contacts move —
  for H21 at the front, and for nothing measured yet.

**Does the rear probe touch the mixture** (*the owner's question*, 10/11
night): **a little and slowly, yes** — this ECU runs a second loop on
it, which shifts where the front probe's loop sits (SSP 175, the
second loop; 037 field 3, ±1200 ms, `vcds.md`), within limits; and it
is what the converter's and its own diagnosis read, so it can set a
code and in time the lamp (P0137 was stored sporadic and lit nothing;
the lamp stayed out on the bus while the engine ran). **So 032's end
value on 10/11 is likely bent by S23** (*reasoned*): the idle cell
reached −6.3 % at 16:58, as the fault began, and came back to −3.9 %
over 17:10–17:24 while the rear probe lay low — the second loop asking
for fuel, the cell following; **−6.3 % is the cleaner reading of the
relearn**, −3.9 % not.

**What it touches**: **H11's mark 1 on 10/11** (the end value, above);
**H11's mark 2 from 16:57 on 10/11** (unreadable)
and **the warm stop at the end**, run with the ECU seeing a lean rear
probe — how far the rear loop moves the front's set point at idle on
this ECU is *not known*. **Not the idle**: the idle was as rough before
16:57, with the rear probe flat, as after (H11, *The relearn drive*).
**In the fit tables since H21** (the probes' wiring, added at the owner's
request the same evening): ✔ there, — everywhere else; the look under
the car and at the sockets settles it.

**Back, and steady, 11/11 night** (8k, `idle-log.md` 11/11 night; the first hot drive
since the tape): **P0137 stored before the drive** (21:17, sporadic,
from a drive since the clear of 10/11 17:50; `vcds/vcds-step8k-precold-faults-before.txt`),
cleared by the owner; **stored again on the drive and present at its
end** (22:29, 35-00, no "sporadic"; `vcds-step8k-drive-faults-after.txt`).
**At the warm stop after it, 036 read 0.000 V for all four minutes**
(22:39–22:43, oil and coolant about 100 °C, the everyday state; its
result `OK` and `neOK` by turns; `vcds-step8k-warmstop-001-036-014.csv`)
— **zero at idle too now**, where 10/11 had it only under load and
then at the stop's end. **The tape did not cure it**, and a warm
engine now holds it: the broken terminal, the wire or the part
(*reasoned*). **The new probe or the harness** — the old rear probe
back in for a drive tells them apart, if it is still to be had (the
owner thinks he threw it out); otherwise the signal wire's continuity
and its leak to earth, cold, from the probe's connector to the ECU's
pin while the lead is flexed (`plan.md` 8e). Not measured running: no
one under the car with the engine on, and the pins not probed (*the
owner*, 11/11). **What it bends**: 032's idle cell, by the second loop
(above) — 8k's idle cell is read with that in mind.

**Both rear probes measured cold, 12/11 just after midnight** (*owner*,
a multimeter on the probe's own four pins, out of the car): **the new
one 8.3 Ω across the two whites (the heater), every other pair and
every pin to the body open**; **the old one 9.2 Ω, the rest open**. So
**no short between the new probe's signal and its signal earth cold** —
not the 0.000 V by itself; a fault that opens only hot cannot be seen
this way. Both tips dark grey and dry (the album 00:29). **The old rear
probe refitted the same night**, to tell the part
from the harness: **zero again with the old probe → the harness**
(the broken terminal, the wire); **no zero → the new probe**, back to
the seller.

**The drive on the old rear probe, 12/11 night** (`vcds/vcds-step8n-drive-032-036-001.csv`,
52 minutes with a brisk motorway stretch, then a warm stop): **036 at
a warm idle a median 0.575 V** — the healthy level behind a converter,
not rich; **zero only in 48 short stretches, the longest 31 s, every one
at 1,100–5,300 rpm** — the overrun's fuel cut; **never at idle or under
load, and no P0137**. **So the new rear probe was the fault**, not the
harness (*the owner's decision*: it goes back to the seller and a new
one replaces it). The broken terminal and the cracked wires stay as
found (`plan.md` 8e). **At long warm stops the old probe sinks**
(`vcds-step8n-stop-014-001-036.csv`; 12/11's `vcds-step6w-stop-014-032-036.csv`;
read 12/11): at 12/11 night's stop a median 0.14 V (0.085–0.65); at
the captured stop of 12/11 0.59–0.61 V for eight minutes with short
drops to 0.09–0.1 V, the drops growing, a median 0.19 V from 11:31 —
**the sinking at idle the old probes showed on 9/11 night** (H11, *The
reading before the swap*), never at zero and no P0137.

### D14. S21 — P0440 stored and the engine lamp lit, the evaporative system — closed 15/11/2026

**Closed at the owner's decision, 15/11, to be reopened if P0440 comes
back or the tank lets out a strong overpressure at the filler cap on a
hot day**: **the canister had been bypassed** by an earlier owner, the
tank's line joined straight to N80's (found 11/11, below), so the tank
was sealed whenever N80 was shut — the summer overpressure — and the
ECU's flow check found too little answer when it opened N80 in winter —
P0440, 1/2018 and 6/11. **Repaired**: the canister plumbed back 11/11
(sound, it passes everywhere), the old N80 replaced 14/11 (Bosch
`0 280 142 353`, `vehicle-history.md`). **Since**: no P0440 on any
reading from 6/11 to 15/11; basic setting 070 `TEV OK` on 14/11 (the
valve to 23.4 %, the lambda controller −7.8 %, 0.24 g/s); **the ECU ran
the check itself on 15/11 and passed it** (`TEV OK`, +7.8 %, 0.08 g/s;
`open.md` S1, *The second drive on the new N80*); no hiss at the cap
at a warm stop on 15/11 (one cool day). ⚠ The summer overpressure has
not met a summer since the repair. What the trims made of the purge
path (the idle cell, the part-load cell) stays with S19 and H16 in
`open.md`. The entry as it stood in `open.md` until the close:

*Added 6/11 at the owner's request.* **On the drive home of 6/11 the
engine lamp came on, steady**, the first time in years; oil at 90 °C,
the idle "relatively OK" (*owner*). **The fault memory read that
evening** (`photos/vcds-faults-2026-11-06.jpg`): one code, **16824 /
P0440, evaporative emission system, 35-10, malfunction, sporadic**. 032
and 055 were read before the owner cleared it by hand
(`photos/vcds-adaptations-2026-11-06.jpg`; S19). **The same code as
1/2018** (`vehicle-history.md`, *Fault memory*), never repaired and not
stored on any reading since, until now.

**What was ruled out at once** (*owner*, 6/11): **no fill on 5/11 or
6/11**, so not a filler cap left loose after a fill; **the hoses around
N80 not touched** in 5/11's work at the injector connectors and the
gasket's edge (`idle-log.md`).

**What sets it is not known.** These files hold no description of how
this ECU checks the system; block 070 opens N80 and reads the lambda
(`refuted.md` A6), but whether the ECU runs a check of its own while
driving, and what fails it, is not in `vcds.md`. The fault memory keeps
no freeze frame (S19), so when in the drive it was stored is known only
by the lamp. **A steady lamp** is the ECU flagging an emissions fault,
not the flashing misfire lamp of the standing items (*general*);
**sporadic** says the fault was not present when it was read (*general*,
VCDS's status). The ordinary causes of P0440 are N80 sticking or not
sealing, a cracked or loose hose, the canister, and the filler cap
(*general*).

**Read with H16** (*reasoned*): N80 passed "really little" air at rest
on 25/10, and P0440 of 2018 was already that hypothesis's history; the
code back is the first sign of the evaporative system that is a fault
code and not an inference from the trims. **Not the idle**: the same
drive, at a warm stop, read `IdleHealth` **73**, `Misfires` **6**,
MisfAvg **8.6** (S1; the A/C off, the blower on 1), in the range of the
days before. **Read by what follows**: the code back after the clearing
says a standing fault, not back says a one-off; the fault memory is read
on 9/11 anyway (`plan.md` 8). **Read 9/11 at every phase: no P0440**,
only the cut's codes (`vcds/vcds-step8-faults.txt`).

**Read 11/11, with P0172 and every recent code** (*the owner's
question*: one cause, or only the car driven more? the research of
11/11; scripts not kept). **Of eleven codes since August three came by
themselves** — P0303 (18/10), P0172 (23–24/10), P0440 (6/11); P0411 and
P0137 follow found faults (the torn secondary-air hose, the rear
probe's harness), the rest were provoked (cuts, a hose pulled, the
stick on the pedal). **The car is driven far more**: about 75 km a day
since 23/10 against 2–14 km a day in every year since 2018; the one
period like it, 9/2017–2/2018 (about 68 km a day), holds the first
P0440. *Reasoned*: the purge check runs at every warm idle, so a system
near its threshold shows a sporadic code more often the more the car is
driven — **it explains P0440 coming back well, P0172 less** (5/2019 came
in a year of little use). **How the check works** (VW's manual for the
2.0 in the Golf IV; Bosch patents US5243853, US5604305): with no leak
detection pump it is a flow check — at a warm idle without load N80 is
opened and the lambda correction and the idle air watched; too little
answer is the fault, and a load on the idle weakens the answer. **One
part fits both codes**: VW's fault table for this engine names N80
under 16556 and 16824 alike, and a valve that leaks a little while
closed would feed vapour the idle trim takes up (rich) and leave
little to answer when opened (P0440) (*reasoned*). **Against or not
shown**: the canister cut off on 25/10 left the idle cell as it was
(*the tank's line, in truth: the canister was found bypassed 11/11*)
(cold only); out of the car N80 hardly passed air — by mouth, about 0.1–
0.19 bar at most against 0.6–0.7 bar of vacuum across it at idle, so
weak; P0440 not back on 9/11; and neither explains the positive
part-load cell. **Separate causes fit as well**: P0172 from the
regulator's cracked vacuum hose found in its window, P0440 from N80, its
line or the canister's vent. **The car's own data**: no step in 032 at
any fill (none larger than one VCDS step); live 001 at a warm idle
−1.6 to +0.6 % in every session; the warm idle's fuel flow on 0x480 no
different with the tank full or low beyond about 3 %; both codes of 2026
in the bottom third of a tank (two cases). **The one odd record is 24/10
night** (`41`, P0172 still stored, its adaptation in force): +20.5 %
while warming, against −2.6 to +6.2 % in nine other cold sessions — the
stored cell was taking away fuel the engine no longer needed, so
P0172's rich source was passing and gone at a cold idle, when nothing
is purged. The test left is `plan.md` 8a's: 032 before and after the
new one (the old valve under the gauge declined 11/11, *the owner*) —
**14/11, the first drive: −9.4 / +7.8 % before, −8.6 / +7.8 % after;
15/11, the gentle second: −9.4 / +5.5 %** — the idle cell not moved
by the valve (H16, *What decides it*).
⚠ 0x288 b2 bit 5 (*not looked into* in `docs/firmware/can-decoding.md`)
is set in the captures with the lamp lit and clear in `41` with P0172
stored — perhaps the ECU's lamp request; not decoded, nothing rests on
it.
**The canister itself** (*the owner's question*, 11/11; *reasoned*,
*general*): never replaced, so its charcoal is the original. A canister
that holds less with age gives less to purge, so the ECU's check sees
a smaller answer when it opens N80 — **P0440 without a faulty valve**,
likelier in the cold when the tank gives little vapour (both P0440s,
1/2018 and 6/11, came in winter) — **but it would not give P0172**,
which a canister flooded with liquid would (rich purge, and granules
into N80). Its signs: a fuel smell near it when the tank is warm,
granules rattling or in its hoses (none on 6/11, `idle-log.md`), a
crack, a vent blocked by dirt or a stone. Looked at and blown through before N80 is changed
(`plan.md` 8j, 11/11); replaced only if P0440 comes back with the new valve.
**The cap opened at a warm stop in November: no hiss** (*owner*,
15/11, at `52`'s stop, at about 11:23; the tank near full after
14/11's fill, about 10–13 °C outside by the intake air on the road;
if it was at about 11:23 the ECU was purging, the valve 20 % open —
S1, *The second drive on the new N80*). One cool day with the purge
running; `plan.md` 8m's hot day is still the check. **Not a symptom**
(*the owner's decision*, 15/11).

**The tank under pressure at the filler cap** (*owner*, 11/11, from
past summers): in summer, a hot one above all, **every time the fuel
filler cap is opened the tank lets out an overpressure, clearly more
than a faint psst** — pressure, not a vacuum; whether his other cars
do it he is not sure. *General*: a sealed tank that breathes only
through the canister builds some pressure in heat, and a short puff is
common; whether this car has a valve that holds a pressure on purpose
is not in these files. *Reasoned*: a strong one says the tank's path
to the canister passes vapour too slowly — the valve at the tank or
the filler neck, or the line kinked or blocked — so the canister gets
less to purge and the ECU's check a smaller answer (fits P0440);
against, both P0440s came in winter, when there is little vapour
anyway, and it would not give P0172. A vacuum would have named the
canister's vent; it is not that. Not N80 (H16), which sits after the
canister. Heard with the old cap; the new one (about early 10/2026) has
not met a summer. Tested in `plan.md` 8j: the tank's line off at the
canister before the cap is opened, and how it takes air.
*Explained the same evening by the finding below.*

**11/11 evening: the canister is not in the circuit** (*owner*, at the
car, the right rear wheel arch, the liner off; the album, 17:02–17:27).
**The line from the tank is joined straight to the line to N80**: the
thick cream hose from the valve at the top of the filler neck (white
body, black rubber top, *owner*) goes into a black rubber elbow, held by
a worm clamp, and on into the thin cream line printed `1C0 201 …` that
runs forward to the engine; **the canister's port on top stands open,
nothing on it**, a small hole beside it (the album, 17:18:22). The owner
sees only two ports on it. **When and by whom not known** — not done in
his time by his own account, so an earlier owner's, perhaps when the
tank was replaced (`vehicle-history.md`; *reasoned*), perhaps for a
leaking canister, as the fuel filter was once only taped (*owner*).
Dried white runs down the canister's side; what they are, not known.
Its number, read off it out of the car: **`1HM 201 801 B`** on its end,
the housing `171 201 813` (the album, 18:06–18:23); no longer sold
under that number by the owner's search. **Out of the car** (*owner*,
the borescope): nothing rattles; inside the ports a plastic grid and
spring plate, whole and dry to the eye. **Sound**: the line across its
top is **a seam from manufacture**, not a crack — two halves joined,
as the owner reads it off the part (a parting line or a weld) — cleaned and
photographed close (the album, 18:55), it runs straight on along both
ports and through the moulding's gate mark; and **with both top ports
closed nothing passes when blown in at the vent** (*owner*). Both ports
whole, the small one a barbed nipple. *For about an hour this said "its
top is cracked across, the small port broken short", from an end-on
photograph; the owner doubted it and the close-ups settled it.*
**What it means** (*reasoned*, from how
the system works, *general*): the tank's vapour reaches N80 **with no
charcoal and no opening to the air** between. So **the tank is sealed
whenever N80 is closed** — the summer overpressure at the cap above —
and **each time N80 opens, the intake draws raw tank vapour**, rich
when the fuel is warm and hardly anything when it is cold, instead of
air drawn through the charcoal. That fits **P0440 in winter** (both
of them: the check opens N80 and little answers), and it **takes back
"it would not give P0172"** above: in warm weather each purge is
straight vapour the trim has to take away. The negative idle cell
(S19) is a candidate for it only warm — 25/10's test, which closed the
line at N80, was cold (H16, *corrected*). **The test is the repair**:
the canister plumbed back (`plan.md` 8j), then 032 and item 6's warm
stops against the readings before.
**The same evening, the parts around it** (*owner*): the line to the
engine free (passes with N80 off it; with N80 on, nothing — the valve
seals closed, as on 6/11). **The valve at the top of the filler neck,
VW `1C0 201 756`** (the album, 17:45:43): **by mouth nothing passes
either way unless it is moved**. What it is, is not in these files; a
valve there is commonly a gravity or roll-over valve, open upright and
closing when tilted or flooded (*general*) — held in the hand it may
simply have been tilted. **If it is closed upright**, it seals the tank
on its own and starves the purge whatever the canister: the summer
overpressure and P0440 both, a second time over (*reasoned*). Its test:
blown through held exactly as fitted (`plan.md` 8j). **Done 11/11
evening** (*owner*; the number read clear, the album 18:31:11): **held as it
sits on the car it passes; upside down nothing passes either way unless
it is shaken** (*owner*). A gravity or roll-over valve, working: closed
when inverted or flooded, so that liquid fuel cannot reach the canister
(its neighbours in VW's numbering, `… 201 751`/`752`, are sold as
gravity valves, *general*). **Not the cause**: the summer overpressure is
the bypass alone. *This said "stuck" for a quarter of an hour: the first
test had held it upside down.* **The canister blown through** (*owner*,
11/11): in at either top port, out at the other; with that one closed,
out at the vent at the bottom, a little harder — **it passes everywhere**.
Why it was bypassed is not known: the canister shows no fault; the
owner's guesses — at the same time as the leaking fuel filter was
taped, or a cracked rubber piece at one port joined straight across
rather than replaced (11/11) — cannot be checked.

**The first drive on the canister, 11/11 night** (8k, `idle-log.md` 11/11 night; 032
logged over 65 minutes, `vcds/vcds-step8k-*`): 032 read **−7.0 /
+7.0 %** before it (21:17, the bypass's last value), was reset by the
clear of P0137, and **relearnt from zero to −3.9 / +2.3 % by the end
of the drive, −3.1 / +2.3 after the long warm stop** (22:49;
`vcds-step8k-end-adaptations-032-055.csv`) — against **−6.3 / +6.3
within 37 minutes and −3.9 / +7.0 at the end** on 10/11's relearn,
with the bypass. **Read** (*reasoned*): **the part-load cell is the
reading** — it learnt +3.9 early, touched +6.3 once, and sat at +2.3
for the last half hour, where it held +6.3 to +7.0 with the bypass;
part load is where the purge flows, and S23's second loop (S23, *Does
the rear probe touch the mixture*) would push it up, not down. **The
idle cell is not clean**: P0137 stored on this drive and the rear
probe at zero at the stop after it (036 was not logged on the road),
which pulls the idle cell towards zero as on 10/11. **The second
drive, 12/11 night, on the old rear probe** (healthy, no P0137;
`vcds/vcds-step8n-*`), relearnt from zero again to **−5.5 / +2.3 %**:
**the part-load cell +2.3 on both drives — the canister's**; the idle
cell back near the bypass's −6 to −7, **so the idle side was S23's and
the canister did not move it**.
**The third and fourth drives, 12/11** (032 reset by the clear after
the second): a 40-minute MFD drive that morning, then the captured
brisk drive (`49`, `vcds/vcds-step6w-*`): **−14.8 / +2.3 % after the
first, −7.0 / +8.6 after the second**, 055 −0.84 → −0.98 g/s, no code.
**The part-load cell is not the canister's after all**: +2.3 on three
drives, +8.6 after the fourth, with its five full-throttle pulls
(*reasoned*: the cell learns where the
drive spends its part load, and a purge gas that changes with how hot
and how full the canister is moves it with the drive; H16, *Read 12/11,
the captured stop*). The owner's reading: the canister emptied by the
brisk drive (*owner*, 12/11; *reasoned*, not measured).

### D15. S16 — a tick in neutral, cold, with the clutch pedal up — closed 2/12/2026

**Closed at the owner's decision, 2/12**: never pursued since 12/10, and
shown not to touch the idle (the idle graded the same with the pedal up
and down, `open.md` S30, H12 until 2/12). **Heard again and taken further → it
reopens.** The entry as it stood in `open.md`:

*Owner*, 12/10: a regular tick at a cold idle in neutral, **gone with the
pedal down** — the gearbox side. **Not pursued** (*owner's decision*): the
idle graded the same pedal up and down (H12). Out of the fit tables.
*Reasoned* (6/11): gearbox rattle in neutral is excited by the crank's
unevenness at idle, so the tick could be S1 heard through the gearbox.

### D16. S25 — the supply sags at idle under load, the MFD down to 12.1 V — closed 8/12/2026

**Closed at the owner's decision, 8/12**, after the new alternator
(fitted at Step 1, 8/12). **What was seen** (*owner*, 27/11): on the
MFD at idle with more consumers on, sometimes only 12.1 V.
**The readings that close it** (a multimeter on the battery's posts,
warm idle, *owner*; `63`): with the headlights, the rear window heater
and the blower **13.56 V** (26/9, the old alternator: 12.72); with every
consumer at its maximum, the A/C and both seat heaters included,
**12.78 V** — **as before**: the same full state on 7/12 read 12.5 on
the MFD, which was calibrated against the battery on 15/11 but reads
0.3–0.4 V under it under a heavy load (11.7 against 12.12 with main
beam, 15/11; 12.4 against 12.68, 27/11), so about 12.8–12.9 V at the
battery (*reasoned*; *the owner's remark*, 8/12 evening), and 27/11's
every load but the A/C 12.68 V; VCDS 004 under that load **11.83–12.39 V**, as 7/12's 12.18
— so with everything on the ECU's own supply at idle is where it was,
and the MFD would still read about 12.1–12.7 (0.3 V over 004, 27/11,
7/12). The new machine charges at idle under the usual loads where the
old did not; that it does not keep up with everything on at idle speed
was read as possibly this alternator size's normal (*reasoned*, 27/11).
**What stays open elsewhere:** 004's gap of about 0.5 V under the
battery with every consumer on — H22 and `lambda-adaptation.md` M3, the
earth by the ECU (`plan.md` Step 2) and the supply branch (8af). Its
column in the fit tables (✔ for H22, ~ for H4) went with it. The full
entry, every reading since 26/9: `git show dd9fb38:docs/engine-health/open.md`,
the heading *S25*. **Seen again with the usual loads → it reopens.**
**Since** (*owner*, 11/12 evening): **14.5 V on the MFD** at a warm
idle after the drive home with every consumer off — never seen on the
display before; within a regulator's usual 14.0–14.8 V, which a cold
battery pushes up (*general*). Not a symptom (the owner).

### D17. S26 — a loud squeal from the engine bay now and then, the accessory drive — closed 10/12/2026 (reopened 11/12/2026, `open.md` S26)

**Reopened 11/12** at the owner's decision: heard again at a warm idle
after a short drive, three days after Step 1. The entry below is as it
stood at its closing.

**Closed at the owner's decision, 10/12**, after Step 1 (8/12: the
ribbed belt, the alternator, the water pump and the timing belt's
tensioner and idler renewed). **What was heard** (*owner*, 28/11): from
time to time a loud squeal from the engine bay, "as if something with
dragging bearings had started turning", standing and driving, often
after the A/C was switched on but not only then. **Recorded once**
(1/12, from the cabin, warm idle): a pure tone at about 600 Hz with its
harmonics, its pitch not following the engine, stopping within a
quarter of a second — read as the ribbed belt slipping by stick-slip,
not a bearing (*reasoned*). **What closes it** (*owner*): not heard on
the drive after Step 1 (`63`–`64`, the A/C on once), nor on the two
drives of 9/12, nor on Step 2's captured drive (`66`, 10/12) — the
squeal heard before is gone. **Which part it was is not known**: the
owner allows the pump or the alternator itself as well as the belt; all
three were renewed together. It stood outside the fit tables (no
hypothesis here is of the belt or its pulleys), so no column goes. The
full entry: `git show 2754a61:docs/engine-health/open.md`, the heading
*S26*. **Heard again → it reopens**, and then the compressor, the
steering pump and the ribbed belt's tensioner are what is left.

### D9. "A higher idle quiets the misfires" — measured, 12/10/2026
The specified idle raised from 780 to 830 rpm, the ECU's limit (VW's
procedure, login 01283): 014 kept counting and `IdleHealth` rose slightly with
engine speed. Put back the same day.
