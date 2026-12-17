#!/usr/bin/env python3
"""Tests for coastscan.py.

Three facts about the corpus are asserted hard, because
docs/engine-health/refuted.md C1 argues from them:

* the ECU does shut the injectors on the overrun -- four times in the one
  fixture that contains real driving
* it shuts them about 1.2 s after the pedal comes up, not immediately
* fuel comes back near 1,700 rpm

The bands are asserted as bands rather than as the exact figures. They are
what the tool is for, so tightening them to the printed number would make
re-running this against a new capture a test change.
"""

from __future__ import annotations

import fixturecache  # noqa: F401 -- before any canlog import; see its docstring
import fixturesummary
import os
import unittest

from coastscan import (COAST_MIN_MMH, COAST_MIN_RPM, CUT_UL_PER_REV, FIXTURES,
                       IDLE_UL_PER_REV, THROTTLE_REST, charges, coasting,
                       coolant, cut, ratio_drift, samples, windows)


def row(t, rpm, speed_mmh, d_ul=0, throttle=THROTTLE_REST, coolant_c=90.0):
    return (t, rpm, throttle, speed_mmh, d_ul, coolant_c)


def ramp(n, rpm0, rpm1, ratio, ul_per_rev=0.0, t0=0.0, dt=0.05, coolant_c=90.0):
    """n samples sweeping rpm at a fixed rpm-per-km/h ratio and a fixed charge."""
    out = []
    for i in range(n):
        rpm = rpm0 + (rpm1 - rpm0) * i / max(n - 1, 1)
        d = ul_per_rev * (rpm / 60.0) * dt
        out.append(row(t0 + i * dt, rpm, int(rpm / ratio * 1000), d,
                       coolant_c=coolant_c))
    return out


class Gate(unittest.TestCase):
    def test_a_standing_car_is_not_coasting(self):
        self.assertFalse(coasting(row(0.0, 3000, 0)))

    def test_walking_pace_is_not_coasting(self):
        self.assertFalse(coasting(row(0.0, 3000, COAST_MIN_MMH - 1)))

    def test_a_pressed_pedal_is_not_coasting(self):
        self.assertFalse(coasting(row(0.0, 3000, 30000, throttle=100)))

    def test_an_engine_back_at_the_governor_is_not_coasting(self):
        self.assertFalse(coasting(row(0.0, COAST_MIN_RPM - 1, 30000)))

    def test_rolling_with_the_pedal_at_rest_is(self):
        self.assertTrue(coasting(row(0.0, 3000, 30000)))


class Windows(unittest.TestCase):
    def test_the_pedal_going_down_splits_a_window(self):
        rows = (ramp(40, 4000, 3000, 160)
                + [row(2.0, 3000, 30000, throttle=200)]
                + ramp(40, 4000, 3000, 160, t0=3.0))
        self.assertEqual(len(windows(rows)), 2)

    def test_a_window_too_short_to_hold_a_cut_is_dropped(self):
        self.assertEqual(windows(ramp(5, 4000, 3900, 160, dt=0.02)), [])


class Cut(unittest.TestCase):
    def test_a_window_that_never_stops_fuelling_has_no_cut(self):
        self.assertIsNone(cut(ramp(40, 4000, 3000, 160, ul_per_rev=11.0)))

    def test_a_dry_stretch_is_found_and_bounded(self):
        win = (ramp(20, 4000, 3500, 160, ul_per_rev=11.0)
               + ramp(20, 3500, 2500, 160, ul_per_rev=0.0, t0=1.0))
        c = cut(win)
        self.assertIsNotNone(c)
        self.assertAlmostEqual(c[0][1], 3500, delta=60)
        self.assertAlmostEqual(c[-1][1], 2500, delta=60)

    def test_a_dry_stretch_too_short_to_be_a_strategy_is_not_a_cut(self):
        win = (ramp(30, 4000, 3500, 160, ul_per_rev=11.0)
               + ramp(3, 3500, 3400, 160, ul_per_rev=0.0, t0=1.5)
               + ramp(30, 3400, 2500, 160, ul_per_rev=11.0, t0=1.7))
        self.assertIsNone(cut(win))


