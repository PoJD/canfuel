# Fixtures — logs from the USBtin

Real recordings from the Beetle's powertrain CAN bus. **Do not edit.** The
tests in `tools/` reference exact numbers from them, so any change shows up
immediately.

`summary.json` is not a recording: it is `tools/fixturesummary.py`'s facts
about each one (identifiers, DLCs, the speed gate's states, the fuel
counter, the overrun cuts …), stored under the file's SHA-256 so that the
corpus-wide tests need not parse every fixture on every run. A new fixture
is added to it with `python tools/fixturesummary.py --write`; CI reads every
fixture again and refuses a summary that no longer matches.

## ⚠ Read this before using any timestamp

**Only the `_z1` logs have trustworthy time.** They were recorded
with `tools/usbtin_capture.py`, which drives the adapter directly
with `Z1` on, so each millisecond timestamp is stamped **in the USBtin when the
frame arrives**. Nothing else in this directory has a defensible time base:

- The **viewer** logs carry USBtinViewer's timestamps, which are taken on the
  host when a Java GUI got round to the line. The tool says so of itself. They
  are **wrong by roughly a factor of two** — measured, see below.
- The **slcan** logs carry no time at all. Time used to be synthesised for them
  from an assumed 49.5 ms period of frame 0x480. **That is now known to be
  unsound**: 0x480 has no fixed period.

**What is still good in every log, old and new:** the fuel totals. The ECU's
counter is absolute and in microlitres, so a missing frame is not missing fuel
and a wrong clock is not a wrong total. Every counter figure the tests assert
stands. It is duration, average flow and distance that need a clock.

## Overview

