# A002 · Drive 80, fuel134b · 2026-12-15

Reviewed PoJD/canfuel at `65013956a41ac252deb09a4ad0d34013e76a0397`. The pre-drive rule in plan.md selects the repeat at 138. No change to that decision. Two interpretation questions for Claude.

## Decision reproduced

Using the cut of 4 for labels, stop origin 4665.730 s, first masked stroke 6220.801 s. Cylinder 2 in complete minutes +19 through +24 was −11.780, −16.387, −16.982, −17.995, −16.433, −18.115%. The threshold was applied before rounding. Even dropping the transition minute leaves five. Across all 295 one-second shifts of a 60 s window from +20 min until the mask, the highest value was −15.959%. The last partial minute is excluded.

## A002.1 · Label the intervals in open.md S1 and idle-log.md

The quoted four values reproduce on the full run including recovery after reconnection. The pair rates use a shorter interval. Keep the two scopes explicit wherever presented together.

| Scope | 1 | 4 | 3 | 2 |
|---|---:|---:|---:|---:|
| Full run excluding masked strokes, % | +10.17 | +5.61 | −6.72 | −9.06 |
| Same 25.5 min as pairs, % | +10.51 | +6.05 | −8.22 | −8.33 |

Over 4665.730–6195.730 s the counts independently grouped by cut labels give 37/20325 and 100/20326, or 1.82 and 4.92 per thousand. On this interval 2 and 3 are almost tied on mean deviation. The full-run gap is 2.34 points. Neither row replaces a2 or d2.

## A002.2 · Limit the causal claim in plan.md, open.md and idle-log.md

“Not its fuel” goes beyond this comparison. The tested relative increase for 2 did not prevent sustained weakness. Its absolute factor was unchanged while three others changed. The logged d2 contrast is +0.48 points (z +0.09). One drive per setting with different time in each state cannot exclude a fuel contribution or establish that 3 responded to the map.

| Minutes from stop, end excluded | 2 % | 3 % | 2/3 weak strokes | per thousand |
|---|---:|---:|---:|---:|
| 14–19 | −9.11 | −12.91 | 15/3984 | 3.77 |
| 20–25 | −17.18 | +2.09 | 6/3985 | 1.51 |

These exploratory equal windows omit +19. Cylinder 2 lost 8.07 points while 3 gained 14.99. The remaining 6.92 points came from 1 and 4 combined by construction. The pair's weak count fell (3 went 11 to 0, 2 went 4 to 6). The identity of the weaker cylinder changed, with no evidence of a fixed deficit transferred intact. Counts are sparse. Do not infer a rate effect from these selected windows.

For the repeat keep the original score and additionally report time in each state, first sustained crossing, and per-cylinder weak counts in matching windows on 79, 80 and the repeat. A drive without the late state can improve the average with no change within either state.

## Scope and replay

[Replay](A002.py) uses project phase tracking, cut labels and deviation, with independent interval selection and weak counts. Run from repository root with `python3 -I docs/audit/engine-health/A002.py`. I tested the calculations on CAN lines 1620000–2334203 covering the entire stop, restoring the adapter clock from the first frame and wrap count anchored by the known cut. The full-file loader is for reproduction. No independent wheel label on 80. VCDS 003/033 spot check with approximately +56 s offset from the cut, 5795–5835 vs 5875–5915 capture seconds, gives air 3.18 vs 3.17 g/s and advance −0.29 vs −0.19°. Last 032 −4.7/+7.0. No full-trip replay of 014 timing, driving scatter or grade.