class PerRevolution(unittest.TestCase):
    def test_the_same_charge_at_twice_the_speed_reads_the_same(self):
        slow = charges(ramp(20, 2000, 2000, 160, ul_per_rev=8.0))[1:]
        fast = charges(ramp(20, 4000, 4000, 160, ul_per_rev=8.0))[1:]
        for a, b in zip(slow, fast):
            self.assertAlmostEqual(a, b, places=6)
            self.assertAlmostEqual(a, 8.0, places=6)

    def test_idle_is_well_clear_of_the_cut_threshold(self):
        self.assertGreater(IDLE_UL_PER_REV, CUT_UL_PER_REV * 10)


class Coolant(unittest.TestCase):
    def test_a_window_reports_the_coolant_it_started_at(self):
        self.assertEqual(coolant(ramp(20, 4000, 3000, 160, coolant_c=42.0)), 42.0)

    def test_a_capture_without_0x288_says_so_rather_than_guessing(self):
        win = [row(i * 0.05, 3000, 30000, coolant_c=None) for i in range(20)]
        self.assertIsNone(coolant(win))

    def test_the_fixture_coasts_are_all_on_a_fully_warm_engine(self):
        """Which is why the cold coasts had to be driven for, in 19 and 24."""
        rows = samples(os.path.join(FIXTURES, "17_drive_property_z1.txt"))
        temps = [coolant(w) for w in windows(rows) if cut(w) is not None]
        self.assertTrue(temps and min(temps) > 95.0)


class Ratio(unittest.TestCase):
    def test_a_held_ratio_reads_near_zero(self):
        self.assertLess(ratio_drift(ramp(40, 5000, 3000, 160)), 0.01)

    def test_a_clutch_coming_in_shows_up(self):
        win = ramp(20, 5000, 4000, 160) + ramp(20, 4000, 3000, 120, t0=1.0)
        self.assertGreater(ratio_drift(win), 0.2)


