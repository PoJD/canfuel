# A010 · alt2 and alt3 before the write

17 December 2026 · [PoJD/canfuel at fd1f2579](https://github.com/PoJD/canfuel/tree/fd1f2579e48a25add66cf89a3f1a1965906369b4) · Captures **83 and 84** on `fuel134-adv8`, with 81 and 82 as references. The evidence stops at 84. [Claude accepted A009.1–8](https://github.com/PoJD/canfuel/blob/fd1f2579e48a25add66cf89a3f1a1965906369b4/docs/engine-health/audit-responses.md#L949-L1045).

**Both drives pass the frozen throttle model check. On the existing calibration, all 14 CAN pulls reach the top code of 014.2 at least once.** These results answer different questions. One checks the proposed map against steady samples. The other shows what the ECU reported at full throttle on the road. The high b7 medians can coexist with the top code.

**The opening idle on 84 has 34 counter rises in 560.4 active seconds.** A second, hot stop accounts for the remaining rise. Two alternating positions in the firing order carry most of the weak strokes, but these logs cannot identify the cylinders. The agreed comparison for cylinder 2 stays with 81 and 82.

## Verified baseline · The throttle check survives removal of any single visit

[Check rule](https://github.com/PoJD/canfuel/blob/fd1f2579e48a25add66cf89a3f1a1965906369b4/docs/engine-health/plan.md#L617-L638) · [Frozen-map calculation](https://github.com/PoJD/canfuel/blob/fd1f2579e48a25add66cf89a3f1a1965906369b4/tools/altfactor.py#L437-L459) · [H23](https://github.com/PoJD/canfuel/blob/fd1f2579e48a25add66cf89a3f1a1965906369b4/docs/engine-health/open.md#L5701-L5715)

I applied the same samples to the original and proposed surfaces, with no refit or pooling. The first file of 83 ends at cranking and contributes zero eligible rows. Both main logs lack continuous 006.3, so the estimate uses the agreed intake term 0.98. The window column below estimates the factor the adaptation would approach at 25–35°. The cell ratios use the 0.96 reference.

| Drive | Covered cells | Cell medians, original → proposed | Window, original → proposed | Samples | Visits | Proposed window with one visit removed |
| --- | ---: | --- | --- | ---: | ---: | --- |
| 83 | 10 | 0.6533–0.9398 → 0.9625–1.0249 | 0.6570 → **0.9665** | 93 | 24 | 0.9623–0.9779 |
| 84 | 11 | 0.6790–1.0210 → 0.9984–1.0477 | 0.6557 → **0.9871** | 56 | 9 | 0.9803–0.9879 |

A visit ends at a gap over 1.4 s between eligible samples or a section boundary. The longest visits supply 21/93 and 27/56 samples. Removing each visit in turn leaves the **window median** inside 0.90–1.05. This sensitivity check does not retest coverage of each cell. The 35–50° window has only 3 and 11 samples, short of 20. The 40° column receives zero and one point respectively, short of eight per cell. Maximum measured angles among eligible cell points are 37.3° and 38.6°. The assessment rule was chosen after 83 had been inspected both ways and before 84 was opened, as recorded in A009.1.

## A010.1 · A high b7 reading can coincide with a capped pull

[H23 result](https://github.com/PoJD/canfuel/blob/fd1f2579e48a25add66cf89a3f1a1965906369b4/docs/engine-health/open.md#L5701-L5708) · [Pull rule](https://github.com/PoJD/canfuel/blob/fd1f2579e48a25add66cf89a3f1a1965906369b4/docs/engine-health/plan.md#L2217-L2238) · [Pair selection](https://github.com/PoJD/canfuel/blob/fd1f2579e48a25add66cf89a3f1a1965906369b4/tools/altfactor.py#L244-L278) · [CAN pulls](https://github.com/PoJD/canfuel/blob/fd1f2579e48a25add66cf89a3f1a1965906369b4/tools/drivescan.py#L906-L957)

The drive medians reproduce at **186.21 and 185.58**. The acceleration-based torque ratios are 1.095 and 0.981 under the project's vehicle assumptions. Only five pulls per drive qualify for a b7 letter. The first scored pull on 84 is intermediate at 179.04.

I kept two separate counts. **Paired** uses the original CSV row and ±80 rpm rule, with both timestamps inside the same CAN pull and 003 at ≥80° and 2,500–5,300 rpm. **Direct** reads 014.2 at its own timestamp inside the CAN pull, with 014.1 at 2,500–5,300 rpm. Each fraction is top codes (99.5%) over samples. A dash means no coverage.

| Pull in time order | 83 b7 | 83 paired | 83 direct | 84 b7 | 84 paired | 84 direct |
| ---: | --- | ---: | ---: | --- | ---: | ---: |
| 1 | H | — | 7/7 | b | 6/6 | 7/7 |
| 2 | H | — | 4/4 | H | 7/7 | 8/8 |
| 3 | — | 1/1 | 2/2 | H | — | 10/10 |
| 4 | H | 2/3 | 4/5 | — | — | 4/4 |
| 5 | H | 2/2 | 5/5 | H | — | 5/5 |
| 6 | H | 6/6 | 7/7 | — | — | 1/3 |
| 7 | — | — | 2/2 | H | — | 7/8 |
| **Total** | **HHHHH** | **11/12** | **31/32** | **bHHHH** | **13/13** | **42/45** |

Across the files, `altfactor.py` gives 38 and 47 raw 003 samples, 12 and 16 paired, 11 and 15 at the top. On 84 two pairs have 003 outside the seven CAN pulls and another has 014 before its pull. The median time difference between fields on the same row is **0.60 s** on both drives. Pairing alone leaves **eight of the fourteen pulls unread**, including 84's third pull with ten direct top codes.

Trimming 0.30 s from both edges gives 30/31 and 39/41 direct. Under an additional ±0.10 s shift, all seven pulls on each drive still have a top code. This shows saturation of the reported load. The amount of airflow above the cap cannot be measured from these fields.

**Requested.** Report the CAN pull number, b7 eligibility, same-pull pairs and direct 014 coverage together. Preserve the agreed paired criterion and label direct readings as a separate check. An empty paired column leaves that criterion unresolved even where the direct evidence is strong.

## A010.2 · The 180.2 score is tied to the history through 82

[Published number](https://github.com/PoJD/canfuel/blob/fd1f2579e48a25add66cf89a3f1a1965906369b4/docs/engine-health/plan.md#L2221-L2228) · [Noise and threshold](https://github.com/PoJD/canfuel/blob/fd1f2579e48a25add66cf89a3f1a1965906369b4/tools/changecheck.py#L1035-L1127) · [Capture rows](https://github.com/PoJD/canfuel/blob/fd1f2579e48a25add66cf89a3f1a1965906369b4/docs/engine-health/captures.csv)

Using 81 alone as reference (159.7), `cc.needs` gives **180.15988 through 82, 176.30512 through 83 and 172.45036 through 84**. The estimated noise falls from 7.234 to 5.871 to 4.508 as the consecutive same-image differences enter. Even the intermediate pull class could exceed the last numerical threshold. The separate H classification still starts at 180 and uses at least two eligible seconds per pull.

**Requested.** Keep 180.2 labelled as the original prediction and give the history cutoff for a recomputed score. Report the individual H/b/L classes independently. A score calculated on a history that includes a new observation can move again. This review changes no threshold.

## A010.3 · Separate the stops and the low-load intervals

[S3](https://github.com/PoJD/canfuel/blob/fd1f2579e48a25add66cf89a3f1a1965906369b4/docs/engine-health/open.md#L3027-L3037) · [The 2,360 rpm rise](https://github.com/PoJD/canfuel/blob/fd1f2579e48a25add66cf89a3f1a1965906369b4/test/fixtures/vcds/vcds-alt3-014-033-003.csv#L1498-L1499)

Each adjacent 014 interval must be positive, at most 2.5 s, active at both ends and wholly assigned to the same category by its endpoints. Standing runs use the 30 s CAN rule. I exclude intervals touching the padded cut on 82. A positive change counts as one **rise**, with the total counter increment reported separately. A +24 interval contributes one rise.

| 84 standing interval, CAN seconds | Oil at endpoints | Active seconds | Rises | Counter sum | Rises per active minute |
| --- | --- | ---: | ---: | ---: | ---: |
| 74.760–650.850 | 45 → 71 °C | 560.40 | 34 | 408 | **3.64** |
| 1,631.796–1,680.803 | 98 → 97 °C | 48.50 | 1 | 12 | **1.24** |
| Both | | 608.90 | 35 | 420 | **3.45** |

The published 35 in 10.1 active minutes pools both stops. The later stop is too short for the long warm comparison. On 83 the 30.9 s opening idle falls between the two 014 logs. Its count is unknown.

| Outside standing runs | Active seconds | Rises | Counter sum | Rises/min | Rises at ≤1,200 rpm | Light-load rises / active seconds |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| 82 | 1,401.66 | 38 | 481 | 1.63 | 30 | 7 / 88.08 |
| 83 | 727.54 | 3 | 48 | 0.25 | 3 | 0 / 14.40 |
| 84 | 698.06 | 3 | 37 | 0.26 | 2 | 1 / 19.77 |

The final column requires **1,700–2,900 rpm and CAN b7 <45 at both ends**. On 84, VCDS 1,347.39–1,348.29 s shows 0 → 13 at 2,360 rpm, 25.4% load and recognition active throughout the two readings. CAN b7 is 37 → 35 and the car is travelling at 48.1 km/h at the end. Seven rises on 82 also meet this definition. This contradicts the statement that all such rises came with recognition off. The shorter drives offer little comparable exposure here. Even the much broader category outside long stops includes short stops and slow rolling.

**Requested.** Split 84's two stops, correct the light-load statement and give active time for the band under discussion. Keep rises separate from weighted counts. For example, dividing 481 by the idle weight of 12 gives 40.08 and a rate of 1.72 on 82, whereas the number of positive intervals is 38. The mixed operating conditions preclude a sixfold improvement claim for cruising.

## A010.4 · What the opening idle can tell us without cylinder names

[Idle interpretation](https://github.com/PoJD/canfuel/blob/fd1f2579e48a25add66cf89a3f1a1965906369b4/docs/engine-health/open.md#L1764-L1788) · [Residuals and standing runs](https://github.com/PoJD/canfuel/blob/fd1f2579e48a25add66cf89a3f1a1965906369b4/tools/cylscan.py#L344-L398) · [033 selection](https://github.com/PoJD/canfuel/blob/fd1f2579e48a25add66cf89a3f1a1965906369b4/tools/swingscan.py#L234-L268)

The strongest position leads by only 0.83 rpm on the opening idle and 1.07 on the second. Both runs remain unnamed. I kept the four local positions in `cylscan.Run` by stroke index modulo four. Their numbering is arbitrary and applies to the opening idle only.

| Local position | Strokes with residual | At or below −12 rpm | At or below −15 rpm | Weakest in 34 rise windows |
| --- | ---: | ---: | ---: | ---: |
| A | 3,833 | 13 | 3 | 0 |
| B | 3,834 | 39 | 10 | 14 |
| C | 3,833 | 21 | 2 | 3 |
| D | 3,833 | 39 | 18 | 17 |

B and D account for **78/112** weak strokes, **28/33** deeper ones and **31/34** minima in the usual 014 windows. Only 25 of those 34 minima reach −12 rpm. The pair still takes 31/34 under either 0.10 s shift. With the same windows shifted ±2, 3, 5, 7 and 10 s the pair takes 40, 47, 48, 42 and 48 of 68 respectively. These controls reuse the stop and can overlap. They describe a concentration in alternating positions, without establishing which cylinder fired or what caused each rise. The 81 fallback and the owner's −20.4% guard stand.

**The 1.25% swing reproduces for the chosen 510 seconds.** In VCDS time [90, 600) there are 568 samples, plain SD 1.717%, detrended SD 1.249%, peaks +1.20/−1.25% and 401 strict crossings of 0.45 V. The median sign run is one sample (0.90 s). The three successive 170 s sections give 1.182%, 1.261% and 1.304% after separate detrending. Taking the entire opening idle with the same rpm filter gives 1.661% on 634 samples, including +20.3% at log second 48.66.

On 81, 1.1645% comes from all rpm-selected idle in the log. Its first 1,500 s give 1.1687% on 1,668 rpm-selected samples or 1.1697% on all 1,669 samples in the confirmed interval (A009.5). Both round to 1.17%. The value on 84 is in the historical range, but one warming stop does not establish that learning leaves the spread unchanged.

**Requested.** Keep 84 as a descriptive check with explicit bounds, separate from the primary 1,500 s comparison. Leave the local positions out of cylinder histories. The [older causal sentence](https://github.com/PoJD/canfuel/blob/fd1f2579e48a25add66cf89a3f1a1965906369b4/docs/engine-health/plan.md#L702-L706) still conflicts with [A009.7's accepted interpretation](https://github.com/PoJD/canfuel/blob/fd1f2579e48a25add66cf89a3f1a1965906369b4/docs/engine-health/plan.md#L2255-L2260). A change in the weak strokes under a combined intervention cannot identify which component caused it.

## A010.5 · Snapshot and fault coverage

[Drive log](https://github.com/PoJD/canfuel/blob/fd1f2579e48a25add66cf89a3f1a1965906369b4/docs/engine-health/idle-log.md#L3826-L3863) · [Adaptation history](https://github.com/PoJD/canfuel/blob/fd1f2579e48a25add66cf89a3f1a1965906369b4/docs/engine-health/lambda-adaptation.md#L406) · [Raw logs](https://github.com/PoJD/canfuel/tree/fd1f2579e48a25add66cf89a3f1a1965906369b4/test/fixtures/vcds)

| Drive | 032 idle / part load (%) | 055.3 (g/s) | 006.4 (%) | Fault reads clear |
| --- | --- | --- | --- | ---: |
| 83 | 0.0 / 0.0 → −4.7 / +7.0 | −1.26 → −1.26 | −23.4 → −26.6 | 6/6 |
| 84 | −7.0 / +7.0 → −7.8 / +7.0 | −1.26 → −1.49 | −26.6 → −18.8 | 6/6 |

**No P0302 or other stored fault in any of the twelve files.** Each drive has a before/after fault read for the initial snapshot, the long log and the closing snapshot. The dashboard lamp appears only near startup (through CAN seconds 80.554 and 75.062). Both closing snapshots are taken while driving. The change in 032.1 from −4.7 to −7.0 happened between observations, with no intermediate 032 sample to date it. The two endpoint readings of −26.6 show continuity at the observed precision. Neither drive carries continuous 006.4.

**Requested.** Distinguish the eight snapshot fault checks from all twelve saved readings. Leave the timing of the 032 step between drives open.

## Reproduction

Run [A010.py](A010.py) from the repository root with the tools and fixtures at the reviewed revision. The original V04 is optional and used only to compare the two maps. No image bytes are stored. The default uses the measured VCDS-to-CAN offsets +119.58 s for 83 part 2, +42.71 s for 84 and +196.70 s for 82. The slow option repeats the rpm search, with mean absolute errors of 21.1, 21.0 and 22.6 rpm respectively.

```sh
python3 -I docs/audit/engine-health/A010.py /private/Beetle_AQY_original.bin --realign
PYTHONPATH=tools python3 -m unittest test_altfactor test_swingscan
```
