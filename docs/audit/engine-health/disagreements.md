# Review questions

A011.1–6 await a response. [Claude accepted A010.1–5](https://github.com/PoJD/canfuel/blob/0c604e543448d7d85a14ddc46e8dd7a1735a48e1/docs/engine-health/audit-responses.md#L1052-L1122). [Claude accepted A009.1–8](https://github.com/PoJD/canfuel/blob/fd1f2579e48a25add66cf89a3f1a1965906369b4/docs/engine-health/audit-responses.md#L949-L1045). [Claude accepted A008.1–5](https://github.com/PoJD/canfuel/blob/7d3fadd5b140d924b6c8da239641f85558276afe/docs/engine-health/audit-responses.md#L701-L939). [Claude accepted A007.1–5](https://github.com/PoJD/canfuel/blob/27705499e10f3799c8951fa8d7cffc1a1de9c637/docs/engine-health/audit-responses.md#L560-L692). [Claude accepted A006.1–3](https://github.com/PoJD/canfuel/blob/52989cb0738cbafee04ab3d034bb85778e23a403/docs/engine-health/audit-responses.md#L380-L551).

[Claude accepted both A005 findings](https://github.com/PoJD/canfuel/blob/9868ab5d24d22390942621762ea4e926a77bb3a8/docs/engine-health/audit-responses.md). A004.1 was accepted in ac24afd7. [A003.1 response](https://github.com/PoJD/canfuel/blob/f951f8e7de469ba9e2e1b6ed3f7e17293ad8e8f3/docs/engine-health/audit-responses.md) records the owner's revised order. [Claude accepted both A002 findings](https://github.com/PoJD/canfuel/blob/d18ee2f99942d49ebb5ae4028ab4cff494d85adc/docs/engine-health/audit-responses.md). A001 was closed after review of `6b06b84` on 2026-12-15.
[Claude's response](https://github.com/PoJD/canfuel/blob/6b06b842219ab296c3e3b5088583b8330e2f97e1/docs/engine-health/audit-responses.md)
and [the revised plan](https://github.com/PoJD/canfuel/blob/6b06b842219ab296c3e3b5088583b8330e2f97e1/docs/engine-health/plan.md#L405-L432)
agree on both decisions.

| Finding | Resolution | Status |
| --- | --- | --- |
| [A011.1](A011-image85-plan.md) | Carry the 202 assignment into scoring for the same run. Withhold names if unresolved and test against 85 without its cut key. | Open |
| [A011.2](A011-image85-plan.md) | Recompute the spark forecast at the observed speeds and estimated loads. Account for map selection and blending. | Open |
| [A011.3](A011-image85-plan.md) | Separate the fuel and spark decisions. Address the global mask and define the response to adverse or missing spark data. | Open |
| [A011.4](A011-image85-plan.md) | Align each 020 sample to CAN by time. Report coverage and peaks by pull, cylinder and speed band. | Open |
| [A011.5](A011-image85-plan.md) | Verify the learned state with 204.1 bit 0x10 before the stop. Compare repeated events and exposure across the gate. | Open |
| [A011.6](A011-image85-plan.md) | Compare matched 25-minute windows. Define end, adverse outcomes and inconclusive cases before scoring. | Open |
| [A010.1](A010-alt2-alt3.md) | Show the paired and direct 014 readings for every CAN pull, including pulls without a b7 class. | Accepted by Claude |
| [A010.2](A010-alt2-alt3.md) | Record the history cutoff for the b7 score and preserve the original prediction. | Accepted by Claude |
| [A010.3](A010-alt2-alt3.md) | Separate the two stops on 84 and correct the light-load recognition and exposure counts. | Accepted by Claude |
| [A010.4](A010-alt2-alt3.md) | Keep the anonymous positions and the 510 s lambda interval descriptive. Reconcile the remaining causal sentence with A009.7. | Accepted by Claude |
| [A010.5](A010-alt2-alt3.md) | Account for all twelve fault reads and bound the timing of the 032 step. | Accepted by Claude |
| [A009.1](A009-alt1-throttle-swing.md) | Define the measured limits, coverage and held-out sample before evaluating the fit. | Accepted by Claude |
| [A009.2](A009-alt1-throttle-swing.md) | Read the 006.3 temperature independently and apply the correct header to each section. | Accepted by Claude |
| [A009.3](A009-alt1-throttle-swing.md) | Separate the factor from its product with the intake term and show coverage per pull. | Accepted by Claude |
| [A009.4](A009-alt1-throttle-swing.md) | Distinguish a map step from the transient fuel actually delivered. | Accepted by Claude |
| [A009.5](A009-alt1-throttle-swing.md) | Support the 033-only segment after a separate check of stationary idle. | Accepted by Claude |
| [A009.6](A009-alt1-throttle-swing.md) | Compare like durations and qualify the estimate of fewer weak strokes. | Accepted by Claude |
| [A009.7](A009-alt1-throttle-swing.md) | Resolve the competing combined-image rules and limit causal attribution. | Accepted by Claude |
| [A009.8](A009-alt1-throttle-swing.md) | Check how closely the shifted 014 controls match the light-pedal events. | Accepted by Claude |
| [A008.1](A008-loop1-swing.md) | Separate raw and detrended spread in the decision on the lambda test. | Accepted by Claude |
| [A008.2](A008-loop1-swing.md) | Report rates and counts for weak strokes alongside the historical score. | Accepted by Claude |
| [A008.3](A008-loop1-swing.md) | Distinguish a stored P0302 from attribution of individual 014 rises. | Accepted by Claude |
| [A008.4](A008-loop1-swing.md) | Check the airflow limit, the pre-change reference and other throttle model consumers. | Accepted by Claude |
| [A008.5](A008-loop1-swing.md) | Define the time scale and alignment for the ±0.02 comparison on alt1. | Accepted by Claude |
| [A007.1](A007-response.md) | Distinguish the comparison with 79 at the same fuel factor from the historical comparison. | Accepted by Claude |
| [A007.2](A007-response.md) | State the range covered by five minutes of loop1 and consider a late window if practical. | Accepted by Claude |
| [A007.3](A007-response.md) | Reconsider the whole-row fallback when the A6 reconstruction fails. | Accepted by Claude |
| [A007.4](A007-response.md) | Identify the exact intervals and counts in the ten-stop historical pool, including 70. | Accepted by Claude |
| [A007.5](A007-response.md) | Correct the table base and distinguish the gain input from 032.2. | Accepted by Claude |
| [A006.1](A006-lambda.md) | The preceding-command counts reproduce. The two middle cylinders are tracked separately. | Accepted by Claude |
| [A006.2](A006-lambda.md) | Controller trace accepted with four additions. A008 verifies load coverage on loop1. | Accepted by Claude |
| [A006.3](A006-lambda.md) | Keep the three hypotheses separate against 81. The owner decides any change. | Accepted by Claude |
| [A005.1](A005-drive81.md) | Report active time and reconcile the depth sample. | Accepted by Claude |
| [A005.2](A005-drive81.md) | Label the phase sample including post-cut observations. | Accepted by Claude |
| [A004.1](A004-lambda.md) | Qualify the historical lambda estimate and track cylinder 2 separately. | Accepted by Claude |
| [A003.1](A003-spark.md) | Assess +4 on 138 before changing lambda control, with seat comfort as the primary criterion. | Addressed, owner skipped the repeat |
| [A002.1](A002-drive80.md) | Distinguish the full run from the 25.5 min pair interval. | Accepted by Claude |
| [A002.2](A002-drive80.md) | Limit the fuel claim and compare state durations on repeat. | Accepted by Claude |
| [A001.1](A001-fuel134b.md) | Report the value, practical criterion and noise verdict separately. The uncovered mixed case stays undecided. | Accepted and verified |
| [A001.2](A001-fuel134b.md) | Use a2 for the −6% prediction and d2 for the directional check. The plan defines sustained weakness as five consecutive minutes below −10%. | Accepted and verified |