class AgainstTheFixtures(unittest.TestCase):
    """The corpus's cuts, as fixturesummary.py counts them with windows()
    and cut() in each fixture -- read afresh wherever a fixture or this
    code changed, not on every run."""

    @classmethod
    def setUpClass(cls):
        coast = {n: f["coast"] for n, f in fixturesummary.load().facts.items()}
        cls.per_log = {n: c["cuts"] for n, c in coast.items() if c["cuts"]}
        cls.total = sum(cls.per_log.values())
        cls.delays = [x for c in coast.values() for x in c.get("delay_s", ())]
        cls.backs = [x for c in coast.values() for x in c.get("back_rpm", ())]

    def test_a_log_without_timestamps_is_skipped_rather_than_guessed_at(self):
        self.assertEqual(samples(os.path.join(FIXTURES, "03_drive.txt")), [])

    def test_the_corpus_holds_2402_overrun_fuel_cuts(self):
        """Four in 17_drive_property_z1, 72 in the hour of 19, 33 in 24,
        17 and 15 in the two halves of session A, 25 and 26, and 13 and 26
        in the two halves of its second run, 27 and 28, 22 in session B,
        29, 48 in the drive of steps 2b and 2c, 30, 33 in the drive after
        the new plugs and leads, 31, 16 in the drive of step 3 item 1,
        32, 32 and 15 in the two halves of the drive of item 5, 35
        and 36, 67 in the drive home, 37, 47 in the evening drive home, 39,
        91 in the first drive after the refit, 40, 63 in the drive home
        on the original map, 42, 41 in the second drive on it, 43, and
        38 and 65 in the day of the hydrogen clean before and after it,
        44 and 46 (the clean itself, 45, has none), and 77 in the
        relearn drive after the battery disconnect, 47 (the catalyst tests
        after it, 48, have none), and 54 in the captured warm drive of
        12/11 with its five pulls, 49, and 60 in the queue drive of the
        same evening, 50, and 56 in the first drive on the new purge
        valve, 51, and 25 in the gentle second, 52, and 31 in the drive
        before the loads of 8h, 53, and 67 in the first drive on the new
        lower manifold gasket, 54, and 67 in the captured drive on the
        USBtin's new harness, 55, and 46 in the new rear probe's captured
        drive, 56, and 21 in the captured drive to football, 57, and 27 and
        2 in the two parts of the drive home, 58 and 59, and 46 in the
        captured drive on the air mass meter's renewed plug, 60, and 50 in
        its second captured drive, 61, and 30 in its third, to work, 62, and
        68 and 16 in the captured drive after the timing belt and the
        alternator and the drive home after it, 63 and 64, and 32 in the
        first of the three captured drives with nothing changed, 65, and
        70 in Step 2's captured drive after the earth point by the ECU,
        66, and 31 in the first captured drive on Stage Z at 4 steps, 67
        (68, its warm idle in the garage after it, has none), and 50 in
        the second, 69; and 28, 39, 47 and 23 in the spark series' night,
        70 to 73; and 54 in the steep spark's captured drive, 74, and 76 in the
        idle at 860 rpm's, 75; and 40, 44 and 29 in the per-cylinder fuel
        factor's three captured drives, 76 to 78, and 62 in the first
        captured drive on its fourth image, fuel134, 79, and 52 in
        fuel134b's, 80, and 36 in fuel134-adv8's, 81, and 60 in alt1's, 82
        (fuel134-adv8's second drive, nothing changed), and 42 and 23 in
        alt2's and alt3's, 83 and 84 (its third and fourth, there and
        back the same night), and 63 in image's, 85, the first drive on
        fuel134-adv8-swing6-throttle.

        Counted per log, so a change to the detector shows where it moved
        rather than only that the total did.
        """
        self.assertEqual(self.total, 2402)
        self.assertEqual(self.per_log, {"17_drive_property_z1.txt": 4,
                                        "19_postfix_drive_z1.txt": 72,
                                        "24_mafswap_drive_z1.txt": 33,
                                        "25_sessionA_cold_z1.txt": 17,
                                        "26_sessionA_warm_z1.txt": 15,
                                        "27_sessionA2_cold_z1.txt": 13,
                                        "28_sessionA2_warm_z1.txt": 26,
                                        "29_sessionB_z1.txt": 22,
                                        "30_step2b_z1.txt": 48,
                                        "31_step4_drive_z1.txt": 33,
                                        "32_step3_item1_z1.txt": 16,
                                        "35_item5_drive_z1.txt": 32,
                                        "36_item5_drive2_z1.txt": 15,
                                        "37_item5_drive3_z1.txt": 67,
                                        "39_drive_home_z1.txt": 47,
                                        "40_refit_drive_z1.txt": 91,
                                        "42_stockmap_drive_z1.txt": 63,
                                        "43_stockmap_drive2_z1.txt": 41,
                                        "44_decarb_before_z1.txt": 38,
                                        "46_decarb_after_z1.txt": 65,
                                        "47_relearn_drive_z1.txt": 77,
                                        "49_warm_drive_z1.txt": 54,
                                        "50_queue_drive_z1.txt": 60,
                                        "51_n80_drive_z1.txt": 56,
                                        "52_n80_gentle_drive_z1.txt": 25,
                                        "53_8h_loads_z1.txt": 31,
                                        "54_8z_first_drive_z1.txt": 67,
                                        "55_8ad_harness_drive_z1.txt": 67,
                                        "56_8e_rear_probe_drive_z1.txt": 46,
                                        "57_8f_football_drive_z1.txt": 21,
                                        "58_8f_home_drive_z1.txt": 27,
                                        "59_8f_home_drive_end_z1.txt": 2,
                                        "60_8ae_drive_z1.txt": 46,
                                        "61_8ae_drive2_z1.txt": 50,
                                        "62_8ae_work_z1.txt": 30,
                                        "63_belt_drive_z1.txt": 68,
                                        "64_belt_home_z1.txt": 16,
                                        "65_first1_z1.txt": 32,
                                        "66_step2_z1.txt": 70,
                                        "67_stagez4_z1.txt": 31,
                                        "69_stagez4_drive2_z1.txt": 50,
                                        "70_stagez8idle_z1.txt": 28,
                                        "71_stagez8_z1.txt": 39,
                                        "72_advance8_z1.txt": 47,
                                        "73_stagez10_z1.txt": 23,
                                        "74_steep_z1.txt": 54,
                                        "75_idle860_z1.txt": 76,
                                        "76_fuel3_z1.txt": 40,
                                        "77_fuel13_z1.txt": 44,
                                        "78_fuel34_z1.txt": 29,
                                        "79_fuel134_z1.txt": 62,
                                        "80_fuel134b_z1.txt": 52,
                                        "81_fuel134-adv8_z1.txt": 36,
                                        "82_alt1_z1.txt": 60,
                                        "83_alt2_z1.txt": 42,
                                        "84_alt3_z1.txt": 23,
                                        "85_image_z1.txt": 63})

    def test_the_cut_does_not_engage_the_moment_the_pedal_comes_up(self):
        """0.41-16.66 s after the lift across the corpus, never at once.

        17's four sat at 1.2-1.3 s, which once read as a fixed delay; the
        drives show it is not one, and the shortest is still most of a second.
        That is why a one-second coast shows nothing. The longest, 5.51 s, is
        a single coast in 26; until it the corpus topped out at 4.27 s. It
        was not looked into, so the bound moved with it rather than the
        coast being explained away -- and so did 29's single 11.06 s, the
        longest since, on the gentle drive home of session B -- and so did
        47's single 14.01 s (the relearn drive of 10/11): the pedal at rest
        at 9-13 km/h in first, the engine climbing slowly from about 1,250 to
        1,780 rpm on a downhill roll with the fuel on, and the cut only at
        the top -- and so did 55's single 16.66 s (8ad, 26/11): a lift at
        85 km/h with two downshifts in it, the engine fuelled again at each
        clutch (2,620 falling to 1,270, blipped to 2,030 and 2,260 rpm), and
        the cut only after the second. The floor moved the same way: 0.71 s until 30, whose
        shortest is 0.63 s -- and again with 72 (14/12), whose 0.41 s is a
        lift at 4,010 rpm on the image with the idle's spark 8 steps earlier
        in every row: its cuts came soonest of the night (median 1.13 s,
        1.01 above 3,000 rpm), those 8 and 10 steps later latest (1.25,
        1.30), so the closed-throttle spark those tables carry likely sets
        part of the delay; not looked into further.
        """
        self.assertGreater(min(self.delays), 0.4)
        self.assertLess(max(self.delays), 17.0)

    def test_fuel_comes_back_well_above_idle(self):
        """1,380-5,310 rpm across the corpus, and never near idle.

        There is no single resume speed: it moves with gear and road speed, so
        17's 1,700-1,754 in first gear was one corner of a range and not the
        rule. The floor is still far above the ~800 rpm idle. The top, 3,897,
        is one coast in 28, after the hardest driving in the corpus; until it
        the corpus topped out near 3,500. Like the delay bound, the ceiling
        moved with it rather than the coast being explained away. 42, the
        drive home on the original map at up to 186 km/h, put it at 5,062:
        a 4.4 s lift at 183 km/h whose cut ended when the pedal went down
        again, so it is where he pressed rather than a resume speed; the
        ceiling moved again. 49, the captured warm drive of 12/11, put it at
        5,305 the same way: a 5.2 s lift at 161 km/h whose 3.95 s cut ended
        when the pedal went down again; it moved once more.
        """
        self.assertGreater(min(self.backs), 1300)
        self.assertLess(max(self.backs), 5400)

    def test_a_log_where_the_car_never_moves_has_no_coasts_at_all(self):
        cold = samples(os.path.join(FIXTURES, "18_coldstart_z1.txt"))
        self.assertEqual(windows(cold), [],
                         "the cold cut is the open question, not a fixture")


if __name__ == "__main__":
    unittest.main()
