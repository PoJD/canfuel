# A011 · Drive 85 and the next image

17 December 2026 · [PoJD/canfuel at 0c604e54](https://github.com/PoJD/canfuel/tree/0c604e543448d7d85a14ddc46e8dd7a1735a48e1) · [Plan under review](https://github.com/PoJD/canfuel/blob/0c604e543448d7d85a14ddc46e8dd7a1735a48e1/docs/engine-health/plan.md#L22-L47) · [Reproduce](A011.py)

**I would separate the spark change from the next idle test.** The proposed 3/4 split is a reasonable experiment. The strongest evidence is the pair balance on 78, a single stop without independently confirmed cylinder names. The split can test that observation. A single drive cannot establish the cause of 2's deficit. Before scoring it, make the analysis use the names from 202 and check the crank wheel's learned state. Leave the owner's decision on the ignition leads in place.

**The existing 199-cell `fuel34b-adv8-swing6-throttle-gate` is the comparison that would give 020 a baseline on the new fuel mask and fitted throttle model.** This is a recommendation for the owner's decision. No extra drive on the current image is assumed. The 219-cell image and its fuel fallback both add the same spark changes. A return to the latter does not undo those changes. Decide the response to adverse or missing spark data independently of the fuel decision, including when both fail.

## What checked out

- I recomputed the measured fields of 85 with the published 5,270 s cutoff. Every field returned by `changecheck.measure` matches the saved CSV at its stored precision. Against 81 the two directional hits, five unchanged calls and two inconclusive weak-stroke calls reproduce. The [five A010 responses](https://github.com/PoJD/canfuel/blob/0c604e543448d7d85a14ddc46e8dd7a1735a48e1/docs/engine-health/audit-responses.md#L1052-L1122) are accepted. Direct reporting by pull is still manual.
- The detrended controller spread is **0.776%** on the second log's [230, 1730) s interval with 1,669 samples and 1,005 crossings of 0.45 V. The separate 033 log, wholly inside the same stop, gives **0.783%** over 604 samples. The raw `lambda_sd` of 1.155% measures something different. The reduction in swing is convincing. A reduction in weak strokes remains unproven.
- The saved snapshots show 006.4 moving from −10.2 to −1.6%, and 032 moving from 0/0 to −4.7/+3.9 and then −5.5/+3.9. Of 16 fault reads, six are clear and ten have P1240 alone following the known cut. No P0302 was stored. Detection sensitivity was limited at the main stop.
- I verified the V04 original by SHA-256, rebuilt each recipe in memory, checked the actual axes and compared bytes outside the checksum balancing area. Relative to 85 the proposed image changes **39** bytes, comprising one mask, 16 fuel values, two gate values and 20 spark values. The mask plus 16 fuel values distinguish the two 219-cell images. No ECU read-back was available.

| Recipe ending | Cells vs original | SHA-256 |
| --- | ---: | --- |
| 85, fuel134 with throttle | 197 | `34aa1829bf80ed2648473c60e6b54fca53dd93942a1b219863dd7f462689f62b` |
| fuel34b with gate | 199 | `cf9e15fcc33bb99ad384d53bebbbfef3e3af0aa902c45446e0563ab045b3a434` |
| fuel34b with gate and WOT | 219 | `f9f57f236dce48a2eaf0fa4dc939623607ddb1b7664b56f482f195ba2d33d5fc` |
| fuel134 with gate and WOT | 219 | `feed2440ecc1e26c7febc83ec0fef50b7cbcee747c814de1f261b78edc034f7b` |

## A011.1 · The 202 result never reaches the scoring code

[202 decision](https://github.com/PoJD/canfuel/blob/0c604e543448d7d85a14ddc46e8dd7a1735a48e1/docs/engine-health/plan.md#L352-L369) · [Local assignment](https://github.com/PoJD/canfuel/blob/0c604e543448d7d85a14ddc46e8dd7a1735a48e1/tools/name202.py#L104-L122) · [Run construction](https://github.com/PoJD/canfuel/blob/0c604e543448d7d85a14ddc46e8dd7a1735a48e1/tools/cylscan.py#L371-L402)

The full minute works. The 67 samples give slot 0 for 2 at r = −0.476 and +3.21 s relative to 4,346.14 s. The nearest rival is −0.204. The cut of 4 independently gives slot 0. Splitting into 33 and 34 samples and searching each half afresh selects the same best slot, but **both halves abstain** under the two-part verdict because the runners-up reach −0.277 and −0.255. The proposed two-minute sample is sensible. Performance with a learned wheel still needs checking.

`name202.py` assigns a local `run.slot2` and prints its deviation. A separate `changecheck` run rebuilds the runs. Without a known cut it can accept the strongest-slot guess. That procedure also uses a margin unrelated to 202 to decide whether the run is named.

**Regression on the same first 1,500 s of 85.** I ended the engine series at 3,870 s before any physical cut, hid the filename key and reran the default idle finder. It confidently reports `named=True`, slot 2. Compare the levels in percent.

| Source | 1 | 2 | 3 | 4 |
| --- | ---: | ---: | ---: | ---: |
| 202 and cut agree | +8.17 | −10.81 | +0.97 | +1.68 |
| Default when cut evidence is absent | +1.68 | +0.97 | −10.81 | +8.17 |

This swaps both pairs internally. The pair totals will never detect this error. The saved row for 85 benefited from its known cut. The next drive is exposed.

**Requested correction.** Bind the accepted 202 result to that capture and continuous run, with its reference stroke, clock and confidence. Feed the same assignment into the minute tables, weak-stroke metrics, cylinder shares and 014 attribution. If unresolved, suppress named metrics and keep the independently available pair totals. Add a regression that ingests 202 and reproduces the first row above with the cut key withheld. Keep the 202 segment in the same idle run as the scored minutes.

Remove the old fuel pattern as a veto on the first new drive. The [new prediction](https://github.com/PoJD/canfuel/blob/0c604e543448d7d85a14ddc46e8dd7a1735a48e1/docs/engine-health/plan.md#L301-L337) puts 1 between −8 and −1%, while the validation still expects 1 strongest by 8–12%. A successful correction could therefore invalidate its own evidence. Check phase consistency, timing and independent wheel parity where available. Never choose the rotation by the desired outcome.

## A011.2 · The forecast uses the wrong part of the spark table

[Forecast](https://github.com/PoJD/canfuel/blob/0c604e543448d7d85a14ddc46e8dd7a1735a48e1/docs/engine-health/plan.md#L2225-L2259) · [Load estimate](https://github.com/PoJD/canfuel/blob/0c604e543448d7d85a14ddc46e8dd7a1735a48e1/tools/altfactor.py#L145-L178)

For each 003 sample at ≥80° inside a CAN pull I reconstructed A6 using the project's own fit and interpolated the difference of the two 16 × 16 surfaces at its speed and load. Bands include the lower edge. These are sample-weighted medians. A6 is estimated from the ECU's displayed air and speed, with uncertainty from rounding and extrapolating the fit. Table differences precede integer arithmetic, map blending, other corrections and knock control.

| rpm | Samples | Median A6 | In 120–128 | Observed 003.4 | Median table change | Planned change |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| 4,500–5,000 | 112 | 140.4 | 1 | 21.8° | +1.14° | +2.2° |
| 5,000–5,500 | 134 | 136.9 | 0 | 22.5° | +1.96° | +3.0° |
| 5,500–6,000 | 60 | 131.8 | 11 | 24.4° | +2.45° | +3.0° |
| 6,000–6,500 | 28 | 121.5 | 19 | 32.3° | +1.60° | +1.5° |

Only **1 of 246** samples at 4,500–5,500 falls in the assumed band. In third gear alone the first two bands give A6 of 141.7 and 137.4, with changes of +0.78° and +1.88° over 8 and 10 samples. The first two aggregate differences from plan exceed its 0.75° tolerance even before knock correction. A smaller increase on 003.4 cannot by itself diagnose retard.

The original also has a second path. Slot `0440` points at `0xB72C` and `0448` at `0xB986`. At `0x20F99–0x20FD4` the ECU combines their results with a weight from `D08D`. The branch at `0x20F85` can select `0454` instead. Neither the active weight nor the branch was measured here. Interpolation also gives some change below 4,600 rpm, including within S4's lower band. Revise the forecast and report the uncertainty. Do not increase the cells to make the earlier prediction come true.

## A011.3 · Separate the fuel mask from the spark decision

[Fuel path](https://github.com/PoJD/canfuel/blob/0c604e543448d7d85a14ddc46e8dd7a1735a48e1/ecu/README.md#L100-L119) · [Decision rule](https://github.com/PoJD/canfuel/blob/0c604e543448d7d85a14ddc46e8dd7a1735a48e1/docs/engine-health/plan.md#L2260-L2286)

The 16 changed fuel cells are confined to the first two rows. The **mask is global**. The unchanged 4,000 rpm row at `0x92CC` is 132 across all eight columns. If that endpoint is held and the path at `0x1F08A` is active, mask 07 → 06 removes the factor on cylinder 1. Its multiplier would move from 132/128 to unity, about **−3.03% relative** before other corrections. The flags and actual cylinder dose at full load remain unobserved. The older note at plan line 1489 already raises the scope issue but gives a range ending at 130.

There is no 020 baseline on the fitted model. The probe voltage of 0.865 V is consistent with the rich side of the [switching sensor](https://www.bosch-mobility.com/en/solutions/exhaust-gas-treatment/switching-type-lambda-sensor/). It gives no quantitative mixture margin for cylinder 1. Treat the older runs as context. A combined change can measure the combined result only. I would defer the WOT change pending a same-mask comparison under controlled conditions with appropriate mixture and knock instrumentation.

The rule also allows a concentrated event to disappear into a mean. For example, a single 12° sample on 2 and nine zero samples, all other cylinders zero, would yield 1.2° summed and a 10% incidence on 2. In the absence of an audible warning it passes even the numerical criterion for a further step on each of two such drives. Report maxima, persistence and repeat events for **all four** by pull. An unexplained excursion, missing coverage or an adverse result takes precedence over a low mean. Do not use this illustration as a new calibration limit.

## A011.4 · Full-load sample selection changes the verdict

[S4 definition](https://github.com/PoJD/canfuel/blob/0c604e543448d7d85a14ddc46e8dd7a1735a48e1/docs/engine-health/open.md#L3593-L3622) · [Pull classes](https://github.com/PoJD/canfuel/blob/0c604e543448d7d85a14ddc46e8dd7a1735a48e1/tools/changecheck.py#L858-L882)

Reusing S4's 014.2 ≥80% filter would drop **99 of 290** direct 014 samples inside CAN pulls above 4,700 through 6,000 rpm on 85. In third gear it drops **5 of 25**. The three logged groups arrive at different times. The median 003 minus 014 timestamp is +0.60 s in part one and −0.30 s in part two. Associate each 020 sample at its own time with the CAN throttle and rpm, after fitting each segment. Report unpaired coverage, boundary sensitivity and separate 4,700–5,300, 5,300–6,000 and higher bands. A test ending at 6,000 cannot validate the top rows.

A historical sensitivity check on 55's drive-b file reproduces the S4 fraction for cylinder 2 using same-row selection over 5,300 through 6,400 rpm. It gives **42/82 (51.2%)**, falling to **25/61 (41.0%)** when capped at 6,000. That crosses 50% in this sub-band. The planned rule pools a wider range. This example tests selection sensitivity only.

The 5,270 s cutoff leaves 24 CAN pulls. The b7 classifier returns **11 H and 13 unclassified**. The complete capture has two later pulls, including one further H, without corresponding 014/003. At the fitted offsets the six direct top codes occur within 0.35 s of reopening. Four survive same-pull pairing out of 182 pairs at 2,500–5,300 rpm, and eight of the 24 pulls have no such pair. The sustained cap is absent in the covered data. The literal zero-paired-cap criterion was missed.

The [fixture note](https://github.com/PoJD/canfuel/blob/0c604e543448d7d85a14ddc46e8dd7a1735a48e1/test/fixtures/README.md#L120) gives +139.5 s for the first log. For 014 above 2,500 rpm the mean absolute deviation from the displayed bin centre is **328 rpm** there versus **13 rpm** at +143.42 s. Use a fitted offset for each part. A few hundredths of a second can change inclusion at an edge. Preserve the 006.4 endpoint improvement separately from the open within-drive stability question. Two snapshots cannot rule out an intervening excursion.

## A011.5 · Verify learned state before the scored stop

[Detection code](https://github.com/PoJD/canfuel/blob/0c604e543448d7d85a14ddc46e8dd7a1735a48e1/ecu/README.md#L687-L732) · [Gate rule](https://github.com/PoJD/canfuel/blob/0c604e543448d7d85a14ddc46e8dd7a1735a48e1/docs/engine-health/plan.md#L2152-L2190)

The bit checked at `0x125D4` is bit 0 of C012. The 204 handler at `0x2DE90` shifts C012 left four positions. For band 1 the test is **`int(204.1, 2) & 0x10`**. On the home 014/203/204 log, `00000001` at +403.10 s lacks it. The first positive is `00010001` at +441.78 s, followed by `00010000` and eventually `00110001` at +652.10 s. Low bits fluctuate. A nonzero byte alone is insufficient.

Part 1 currently samples 204 before the start and after 25 minutes. Check it once more after relearning and **before** the scored idle, with no restart in between. If unverified, keep recognition coverage and CAN results but leave the sensitive 014 rate unscored. The current tool excludes the rate for 85 by filename. Also exclude unverified intervals from named shares on future drives. A new flash between clearing P1240 and the next measurement would confound any inference about clearing codes alone.

**The proposed one-event rollback test has a counterexample on the old gate.** In the later stop after learning, 014 rises by 12 at +988.41 s of the first home log. Recognition is active at both ends, load 22.6 → 21.1%. The weakest matching residual is −10.25 rpm, above the project's −12 rpm weak-stroke cutoff. It remains above that cutoff at ±0.10 s. This stop had extra electrical load and is excluded from the main idle comparison. It demonstrates that a disagreement can occur before any gate change. Check exposure and repeated excess in the newly admitted load band against a shared band. A missed CAN match alone cannot identify a false ECU count.

## A011.6 · Freeze comparable windows and make the rules exhaustive

[Fuel predictions](https://github.com/PoJD/canfuel/blob/0c604e543448d7d85a14ddc46e8dd7a1735a48e1/docs/engine-health/plan.md#L301-L338) · [Scoring](https://github.com/PoJD/canfuel/blob/0c604e543448d7d85a14ddc46e8dd7a1735a48e1/tools/changecheck.py#L1054-L1151)

Use the first 25 uninterrupted minutes for the direct comparison, counting the two minutes of 202 separately. Keep the published historical row. The first 25 minutes of the main stop span CAN [2051.163, 3551.163) s.

| Window | Weak 1/4 per 1,000 | Weak 2/3 per 1,000 | All per 1,000 | Level of 2 |
| --- | ---: | ---: | ---: | ---: |
| First 25 min | 28/19,935 = 1.40 | 141/19,935 = 7.07 | 4.24 | −10.81% |
| First 30 min before cut | 30/23,924 = 1.25 | 155/23,924 = 6.48 | 3.87 | −11.42% |
| Stored CSV, mixed windows | 1.25 | 6.48 | 3.63 | −11.66% |

The published d2 pools warm windows. The pair rates use a pre-cut interval. The whole main run gives −12.31%. The first and fifth five-minute windows of the matched interval give −5.46% and −13.41%, yet the last has fewer weak strokes on 2 (11 vs 14). Report the level and the rate separately. The wheel tracker marks the pair estimate unsettled on 85, but the cut independently reproduces both pair rates exactly.

With noise frozen through 85 and only 85 as reference, `changecheck.needs` gives the following boundaries.

| Prediction | Boundary for a directional hit | Consequence |
| --- | ---: | --- |
| weak23− | ≤ −9.98 per 1,000 | Impossible |
| weak14+ | ≥ 14.12 per 1,000 | Already beyond the adverse boundary of 6 |
| d2+ | ≥ −1.03% | Part of the predicted −6 to +6 range will be inconclusive |
| d1− | ≤ +2.82% | Can score before reaching the target |
| cover014+ | ≥ 76.17% | A hit can miss the 95% target |

Keep the statistical score descriptive. Define the decision on raw counts, named windows and verified coverage. Specify what “end” means before viewing the result, for example the final five complete minutes of the 25. Give adverse conditions precedence over a later recovery. If 2 ends at −9% without five consecutive minutes below −10%, or pair 1/4 is exactly 6, the current wording leaves a gap. Mark such cases and missing names as inconclusive. Keep the original predictions visible alongside any amendments.

## Reproduction

Run [A011.py](A011.py) from the reviewed checkout. The script reads only project data and the optional private original. It prints per-pull coverage and the cylinder-label regression. The script needs the fixtures for 85 and the drive-b VCDS log of 55. The 45 image-tool tests, three 202 tests including the full capture and the new high-group parser test passed. The complete repository suite was outside this review.

```sh
python3 -I docs/audit/engine-health/A011.py
python3 -I docs/audit/engine-health/A011.py /path/to/private-original.bin --row
python3 tools/changecheck.py check 85 --expect lambda_sd- weak23- weak3- weak14= fuel_lh= rpm= advance= air= wot_b7+ --before 81
```
