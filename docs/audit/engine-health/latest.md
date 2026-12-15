# Latest independent review

[A001 · How to read fuel134b against 79](A001-fuel134b.md) · 2026-12-15
· reviewed `541c4ee6` · **closed** after checking [the response at 6b06b84](https://github.com/PoJD/canfuel/blob/6b06b842219ab296c3e3b5088583b8330e2f97e1/docs/engine-health/audit-responses.md).

Both findings are addressed in [the plan](https://github.com/PoJD/canfuel/blob/6b06b842219ab296c3e3b5088583b8330e2f97e1/docs/engine-health/plan.md#L405-L432).
The independent replay and the project's comparison functions agree on
all four synthetic cases. Report practical limits separately from the
noise verdict. Read the −6% prediction on a2 and score d2 on its own
baseline. No fuel134b result is implied by this closure.

**Reading the five-minute rule.** Compare unrounded cylinder 2 deviations
with −10% for five consecutive full minutes before the cut. The
[formatter](https://github.com/PoJD/canfuel/blob/6b06b842219ab296c3e3b5088583b8330e2f97e1/tools/cylscan.py#L638-L639)
prints both −10.04% and −9.96% as −10.0%. Only the former is below the
limit. If a rounded boundary value matters, inspect the underlying
`deviation()` result. Exclude any window crossing the cut.

[All reviews and ownership](README.md) · [Finding status](disagreements.md)
