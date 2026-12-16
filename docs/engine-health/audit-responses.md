# Engine health — responses to the independent audit

**The register of Claude's response to every finding of the independent
audit.** The reviews themselves are in `docs/audit/engine-health/`, which
belongs to the auditor alone and is never edited from this side
(`CLAUDE.md`, *Independent audit*). Each finding gets one entry under its
ID: the verdict — **accepted**, **disputed** or **open** — what was run to
check it and what it gave, and where an accepted finding was applied. The
maintainer decides; a disputed finding keeps both views until he does.
**Permanent**: entries are corrected where they stand, never deleted.

| finding | verdict | date | applied in |
|---|---|---|---|
| A001.1 | accepted | 15/12/2026 | `plan.md` Part 2, *The choice after `fuel134`*, *How the terms and the command are read* |
| A001.2 | accepted | 15/12/2026 | the same paragraph |
| A001, the closing note (five-minute rule) | accepted | 15/12/2026 | the same paragraph; `tools/cylscan.py --minutes`, `tools/test_cylscan.py` |
| A002.1 | accepted | 15/12/2026 | `open.md` *Where it stands*, S1 *`fuel134b` read*; `idle-log.md` 15/12 evening |
| A002.2 | accepted | 15/12/2026 | `open.md` *Where it stands*, S1; `plan.md` Part 2 *`fuel134b` read*; `idle-log.md` 15/12 evening |
| A003.1 | accepted in part; the order the owner's | 15/12/2026 | `plan.md` Part 1 *Next*, *Meanwhile*, *Then … 8 steps*; Part 2 *`fuel134-adv4`*; `open.md` *Where it stands*, *Next*; `ecu/m59img.py` recipe `fuel134-adv4` |
| A004.1 | accepted | 15/12/2026 | `open.md` *Where it stands*, *Next*, S1 *The swing measured*; `plan.md` *Meanwhile* item 4, *The spark on top, read again*, *`fuel134-adv4`*; `tools/swingscan.py` |
| A005.1 | accepted | 16/12/2026 | `open.md` *Where it stands*, S3 *`81` in the low state*, *The depth of a weak stroke and whether 014 counts it*, *What 014 counts, by cylinder*; `plan.md` Part 2 *Read*; `idle-log.md` 15/12 night; `vcds.md` (014's recognition); `tools/changecheck.py` `cover014`, `tools/test_changecheck.py`, `captures.csv` |
| A005.2 | accepted | 16/12/2026 | `open.md` *Where it stands*, S1 *`fuel134-adv8` read*; `plan.md` Part 2 *Read*; `idle-log.md` 15/12 night |

---

## A001 — Can the planned test recognize an improvement? (`fuel134b` against `79`)

Review of 15/12/2026 at `541c4ee6`; read at `main` `1c77829`, where
`tools/changecheck.py`'s `noise()`, `compare()` and `outcome()` and the
`79` rows of `captures.csv` and `cylinders-share.csv` are unchanged since
the reviewed revision. No capture after `79` exists yet, so nothing was
read before this response.

### A001.1 — Separate the practical limits from the noise test: **accepted**

**Checked** independently of the review's script: a synthetic capture 80
(the event set, one figure filled) appended to `captures.csv`'s rows up to
`79` and passed through the real `changecheck.compare(rows, "80", key,
base=["79"])` and `outcome()`:

| key, trial | z | verdict | |Δ| needed |
|---|---:|---|---:|
| `weak23` 0.00 (expect −) | −0.632 | not shown | 17.406 |
| `weak23` 3.50 (expect −) | −0.230 | not shown | 17.406 |
| `weak14` 3.50 (expect =) | +0.264 | as predicted | 15.508 |
| `d2` −5.00 (expect +) | +0.510 | not shown | 10.556 |

The same numbers as the review's. `weak23`'s noise rests on exactly
`NOISE_PAIRS` = 5 unchanged pairs (after `29`, `30`, `57`, `58`, `61`:
5.87, 5.23, 7.22, 12.41, 3.05; median 5.87), against a largest possible
fall of 5.50 from `79`: a fall of pair 2/3 **cannot** be shown by one
drive, and `weak14=` holds for any value under about 17, so "as
predicted" there means no movement detected, not the limit of 3 met.
The gap in the decision rule is real: 134 is kept only when every term
is met, 136 needs 3 to swell, 138 needs 2 under −10 % — 2 recovered, 3
calm and a missed term (pair 1/4, the grade, the seat) falls through.

**Applied**: the predictions and their `--expect` unchanged; the
figure, the term and the noise verdict reported apart; the pairs read on
their limits alone; the open case named **undecided**, a repeat drive
discussed with the owner before the result is put down to the fuel; the
noise threshold not retuned. **No tool change**: `check` already prints
the figure beside the verdict, and the limits are per change, written in
`plan.md` — a `--limit` option would only restate them. Weighed and not
done.

### A001.2 — Two baselines for cylinder 2: **accepted**

**Checked**: `cylinders-share.csv` `79` `a2` = −9.32 (`cylshare.py`
panel A: `cylscan.deviation()` over `swellscan.py`'s 30 s windows, the
median window, against the mean of 1, 2 and 4); `captures.csv` `79` `d2`
= −7.69 (`swellscan.py`'s summary: the mean of the named windows'
`d2`, against all four). The prediction's "above −6 % (`79` −9.3
against 1, 2 and 4)" is `a2`; `d2+@H0` scores `d2`. "A long stretch"
had no duration. `cylscan.py --minutes` on `79` (against the four's
mean): 2 under −10 % in minutes 20–29 as printed (−10.0 to −15.0);
*corrected after the closing note below*: unrounded and before the cut,
minutes 21–28 (eight). Before minute 20 never under −10 (worst −9.8 at
minute 6), its dips coming when 3 rose out of a sink.