| File | Format | Frames | Time | What it is | CLT |
|---|---|---|---|---|---|
| `01_ign_only.txt` | slcan | 3,402 | none | ignition on, engine off, counter all zero | 100.5 °C |
| `02_idle_60s.txt` | slcan | 89,882 | none | warm idle at 797 rpm — **doubled, see below** | 94.5–99 °C |
| `03_drive.txt` | slcan | 18,018 | none | driving in first gear up to 19.4 km/h | 99 °C |
| `05_rev3000.txt` | slcan | 1,522 | none | 2940 rpm in neutral | 90 °C |
| `06_trip_reset.txt` | viewer | 99,101 | ❌ host | standing, trip reset, a 125 m crawl | 53–64 °C |
| `07_accel.txt` | viewer | 11,188 | ❌ host | brisk acceleration to 24.8 km/h | 76 °C |
| `08_ign_only_z1.txt` | slcan+Z1 | 14,656 | ✅ adapter | ignition on, engine off, 20 s | — |
| `09_idle_60s_z1.txt` | slcan+Z1 | 40,976 | ✅ adapter | warm idle at 796 rpm, 60 s, **A/C off** | 96.75–100.5 °C |
| `10_rev2600_z1.txt` | slcan+Z1 | 14,548 | ✅ adapter | 2586 rpm held in neutral, 20 s, **A/C on** | — |
| `11_idle_noac_z1.txt` | slcan+Z1 | 17,939 | ✅ adapter | VCDS hold 1 — idle 798 rpm, **A/C off** | 100.5–99.0 °C |
| `12_idle_ac_z1.txt` | slcan+Z1 | 18,051 | ✅ adapter | VCDS hold 2 — idle 796 rpm, **A/C on** | ~99 °C |
| `13_rev1500_z1.txt` | slcan+Z1 | 17,976 | ✅ adapter | VCDS hold 3 — 1536 rpm held, neutral | ~99 °C |
| `14_rev1850_z1.txt` | slcan+Z1 | 18,070 | ✅ adapter | VCDS hold 4 — 1838 rpm held, neutral | ~99 °C |
| `15_rev2372_z1.txt` | slcan+Z1 | 18,077 | ✅ adapter | VCDS hold 5 — 2372 rpm held, neutral | ~99 °C |
| `16_rev2926_z1.txt` | slcan+Z1 | 18,198 | ✅ adapter | VCDS hold 6 — 2926 rpm held, neutral | ~99 °C |
| `17_drive_property_z1.txt` | slcan+Z1 | 261,594 | ✅ adapter | 6 min driving on private land, 1st gear | ~100 °C |
| `18_coldstart_z1.txt` | slcan+Z1 | 255,628 | ✅ adapter | **a cold start and 5 min of idle**, engine off at the start | 16.5–63.75 °C |
| `19_postfix_drive_z1.txt` | slcan+Z1, **filtered** | 1,291,377 | ✅ adapter | **the post-repair drive**: 10 °C cold soak, cold start, three idles, coasts, held 4th-gear full-throttle pulls, hot idle. 60 min | 12.0–100.5 °C |
| `20_postfix_final_z1.txt` | slcan+Z1 | 171,015 | ✅ adapter | whole bus after it: hot idle, VCDS disconnected and reconnected (0x200), switch-off. 241 s | 96.75–100.5 °C |
| `21_oilcool_p1_z1.txt` | slcan+Z1 | 21,829 | ✅ adapter | cool-down point 1: ignition on, engine off, oil filter read by IR. 30 s | 72.75–73.5 °C |
| `22_oilcool_p2_z1.txt` | slcan+Z1 | 10,956 | ✅ adapter | cool-down point 2, as above. 15 s | 71.25–72.75 °C |
| `23_oilcool_p3_z1.txt` | slcan+Z1 | 11,023 | ✅ adapter | cool-down point 3, as above. 15 s | 68.25–69.0 °C |
| `24_mafswap_drive_z1.txt` | slcan+Z1, **filtered** | 643,763 | ✅ adapter | **after the MAF swap**: a start at 27 °C of coolant and 30 °C of oil, driving, a 73–84 °C oil idle, more driving with pulls, hot idle. 30 min | 27.0–100.5 °C |
| `25_sessionA_cold_z1.txt` | slcan+Z1, **filtered** | 366,455 | ✅ adapter | **session A, first half**: ignition on after a 27 h stand, cold start, 7 min cold idle, the drive to the oil band and the start of the in-band stop. 17 min | 17.25–96.0 °C |
| `26_sessionA_warm_z1.txt` | slcan+Z1, **filtered** | 360,079 | ✅ adapter | **session A, second half**: the rest of the in-band stop, the drive home, a short hot idle, **the engine stopped with the ignition left on** for its last 35 s. 17 min | 88.5–100.5 °C |
| `27_sessionA2_cold_z1.txt` | slcan+Z1, **filtered** | 494,924 | ✅ adapter | **session A again, after step 1b, first half**: ignition on after a ~15 h stand, cold start on adaptations at zero (098 just run), 5 min cold idle, a stop at 59–67 °C of oil for the cover joint, the A2 stop at 77–87 °C, into the drive to A3. 23 min | 15.75–100.5 °C |
| `28_sessionA2_warm_z1.txt` | slcan+Z1, **filtered** | 522,963 | ✅ adapter | **second half**: the A3 stop at 95–99 °C, five minutes of hard driving (to 5,770 rpm), a hot stop where 014 counted again, the MAF wiggle, engine off. 24 min | 88.5–100.5 °C |
| `29_sessionB_z1.txt` | slcan+Z1, **filtered** | 540,646 | ✅ adapter | **session B**: a part-warm start after a ~2 h cool-down (oil 45 °C), an idle after the start, the B1 stop at 83 °C, the drive home with two stops, engine off. 25 min | 44.25–100.5 °C |
| `30_step2b_z1.txt` | slcan+Z1, **filtered** | 1,199,898 | ✅ adapter | **`plan.md` steps 2b and 2c, one drive** on kept adaptations: ignition on, a cold start, the A1 idle (oil 17 °C), the A2 stop at 79–85 °C, the A3 stop at 94 °C, the neutral holds 1600–3500 rpm, tip-ins and pulls to 6,010 rpm, hot stops on the way home, engine off. Filtered after the capture rather than by the adapter. 56 min | 14.25–100.5 °C |
| `31_step4_drive_z1.txt` | slcan+Z1, **filtered** | 971,497 | ✅ adapter | **`plan.md` steps 3.1, 3.4 and 3.5, one drive**, the first after the new plugs and leads, adaptations kept: ignition on, a cold start, the brake servo held twice on the cold idle (0x1A0 b1 bit 3 marks the pedal), a short cold stop, the stop at 81–84 °C, a stationary rev to ~2,900 rpm, the hot stop at 96–97 °C, **injectors cut 1, 4, 4, 1 for 47–73 s each**, the drive home with two hot stops, engine off. Filtered after the capture. 45 min | 10.5–100.5 °C |
| `32_step3_item1_z1.txt` | slcan+Z1, **filtered** | 1,369,517 | ✅ adapter | **`plan.md` step 3 item 1, one session**, the first after the exhaust joint was shimmed, adaptations kept: ignition on, a cold start (coolant 10.5 °C), the exhaust test on the cold idle (five closures by the manifold, five under the car), **the clutch cold** (a blip, then pedal down/up 30 s each, four times), a 9 min drive to 95–97 °C of oil, **the clutch warm** (six 30 s halves), 3 min of warm idle on group 001 ending in a blip, **the idle adaptation**: 2 min each at channel 01 = 128, 130, 132, 133 and 133 again (780–830 rpm specified; the ECU refuses more), engine off. Filtered after the capture. 64 min | 10.5–100.5 °C |
| `33_step3_gauge_cold_z1.txt` | slcan+Z1, **filtered** | 217,255 | ✅ adapter | **`plan.md` step 3 item 2, the vacuum gauge cold**, the first start with every hose of 12/10 on, adaptations kept: ignition on, a cold start (coolant 15.8 °C), about 5 min of idle with the gauge teed into the fuel pressure regulator's hose, engine off; then the key turned again for `34`. No 2500 rpm hold in it. Filtered after the capture | 15.8–63.8 °C |
| `34_step3_gauge_2500_z1.txt` | slcan+Z1, **filtered** | 147,582 | ✅ adapter | **the same, second start**, warm-ish, gauge still on: two throttle snaps (to ~2200 and ~2600 rpm), a hold at 2100–2200 rpm for ~14 s, about 3½ min of idle, engine off. The gauge was filmed across the snaps and the hold. Filtered after the capture | 52.5–81.8 °C |
| `35_item5_drive_z1.txt` | slcan+Z1, **filtered** | 1,161,782 | ✅ adapter | **`plan.md` item 5, the first drive across town**, one hour, capture started about 07:11:38 local: a drive to a fuel station, ignition off at the pump at about 1078 s (owner's call, 07:29:36), refuelled, ignition on about 1470 s (07:36:08, new VCDS session), engine running and away about 1485 s (07:36:23). Electrical load: blower and seat heating on from the start, glass heating for a while after the start, heated mirrors at times, headlights throughout (as in every recent capture). A/C on except two windows: off about 1880–2093 s (07:43–07:46:31) and from about 2780 s (07:57:58); seat heating off about 3407 s (08:08:25). All times are when the owner's message arrived, so they lag the event by up to a minute; align on b7 at idle, not on the clock. **Owner's notes, unanalysed**: few idle dips while the A/C and the electrical load were on, which he puts down to the higher MAF and load; idle calm with the A/C on, and still subjectively calm with only blower and lights; dip readings glimpsed occasionally of 12, 13, 14, 17, 24 and 36 (the last about 3194 s, 08:04:52) -- a sample, not a list, and the source and unit to be confirmed. Filtered after the capture | — |
| `36_item5_drive2_z1.txt` | slcan+Z1, **filtered** | 325,109 | ✅ adapter | **the same drive, continued**: started a few seconds after `35` ended (08:11:29 local), stopped by hand at the destination about 08:26:50. Blower and headlights only, A/C off. Filtered after the capture | — |
| `37_item5_drive3_z1.txt` | slcan+Z1, **filtered** | 836,947 | ✅ adapter | **`plan.md` item 5, the drive home**, the engine warm from the appointment: ignition on, a start, the drive across town, then about 4 min of warm idle at home (oil 100–101 °C) with 055 and 032 read once each, engine off. Electrical load: headlights only throughout, no blower, seat or glass heating, A/C off (*owner*). Filtered after the capture | 100–101 °C oil at the end |
| `38_item5_gauge_z1.txt` | slcan+Z1, **filtered** | 157,817 | ✅ adapter | **`plan.md` item 5, the vacuum gauge warm**, minutes after `37`, gauge teed in at the top of the tee by the runners: ignition on, a start at ~100 s, ~3 min of idle filmed, a hold at ~2450–2520 rpm for ~15 s, a short rise to ~3250 rpm, ~2 min of idle, engine off. VCDS was restarted once in the first minute; the capture ran through. Filtered after the capture | 93–97 °C oil |
| `39_drive_home_z1.txt` | slcan+Z1, **filtered** | 717,300 | ✅ adapter | **an evening drive home, 33 min**, `docs/engine-health/refuted.md` D10 watched for: ignition on, a cold start, the drive, about 3 min of warm idle at a stop at about 1320–1500 s (blower on its first step and headlights, A/C off), the drive on with pulls under 4000 rpm and one full-throttle pull in 2nd to nearly 6000 rpm, then about 2½ min of warm idle at home from about 1860 s with no load at all (no lights, no blower, A/C off), engine off. **No tick and no three-cylinder running** (*owner*). VCDS reconnected once after the start. Filtered after the capture | 102 °C oil at the end |
| `40_refit_drive_z1.txt` | slcan+Z1, **filtered** | 1,500,251 | ✅ adapter | **`docs/engine-health/plan.md` item 6b, the first drive after the VW plugs, leads and plenum gasket**, 70 min: ignition on, a cold start, a gentle warm-up, a warm stop at about 1530–2270 s in two states by b7 (loads off ~1530–1680 s, every load on ~1680–1860 s, loads off again to ~2270 s), the drive on with full-throttle pulls and one traction-control event at about 3576 s (0x1A0 b0 = 1, b4–b5 below FE), a warm stop at the end with every load on for part of it, engine off. VCDS 014/001/003, then 014/020/003, then 032/055. Filtered after the capture | 102 °C oil at the end |
| `41_item6d_cold_cut_z1.txt` | slcan+Z1, **filtered** | 269,980 | ✅ adapter | **`docs/engine-health/plan.md` item 6d, a cold idle in the garage with injector 4 cut once**, 12.6 min: ignition on, a cold start (oil 52 °C, coolant 60 °C), neutral, every load off, nothing touched for 4 min, injector 4's connector off for 30 s at about 360–400 s, then 4 min more, engine off. VCDS 014/001/003 (`vcds/vcds-step6d-cold-cut-014-001-003.csv`). Filtered after the capture | 82 °C oil at the end |
| `42_stockmap_drive_z1.txt` | slcan+Z1, **filtered** | 1,232,365 | ✅ adapter | **`docs/engine-health/plan.md` item 5a, the drive home on the original map**, 57.5 min, capture started about 10:24 local: ignition on after about an hour standing, adaptations reset (032 0.0/0.0 %, 055 field 3 0.00, `vcds/vcds-step5a-adaptations-032-055.csv`), a start, about 3 min idle in the everyday state, the drive until oil 90 °C, VCDS stopped and three full-throttle pulls on 014/003/020, then a warm stop with occasional throttle blips (055 field 3 walked from −0.28 to about −1.24), the drive home, a warm idle, engine off. VCDS: `vcds/vcds-step5a-014-055-003.csv`, `vcds/vcds-step5a-pulls-014-003-020.csv`, `vcds/vcds-step5a-warm-014-055-003.csv`, the end `vcds/vcds-step5a-end-adaptations-032-055.csv` (032 −6.3/+3.1 %, 055 field 3 −1.04). Fault memory empty before and after every run. Unfiltered on the release as `2026-11-03_stockmap_drive_unfiltered_z1.txt.gz`. Read in `docs/engine-health/open.md` (H14, test (2)); the coast at 183 km/h whose cut ended with the pedal at 5,062 rpm moved `test_coastscan.py`'s ceiling | oil about 105 °C warm |
| `43_stockmap_drive2_z1.txt` | slcan+Z1, **filtered** | 988,268 | ✅ adapter | **`docs/engine-health/plan.md` item 5b, the second drive on the original map**, to football (not home, *owner*), about 46 min, capture started about 17:00 local: ignition on, a start, the drive (mostly motorway) until oil 90 °C, VCDS stopped and full-throttle pulls on 014/003/020 (oil 90–99 °C, about 17:11–17:18), the drive, a warm stop with every load off, **injector 4's connector off 17:38:59 to 17:39:55 by the chat** (57 s on the capture, 2,267–2,324 s, against about 30 s as felt at the car; align by the capture, not the chat), at least 3 min idle untouched, the drive to a stop, engine off after the fault memory and adaptations were read. The owner reported 014 counting again at the warm stop. VCDS: `vcds/vcds-step5b-014-055-003.csv`, `vcds/vcds-step5b-pull-014-003-020.csv`, `vcds/vcds-step5b-warm-014-055-003.csv`, `vcds/vcds-step5b-adaptations-032-055.csv` (032 −6.3/+3.9 %, 055 790 rpm, 0.02, −1.32). Fault memory empty before every run; after the cut: P1240 (N33, injector 4, open circuit, sporadic), P0300, P0304, **P0303** — cleared by the owner. Unfiltered on the release as `2026-11-03_stockmap_drive2_unfiltered_z1.txt.gz`. Read in `docs/engine-health/open.md` (S1, S3, S4, H14, *Naming the cylinder*: the cut on 4; cylinder 3 the weak one, `tools/cylscan.py`) | oil 90–105 °C warm |
| `44_decarb_before_z1.txt` | slcan+Z1, **filtered** | 2,374,595 | ✅ adapter | **`docs/engine-health/plan.md` item 8, the day of the hydrogen clean, part 1 of 3: home to the provider**, 0–6640 s of one capture started about 08:32:08 local (split in three at the phases only because the filtered whole, 128 MB, is over GitHub's 100 MB a file; the unfiltered whole is in the release `raw-captures` as `2026-11-09_decarb_unfiltered_z1.txt.gz`): ignition on, a start (VCDS dropped once and reconnected, 08:34), about 50 min of driving with one stretch near 115 km/h, **stop 3 from about 09:27 in the everyday state** (blower 1, one seat heater on 2, lights, A/C off), **injector 4 off 09:30:41–09:31:09**, 3 min more; 3 min on to the provider; about 20 min of idle there **with the A/C and the blower on 4**, 032/055 read 09:44–09:49 (the second read with the A/C off, then on again); about 2000 rpm held by hand from about 09:58 to keep the oil warm; the provider's hose fitted behind the MAF **with the engine running** about 10:18–10:22. VCDS 014/001/003 `vcds/vcds-step8-home*.csv`, `-wait-`; fault memory reads `vcds/vcds-step8-faults.txt` | — |
| `45_decarb_clean_z1.txt` | slcan+Z1, **filtered** | 1,271,016 | ✅ adapter | **the same capture, part 2: the clean**, 6640–10190 s (10:22:48–11:21:58 local): the machine (Bez Karbonu, oxyhydrogen, 800 l/h, run at about 60 %) on from **10:23:40**, the engine held at about 1,750–2,150 rpm by the provider for about an hour, oil 97–106 °C; the A/C and the blower on 4 until about 10:42, then the A/C off and the blower on 1; **the blower on 4 and the heater full from about 10:55** to cool; back to idle about 11:19:34 for the last two minutes; engine never stopped. The `open.md` S22 videos were taken in it (album 10:25–11:04). VCDS 014/001/003 `vcds/vcds-step8-clean-014-001-003.csv` | — |
| `46_decarb_after_z1.txt` | slcan+Z1, **filtered** | 1,276,808 | ✅ adapter | **the same capture, part 3: after the clean**, 10190–13760 s (11:21:58–12:21:28 local): the intake hose refitted with the engine running, a short idle, 032/055 read 11:27–11:28 (everyday state), the drive on with a motorway run, **stop 7 from 11:59:18 in the everyday state with the lights, injector 4 off 12:02:31–12:02:59**, 3 min more, then the S22 videos (album 12:06:57, 112 s at idle, the phone moved along the plenum twice; 12:09:20, 13 s at idle and about 45 s at **about 1,120 rpm**, not the 1,800 the plan asked — *this said "about 1800 rpm over cylinders 1-2-3-4-1" until the capture was read*, 9/11); the drive to work; the fault memory and 032/055 read 12:18–12:20, **then cleared by the owner by hand**, engine off about 12:21. VCDS 014/001/003 `vcds/vcds-step8-after-014-001-003.csv`, adaptations `vcds/vcds-step8-{pre-ac,pre,post,end}-adaptations-032-055.csv` | — |
| `47_relearn_drive_z1.txt` | slcan+Z1, **filtered** | 1,815,755 | ✅ adapter | **`docs/engine-health/plan.md` 8d, the relearn after the battery disconnect**, 10/11 about 16:15–17:39 local: 098 run by the owner first, then ignition on, engine off: fault memory empty, 032/055 read with every cell at zero; **started 16:21:5x** (VCDS lost the ECU at the crank and reconnected into part 2); a mild drive in the everyday state throughout, queues about 16:30 and 16:51, **the A/C on 17:06–17:09 and 17:22–17:27**, a brisk stretch near the end (to about 4,800 rpm); 032 relearnt to −6.3/+6.3 % within about 40 min, then the idle cell back to −3.9; **the rear probe (036) near 0 V from about 17:22, even at full load**; the warm stop from about 17:30, 3 min, A/C off, **the hazard lights on from arrival** (*owner*), **no injector cut** (the owner, engine cover not off); fault memory after: **P0137 (16521) sporadic**; 032/055, then 030/033/036 and 041 at the stop. VCDS `vcds/vcds-step8d-drive-014-032-036{,-2}.csv`, `vcds/vcds-step8d-{before,end}-*`. **Aligned to VCDS's clock by engine speed: the capture starts 16:15:19 local, the engine 16:21:36** (part 2's log t = capture t − 419.8 s, mean error 24 rpm). Read in a cloud session 10/11 evening (`docs/engine-health/open.md` H11, *The relearn drive*; S23): queue stops 16:51–17:17 at 99–103 °C of oil, the warm stop 17:30–17:39:50 at 102–104 °C, **the calm from about 17:38** | — |
| `48_cattests_z1.txt` | slcan+Z1, **filtered** | 275,358 | ✅ adapter | **8d, the catalyst tests after the drive**, 10/11 about 17:40–17:52 local: P0137 cleared by the owner, then **basic settings 034, 046, 037 run by the owner by hand**, all OK (photos in the album); 034 would not start until the converter's modelled temperature was back over its gate after revs; fault memory after: empty; engine off about 17:52. **The capture starts 17:39:51 local**, straight on from `47`; idle to 17:42:50 (`IdleHealth` 36–39), revs for 034 to about 17:45:30; **the album: 034 OK 17:44:31, 046 OK 17:46:50, 037 OK 17:47:45 (the rear probe 0.535 V), 036 0.575 V OK 17:48:46**; P0137 cleared by the owner in the VCDS session opened 17:40:04.7 (its 0x200 in the unfiltered capture), so in 17:40:05–17:41:44; **0x480 b1 = 0x20 from 17:41:44 to 17:47:58 marks the basic settings** (*reasoned*, `open.md` H11, *The relearn drive*) | — |
| `49_warm_drive_z1.txt` | slcan+Z1, **filtered** | 1,144,293 | ✅ adapter | **`docs/engine-health/plan.md` item 6, the captured warm drive on the canister**, 12/11 about 10:44–11:37 local, the MFD out: 032/055 read before (−14.8 / +2.3 %, 055 −0.84 g/s, after a 40-minute MFD drive that morning on 032 reset the night before), fault memory empty; **started 10:48:28**; a warm drive on 014 020 033 with **five full-throttle pulls to 6,000–6,320 rpm about 10:57–11:08** and full load at 3,500–4,500 rpm about 11:09–11:14; **the warm stop 11:16:04–11:34:28**, oil 102 °C, the everyday state but **the seat heater off until about 11:31** (*owner*), the A/C off, the parking brake on, **no injector cut**; 014 032 036 from 11:21:41; 032/055 after (−7.0 / +8.6 %, −0.98 g/s), the fault memory empty before, between and after; then a short drive on to 11:37. VCDS `vcds/vcds-step6w-*`. **Aligned to VCDS's clock by engine speed: the capture starts 10:44:05 local** (the drive's second log t = capture t − 304.75 s, the stop's t = capture t − 2255.5 s; the first log, 10:46:15–10:48:27, is before the start and does not align). The whole capture is on the release `raw-captures` as `2026-11-12_warm_drive_unfiltered_z1.txt.gz`. Read in a cloud session 12/11 (`docs/engine-health/open.md` S1, *Every stroke named*, *The first captured stop on the canister*; S3; S4; H16) | — |
| `50_queue_drive_z1.txt` | slcan+Z1, **filtered** | 1,501,064 | ✅ adapter | **`docs/engine-health/plan.md` 6q, the captured queue drive**, 12/11 about 16:19–17:29 local, the MFD out, the A/C off, the everyday state: fault memory empty before, between every log and after; 032/055 before −7.0 / +8.6 %, −0.93 g/s, after −4.7 / +6.3 %, −0.97 g/s. VCDS `vcds/vcds-step6q-*`: A 014 004 003 16:21:07–16:33:56, B 003 16:34:50–16:55:42, C 001 16:56:42–17:10:46, D 014 17:11:49–17:11:52 (cut: the last stop came), the last stop (about 17:11–17:25:30, slightly uphill) 003 17:12:46–17:17:23, 001 17:19:06–17:23:09, 004 055 014 17:24:09–17:25:33; then a short drive to the garage. 6p's phone at the tailpipe through the stop, three recordings (17:16:13, 17:20:20, 17:22:57; not kept here), the first set by the door's shut at 17:16:23 and the third by the last of three shuts at 17:22:59; an exhaust puff heard about 17:20 (*owner*). The whole capture is on the release `raw-captures` as `2026-11-12_queue_drive_unfiltered_z1.txt.gz`. Read: `docs/engine-health/open.md` S1, *The queue drive, and what the ECU sees through a swell*. ⚠ The standing logs do not set themselves against the capture by engine speed; the capture starts at 16:19:07.5 by the two driving logs (A +119.42 s, B +942.46 s) and the others go by their header's clock (`docs/engine-health/vcds.md`). The engine stops with the key on at 4146.5 s: 0x1A0 b1 reads 0x43 for 1.6 s | — |
| `51_n80_drive_z1.txt` | slcan+Z1, **filtered** | 2,025,746 | ✅ adapter | **`docs/engine-health/plan.md` 8a, the captured drive on the new N80**, 14/11 about 16:39–18:19 local, the MFD out, the A/C off, started before the ignition and stopped on "konec" at the last idle, not at engine off; odometer 156,069–156,089 km (0x520). The fault memory empty before and after every log; 032/055 before the swap (a photograph, engine off, 14:25) −9.4 / +7.8 %, −1.24 g/s, at the end −8.6 / +7.8 %, −1.19 g/s. The engine starts cold at 16:40:54 (oil 21 °C); a gentle leg (to 3,100 rpm) to **the first warm stop, 16:51:51–17:29:36**, the tank on its reserve, where basic setting 070 would not start (group 000 engaged by mistake 16:54:26, 070 opened 16:57:40 and 17:02:03 and showing `Test OFF`; the key off and on 17:11:00–17:11:22; 034, 036 and 037 ran); a brisk leg (to 6,375 rpm, 143 km/h) to the pump, idling there 17:45:55–17:47:38, **the key off 17:47:58–17:52:50 for the fill**; **the second warm stop, 17:54:41–18:10:22**, where **070 ran once, 17:56:12–17:56:24** (the valve to 23.4 %, the lambda controller to −7.8 %, 0.24 g/s, `TEV OK`; the album's film) and its two repeats (17:58:25, 18:00:48) did not start again, the screen keeping the first verdict; then home. VCDS `vcds/vcds-step8a-*`, all 014 001 003: drive 16:40:05–16:52:14 (two parts, the ECU dropping at the crank), refuel 17:30:06–17:54:59 (two parts, the key off between), home 18:02:42–18:17:04, 032 055 at 18:18:01. **No 014 through the first stop or 17:55–18:02**: one VCDS holds the control unit, and it was closed for 070. The whole capture is on the release `raw-captures` as `2026-11-14_n80_drive_unfiltered_z1.txt.gz`. Read: `docs/engine-health/open.md` S1, *The first drive on the new N80*. ⚠ **The adapter's clock loses whole minutes over a silent bus**: its timestamp wraps every 60.001 s and `canlog.unwrap_timestamps()` can add one wrap per step back, so a key-off longer than a minute reads short by a whole number of wraps. Here the fill's 291.7 s read 51.7 s (4,117.1 → 4,168.8 s of capture time): **everything from 4,168.8 s on is 240 s later than it reads** — the three VCDS logs before the fill put the capture's start at 16:39:21, the two after it at 16:43:21, each to the second on engine speed. The first key-off (1,898.8 → 1,921.5 s) is whole. The clock times in this row are the corrected ones; the tools print capture time as it reads. The engine lamp is lit only with the key on and the engine stopped (0–95.7 s, 1,921.7–1,926.0 s, 4,168.9–4,223.0 s as read). 0x480 b1 bit 5 (`canlog.py --states`, "A/C cut by the ECU", set through basic settings: `docs/firmware/can-decoding.md`) marks every spell with a basic setting engaged: 16:54:26–17:10:52 and 17:12:40–17:29:22, each with breaks, and 17:56:03–18:01:48 with two short breaks; the A/C's own request (0x288) is never set in this capture | — |
| `52_n80_gentle_drive_z1.txt` | slcan+Z1, **filtered** | 1,076,313 | ✅ adapter | **`docs/engine-health/plan.md` 8a's second drive, the gentle one on the new N80**, 15/11 about 10:49–11:40 local, the MFD out, the A/C off, the everyday state; started with the ignition already on and stopped on "konec" while driving, not at engine off; odometer 156,089–156,104 km (0x520). The fault memory empty before and after every log; 032/055 before −8.6 / +7.8 %, −1.18 g/s (10:53:02, engine off), at the end −9.4 / +5.5 %, −1.31 g/s (11:38:47, driving). The engine starts cold at 10:55:14 (oil 22 °C) and moves off at 10:56:36; **a cold idle 10:57:41–11:00:46**, kept by the owner; a gentle leg (to 3,200 rpm and 104 km/h over the whole capture; oil 90 °C at 11:13:47); **the warm stop 11:15:18–11:33:49**, oil 92–97 °C, the parking brake on, no injector cut, no basic setting; then on towards home. VCDS `vcds/vcds-step8a2-*`: a false start on 014 001 003 with the engine off (10:50:20–10:51:57), 032 055 before, **the drive on 014 070 004, 10:54:22–11:37:44, in two parts** (the ECU dropping at the crank; the second from 10:55:56), 070 read as a measuring block, 032 055 at the end. **Aligned to VCDS's clock by engine speed: the capture starts 10:49:37.7** (the drive's second log t = capture t − 378.27 s); no key-off, so the clock is whole. **6p's phone on the cam cover above cylinder 3, 11:17:41–11:28:07**, on the release `raw-captures` as `2026-11-15_6p_cyl3_dictaphone.m4a` (not kept here); the driver's door shuts at 11:18:05, 11:19:01, 11:20:42 and 11:24:10 are its four loudest events and set it to 0.06 s (a fifth shut, 11:28:58, is after its end). The fuel filler cap opened at the stop at about 11:23 (*owner*; the door open 11:23:33–11:24:10 may be it); the radiator fan on at about 11:20:15 (*owner*). The engine lamp lit only before the start (0–338.6 s). The whole capture is on the release `raw-captures` as `2026-11-15_n80b_drive_unfiltered_z1.txt.gz`. Read: `docs/engine-health/open.md` S1, *The second drive on the new N80*, *The phone on the cam cover through a swell and a fall* | — |
| `53_8h_loads_z1.txt` | slcan+Z1, **filtered** | 1,435,383 | ✅ adapter | **`docs/engine-health/plan.md` 8h, the loads against the sensors' voltages**, 15/11 about 13:40–14:48 local, the MFD out; started with the ignition already on, after about 2 h parked (oil 41, coolant 50 °C), stopped by the laptop at the end of the stop, not at engine off — the drive home is not recorded; odometer 156,105–156,137 km (0x520). The fault memory empty before and after every log; 032/055 at the end −5.5 / +6.3 %, −1.54 g/s (14:46:52, standing). The engine starts at 61.9 s; a warm-up drive with full pulls on the motorway (to 5,400 rpm and 177 km/h, *owner*, about 13:50–13:58) and a queue; **the warm stop from 1,662 s (14:08:31 by VCDS) to the end**, the parking brake on, oil 101 °C, the everyday state: **ten minutes of plain idle on 014 055 036, 14:09:32–14:19:32**, then **the loads**, about 45 s each, one at a time: A/C with blower 1, the rear window heater, main beam, the blower on 4 (on 3 in round 1, redone on 4 as round 1b) — round 1 on 004 033 036 from 14:20:13, round 2 on 004 060 002 from 14:28:26, round 3 on 004 026 041 from 14:37:26, round 1b from 14:44:36. The A/C and the lights are on the bus (`canlog.py --states`); the other steps are read off 004's supply voltage, the owner's chat times running 6–21 s late. **Aligned to VCDS's clock by engine speed: the capture starts 13:40:49.3** (every log of the session within ±0.5 s of capture t + 19.3 s against the laptop's 13:40:30); no key-off, so the clock is whole. The engine lamp lit only before the start and 2.5 s after it (0–64.4 s). VCDS `vcds/vcds-step8h-*`: the warm-up on 014 001 003 in two parts (the second from the start), the idle, the four load logs, 032 055 at the end, the fault memory before and after. The whole capture is on the release `raw-captures` as `2026-11-15_8h_loads_unfiltered_z1.txt.gz`. Read: `docs/engine-health/open.md` H21, *8h, the loads at a warm stop*; S1, *8h's plain idle* | — |
| `54_8z_first_drive_z1.txt` | slcan+Z1, **filtered** | 1,446,058 | ✅ adapter | **`docs/engine-health/plan.md` 8z and 8x, the first start and drive on the new lower manifold gasket with injectors 2 and 3 swapped**, 17/11 about 06:24–07:32 local, the MFD out, the A/C off, the everyday state; started before the ignition and stopped at the house with the engine running, after the adaptations, not at engine off; odometer 156,204–156,243 km (0x520). The fault memory empty before and after every log; 032/055 before 0.0 / 0.0 %, 0.00 g/s (after the battery and 098), at the end −6.3 / +7.8 %, −1.16 g/s. **The first crank caught to 703 rpm and died (130.0–133.5 s); the second started the engine at 137.5 s** (oil cold; as after every time the rail has been out, *the owner*); a cold idle and a drive with warm cuts from 4,000–5,600 rpm (06:43–06:54) to **the warm stop 1,810–2,460 s (06:54–07:05)**, the parking brake on; the engine off about 30 s and restarted at 2,497 s; the pulls (to 6,314 rpm and 169 km/h, about 07:08–07:17); **the second stop 3,186–3,624 s (07:17:35–07:24:50)**; home, about a minute at the house. **Aligned to VCDS's clock by engine speed: the capture starts 06:24:28.5** (four logs agree to the second); the key-off was under a minute, so the clock is whole. VCDS `vcds/vcds-step8z-*`: 032 055 before, **001 032 070 from the start in two parts** (the ECU dropping at the crank; 070's purge check ran once at 06:35:55, `TEV OK`), 014 032 070 06:46:07–07:02:21 through the warm stop, 014 020 033 for the pulls in two parts (the engine restart between), 014 001 003 home, 032 055 at the end. **014 read zero from the start until 07:13:11**, through the warm stop with recognition on (fresh adaptations, `docs/engine-health/refuted.md` C19), and counted from then. The engine lamp lit only with the engine stopped (0–140.2 s with the failed crank, 2,496.1–2,500.0 s). The whole capture is on the release `raw-captures` as `2026-11-17_8z_first_drive_unfiltered_z1.txt.gz`. Read: `docs/engine-health/open.md` S1, H3, H7 | — |
| `55_8ad_harness_drive_z1.txt` | slcan+Z1, **filtered** | 2,091,990 | ✅ adapter | **`docs/engine-health/plan.md` 8ad, the captured drive on the USBtin's new harness** (60 Ω across H and L before, *the owner*), 26/11 about 14:10–15:48 local, the MFD out, listen only, the A/C off, the everyday state; started with the ignition on before the engine (**started at 202.4 s**) and stopped at the house with the engine running; odometer 156,868–156,921 km (0x520). **Aligned to VCDS's clock by engine speed: the capture starts 14:10:37.5** (four driving logs agree within 0.7 s; the laptop's note said 14:10:46); no key-off, so the clock is whole. The fault memory empty at all thirteen reads; 032/055 cold before −4.7 / +6.3 %, −0.92 g/s, at the end −5.5 / +7.0 %, −1.17 g/s. Town, the motorway with **full-throttle pulls in 3rd–5th** (seven in 3rd and 4th; to 6,438 rpm and 179 km/h, about 14:31–14:41), a queue, then **the warm stop at a petrol station 2,222–3,959 s (14:47:40–15:16:37 on VCDS's clock)**, the parking brake on, with **026 014 in neutral and two sweeps to about 3,500 rpm** at its end (about 3,646–3,736 s); a queue home (the hopping at a light pedal, *the owner*'s "teď", at about 4,370–4,422 s), and **the stop at the house 5,114–5,769 s (15:35:52–15:46:47)**. VCDS `vcds/vcds-step8ad-*`: 032 055 before; 014 020 033 from before the start, dropped at 14:14:50 and restarted as `drive-b` (14:17:11–15:06:23, through the pulls and the stop's first 18.5 min); 026 014 in neutral; 014 020 033 home; 014 001 003 at the house stop (wholly standing: **set by its header's clock, +5,208.2 s**, `tools/cylscan.py --offset`; engine speed aligns it 2.6 s out); 032 055 at the end. The engine lamp lit only before and 2.3 s into the start (0–204.7 s). A torn last line (`t2t280…`), the laptop's stop. The whole capture is on the release `raw-captures` as `2026-11-26_8ad_harness_drive_unfiltered_z1.txt.gz`. Read: `docs/engine-health/open.md` S1, S3, S4, S5, S12, S19, H21 | — |
| `56_8e_rear_probe_drive_z1.txt` | slcan+Z1, **filtered** | 1,858,387 | ✅ adapter | **`docs/engine-health/plan.md` 8e, the captured drive on the new rear probe, with 8ah, the air mass meter unplugged at the end of its warm stop**, 1/12 about 00:43–02:09 local, the MFD out, listen only, the A/C off, the everyday state; started with the ignition already on (the engine lamp lit from 0.1 s), **the engine started at 200.5 s**, stopped on the drive home before the garage, not at engine off; odometer 156,969–157,009 km (0x520). **Aligned to VCDS's clock by engine speed: the capture starts 00:43:09** (the drive's second part and the drive home within 0.4 s; the 8ah log set by the stall at the unplug, +3,463.3 s, 0.7 s from them); **one key-off of 3.4 s** (8ah's restart), so the clock is whole. The fault memory empty at every read but after 8ah; 032/055 cold before −5.5 / +4.7 %, −1.21 g/s (the old probe's learning), warm before 8ah −4.7 / +7.0 %, −1.33 g/s, before the clear −4.7 / +7.0 %, −1.43 g/s, just after the owner's clear 0.0 / −0.8 %, −1.39 g/s, at the end −4.7 / +5.5 %, −1.24 g/s. A cold drive, oil 90 °C at 1,023 s (01:00:12); **full-throttle pulls in 3rd and 4th about 1,191–1,712 s (01:03–01:12)**, to 6,348 rpm; **the warm stop 1,833–3,714 s (01:13:42–01:45:04)**, the parking brake on, oil 98–99 °C; **8ah: the meter's plug off at 3,480.7 s (01:41:10), back at 3,620.9 s (01:43:30)** — 140 s, the engine nearly stalling at the pull (to 560 rpm on VCDS, 663 on the bus's half-second mean); 0x280 b0 bit 7 set 3,483.1–3,621.1 s and **the brake unit's ASR lamp (0x1A0 b1 bit 1) 3,483.1 s to the restart** (the owner's amber lamp, the album 01:42:34); **the engine off at 3,714.6 s and started again at 3,719–3,720 s**, two minutes and more of idle, then home: two stops of about four minutes (4,081–4,315 s, 4,860–5,090 s) and high revs to 6,391 rpm about 4,497–4,726 s (01:58–02:02). VCDS `vcds/vcds-step8e-*` and `vcds/vcds-step8ah-*`: 032 055 cold before; **014 033 036** from before the start, dropped at 00:46:48 and restarted as `drive-2` (00:47:12–01:38:30, through the pulls and the stop to 8ah); 032 055 warm; **003 alone through 8ah** (01:40:53–01:47:26); 032 055 before and after the owner's clear; 014 033 036 home (01:54:11–02:07:58); 032 055 at the end. **Fault memory after 8ah: 16496 P0112 (G42) and 16486 P0102 (G70), both too low, sporadic** — the unplugged meter; cleared by the owner by hand. The engine lamp lit only before the start and at the restart (0.1–202.8 s, 3,719.0–3,722.8 s), never with the engine running — not at the unplug. The whole capture is on the release `raw-captures` as `2026-12-01_8e_rear_probe_drive_unfiltered_z1.txt.gz`. Read: `docs/engine-health/open.md` S1, S3, S19, H11, H23; `docs/engine-health/lambda-adaptation.md` | — |
| `57_8f_football_drive_z1.txt` | slcan+Z1, **filtered** | 575,579 | ✅ adapter | **`docs/engine-health/plan.md` 8f's second drive since 8ah's clear, captured: to football**, 1/12 about 20:06–20:33 local, the MFD out, listen only, the A/C off, the state not reported; started with the ignition on before the engine (**started at 138 s**), stopped at the destination with the engine idling; odometer 157,009–157,021 km (0x520). **Aligned to VCDS's clock by engine speed: the capture starts 20:06:29.3**; no key-off, so the clock is whole. The fault memory empty before and after every log; 032/055 cold before −4.7 / +5.5 %, −1.24 g/s, at the end (idling) −5.5 / +6.3 %, −1.29 g/s. A cold town drive, oil 90 °C at 1,205 s (20:26:34); **no pulls in 3rd or 4th** (*the owner*), the hardest to 6,350 rpm at 82 km/h (1,238 s, 2nd); **the only warm stop at the destination, 1,455 s to the end (20:30:44–20:33:13)**, the parking brake on. VCDS `vcds/vcds-step8f-football-*`: 032 055 before; 014 020 033 from before the start to the end, one part; 032 055 at the end. The engine lamp lit only before the start (0–140.4 s). The whole capture is on the release `raw-captures` as `2026-12-01_8f_football_drive_unfiltered_z1.txt.gz`. The owner's phone video of S26's squeal in the cabin, 20:33:32, 19 s after the capture's end (the album; `docs/engine-health/open.md` S26). Read: `docs/engine-health/open.md` S1, S3, S19 | — |
| `58_8f_home_drive_z1.txt` | slcan+Z1, **filtered** | 1,292,102 | ✅ adapter | **`docs/engine-health/plan.md` 8f's third drive since 8ah's clear, captured: home from football, the first hour** (`usbtin_capture.py --seconds 3600`; the rest is `59`), 1/12 about 22:26–23:27 local, the MFD out, listen only, the A/C off, the state not reported, outside about −3 °C (*the owner*); started with the ignition on before the engine (**started at 144 s**); odometer 157,021–157,034 km (0x520). **Aligned to VCDS's clock by engine speed: the capture starts 22:26:47.3** (the laptop's note said 22:26:3x); no key-off, so the clock is whole. The fault memory empty before and after every log; 032/055 cold before −6.3 / +6.3 %, −1.32 g/s, warm on the drive home after `59` −6.3 / +7.0 %, −1.23 g/s. A cold idle on the spot and a short drive, oil 90 °C at 1,018 s (22:43:45); **full-throttle pulls about 1,050–1,250 s** (to 6,482 rpm and 139 km/h); **the warm stop 1,304 s to the end (22:48:31–23:26:47)** and on into `59`, the parking brake on, oil 97–99 °C, the driver's door open 1,449–1,565 s. VCDS `vcds/vcds-step8f-home-*`: 032 055 before; 014 020 033 from before the start in two parts (the ECU dropped at 22:29:30; the second from 22:29:53 to 23:31:36, through the stop and `59`); 032 055 on the drive home. The engine lamp lit only before the start (0–146.0 s). The whole capture is on the release `raw-captures` as `2026-12-01_8f_home_drive_unfiltered_z1.txt.gz`. Read: `docs/engine-health/open.md` S1, *Thirty-two minutes level*; S3, S19 | — |
| `59_8f_home_drive_end_z1.txt` | slcan+Z1, **filtered** | 139,076 | ✅ adapter | **The rest of `58`**: the capture restarted when the first stopped at the hour; **it starts 23:26:51.4 on VCDS's clock** (by engine speed against the drive log of `58`), about 4 s after `58` ends; the end of the warm stop to 295 s (23:31:46) and about 1½ minutes of the drive home, killed while driving (the last minutes home unrecorded; `C\r` not sent, the adapter unplugged by the owner). Odometer 157,034 km. Its stop is not named on its own (the strongest slot 1.0 rpm clear: the floor as even as `58`'s end). The whole capture is on the release `raw-captures` as `2026-12-01_8f_home_drive_part2_unfiltered_z1.txt.gz`. Read with `58` | — |
| `60_8ae_drive_z1.txt` | slcan+Z1, **filtered** | 1,587,797 | ✅ adapter | **`docs/engine-health/plan.md` 8ae, the captured drive on the air mass meter's renewed plug**, 2/12 about 03:08–04:23 local, the MFD out, listen only, the A/C off, the everyday state, outside about −3 °C (*the owner*); started before the ignition (**the engine started at 211 s**), stopped at the house with the engine running; odometer 157,035–157,074 km (0x520). **Aligned to VCDS's clock by engine speed: the capture starts 03:08:22.5** (014, 001 and 003 of the first log within 0.05 s). **One key-off at a petrol station, the bus silent from 3,697.6 s for 96.3 s** — the capture's clock reads 36.3 s, **one whole minute short** (the second log aligns 60.2 s later than the first): every time after 3,697.6 s is 60.2 s later on the wall clock than the start plus the capture's time. The fault memory empty at all six reads; 032/055 cold before −6.3 / +7.8 %, −1.19 g/s, at the end −4.7 / +7.0 %, −1.38 g/s. A cold idle and drive, **fourteen full-throttle pulls in 3rd–5th about 1,196–1,807 s (03:28–03:38)**, **the warm stop 1,864–3,421 s (03:39:26–04:05:23)**, the parking brake on, oil 94–100 °C; the drive to a petrol station and the key-off; **the stop at the house 4,085–4,357 s (04:17:28–04:22:00 on the wall clock)**. VCDS `vcds/vcds-step8ae-*`: 032 055 before; **014 001 003** from before the start to the key-off (offset +121.14 s) and again from 04:11:59 to the end (+3,756.94 s); 032 055 at the end. The engine lamp lit only before the start (0–213.4 s) and over the key-off's restart (3,733.9–3,758.9 s, the engine started at 3,756.4 s), never with the engine running. The whole capture is on the release `raw-captures` as `2026-12-02_8ae_drive_unfiltered_z1.txt.gz`. Read: `docs/engine-health/open.md` S1, S3, H23; `docs/engine-health/lambda-adaptation.md` | — |
| `61_8ae_drive2_z1.txt` | slcan+Z1, **filtered** | 1,099,633 | ✅ adapter | **`docs/engine-health/plan.md` 8ae's second captured drive on the air mass meter's renewed plug, with VCDS 003 on the pulls**, 2/12 about 08:15–09:07 local, the MFD out, listen only, the A/C off, the everyday state; started before the ignition (**the engine started at about 30 s**), stopped on the way home with the engine running ("konec" at 09:05:18, the last minutes unrecorded); odometer 157,074–157,094 km (0x520). **Aligned to VCDS's clock by engine speed: the capture starts 08:15:48.6** (the log's offset +43.04 s); no key-off, so the clock is whole. The fault memory empty before and after; 032/055 at "konec", driving at 1,400 rpm, −5.5 / +7.8 %, −1.32 g/s (no cold reading before). A cold idle on the spot (161–222 s, oil 38 °C), oil 90 °C at about 1,090 s (08:34); **short stops only, no long warm stop** (*the owner*: an appointment) — warm at 1,146 s (69 s), 1,264 s (93 s) and 1,496 s (78 s), oil 90–94 °C; **three full-throttle pulls about 2,000–2,770 s** (08:49–09:02; to 6,240 rpm). VCDS `vcds/vcds-step8ae-drive2-*`: **014 001 003** from just after the start to "konec", one part; 032 055 at the end. The engine lamp lit only before the start (0–30.3 s). The whole capture is on the release `raw-captures` as `2026-12-02_8ae_drive2_unfiltered_z1.txt.gz`. Read: `docs/engine-health/open.md` S1, S3, H23 | — |
| `62_8ae_work_z1.txt` | slcan+Z1, **filtered** | 1,021,531 | ✅ adapter | **`docs/engine-health/plan.md` 8ae's third captured drive on the air mass meter's renewed plug, to work, with two standing sweeps and a warm stop** (*the owner*'s request), 2/12 about 09:49–10:37 local, the MFD out, listen only, the A/C off, the everyday state; started before the ignition (**the engine started at 162 s**, 09:52:03), the engine warm from the morning (oil 58 °C at the start), stopped with the engine running as he drove off; odometer 157,095–157,104 km (0x520). **Aligned to VCDS's clock by engine speed: the capture starts 09:49:20.7** (the two driving logs within 0.13 s; the sweep's log by engine speed within 0.2 s of its header); no key-off, so the clock is whole. The fault memory empty at every read; 032/055 before −6.3 / +7.8 %, −1.31 g/s, at the end, driving off, −3.9 / +7.0 %, −1.05 g/s. A 4½-minute idle on the spot (163–457 s, oil 57 °C), a town drive, **eight full-throttle pulls 1,080–1,386 s** (10:07–10:12; to 6,410 rpm, oil 95–102 °C), **a stop 1,736–2,764 s (10:18:17–10:35:25)**, the parking brake on: **two sweeps in neutral to about 3,500 rpm** to about 2,080 s, then **the warm stop 2,083–2,769 s**, oil 102–105 °C. VCDS `vcds/vcds-step8ae-work-*`: 032 055 before; 014 001 003 from before the start (offset +204.85 s for its second part); **014 020 033** on the pulls and the first sweep (+1,137.98 s); **026 014 020** on the second sweep (+1,951.94 s, by its header); **014 020 033** through the warm stop (+2,178.94 s, by its header); 032 055 at the end. The engine lamp lit only before the start (0.1–164.8 s). The whole capture is on the release `raw-captures` as `2026-12-02_8ae_work_unfiltered_z1.txt.gz`. Read: `docs/engine-health/open.md` S1, S3, S4, S5 | — |
| `63_belt_drive_z1.txt` | slcan+Z1, **filtered** | 1,872,556 | ✅ adapter | **`docs/engine-health/plan.md` Step 1's captured drive after the timing belt, its tensioner and idler, the water pump, the ribbed belt and a new alternator** (the garage, 8/12), by *The protocol after every change*, 8/12 about 16:04–17:31 local, the MFD out, listen only, the everyday state; started before the ignition (**the engine started at 198 s**, 16:07:08), stopped with the engine running; odometer 157,185–157,227 km (0x520). **Aligned to VCDS's clock by engine speed: the capture starts 16:03:49.5** (the drive log's second part, offset +240.54 s); no key-off, so the clock is whole. The fault memory empty at every read; 032/055 cold before the start −1.6 / +1.6 %, −0.83 g/s, and warm at the end of the stop, after the loads, −0.8 / +4.7 %, −1.20 g/s. A cold idle on the spot (198–525 s, oil 20–35 °C), oil 90 °C at about 1,308 s (16:25:37), **18 full-throttle pulls** and a motorway stretch (to 6,246 rpm at 2,615 s), **the warm stop 2,843–4,364 s (16:51:12–17:16:34, 25.4 min)**, the parking brake on, untouched; **then what is not the reading**: the owner's throttle blips from 4,365 s (17:16:35), idle, the charging with the loads from about 17:23 (the A/C 4,925–5,038 s, the driver's door 4,792–5,035 s), to 5,218 s. `changecheck.py` reads it `--until 4364`. VCDS `vcds/vcds-stepbelt-*`: 032 055 before; **014 001 003** from just after the start (its first part, 28 s, before the ECU dropped, does not align); **004** through the charging (17:22:36–17:29:07); 032 055 at the end of the stop. The engine lamp lit only before the start (0–200.3 s). The whole capture is on the release `raw-captures` as `2026-12-08_belt_drive_unfiltered_z1.txt.gz`. Read: `docs/engine-health/open.md` S1, S3, S25, H24 | — |
| `64_belt_home_z1.txt` | slcan+Z1, **filtered** | 359,858 | ✅ adapter | **The drive home after `63`**, 8/12 about 17:31–17:48 local, the same session, the MFD out, listen only; started with the engine running since `63` (the minute between the two unrecorded), stopped before the garage with the engine running; odometer 157,227–157,233 km (0x520). **Aligned to VCDS's clock by engine speed: the capture starts 17:31:27** (offset +31.04 s, found by a fine search: `cylscan.align()`'s half-second step misses its narrow minimum and reports 47 rpm); no key-off. A town drive, a pull to 6,474 rpm at 485 s (17:39:31), **a stop 745–1,002 s (17:43:52–17:48:09)**, the parking brake on, oil 99–100 °C. VCDS `vcds/vcds-stepbelt-home-*`: **014 001 003** 17:31:58–17:46:30; 032 055 at the end, −1.6 / +6.3 %, −1.30 to −1.28 g/s; the fault memory empty. The whole capture is on the release `raw-captures` as `2026-12-08_belt_home_unfiltered_z1.txt.gz`. Read: `docs/engine-health/open.md` S1, S3 | — |
| `65_first1_z1.txt` | slcan+Z1, **filtered** | 1,297,608 | ✅ adapter | **`docs/engine-health/plan.md` *First*, the first of the three captured drives with nothing changed (`first1`), by *The protocol after every change*** — the first capture after the owner cleaned and sealed the throttle body's plug the same evening (*After a change*), 8/12 about 23:02–00:02 local, the MFD out, listen only, the everyday state, the A/C off; started before the ignition (**the engine started at 139 s**, 23:04:21.5), stopped on the way home with the engine running; odometer 157,234–157,267 km (0x520). **Aligned to VCDS's clock by engine speed: the capture starts 23:02:02.4** (offset +132.2 s, a clear minimum); no key-off, so the clock is whole. The fault memory empty at every read; 032/055 cold before the start −1.6 / +6.3 %, −1.30 g/s, and warm on the way home −2.3 / +4.7 %, −1.28 g/s. A cold idle on the spot (139–252 s), oil 90 °C at 1,027 s (23:19:10), **12 full-throttle pulls** in 3rd and 4th and a motorway stretch (163.5 km/h at 1,102 s, 6,378 rpm at 1,191 s), **the warm stop 1,810–3,530 s (23:32:12–00:00:52, 28.7 min)**, the parking brake on, untouched, oil 97–102 °C. VCDS `vcds/vcds-first1-*`: 032 055 before; **014 001 003** 23:04:14–00:00:44 in one part; 032 055 at the end. The engine lamp lit only before the start (0–141.5 s). The whole capture is on the release `raw-captures` as `2026-12-08_first1_unfiltered_z1.txt.gz`. Read: `docs/engine-health/open.md` S1, S3 | — |
| `66_step2_z1.txt` | slcan+Z1, **filtered** | 1,798,302 | ✅ adapter | **`docs/engine-health/plan.md` *Next*, Step 2's captured drive (`step2`), by *The protocol after every change*** — the first capture after the earth point by the ECU was renewed (**the ECU unplugged, so 032 and 055 started from zero**) and the light switch, with `first2`'s groups; 10/12 about 02:46–04:08 local, the MFD out, listen only, the everyday state, the A/C off; started with the ignition on and the engine off (**the engine started at 76.5 s**, 02:47:23.6), stopped at "konec" on the way home with the engine running; odometer 157,270–157,316 km (0x520). **Aligned to VCDS's clock by engine speed: the capture starts 02:46:07.1** (offset +172.6 s, the same on both sides of the key-off). **One key-off of 10.7 s** (3,572–3,583 s, 03:45:39–03:45:50), the clock whole across it. The fault memory empty at every read; 032/055 cold before the start **0.0 / 0.0 %, 0.00 g/s** (the reset), warm at the end −3.1 / +7.0 %, 055 −0.43 / −0.80 g/s. Driving from 182 s, oil 90 °C at 1,025 s (03:03:12), **20 full-throttle pulls** and a motorway stretch (151.9 km/h at 1,279 s), **the warm stop 1,985–3,572 s (03:19:12–03:45:39, 26.5 min)**, the parking brake on, untouched, oil 98–102 °C; **a restart** and 2.5 minutes of standing idle (3,584–3,740 s), **a calm drive**, **a second standing idle 4,103–4,475 s (03:54:30–04:00:42)**, the driver's door open 4,107–4,134 s; then a drive with pulls (6,467 rpm at 4,822 s). VCDS `vcds/vcds-step2-*`: 032 055 before; **014 003 004** 02:46:54 (the engine off; the start dropped the K-line) and 02:48:59–04:08:05 in a second part; 032 055 at the end. **014's detection `aktivováno` but its count 0 at every standing idle** (the reset; `docs/engine-health/open.md` S3). The engine lamp lit only at the two key-ons (0–78.7 s, 3,582.9–3,586.4 s). The whole capture is on the release `raw-captures` as `2026-12-10_step2_unfiltered_z1.txt.gz`. Read: `docs/engine-health/open.md` S1, S3, H22, H23 | — |
| `67_stagez4_z1.txt` | slcan+Z1, **filtered** | 1,353,492 | ✅ adapter | **`docs/engine-health/plan.md` `ecu2`'s captured drive, the first on Stage Z at 4 steps** (the idle's spark tables 0x0B87B and 0x0B850 lowered four steps, written over OBD the same night after the original was written back; **every adaptation reset by the flash**), by *The protocol after every change*; 12/12 about 01:53–02:56 local, the garage then a cold drive round the area, the MFD out, listen only, the everyday state, the A/C off; started with the ignition off; **VCDS read the brake unit's (03) fault memory with the ignition on**: 0x1A0 b1 0xC0 / 0xC5 for 7.6 s, then 0x43 and 0x42 as the unit restarted (119–129 s; `docs/firmware/can-decoding.md`, trap 1); **the engine started at 681 s** (02:04:17); odometer 157,394–157,410 km (0x520). **Aligned to VCDS's clock by engine speed: the capture starts 01:52:56.0** (offset +661.0 s); no key-off. The fault memory of the engine empty at every read (17 and 19 01314 sporadic, the ECU silent on the bus while written; 46 three sporadic; cleared by the owner); 032/055 warm at the end −1.6 / +4.7 %, 055 −0.76 / −0.28 g/s. A cold drive without pulls to oil 90 °C at 1,642 s (02:20:18), **four full-throttle pulls** right after it, **the warm stop 1,742–3,330 s (02:21:58–02:48:26, 26.5 min)**, the parking brake on, the driver's door open 2,424–2,502 s, oil 94–98 °C; the drive home under 3,200 rpm and a 74-s stop at its end. VCDS `vcds/vcds-stagez4-*`: other units' faults before the start; **014 001 003** 02:03:57–02:48:10 in one part; 032 055 at 02:49:20. The engine lamp lit only before the start (0–683.1 s). The whole capture is on the release `raw-captures` as `2026-12-12_ecu2_stagez4_unfiltered_z1.txt.gz`. Read: `docs/engine-health/open.md` S1, S3; `docs/engine-health/plan.md`, *After a change* | — |
| `68_garage_idle_z1.txt` | slcan+Z1, **filtered** | 208,447 | ✅ adapter | **A warm idle in the garage on Stage Z at 4 steps, after `67`**: 12/12 03:05:56–03:15:36 local (aligned to the 055 log's three blips, offset +26.6 s), the engine restarted about ten minutes after `67`'s, still warm (oil 89–98 °C), the garage door open, the everyday state not asked for; the engine running from the first frame to the last; **the owner blipped the throttle three times** (27, 119, 179 s) for 055 to learn in steps. VCDS `vcds/vcds-stagez4-garage-*`: **055 032 003** 03:06:23–03:12:00 (055's learnt air −0.65 → −0.93 g/s in its first 75 s, 032's idle cell −1.6 → −2.3 % at 03:11), **014 003** 03:12:44–03:15:20; the fault memory empty before and after. **Cylinder 3 in a swell from the first minute** (−11 to −16 %, as at `67`'s last stop), not with the blips. Not a reading of the change. The engine lamp never lit. The whole capture is on the release `raw-captures` as `2026-12-12_ecu2_garage_idle_unfiltered_z1.txt.gz`. Read: `docs/engine-health/open.md` S1 | — |
| `69_stagez4_drive2_z1.txt` | slcan+Z1, **filtered** | 1,354,421 | ✅ adapter | **`docs/engine-health/plan.md` `ecu2b`, Stage Z's second captured drive at 4 steps**, nothing changed since `67`–`68` (the car not driven between), by *The protocol after every change*; 13/12 about 14:05–15:08 local, the MFD out, listen only, the everyday state; started with the ignition off, **the engine started at about 163 s** (14:08:18); odometer 157,410–157,430 km (0x520). **Aligned to VCDS's clock by engine speed: the capture starts 14:05:34.8** (offset +94.8 s); no key-off. The fault memory empty at every read; 032/055 warm at the end −2.3 / +4.7 %, 055 −0.01 / −1.06 g/s. Oil 80 °C 14 minutes after the start, **ten full-throttle pulls** from about 14:30, **the warm stop 2,116 s to the end (14:40:51–15:08, 27.5 min)**, the parking brake on, oil 97–99 °C; 3 in a swell for its first ten minutes, level after. **The A/C never on on the bus** (0x288 b2 0x10 throughout), though the owner switched it on while driving. VCDS `vcds/vcds-stagez4-drive2-*`: **014 001 003** 14:07:09–15:06:40 in one part; 032 055 at 15:07:46. The engine lamp lit only before the start (0–164.9 s). The adapter was not closed with `C\r` (the port refused to reopen; unplugged). The whole capture is on the release `raw-captures` as `2026-12-13_ecu2b_unfiltered_z1.txt.gz`. Read: `docs/engine-health/open.md` S1, S3; `docs/engine-health/plan.md`, *After a change* | — |
| `70_stagez8idle_z1.txt` | slcan+Z1, **filtered** | 1,081,528 | ✅ adapter | **`docs/engine-health/plan.md` `ecu3`'s captured drive: the idle's spark tables 8 steps later, idle rows only** (`stagez-8-idle.bin`, the cranking rows 120/160 and 360 the original's), written over OBD that evening over Stage Z 4 and read back equal, by *The protocol after every change*; 13/12 about 22:31–23:22 local, the MFD out, listen only, the everyday state, the A/C off; a cold start, **the engine started at 51.4 s**; odometer 157,433–157,466 km (0x520). **Aligned to VCDS's clock by engine speed: the capture starts 22:31:47.7** (offset +41.3 s); no key-off. **The image did not reach the warm idle**: 003 read 2.8° at the stop, the original's (Stage Z 4 0.4°), the air 3.07 g/s — the rows the warm idle runs on are among those kept (`ecu/README.md`, *Which rows the idle runs on*). The engine's fault memory empty at every read (17 and 19 01314, 46 01483 and 00928, sporadic, after the write; cleared by the owner); 032/055 before the write (Stage Z 4's) −1.6 / +5.5 %, 055 −1.04 g/s; warm at 23:10 −3.1 / +4.7 %, 055 to −1.29 g/s. Oil 90 °C at 967 s, **17 full-throttle pulls, the eleven in 3rd or 4th all in the meter's low state** (6,373 rpm at 1,662 s), **the warm stop 1,803–3,005 s (23:01:50–23:21:53)**, the parking brake on, **broken by the owner's blips for 055** (about 2,294–2,600 s, 23:10–23:15) and the driver's door open 2,632–2,769 s; oil 97–102 °C. VCDS `vcds/vcds-stagez8idle-*`: 032 055 before the write; other units' faults after it; **014 001 003** 22:32:29–23:08; **032 055 003** 23:10–23:15 (the blips); **014 001 003** 23:16–23:22. 014's recognition held off for 19.5 minutes after the start. The engine lamp lit only before the start (0–53.8 s). The whole capture is on the release `raw-captures` as `2026-12-13_ecu3_unfiltered_z1.txt.gz`. Read: `docs/engine-health/open.md` S1, S3; `docs/engine-health/plan.md`, *After a change* | — |
| `71_stagez8_z1.txt` | slcan+Z1, **filtered** | 1,520,582 | ✅ adapter | **`ecu3c`, the idle's spark tables 8 steps later in every row** (`stagez-8.bin`, the cranking rows with them; not in `plan.md` — the owner's change of order at the car, 13/12), written over `ecu3` without a read-back, **every adaptation zero after the flash** (032 0.0 / 0.0 %, 055 0.00 at 23:53); 13/12 23:55–14/12 01:06 local, the MFD out, listen only, the everyday state, the A/C off; **started warm** (coolant 77 °C), the engine started at 60.7 s; odometer 157,468–157,484 km (0x520). **Aligned to VCDS's clock by engine speed: the capture starts 23:55:46** (offset +41.9 s); no key-off. The fault memory empty at every read; 032/055 at 00:33 −1.6 / +4.7 %, 055 −0.11 / −0.60 g/s. A short drive with the first full-throttle pulls (6,468 rpm at 492 s), **the first warm stop 598–2,464 s (00:05:44–00:36:50, 31 min)**, the parking brake on, 055 relearnt in its last minutes (032 055 003 00:33–00:36); a drive 2,464–3,213 s with the rest — **12 full-throttle pulls in all, the seven in 3rd or 4th all in the meter's high state** (the owner had said none) — and no motorway; **the second warm stop 3,213–4,238 s (00:49:19–01:06:24, 17 min)**, the driver's door open 3,424–3,480 s; oil 97–99 °C. VCDS `vcds/vcds-stagez8-*`: 032 055 after the write; **014 001 003** 23:56–00:32; **032 055 003** 00:33–00:36; **014 001 003** 00:36:50–01:06. 014's recognition held off for 9.8 minutes into its second log. The engine lamp lit only before the start (0–62.8 s). The whole capture is on the release `raw-captures` as `2026-12-13_ecu3c_unfiltered_z1.txt.gz`. Read: `docs/engine-health/open.md` S1, S3; `docs/engine-health/plan.md`, *After a change* | — |
| `72_advance8_z1.txt` | slcan+Z1, **filtered** | 1,188,802 | ✅ adapter | **`ecu5c`, the idle's spark tables 8 steps earlier in every row** (`advance-8.bin`, built at the car that night and verified; not in `plan.md`), written over `ecu3c`, **every adaptation reset by the flash**, the throttle's basic setting 098 run by the owner by hand before the start; 14/12 01:31–02:27 local, the MFD out, listen only, the everyday state, the A/C off; started warm (coolant 81 °C), the driver's door open 12–54 s, **the engine started at 69.7 s**; odometer 157,484–157,515 km (0x520). **Aligned to VCDS's clock by engine speed: the capture starts 01:31:51.5** (offset +41.5 s); no key-off. The fault memory empty at every read; 032/055 at 01:59 −3.9 / +4.7 %, 055 −0.02 / −1.44 g/s. Oil 90 °C at 490 s, **18 full-throttle pulls**, of the eleven in 3rd or 4th two between the meter's states, then nine low (6,306 rpm at 1,019 s), a motorway stretch (156 km/h, the owner), **the warm stop 1,536 s to the end (01:57:27–02:27:07, 29.6 min)**, the parking brake on, 055 relearnt in it (032 055 003 01:58:43–02:04), the driver's door open from 3,303 s; oil 95–97 °C. VCDS `vcds/vcds-advance8-*`: **014 001 003** 01:32:33–01:57; **032 055 003** 01:58:43–02:04; **014 001 003** 02:05:10–02:27, 014 `deaktiv.` for its first 3.4 minutes. 014's recognition after the flash 5.3 minutes. The engine lamp lit only before the start (0.1–72.0 s). The whole capture is on the release `raw-captures` as `2026-12-14_ecu5c_unfiltered_z1.txt.gz`. Read: `docs/engine-health/open.md` S1, S3; `docs/engine-health/plan.md`, *After a change* | — |
| `73_stagez10_z1.txt` | slcan+Z1, **filtered** | 1,040,545 | ✅ adapter | **`ecu6`, the idle's spark tables 10 steps later in every row** (`stagez-10.bin`, built at the car that night and verified; not in `plan.md`), written over `ecu5c`, every adaptation reset by the flash, 098 run again by the owner; 14/12 02:52–03:40 local, the MFD out, listen only, the everyday state, the A/C off; started warm (coolant 83 °C), **the engine started at 73.8 s**; odometer 157,515–157,526 km (0x520). **Aligned to VCDS's clock by engine speed: the capture starts 02:52:06.5** (offset +115.5 s, the drive log's second part); no key-off. The fault memory empty at every read (17 and 19 cleared by the owner after the write); 055 at 03:10 −0.01 / −0.67 g/s; **032/055 read 03:46–03:47 after the capture had stopped**: −0.8 / +4.7 %, 055 +0.22..+0.30 / −0.71 g/s. Oil 90 °C at 468 s, **seven full-throttle pulls, the four in 3rd or 4th all in the meter's high state** (6,421 rpm at 751 s), no motorway, **the warm stop 893 s to the end (03:07:00–03:40:25, 33 min)**, the parking brake on, 055 relearnt in it (055 014 003 03:09:56–03:14), the driver's door open 1,988–2,017 and 2,633–2,697 s; oil 97–98 °C. VCDS `vcds/vcds-stagez10-*`: **014 001 003** 02:52:56, the ECU dropped at 02:53:39; its second part 02:54:02–about 03:09 (running two minutes into the stop); **055 014 003** 03:09:56–03:14; **014 001 003** 03:14:29–03:40; 032 055 at 03:46. 014's recognition after the flash 5.5 minutes. The engine lamp lit only before the start (0.1–76.1 s). The whole capture is on the release `raw-captures` as `2026-12-14_ecu6_unfiltered_z1.txt.gz`. Read: `docs/engine-health/open.md` S1, S3; `docs/engine-health/plan.md`, *After a change* | — |
| `74_steep_z1.txt` | slcan+Z1, **filtered** | 1,286,045 | ✅ adapter | **`docs/engine-health/plan.md` `ecu7`, the steep spark** (`steep.bin`: `0x0B850`'s rows 600 / 760 / 960 / 1,280 rpm at 11.0 / 4.25 / −4.75 / −4.75°, `0x0B87B` the original's), written cold over `stagez-10.bin` with the black cable 12:09–12:23 (no 032/055 before, no read-back, *the owner*), every adaptation reset by the flash, the sporadic no-communication codes cleared and 098 run by the owner; 14/12 about 12:34–13:33 local, the MFD out, listen only, the everyday state; started cold (coolant 22 °C), **the engine lamp off at 65.6 s, the start**; odometer 157,529–157,548 km (0x520). **Set to the laptop's clock by the parking brake at the warm stop** (1,771 s = 13:03:24): the capture starts about 12:33:53; no key-off. Oil 90 °C at about 1,110 s (12:52:26), **four full-throttle pulls, the meter high** (`Hb`, b7 188 at 4,500 rpm), **the warm stop 1,771–3,482 s (13:03:24–13:31:55, 28.5 min)**, the parking brake on, **the A/C on 3,271–3,404 s** (the protocol's two minutes), then a minute untouched; oil 99–101 °C. VCDS `vcds/vcds-steep-*`: **014 001 003** from 12:34:44, the ECU dropped at 12:35:14; its second part 12:35:37–13:31:32; **032 055** 13:32:45–13:33:06, read while driving off (−1.6 / +6.3 %, 055 −0.76 / −0.86 g/s). The fault memory empty at every read. 014's recognition after the flash about 10.5 minutes. The capture stopped about 13:33:40, not at engine off. The whole capture is on the release `raw-captures` as `2026-12-14_ecu7_unfiltered_z1.txt.gz`. Read: `docs/engine-health/open.md` S1, S3; `docs/engine-health/plan.md`, *After a change* | — |
| `75_idle860_z1.txt` | slcan+Z1, **filtered** | 2,334,609 | ✅ adapter | **`docs/engine-health/plan.md` `ecu8`, the idle at 860 rpm** (`idle860-z10.bin`: `stagez-10.bin`'s spark, the idle curve's 20 °C and 85 °C points at 860 rpm), written over `steep.bin` with the black cable (the first attempt 16:24 stopped at 50 %, the cable not fully home; the second 16:35–16:51 succeeded, no read-back, *the owner*), every adaptation reset by the flash, the sporadic no-communication codes cleared and 098 run by the owner; 14/12 16:55–18:44 local, the MFD out, listen only, the everyday state; started part-warm (oil and coolant 42 °C), **the engine lamp off at 95.0 s, the start**; odometer 157,548–157,565 km (0x520). **Set to the laptop's clock by the A/C** (on at 6,219.1 s = 18:39:15): the capture starts about 16:55:36. **About an hour of stop-and-go queue**, oil 90 °C at 961 s; **a restart at 3,979 s (about 18:02)**, the key off well under a minute (the lamp 3,979–3,983 s), so no minutes lost; **eight full-throttle pulls**, the two highest after the restart (6,414 rpm at 4,021 s, 6,431 at 4,532 s), the meter low (b7 170 at 4,500 rpm, the one usable pull); **the warm stop 4,649 s to the end (18:13:05–18:44:15, 31 min)**, the parking brake on (and 4,151–4,388 s), the driver's door open 4,673–4,734 s, **the A/C on 6,219–6,339 s** (the protocol's two minutes), then a minute untouched; oil 104–108 °C, coolant to 102.8 °C. VCDS `vcds/vcds-idle860*`: **014 001 003** from 16:56:24, the ECU dropped at 16:57:25, its second part 16:57:48–18:05:20 — **014 `aktivováno` almost throughout yet counting nothing**; **014 032 055** 18:06:17–18:08:16 (055 relearnt; 032 +0.8 / +3.9 %); **014 001 003** 18:09:21–18:42:21 (014 counting from 18:10:52); **032 055** 18:43:17–18:43:38 (+0.8 / +5.5 %, 055 0.00 / −0.35 g/s at 860–870 rpm). The fault memory empty at every read. The whole capture is on the release `raw-captures` as `2026-12-14_ecu8_unfiltered_z1.txt.gz`. Read: `docs/engine-health/open.md` S1, S3; `docs/engine-health/plan.md`, *After a change* | — |
| `76_fuel3_z1.txt` | slcan+Z1, **filtered** | 34,816,002 | ✅ adapter | **`docs/engine-health/plan.md` `fuel3`, the per-cylinder fuel factor on cylinder 3 alone** (`fuel3.bin`: the original, the mask `0x06D8C` 05 → 02, the map `0x092CC`'s 800 and 1,000 rpm rows at 148, +15.6 %), written 15/12 at 01:20–01:3x over `idle860-z10.bin` with ecuflash-master, checksum matched, every adaptation reset by the flash, the no-communication codes cleared and 098 run by the owner; 15/12 about 01:45:5x–02:47 local, the MFD out, listen only; started cold (oil 28 °C), **the engine lamp off at 124.3 s, the start** (the bulb check only); odometer 157,568–157,601 km (0x520). Oil 90 °C at 02:02:38, **eight full-throttle pulls, the meter low** (b7 163 at 4,500 rpm, `LLLLLL`), the motorway to about 02:12; **the warm stop 1,859–3,713 s (about 02:16–02:47, 31 min)**, the parking brake on, the A/C off throughout but 3,719–3,731 s; oil 97 °C. VCDS `vcds/vcds-fuel3-*`: **014 033 003** from 01:46:21; at the stop **032 055 033** 02:18:31–02:19:31 (032 −1.6 / +5.5 %), 014 033 003 under a minute, 032 055 033 02:21–02:23:41 (055 settled), **014 033 003** 02:24:2x–02:46:11 (the protocol's reading), **032 055** for 20 s at 02:47 (**−4.7 / +5.5 %**, 055 −0.08 / −1.18 g/s). The fault memory empty at every read. The whole capture is on the release `raw-captures` as `2026-12-15_fuel3_unfiltered_z1.txt.gz`. Read: `docs/engine-health/open.md` S1, S3; `docs/engine-health/plan.md` Part 2, *`fuel13`* and *`fuel34`* | — |
| `77_fuel13_z1.txt` | slcan+Z1, **filtered** | 27,851,330 | ✅ adapter | **`docs/engine-health/plan.md` `fuel13`, the factor on cylinders 1 and 3** (`fuel13.bin`: the original, the mask 05 → 03, the 800 and 1,000 rpm rows at 138, +7.8 %; the four factors summing to 532 as on `76`), written 15/12 at 03:13:42 over `fuel3.bin` with ecuflash-master, checksum matched, the adaptations reset, cleared and 098 by the owner; 15/12 about 03:40–04:30 local, the MFD out, listen only; started warm from the write session, **the engine lamp off at 72.8 s, the start** (the bulb check only); odometer 157,608–157,621 km (0x520). No motorway (the owner's choice): oil 90 °C at 03:52:29, **ten full-throttle pulls by the bus' count, the meter high** (b7 191 at 4,500 rpm, `HHHHHHH`); the A/C on 114–469, 644–758, 949–1,113 s, the driver's door open 475–511 s; **the warm stop 1,201–2,987 s (about 04:00–04:30, 30 min)**, the parking brake on, the A/C on 2,924–2,939 s; oil 98 °C. **`cylscan.py` cannot name the 25-minute stop** (the strongest slot 1.0 rpm clear): its figures by name are left out of `changecheck.py` and `cylshare.py` (`NAMED_SHARE`), the pairs read by the wheel (`pairscan.py`). VCDS `vcds/vcds-fuel13-*`: **014 033 003** from 03:41:19 (dropped at 03:41:56, its second part from 03:42:19); at the stop **032 055 033** 04:01:5x–04:05:3x (−7.0 / +7.0 %), **014 033 003** 04:06:1x–04:28:35 — **014 counted nothing at the stop, recognition `aktivováno` throughout; once (12) in the whole session, at 1,880 rpm** —, **032 055** for 20 s at 04:29:4x (**−5.5 / +7.0 %**). The fault memory empty at every read. The whole capture is on the release `raw-captures` as `2026-12-15_fuel13_unfiltered_z1.txt.gz`. Read: `docs/engine-health/open.md` S1, S3; `docs/engine-health/plan.md` Part 2, *`fuel34`* | — |
| `78_fuel34_z1.txt` | slcan+Z1, **filtered** | 22,825,088 | ✅ adapter | **`docs/engine-health/plan.md` `fuel34`, the factor on cylinders 3 and 4** (`fuel34.bin`: the original, the mask 05 → 06, 138 at 800 and 1,000 rpm, the sum 532), written 15/12 at 04:46–05:0x over `fuel13.bin` with ecuflash-master, checksum matched, the adaptations reset, cleared and 098 by the owner; 15/12 about 05:08–05:49 local, the MFD out, listen only; started warm (oil 63 °C), **the engine lamp off at 57.7 s, the start** (the bulb check only); odometer 157,621–157,633 km (0x520). Oil 90 °C at about 05:17, **six full-throttle pulls by the bus' count, the meter high** (b7 190 at 4,500 rpm, `HH`); the A/C on 65–176, 280–359, 488–524, 773–831 s; **the warm stop 876–2,434 s (about 05:23–05:49, 26 min)**, the parking brake on, nothing touched; oil 97 °C. `cylscan.py` names the stop from its minute windows only (2.0 rpm clear) and **its names within a pair are in doubt** (`docs/engine-health/open.md` S1, *Every stroke named*). VCDS `vcds/vcds-fuel34-*`: **014 033 003** from 05:09:08 (dropped at 05:09:40, its second part 05:10:04 to the end of the stop), faults after at 05:48:59; **032 055** read at 05:53 on the way home, after the capture had stopped (**−3.9 / +4.7 %**, 055 −0.58 to −0.68 / −0.26 g/s). The fault memory empty at every read. The whole capture is on the release `raw-captures` as `2026-12-15_fuel34_unfiltered_z1.txt.gz`. Read: `docs/engine-health/open.md` S1, S3; `docs/engine-health/plan.md` Part 2, *`fuel34`* | — |
| `79_fuel134_z1.txt` | slcan+Z1, **filtered** | 42,634,982 | ✅ adapter | **`docs/engine-health/plan.md` `fuel134`, the factor on cylinders 1, 3 and 4** (`fuel134.bin`: the original, the mask 05 → 07, 138 at 800 and 1,000 rpm, the sum 542), written 15/12 about 11:0x over `fuel34.bin` with ecuflash-master, checksum matched, the adaptations reset, cleared and 098 by the owner; 15/12 about 11:17–12:33 local, the MFD out, listen only; **started cold** (oil 30 °C, coolant 28 °C) at 79.5 s, **the engine lamp off at 81.8 s** (the bulb check) **and lit from 4,350.6 s to the end — the cut of 4**; odometer 157,635–157,651 km (0x520). A 4½-minute cold standing idle, much queue, oil 90 °C at about 11:37, **six full-throttle pulls by the bus' count, the meter high** (b7 190 at 4,500 rpm, `HHH`); the A/C off throughout (cut by the ECU 78.9–83.9 s, the start); **the warm stop 2,590–4,570 s (about 12:00:37 to the end)**, the parking brake on, nothing touched; **injector 4's connector off 4,344–4,384 s** (about 12:29:49–12:30:29), the engine idling to the end. **`cylscan.py` names the stop by that cut** (`KNOWN_CUTS`: the strongest slot is 1 on this image, not 2); its other runs are unnamed. VCDS `vcds/vcds-fuel134-*`: **014 033 003** from 11:18:12 to 12:31:41 in one part, faults before none, after (12:31:53) **P1240 injector 4 open, P0300, P0304** — the cut's, not cleared; **032 055** at 12:32:45, after the cut, the engine idling (**−7.0 / +7.0 %**, 055 −1.17 g/s learnt). The whole capture is on the release `raw-captures` as `2026-12-15_fuel134_unfiltered_z1.txt.gz`. Read: `docs/engine-health/open.md` S1, S3; `docs/engine-health/plan.md` Part 2, *`fuel134`* | — |
| `80_fuel134b_z1.txt` | slcan+Z1, **filtered** | 60,689,278 | ✅ adapter | **`docs/engine-health/plan.md` `fuel134b`, the factor on cylinders 1, 3 and 4 at 134** (`fuel134b.bin`: the original, the mask 05 → 07, 134 at 800 and 1,000 rpm, the sum 530; SHA-256 `4946e33c…`), written 15/12 in the afternoon over `fuel134.bin` with `flash_m59.py write --recipe fuel134b --slow`, the checksum matched, the no-communication codes cleared and 098 run by the owner; 15/12 about 16:31–18:19 local (the capture's 0 s is about 16:30:43 on the laptop's clock, by VCDS), the MFD out, listen only; started part-warm (oil and coolant 42 °C) at 82.4 s, **the engine lamp off at 84.8 s** (the bulb check), **lit 2,763.2–2,767.5 s** (the bulb check at the owner's restart: the engine off 2,757.4–2,764.7 s, because 014 had not counted; the bus silent about 6 s, no clock lost) **and from 6,235.8 s to the end — the cut of 4**; odometer 157,652–157,668 km (0x520). An hour of mostly queues, oil 90 °C at 1,034 s (about 16:48), **six full-throttle pulls by the bus' count, the meter high** (b7 188 at 4,500 rpm, `HH`); the A/C off throughout (cut by the ECU at both starts); a stop with the parking brake on 3,572–3,896 s, the driver's door open twice in it; **the warm stop 4,666 s (about 17:48:30) to the end**, the parking brake on, nothing touched; **injector 4's connector off about 6,229.5–6,283.5 s** (about 18:14:12–18:15:06), the driver's door open 6,190–6,304 s for it, the engine idling to the end. **`cylscan.py` names the stop by that cut** (`KNOWN_CUTS`); `pairscan.py` cannot read it (no clean overrun before it: the last is at 3,516 s, the engine above 3,000 rpm since). VCDS `vcds/vcds-fuel134b-*`: **014 033 003** from 16:31:39 to the end in one part (capture = VCDS + 56.9 s; a 14 s gap at the restart), faults before none, after (18:17:30) **P1240 injector 4 open (sporadic), P0300, P0304** — the cut's; **032 055** at 18:18:23, after the cut, the engine idling (**−4.7 / +7.0 %**, 055 0.00 / −1.04 g/s). The whole capture is on the release `raw-captures` as `2026-12-15_fuel134b_unfiltered_z1.txt.gz`. Read: `docs/engine-health/open.md` S1, S3; `docs/engine-health/plan.md` Part 2, *The choice after `fuel134`* | — |
| `81_fuel134-adv8_z1.txt` | slcan+Z1, **filtered** | 33,700,706 | ✅ adapter | **`docs/engine-health/plan.md` `fuel134-adv8`, 138 with the spark 8 steps earlier** (`fuel134-adv8.bin`: `fuel134`'s factor — the mask 05 → 07, 1, 3 and 4 at 138 — with the idle's two spark tables 8 steps earlier, 57 cells; SHA-256 `a8dbe515…`), written 15/12 from 22:20:08 over `fuel134b.bin` with `flash_m59.py write --recipe fuel134-adv8 --slow --yes`, the checksum matched, the no-communication codes cleared and 098 run by the owner; 15/12 about 22:42:50–23:42:58 local (the capture's 0 s is about 22:42:37 on the laptop's clock, by VCDS; the owner's messages at the cut came about 10 s after the bus), the MFD out, listen only; **started cold** (coolant 37 °C) at about 102 s, **the engine lamp off at 104.7 s** (the bulb check) **and lit from 3,351.8 s to the end — the cut of 4**; odometer 157,669–157,702 km (0x520). A cold standing idle (105–272 s), queue and town, oil 90 °C at about 22:58, **sixteen full-throttle pulls by the bus' count, the meter low** (b7 160 at 4,500 rpm, `LLLLLLLL`); the A/C off throughout (cut by the ECU 101.6–106.7 s, the start); **the warm stop 1,770 s (about 23:12:07) to the end**, the parking brake on from 1,761 s, the driver's door open 2,675–2,732 s and 3,308–3,438 s (the cut); **injector 4's connector off about 3,346.5–3,393.5 s** (about 23:38:24–23:39:11), the engine idling to the end. **`cylscan.py` names the stop by that cut** (`KNOWN_CUTS`); `pairscan.py`'s wheel cannot read it (the phase disagrees across the stop), the pairs from the cut's names. VCDS `vcds/vcds-fuel134-adv8-*`: **014 033 003** from 22:43:38, its first part to 22:44:38 (the unit stopped answering at the start), **the second (`-2`) 22:45:02–23:40:59** (capture = VCDS + 144.5 s, by engine speed); faults before none, after (23:41:11) **P1240 injector 4 open (sporadic), P0300, P0304** — the cut's; **032 055** at 23:42:04, after the cut, the engine idling (**−4.7 / +3.9 %**, 055 −0.66 to −0.82 / −0.56 g/s). The tank at 5 l (the reserve lamp). The whole capture is on the release `raw-captures` as `2026-12-15_fuel134-adv8_unfiltered_z1.txt.gz`. Read: `docs/engine-health/open.md` S1, S3; `docs/engine-health/plan.md` Part 2, *`fuel134-adv8`* | — |
| `82_alt1_z1.txt` | slcan+Z1, **filtered** | 61,315,072 | ✅ adapter | **`alt1`, `fuel134-adv8.bin`'s second captured drive, nothing changed** (the altitude factor, 006.4, read directly through a drive; the fault memory — and 032 with it — cleared by the owner on arriving that morning, the car not driven since); 16/12 about 16:29:31–18:19:01 local (the capture's 0 s is about 16:29:31 on the laptop's clock, by VCDS), the MFD out, listen only; **the capture begins with the ignition already on** (the adapter's cable went in a moment late), the engine **started at about 112 s** (oil 37 °C, coolant 34.5 °C), **the engine lamp lit 0.2–114.9 s** (the bulb check) **and from 6,055.3 s to the end — the cut of 4**; odometer 157,738–157,759 km (0x520). A standing idle after the start (113–200 s), queues and town, oil 90 °C at 986 s (about 16:46), **fifteen full-throttle pulls by the bus' count, the meter high** (b7 182 at 4,500 rpm, `HH`; the pulls in the lower gears read the same, 183); the A/C off throughout (cut by the ECU 111.9–116.9 s, the start); **the warm stop 2,845–6,280 s (about 17:16:56–18:14:11, 57 minutes)**, the parking brake on from 2,846.5 s, the owner on a call in the car, the driver's door open 3,409–3,483 s and 6,014–6,130 s (the cut); **injector 4's connector off about 6,049.5–6,098 s** (about 18:10:20–18:11:09, minute 53 of the stop), then three minutes more of idle, off at 6,280 s and 4.8 minutes of the drive home; the capture stopped before the garage. **`cylscan.py` names the stop by that cut** (`KNOWN_CUTS`; the dead slot 31.5 rpm clear). VCDS `vcds/vcds-alt1-*`: **032 055 006** before the start, the engine off (16:30:08; **032 0.0 / 0.0, 006.4 −34.4 %**, faults none); **014 006 003** 16:32:47–18:17:01 in one part (capture = VCDS + 196.7 s, by engine speed; the first attempt lost to the crank); faults after (18:17:14) **P1240 injector 4 open (sporadic), P0300, P0304** — the cut's, **no P0302**; **032 055 006** at 18:18:10, driving (**−7.0 / +8.6 %**, 055 −0.76 / −1.32 g/s, 006.4 −22.7 %); **006** at 18:23:26, at home, the engine off, after the owner's clear (006.4 −23.4 %: the clear does not reset the factor; after the capture's end). The tank at 51 l. The whole capture is on the release `raw-captures` as `2026-12-16_alt1_unfiltered_z1.txt.gz`. Read: `docs/engine-health/open.md` S1 (*`alt1` read*), S3, H23 | — |
| `83_alt2_z1.txt` | slcan+Z1, **filtered** | 13,225,446 | ✅ adapter | **`alt2`, `fuel134-adv8.bin`'s third captured drive, nothing changed** (the fault memory — and 032 with it — cleared by the owner after `alt1`; the drive out, held out of the throttle model's fit and read against its recipe before the write); 16/12 about 21:04:34–21:28:12 local (the capture's 0 s by VCDS's second part, capture = VCDS + 119.6 s, by engine speed), the MFD out, listen only; the engine **started at about 78 s**, **the engine lamp lit 0–80.6 s** (the bulb check) and not again; odometer 157,759–157,782 km (0x520). About 22 minutes of town and road, **no warm stop and no cut** (*the owner*: no time); the one standing idle of 30 s or more is 80–111 s, after the start; **seven full-throttle pulls by the bus' count, the meter high** (b7 186 at 4,500 rpm, `HHHHH`); the A/C off throughout (cut by the ECU 77.5–82.5 s, the start); the capture ends at a standstill, the engine idling. No run is named (no cut, no overrun before a standing idle). VCDS `vcds/vcds-alt2-*`: **032 055 006** before the start, the engine off (21:03; **032 0.0 / 0.0, 006.4 −23.4 %**, faults none); **014 033 003** from 21:05:16 to the start (the engine off) and **the second part (`-2`) 21:06:33–21:26:20**; faults after (21:26:30) none; **032 055 006** at 21:27 at the end (**−4.7 / +7.0 %**, 055 −0.76 / −1.26 g/s, 006.4 −26.6 %), faults none. The whole capture is on the release `raw-captures` as `2026-12-16_alt2_unfiltered_z1.txt.gz`. Read: `docs/engine-health/open.md` S1 (*`alt2` and `alt3` read*), S3, H23 | — |
| `84_alt3_z1.txt` | slcan+Z1, **filtered** | 17,441,502 | ✅ adapter | **`alt3`, the way back the same night, nothing changed** (`fuel134-adv8.bin`'s fourth captured drive, 032 not cleared after `alt2`); 16/12 about 23:04:24–23:35:32 local (capture = VCDS + 42.7 s, by engine speed), the MFD out, listen only; the capture from before the ignition, the engine **started at about 72.7 s** on a part-warm engine, **the engine lamp lit 0–75.1 s** (the bulb check) and not again; odometer 157,782–157,802 km (0x520). **A standing idle of 75–651 s** (about 9½ minutes, the parking brake on to 645.8 s; the owner waiting for the audit; oil to 69 °C, coolant 92 °C at 23:14:41 — under `cylscan.py`'s 85 °C, so not a warm stop; unnamed with `--all`: the strongest slot only 0.8 rpm clear, and no overrun before it for the wheel), then town and road; **seven full-throttle pulls by the bus' count, the meter high** (b7 186, `bHHHH`); the A/C off throughout (cut by the ECU 72.0–77.1 s, the start); **the capture closed at about 1,868 s while driving** (1,787 rpm), the engine off not recorded. VCDS `vcds/vcds-alt3-*`: **032 055 006** before the start, the engine off (23:03; **−7.0 / +7.0 %, 006.4 −26.6 %**, faults none); **014 033 003** 23:05:06–23:33:52 in one part; faults after (23:33:58) none; **032 055 006** at 23:34:51 while driving (**−7.8 / +7.0 %**, 055 −0.76 / −1.49 g/s, 006.4 −18.8 %), faults none. The whole capture is on the release `raw-captures` as `2026-12-16_alt3_unfiltered_z1.txt.gz`. Read: `docs/engine-health/open.md` S1 (*`alt2` and `alt3` read*), S3, H23 | — |
| `85_image_z1.txt` | slcan+Z1, **filtered** | 62,225,592 | ✅ adapter | **`image`, the first captured drive on `fuel134-adv8-swing6-throttle.bin`** (the lambda gains at 6 / 20 and the throttle model fitted to the body, written 16/12 before midnight over `fuel134-adv8.bin`; by `plan.md`'s protocol); 17/12 about 00:06:13–01:57:40 local (capture = VCDS + 143.4 s on the first 014 log and + 1,825.1 s on its second part, by engine speed, `cylscan.align`; *as first written*: 139.5 s, four seconds short — the audit's A011.4), the MFD out, listen only; the capture from before the ignition, the engine **started at about 164 s** and **again at about 1,790–1,798 s** (the owner's restart, about 00:36, because 014 counted nothing; the VCDS log's second part from 00:36:34); **the engine lamp lit 0–166 s and 1,789.6–1,797.6 s** (the two bulb checks) **and from 3,884.9 s to the end** — from the cut of injector 4 on, the only fault stored 17648/P1240 (injector 4, open circuit, sporadic); odometer 157,804–157,844 km (0x520). **Twenty-four full-throttle pulls by the bus' count, the meter high on every one** (b7 192); **the warm stop of 2,052–4,843 s** (the parking brake; 25 minutes from about 00:40:25, then **033 alone** 01:05:55–01:09:34, then **injector 4 unplugged about 3,879.5–3,923 s**, `cylscan.KNOWN_CUTS`: the names of every cylinder on this capture are the cut's); **a last stop from about 5,276 s that is not in the everyday state** (blower 3 and the rear window's heater from its start, every load on about 6,028–6,311 s with the A/C 5,999–6,301 s, the everyday state from about 6,311 s; no cut names it; `changecheck.py add --until 5270`); the capture closed at about 6,684 s at a standing idle, the engine off not recorded. **Misfire detection counted nothing until the crank wheel was learnt again** (204.1 `00000000` at 01:18:39; the first band's digit, the fifth from the right, first at 441.8 s of the log on the way home, about 4,989 s — *as first written*: "its first bit at 01:29:03, about 5,013 s", a low digit; 014's first rise at about 01:38:24): 014's rate of this capture is left out of `captures.csv` (`changecheck.WHEEL_UNLEARNT`; `ecu/README.md`, *Misfire detection*). VCDS `vcds/vcds-image-*`: **032 055 006** before the start (0 / 0 after the write, 006.4 −10.2 %); **014 033 003** 00:08:33–00:36:09 and, part 2, from 00:36:34 through the pulls and the stop's 25 minutes; **033** alone at the stop; **032 055** at 01:13:30 (**−4.7 / +3.9 %**, 055 −1.14 g/s) with 006.4 −1.6 %; **202 203 204** at 01:18:39; **014 203 204** and **004 014 204** on the way home and at the last stop; **032 055** at 01:56:43 (**−5.5 / +3.9 %**, 055 −0.88 g/s); the fault memory after each. The whole capture is on the release `raw-captures` as `2026-12-17_image_unfiltered_z1.txt.gz`. Read: `docs/engine-health/open.md` S1 (*`image` read*), S3, H23; `ecu/README.md`, *Misfire detection*, *Full throttle on the fitted model* | — |
| `idle.txt` | slcan | 1,136 | none | short idle, colder engine | 68.25 °C |
| `vcds/vcds-01-002-003.csv` | VCDS log | 1,019 | own clock | the diagnostic side of holds 1–6 | — |
| `vcds/vcds-ride-002-003.csv` | VCDS log | 902 | own clock | the diagnostic side of the drive | — |
| `vcds/vcds-coldstart-014-055.csv` | VCDS log | 497 | own clock | the diagnostic side of the cold start | — |
| `vcds/vcds-coldstart-aborted-014-055.csv` | VCDS log | 7 | own clock | the same, aborted during cranking | — |
| `vcds/vcds-postfix-drive-003-014.csv` | VCDS log | 5,714 | own clock | groups 003 and 014 across the whole of `19`, from about 15 s before the start | — |
| `vcds/vcds-mafswap-002-032.csv` | VCDS log | 1,353 | own clock | the first half of `24`: 002 with 032, the adaptation learning from zero | — |
| `vcds/vcds-mafswap-002-014.csv` | VCDS log | 1,717 | own clock | the second half of `24`: 002 with 014 | — |
| `vcds/vcds-knock-022-023.csv` | VCDS log | 952 | own clock | groups 022 and 023, knock retard per cylinder, over a drive on the evening of 24/9/2026. **No bus capture beside it** | — |
| `vcds/vcds-knock-aborted-022-023.csv` | VCDS log | 55 | own clock | the same, VCDS dropped at the start; engine stopped throughout | — |
| `vcds/vcds-knock-020-026-003.csv` | VCDS log | 745 | own clock | groups 020, 026 and 003: knock retard and knock sensor voltage per cylinder, with engine speed and throttle, over a drive on 25/9/2026 with idle, tip-ins, overrun and full-throttle pulls. **No bus capture beside it** | — |
| `vcds/vcds-neutral-026-003.csv` | VCDS log | 335 | own clock | groups 026 and 003 standing in neutral: idle, holds at 1600–3200 rpm up and back down, three throttle snaps, idle. Oil 79 → 95 °C, coolant 89 → 97 °C, read off the display. **No bus capture beside it** | — |
| `vcds/vcds-neutral-026-003-clamp.csv` | VCDS log | 303 | own clock | the same neutral test repeated after the loose exhaust clamp was tightened and the rattle had stopped: idle, holds at 1760–3400 rpm up and back down, idle. Oil 91 → 99 °C, coolant 97 → 100 °C, read off the display. **No bus capture beside it** | — |
| `vcds/vcds-sessionA-003-014-055.csv` | VCDS log | 2,094 | own clock | groups 003, 014 and 055 across the whole of `25` and `26`, from before the start to engine off, after the valve cover and throttle job. Fresh adaptations | — |
| `vcds/vcds-sessionA2-aborted-003-014-055.csv` | VCDS log | 23 | own clock | the start of `27`: logging stopped as the engine was cranked | — |
| `vcds/vcds-sessionA2-003-014-055.csv` | VCDS log | 1,547 | own clock | groups 003, 014 and 055 across `27` and `28` from about 50 s after the start to the end of A3 | — |
| `vcds/vcds-sessionA2-004.csv` | VCDS log | 234 | own clock | group 004 for a minute after A3: intake air 37.5–39 °C | — |
| `vcds/vcds-sessionA2-hot-003-014-055.csv` | VCDS log | 1,107 | own clock | groups 003, 014 and 055 from after A3 to engine off: the hard drive, the hot stop, the MAF wiggle | — |
| `vcds/vcds-sessionB-prestart-014-055-033.csv` | VCDS log | 97 | own clock | ignition on before `29`'s start, engine not running | — |
| `vcds/vcds-sessionB-014-055-033.csv` | VCDS log | 1,433 | own clock | groups 014, 055 and 033 across `29` from about the start to engine off | — |
| `vcds/vcds-step2b-014-055-033.csv` | VCDS log | 1,700 | own clock | groups 014, 055 and 033 across `30` from the start through A1, A2 and the first part of A3 | — |
| `vcds/vcds-step2b-a3-014-055-003.csv` | VCDS log | 158 | own clock | groups 014, 055 and 003, the rest of the A3 stop in `30`: 003 at a warm idle, which 2b had left out | — |
| `vcds/vcds-step2c-020-026-003.csv` | VCDS log | 807 | own clock | groups 020, 026 and 003 across `30` from the end of A3: the neutral holds, the tip-ins and the pulls | — |
| `vcds/vcds-step2c-home-014-055-003.csv` | VCDS log | 800 | own clock | groups 014, 055 and 003 across `30` on the drive home and its hot stops, to engine off | — |
| `vcds/vcds-step4-014-003-020.csv` | VCDS log | 1,841 | own clock | groups 014, 003 and 020 across `31` from the start to the middle of the hot stop | — |
| `vcds/vcds-step5-014-055-003.csv` | VCDS log | 926 | own clock | groups 014, 055 and 003 across `31` from the hot stop through the injector cuts and the drive home, to engine off | — |
| `vcds/vcds-step3-2-gauge-cold-001-003.csv` | VCDS log | 753 | own clock | groups 001 and 003 across `33`, the cold start with the gauge | — |
| `vcds/vcds-step3-2-gauge-2500-001-003.csv` | VCDS log | 524 | own clock | groups 001 and 003 across `34`, the snaps and the hold | — |
| `vcds/vcds-item5-drive-014-001-003-1.csv` | VCDS log | 1,077 | own clock | groups 014, 001 and 003 over the first part of `35`, from 07:12:57 to the fuel stop | — |
| `vcds/vcds-item5-drive-014-001-003-2.csv` | VCDS log | 3,373 | own clock | the same groups from 07:35:44, the new session at the pump, to the destination: the rest of `35` and all of `36` | — |
| `vcds/vcds-item5-drive3-014-001-003.csv` | VCDS log | 2,447 | own clock | groups 014, 001 and 003 across `37`, from 10:03:38 to the warm idle at home | — |
| `vcds/vcds-drive-home-014-001-003-1.csv` | VCDS log | 143 | own clock | groups 014, 001 and 003 over the first two minutes of `39`, from 19:50:08 to the drop at the start | — |
| `vcds/vcds-drive-home-014-001-003-2.csv` | VCDS log | 1,957 | own clock | the same groups from 19:52:52, after the reconnect, to the warm idle at home: the rest of `39` | — |
| `vcds/vcds-s18-home-014-001-003.csv` | VCDS log | 1,359 | own clock | groups 014, 001 and 003 on the warm drive home of 18/10 (`refuted.md` D10), from 12:40:19 after the fault memory was cleared; no CAN capture, the MFD was in. The group order changes during the log, so read each block by its content rather than by the header | — |
| `vcds/vcds-item5-gauge-001-003-1.csv` | VCDS log | 38 | own clock | groups 001 and 003, the first 18 s of `38`'s idle, before VCDS hung | — |
| `vcds/vcds-item5-gauge-001-003-2.csv` | VCDS log | 450 | own clock | the same groups from the restart through the hold to engine off | — |
| `vcds/vcds-step3-1-drive-014-001-020.csv` | VCDS log | 2,231 | own clock | groups 014, 001 and 020 across `32` from the cold start through the exhaust test, the cold clutch, the drive and the warm clutch | — |
| `vcds/vcds-step3-1-warm-001.csv` | VCDS log | 744 | own clock | group 001 alone, the 3 min of warm idle in `32` | — |
| `vcds/vcds-step3-1-idle128-014-056-055.csv` | VCDS log | 142 | own clock | groups 014, 056 and 055, 2 min at idle adaptation 128 (780 rpm specified) in `32` | — |
| `vcds/vcds-step3-1-idle130-014-056-055.csv` | VCDS log | 139 | own clock | the same at 130 (800 rpm) | — |
| `vcds/vcds-step3-1-idle132-014-056-055.csv` | VCDS log | 183 | own clock | the same at 132 (820 rpm) | — |
| `vcds/vcds-step3-1-idle133-014-056-055.csv` | VCDS log | 142 | own clock | the same at 133 (830 rpm); 134 was meant and 133 entered | — |
| `vcds/vcds-step3-1-idle133b-014-056-055.csv` | VCDS log | 132 | own clock | the same, still at 133: 136 was saved and the ECU kept 133 | — |
| `vcds/vcds-step3-1-back128-014-056.csv` | VCDS log | 216 | own clock | groups 014 and 056, 2 min after the adaptation was put back to 128, on a restart warm; **not in `32`**, nothing was captured | — |
| `vcds/vcds-postrepair-checkstart-003-014-055.csv` | VCDS log | 29,458 | own clock | groups 003, 014 and 055 on 2/10/2026, the first runs after the valve cover and throttle job: the first 8 s are the start of a run of about a minute during which VCDS dropped out, then a restart of the **part-warm** engine and about 4½ minutes standing, two throttle blips at ~200 s. Fresh adaptations (battery off, 055's learned value 0). **No bus capture beside it**; coolant temperature not recorded | — |

## The three `_z1` logs

Recorded in one session, engine warm, vehicle stationary, display
unplugged from the bus, adapter in listen-only mode. Conditions are recorded
here because they are not recoverable from the files and they change what the
numbers mean.

### `08_ign_only_z1.txt` — 20 s, ignition on, engine not running

The fuel counter is frozen and 0x480 is emitted irregularly, with every gap on
a **10 ms grid** — as are the modal gaps of the engine ECU's other frames
(0x0C2, 0x280, 0x288, 0x488, all exactly 10 ms). That is what retired 49.5 ms
as a candidate period: it is not a whole number of scheduler ticks.

This log also pinned the adapter's timestamp wrap. The counter reaches 60000
and the next frame reads 0, which is `canlog.TIMESTAMP_WRAP_MS = 60001`.

### `09_idle_60s_z1.txt` — 60 s, warm idle ← the reference recording

**796 rpm median, coolant 96.75 → 100.50 °C, air conditioning off.**

```
19,561 ul over 60.027 s  =  325.9 ul/s  =  1.17 l/h
```

The counter actually advanced 19,573 µl. The tools report 19,561 and **2
restarts** on a recording where the engine never stopped, because the counter
wrapped straight onto zero — `32756 → 0 → 0 → 24` — and `counter == 0` is the
ignition-restart test. One 12 µl step is discarded. It is understood, it is
deliberate, and the reasoning is under trap 2 in `docs/firmware/can-decoding.md`.

Measured, not derived: the counter is absolute and the clock is the adapter's.
This is the number that settled open question 9 — against USBtinViewer's
implied 157 µl/s (0.57 l/h), and roughly agreeing with the 310 µl/s that the
assumed period gave. The 796 rpm corroborates the air conditioning being off
on its own, since the compressor raises the idle to 850–900, and it lands on
the same 797 rpm the older warm-idle figure was taken at.

### `10_rev2600_z1.txt` — 20 s, engine held at 2586 rpm

**Air conditioning on.** This is the one difference from `09`, and it was
reported by the driver rather than being visible in the file.

Recorded to test whether 0x480 is broadcast once per injection, which the idle
log had made look likely — 26.4 frames/s against 26.6 injections/s is a ratio
of 0.994. **It is not.** Engine speed rose 3.25×, and the frame rate *fell*:

| | `09` idle | `10` revs |
|---|---|---|
| rpm | 797 | 2586 |
| 0x480 frames/s | 26.4 | 18.0 |
| mean gap | 37.9 ms | 55.5 ms |
| injections/s | 26.6 | 86.2 |
| ratio frames/injections | 0.994 | **0.209** |
| fuel | 326 µl/s | 888 µl/s |

Dropped frames cannot explain it: total throughput was *higher* in `10`
(727/s against 683/s), so the adapter was losing less, not more. Nor can the
air conditioning, which raises load and fuel flow and would push the rate up.

**Using this log to compare fuel flow against `09` or against `05_rev3000` is
wrong** — different load, different engine speed, and one has the compressor
running. It answers a question about broadcast rate, and that is all.

## The six VCDS holds — `11` to `16`, and `vcds/vcds-01-002-003.csv`

Recorded in one session, stationary, in neutral, engine warm, with
**VCDS logging measuring groups 002 and 003 continuously** while each CAN
capture was taken, matched on engine speed as `docs/engine-health/vcds.md`
describes.

| Hold | rpm (CAN) | sd | 0x280 b7 | 0x288 b5 | 0x288 b6 |
|---|---|---|---|---|---|
| `11` idle, A/C off | 798 | 6 | 24.96 | 78.0 | 40.97 |
| `12` idle, A/C on | 796 | 6 | **41.84** | 78.0 | **55.65** |
| `13` | 1536 | 20 | 18.81 | 139.5 | 30.81 |
| `14` | 1838 | 24 | 20.66 | 152.0 | 30.67 |
| `15` | 2372 | 10 | 26.32 | 152.0 | 32.30 |
| `16` | 2926 | 11 | 27.23 | 152.0 | 33.00 |

**`11` and `12` are the pair the session was built around** and they are worth
more than the other four: the same engine speed at two different loads is the
only way to separate a byte that follows load from one that follows speed. The
A/C compressor changes 0x280 b7 by two thirds and 0x288 b6 by a third while
0x288 b5 does not move by a single bit.

**`13` to `16` became the drag-torque calibration**, which was not what the
session was for. All four are stationary in neutral, so the crank drives
nothing and 0x280 b7 *is* the drag there; least squares through them gives
`drag_b7 = 9.11 + 0.006514 × rpm` and replaced a line fitted on two cold-oil
fixtures. Oil was 101, 103, 104 and 106 °C, throttle 48, 51, 56 and 61.
**`11` is deliberately not on that line** — 798 rpm at b7 = 24.96 sits above
it, because idle is a regulated state with the throttle at its rest position
38. See `docs/firmware/can-decoding.md` question 7 (closed) and the comment in `config.h`.

### Matching the two recordings

**On engine speed, never on time.** The two tools have unrelated clocks and
VCDS samples about 1.7 times a second against seven hundred frames a second on
the bus. Engine speed is in both, so each diagnostic reading finds its own
stretch of capture.

The two idle holds share an engine speed and cannot be told apart that way. Use
**engine load**: at idle the VCDS log is cleanly bimodal, 26–28 % with the
compressor off and 34–42 % with it on, with almost nothing between. Do **not**
split them by time — the log also covers the idling *between* holds, when the
compressor was off, so the two sets interleave.

### The CSV

VCDS's own export, **cp1250**, comma separated, with a metadata preamble; the
data starts at row 7. Group A is 002 and group B is 003, **each with its own
time column**, because the two groups are polled at different instants.

```
A (002): time, rpm, engine load %, injection time ms, mass air flow g/s
B (003): time, rpm, mass air flow g/s, throttle angle deg, ignition advance degBTDC
```

The advance column is labelled `°BTDC` in the CSV and `°ATDC` on screen. The
CSV is taken as authoritative here; nothing depends on the sign.

### What the pairing produced

- **0x288 b6 is injection time.** `b6 = 12.51 x inj_ms - 0.63`, r = 0.9954
  across all six holds, intercept effectively zero, so roughly **0.08 ms per
  bit**. Residuals stay inside ±2 counts.
- **0x288 b5 tracks ignition advance and then stops.** Below about 16° it fits
  `b5 = 4.22 x advance + 82`, and from hold `14` upwards it sits on exactly
  152 while the advance keeps climbing 18.1 → 22.5 → 23.3°. Only two distinct
  advance levels exist below the ceiling, so this is suggestive rather than
  settled.
- **0x280 b7 is not the ECU's engine load.** Holds `14`, `15` and `16` have
  load constant at 17.0–17.3 % while b7 rises 20.7 → 26.3 → 27.2. It grows
  with engine speed at constant load, which is what a torque does and a load
  percentage does not.
- **No measuring group on this ECU reports torque in Nm** — 001, 002, 003 and
  020 were all examined. Question 8 cannot be closed by diagnostics here, and
  is now parked under *Never resolved but not required* in
  `docs/firmware/can-decoding.md`. Do not plan this session again.

⚠ **The A/C compressor cycles**, and hold `12` shows it: b7 spans 39–47 and b6
spans 53–59 across the 25 s. It never falls back to hold `11`'s 25 and 41, so
the compressor was engaged throughout and the hold is usable — but its means
are an average over a varying load, not a single operating point. The driver
also reported the radiator fan starting and stopping during this hold, which is
an alternator load and part of the same spread.

## `17_drive_property_z1.txt` — the wide one

Six minutes on private land, with diagnostic logging throughout
(`vcds/vcds-ride-002-003.csv`). First gear only — the land is too short for
second — so it is repeated hard pull-aways alternating with **coasting in gear
off the throttle**, which is where the low-load half of the range comes from.

| | range |
|---|---|
| engine speed | 537 – 4986 rpm |
| 0x280 b7 | 7 – 185 |
| road speed | up to 43.5 km/h |
| VCDS engine load | 8.6 – 88.1 % |
| VCDS ignition advance | −12.0 – +22.5 °BTDC |

Against the stationary holds, where load only moved between 17 and 36 %, this
is the whole operating envelope. **It is the wide dataset; the holds are the
accurate one.** Use it for anything about ranges, bounds and whether a byte
ever moves; use the holds for anything that needs a number.

**What it settled:** 0x288 b5 is not ignition advance. Above 1900 rpm the
advance ranges over 19.5° while b5 is 152 in all 2,161 samples — a comparison
of two ranges over the same six minutes, needing no clock alignment. See
question 3 in `docs/firmware/can-decoding.md`, answered 10/11/2026: b5
is the idle speed target.

**Why its pairing is weak.** The two clocks align by cross-correlating engine
speed at a lag of 44.0 s with r = 0.9896, but that is a single offset across
six minutes and VCDS samples only 1.7 times a second. Injection time swings
1.6 → 11.9 ms while driving, so a small timing error is a large value error.
Restricting to locally steady engine speed leaves 27 samples of 902, nearly all
idle: a short piece of land has no steady state above idle. Regressions off
this file are therefore not comparable with the holds' and should not be
quoted against them.

**The oil barely moved**, 104 → 107 °C over the whole drive, with coolant
already at 100 °C — the holds' own range, so nothing here asks for a refit
(`docs/firmware/can-decoding.md` question 7, closed).

What this log did settle is what the warm refit was worth. Replayed through
each version, counting samples that display zero torque:

| | zero | peak |
|---|---|---|
| old cold-oil drag line, 0.75 Nm/bit | 51.2 % | 105.8 Nm, 55.0 kW |
| warm drag line, 0.74 Nm/bit | 22.0 % | 107.0 Nm, 55.4 kW |
| warm line plus a gate on standing **and** released | 28.4 % | 107.0 Nm, 55.4 kW |
| warm line **plus the driving gate** (shipped) | 58.0 % | 107.0 Nm, 55.4 kW |

Peak does not move at all across the last three, because at high load the drag
is a small term and the gate only ever answers at low load — the whole
difference is at part throttle.

**The last two rows are the AND and the OR**, and the 30 points between them
are the measure of how much of this particular log is coasting: first-gear
pottering on a short piece of land, where the pedal spends 18,060 of the
34,495 0x280 frames at rest. On a road it is a much smaller share.
`docs/firmware/frames.md` has the rule, what each half of it buys and what it costs.

⚠ **This log is also where b7 = 133 at throttle 38 comes from, and that figure
was once read as proof that the throttle cannot gate on its own.** It cannot
carry that: the frame is at 4522 rpm, mid-gearchange, and 0x1A0 was not even
reporting a valid speed in it. Bucketed by engine speed, mean b7 at throttle 38
is 14–17 everywhere above 1000 rpm — *below* the drag line — and only the idle
bucket sits above it, at 27.6. A maximum over a log is not a state the car sits
in.

---

## Two and a half formats

**slcan** — the raw stream from the USBtin, no timestamps:

```
t1a0800400100fefe001d
^ ^  ^^
| |  +- payload, two hex chars per byte
| +---- DLC, one hex char
+------ 11-bit ID, three hex chars
```

**slcan + Z1** — the same, with four hex digits of adapter timestamp appended:

```
t1A0800400100FEFE0012B8C8
                     ^^^^ milliseconds, stamped in the adapter
```

The counter runs 0..60000 and then restarts, so it must be unwrapped before
any subtraction — `canlog.unwrap_timestamps()`.

**viewer** — export from USBtinViewer, five tab-separated columns:

```
2078 <TAB> jar:file:/...receive.png <TAB> 320h <TAB> 8 <TAB> 05 00 86 00 00 00 00 00
ts (ms)    row icon                   ID+h    DLC    space-separated bytes
```

Rows with the `info.png` icon are viewer messages ("Connected to USBtin",
"Disconnected") — their ID and DLC columns are empty and the parser skips them.

`tools/canlog.py` tells the formats apart by the tab character; slcan never
contains one.

---

## ⚠ `02_idle_60s.txt` contains the recording twice

Both halves of the file are **identical line for line** — 44,941 + 44,941
lines. This is not a theory, it is pinned down by `test_02_is_doubled`.

**Consequence:** without the correction the idle flow comes out doubled
(620 instead of 310 µl/s) and the whole fuel calculation would be off by 100 %.

**How it is handled:** the file stays in the repo exactly as it came out of the
USBtin — the original measurement is never rewritten. The correction happens at
read time:

```python
frames = canlog.parse_file(path, fix_doubled=True)
```

```
python tools/canlog.py --fix-doubled test/fixtures/02_idle_60s.txt
```

`tools/replay.py` has it on by default.

After the correction the numbers are 18,652 µl over an assumed 60.1 s =
**310.1 µl/s**. The 18,652 µl is measured and stands. The 60.1 s does not: it
comes from multiplying the 0x480 frame count by an assumed 49.5 ms, and this
file has no timestamps to check it against.

> **This paragraph used to end "which is exactly the figure in the
> specification — that is also the strongest indirect evidence that the period
> of frame 0x480 really is 49.5 ms." Both halves of that are now withdrawn.**
> `09_idle_60s_z1.txt` measures the same operating point with a real clock and
> gets 326.1 µl/s, 5 % higher; on that clock this recording lasted 57.2 s
> rather than 60.1. And the period it was evidence for does not exist — see
> `10_rev2600_z1.txt` above and open question 1.

No other fixture is doubled (`test_no_other_fixture_is_doubled`).

---

## ⚠ The tank has been recorded moving at both ends, and never in the middle

**Until `19` and `24`, every log that contains a moving car had 0–10 L in the
tank**, and the only one with a real level, `18_coldstart_z1` at 50 L, never
moved. `19` and `24` are a brimmed tank on the move: the raw level sits at
49–51 L for almost all of both, with slosh dips to 29–34 L while driving. So
the float has now been recorded in motion at the **bottom** of its travel and
at the **top stop**, on a sender that is known to be nonlinear — 6 L into a
nearly empty tank settled at 5 L — and still never in the middle.

The top stop is the least informative place to have it: rises are clipped
there, so a false refuelling is at its least likely (`docs/firmware/refuel-reset.md`).

That is not a curiosity. `docs/firmware/refuel-reset.md` sets its thresholds from the
spread the level shows at rest and while driving, and those spreads are
measurements about one corner of the state space. `docs/firmware/refuted.md` C10 is what it
cost: a 250 km trip cleared by a false refuelling that no fixture could have
predicted and none can reproduce.

**A capture on an ordinary drive with a half-full tank would close it**, and
nothing else will. The brimmed tank of `19` was the opposite corner, chosen
deliberately; the middle is still owed, and any ordinary capture a few hundred
kilometres into a tankful supplies it.

## `18_coldstart_z1.txt` — the first cold one

**The recording starts before the engine does.** Six minutes with the ignition
already on: 41.4 s of nothing, the start, and then five and a quarter minutes
of undisturbed idle. The converter was not on the bus — the MFD15 was unplugged
so the USBtin could take its place, and the converter is powered from the
display — so **there are no 0x600–0x603 frames in it and that is correct.**

| | |
|---|---|
| oil (0x420 b3) | **21 → 27 °C** |
| coolant (0x288 b1) | 16.50 → 63.75 °C |
| engine speed at idle | 930 rpm, stepping down to 803 |
| fuel counter over the log | 162,510 µl |

**It is the only recording of the engine below 85 °C of oil before the
repair** — `19` and `24` start cold too, after it — and it cannot be made again — it was taken the week the injectors, plugs and leads were
replaced, precisely because a bad cold start stops existing afterwards. What it
was for and what came out of it is `docs/engine-health/open.md`, S1, S3 and S7;
the full account is in `git show 7c69883:docs/engine-health.md`.

**It is also the first fixture that exercises trap 2 for real.** Every other log
starts with the engine already running. This one has **41 seconds of ignition
on and engine stopped**, during which `compute_on_fuel()` takes the restart
branch — `counter == 0 || rpm == 0` — on all 852 fuel frames, and then not once
in the five minutes afterwards. The fuel total still agrees with the Python
reference exactly, which is the thing that path exists to guarantee.

**Two things in it are not in any other log.**

- **`0x200`, three frames of three bytes**, `01 c0 80` each time, at 53.077,
  53.133 and 90.031 s — two events, since the first two are 56 ms apart. It is
  not one of the fourteen identifiers this bus was thought to carry, and
  nothing in the firmware accepts it. **Each is followed within 90 ms by the
  only two frames in the whole corpus where `0x5D0` byte 0 is not zero**, and
  there is a third unexplained event at 97.107 s in `0x0C2`. All of it is in
  `docs/firmware/can-decoding.md`; none of it is being worked on.
- **A diagnostic session that fell over.** `vcds/vcds-coldstart-aborted-014-055.csv`
  is 4.2 s long and ends during cranking, with VCDS reporting that the ECU had
  disconnected. `vcds/vcds-coldstart-014-055.csv` is the restart, and it begins
  **129.3 s into this log** — so the start itself has no diagnostic data beside
  it. The offset was found by fitting engine speed between the two recordings,
  to 19.1 rpm rms against the VCDS log's own 10 rpm quantisation.

## `19` to `24` — the post-repair drive and the MAF swap, one day

**The session `docs/firmware/install.md` and the engine-health work were building
towards**, taken with new plugs, leads, injectors and fuel filter fitted, and
then the same afternoon with a new MAF. The findings live in the permanent
documents: the torque scale in `docs/firmware/can-decoding.md` question 8, 0x200 in
*IDs present on the bus*, the engine in `docs/engine-health/open.md` and
`docs/engine-health/refuted.md`.

**`19`, `24` and `25`–`31` are filtered** to the six identifiers the firmware accepts —
0x1A0, 0x280, 0x288, 0x320, 0x420, 0x480 — to keep an hour of driving to a size
a repository can hold. **From 10/11/2026 the filter keeps 0x520 too**, once a
second, for the odometer (`docs/firmware/can-decoding.md`, *The bus byte by
byte*); fixtures cut before then carry the six alone. The unfiltered captures behind `19`, `24` and
`27`–`38` (`19`'s is 65 MB) are kept outside the repository, gzipped on
the GitHub release `raw-captures`; the one behind `25` and `26` was not
on the laptop when the release was made. **They say nothing about what else is on the bus**, and
the identifier tests in `tools/test_canlog.py` skip them on purpose.

| | `19` | `24` |
|---|---|---|
| soak | about 19 h, mirror console 10.0 °C | some hours, standing during the MAF swap: 27 °C coolant, 19.5 °C oil at the start |
| start | one crank, 0.83 s to 450 rpm, fell back to 331, caught | 0.86 s, **no fall** (`StartDip` 0) |
| driving | 56 min running, 32.16 km, 3.375 l commanded | about 30 min |
| pulls | held full throttle in **4th** from ~2000 to 5400–5760 rpm, several times; peak 6001 | some, on a country road |
| overrun cuts (`coastscan.py`) | 72 | 33 |
| VCDS beside it | `vcds-postfix-drive-003-014.csv` | `vcds-mafswap-002-032.csv`, then `-002-014.csv` |

**The capture in `19` began with the ignition already on**, so it has none of
the 0x1A0 init ramp (`0x43`) that `01` and `06` start with, and reads `0x40`
from its first frame.

**`20` is the whole bus** for the last four minutes of the session: a hot idle,
VCDS disconnected from the ECU and reconnected on purpose — which is where the
two 0x200 frames are — and the switch-off. The switch-off ends in a burst of
corrupted identifiers (0x000, 0x058, 0x078 and a 29-bit 0x143B7BA, all
`00 50 c0 90`) inside the last 8 ms, as the bus collapses under the adapter.
**Those are not frames anybody sent**, and `test_the_switch_off_burst_is_the_bus_dying`
pins exactly that shape so the exclusion cannot swallow a real one.

**`21`–`23` are three cool-down points**, each a few seconds of whole bus with
the ignition on and the engine off, taken while the oil filter was read with an
IR thermometer in the rain. Oil raw 125, 123–124 and 121–122. The readings and
what they say about the oil scale are `docs/firmware/can-decoding.md` question 10.

## `25` and `26` — session A, one session in two files

**The session after the valve cover and throttle job**, 3/10/2026: the
test `docs/engine-health/plan.md` set, with the findings in
`docs/engine-health/open.md` S3 and S10. **It is two files because the
capture was restarted once**, about 17 minutes in, during the in-band
stop. The adapter's clock restarts with each capture, so the gap between
them — about a second — is not in the data and the two do not
concatenate; anything run across both treats the second as following
the first.

**`25` starts before the ignition**, so it holds the 0x1A0 ramp (`0x43`)
and the cold soak (coolant raw 88, oil raw 81 — `docs/firmware/can-decoding.md`
question 10). **`26` ends with the engine stopped and the ignition still
on**, the only fixture that does: 0x480 drops to zero in the frame where
engine speed does, and 0x1A0 shows `0x43` for 1.5 s from the same frame
(`docs/firmware/can-decoding.md`, trap 2 and the 0x1A0 gate). It is also
where the Python reference was found to keep the flow window across an
engine stop when `compute.c` does not; `replay.py` now clears it too.

## Naming

`02_idle_60s.txt` was originally called `02_idle_60sec_170ms.txt` and
`05_rev3000.txt` was `rev3000.txt`. Renamed to match the specification
(BOOTSTRAP section 5); the contents are untouched.

`idle.txt` was not numbered in the specification and keeps its original name.
By coolant temperature (68.25 °C) it is chronologically the **first** of the
session, ahead of `05_rev3000`, so numbering it 04 would imply the wrong order.

The `_z1` suffix is deliberate and worth keeping on any future recording: it
says the timestamps in that file can be trusted, which is the single most
important thing to know about a log here.

---

## Repeated payloads — normal, and previously misdiagnosed

In every log, **39–55 % of frames repeat the payload of the previous frame with
the same identifier**. This is not an artefact of the recording. It is what a
periodically broadcast frame does when its contents have not changed since the
last one, and the clearest example is in `09_idle_60s_z1.txt`: 31 % of 0x480
frames carry an unchanged fuel counter, because at idle the counter steps about
12 µl at a time and the frame goes out more often than that.

**Measured across both recording chains**, which is what settles
it — the `_z1` logs share no software with the viewer exports beyond the
adapter itself:

| | old fixtures | `_z1` logs |
|---|---|---|
| same-ID repeats | 38.6 – 55.3 % | 42.8 – 54.7 % |

The same range. Whatever produces them is not USBtinViewer.

> **What this section used to say, and why it was wrong.** It claimed the
> repeats were "an artefact of the recording, not of the bus", and that they
> "double any measured frame period, which is why periods cannot be derived
> from these logs". The first claim is refuted by the table above. The second
> was never sound reasoning — a repeated payload is a real frame and does not
> stretch an interval. Note that its *conclusion* survives anyway, for a
> better reason: periods cannot be derived from these logs because 0x480 has
> no period, and because five of them have no clock.
>
> There is also a plain reading of the old wording under which it is simply
> false: **immediate** duplicates, i.e. two identical consecutive *lines*, are
> **0.0 % in all ten files**. The 39–55 % figure only appears when "preceding
> frame" is read as "preceding frame of the same identifier".
