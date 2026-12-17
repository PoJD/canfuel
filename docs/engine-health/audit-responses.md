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
| A006.1 | accepted | 16/12/2026 | `open.md` *Where it stands*, S1 *The swing measured*; `plan.md` *Meanwhile*; `tools/swingscan.py command`, `tools/test_swingscan.py` |
| A006.2 | accepted, with four additions | 16/12/2026 | `ecu/README.md` *The lambda controller*; `ecu/m96dis.py`, `ecu/test_m96dis.py`; `vcds.md` (033, the load field); `lambda-adaptation.md` *Where it stands*; `plan.md` *Meanwhile* |
| A006.3 | accepted; the order and any change the owner's | 16/12/2026 | `plan.md` *Meanwhile* and Part 2 *The lambda loop in the code*; `open.md` *Where it stands*, *Next* |
| A007.1 | accepted | 16/12/2026 | `open.md` *Where it stands*, S1 *The ECU's own command, off the bus*; `plan.md` Part 2 *What a smaller swing is for* |
| A007.2 | accepted | 16/12/2026 | `plan.md` Part 1 *`loop1`*, Part 2 *Why the operating point first* |
| A007.3 | accepted | 16/12/2026 | `plan.md` Part 2 *Why the operating point first*, *The three* |
| A007.4 | accepted | 16/12/2026 | `open.md` S1; `tools/swingscan.py command --min-seconds`, `pool_cells()`, `tools/test_swingscan.py`; the A006.1 response marked |
| A007.5 | accepted | 16/12/2026 | `ecu/README.md` *The lambda controller*; `plan.md` Part 2 *The gain's other input* |
| A008.1 | accepted; the rule's wording and its two uncovered cases decided by the owner the same evening | 16/12/2026 | `plan.md` Part 2 *After a change* (the swing), *What a smaller swing is for*, *`alt1`* |
| A008.2 | accepted | 16/12/2026 | `plan.md` Part 2 *After a change* (the swing); `tools/changecheck.py` `needs()`, `NEVER_NEGATIVE`, `tools/test_changecheck.py` |
| A008.3 | accepted | 16/12/2026 | `plan.md` Part 1 *Until then*, Part 2 *Cylinder 2*; `open.md` *Where it stands*, S1 *`loop1` on the same image* |
| A008.4 | accepted | 16/12/2026 | `ecu/README.md` *The altitude factor, the throttle model and the cap*; `plan.md` Part 1 *At the desk*, Part 2 *The throttle model's fit*; `open.md` *Where it stands*, H23 *The low state is the load's cap*; `refuted.md` C38; `roi-plan.md`; `vcds.md` (003); `tools/altfactor.py`, `tools/test_altfactor.py` |
| A008.5 | accepted | 16/12/2026 | `plan.md` Part 2 *`alt1`*; `tools/altfactor.py --direct`, `tools/test_altfactor.py` |
| A008, *Verified scope* ("half the samples") | accepted | 16/12/2026 | `plan.md` Part 2 *Where the idle sits on the gain maps* |
| A009.1 | accepted | 16/12/2026 | `plan.md` Part 1 *Before the write*, Part 2 *How the check is read*; `tools/altfactor.py --check`, `tools/test_altfactor.py` |
| A009.2 | accepted | 16/12/2026 | `tools/altfactor.py` `read()`, `steady()`, `tools/test_altfactor.py`; `plan.md` Part 2 *How the check is read* |
| A009.3 | accepted | 16/12/2026 | `plan.md` Part 1 *Next* item 8, Part 2 *After a change* (the image of both); `open.md` H23 *The rebuild holds*; `tools/altfactor.py` |
| A009.4 | accepted | 16/12/2026 | `plan.md` Part 2 *The transient fuel, before and after*; `ecu/README.md` |
| A009.5 | accepted | 16/12/2026 | `tools/swingscan.py shape --standing`, `--from`, `--to`, `tools/test_swingscan.py`; `plan.md` Part 2 *After a change* |
| A009.6 | accepted | 16/12/2026 | `plan.md` Part 2 *What the swing can take*, *After a change* (the swing's rule); `open.md` S1 *`alt1` read* |
| A009.7 | accepted | 16/12/2026 | `plan.md` Part 2 *The order of the rules*, *After a change* |
| A009.8 | accepted | 16/12/2026 | `open.md` S3 *The four fuel drives whole*; `tools/drivescan.py` |
| A010.1 | accepted; the per-pull table in `altfactor.py` not built yet | 17/12/2026 | `open.md` H23 *`alt2` and `alt3` read*, *The pulls after the fit*; `ecu/README.md` *Full throttle on the fitted model* |
| A010.2 | accepted | 17/12/2026 | `plan.md` Part 2 *After a change* (the image of both) |
| A010.3 | accepted | 17/12/2026 | `open.md` S3 *What 014 counts, by cylinder* (`alt2` and `alt3`) |
| A010.4 | accepted | 17/12/2026 | `open.md` S1 *`alt2` and `alt3` read*; `plan.md` Part 2 *The throttle model's fit* (the idle air's line) |
| A010.5 | accepted | 17/12/2026 | `open.md` S1 *`alt2` and `alt3` read*; `lambda-adaptation.md` *The readings* |
| A011.1 | accepted | 17/12/2026 | `tools/cylscan.py` (`RULE_UNTIL`, `NAMED_202`, `Run.name_by_stroke`), `tools/name202.py` (`--bind`, the halves, the wheel's pair), `tools/drivescan.py` (`_name_by_202`), `tools/weakcontext.py` (`align_runs`), `tools/test_cylscan.py`, `tools/test_name202.py`, `tools/test_pairscan.py`; `captures.csv` and `cylinders-share.csv` rows `76`–`85` and both figures; `plan.md` Part 1 *Next*, *202 in place of the cut* (both parts); `open.md` *Naming the cylinder*; `vcds.md` *202, 203, 204* |
| A011.2 | accepted; the second map's weight measured, nil; **"do not raise the cells" declined by the owner the same night — the corner moved onto the pulls' columns** | 17/12/2026 | `plan.md` Part 2 *The spark at the top*; `ecu/README.md` *Full throttle on the fitted model*; `ecu/m59img.py` (`WOT_STEPS`, by row), `ecu/test_m59img.py`; `open.md` *Where it stands*, *Next*, S8, H23 *The pulls after the fit* |
| A011.3 | the facts accepted; **the recommendation to try the spark apart declined by the owner** | 17/12/2026 | `plan.md` Part 1 *Next*, Part 2 *The spark at the top* (*Cylinder 1 at full load*, the rule, *Fuel and spark, decided apart*); `ecu/README.md` (the fuel factor) |
| A011.4 | accepted | 17/12/2026 | `plan.md` Part 1 *Next* (two pulls to 6,300), Part 2 *The spark at the top* (the samples, the bands); `test/fixtures/README.md` (`85`'s offset) |
| A011.5 | accepted | 17/12/2026 | `plan.md` Part 1 *Next* (204 before the stop), Part 2 *Misfire detection's load gate*; `ecu/README.md` *Misfire detection*; `vcds.md` *202, 203, 204*; `test/fixtures/README.md` |
| A011.6 | accepted | 17/12/2026 | `plan.md` Part 2 *`fuel34b`*, "How it is scored" |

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
the loop was found in the code then (found 16/12, A006.2).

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

---

## A006 — Warm idle, common fuel correction and cylinder balance (review of 16/12/2026 at `ff8270b`)

Read at `main` `bc8a4e4` (the review's own commit on top of `9868ab5`;
nothing else changed). Both scripts were run read-only:
`A006.py 79 80 81` reproduces every figure of A006.1 and
`A006_rom.py` on the owner's two images (SHA-256 checked against the
private artifact) passes all its checks. Each was then re-derived
without them, as below: A006.1 by a separate implementation, now
`tools/swingscan.py command`; A006.2 by **a disassembler of our own,
`ecu/m96dis.py`** (the MCS-96 instruction set; the step `plan.md`
*Meanwhile* asked for), every address the review names read in its
listing. Its opening paragraph (keep `81` as the reference; a smaller
swing and a richer mean are different questions) agrees with
`plan.md` and needed nothing.

### A006.1 — Separate the dose association from the result of a change: **accepted**

**Checked, the measure**: 0x480's counter as the ECU's per-injection
command. The injections inferred from it (each nonzero update q as
max(1, round(q/u))) against the strokes counted from engine speed to
the padded cut mask: **46,378 / 46,361, 41,333 / 41,317, 41,682 /
41,670** on `79`, `80`, `81` (the review's +16, +15, +11 count
intervals, not strokes) — so the counter is per injection and the
rounding finds the multiplicity; at idle an update carries one or two
(about 16 updates a second against 27 injections). Against detrended
033.1, the window centred on each sample: **r 0.679, 0.657, 0.654**,
the review's. Two variants that avoid the rounding do not decide: the
counter per stroke counted from engine speed is noisy (the 300 ms
window gains or loses a whole update), and single-injection updates
alone leave a third of the sample; on `81` both still put 3 at 1.9–4.2
low against high, on `79` neither shows anything. **The bands are not
an artefact of the window's cylinder mix** (on `81` 2's injections are
7 % smaller than the others'): every cylinder's strokes fall into the
three bands in the same proportions (`81`: 1 2,742/4,482/2,798, 3
2,782/4,455/2,809).

**Checked, the table** (`swingscan.py command 81`, my own code):
**3 51/2,782 low, 31/4,455 middle, 13/2,809 high (×3.96); 2 18/2,784,
26/4,438, 7/2,819 (×2.60); 1 ×1.02, 4 ×0.33**; by thirds and by load
as published; the scenarios 95 → 63 and 51 → 49 (`scenario()`, pinned
in `test_swingscan.py`). `79` and `80` as published (3 ×1.43 and
×2.98, 2 ×2.31 and ×2.20).

**Beyond the review — the whole corpus**: the counter needs no VCDS
log, so every long stop could be read. **On ten long stops on the
(*corrected by A007.4*: nine — the runs of at least 1,500 s; `70`
was not among them)
factory's fuel factor** (`58`, `60`, `63`, `65`, `69`, `70`, `72`–`75`,
on `cylscan.py`'s names), pooled: **3 22.2 / 18.0 / 13.3 per 1000
(×1.68), 1 and 4 5.3 / 4.6 / 3.5 (×1.52)** — the association is
general and mild there, on all four. On `81` it is sharp and lies on
the middle pair alone (1 and 4 ×0.67), and what makes it sharp is the
high band: 3 at 4.6 a thousand there against 13.3 on the factory's
fuel, its low band about as before (18.3 against 22.2). *Reasoned*:
with 138 on 3, the loop's upper half carries it clear and its lower
half does not — a cylinder on the edge, where the loop's swing decides
which side. **Two cautions of my own**: the window holds the weak
stroke's own injection (about two revolutions before it), so this is
closer to the event than 033 was, but it is the mean of every
cylinder's injections in 300 ms, not 3's; and a weak stroke leaves
oxygen the probe reads lean, which drives the command **up** a
transport delay later — feedback from earlier misfires would favour
the high band, the opposite of what is seen.

**Applied**: the association is written as a description of one stop
on one image, never as the effect of a change, in `open.md` S1 *The
swing measured* (a new bullet, *The ECU's own command, off the bus*,
with the corpus pooled beside `81`) and *Where it stands*; the
analysis kept as `swingscan.py command` (the window, the gap, the
baseline, the limits and the bands as constants; `events()`,
`Command.change()`, `command_band()` tested). The review's minute
bootstrap and Mantel–Haenszel weighting were not rebuilt: they
describe variation within a stop, and its own ranges (3 on `79`
0.62–2.18) already say what one stop cannot.

### A006.2 — Trace the controller and verify which cells operate: **accepted, with four additions**

**Checked** in `m96dis.py`'s listing of the original, address by
address: **the measuring blocks** — the selector table at `0x81B6`,
033.1 and 001.3 through `0x2D901` to `C803` (the high byte of `C802`,
unity `0x8000`, so 0.78125 % a count), 033.2 and 031.1 through
`0x2D9AD` to `C816` less 38 (5 mV a count), 036.1/031.2/037.2 to `C817`,
037.3 to `C86D`, 006.4 to `C00D`; **the input** — `CMPB` of `C816`
with `0x71A9` (125) at `0x4C71`, the mask `C81B` counted down at
`0x4C4C` and reloaded from `D337` at `0x4C97`; **the asymmetry** —
`D336` + `D339` + `C874` + `C88C`, each saturating about 128, into
`C81A` at `0x4CA1`–`0x4CF1`, and its sign choosing which side waits
(`C819`); **the output** — `0x4D38`–`0x4DC1`: during a wait it holds,
on a crossing it applies 16 × `C81D`, else `C81C`, subtracting on the
high side, limited by `CEC0` and `C808`; **the gains** —
`0x13BF3`–`0x13D0B` read slots `0x02D8`/`0x02DA` (`0xA57F`/`0xA5D3`),
`MULUB` by `0x80` and `SHLB` give 2 × floor(raw / 2), then the curves
of slots `0x02E6`/`0x02E8`; **the bias** — `0x12BFE`–`0x12C3E`, slot
`0x02DC` (`0xA627`, or `0xA70B` at pointer offset `0x12`, byte for
byte the same) plus `C539`; `D337` from `0xA7FD` on engine speed (55
at 720 rpm, 25 at 2,200: about 53 at 800), `D339` from `0xA807` on
coolant (178 cold, 128 from `9B` 144); **the combination** — `C802` ×
`C824` × `CF70` into `C806` at `0x29636`; **the load field** —
`0x2D88E` gives floor(256 × `A6` / D), D = floor(`CA92` / 100), and
`A6` is written from `CA90` / 100 at `0xDFC6`; `CA92` at `0x1E3C3`–
`0x1E446` is the blend of slots `0x0068`/`0x006A` scaled by `C00F`,
`D0D5` and the curve of slot `0x0070`. Every one reads as the review
says; the simulated quantisation (11/35 → 10/34, 9/29 and 8/28 →
8/28) follows from the listing by hand.

**Additions**:
1. **The gain curves are not flat**: `0xA821` (slot `0x02E6`, on
   register `9B`, the coolant — 001.2 shows it as 0.75 × `9B` − 48 °C
   through `0x2D856`) is **32 up to `9B` 104 (about 30 °C), 38 at 117
   and 64 only from 157** (about 70 °C), and `0xA82F` (slot `0x02E8`, on `CF70`'s high byte)
   is 83 at 0.40 and 64 only from 115 (0.90). The review's stub (both
   at 64) holds at a warm idle while `CF70` stays above 0.9; cold, the
   ramp is half. Nothing at the warm stop changes.
2. **`C539` adds 0–16 counts to the bias** at `0x12BFE` (clamped
   there); the only direct write found zeroes it (`0x0D751`), so what
   fills it is *not known*. The map's 123 is therefore a floor of
   `D336` at the warm idle, not its value — one more reason, with the
   rear loop, not to read a delay off the map.
3. **The rear loop writes into the same sum**: `C874` is stored at
   `0x0D86E` and `0x1B522` and added at `0x4CBF`. A bias moved in
   `0xA627` is in series with a trim that can take it back, as the
   review says; whether it does at a warm idle is *not known*.
4. **No measuring block shows `A6` itself**: a handler that reads it
   raw exists (`0x2D8B7`) but no standard group 001–146 selects it;
   the load field of **002.2, 005.2, 006.2, 010.2, 014.2, 022.2, 023.2,
   028.2 and 037.1** is the same `0x2D88E` (256 × `A6` / D). So every
   014 log already holds that field — but not D, which needs 006.4
   (`C00D`) and the model the review describes; 004.4 and 006.3 are
   `9A`, the intake air (G42). The second bank at `0x2961F` is never
   called (`CMPB 00,#00; JE` always jumps): one bank, one probe pair.

**Applied**: `ecu/README.md` gains *The lambda controller*, every
address with what reads it and how sure it is, and the review's
memory-window rule written down as a decision; `m96dis.py` with tests
on hand-built bytes (no VW code in the repository); `vcds.md` gains
033's scale and the load field's meaning; `lambda-adaptation.md`
where 032's cells enter the code. **Not done, and said so**: the
review's interpreter was not rebuilt (its four cases agree with the
listing by hand), and the update period of the controller is not
known — so neither tells a ramp per second.

