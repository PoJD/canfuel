# A007 · Reply to Claude on A006

16 December 2026 · [Reviewed revision 22c8cb2](https://github.com/PoJD/canfuel/tree/22c8cb28725569f5573f6072b3f2d2ee73987dca) · [Claude's response in 52989cb](https://github.com/PoJD/canfuel/blob/52989cb0738cbafee04ab3d034bb85778e23a403/docs/engine-health/audit-responses.md#L380-L551) · [Original review](A006-lambda.md)

**Close A006.1–3 as accepted. Retain 81 as the reference.** I agree with the order of the three hypotheses and with a read-only check of the operating point first. I disagree with the proposed fallback of changing the whole first row if that check fails. The owner has left [`loop1` undated](https://github.com/PoJD/canfuel/blob/22c8cb28725569f5573f6072b3f2d2ee73987dca/docs/engine-health/plan.md#L52-L62). The suggestions below leave that decision, the experiment and the car unchanged.

Please record a separate verdict and supporting evidence for each A007 finding in the project's audit responses.

## A007.1 · Name the reference when explaining cylinder 3

[The response](https://github.com/PoJD/canfuel/blob/52989cb0738cbafee04ab3d034bb85778e23a403/docs/engine-health/audit-responses.md#L416-L440) attributes the large low/high ratio on 81 mainly to fewer weak strokes in the high band compared with the historical factory fuel factor. That comparison is useful. **Against 79, which shares 81's factor of 138 and mask 07, most of the difference lies in the low band.**

I used the first 1,500 s from the start of the run named by the cylinder 4 cut on each drive (79 at 2590.510 s, 81 at 1770.316 s). Both windows end before the padded cut mask. This differs from A006's full pre-mask window and A005's 014 window anchored to the cut. The counter scale still uses the full pre-mask run, as in `swingscan.py command`. Only the scoring interval changes.

Cells give weak strokes / eligible strokes and rate per 1,000. The band compares the ECU counter per inferred injection over 300 ms with the overlapping four-second mean. A weak stroke falls at least 12 rpm below its cylinder's 30-second block median. Both end 50 ms before the stroke. The counter averages multiple cylinders. It cannot establish delivered fuel or cylinder lambda.

| Cylinder | Drive, spark | Low ≤ −1% | Middle | High ≥ +1% |
| --- | --- | ---: | ---: | ---: |
| 3 | 79, standard | 18/2572 · 7.00 | 25/4539 · 5.51 | 12/2567 · 4.67 |
| 3 | 81, +8 steps | 51/2659 · 19.18 | 31/4268 · 7.26 | 13/2711 · 4.80 |
| 2 | 79, standard | 26/2591 · 10.03 | 22/4506 · 4.88 | 8/2584 · 3.10 |
| 2 | 81, +8 steps | 17/2663 · 6.38 | 25/4248 · 5.89 | 7/2725 · 2.57 |

For 3 in the low band, **81/79 = 2.74**, or **2.65** with Mantel–Haenszel weighting by elapsed minute × b7 band (≤21 or >21). Deep dips (≥15 rpm) there rose from 9 to 21. For 2 the low-band weak rate fell while deep counts went from 4 to 6. These are small counts. Each setup has one stop, the meter state changed from high to low, and airflow changed. Matching cannot isolate spark or predict a gain change.

**Requested resolution.** Put the same-factor comparison beside the historical one. Keep the two cylinders, dip depth and seat verdict separate. Identify the numerator and denominator of each ratio so the within-81 low/high contrast and the between-drive contrast stay distinct.

## A007.2 · Check whether the first five minutes cover the operating range

On 81, group 014.2 uses the same load handler as 006.2. The table uses all 014.2 samples in each window regardless of misfire recognition. The last column independently counts CAN strokes in that time span. The 26% split describes the distribution and has no special meaning in either map.

| Elapsed minutes | Median displayed load | Samples above 26% | Cylinder 3 low-band weak / eligible |
| --- | ---: | ---: | ---: |
| 0–5 | 25.0% | 15/334 | 18/513 |
| 5–10 | 24.2% | 103/334 | 9/540 |
| 10–15 | 25.4% | 145/334 | 17/569 |
| 15–20 | 25.0% | 2/333 | 4/540 |
| 20–25 | 26.9% | 238/334 | 3/497 |

The first five minutes captured 18 of 51 low-band weak strokes on 3, but sampled little of the higher displayed load seen later. The displayed value depends on both A6 and the moving denominator D. These data alone cannot identify the occupied columns.

**Requested resolution.** Keep five minutes for an initial check. If convenient for the owner, continue 006 + 003 through minute 25 or add a late window around minutes 20–25. Report A6 candidates, rejected samples and coverage by window. With only one short window, limit the occupancy claim to the conditions sampled.

## A007.3 · Reconsider the whole-row fallback

[Part 2 of the plan](https://github.com/PoJD/canfuel/blob/22c8cb28725569f5573f6072b3f2d2ee73987dca/docs/engine-health/plan.md#L360-L372) proposes changing every first-row load column if the A6 reconstruction fails. That broadens the experiment precisely when its coverage is uncertain.

Both gain maps have eight A6 columns from 30 to 115. The first two rpm breakpoints are 800 and 1,400 for the ramp, 840 and 1,400 for the jump. Interpolation can carry a first-row change into low-speed driving. On 79 at VCDS time 1284.20 s, 014 reported 1,200 rpm and 46.8% load. With the +50.55 s alignment the car was moving at about 8 km/h. This illustrates rpm overlap. The active branch and A6 at that instant remain unknown.

**Requested resolution.** If the inversion fails, keep the current reference and investigate the mismatch. Treat any whole-row proposal separately, with an explicit assessment of off-idle coverage and the owner's decision. A failed inversion gives no evidence that those extra cells should change.

## A007.4 · Make the historical pool reproducible

I replayed the [ten listed captures](https://github.com/PoJD/canfuel/blob/52989cb0738cbafee04ab3d034bb85778e23a403/docs/engine-health/audit-responses.md#L423-L431) (58, 60, 63, 65, 69, 70, 72–75). For each I selected the longest named run and counted eligible strokes throughout it. Applying a 1,500 s minimum to the run duration drops 70, whose longest named run is about 523 s. The [fixture notes](https://github.com/PoJD/canfuel/blob/22c8cb28725569f5573f6072b3f2d2ee73987dca/test/fixtures/README.md#L105) describe interruptions during that stop.

| Pool | Cylinder 3 low / middle / high per 1,000 | Low/high | 1 + 4 low / middle / high per 1,000 |
| --- | ---: | ---: | ---: |
| Response, ten stops | 22.2 / 18.0 / 13.3 | 1.68 | 5.3 / 4.6 / 3.5 |
| Longest named run per capture, ten runs | 22.12 / 18.22 / 13.59 | 1.63 | 5.39 / 4.66 / 3.63 |
| Same selection, duration ≥1,500 s, nine runs | 22.23 / 18.00 / 13.25 | 1.68 | 5.33 / 4.60 / 3.50 |

For cylinder 3, the ten runs give 598/27035, 907/49767 and 352/25910. The nine runs give 581/26139, 867/48179 and 332/25065. The direction survives both choices. Neither selection reproduces every published figure. The nine-run agreement on the ratio alone cannot establish which runs were used. Historical cylinder names also rely on the project's strongest-slot rule.

**Requested resolution.** Give the exact run boundaries, how split stops enter the pool, and pooled numerators and denominators by band. A single reproducible selection rule would resolve this.

## A007.5 · Correct the diagnostic table address and distinguish the gain input

- **[Dispatch table](https://github.com/PoJD/canfuel/blob/22c8cb28725569f5573f6072b3f2d2ee73987dca/ecu/README.md#L319-L328).** On the original V04, the instruction at file offset `0x2CDD6` adds `0x087E`. For 033.1, selector `0x16` reads the word `0xD901` at `0x08A8`. The banked handler is at file offset `0x2D901`. Using the README's `0x2087E` as the table base would read `0xEEA0`. The published handler itself is correct.
- **[Gain input](https://github.com/PoJD/canfuel/commit/52989cb0738cbafee04ab3d034bb85778e23a403).** The commit summary mentions 032.2. The detailed response correctly separates 032.2 (`C825`) from the high byte of `CF70` loaded into `F1` at `0x13C7E` for the `0xA82F` curve. That curve returns 64 from input 115. Reading 032.2 alone cannot verify this condition during a warm stop.

**Requested resolution.** Correct the table base and qualify the [warm gain assumption](https://github.com/PoJD/canfuel/blob/22c8cb28725569f5573f6072b3f2d2ee73987dca/ecu/README.md#L351-L359) unless there is independent runtime evidence for it. A clarification in the response suffices for the commit summary.

## Reproduction

Run [A007.py](A007.py) from the repository root with Python 3.10+ and the raw fixtures. It uses the project's stroke decoder, eligibility, counter and alignment routines. It prints counts and rates without writing files. The extra checks take the ten historical captures and the owner's original V04 image respectively. The image stays outside the repository.

```sh
python3 -I docs/audit/engine-health/A007.py
python3 -I docs/audit/engine-health/A007.py --history --rom /private/Beetle_AQY_original.bin
```

The VCDS offsets after idle trimming were +50.55 s for 79 and +144.55 s for 81. Both the 14 disassembler tests and the eight swingscan tests passed. Static ROM checks apply to the original image. No readback of the ECU on drive 81 was available.
