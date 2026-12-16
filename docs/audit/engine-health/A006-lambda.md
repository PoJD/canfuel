# A006 · Warm idle, common fuel correction and cylinder balance

16 December 2026 · [Reviewed revision ff8270b](https://github.com/PoJD/canfuel/tree/ff8270b5e3f772765f5adb4a4b9b511a05106f31) · Independent research, no change to the car or to the agreed plan.

**Keep drive 81 as the reference.** There is a specific reason to investigate lower excursions of the common fuel correction. On 81, cylinder 3 has 51 of its 95 eligible weak strokes and 8 of its 11 largest dips (at least 18 rpm) in just 28% of the sample. Cylinder 2 also fares better at the high end. The middle of the cycle gives much less relief on 2. A smaller oscillation and a richer mean answer different questions.

## A006.1 · Separate the dose association from the result of a change

The owner reported a warm seat free of jolts with some tapping. The recorded grades and pair rates in docs/engine-health/captures.csv give this context. Lower grades are better. The mask 07 selects 1, 3 and 4. The number in the name fuel134 is the selection, independent of the factor.

| Drive | Low speed factor, spark change | Grade | Weak per 1000, 1 + 4 | Weak per 1000, 2 + 3 | Fuel l/h |
| --- | --- | ---: | ---: | ---: | ---: |
| 72 | factory fuel, +8 steps | 46.8 | 2.66 | 9.88 | 0.993 |
| 79 | 138, standard | 43.2 | 1.45 | 5.50 | 1.073 |
| 80 | 134, standard | 42.8 | 1.82 | 4.92 | 1.147 |
| 81 | 138, +8 steps | 32.6 | 1.13 | 7.47 | 0.948 |

Between 79 and 81 the measured advance went from 2.18 to 9.31 degrees, air from 3.164 to 2.836 g/s and the meter state from high to low. One stop per setup confounds spark, air charge, load and history. Group 014 recognition was active for 41.1% of the matched 25 minutes on 81 against 99.9% on 79 and 80 (A005). The owner felt an improvement while the middle pair still had work to do.

### Replaying CAN and VCDS

Use the single stop whose known cylinder 4 cut locates the firing order on each of 79–81. Exclude the padded cut and everything later. Use weakcontext.moments with oil at least 85 °C, stationary, A/C off and a clear interval from 10 s before to 4 s after. A weak stroke is a speed step at least 12 rpm below that cylinder's own 30 s block median. It is a proxy for low contribution. Group 014 counts have their own eligibility and cannot identify every such stroke. For 3 on 81 the samples narrow from 100/10418 before the padded mask to 99/10322 with moment eligibility to 95/10046 with a usable counter estimate.

1. Reproduce the nearest detrended 033.1 within 150 ms. Then take only the last strictly preceding sample at most 300 ms old. Keep the project's centred ±5 s detrending in both. The second version checks alignment, though the mean still uses future values.
2. Independently estimate the common command from the wrapping 15-bit CAN 0x480 counter. For each nonzero increment q use max(1, round(q/u)) events, with u equal to the pre-mask counter total divided by the number of stroke intervals. Net count errors for 79, 80 and 81 are +16/46362, +15/41318 and +11/41671. This checks total scale only. Errors can cancel.
3. Compare summed q per inferred event in [t−350 ms, t−50 ms) with the preceding 4 s ending at t−50 ms, including the short window. Require 4–13 and at least 60 events respectively and an absolute change below 5%. Low is ≤−1%, high is ≥+1%, middle is the rest. The counter reports ECU command and includes load effects and quantisation. It cannot measure delivered mass, air/fuel ratio or which cylinder received a counter increment.
4. For validation only, centre the 300 ms window on the 033 timestamps. Correlations with detrended correction are 0.679, 0.657, 0.654. Nearby secondary maxima recur at about 1.6, 1.5 and 1.4 s. The strongest correlation in a 0.2–0.8 s lead scan against front voltage is at 0.50 s on all three (0.717, 0.696, 0.629). A periodic signal and uncertain time alignment preclude an exact gas transit estimate.

### Drive 81 by preceding CAN command

Cells give weak strokes / opportunities and rate per thousand. The bands are local changes relative to the engine's own recent command. Their names carry no absolute lambda value.

| Cylinder | Low | Middle | High | Low/high rate |
| --- | ---: | ---: | ---: | ---: |
| 1 | 3/2742 · 1.09 | 6/4482 · 1.34 | 3/2798 · 1.07 | 1.02 |
| 2 | 18/2784 · 6.47 | 26/4438 · 5.86 | 7/2819 · 2.48 | 2.60 |
| 3 | 51/2782 · 18.33 | 31/4455 · 6.96 | 13/2809 · 4.63 | 3.96 |
| 4 | 1/2829 · 0.35 | 4/4409 · 0.91 | 3/2811 · 1.07 | 0.33 |

For 3, 21/35 dips of at least 15 rpm fell in the low band, against 2 in the high band. At 18 rpm the counts were 8, 3 and 0 in ascending band order. The last sample is small. For minutes 0–10, 10–20 and the rest, the low vs high counts were 27/1053 vs 6/1082, 21/1109 vs 6/1065 and 3/620 vs 1/662. Rates per thousand at b7 ≤21 were 23.27 vs 5.83 and at b7 >21 were 12.52 vs 3.73. This drive shows the association in both load bands.

| Drive | Cylinder | Prior 033 ratio | CAN ratio | CAN matched by minute and b7 | Minute bootstrap 2.5–97.5% |
| --- | ---: | ---: | ---: | ---: | ---: |
| 79 | 3 | 1.15 | 1.43 | 1.29 | 0.62–2.18 |
| 80 | 3 | 2.05 | 2.98 | 2.67 | 1.29–7.37 |
| 81 | 3 | 4.20 | 3.96 | 3.44 | 1.94–7.62 |
| 79 | 2 | 2.71 | 2.31 | 2.14 | 1.09–4.40 |
| 80 | 2 | 4.11 | 2.20 | 1.99 | 1.03–5.37 |
| 81 | 2 | 3.69 | 2.60 | 2.64 | 1.19–6.88 |

Matched rate ratios use Mantel–Haenszel weighting within elapsed minute × b7 band. Resampling whole minutes 5000 times describes variation within a stop. It cannot account for day-to-day uncertainty. On 81 the nearest 033 gives 2.51 on 3 and 3.49 on 2, consistent with A005. Prior 033 gives 12/790 vs 3/830 on 3, and 7/791 vs 2/833 on 2. Restricting CAN to strokes without prior 033 in 300 ms still gives 37/1873 vs 9/1896 on 3 and 11/1887 vs 4/1880 on 2.

Varying window width, gap and treatment of large batches gives 3.10–7.53 on 3 and 1.58–3.91 on 2. After removing 11 s at both ends, cylinder 3 gives 3.95 at the original time, 0.60 and 0.31 at −0.7 and +0.7 s. Across 82 shifts of ±3 to ±11 s in 0.2 s steps the median is 1.00 and maximum 2.33. Cylinder 2 gives 2.45 at zero against a far maximum of 2.84. Shifts are correlated, exploratory checks. Timing evidence is strongest for 3 on 81. Feedback from earlier combustion, varying charge and spark can all contribute.

**Two deliberately extreme scenarios.** Replace only the low band's rate by the middle rate, keeping exposures fixed. Expected counts by arithmetic go from 95 to 63 on 3 and 51 to 49 on 2. Replace both outer rates by the middle and they become 70 and 59. In the second calculation 2 loses the high band's advantage. Neither calculation models a 20% gain change. The historical estimates in A004 cannot be transferred to 81. Track both cylinders, depths and seat separately.

## A006.2 · Trace the controller and verify which cells operate

Owner-supplied original VW 06A 906 018 EJ, Bosch M5.9.2, 1037352075 V04, 262144 bytes. SHA-256 matches ecu/m59img.py and the checksum is 0xA808. The 2018 remap differs at 462 positions including 257 in the checksum balancing area, zero in 0xA57F–0xA83C. Neither file is a readback of drive 81. Use hexadecimal file offsets for ROM below and 16-bit addresses for data. For code in the banked window use logical PC 0xC000 + (file offset modulo 0x4000) for relative calls, with 16-bit wrap. Results are specific to this revision.

### Static trace

- **Measurement blocks.** At 0x2CD8F–0x2CDDD the standard four selectors start at 0x81B6 + 4 × (group−1). For selector s the handler word is at 0x087E + 2 × (s−1) on the 0x20000 code page. Group 033 starts at 0x8236. Both 001.3 and 033.1 dispatch through 0x2D901 to C803, the upper byte of the C802 correction word. Unity is 0x8000, so a displayed count spans 0.78125 percentage points. 033.2 and 031.1 read C816 at 0x2D9AD. 036.1, 031.2 and 037.2 read C817 at 0x2D9BB. 032.1 reads C829 with centring, 032.2 reads C825. 037.3 reads C86D via 0x2D95D, one timing adaptation component. The separate handler for the combined C81A at 0x2D94F has no selector in the first 150 standard groups.
- **Entry.** 0x29617 clears FA and 0x2961C calls 0x4BE4. The path via 0x69E9 to 0x24E6E sets C804 bit 4 under bit 0 and D33E bit 4 or 5. See also 0x12AE4–0x12B18. C1 bit 6 set or C804 bit 4 clear selects the neutral branch. D22B bit 3 can substitute D226. The full physical meanings and schedules of these flags remain open.
- **Input.** The comparison at 0x4C69–0x4C79 uses R24 + 0x04A9 = 0x71A9. Raw 125 is high, corresponding to (125−38) × 5 mV = 435 mV on the diagnostic scale. This is a switching threshold. It provides no calibrated numeric lambda setpoint. C81B masks further crossings, retaining the old side for the ramp. It reloads from D337, with the 0xA7FD curve near 53 counts at 800 rpm. The update period is unverified.
- **Asymmetry.** 0x4CA1–0x4CF1 combines D336, D339, C874 and C88C with offset-binary saturation into C81A. Neutral for each is 128. D336 comes from 0x12BFE–0x12C3E, slot 0x02DC plus C539 limited to 16, with a special 0xFF path under D3D8 bit 3. D339 has the warm 128 endpoint in 0xA807. C819 implements a directional wait. Do not equate the raw map value 123 with an observed delay of five updates.
- **Output.** On the regular enabled path 0x4D38–0x4DC1 holds during a delay, applies 16 × C81D once on an accepted crossing, or applies C81C for an ordinary ramp update. High voltage subtracts, low adds. Limits are CEC0 and C808. 0x29636–0x29653 combines C802 with C824 and CF70 using doubled high words and saturation into C806. Follow 0x16833–0x16838 via 1C to 0x4E8D, then 0x16899/0x1689E, 040A and D24C, 0xE45A and 0xE533 through 0xE5FD to 0400. The later per-slot multipliers are 048A+i at 0xE97E, 0xEA6C and 0xEBBE. This is a static data-flow trace. Timing of the full injection calculation has not been simulated.
- **Rear feedback.** 0x1B1B7 processes C817 through 0xA9B3 to C87B. The conditional averaging into C87E, comparison at 0x1B376–0x1B3C5 with a target derived from D343, accumulator C86A–C86D at 0x1B44B–0x1B4D0 and C876/C874 at 0x1B4FD–0x1B522 give a path back to front timing. A small initial mean shift can therefore be corrected away. Actual rear-loop activity at the observed stop is unresolved.

### Map selection and gain quantisation

R2A = 0x855A + C5BF at 0x12BAF. Examined pointer layouts at offsets 0 and 0x12 share the gain tables. Their bias tables are byte-identical. Runtime selection remains unconfirmed.

| Function | Slot and reader | Table | First rpm | A6 columns | First data and raw values |
| --- | --- | --- | ---: | --- | --- |
| Integral ramp | 02D8 at 13C4C | A57F | 800 | 30, 35, 46 | A593 · 11, 11, 18 |
| Proportional jump | 02DA at 13CC3 | A5D3 | 840 | 30, 35, 46 | A5E7 · 35, 35, 51 |
| Timing bias | 02DC at 12C2A | A627 or A70B | 840 | 28, 30, 35, 39 | A647 or A72B · 123, 123, 123, 129 |

The interpreter executes selected instructions in 0x13BF3–0x13D0B, 0x4C49 and 0x4D38 with synthetic flags, neutral auxiliary corrections and explicit lookup returns. It omits scheduling, measured RAM, sensor dynamics, rear adaptation and the engine. Special states include C911 bypasses, F8 bit 0 scaling by 0xC0 instead of 0x80 and D160 bit 3 scaling via D15F. With these inactive and both curves 0xA821 and 0xA82F returning 64, the calculation here gives 2 × floor(raw/2).

| I / P input | Effective I / P | Ramp per update, percentage points | Jump counts | Jump, percentage points |
| --- | --- | ---: | ---: | ---: |
| 11 / 35 | 10 / 34 | 0.03052 | 544 | 1.6602 |
| 10 / 34 | 10 / 34 | 0.03052 | 544 | 1.6602 |
| 9 / 29 or 8 / 28 | 8 / 28 | 0.02441 | 448 | 1.3672 |

For neutral other terms, moving D336 from 123 to 124 advances the low-voltage fuel addition from the sixth to the fifth update. Moving from 128 to 129 delays high-voltage subtraction from the first to the second. Both move in the richer direction for a given crossing sequence. No percent change in lambda follows from one count.

### A way to locate the operating point without changing the image

The axis codes are register addresses. 0x3CCF–0x3CD5 and 0x3D14–0x3D1A read the input bytes indirectly. Group 014.2 shares 0x2D88E with **006.2**. In the unsaturated case the raw displayed code is floor(256 × A6 / D), where D = floor(CA92 / 100). A6 is also written at 0xDFC6 from CA90 / 100 and at 0x13D14 from CD70 / 100. D is dynamic. Treating a displayed 25% as column 25 would misplace the operating point.

The ordinary CA92 calculation at 0x1E3C3–0x1E446 blends slots 0068 and 006A, then scales by C00F, D0D5 and an optional curve. At pointer offset zero both first corners are 155 (0x8D26 and 0x8D7A), the optional curve 0x8DEE is flat at 128 and D0D5 comes from 0x9298 on register 9A via 0x1E640. The high byte C00F is derived from C00D with a clamp to 64–154 at 0x1E5B5–0x1E5D1.

**Useful measurement.** Group 006 alone exposes A4, scaled load, 9A and centred C00D through 0x2D836, 0x2D88E, 0x2D851 and 0x2D91D. Check ordinary measuring-block availability and units first. Log a separate warm segment with 006 and 003 to check throttle B9 and estimate D. At a verified first corner using the default layout, use successive integer floors of 15500 × clamp(C00D,64,154) / 128, then × D0D5 / 128, then divide by 100. Invert the load code over integer A6 values allowing for display rounding, sample lag and alternate paths. Reject inconsistent reconstructions. No 006 log was found among the reviewed fixtures.

Example from 81, the common 25.0% display corresponds to code 64 on the 0.39 scale. D = 139 permits A6 = 35, while D = 155 permits A6 = 39. This difference matters. With A4 = 20, first-row linear interpolation and the endpoint assumptions above, changing only the first two cells of each gain map gives the following effective pairs.

| A6 | Original I / P | Candidate I / P |
| ---: | ---: | ---: |
| 35 | 10 / 34 | 8 / 28 |
| 39 | 12 / 40 | 10 / 36 |
| 42 | 14 / 44 | 14 / 42 |
| 45 | 16 / 48 | 16 / 48 |
| 46 | 18 / 50 | 18 / 50 |

The same change can reduce both terms, just one or neither. Confirm occupancy before choosing the map extent. The 2-D tables can affect light load beyond idle.

## A006.3 · Compare three separate hypotheses

1. **Smaller excursions on the 81 baseline.** First investigate raw I 8 at A593–A594 and P 28 at A5E7–A5E8, retaining the remaining rows, timing, fuel factors and spark. At the tested lower corner this reduces the ordinary step by 20% and the jump by 17.65%. Look for lower detrended spread and less time below −1%, maintained switching and a reduction in deep weak strokes on 3. If the cycle merely lengthens, the low tail remains or 2 worsens, the hypothesis has failed its practical test. Do not equate step change and oscillation amplitude.
2. **Mean bias as a separate experiment.** With original gains, model 123 to 124 at the first three timing cells of the selected layout (A647–A649 or A72B–A72D). Verify the layout and net timing first. Check sustained mean with independent pre-catalyst mixture measurement and observe rear response. The front switching threshold and a displayed trim cannot quantify that mean. Keep diagnostics and rear feedback active.
3. **Redistribute toward both middle cylinders at constant total.** The current mask allocates a single selected factor or 128 at 0x1F08A–0x1F0CF, gated by 7B bit 6 and 88 bit 2 clear. The mask is at 0x6D8C and the factor map at 0x92CC. With the common loop compensating the arithmetic mean, compare each factor divided by its vector mean. Equal air and equal injector response are assumptions only.

| Physical order 1 / 2 / 3 / 4 | 1 and 4 vs mean | 2 vs mean | 3 vs mean |
| --- | ---: | ---: | ---: |
| 138 / 128 / 138 / 138 (81) | +1.845% | −5.535% | +1.845% |
| 134 / 128 / 134 / 134 (80) | +1.132% | −3.396% | +1.132% |
| 136 / 128 / 138 / 136 (model) | +1.115% | −4.833% | +2.602% |

The proposed three levels would give both 2 and 3 about 0.74% more relative fuel than 81 at the expense of 1 and 4 (about 0.72% less each). This preserves nearly the end-cylinder allocation of 80 while giving 3 more than 81. In firing order the vector is 136 / 138 / 136 / 128. It requires another verified path or code work. The existing binary mask cannot express it. Even in this model 2 has less fuel than average. Its actual lambda is unknown.

### Decision and validation

Retain the observation plan. Confirm the map cross-references, the gain path and actual load range independently. Then evaluate one hypothesis at a time against the retained image. No flashable image accompanies this review.

- Compare a repeat baseline, one variant and a return to baseline, preferably on multiple days. Match oil, accessories, prior drive, meter state, warm stop duration ≥25 minutes, elapsed minute and b7. Obtain the seat verdict before showing the scores.
- Keep the main 014 and CAN protocol comparable. Add separate windows for fast 001 alone with CAN, 006 with 003 for the axis check, and 033 with 036 or 031 for probe behaviour. Check 037.3 only if available in normal measuring mode. Record 032 and 055 before and after. Distinguish active recognition time from elapsed time.
- Compare early, middle and late rates for each named cylinder, the pairs, dip depths, seat, grade, average fuel, correction spread, cycle duration and both tails. Avoid individual labels where firing order is unverified. More weak strokes on 2, returning jolts or prolonged one-sided control count against a change. Quantify catalyst conversion and emissions under controlled conditions before adopting a calibration. A clean fault memory alone cannot show equivalence.

### Reproduction

From the repository root with the matching raw fixtures and private files available, use Python 3.10 or later. Each script reads inputs and prints its results.

```sh
python3 -I docs/audit/engine-health/A006.py 79 80 81
python3 -I docs/audit/engine-health/A006_rom.py /private/Beetle_AQY_original.bin /private/Beetle_AQY_remap2018.bin
```

The ROM check validates image identity, diagnostic dispatch, inspected map pointers, example interpolation, gains and selected directional timing cases. The remaining call graph is a manual trace. The private images are excluded.

### External cross-checks

- [VW SSP 233, pp. 5 and 15–16](https://www.volkspage.net/technik/ssp/ssp/SSP_233_GB1.PDF#page=15) and [VW SSP 175, pp. 28–29](https://www.vaglinks.com/docs/ssp/VWUSA.COM_SSP_175_OBDII_English.pdf#page=28) describe the two probes and the second control loop.
- [Intel 16-bit embedded controllers](https://bitsavers.trailing-edge.com/components/intel/_dataBooks/1990_Intel_16-Bit_Embedded_Controllers.pdf#page=182) provides the instruction-family reference. The exact silicon revision remains open.
- [Kainz and Smith, SAE 1999-01-0546](https://doi.org/10.4271/1999-01-0546) explains the transport, mixing and estimation needed to infer individual mixtures from a switching probe on a different engine.
- [Echauri, Volkswagen de México, SAE 2002-01-1715](https://doi.org/10.4271/2002-01-1715) discusses the sensitivity of three-way conversion to oscillation frequency and amplitude. It gives no AQY-specific safe gain.