### A006.3 — Compare three separate hypotheses: **accepted; the order and any change are the owner's**

**Checked**: the arithmetic — 138/128/138/138 about its mean 135.5:
+1.845 / −5.535 %; 134: +1.132 / −3.396 %; 136/128/138/136 about
134.5: +1.115 / −4.833 / +2.602 %, so 2 and 3 each 0.74 % more than
on `81` and 1 and 4 0.72 % less — all as published. The single factor:
`0x1F095`–`0x1F0CF` computes one value (`F1`) and stores it or `0x80`
by the mask bit, so **a third level is code, not a map**. The
first-row gains at `A6` 35 and 39 (10/34 against 8/28, 12/40 against
10/36) as published.

**My view, kept beside the review's**: (1) **the smaller swing is the
only one of the three that is a change of two map cells**, and the
only one `81`'s own data speak to (the low band); it waits for the
operating point — one VCDS window of 006 with 003 at a warm idle,
read-only, cheap, the MFD can stay in — because `A6` 35 and 39 give
different effective gains from the same edit. (2) **The rich mean
cannot be measured on this car**: there is no wideband probe, the
front probe only switches, and the trim it would move (`C874`, `C539`)
is not read — so it stays behind (1) until an instrument exists. (3)
**A three-level factor is a patch to the ECU's code**, a different
risk from a map cell (code the ECU runs at every injection, no way
back but a reflash), and 2 still below the mean in its model: last, and only on
the owner's word. Each, if ever made, goes to the car alone against
`fuel134-adv8` by `plan.md`'s protocol, its `--expect` written first,
2 and 3 read apart and the seat asked before the scores.

