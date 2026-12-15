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