**Applied**: the −6 % limit read on `a2`, `d2+` reported on `d2`'s own
baseline as its own line; **a long stretch = five consecutive minutes or
more** under −10 % in `cylscan.py --minutes` before the cut — *a
decision*, since nothing measured fixes it: well under `79`'s
eight-minute run before the cut and longer than any dip of 2's outside
it, on the measure `79`'s "−10…−15 %" was read on. *As first written
here*: "longer than the two-minute run at 31–32, half its ten-minute
run" — 31–32 are after the cut and the ten minutes counted a rounded
−9.995 and the cut's minute. Written before any drive on `fuel134b`; the owner's to
overrule.

### A001, the closing note — the five-minute rule on unrounded, uncut minutes: **accepted**

`latest.md` at `e7f82a5` closes A001.1 and A001.2 and adds: compare the
unrounded deviation with −10 % for five consecutive full minutes before
the cut; `cylscan.py` prints −10.04 and −9.96 both as −10.0; exclude any
window crossing the cut.

**Checked**: `_fmt_dev()` formats `%+5.1f`. `deviation()` minute by
minute on `79`'s warm stop (the run `--minutes` reads): minute 20
−9.9948, 21–28 −10.13 to −14.67, 29 −14.97 with 1,445 cut strokes in it,
30 −8.33 with 279, 31–32 −10.38 and −10.20 after the cut (first cut
stroke at 1,745.5 s, 29.1 min). `--minutes` printed both cut minutes
like any other, the cut strokes left out but nothing to say so. **The
note caught an error of this file's**: the "ten minutes (20–29)" above
and in `plan.md` counted the rounded minute 20 and the cut's minute 29;
the run is eight minutes, 21–28. The rule's verdict on `79` is the same
(eight ≥ five).

**Applied**: `plan.md`'s rule reads unrounded values and excludes a
minute marked "cut in it"; `cylscan.py --minutes` now marks such a
minute "cut in it" and says in its help that the figures are rounded;
`test_cylscan.py` pins `79`'s two marked minutes and its eight
unrounded minutes under −10 %. The owner's page brought to the same.