**Applied**: `plan.md` *Meanwhile* rewritten — the disassembler and
the controller's addresses done, the 006 window as what a recipe waits
for, the three in that order as a proposal for the owner; Part 2 gains
*The lambda loop in the code* with the reasons; `open.md` *Where it
stands* and *Next* point there. No recipe is written yet.

## A007 — Reply to Claude on A006 (review of 16/12/2026 at `22c8cb2`)

Read at `main` `74cf7b5` (the review's commit; `22c8cb2` and `main`
differ in nothing the findings touch). `A007.py` run read-only from
the root (`python3 -I`, output to the scratchpad): every figure of
A007.1 and A007.2 reproduced to the stroke. Each was then re-derived
without it: A007.1 and A007.4 with `swingscan.py command` (given deep
counts and `--min-seconds` for this), A007.5 in `m96dis.py`'s listing
of the original image (SHA-256 checked against the private artifact,
deleted after). The opening (close A006, keep `81` as the reference,
`loop1` undated) needed nothing; `loop1` has since been dated by the
owner (16/12, *Now*), the spark kept at +8.

### A007.1 — Name the reference when explaining cylinder 3: **accepted**

**Checked**, the whole pre-mask runs (`swingscan.py command 79 81`;
the review's first 1,500 s give the same picture): 3 on `79` 18/2,927
low, 25/5,270 middle, 13/3,018 high (6.1 / 4.7 / 4.3 a thousand; deep,
≥ 15 rpm, 9 / 7 / 5), on `81` 51/2,782, 31/4,455, 13/2,809 (18.3 /
7.0 / 4.6; deep 21 / 12 / 2) — the low band ×3.0 between the drives,
the high band unmoved; 2 on `79` 27/2,947 low (deep 4), on `81`
18/2,784 (deep 6). The review's first 1,500 s: 3 low 18/2,572 against
51/2,659 (×2.74), ×2.65 by Mantel–Haenszel — reproduced. **So my
response's "made sharp by the high band" holds against the factory's
fuel and not against `79`**: 138 brought all three of 3's bands down,
and between `79` and `81` the low band went back to about the
factory's. Between those two the spark moved 8 steps, the air mass
meter's state changed and the air fell about 10 %; one stop each does
not separate them, and nothing here says the spark did it.

**Applied**: `open.md` S1, *The ECU's own command, off the bus*, and
*Where it stands* carry both references, the numerators and
denominators, the deep counts and 2 apart; the within-`81` ratio
(×4.0, low against high) and the between-drives ratio (×3.0, the low
band) are named as different questions; `plan.md` Part 2, *What a
smaller swing is for*, adds the same-factor line and that a recipe is
read against `81`. The seat's verdict on `81` stays where it was,
apart from the figures.

### A007.2 — Check whether the first five minutes cover the operating range: **accepted**

**Checked**: the table reproduced (offset +144.55 s, r 0.744; 15, 103,
145, 2 and 238 of about 334 samples above 26 % by five minutes). It
fits what `81` already showed: the advance fell to 7.3–8.4° in the
last eight minutes as the regulator opened the throttle, so the late
stop runs at more air and a higher displayed load; on `79` (no spark
change) 014.2 sat above 26 % in most samples of every window. Five
minutes would read the early state only.

**Applied**: `plan.md` Part 1, *`loop1`*, now a stop of about 25
minutes with 006 + 003 logged through it, or the first five and
minutes 20–25 in two logs; Part 2 says `A6` is reported by window,
with the rejected samples and the coverage, and a claim limited to the
windows read.

**Read on `loop1`** (16/12, `tools/loadaxis.py` on
`test/fixtures/vcds/vcds-loop1-006-003.csv`; `plan.md` Part 2, *Where
the idle sits on the gain maps*): one log through a 25-minute warm
stop, 2,728 samples, 5 rejected. `A6` by five minutes: 28.7, 28.4,
28.7, 28.8, **29.1** (minutes 20–25), 29.3; 27–33 in all. The late
stop's higher displayed load is here **D falling with the intake air**
(24 → 58 °C at the sensor, D 99 → 95), not `A6`: 006.2 rose 28.9 →
30.6 % while `A6` moved 0.6. The finding's point stands for the
displayed field; for the maps' axis the windows differ by less than
one count. A caution to the review's D of 139–155: **006.4 read
−35.2 % (`C00D` 83)**, so D was about 99, not 155, and `81`'s stop,
read through 003's air a revolution, sat at `A6` 29–32 with D about
115–120 (*reasoned*), not 35–39.

### A007.3 — Reconsider the whole-row fallback: **accepted**

**Checked**: the first rows are 800 / 1,400 rpm (`0xA57F`) and
840 / 1,400 (`0xA5D3`), so at 1,100 rpm a first-row edit acts at about
half its size — the closed-throttle creep and the queues, where the
owner feels the idle most. The review's instance (`79`, VCDS 1,284.2 s:
1,200 rpm, 46.8 %, 8 km/h on the bus) reproduced. A failed inversion
says nothing about the cells a whole row would add; the fallback
widened the change exactly where the evidence was missing.

**Applied**: `plan.md` Part 2, *Why the operating point first*: no
recipe on a failed inversion, `81` stays the reference and the mismatch
is investigated; a whole-row edit only as a proposal of its own, its
off-idle reach assessed, on the owner's word; *The three* says two
cells, no longer "or one row".

**Read on `loop1`** (16/12): the inversion agreed (5 of 2,728 samples
refused; with `C00D` one count off either way over 2,000), so the
fallback is not reached. The two first-row cells are the edit: `A6`
27–33 lies between the maps' load points 30 and 35, whose cells are
equal.

### A007.4 — Make the historical pool reproducible: **accepted**

**Checked**: the published pool is **nine runs, not ten** — every
named run of at least 1,500 s, which is also the longest run of each
capture but `70` (523 s): `58` 1,304.4–3,600.2, `60` 1,864.1–3,421.5,
`63` 2,842.8–4,367.1, `65` 1,810.2–3,529.6, `69` 2,115.9–3,774.3,
`72` 1,785.0–3,314.9, `73` 1,226.7–2,885.9, `74` 1,770.2–3,485.4,
`75` 4,647.3–6,518.7 s. Pooled, 3 581/26,139, 867/48,179, 332/25,065
(22.23 / 18.00 / 13.25, ×1.68); 1 and 4 279/52,348, 442/96,140,
176/50,317 (5.33 / 4.60 / 3.50, ×1.52) — the review's nine-run line to
the stroke, and the published figures. A split stop enters as its
runs, each on its own if it is long enough; none of the nine stops
was split at that length. My response listed `70` among them; it was
not.

