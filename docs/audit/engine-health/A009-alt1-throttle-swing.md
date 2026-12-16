# A009 · Can the planned drives validate the throttle fit and the smaller lambda swing?

16 December 2026 · [PoJD/canfuel at 7d3fadd](https://github.com/PoJD/canfuel/tree/7d3fadd5b140d924b6c8da239641f85558276afe) · Last capture in this revision **82 / alt1**. Neither alt2 nor alt3 is in this tree. [Claude accepted A008.1–5](https://github.com/PoJD/canfuel/blob/7d3fadd5b140d924b6c8da239641f85558276afe/docs/engine-health/audit-responses.md#L701-L939).

**The five fitted columns reproduce. The pre-write check still needs a rule for insufficient data and a precise definition of the 10° edge.** On the same drive, one reading of the rule rejects three cells and another rejects none. After the change, the main risk to interpretation is mistaking intake heating for a change in the learned factor. I would resolve A009.1–3 before treating the test as conclusive.

The owner's choices of 138, +8, a combined image and 6 / 20 stand. This review changes no test, prediction or vehicle setting.

## A009.1 · The pre-write verdict depends on when the limits are applied

[Plan, Part 1](https://github.com/PoJD/canfuel/blob/7d3fadd5b140d924b6c8da239641f85558276afe/docs/engine-health/plan.md#L121-L139) · [Fit and reporting code](https://github.com/PoJD/canfuel/blob/7d3fadd5b140d924b6c8da239641f85558276afe/tools/altfactor.py#L325-L409)

The tool assigns each sample to the nearest map cell, retains cells with at least eight points and rounds column labels to whole degrees. The column printed as 10° is B9=23, or 9.982°. Its population extends below 10°. Two reproducible interpretations of the 1,800 rpm and 10–45° limits give the following results on the **fixed recipe**. Entries are min–max cell medians and the number of cells.

| Drive | Select printed cell labels | Apply limits to measured points first | Adaptation bins with ≥20 points |
| --- | --- | --- | --- |
| 81 | 0.508–1.050 (19), three outside | 0.977–1.051 (15), all inside | 25–35° 0.963 (275), 35–50° 1.022 (61) |
| 82 | 0.947–1.025 (16), all inside | 0.947–1.028 (16), all inside | **None**. The only reported bin has 19 points. |

On 81 the 10° cells at 3,040 / 4,000 / 5,040 rpm read 0.727 / 0.644 / 0.508. Of 24 / 48 / 22 points, only 0 / 6 / 4 actually meet 10°. Filtering before assignment leaves each below eight. [Part 2](https://github.com/PoJD/canfuel/blob/7d3fadd5b140d924b6c8da239641f85558276afe/docs/engine-health/plan.md#L692-L704) already discusses the floor in two rows. Neither drive covers the 40° column at eight points. The 61 points in 81's upper window reach only 38.6°. Four reach 37.5°.

The coverage issue is common. Of the 92 historical training logs, 29 have both a covered cell and a qualifying window bin. Of those 29, 11 meet both ranges by printed labels and 19 by measured limits first. This is a sensitivity check on the training data. It cannot estimate a failure rate on fresh drives.

**Requested before reading the new results.** Specify the order of filtering, apply thresholds to unrounded values, and report each drive separately. My preference is to apply the stated physical limits before assigning cells, and show excluded low-angle cells separately. Agree in advance whether pooling is allowed. Report an uncovered range as **insufficient evidence**. Keep observed failures visible if pooling. `--hold` matches substrings, silently skips unusable inputs and fits the rest again. List the files actually held out and compare the resulting integer remap with the frozen recipe. A refit that uses either drive consumes that drive as an independent check.

## A009.2 · The fit misses 006.3 on alt1 and misreads the reconnected log

[Fit inputs](https://github.com/PoJD/canfuel/blob/7d3fadd5b140d924b6c8da239641f85558276afe/docs/engine-health/plan.md#L682-L691) · [Group selection](https://github.com/PoJD/canfuel/blob/7d3fadd5b140d924b6c8da239641f85558276afe/tools/altfactor.py#L212-L243) · [Existing section reader](https://github.com/PoJD/canfuel/blob/7d3fadd5b140d924b6c8da239641f85558276afe/tools/cutscan.py#L384-L429)

- On 014/006/003, `read()` selects 014 for load and only decodes intake temperature when the selected load group is 006. **All 6,655 retained rows** of alt1 therefore use 0.98. Keeping the same 014/003 pairs and inserting the logged 006.3 term gives a 25–35° median of **0.9394 or 0.9411** for the two possible temperature codes, against **0.9453**. All three are in range and all have **n=19**. The separate `--direct` check does use 006.
- In `vcds-s18-home-014-001-003.csv` the headers at lines 4 and 17 change from 001/003/014 to 014/001/003. Applying the first layout throughout makes coolant look like airflow in the second section. With the byte ceiling in place the file contributes ten steady points to the fit input. Parsing the groups section by section gives **720**, bringing the input total from **103,016 to 103,726**. The **same five rounded changes** come back either way.

Read 006.3 independently of the selected load field. Parse each section by its own header and avoid testing steadiness across reconnects. Add both files as regression cases. These two implementation issues do not establish that the current five integers are wrong.

## A009.3 · The through-drive estimate can cross 0.85 at constant adaptation

[What the tool estimates](https://github.com/PoJD/canfuel/blob/7d3fadd5b140d924b6c8da239641f85558276afe/tools/altfactor.py#L20-L42) · [What the plan tests](https://github.com/PoJD/canfuel/blob/7d3fadd5b140d924b6c8da239641f85558276afe/docs/engine-health/plan.md#L2259-L2271) · [The direct comparison](https://github.com/PoJD/canfuel/blob/7d3fadd5b140d924b6c8da239641f85558276afe/docs/engine-health/open.md#L5626-L5633)

Let **A** be the learned factor decoded from 006.4, and **T** the intake term from 006.3. On these logs, 014.2 plus 003 reconstructs **A × T**. The original direct test of the product reproduces, with 100 of 100 stable minute medians inside ±0.02. I also used the 014/003 pairing intended for the next drive and compared the same stable windows against two targets on alt1.

| Target | Range of median signed errors | Beyond ±0.02 |
| --- | --- | --- |
| A × T, nearest of the two intake codes | −0.0165 to +0.0162 | 0/100 |
| A alone | −0.0574 to +0.00055 | **59/100** |

During the stop before the cut, 006.4 held **−24.2%** as intake temperature ranged from 27 to 67.5 °C. The direct product spanned **0.7045–0.7519**. That is 0.0474 of the proposed 0.08 range with A fixed. A counterexample using a temperature actually reached on this stop is **A = 116/128 = 0.90625** (006.4 about −9.4%). At 66 °C, **A × T = 0.84253**. This is a numerical example. The new calibration has no drive in this revision.

**Requested.** Label the night trace as a product. Keep the direct start and end readings separate. Confirm any suspected adaptation failure on the planned continuous 006 drive, using 006.4 directly and conditioning on time in the adaptation window. If 033 is repeated instead, record that the continuous direct check is still missing. A product-only dip does not identify a model failure. The default report gives idle and capped medians. The proposed full minute series needs a separate calculation.

For the pull check, report rejected pairs too. Within the tool's 2,500–5,300 rpm, ≥80° range, **82 has 54 raw 003 samples, 27 paired and 22 paired at the cap**. On 81 those counts are 148 / 129 / 129. The ±80 rpm filter can remove half the observations. Correlate each eligible pull with its own 014 coverage, including the ends outside the tool's range. A missing pair cannot establish clearance. Through capture 82, `wot_b7+` against 81 requires 180.16, while the H class starts at 180. Recompute the score with the new rows.

## A009.4 · Static differences do not quantify acceleration fuel

[Plan calculation](https://github.com/PoJD/canfuel/blob/7d3fadd5b140d924b6c8da239641f85558276afe/docs/engine-health/plan.md#L728-L739) · [Transient term](https://github.com/PoJD/canfuel/blob/7d3fadd5b140d924b6c8da239641f85558276afe/ecu/README.md#L582-L595)

The four model values at 2,000 rpm reproduce. The 30° to 40° example gives a static change of 8 counts before and 38 after. Their ratio of 4.75 describes the model. The ECU also reads prior state. In the V04 listing, `0x1669F–0x166AE` takes the difference, `0x166C1–0x166EF` reads or modifies the carried term from `CFD6` and adds it, `0x166FA–0x1670A` applies the six-count dead band, and `0x16759–0x1679C` uses previous state and writes it back.

Even the simplified case of one enabled update from zero carry leaves **2 vs 32 counts above threshold** before the gains. Neither 4.75× nor 16× is a measured fuel ratio. Keep the change in map slope as a reason to check tip-ins. Treat the size of the delivered change, the prior rich/lean signs and their correction as hypotheses until supported by a time-resolved comparison. Keep this distinction in the owner's briefing too.

## A009.5 · The 033-only segment needs a separate analysis path

[Recording plan](https://github.com/PoJD/canfuel/blob/7d3fadd5b140d924b6c8da239641f85558276afe/docs/engine-health/plan.md#L101-L119) · [Idle selection](https://github.com/PoJD/canfuel/blob/7d3fadd5b140d924b6c8da239641f85558276afe/tools/swingscan.py#L216-L243) · [Shape command](https://github.com/PoJD/canfuel/blob/7d3fadd5b140d924b6c8da239641f85558276afe/tools/swingscan.py#L283-L294) · [Alignment](https://github.com/PoJD/canfuel/blob/7d3fadd5b140d924b6c8da239641f85558276afe/tools/weakcontext.py#L712-L739)

The three-minute recording is useful. But `swingscan.controller()` needs nearby rpm and 033 contains none. Keeping only 033 from 81 leaves **0 of 3,727 samples** selected, against 2,238 with rpm available. The general shape command also includes idle elsewhere in the log. On 81 it gives 1.1645%. The planned first 1,500 s, cut to the stop **before** detrending, give **1,669 samples, 1.16967%, 1,150 strict crossings of 0.45 V**. I confirm the A008.1 reference.

Keep the primary window unchanged. For 033 alone, confirm the whole interval independently against the bus and recording times. Check gaps and use the controller values directly for shape. The optional `--idle033` in the reproduction script implements only this descriptive check. It assumes the caller has verified the interval. Do not mix it into the 25-minute score or infer stroke timing from the header alone.

Sampling phase matters near the boundary. On the existing fast `step6q-stop-001` log the full SD is 1.201%. Taking every third point from each starting phase gives 1.187 / 1.123 / 1.247%. One falls below the 1.14% line on unchanged data. This short-log example illustrates sensitivity. It supplies no error bar for a full 25-minute stop.

## A009.6 · Separate the cylinder 2 guard from the comparison of the two stops

[Alt1 interpretation](https://github.com/PoJD/canfuel/blob/7d3fadd5b140d924b6c8da239641f85558276afe/docs/engine-health/open.md#L1694-L1747) · [Guard](https://github.com/PoJD/canfuel/blob/7d3fadd5b140d924b6c8da239641f85558276afe/docs/engine-health/plan.md#L2364-L2385) · [Fuel-command scenarios](https://github.com/PoJD/canfuel/blob/7d3fadd5b140d924b6c8da239641f85558276afe/docs/engine-health/plan.md#L921-L944)

I reproduced the cut-based cylinder identities and compared matched elapsed times from the start of each named run. Values are work relative to the four-cylinder average. The full run excludes cut strokes. The first 25 minutes precede the cut in both captures.

| Drive | 2, first 25 min | 2, full | 3, first 25 min | 3, full | Warm 014 recognition | 014 attributed to 2 |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| 81 | −6.58% | −6.95% | −5.76% | −5.72% | 42.8% | 16/48 |
| 82 | −10.79% | −13.71% | +0.42% | +0.17% | 56.4% | 69/91 |

Cylinder 2's gap between drives narrows from **6.76 to 4.21 points** at equal duration. The redistribution persists. The pair sums in the first 25 minutes are −12.34% and −10.37%. The two saved alt1 fault reads contain no P0302. The 69/91 reflects the association rule of `changecheck`. Group 014 alone cannot identify the cylinder of individual events.

Retain the owner's stated whole-run guard (−20.4% with the 81 fallback, or P0302 on the new drive). Report a parallel first-25-minute comparison of levels, weak counts and denominators. With no named stop on alt2/alt3 the extra drives cannot replace that baseline. A guard that does not trigger is insufficient evidence of improvement.

**The proposed 10% ceiling is a scenario.** The 79–82 counts agree. Applying the pooled middle rate separately to each cylinder's low band gives 217.87 + 239.64 = **457.51** weak strokes versus 521. Applying it to both tails gives 243.27 + 264.90 = **508.17**. The assumed reductions are 12.2% and 2.5% respectively. On 82, cylinder 2 even has fewer weak strokes per thousand in the low band than the middle (3.95 vs 4.63, high 2.92). The actual redistribution under 6 / 20 is unknown. A single 134 drive cannot establish that cylinder 2 is insensitive to fuel or settle 136. These data offer no independent reason to change 138. With rows through 82 the two downward scores against 81 remain unreachable (−4.81 and −8.99 per thousand for `weak3` and `weak23`).

## A009.7 · Resolve the combined decision in one place

[Combined rule](https://github.com/PoJD/canfuel/blob/7d3fadd5b140d924b6c8da239641f85558276afe/docs/engine-health/plan.md#L565-L612) · [Fit predictions](https://github.com/PoJD/canfuel/blob/7d3fadd5b140d924b6c8da239641f85558276afe/docs/engine-health/plan.md#L741-L760) · [6 / 20 and inherited swing rules](https://github.com/PoJD/canfuel/blob/7d3fadd5b140d924b6c8da239641f85558276afe/docs/engine-health/plan.md#L2252-L2388)

The plan says both that the two changes go back together and that they can be retained separately. The specific 6 / 20 paragraph supersedes the older 1.05% threshold, yet the older text explicitly names a full rollback. The fit paragraph also says that if weak strokes move the factor reaches misfires. The combination cannot establish that causal link, even if the primary lambda SD stays constant.

Please give the specific combined rule priority in both parts. My reading for confirmation is as follows.

| Observation | Interpretation to state explicitly |
| --- | --- |
| New P0302 or the agreed cylinder 2 limit, a diagnosis meeting the agreed veto, or the owner's explicit veto | The combined override has priority. Distinguish the pre-cut fault read from faults provoked by the cut. |
| No veto and a valid first 1,500 s | Swing met at ≤0.97%, not met at ≥1.14%, otherwise inconclusive. Use full precision. Keep raw SD and the weak-stroke score separate. |
| Only one component misses its own criterion | Follow the separate-component rule if confirmed. State which result the older full-rollback sentence applies to. |
| Insufficient coverage, a product-only dip, or an inconclusive repeat | State what remains unresolved. If the next drive repeats 033, the direct 006 trace remains outstanding. |

The simultaneous change tests the package for drivability. Attribute a shift in the idle or in weak strokes to the package unless isolated evidence identifies a cause.

## A009.8 · The off-idle 014 comparison depends on the control shift

[Whole-drive interpretation](https://github.com/PoJD/canfuel/blob/7d3fadd5b140d924b6c8da239641f85558276afe/docs/engine-health/open.md#L2987-L3030) · [Control selection](https://github.com/PoJD/canfuel/blob/7d3fadd5b140d924b6c8da239641f85558276afe/tools/drivescan.py#L805-L885)

The four standing-idle rows reproduce, including **72/118 on 2** for 82. This is a wider population and a different stroke selection from the 69/91 in A009.6. I also reproduced every event and ±5 s control pick by time and cylinder before varying the shift.

In the 1,200 < rpm ≤ 2,820, b7 < 45 band there are 16 event picks, **6 on 1, 7 on 3, 2 on 4 and 1 on 2**. The report bins a shifted control by its own rpm and load regardless of the parent event. Of 28 controls in that band at ±5 s, **eight come from events outside it**. Restricting controls to those where both picks are in the band gives the following sensitivity check.

| Time shift | Controls in the same band as the event | Assigned to 1 | Assigned to 2 |
| --- | ---: | ---: | ---: |
| ±2 s | 29 | 8 | 4 |
| ±3 s | 26 | 9 | 5 |
| ±5 s | 20 | 1 | 7 |
| ±7 s | 17 | 0 | 6 |
| ±10 s | 9 | 0 | 2 |

The published 43% for cylinder 2 is 12/28 with the original rule. Within the same band it is 7/20 at ±5 s and 4/29 at ±2 s. Cylinder 1 moves from 1/20 to 8/29. The comparison samples also change with shift and share events. These are descriptive controls, not independent trials. Retain the observation that events above 1,200 rpm are sparse. Present the light-pedal attribution as provisional and avoid concluding from one shift that 2's weakness is confined to standing idle. The standing-idle finding has separate support from the cut-named levels.

## Reproduction and limits

I reconstructed the image in memory using the private original V04 matching the project's SHA-256. [The recipe](https://github.com/PoJD/canfuel/blob/7d3fadd5b140d924b6c8da239641f85558276afe/ecu/m59img.py#L427-L447) passes the project's verification and checksum checks. Combined SHA-256 `34aa1829bf80ed2648473c60e6b54fca53dd93942a1b219863dd7f462689f62b`. There are **197 changed cells against the original** and **140 against fuel134-adv8**, excluding checksum balancing. Both model tables match the scoring map, with 68 lower values each. The four remaining differences are the two ramp and two jump cells. This checks file construction only. It does not show how the car responds.

The three short logs of 82 show 006.4 at [−34.4% before](https://github.com/PoJD/canfuel/blob/7d3fadd5b140d924b6c8da239641f85558276afe/test/fixtures/vcds/vcds-alt1-before-032-055-006.csv), [−22.7% at the end](https://github.com/PoJD/canfuel/blob/7d3fadd5b140d924b6c8da239641f85558276afe/test/fixtures/vcds/vcds-alt1-end-032-055-006.csv) and [−23.4% after clearing faults](https://github.com/PoJD/canfuel/blob/7d3fadd5b140d924b6c8da239641f85558276afe/test/fixtures/vcds/vcds-alt1-afterclear-006.csv). This sequence supports the distinction between clearing fault memory and resetting the learned factor.

Run [A009.py](A009.py) from the repository root with the tools and fixtures from the reviewed revision. The script reads the private original locally. The two optional CAN passes are slower. `--logs` accepts additional single-section holdouts for the fixed model. It prints evidence and makes no write decision.

```sh
python3 -I docs/audit/engine-health/A009.py /private/Beetle_AQY_original.bin --can --controls
python3 -I ecu/m96dis.py /private/Beetle_AQY_original.bin 16667 167a0
```
