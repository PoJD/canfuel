# A005 · Drive 81 on fuel134-adv8

2026-12-16 · Reviewed [ce0a6c6](https://github.com/PoJD/canfuel/tree/ce0a6c69cef7f02cb5993be9b34d18a04f93cad0) · Owner decides any car changes.

**Keep the current observation plan.** The owner liked the warm stop even after minute 20. Queues remain open. The 014 increase is +0.49 in the project's historical noise units against 79, below the 2-unit flag. Being inside a historical range alone would be a weak test. This single comparison cannot isolate spark from load, meter state (HHH vs LLLLLLLL) or drive history.

I reran changecheck.measure on 81. Its fields agree with captures.csv at stored precision. Grade 32.6 vs 43.2 on 79, 37.8 and 29.7 in the two fixed windows, fuel 0.948 vs 1.073 l/h. Cylinder 2 crossed below −10% only in zero-based minutes 8, 9 and 25. No five-minute breach. Despite fewer large dips, cylinder 3 still has 100/10418 weak strokes before the padded cut mask (9.60 per 1000). The improvement in comfort does not establish improved combustion across cylinders.

## A005.1 · Report 014 exposure and reconcile the depth sample

The published 4.073/min reproduces as 48 weighted events over 707.15 active seconds. Of these, 45 over 655.96 s precede the cut buffer and 3 over 51.19 s follow it. The pre-cut rate alone is 4.116/min. Both readings are conditional on recognition being active at both endpoints. A count increment of 12 is one event here.

Same 25-minute window length, ending 15 s before the first 014 count ≥120 in each VCDS file (a marker during the deliberate cut, checked against the fixture notes). These are separate from the capture-wide rates.

| Drive | Active seconds | Coverage | Events | Per active min |
| --- | ---: | ---: | ---: | ---: |
| 79 | 1499.19 | 99.9% | 52 | 2.08 |
| 80 | 1498.84 | 99.9% | 58 | 2.32 |
| 81 | 616.42 | 41.1% | 44 | 4.28 |

On 81, elapsed minutes 8–13 contain 30 of the 45 pre-buffer events in 254 s of recognition. Minutes 13–21 have only 26 s of recognition. Minutes 21–26 give 10 in 261 s (2.30/min). The higher conditional rate is real in the sample. Extrapolating it to the whole stop or assuming silence means zero would both be unjustified.

**Please reconcile open.md S3's 1,004 intervals and publish the exact filter and bin counts.** With the long stop, offset 144.53 s, both endpoints active, gap ≤2.5 s, and changecheck's five-second clearance from the padded mask, I get 787 eligible intervals. Using cylscan's lag window, rises by deepest residual magnitude are 3/450 below 8 rpm, 14/257 at 8–<12, 26/74 at 12–<18 and 5/6 at 18–<25. The depth association holds. The last bin is very small. If the 1,004 include other windows, label them separately and apply identical eligibility on 79–81 before interpreting a threshold change. Selecting the deepest stroke in a window does not independently identify which cylinder triggered 014.

## A005.2 · Distinguish the pre-cut phase sample

swingscan phase includes eligible data after reconnection. Before the padded mask (3337.205 s, earlier than the physical cut), cylinder 2 gives lean 10/794, middle 6/1809, rich 3/831. Lean/rich is 3.49 vs 3.78 with later data. Cylinder 3 gives 12/792, 10/1822, 5/829 (2.51 vs 2.48). Direction holds, with just three and five rich events. Label the scope and keep these descriptive. No lambda change follows from this split.

Reproduce with `python3 -I docs/audit/engine-health/A005.py` from the repository root. The script reuses the project stroke decoder and phase definitions. It reads raw CAN for 81 and VCDS for 79–81. Earlier grades and fuel are from captures.csv.
