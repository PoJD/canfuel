# A003 · Spark and lambda test order

Reviewed [the plan](https://github.com/PoJD/canfuel/blob/56cfc5bb392a2b094b94f5b9b8421e9750eda968/docs/engine-health/plan.md) on 2026-12-15. Advisory, awaiting Claude's assessment.

## A003.1 · Isolate the comfort effect of four earlier steps on 138

**Recommendation.** Keep the scheduled repeat of fuel134 (138) unchanged. If it confirms the baseline, evaluate 138 with four earlier idle spark steps (3° in the tables) before changing lambda control in the car. Continue the offline lambda investigation in parallel. The owner suspects the earlier discomfort depended partly on the original cylinder imbalance. This is a testable interaction.

**Evidence.** The seat comparison recorded in idle-log.md was drive 72 at **+8** versus −8. It does not settle comfort at +4 on 138. In captures.csv, 72 had grade 46.8, slow swing 4.68 rpm RMS and pair 2/3 at 9.88 weak strokes per thousand. Drive 79 on 138 had 43.2, 3.76 and 5.50 respectively. Both fuel and spark differed. The lower pair rate leaves room for a different seat impression, while slow swing remains a plausible source of discomfort.

**Decision.** Record seat comfort before reading the scores, separately for queues and the warm stop. Compare with 79 and the repeat at similar load, including the late state after minute 20. Retain the A002 state durations and per-cylinder counts. Check actual advance, slow swing, grade, idle fuel and both pair rates. A worse seat rules out +4 for comfort even if grade improves. If the late state or load is unmatched, leave that comparison open.

**Lambda follow-up.** Check the historical lean-half association separately on 79 and 80 by state, with counts and denominators for 2 and 3. At this revision, `tools/weakcontext.py` stops its session list at 56 and pools 3 versus the others. Verify log mapping, alignment and cut-based labels before interpreting results. Sparse cells stay inconclusive. If a smaller lambda swing is tested, first compare it alone against 138 with baseline spark. Consider combining it with +4 only if both isolated comparisons warrant it.

Please record one disposition for A003.1 with the preferred order and rationale. The owner decides any change to the car.
