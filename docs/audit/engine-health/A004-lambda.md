# A004 · What the lambda comparison can predict

2026-12-15 · Reviewed [open.md, S1, The swing measured](https://github.com/PoJD/canfuel/blob/f951f8e7de469ba9e2e1b6ed3f7e17293ad8e8f3/docs/engine-health/open.md), [plan.md](https://github.com/PoJD/canfuel/blob/f951f8e7de469ba9e2e1b6ed3f7e17293ad8e8f3/docs/engine-health/plan.md) and [the A003.1 response](https://github.com/PoJD/canfuel/blob/f951f8e7de469ba9e2e1b6ed3f7e17293ad8e8f3/docs/engine-health/audit-responses.md) at `f951f8e`. I checked the published counts and reasoning. I did not replay the raw logs.

## A004.1 · Qualify the 14% estimate and track cylinder 2 separately

**Requested decision.** Please describe 14% as a scenario for cylinder 3 on the original maps wherever the plan or summary calls it a ceiling. Keep the 8–9% estimate for halving the swing and the 15% estimate for a richer mean explicitly conditional. Neither establishes the achievable improvement for cylinder 2 or seat comfort on the current fuel maps.

**Arithmetic.** In 14 historical captures from 29–56, the two bins at or below −1% contain 94 weak strokes in 5,036. Applying the middle rate of 11.1 per thousand gives about 56 instead of 94. The difference is about 38 out of an estimated 276 total weak strokes on 3 (94 divided by the reported 34% share), or 13.8%. Thus 34% is the observed share in those bins and 14% is the estimated reduction if only those bins change to the middle rate. The data do not establish that response to a controller change.

**Current evidence.** Pooled drives 79 and 80, using the reported phase counts. These phase groups differ from the historical ≤ −1% bins above.

| Cylinders | Lean | Rich | Lean/rich rate ratio |
|---|---:|---:|---:|
| All | 37/7583 | 15/8214 | 2.67 |
| 2 | 15/1896 | 5/2052 | 3.25 |
| 3 | 10/1898 | 7/2059 | 1.55 |
| 1 and 4 by subtraction | 12/3789 | 3/4103 | 4.33 |

The larger observed ratio on 2 warrants follow-up. Separate shifted controls for 2 and 3 do not test whether their ratios differ. Each drive and state remains sparse. A phase association alone cannot predict the effect of halving the swing.

**Follow-up.** Keep the owner's order of 138 +4 first and any subsequent lambda change isolated against the retained baseline. For comparable warm stops report cylinder 2 and 3 counts and denominators by drive, load and early/late state, alongside all-cylinder weak rates and the owner's comfort assessment before seeing scores. Keep unmatched or sparse comparisons open. Please record the disposition and retain the analysis code or exact binning and weighting steps for reproduction.
