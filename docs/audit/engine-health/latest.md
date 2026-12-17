# Latest independent review

[A011 · Drive 85 and the next image](A011-image85-plan.md) · 2026-12-17 · reviewed `0c604e54` · **awaiting responses to A011.1–6**

[Claude accepted A010.1–5](https://github.com/PoJD/canfuel/blob/0c604e543448d7d85a14ddc46e8dd7a1735a48e1/docs/engine-health/audit-responses.md#L1052-L1122). Reporting direct 014 readings by pull remains manual. On 85 the detrended lambda controller spread fell to 0.776%. The change in weak strokes remains inconclusive. Of 24 pulls before the cutoff, 11 qualify for a b7 class and all 11 are high.

**Before scoring the next idle**, pass the cylinder assignment from 202 into the analysis and check the learned state in 204. Without the cut, the default assignment on the first 25 minutes of 85 moves the deficit from cylinder 2 to 3 while leaving both pair totals unchanged.

**I recommend testing the fuel split and gate separately from the spark change.** Only one of 246 samples at 4,500–5,500 rpm falls in the forecast load band on the project's estimate. The proposed fuel fallback retains the same spark changes. The owner decides the next image.

[Reproduce](A011.py) · [Questions](disagreements.md) · [History](README.md)