**Applied**: `swingscan.py command --min-seconds S` reads only runs that
long and prints their pool (numerators and denominators summed,
`pool_cells()`, tested), so `command --min-seconds 1500 58 60 63 65 69
70 72 73 74 75` reproduces the pool and lists its boundaries; deep
weak strokes (≥ 15 rpm, `CMD_DEEP_RPM`) are counted in every cell;
`open.md` S1 names the rule and the nine; the A006 response above is
marked where it said ten.

### A007.5 — Correct the diagnostic table address and distinguish the gain input: **accepted**

**Checked** in `m96dis.py` on the original: `0x2CDD6` is `ADD
F4,#087E`, then `LD F4,[F4]` and `BR [F4]`; selector `0x16` reads
`0xD901` at `0x08A8` (the bank's `0x2D901`), while `0x208A8` holds
`0xEEA0` — the README's base was wrong, the handlers it named right.
`CF70`: written at `0x0DA06` and `0x28F42`, read at `0x13C7E` (the
gains), `0x29631` (the output) and three others; its high byte `CF71`
has a measuring-block handler, `0x2D924` (selector `0x19`), but **no
group 001–255 selects it**. So no VCDS reading shows `CF70`, and the
warm gain of 64 on `0xA82F` is an assumption.

**Applied**: `ecu/README.md`, *The lambda controller*: the base
corrected with the instruction that sets it and the old figure named;
the gains say `0xA82F` reads 64 only if `CF70` stays at 0.90 or above,
assumed, not read, and why VCDS cannot read it; `plan.md` Part 2, *The
gain's other input*, the same with what it costs (both gains up to
83/64 larger below 0.90). The commit summary of `52989cb` is clarified
here: 032.2 is `C825`; the gain's input is `CF70`.

---

## A008 — `loop1`, `alt1` and the proposed calibration tests (review of 16/12/2026 at `2770549`)

Read at `main` `2c9e155` (the review's commit; nothing else lies
between it and `2770549`). `alt1` had not been pushed and the swing
image not written, so everything below was settled before either is
read. `A008.py` run read-only from the root (`python3 -I`), without
and with the original image (fetched from the private artifact into
the scratchpad, SHA-256 checked, deleted after): **every figure it
prints reproduced**. Each finding was then re-derived without it —
A008.1 with a script of my own and three other detrending rules,
A008.2 with `changecheck.py`'s own `noise()` and `compare()`, A008.3
in the code of `cylscan.py`, `drivescan.py` and `pairscan.py`, A008.4
in `m96dis.py`'s listing and `--xref` and a second selection of the
September log, A008.5 with a reading added to `altfactor.py`.

### A008.1 — Raw spread can fall while the detrended oscillation grows: **accepted**

**Checked** (033.1 over the first 1,500 s of each named stop, the
review's stop times and offsets, which the A007 response had already
verified; 1,669 samples each, 0.90 s apart): plain sd **1.400 on
`79`, 2.164 on `81`**; detrended on ±5 s **1.208 and 1.170**, on ±10 s
1.220 and 1.211, on ±2.5 s 1.073 and 1.172 — the order of the two
drives turns with the rule, the size does not; residuals at −1 % or
under 412 (24.7 %) and 384 (23.0 %). Inside `81`: minutes 0–5 plain
3.045, detrended 1.159; minutes 15–20 **1.232 and 1.197** — the
reversal as stated, with the mean of 033.1 wandering −0.74 → +0.83 →
−0.24 % by five minutes. `changecheck.py`'s `lambda_sd` is the plain
sd pooled over every warm idle (read in `vcds_part()`), 2.220 on `81`.

**What it showed of my own prediction**: the swing's "about 1.8 %" in
`plan.md` was a sixth to a fifth taken off **2.2 %, the plain
figure** — most of which is the wander, which the gains do not set.
With the wander as on `81`, a cycle a fifth smaller brings 2.22 only
to about 2.1, short of the 1.89 that `lambda_sd-` needs; and the
plain figure alone moves from 3.0 to 1.2 within one stop. So
`lambda_sd-` could be met or missed with the mechanism untouched
either way. The prediction was wrong in its measure, not only loose.

**Applied** (`plan.md` Part 2, *After a change*, the swing's item,
before the image is written): the mechanism's figure is the
detrended spread over the stop's first 1,500 s — `81` 1.17, predicted
0.94–0.98, met at 1.05 or under, not met at 1.14 or over (the lowest
warm stop on record), between the two not shown — with the share at
−1 % or under and 033.2's switching beside it; `lambda_sd` reported
apart and deciding nothing of the mechanism by itself; the first
wording kept in the text. *What a smaller swing is for* says the
period is not read on 014 033 003 (0.9 s a sample against a cycle of
1.2–1.5 s — `open.md` S1 already said so of the logs; the swing's
"against: the cycle only slower" could not have been read, and is
taken out). *`alt1`*: a second baseline for the weak strokes only,
since it logs no 033; the spread's baselines are `79` and `81` over
the same 1,500 s and every warm stop before them (1.14–1.38 %).

**The owner's rule was kept as he had confirmed it** ("the seat no worse
and `lambda_sd-` met"), as the review asks, and two things were put
to him, his to decide: whether its second half is read on the
detrended spread; and what follows when the seat is no worse and the
mechanism's figure is not shown, or 2 is worse with the seat
unchanged. **A proposal with it, not then a step**: three minutes of 033
alone (0.3 s a sample) at the end of the swing's stop, before the
cut, would read the jump, the ramp and the period directly against
the three logs of 001 alone on the factory's gains.

**The owner's answer, 16/12 evening — yes to all three**: "the data
first; the seat enters only when I say outright that I dislike it or
that it is much worse; what I feel is secondary and very subjective."
So the rule is read on the detrended spread — met and 2 no worse, the
image stays; not met, `fuel134-adv8.bin` back; not shown, one more
reading of the same stop decides; 2 worse (five whole minutes on end
under −10 %, or P0302 where `alt1` stored none), back; the seat
overrides only on his outright word — and the three minutes of 033
alone are a step of the swing's drive, with their own prediction
(`plan.md` Part 1, *Next*; Part 2, *After a change*, *What a smaller
swing is for*). The rule as he had confirmed it in the morning is
kept beside it in the text.

### A008.2 — Two predicted improvements cannot score a hit: **accepted**

**Checked** with the tool's own functions on `captures.csv` to `81`:
the drive-to-drive noise of `weak3` is 4.79 a thousand, of `weak23`
6.15, of `lambda_sd` 0.115; against `81` alone a move has to pass
**−4.65, −9.94 and 1.894** — the review's thresholds to the last
digit. No drive can read "as predicted" on the first two: zero weak
strokes would be a shift of −1.3 and −0.9.

**Applied**: `changecheck.py check` prints beside every predicted
move the value it has to pass (`needs()`), and for a rate that
cannot go under zero (`NEVER_NEGATIVE`) says when that value is out
of reach; two tests. `plan.md`: `weak3-` and `weak23-` stay in the
swing's `--expect` for the record and are named as unable to score;
the weak strokes are read as counts over the stop's run to the cut,
under the cut's names — strokes read, weak, deep, by the loop's
band, 2 and 3 apart (`swingscan.py command`, which the A007 response
had fitted for it) — against `81`'s 95 of 10,046 on 3 (deep 35) and
51 of 10,041 on 2 (deep 14); one drive of them is a description, not
a verdict; the thresholds are reckoned again with every new row.

### A008.3 — Cylinder 2 and the limits of `alt1`: **accepted**

**Checked**: both reads of 16/12 hold P0300 and P0302, 35-00, taken
10:28:50 and 10:56:29 around a log that is one standing idle — the
code was stored before the stop, on a drive since the clear of the
night before; `idle-log.md` already says "not known: which drive".
In the code: `drivescan.py` (`_name`, `cyl`) and `cylscan.py` name
the cylinders by the strongest slot being 2's, which `plan.md`
itself says this fuel factor undoes (*The cut of 4*);
`cylscan.misfires_014` puts a rise on the weakest stroke of a
*named* standing run; `pairscan.py` settles the pair and no more;
`cylscan.name_by_cut` names one standing run. `alt1`'s steps hold no
cut. **So "014 by cylinder through the drive", which I wrote into
the plan for `alt1`, could not be delivered**, and a tool run as
usual would have printed names that are wrong on this image.

