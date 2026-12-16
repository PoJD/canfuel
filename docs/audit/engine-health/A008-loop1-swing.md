# A008 · Review of loop1, alt1 and the proposed calibration tests

16 December 2026 · [PoJD/canfuel at 2770549](https://github.com/PoJD/canfuel/tree/27705499e10f3799c8951fa8d7cffc1a1de9c637)

**Keep 81 as the reference for the lambda test. Resolve how success will be measured before interpreting a new drive.** The [A007 response](https://github.com/PoJD/canfuel/blob/27705499e10f3799c8951fa8d7cffc1a1de9c637/docs/engine-health/audit-responses.md#L560-L692) accepts all five points. The longer idle and the four selected cells address the main concern. At this revision, alt1 and the swing drive are plans. Please record a separate verdict and supporting evidence for A008.1–5 in the project responses. The owner retains all decisions about the experiment.

## A008.1 · Raw spread can fall while the detrended oscillation grows

The [decision rule](https://github.com/PoJD/canfuel/blob/27705499e10f3799c8951fa8d7cffc1a1de9c637/docs/engine-health/plan.md#L1900-L1924) uses `lambda_sd-` and seat comfort. [changecheck.py](https://github.com/PoJD/canfuel/blob/27705499e10f3799c8951fa8d7cffc1a1de9c637/tools/changecheck.py#L665-L719) pools raw controller values across eligible warm idles. [The project's own analysis](https://github.com/PoJD/canfuel/blob/27705499e10f3799c8951fa8d7cffc1a1de9c637/docs/engine-health/open.md#L1520-L1525) attributes much of 81's raw SD to a moving mean. The controller test calls for [detrending](https://github.com/PoJD/canfuel/blob/27705499e10f3799c8951fa8d7cffc1a1de9c637/docs/engine-health/plan.md#L639-L647).

I compared the first 1,500 seconds of the named warm stop on each drive, before the injector intervention, using the [A007 stop times](https://github.com/PoJD/canfuel/blob/27705499e10f3799c8951fa8d7cffc1a1de9c637/docs/audit/engine-health/A007-response.md#L9-L17) and VCDS offsets of +50.55 s for 79 and +144.55 s for 81. Each row uses exactly the same 033.1 samples for both calculations. I subtracted the local mean within ±5 s, using only that stop's selected interval.

| Drive | Samples | Raw SD, percentage points | Detrended SD, pp | Residual ≤ −1 pp |
|---|---:|---:|---:|---:|
| 79 | 1,669 | 1.400 | 1.208 | 412 (24.7%) |
| 81 | 1,669 | 2.164 | 1.170 | 384 (23.0%) |

On **81 alone**, raw SD fell from 3.045 in minutes 0–5 to 1.232 in minutes 15–20 while detrended SD rose slightly from 1.159 to 1.197. This shows a reversal in ranking without changing the calibration. It does not establish a significant difference in oscillation. The full-capture scores 1.439 and 2.220 use a different sampling window.

**Requested resolution.** Preserve the owner's original rule as a separate record. For the mechanism, use the same 25-minute interval, detrended SD, fraction of residuals at or below −1 pp and front-probe switching. A controller residual describes the command. It does not measure mixture on an individual cylinder. Report raw SD and comfort separately. Treat lower raw SD alone as inconclusive for the mechanism. Agree on how to handle unchanged comfort with an inconclusive result or worse cylinder 2. The 0.9 s sampling interval cannot resolve a 1.2–1.5 s period reliably. The planned 014/006/003 log provides no 033 baseline.

## A008.2 · Two predicted improvements cannot score a hit

With [captures through 81](https://github.com/PoJD/canfuel/blob/27705499e10f3799c8951fa8d7cffc1a1de9c637/docs/engine-health/captures.csv), a single reference 81 and [the current scoring code](https://github.com/PoJD/canfuel/blob/27705499e10f3799c8951fa8d7cffc1a1de9c637/tools/changecheck.py#L1020-L1096), the downward threshold equals the reference minus twice the noise times √2. I appended a hypothetical change in memory only.

| Metric | 81 | Value needed for a downward hit | Trial value | z | Result |
|---|---:|---:|---:|---:|---|
| lambda_sd | 2.220 | ≤1.893828 | 1.8 | −2.58 | hit |
| weak3 per 1,000 | 8.90 | ≤−4.650964 | 0 | −1.31 | not shown |
| weak23 per 1,000 | 7.47 | ≤−9.935724 | 0 | −0.86 | not shown |

**Requested resolution.** Keep the historical score for continuity. Separately report eligible strokes, weak and deep counts, and rates for 2 and 3 in matched windows when identities are established. Even zero events would be inconclusive under the present noise rule. Recompute thresholds if the history changes.

## A008.3 · Cylinder 2 and the limits of alt1

Both fault reads show P0300 and P0302, [before](https://github.com/PoJD/canfuel/blob/27705499e10f3799c8951fa8d7cffc1a1de9c637/test/fixtures/vcds/vcds-loop1-006-003-faults-before.txt) and [after](https://github.com/PoJD/canfuel/blob/27705499e10f3799c8951fa8d7cffc1a1de9c637/test/fixtures/vcds/vcds-loop1-006-003-faults-after.txt) loop1. This establishes a stored code before the stop. It cannot date the event or prove a second occurrence. The owner cleared memory after the measurements. The fuel distribution is a plausible explanation. The code alone cannot identify the cause.

[The plan](https://github.com/PoJD/canfuel/blob/27705499e10f3799c8951fa8d7cffc1a1de9c637/docs/engine-health/plan.md#L331-L337) expects 014 by cylinder throughout alt1, yet [the same plan](https://github.com/PoJD/canfuel/blob/27705499e10f3799c8951fa8d7cffc1a1de9c637/docs/engine-health/plan.md#L1102-L1107) explains why the strongest slot cannot identify cylinder 2 on this fuel strategy. [drivescan](https://github.com/PoJD/canfuel/blob/27705499e10f3799c8951fa8d7cffc1a1de9c637/tools/drivescan.py#L385-L438) uses that assumption. [cylscan](https://github.com/PoJD/canfuel/blob/27705499e10f3799c8951fa8d7cffc1a1de9c637/tools/cylscan.py#L488-L535) assigns a counter rise to the weakest candidate in a named idle interval. [pairscan](https://github.com/PoJD/canfuel/blob/27705499e10f3799c8951fa8d7cffc1a1de9c637/tools/pairscan.py#L1-L12) can at best distinguish the pairs. A stored P0302 identifies a cylinder, without tying it to any particular 014 increment.

**Requested resolution.** Separate the return of P0302 from total 014 rises at idle and off idle. Include active recognition time in both. Leave cylinder identity open without a validated phase reference. Review any recurrence even with the lamp off. This distinction can be made with the planned data alone.

## A008.4 · The airflow displayed by 003.2 already includes the load limit

The original V04 shows a direct path. The comparison and limit at `0x0DF85–0x0DF91` precede the possible substitute at `0x0DF9C` and storage as `CA90` at `0x0DFBE`. At `0x186A6–0x186BD`, the ECU uses `CA90` and `CA8C` to compute register `4E`. Selector 05 for both 003.2 and 002.4 reads `4E` at `0x2E1B2`. This supports the [cap interpretation](https://github.com/PoJD/canfuel/blob/27705499e10f3799c8951fa8d7cffc1a1de9c637/ecu/README.md#L418-L434). At saturation, 003.2 cannot establish the airflow removed by the limit. The display compares integer bins, so the top code alone also covers a load just below the limit in the same bin.

I reproduced 129/129 top codes on 81 under the project's full-throttle selection. Among steady samples inside the rpm and throttle limits, 3/339 reached the top code. These limits alone do not establish that learning was enabled. The midrange discrepancy therefore deserves further investigation.

**Requested resolution.** Exclude limited, near-limit and substitute readings from calibration targets and validate on whole drives held out of the fit. Treat 0.96 as an assumed reference.

**An overlooked comparison.** The [0/207 test](https://github.com/PoJD/canfuel/blob/27705499e10f3799c8951fa8d7cffc1a1de9c637/tools/test_altfactor.py#L60-L70) uses drive 19, before the [MAF swap](https://github.com/PoJD/canfuel/blob/27705499e10f3799c8951fa8d7cffc1a1de9c637/docs/engine-health/idle-log.md#L286-L306). Drive 24 had different groups. [25 September](https://github.com/PoJD/canfuel/blob/27705499e10f3799c8951fa8d7cffc1a1de9c637/test/fixtures/README.md#L122-L130) has the new meter and original body. Using 003 alone at 1,800–4,500 rpm and 20–35°, median estimated A6/model is 0.935 across 53 samples, 0.938 on nine steady samples. Only **one** steady sample is inside the adaptation window. The same steady calculation gives 0.711 on 3 October (75) and 0.617 on 81 (324). This supports a change around the October work. It does not isolate the body or establish saturation status on 25 September. These are descriptive ratios without an intake-temperature correction. Correct the test name and keep the September observations separate.

**Additional consumers.** Extend the [proposed cross-reference search](https://github.com/PoJD/canfuel/blob/27705499e10f3799c8951fa8d7cffc1a1de9c637/docs/engine-health/plan.md#L108-L125) beyond CA98/CA9A. The model routine also writes D0D6, D0D2 and D0D3 at `0x18687–0x18691`. D0D2 is differenced at `0x1669F–0x166AE`. A conditional path runs via CFEC at `0x16796`, CFDC at `0x0E340–0x0E351`, then into the calculation at `0x0E49D` leading to 0404, the 002.3 injection-time field. Check enabling conditions and transient effects before a model change. A static path gives no magnitude or proof of activation.

## A008.5 · Define the tolerance for alt1 before reading it

The [±0.02 prediction](https://github.com/PoJD/canfuel/blob/27705499e10f3799c8951fa8d7cffc1a1de9c637/docs/engine-health/plan.md#L450-L456) needs a time scale. I compared the product returned by `altfactor.factor` with `(C00D / 128) × (D0D5 / 128)` from 006.4 and 006.3. On loop1, 819/2,728 individual rows fall outside it even using the closer of the two possible intake codes. Among the 2,723 valid A6 inversions, 817 miss. The median signed error in every complete five-minute window stays within ±0.010. The groups are about 0.30 s apart. [altfactor.read](https://github.com/PoJD/canfuel/blob/27705499e10f3799c8951fa8d7cffc1a1de9c637/tools/altfactor.py#L141-L164) prefers 014 over 006 when both exist.

**Requested resolution.** Use synchronized 006.2–4 for the direct reference, explicitly align 003, and compare stable-window medians alongside point errors and coverage. Distinguish a measurement mismatch from a failure of the ECU model.

## Verified scope

[loop1](https://github.com/PoJD/canfuel/blob/27705499e10f3799c8951fa8d7cffc1a1de9c637/docs/engine-health/idle-log.md#L3728-L3767) has 006.4 fixed at −35.2% and 032 at −8.6/+7.0% after the stop. I reproduced A6 27–33 with five rejections. Only 51/2,723 exceed 30 and none reach 35. The [two cells per map](https://github.com/PoJD/canfuel/blob/27705499e10f3799c8951fa8d7cffc1a1de9c637/docs/engine-health/plan.md#L601-L615) cover the interval. The description that half the samples cross 30 needs correction. The proposed image built in memory matches the stated hash prefix `009782e4`, with four gain cells and one balance byte changed from 81. Static verification cannot establish the running ECU state.

The [reproduction script](A008.py) reads repository data. The original V04 is optional for the checks that use only the logs and the capture table. No ECU images are written. The ROM interpretation uses the project's bank mapping. I ran 78 tests across m59img, m96dis, altfactor, loadaxis and swingscan. All passed. The drive-level analysis uses VCDS logs, existing CAN-derived timings and the stored capture table. I did not reprocess the complete CAN corpus.

## Reproduction

Run [A008.py](A008.py) from the repository root at the reviewed revision with Python 3.10+. The first command covers lambda, scoring, A6 occupancy and the full-throttle counts. The second adds the map comparisons, the tolerance check and the diagnostic selector addresses. Keep the original V04 outside the checkout. The instruction paths in A008.4 were inspected separately with `ecu/m96dis.py`.

```sh
python3 -I docs/audit/engine-health/A008.py
python3 -I docs/audit/engine-health/A008.py /private/Beetle_AQY_original.bin
```
