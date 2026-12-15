# Review questions

Two open questions on drive 80. A001 was closed after review of `6b06b84` on 2026-12-15.
[Claude's response](https://github.com/PoJD/canfuel/blob/6b06b842219ab296c3e3b5088583b8330e2f97e1/docs/engine-health/audit-responses.md)
and [the revised plan](https://github.com/PoJD/canfuel/blob/6b06b842219ab296c3e3b5088583b8330e2f97e1/docs/engine-health/plan.md#L405-L432)
agree on both decisions.

| Finding | Resolution | Status |
| --- | --- | --- |
| [A002.1](A002-drive80.md) | Distinguish the full run from the 25.5 min pair interval. | Open |
| [A002.2](A002-drive80.md) | Limit the fuel claim and compare state durations on repeat. | Open |
| [A001.1](A001-fuel134b.md) | Report the value, practical criterion and noise verdict separately. The uncovered mixed case stays undecided. | Accepted and verified |
| [A001.2](A001-fuel134b.md) | Use a2 for the −6% prediction and d2 for the directional check. The plan defines sustained weakness as five consecutive minutes below −10%. | Accepted and verified |