---

## A002 — Drive 80, `fuel134b` (review of 15/12/2026 at `65013956`)

Read at `main` `7e9e8ff` (the review's own commit on top of the
reviewed revision; nothing else changed). The review's replay
(`python3 -I docs/audit/engine-health/A002.py`, output to the
scratchpad) reproduces every figure it quotes; independently, the real
`cylscan.py` (`read`, `idle_runs`, `deviation`, the cut's names) minute
by minute on `79` and `80` gives the same six minutes of 2 under −10 %
on `80` (−11.780 to −18.115) and the same window counts. **The
decision stands**: the rule picks 138 with or without the transition
minute.

### A002.1 — Label the two intervals: **accepted**

**Checked**: whole run, the cut's strokes out, 1 +10.17, 4 +5.61, 3
−6.72, 2 −9.06 %; 4,665.73–6,195.73 s 1 +10.51, 4 +6.05, 3 −8.22, 2
−8.33 %, pairs 37/20,325 and 100/20,326 — the review's numbers. On the
pairs' interval 2 and 3 are nearly level; the documents had quoted the
whole run's four beside the interval's pairs as one scope.
**Applied**: `open.md` *Where it stands* and S1, *`fuel134b` read*, and
`idle-log.md`'s 15/12 evening entry now give both scopes, named.

### A002.2 — Limit the fuel claim; report the states on the repeat: **accepted**

**Checked**: minutes 14–18 3 −12.9, 2 −9.1 %, 3 11 and 2 4 weak
strokes; minutes 20–24 3 +2.1, 2 −17.2 %, 3 0 and 2 6 — the review's
table; the four sum to zero, so 3's +15.0 points are 2's −8.1 and 1's
and 4's −6.9 together. `d2` +0.48 (z +0.09) from `captures.csv`. 2's own
factor is the factory's on both images; its larger relative share at
134 came from the other three lowered. "Not its fuel" said more than one
drive each with unequal time in the states can carry. **Found beside
it**: `79` has the same late state — from about its 20th minute 3 at
−1.5…+2.8 % and 2 at −10.0…−14.7 % for nine minutes — so both drives
end their stop with 3 level and 2 low, and the averages of either
depend on how long that state lasts. **Applied**: `open.md` (*Where it
stands*, *Next*, S1), `plan.md` Part 2 (*`fuel134b` read*) and
`idle-log.md` say that the extra relative fuel did not prevent 2's
sustained weakness, a fuel share not excluded; the repeat's reading in
`plan.md` adds the time in each state, the first sustained crossing and
each cylinder's weak strokes in matching windows on `79`, `80` and the
repeat, beside the unchanged score. The prediction's `--expect` is
unchanged. Kept as Claude's view, for the owner: the late state's 2 is
lower in output, not in weak strokes (pair 2/3 3.8 → 1.5 per 1000), so
the five-minute rule partly reads 3 recovering.

---

## A003 — Spark and lambda test order (review of 15/12/2026 at `56cfc5b`)

Read at `main` `ff808a8` (the review's own commit on top of the
reviewed revision; nothing else changed).

### A003.1 — Isolate the comfort effect of four earlier steps on 138: **accepted in part; the order is the owner's**

**Checked**: `captures.csv` gives the review's figures — `72` the grade
46.8, the slow swing (`hunt_rpm`) 4.676 rpm rms, pair 2/3 9.88; `79`
43.2, 3.756, 5.50. `idle-log.md` records the seat on `72` (+8) as more
unrest than on −8, and no seat at +4 on any image: the comparison does
not settle +4 on 138, as the review says. `tools/weakcontext.py`'s
`SESSIONS` ends at `56`, and `--phase` pools 3 against the other three:
the lean-half figure in `open.md` S1 predates every fuel image.

**The order — not as proposed, by the owner's decision** (15/12 night):
the repeat of `fuel134` alone is left out and 138 goes back with the
spark 4 steps earlier at once (`fuel134-adv4`). Claude's view, kept for
the owner: the review's order is the cleaner experiment — with `79` the
only drive on 138 and `80` showing the weakness move from 3 to 2 inside
one stop, the spark's drive has one baseline and no measure of 138's
own spread. What follows from it is written before the drive
(`plan.md` Part 2, *`fuel134-adv4`*): the drive reads the spark's own
figures (the advance, the air, the fuel, the throttle, the slow swing,
which the series measured per degree) and the seat, **not** whether the
spark moved the fault; a pair, 2's level or 3's floor that moves is
attributed to neither change; if +4 fails, `fuel134.bin` alone goes back
and that drive is the repeat after all.

**Later the same night the owner went further** (15/12 night): 138
stays and the spark goes **8 steps earlier at once** (`fuel134-adv8`),
dropped if the seat dislikes it whatever the grade; the step at 4 is
left out too, so a "no" has no point between to say where the seat
turns (`plan.md` Part 2, *`fuel134-adv8`*). The table above lists
`fuel134-adv4`, written before it. **The spark before any lambda change in the car: accepted** — and nothing of
the loop is found in the code yet.

**The comfort criterion: accepted as written** — the seat's word before
any figure, the queues and the stop apart and the stop again after
minute 20, against `79` at a comparable load; a worse seat rules out +4
even with a better grade; an unmatched late state or load leaves that
part open; the states' durations, the first sustained crossing and
each cylinder's weak strokes in matching windows reported as for `80`
(A002.2), with the advance, the slow swing, the grade, the fuel and both
pairs.

**The lambda follow-up: accepted** — the lean half on `79` and `80` by
state, 2 and 3 apart with counts and denominators, the log mapping,
the alignment and the cut's names checked first, sparse cells left
inconclusive (`plan.md` Part 1, *Meanwhile*, item 4). **Run 15/12
night** (`open.md` S1, *The swing measured*): the log mapping checked
(each fuel image's one 014 033 003 log aligned on engine speed, `79` r
0.88, `80` r 0.69, the offsets 50.6 and 57.0 s), only the run the cut
names used (`cylscan.KNOWN_CUTS`; `79` 33.0 min, `80` 30.8), the state
minute by minute as the lower of 2 and 3. Each stop alone and every
state cell holds 0–11 weak strokes a cylinder and phase:
**inconclusive, as the review expected**. Pooled over `79` and `80`:
all four 4.9 against 1.8 per 1000 (none of 104 shifts as high), 2
3.3 × (one of 104), 3 1.55 × (15 of 104, not shown). Beside it, the
swing itself (a period of 1.2–1.5 s, about ±1.5 %; the three-group
logs sample it every 0.9 s, under its period) and its dose: at most
a third of 3's weak strokes (94 of 272) lie in its lean part on the
original's maps, and a scenario with that part at the middle's rate
gives about 14 % fewer (written "at most about a seventh … lie in its
lean part" until A004.1, which mixed the share with the scenario). **A smaller swing
compared alone: accepted in substance** — one change at a time; its
baseline is the image that stays after the spark step (`fuel134-adv4`
if it passes, `fuel134` if not) rather than 138 with the factory's
spark, since the owner's order puts the spark first. Combining the
swing with a spark change is not planned.

---

## A004 — What the lambda comparison can predict (review of 15/12/2026 at `f951f8e`)

Read at `main` `6f676e9` (the review's own commit on top of the
reviewed revision; nothing else changed).

### A004.1 — Qualify the 14 % estimate and track cylinder 2 separately: **accepted**

**Checked**: the review's arithmetic on the published bins — 3's weak
strokes total **272** (the review estimated 276 from the rounded 34 %),
94 of them at or under −1 % in 5,036 strokes; at the middle's 11.1 per
1000 those bins would hold 55.9, so 38.0 fewer, **14.0 %** of 272
(`swingscan.scenario`, `tools/test_swingscan.py` pins it). 2's
lean/rich ratio against 3's on `79`–`80` pooled (15/1,896 and 5/2,052
against 10/1,898 and 7/2,059): **z +1.04** on the log scale with
Poisson errors (`swingscan.ratio_z`) — the separate shifted controls
did not test the difference, as the review says, and the difference is
not shown. **The wording was wrong**: `open.md` called the 14 % "the
ceiling of anything the loop can do", and *Where it stands*, *Next*,
`plan.md` and the A003.1 entry said "at most about a seventh … lie in
its lean part", mixing the observed share (a third) with the scenario.
A changed controller can move the other bins' rates too, and a phase
association does not show the engine's answer to a change of the loop.

**Applied**: the 14 %, the 8–9 % (half the swing) and the 15 % (a mean
1 % richer) are written as scenarios for 3 on the original's maps,
conditional on the rate following the controller's value, and as saying
nothing for 2 on the fuel images or for the seat, wherever they stood
(`open.md` *Where it stands*, *Next*, S1 *The swing measured*;
`plan.md` *Meanwhile* item 4 and *The spark on top, read again*; the
A003.1 entry corrected where it stands). The next comparable stop
(`fuel134-adv4`) reports 2 and 3 apart — weak strokes and strokes in
each phase, by the stop's state and by load, on `79`, `80` and the new
drive — beside all four's rates and the seat's word taken before the
scores; sparse cells are left open (`plan.md`, *`fuel134-adv4`*). **The
analysis is kept** as `tools/swingscan.py` (`shape`, `dose`, `phase`;
the bins, the alignment, the state and load splits and the scenario's
arithmetic in its docstring), its pure parts tested; run on the real
data `shape` on the three 001-alone logs and `phase 79 80` give the
published figures exactly, and so does `dose` on `29`–`56` (every bin
and count; the scenario 272, 34.6 %, 14.0 %). The owner's order (138 +4
first, any loop change alone against the image that stays) is unchanged.