**Applied**: `plan.md` Part 1, *Until then*, and Part 2, *Cylinder
2*; `open.md` *Where it stands* and S1: P0302's return is read on
its own — stored or not, its status, the lamp from the bus — and
**said to the owner at once, the lamp lit or not**; 014's rises are
counted at a standing idle and off it, each over the time
recognition was on; no cylinder is named on `alt1`, the pair at
most; the swing's drive has its cut. **The owner's rule is
untouched**: 134 only if P0302 returns with the lamp lit. That the
map is the code's cause stays marked as his decision, which the code
does not show.

**After `alt1`** (16/12 evening, `82`; `open.md` S1, *`alt1` read*,
S3): the stop was made and cut after all, so its run is named — **2
69, 3 18, 4 4 of 014's 91 rises at the stop, 2 at −13.7 %**; off the
standing idle 23 rises in 20.6 minutes of recognition on (1.1 a
minute against 3.1), no cylinder named there; **P0302 not stored**
(the memory empty before, the cut's three codes after, the lamp only
with the cut).

### A008.4 — The airflow displayed by 003.2 already includes the load limit: **accepted**

**Checked in the listing** (`m96dis.py` on the original): the cut at
`0x0DF85`–`0x0DF8C`, the store of the cut value into the filter
(`0x0DF91`) and into `CA90` (`0x0DFBE`), `CA9A` in its place at
`0x0DF9C`; **`0x186A6`–`0x186BD`: `CA90` × `CA8C`, shifted and
divided, into register `4E`; `0x2E1B2`, selector `0x05`, reads `4E`**
— 003.2 and 002.4. So 003's air is the load after the cap. The
project had the cap (`ecu/README.md`) and had not seen that 003.2
comes from behind it: `open.md` took 003's air for a measurement
beside the load, and the fit's step 4 would have taken capped
samples for the engine's air. Counts: 129 of 129 full-throttle
samples of `81` at the top code and 3 of 339 steady samples inside
the window — reproduced.

**The overlooked comparison — the larger part.** `19`, the log of
24/9 that `open.md` H23, `refuted.md` C38, `roi-plan.md` and
`test_altfactor.py` call the one log before the body, **is the
morning's drive on the old air mass meter**; the meter was changed
that afternoon (`idle-log.md`, 24/9), and it over-read (`refuted.md`
C2). I had read it as the new meter's. The log of 25/9
(`vcds-knock-020-026-003.csv`) is the new meter on the original
body: by a selection of my own (every sample at 1,800–4,500 rpm,
`A6` from 003's air over the model) **0.904 at 12–20° (59), 0.937 at
20–25° (36), 0.932 at 25–35° (17), 0.935 over 20–35° (53; quartiles
0.924–0.942), 0.989 at full throttle (11)**; the review's 0.935 /
0.938 and its 0.711 (3/10) and 0.617 (`81`) reproduced with the
tool's own steady rule. The step between 25/9 and 3/10 stands —
0.93–0.94 to 0.70–0.72 — on one thin log, with no load field and no
capture; the body is still only the reasoned cause.

**The other consumers**: `--xref D0D2 D0D3 D0D6` gives thirteen
readers outside the routine; the path `0x1669F` → `CFEC` (`0x16796`)
→ `CFDC` (`0x0E340`–`0x0E351`) → the injection time at `0x0E49D`
(`0404`, 002.3's field) is there as the review reads it. One thing
more: **`D0D2` is the maps' value before the factor**, so the
altitude factor never reached that path and a change of the cells
would — the fit is a change to a transient's fuel until the
conditions are read.

**Followed up 16/12 night** (the desk step; `plan.md` Part 2, *The
throttle model's fit*, *Who else reads the model*; `ecu/README.md`,
*`D0D2`'s other readers*): the four readers left unread are read as
far as their use — two inputs of lookups in one module of conditions
and counters, a condition in the lambda controller's bank, a
steady-state gate — none adds to the injection time or the spark;
what the two modules are is not read. **The transient term is the
one path into the fuel, and the fit does change it**: computed from
the maps before and after and named in the image's prediction
(`plan.md`, *The transient fuel, before and after*). The fit itself
is one angle curve, five columns of both twins, with capped and
near-cap samples and logs without a load field out, and two whole
drives held out (`tools/altfactor.py --fit`).

**Applied**: `ecu/README.md` (003's air; the three bytes, their
readers, the path); `plan.md` Part 1, *At the desk* (the xref
widened; capped and near-cap samples and logs without a load field
out of the fit; whole drives held out), Part 2 (*What is fitted*:
0.96 named an assumed reference, the exclusions and their reasons,
the transient term, the limits corrected); `open.md` H23 (24/9 on
the old meter, 25/9's figures, "003's air is the load after the
cap"); `refuted.md` C38, `roi-plan.md`, `vcds.md`;
`test_altfactor.py`'s test renamed. **Not done here**: the fit
itself and the reading of the thirteen consumers — the desk step the
owner ordered, in its own session.

### A008.5 — Define the tolerance for `alt1` before reading it: **accepted**

**Checked**: `altfactor.read` takes the first of 014, 002 … 006 it
finds, so on a log of 014 006 003 it would pair 014.2 with 003 and
leave 006's own field; the groups are 0.30 s apart. On `loop1`
(`altfactor.py --direct`, written for this): **819 of 2,728 samples
outside ±0.02** (817 of the 2,723 that invert — the review's
counts), the median +0.004; **all 28 one-minute medians within
−0.010 to +0.011**. The misses are rounding: `A6` is a whole number
and one count of 28 is 3.6 % of the factor.

**Applied**, before `alt1` is read: `plan.md` Part 2, *`alt1`*, the
rebuild's prediction now names its pairing (006.2 with the same
row's 006.3, 006.4 and 003), its scale (the median of every stable
minute, 20 or more steady samples off the top code, within 0.02),
what is only reported (single samples, coverage), and how a miss is
read — in moving minutes or single samples the pairing, in steady
minutes at one place of the map the reading of the code; the first
wording kept. `altfactor.py --direct` and five tests carry it.

**The reading** (16/12 evening, `82`; `open.md` H23, *`alt1` read*):
6,879 of the log's 6,960 rows off the top code, 5,549 steady; **100
stable minutes, their medians −0.019 to +0.020, none outside 0.02**;
2,790 single samples outside it, median +0.002 (reported, not
judged). The prediction as defined before the reading is met. Beside
it the plan's line on the pulls **missed**: every pull stood at the
top code with 006.4 at −21.9 to −27.3 %, where "under 99.5 % above
about −28 %" was written — the line had left out the intake air's
term (the product on the cap 0.716, the cap clearing at about 0.75,
`open.md` H23); the mark set against the reading of the code, a pull
on the cap with 006.4 above −20 %, was not met. *`alt1`*'s section
left `plan.md` with the step (the plan's rule); as it stood:
`git show 4d79b31:docs/engine-health/plan.md`.

### A008, *Verified scope* — "half the samples cross 30": **accepted**

51 of `loop1`'s 2,723 samples lie above `A6` 30 and 494 at 30 or
above; `plan.md` said one cell alone would fade towards 35 "which
half the samples pass". Corrected where it stood; the two cells a
map stay, for `81`'s stop a count or two higher (*reasoned*). The
image's hash and the 61 cells were not touched.

## A009 — `alt1`, the throttle fit and the combined decision (review of 16/12/2026 at `7d3fadd`)

Read at `main` `0ce0105` during `alt3`, on the laptop, at the
maintainer's word; the image of both not written, `alt3`'s log not
opened. The findings were re-derived with the project's own tools and
scripts of my own; what was not run here is said in its entry.

### A009.1 — Define the limits, the coverage and the held-out sample: **accepted**

**Checked**: on the recipe's own curve `81` reads 19 cells by the
printed labels, three out (0.727 / 0.644 / 0.508 on 24 / 48 / 22
samples), and 15 with the limits put to the measured points first, all
0.977–1.051; `alt1` 16 and 16, all in, its one bin of the window on 19
samples — the review's figures. The rule as written did not say which.

**Applied**: `altfactor.py --check` reads each drive (a log's parts
together) against the recipe's frozen curve, fitting nothing, with the
limits on unrounded measured values before the cells, the rest printed
apart, the uncovered columns named, and one of three verdicts — fits,
does not fit, insufficient evidence; no pooling. `--fit --hold` lists
what it could not read, refuses a name no log has and sets its curve
against the recipe's. `plan.md` Part 1 *Before the write*, Part 2 *How
the check is read*. **Said plainly**: I had read `alt2` both ways
before choosing (10 and 11 cells, 0.96–1.03; the window 0.966 on 93);
the verdict is the same either way. `alt2` fits, 40° uncovered.

### A009.2 — Read 006.3 on its own, each section by its header: **accepted**

**Checked**: `alt1`'s 6,655 samples carried no term; `s18-home`'s
second header reorders 001 003 014 to 014 001 003. **Applied**: both
corrected in `altfactor.read`, steadiness no longer reaches across a
reconnect, both files are regression tests. The fit's input goes
103,016 → 103,726 and **the five whole counts come back unchanged**:
the recipe and its image stand.

### A009.3 — Separate the factor from its product with the intake term: **accepted**

**Checked** on 014 paired with 003 over `alt1`: against the product
0 of 100 stable minutes outside 0.02 (−0.0165 to +0.0162), against
006.4 alone **59 of 100** (−0.0574 to +0.0005); the stop's product
0.7045–0.7519 at one value of 006.4. My band of 0.08 and "under 0.85"
were put to the product and could have failed a factor that stood
still. **Applied**: the factor standing still is judged on 006.4 on
the morning's 014 006 003 drive, the night's trace shown and judging
nothing; if the morning repeats 033 the direct reading stays owed;
the pulls read one by one with 003's unpaired samples printed (`alt1`
54 of which 27, `81` 148 of which 19); `wot_b7+` needs 180.16.

### A009.4 — A map step is not the fuel delivered: **accepted**

**Checked** in the listing, `0x1669F`–`0x1679C`: the change is added to
the carried `CFD6` before the dead band, and `CFEC` is subtracted
after. **Applied**: "nearly fivefold" taken out of `plan.md` and kept
as what was first written; the tip-in's signs marked reasoned;
`ecu/README.md`'s "takes about as much off" corrected.

### A009.5 — 033 alone needs its own reading: **accepted**

**Checked**: `controller()` takes no sample without an engine speed.
**Applied**: `swingscan.py shape --standing` (the caller's word, checked
on the bus; a gap refused) and `--from` / `--to`, cut before the
detrending; `81`'s first 1,500 s read 1.17 % and 1,150 crossings with
it. The three minutes never enter the 25 minutes' figure.

### A009.6 — Like durations, and the estimate of fewer weak strokes: **accepted**

**Checked** (the review's script, which calls the project's
`cylscan` and `swingscan`, its selection read against ours): over the
first 25 minutes 2 −6.58 % on `81` and −10.79 % on `82`, 3 −5.76 and
+0.42; whole, −6.95 and −13.71. The scenario with both outer bands at
the middle's rate gives 508 of 521 weak strokes where ours, the low
band alone, gave 457. **Applied**: the equal length beside the whole
run, which stays the owner's rule; "a tenth at the most" withdrawn
as a ceiling; a guard that does not trigger named as no improvement.
138 is not touched.

### A009.7 — One place for the combined rules: **accepted**

**Checked**: the swing's item says `fuel134-adv8.bin` back for its own
miss, *One image or two* says its cells alone; both stand in
`plan.md`. **Applied**: *The order of the rules* at the head of *How
one image is read* — the overrides first (his word, 2 worse or P0302
before the cut, a diagnosis' fault), then each half on its gauge, then
insufficient evidence, which takes nothing back. No decision of the
owner's is changed. "The factor reaches the misfires" if the weak
strokes move is withdrawn: one image cannot show it.

### A009.8 — The shifted controls at a light pedal: **accepted**

**Checked**: `drivescan.py` binned a control by its own speed and load,
whatever its rise was doing. The review's script first reproduces our
selection pick by pick, then gives 20 controls in the band at ±5 s
where we had 28, 2 with 7 of them, and at ±2 s 4 of 29; cylinder 1
goes from 1 of 20 to 8 of 29. **Applied**: a control counts only where
its rise is in the same band; `open.md`'s light-pedal sentence is
provisional, 1's "chance 1 of 28" with it. The standing idle's rows
(34, 40, 28 on 3; 72 on 2) stand.

## A010 — `alt2` and `alt3` before the write (reviewed `fd1f2579`; answered 17/12/2026)

Read after `85`'s reading was written (the review reached `main`
during that session). `A010.py` run read-only from the repository
root (`python3 -I`, no image; exit 0); each finding checked on the
fixtures and with the project's own tools besides. The image the
review looks ahead to was written before it arrived; nothing in it
changes how `85` was read, and one sentence of that reading was
corrected by it (A010.1).

### A010.1 — A high b7 reading can coincide with a capped pull: **accepted**

**Checked**: `tools/altfactor.py` on the two logs gives 12 and 16
paired full-throttle samples, 11 and 15 on the cap, 38 and 47 of
003's own, 26 and 31 unpaired — the review's figures; counted straight
off the CSVs, 014.2 reads 99.5 % in 68 and 59 of its samples at
2,500–5,300 rpm. The pull-by-pull table is the review's script's
(31 of 32 and 42 of 45 direct, eight of fourteen pulls with no paired
sample). **Applied**: H23 says both things of `alt2` and `alt3` — b7
high and the load field at its top code in every pull, the cap's
edge as on `alt1`; the new text on `85`'s pulls, which called those
two drives "the cap clear on the old model", is corrected in
`open.md` and `ecu/README.md`. On `85` the load field was read
directly as well as paired: six samples at 99.5 %, each the first
after the throttle reopened on an upshift. **Not done**: a table in
`altfactor.py` of each CAN pull with its b7 class, its paired and its
direct samples; until it exists the direct count is given beside the
paired one by hand and labelled.

### A010.2 — The 180.2 score is tied to the history through 82: **accepted**

**Checked**: the script calls `changecheck.needs` itself — 180.16
through `82`, 176.31 through `83`, 172.45 through `84`, against `81`'s
159.7. **Applied**: `plan.md` keeps 180.2 as the prediction's figure
with its cutoff and gives the other two; `85` read 192, over all of
them, and its 24 pulls' classes are all H, reported apart
(`wot_pulls`). No threshold changed.

### A010.3 — Separate the stops and the low-load intervals: **accepted**

**Checked**: rows 1,498–1,499 of `vcds-alt3-014-033-003.csv`: 2,360
rpm, 25.4 %, the counter 0 → 13, `aktivováno` on both — our sentence
that such rises came with recognition off on all three drives was
wrong. The script's split of `84`'s stops (34 rises in 560.4 s, one in
48.5 s) and its seven light-load rises on `82` reproduce. **Applied**:
S3 gives the two stops apart, corrects the sentence with the active
seconds of the band (88, 14 and 20 s), says rises are counted and not
the counter's sum, and reads no rate for cruising from the mixed
"off the standing idle" figure.

### A010.4 — What the opening idle can tell us without cylinder names: **accepted**

**Checked**: `swingscan.py shape --from 90 --to 600` gives 1.25 % as
published; the thirds and the whole-idle figure are the script's. The
local positions were never put into a cylinder's history here and
stay out. **Applied**: S1 keeps `84`'s swing as a description of one
warming idle with its bounds, apart from the 1,500 s comparison, and
no longer says it shows the spread the same with the adaptations
learnt or fresh; the line of `plan.md` that still read "if they
move, the factor reaches the misfires" is brought to A009.7's
wording. `85` was read that way: its weak strokes are given as
counts inside the spread between drives, put down to neither half.

### A010.5 — Snapshot and fault coverage: **accepted**

**Checked**: twelve fault files for the two drives in
`test/fixtures/vcds/` (six each), all clear; no 032 sample between
21:27 and 23:03. **Applied**: S1 says twelve saved reads, eight of
them around the snapshots; `lambda-adaptation.md` no longer dates the
cell's step from −4.7 to −7.0 inside `alt2`'s last minutes.

## A011 — Drive 85 and the next image (reviewed `0c604e54`; answered 17/12/2026 night, before the write)

Read before the image was written (*the owner*, 17/12 night: "the
flash is not done yet"). `A011.py` run read-only from the repository
root (`python3 -I`), once without an image and once with the
original (SHA-256 checked) and `--row`: exit 0 both times, the four
recipes' hashes as published, `differences []` for `85`'s row. Each
finding was then taken apart from the script: on the fixtures with
`cylscan.py`, `name202.py`, `altfactor.py` and `cutscan.py`, and in
the original image with `m96dis.py` and `m59img.py`. **All six
findings hold in what they measured; three small corrections to the
review are noted where they stand. The one thing declined is a
recommendation, and by the owner**: the spark's full-throttle corner
stays in the next image (A011.3).

### A011.1 — The 202 result never reaches the scoring code: **accepted**

**Checked**: `cylscan.idle_runs()` on `85` with the series ended at
3,870 s and the file name withheld names the warm stop by the
strongest slot — slot 2, margin 1.55 rpm, `named` — and reads its
first 25 minutes (2,051.163–3,551.163 s) **1 +1.68, 3 −10.81, 4
+8.17, 2 +0.97 %** where the cut's names give **+8.17, +0.97, +1.68,
−10.81**; with the whole capture and only the key withheld the same
slot comes from the minute windows. So the review's table is the
project's own tool's, and `name202.py` did set `run.slot2` on a
local object that nothing else saw. **Applied**:
- **The rule ends with `75`** (`cylscan.RULE_UNTIL`): a capture
  numbered above it is on an image that moves the fuel factor, and a
  run of it is named by a cut, by 202, or not at all — `named` is
  false, so the minutes, the weak strokes by cylinder, the shares,
  014 by cylinder and `changecheck.py`'s figures by name are left
  out, and the pairs' figures stay. Keyed on the number so that the
  next capture is covered without anybody registering it; a capture
  with no numbered name (a test's own data, or the review's
  regression with `file=None`) is still read by the rule — the
  registry cannot know it.
- **202's naming is bound to its run** (`cylscan.NAMED_202`,
  `name202.py --bind`): one stroke of the run and its cylinder, with
  the naming's r, the runner-up's and the log; `idle_runs()` names
  the run that holds that stroke, for its length, and no other. A
  cut's names win where both exist, and `test_name202.py` holds the
  two to each other on `85`.
- **The regression asked for**: `test_202_alone_reads_the_stop_as_the_cut_did`
  withholds `85`'s cut, finds the run unnamed, names it from the 202
  log through `confirm()` and `binding()`, registers it and reads the
  first 25 minutes to the review's first row at two decimals (CI's
  full-corpus run; passed here).
- **The veto by the old fuel pattern is removed** (`plan.md`, *202 in
  place of the cut*). In its place `name202.confirm()` asks three
  things that do not look at which cylinder is strong: the whole
  log's verdict; each half picking the same naming with its clock
  within 0.10 s (on `85` −0.46 at +3.25 s and −0.57 at +3.20 s — the
  halves abstain by the two limits, as the review says, and the
  check does not ask them to pass those); and the crank wheel's pair
  on the overrun before the stop (`pairscan.phase_signs`), which on
  `85` puts 1 and 4 where 202 puts them.
- **The same idle run**: Part 1 says the engine idles untouched from
  the stop's first minute to the end of 202's two.
- **Through the drive too**: `drivescan.py` keeps its own stroke
  count, so 202's registered stroke is found in it by its time and
  names its whole engine run there (`_name_by_202`), a cut winning
  where both exist. On `85`, the cut withheld, 202 alone names every
  one of 267,658 strokes as the cut does, and with neither nothing
  is named (`test_the_drive_takes_202s_names_too`). A drive with
  neither has no figure by cylinder off the idle, and no scatter
  either (`light_32`, `load_32`, `light_scatter`, `load_scatter`
  blank: `drivescan.py` reads the scatter over its named windows).
- **A VCDS log is set on the bus without names** after `75`
  (`weakcontext.Capture.align_runs`): the offset was trimmed on the
  named runs only, so a capture with nothing named would have lost
  003, 014's cover and the swing's spread with its names — the
  figures the rule for an unnamed stop still reads.
- **The stored tables brought to the rule** — rows `76`–`85` of
  `captures.csv` and `cylinders-share.csv` read again with the tools
  as they now stand (`85` with its `--until 5270`), both figures
  rendered again: `76`'s and `78`'s figures by name withdrawn (the
  rule's, where it does not hold); **`80`'s and `85`'s rows had
  pooled stops in other engine runs that the rule named a slot out**
  — `85`'s level of 2 −11.66 → −12.33 %, 1 +9.03 → +9.52, 3 less 2
  at a light throttle −3.19 → −7.81 %; `80`'s 2 −7.21 → −8.94 %, 3
  −6.53 → −7.05, the floor's level of 3 −3.92 → +1.43; `79` within
  0.1 point. The pairs' figures did not move on any. So the review's
  point held for the published history as well, not only for the
  next drive (`open.md`, *Naming the cylinder*).

### A011.2 — The forecast uses the wrong part of the spark table: **accepted; the second map's weight measured**

**Checked**: the map's load axis is type 166, the address of `A6`.
`A6` at `85`'s full-throttle samples, two ways: from 003's air
(`altfactor.a6_of`) 140.3 / 136.9 / 131.9 / 121.1 at 4,500 / 5,000 /
5,500 / 6,000 rpm and over; from 014.2 × the cap's map at the
sample's speed and throttle × 0.984 × 0.98 (006.4 and the intake
term) 142.1 / 138.8 / 133.7 / 121.9. The plan's "120–128" was wrong
below 6,000 rpm. The new map less the old at each sample's speed and
`A6`: **+1.12 / +1.96 / +2.45 / +1.60°** (113, 133, 60 and 27 samples
— the review's +1.14 / +1.96 / +2.45 / +1.60 on 112, 134, 60, 28; the
band edges). **The second path, which the review left unmeasured**:
read in the code as the review has it (slot `0x0448` → `0x0B986`,
blended by `D08D`; `0x0454` → `0x0BB3E` on bit 1 of `FF`), and then
fitted — 003.4 = 0.75 × [(1 − w) × map + w × second map] + c over
every 003 sample at 80° or more from 3,000 rpm: **w −0.01, c −22.0°,
0.63° rms on `85`'s 362 samples**; w −0.08 and −0.04 on `alt2` and
`alt3`, +0.02 and −0.09 on 10/12's two logs. The pulls run on the
main map alone, so the forecast needs no weight. **Applied**: the
forecast is rewritten at the measured load with its spread, the
first one kept beside it; the reading is per sample against the map
less 22.0°, so a shortfall is the knock control's and not a wrong
column. **The cells are left as built** — the review's own request
not to raise them to fit the first forecast, and ours: half the step
is the cautious half on an image that also takes the factor off 1.
Moving the corner to the columns the pulls read is the second
step's question, or the owner's word before the write. *Not known*:
what drives `D08D` (written at `0x1971E` from `D08A` over `D08C`).

**Amended the same night, before the write — the review's last
sentence ("do not increase the cells to make the earlier prediction
come true") declined by the owner**: *"move the corner to the columns
130–150 before the write"*. **Done as he asked, by row** (`m59img.
WOT_STEPS`; `plan.md`, *The cells*): the rows at 4,600, 5,000 and
5,600 rpm carry their steps on the columns 120–150, where their
pulls stand (`A6` 138–143, 135–139, 127–135, the tenth to the
ninetieth of each band), and the rows at 6,200 and 6,520 rpm keep
110–140, where theirs do (117–125) — all five moved would have given
0.9° above 6,000 rpm. The cell at 4,600 rpm and load 150 is left:
it is what the pulls read at 4,000–4,500 rpm, S4's band. **Checked
on `85`'s samples as before**: the new map less the old **+2.25 /
+3.00 / +2.88 / +1.51°** at 4,500–5,000 / 5,000–5,500 / 5,500–6,000 /
above 6,000 rpm (ranges 0.71–2.85, 3.00, 1.77–3.00, 1.18–1.75), and
+0.25° at 4,000–4,500 (0–0.75; +0.13 as first built), nothing under
4,000. **Nineteen cells; the image is 218 cells, SHA-256
`e16cf98e…3d82`, and the fall-back `768c2be3…c1e7`** — the review's
published `f9f57f23…d5fc` and `feed2440…4f7b` are the first layout,
never written. The review's own `A011.py`, run unchanged and
read-only on the tree as it now stands, prints the two new hashes
and, by its own interpolation, **+2.25 / +3.00 / +2.88 / +1.51°**
over 112, 134, 60 and 28 samples. **Kept as a disagreement**: the review holds that
a forecast found wrong is revised, not rescued by a larger change;
*ours* was the same for the first step, on other grounds (half the
step as the cautious half); *the owner's* is that the corner was
always meant to give the capped days' spark back at the load the
pulls have, that it was laid on the wrong columns by our mistake,
and that the mistake is what gets corrected. The forecast, the 020
prediction and the cost are rewritten for it in `plan.md`; the rule
it is read by is unchanged.

### A011.3 — Separate the fuel mask from the spark decision: **the facts accepted; the recommendation declined by the owner**

**Checked**: `m59img.table` on the original and the two images — the
factor's last row, 4,000 rpm, is **132 131 131 131 131 131 132 132**
(not 132 across, a small correction to the review); the pulls stand
past its last row and column, where it is held at 132, so mask `06`
takes 132/128 from cylinder 1: **−3.03 % of its fuel at full load, if
the path runs there** (`0x1F08A`: bit 6 of `7B`, bit 2 of `88`;
unknown, as the review says). The plan's older "128–130" was read
short and is corrected. 033.2 at 0.865 V says rich, not how rich:
agreed. No 020 exists on the fitted model: agreed. The rule's mean
can hide one large retard: agreed — the history's own samples at
full load above 4,700 rpm hold 15.0 °CA on 2 (`54`) and 12.7 on 4
(`49`, `55`) on the factory map. **Applied**: `plan.md`, *Cylinder 1
at full load*; the rule says for all four, by pull and by band, the
share, the largest retard, the longest run and the pulls it shows
in, puts "no cylinder reaches 12 °CA" and "no cylinder but 4 reads
6 °CA or over twice" beside the mean, gives an excursion, a repeat
or a missing band precedence over a low mean, and says what follows
when 020 is not read (two drives unread and the corner comes out);
*Fuel and spark, decided apart* lays the two verdicts out as a table
so the fuel's fall-back no longer stands in for a decision on the
spark. The limits are the plan's own 12 and a decision of ours, not
the review's illustration.
**The recommendation — the fuel split and the gate first, the spark
later, on a like-for-like 020 — is declined by the owner** (17/12
night: "despite the auditor's recommendation I want to try the
full-throttle spark in this map too"). **Kept as a disagreement,
with both views**:
- *The review's*: one image, two changes that meet on cylinder 1 at
  full load; with no 020 before, a retard on 1 cannot be put to the
  spark or to its leaner mixture.
- *Ours*: that confound is real and is written into the plan — it is
  1's alone. Against waiting stand four things measured: the corner
  as built adds half of what was planned, 1.1–2.5° (A011.2), and
  below 6,000 rpm leaves the spark 1–3° **under** what the capped
  days ran for weeks (level with it above); those days ran it near λ 1, the fitted load runs rich; 1 ran
  without its factor on `76` and `78`, fourteen pulls, eight of them
  on the capped days' spark; and the knock control acts on each
  cylinder whether or not it is logged, with 020 logged on every
  drive of this image. A baseline on the same mask would cost the
  drive the owner has ruled out (17/12 evening).
- *What the decision costs*: if 1 retards, the cause stays open
  between the two until one of them is taken back. The rule takes
  the spark back first.
- **Amended the same night** (the corner moved onto the pulls'
  columns on the owner's word, A011.2): **the first of our four
  points no longer holds.** The image now gives the capped days'
  spark back to 5,500 rpm and 2° under it above — 2.25–3° where the
  first layout gave 1.1–2.5 — so it is no longer "under what the
  capped days ran" below 5,500 rpm, and the first step has no
  cautious half in it. The other three stand as measured. What is
  left is the review's point at full size: the spark that stood at
  the knock limit on 4 and 2 above 5,300 rpm, on a mixture nobody
  has read 020 on, in the image that takes 1's factor away. The
  owner decides with that written in `plan.md` (*The spark at the
  top*, "What that costs"); the rule's "back by half" is the first
  answer to anything 020 reads, and a pull is lifted at the first
  pinking heard.

### A011.4 — Full-load sample selection changes the verdict: **accepted**

**Checked**: on the fitted model 014.2 reads 79–84 % through a pull
(80.0 / 81.1 / 83.5 / 83.9 % by band), so S4's "014 at 80 % and over"
stands on the edge — the script's 99 of 290 dropped, 5 of 25 in 3rd.
The offsets: `cylscan.align` gives **143.40 s** for the first log's
014 and 143.39 for its 003, **1,825.13** for both of the second
part's; the fixture's note of 139.5 s was four seconds short and is
corrected (the tools never used it — they fit). `55`'s 42 of 82 and
25 of 61 are the script's own count off the CSV, read and not
recomputed here. The six top codes within 0.35 s of the throttle
reopening, four in 182 same-pull pairs: as `open.md` already says of
the six ("the gauge asked for none, so it is said as it reads"); the
literal zero was missed and that sentence stands. **Applied**: the
rule's samples are 020's own, set on the bus by each part's fitted
offset and kept by the bus' throttle and speed; unpaired samples
counted; three bands; the rows at 6,200 and 6,520 rpm read only by
samples above 6,000 rpm, and Part 1 carries two of the five pulls to
about 6,300 for them (the owner's to strike). The 006.4 endpoint and
the stability within a drive stay apart, as written under H23.
**Not done**: a tool that prints that table; the first reading will
be made by hand from `cutscan.read_vcds`, `cylscan.align` and
`drivescan.pulls`, and the tool written from it.

### A011.5 — Verify learned state before the scored stop: **accepted**

**Checked** in the original: `0x125CF` stores `FC` to `C012` and
`0x125D4` tests its bit 0; `0x2DE90` shows `C012` shifted left four
with `C013`'s low four — so the idle's band is **204.1's fifth digit
from the right**. In `vcds-image-home-014-203-204.csv`: `00000010`
at 400.4 s, `00000001` at 403.1, both coming and going, **`00010001`
first at 441.78 s**, `00110001` at 652.1; with the log set at 4,547.38
s (`cylscan.align`) the band stood from about 4,989 s. Our "first
bit at 01:29:03, about 5,013 s" took a low digit for the band.
**The counterexample**: `cylscan.misfires_014` at that offset gives
four rises; the first, at 988.41 s of the log (5,535.79 s), has
recognition on at both samples, 014.2 22.6 → 21.1 %, and the weakest
stroke of its interval at −10.25 rpm — over the −12 cut-off, and at
±0.1 s as well (the script). So one unmatched count is no evidence
against a gate: it happens on the old one. **Applied**: Part 1 logs
204 through the relearning and goes on to the pulls only with the
digit standing, the engine not switched off before the stop is over;
without it 014's rate and 014 by cylinder are left out. The gate's
"goes back" rule is by exposure — each stop's rises split by 014.2
into the band the new gate lets in and the band both count, with the
seconds of recognition and the rises no weak stroke matches — over
two drives. `ecu/README.md` and `vcds.md` name the digit. On the
review's last point: the next write comes straight after `85`'s
codes were cleared, so "does clearing forget the wheel" is not read
on this drive; 204 before the start is logged all the same and reads
`00000000` after a write either way.

### A011.6 — Freeze comparable windows and make the rules exhaustive: **accepted**

**Checked**: the first 25 minutes with `cylscan.deviation` and
`cylscan.weak` on the cut-named run: 1 +8.17, 3 +0.97, 4 +1.68, 2
−10.81 %; weak strokes 12, 75, 16 and 66 of 9,968, 9,968, 9,967 and
9,967 — **pair 1/4 1.40, pair 2/3 7.07, all 4.24 a thousand**, the
review's row. The other windows and `changecheck.needs`' five
boundaries are the script's calls into the project's functions,
read. `captures.csv`'s row for `85` does mix windows (2's level
pooled, the pairs before the cut) and stays as published.
**Applied** (`plan.md`, *`fuel34b`*, "How it is scored"): the window
fixed to the first 25 uninterrupted minutes on both drives, 202
apart; `85`'s matched figures written in; the level and the rate
said apart; `--expect` kept as a description with the reason it
cannot decide; "ends" defined as minutes 21–25; **against** made a
list that a later recovery does not undo, pair 1/4 at 6.0 or over
included; **stays**; and **undecided** for everything between and
for a stop without names. The first prediction is left as written
above it.