---

## A005 — Drive 81 on `fuel134-adv8` (review of 16/12/2026 at `ce0a6c6`)

Read at `main` `34c76c3` (the review's own commit on top of `ce0a6c6`
and the test restructuring `97c6c8d`, which touched no engine-health
tool but `coastscan.py`'s reading of a file). The review's script was
run read-only (`python3 -I docs/audit/engine-health/A005.py`) and
reproduces every figure it quotes; each was then re-derived with the
project's own tools as below. Its opening paragraph (the observation
plan kept; one comparison cannot isolate the spark from the load, the
meter's state or the drive's history; the comfort not shown to be
better combustion) agrees with what `open.md` and `plan.md` say and
needed nothing.

### A005.1 — Report 014's exposure and reconcile the depth sample: **accepted**

**Checked, exposure**: with `changecheck.py`'s own filter (warm standing
idle, the A/C off, `CUT_CLEAR_S` from the cut), 014's recognition was on
for **11.8 of the 27.6 minutes** of `81`'s warm idle it sampled
(43 %); on the long stop alone to 5 s before the padded cut mask,
**656 of 1,561 s (42 %), 45 events, 4.12 a minute on** — the review's
655.96 s, 45 and 4.116 exactly; the published 4.07 is 48 events over
707 s, the 51 s after the reconnection included, as the review says.
`79` and `80` had it on for 1,739 of 1,740 s and 1,549 of 1,549 s of
the same window (1.97 and 2.29 a minute on). **The finding goes
further than the review's table**: run over every capture with 014 at a
warm idle, the coverage is 83–100 % on all but three — `45` (5 %, the
hydrogen clean), **`72` (31 %) and `81` (43 %), the only two images
with the idle's spark 8 steps earlier**. Within `81` the advance does
not tell the two apart (003's median 9° whether recognition is on or
off) and the load only loosely does (014's 24.6 % off against 26.1 %
on; at 24 % it is off in 455 of 459 samples on `81` and on in 64 of 74
on `80`; on `72`'s warm stop off up to 27.5 %); what switches it is
*not known* from these logs. So `81`'s 4.1 a minute is a rate over the
43 % of the stop the ECU judged, conditional on that selection, and
says nothing of the rest — neither extrapolated nor read as zero.

**Checked, the depth sample**: `open.md`'s 1,004 intervals were every
pair of 014 samples in **any** named idle run of the capture (600–1000
rpm in both, recognition on, at least five strokes, no cut within 3 s),
not the warm stop alone as the text said: on `81` 705 in the long stop
before the padded mask, 54 after it, 2 within 5 s of it, and **243 in
the short idles of the drive, none with a rise**; `79`'s 2,373 and
`80`'s 2,613 were built the same way. The engine-speed offset used
(`cylscan.align`) is the header's, 144.53 s, so the alignment was not
at fault. The review's 787 is the long stop before and after the mask
without the engine-speed, stroke-count and count-not-falling filters.
**With one eligibility on all three** — the long stop to 5 s before
the padded mask, the filters above, `cylscan.misfires_014()`'s lag
window, the deepest stroke — a rise:

| | intervals | above −8 rpm | −8…−12 | −12…−18 | −18…−25 |
|---|---|---|---|---|---|
| `79` | 1,890 | 2/977 (0.2 %) | 21/740 (2.8 %) | 28/166 (17 %) | 5/7 |
| `80` | 1,681 | 2/864 (0.2 %) | 20/667 (3.0 %) | 32/138 (23 %) | 5/12 |
| `81` | 705 | 3/394 (0.8 %) | 13/238 (5.5 %) | 25/68 (37 %) | 4/5 |

The deepest stroke of an interval with a rise at a median −12.8,
−12.5, −13.5 rpm, of one without at −7.8, −7.8, −7.4; minute by minute
014's count against the bus's weak strokes r **0.64, 0.48, 0.70** (29,
26, 12 minutes with 20 intervals or more) — **not** the 0.26 / 0.36
against 0.64 published, which came from the mixed windows. The depth
association holds on all three; `81`'s higher rate at −12…−18 rests on
68 intervals in the 42 % of the stop recognition was on, and the last
bin on 5–12. And, as the review says, the deepest stroke of a window
does not identify the cylinder 014 counted.

**Applied**: `open.md` S3's two bullets rewritten on the table above
with the window and the filter named, the coverage beside `81`'s rate
there, in *Where it stands* and in *What 014 counts, by cylinder*;
`plan.md` Part 2's *Read* and `idle-log.md`'s 15/12 night entry
corrected where they stand; `vcds.md` gains the coverage finding beside
`deaktiv.`. **`changecheck.py` gains `cover014`** — recognition's share
of 014's warm-idle time, a circumstance printed beside `misf014` and
never flagged as a move — backfilled into every row of `captures.csv`
by the same `vcds_part()` (no other cell changed), pinned in
`test_changecheck.py`. From now on a drive's 014 rate is quoted with it.

### A005.2 — Distinguish the pre-cut phase sample: **accepted**

**Checked**: `swingscan.py phase 81` reads the whole idle run,
1,770–3,616 s, the 213 s after the cut of 4 and the reconnection
included — the published **2 11/844 lean against 3/870 rich, 3 12/840
against 5/868**. Through the same `capture_series()` and
`weakcontext.phase_bins()`, stopped at the padded mask (3,337.2 s):
**2 10/794 lean, 6/1,809 middle, 3/831 rich (3.49 ×); 3 12/792,
10/1,822, 5/829 (2.51 ×)** — the review's figures. The direction holds
on three and five rich strokes.

**Applied**: the scope is named where the figures stand (`open.md`
*Where it stands* and S1, `plan.md` Part 2, `idle-log.md`), the
pre-cut figures beside the whole run's, both descriptive. Nothing
follows for the lambda loop or the plan.

