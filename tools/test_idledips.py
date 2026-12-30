#!/usr/bin/env python3
"""Tests for idledips.py -- the dip detector behind the idle tables.

Running them:
    python -m unittest discover -s tools -p 'test_*.py' -v
    python tools/test_idledips.py

These are properties of the detector rather than a copy of the published
counts. Pinning the counts here would put the same numbers in two places and
guarantee that one of them goes stale, which is the thing CLAUDE.md argues
against; the counts have exactly one home and it is
the tool's own output.

What is worth holding, and what each test is really about:

- a dip is an EVENT, not a sample. A wide dip and a narrow one of the same
  depth are one event each, or logs of different length cannot be compared
- the baseline has to ride a ramp. Idle falls from about 930 to 800 rpm over a
  cold-start warm-up, and none of that is a dip
- the threshold is a floor, not a band. A 40 rpm excursion counts at 20 and at
  15, and the two numbers are therefore nested rather than independent
- an overshoot is not a dip. Only excursions BELOW the baseline count, because
  the symptom is the engine losing speed
"""

from __future__ import annotations

import fixturecache  # noqa: F401 -- before any canlog import; see its docstring
import os
import unittest

from idledips import (EWMA_SHIFT, FIXTURES, GATE_THROTTLE, IDLE_INDEX_MAX,
                      IDLE_ROUGH_100, REARM_RPM, ROUGH_DEADBAND_RPM,
                      ROUGH_OUT_SHIFT, ROUGH_SHIFT, SETTLE_S, TRIP_RPM,
                      depths, dips, dips_cheap, firing_interval_s,
                      cylinder_runs, idle_index, period_power, rough_bands,
                      roughness, segment_degrees, segments, slot_means,
                      step_hist)
from idledips import series as read_log   # the local series() below is synthetic
from idledips import (START_CRANK_SHIFT, START_DIP_MS, START_FIRED_RPM,
                      START_INVALID, START_SAT, EWMA_SHIFT as BASE_SHIFT,
                      SETTLE_S, TRIP_RPM, GATE_SPEED_MMH, health_summary,
                      start_fields)
from idledips import (MISF_AVG_SCALE, MISF_TOTAL_MAX, MISF_WINDOW_S,
                      misf_avg, misfires)
from idledips import (IDLE_DROP_MS, IDLE_DROP_RPM, IDLE_NO_TARGET, IDLE_OVER_RPM,
                      IDLE_SETTLE_MS, IDLE_STAND_MS, IDLE_TICK_MS, IDLE_TRIP_RPM,
                      UNKNOWN, IdleTrack, firmware_summary, idle_track)
from canlog import Frame

RATE_HZ = 94.0  # what 0x280 actually arrives at; see docs/firmware/can-decoding.md
STEP = 1.0 / RATE_HZ


def series(seconds, baseline=800.0, events=(), ramp=0.0):
    """A synthetic engine-speed series.

    events is a sequence of (start_s, duration_s, depth_rpm); ramp is in rpm
    per second and is applied to the baseline.
    """
    out = []
    n = int(seconds * RATE_HZ)
    for i in range(n):
        t = i * STEP
        v = baseline + ramp * t
        for start, dur, depth in events:
            if start <= t < start + dur:
                v -= depth
        out.append((t, v))
    return out


class DipDetector(unittest.TestCase):
    def test_a_quiet_series_has_no_dips(self):
        events, span = dips(series(30.0), 20)
        self.assertEqual(events, [])
        self.assertAlmostEqual(span, 30.0, delta=0.05)

    def test_one_dip_is_one_event_however_long_it_lasts(self):
        for duration in (0.05, 0.2, 0.5):
            with self.subTest(duration=duration):
                found, _ = dips(series(30.0, events=[(10.0, duration, 40.0)]), 20)
                self.assertEqual(len(found), 1)
                self.assertAlmostEqual(found[0][0], 10.0, delta=duration + 0.05)
                self.assertAlmostEqual(found[0][1], 40.0, delta=1.0)

    def test_separate_dips_are_separate_events(self):
        found, _ = dips(
            series(30.0, events=[(8.0, 0.1, 40.0), (12.0, 0.1, 40.0),
                                 (16.0, 0.1, 40.0)]),
            20,
        )
        self.assertEqual(len(found), 3)

    def test_the_threshold_is_a_floor_so_the_counts_nest(self):
        rpm = series(30.0, events=[(10.0, 0.1, 40.0), (14.0, 0.1, 18.0)])
        at20, _ = dips(rpm, 20)
        at15, _ = dips(rpm, 15)
        self.assertEqual(len(at20), 1)
        self.assertEqual(len(at15), 2)

    def test_a_warm_up_ramp_is_not_a_dip(self):
        """Idle falls about 130 rpm over the cold-start run in 18_coldstart_z1.

        A baseline that could not ride that would report the whole warm-up as
        one long dip, and the cold-start row would be meaningless.
        """
        found, _ = dips(series(300.0, baseline=930.0, ramp=-0.43), 20)
        self.assertEqual(found, [])

    def test_an_overshoot_is_not_a_dip(self):
        found, _ = dips(series(30.0, events=[(10.0, 0.1, -40.0)]), 20)
        self.assertEqual(found, [])

    def test_a_window_can_be_restricted(self):
        rpm = series(30.0, events=[(5.0, 0.1, 40.0), (20.0, 0.1, 40.0)])
        found, span = dips(rpm, 20, 15.0, 25.0)
        self.assertEqual(len(found), 1)
        self.assertAlmostEqual(span, 10.0, delta=0.05)


def gated(seconds, baseline=800.0, events=(), ramp=0.0, throttle=38,
          speed_mmh=5):
    """The same synthetic series in the shape dips_cheap() takes.

    speed_mmh defaults to 5 because that is what a standing car really sends:
    0x1A0 raw speed is 1, never 0. docs/firmware/can-decoding.md has the measurement.
    """
    return [(t, int(round(v * 4)), throttle, speed_mmh)
            for t, v in series(seconds, baseline, events, ramp)]


class CheapDetector(unittest.TestCase):
    """The firmware-shaped detector: a filter, a latch and an idle gate."""

    def test_the_frozen_constants_are_the_frozen_constants(self):
        """Not a tautology -- it is a tripwire.

        These were fitted against a rough engine that is about to be repaired,
        after which nothing can re-fit them and any value at all reads zero.
        If this test has to be edited, the before-repair prediction in
        idledips.py is void and has to be rewritten rather than quietly
        re-based.
        """
        self.assertEqual((EWMA_SHIFT, TRIP_RPM, REARM_RPM, SETTLE_S),
                         (8, 20, 10, 3.0))

    def test_a_quiet_idle_counts_nothing(self):
        found, idle_s = dips_cheap(gated(30.0))
        self.assertEqual(found, [])
        self.assertAlmostEqual(idle_s, 30.0 - SETTLE_S, delta=0.1)

    def test_it_finds_a_dip_and_counts_it_once(self):
        found, _ = dips_cheap(gated(30.0, events=[(10.0, 0.1, 40.0)]))
        self.assertEqual(len(found), 1)
        self.assertAlmostEqual(found[0][0], 10.0, delta=0.2)

    def test_the_latch_stops_one_dip_counting_twice(self):
        """A first-order baseline sags into a long dip where a median does not.

        Without the re-arm rule the signal hovers around the threshold and the
        same excursion is counted several times, so the latch is what makes a
        filter usable here at all.
        """
        found, _ = dips_cheap(gated(30.0, events=[(10.0, 2.0, 40.0)]))
        self.assertEqual(len(found), 1)

    def test_a_moving_car_is_not_idle(self):
        found, idle_s = dips_cheap(
            gated(30.0, events=[(10.0, 0.1, 40.0)], speed_mmh=20000))
        self.assertEqual(found, [])
        self.assertEqual(idle_s, 0.0)

    def test_a_pressed_pedal_is_not_idle(self):
        found, idle_s = dips_cheap(
            gated(30.0, events=[(10.0, 0.1, 40.0)], throttle=GATE_THROTTLE + 6))
        self.assertEqual(found, [])
        self.assertEqual(idle_s, 0.0)

    def test_the_gate_opening_above_idle_books_nothing(self):
        """The measured worst case, and the one that caught a real fault.

        Across the 24 gate openings in 17_drive_property_z1, engine speed at
        the moment the gate opens runs 741 to 1054 rpm -- the clutch beats the
        car to a stop, so the descent is mostly over before road speed reaches
        zero. Mostly. Seeded at 1054 the baseline is still 130 rpm high when a
        fixed three-second delay expires, and books one event that never
        happened.

        17 hides this because its stops are too short to reach the delay at
        all, which is exactly the kind of blind spot a fixture set has and a
        synthetic case does not. The delay is therefore restarted by any
        excursion past the trip threshold before counting begins.

        The range is walked past the measured maximum on purpose: 1054 is what
        was seen in six minutes of one drive, not a bound anybody established.
        """
        for opens_at in (1054, 1200, 1450):
            with self.subTest(opens_at=opens_at):
                run_down = [
                    (t, int(round(max(800.0, opens_at
                                      - (opens_at - 800.0) * t) * 4)), 38, 5)
                    for t, _ in series(30.0)
                ]
                found, idle_s = dips_cheap(run_down)
                self.assertEqual(found, [])
                self.assertGreater(idle_s, 15.0)   # and it still counts as idle


class Misfires(unittest.TestCase):
    """Misfires and MisfAvg on 0x604: dips_cheap() counted into a minute of
    settled idle, the oracle compute.c is diffed against."""

    def test_it_counts_what_dips_cheap_counts(self):
        g = gated(50.0, events=[(10.0, 0.1, 40.0), (20.0, 0.1, 40.0),
                               (30.0, 0.1, 40.0)])
        wsum, total, _ = misfires(g)
        self.assertEqual(total, len(dips_cheap(g)[0]))
        self.assertEqual((wsum, total), (3, 3))

    def test_the_window_forgets_after_a_minute_of_idle(self):
        g = gated(100.0, events=[(10.0, 0.1, 40.0), (80.0, 0.1, 40.0)])
        wsum, total, _ = misfires(g)
        self.assertEqual((wsum, total), (1, 2))

    def test_the_window_holds_while_the_car_moves(self):
        """The window steps on idle seconds, so a drive leaves the last
        minute of idle on the display rather than emptying it."""
        idle = gated(30.0, events=[(10.0, 0.1, 40.0)])
        moving = [(30.0 + t, r, th, 20000)
                  for t, r, th, _ in gated(120.0, events=[(50.0, 0.1, 40.0)])]
        wsum, total, idle_ms = misfires(idle + moving)
        self.assertEqual((wsum, total), (1, 1))
        self.assertAlmostEqual(idle_ms, (30.0 - SETTLE_S) * 1000, delta=50)

    def test_the_average(self):
        self.assertIsNone(misf_avg(5, 999))
        self.assertEqual(misf_avg(59, 315614), 112)     # 18: 11.2 a minute
        self.assertEqual(misf_avg(MISF_TOTAL_MAX, 60000), 254)
        self.assertEqual(misf_avg(0, 600000), 0)

    def test_the_cold_start_reads_as_the_firmware_does(self):
        h = health_summary(os.path.join(FIXTURES, "18_coldstart_z1.txt"))
        self.assertEqual((h["misf_window"], h["misf_total"]), (14, 59))

class Depths(unittest.TestCase):
    def test_depths_are_the_same_events_deepest_first(self):
        log = series(30.0, events=((5.0, 0.1, 40.0), (12.0, 0.1, 22.0)))
        got, span = depths(log, 20)
        self.assertEqual([round(d) for d in got], [40, 22])
        self.assertEqual(len(got), len(dips(log, 20)[0]))


class SegmentRate(unittest.TestCase):
    """0x280's engine-speed field is recomputed once per 180 deg of crank.

    That is what makes a dip in it a per-cylinder quantity rather than a
    smoothed one -- 180 deg is one power stroke -- and it is the measurement
    aqyecu's docs/engine-health/open.md (S1) argues the energy budget of one lost power
    stroke from. Asserted as a band rather than a figure: what has to survive is that
    the interval tracks the engine and not the 10 ms frame period.

    ⚠ The crank-angle form below is the stronger statement and the one
    docs/firmware/can-decoding.md trap 6 is written from. An interval that sits near the
    firing rate AT ONE SPEED is a coincidence; a constant angle across a
    fivefold change of speed is not.
    """

    @classmethod
    def setUpClass(cls):
        cls.rpm = read_log(os.path.join(FIXTURES,
                           "17_drive_property_z1.txt"))[0]

    def test_the_firing_interval_is_two_revolutions_over_four(self):
        self.assertAlmostEqual(firing_interval_s(800.0), 0.0375)
        self.assertAlmostEqual(firing_interval_s(1600.0), 0.01875)

    def test_the_update_interval_tracks_firing_and_not_the_frame_period(self):
        rows = segments(self.rpm)
        self.assertGreater(len(rows), 3)
        for lo, hi, n, gap, firing in rows:
            if firing < 0.010:
                continue        # below the frame period there is nothing to track
            self.assertLess(abs(gap - firing), 0.005,
                            f"{lo}-{hi} rpm: {gap*1000:.1f} ms update against "
                            f"{firing*1000:.1f} ms firing")

    def test_it_never_updates_faster_than_the_frames_arrive(self):
        for lo, hi, n, gap, firing in segments(self.rpm):
            self.assertGreaterEqual(gap, 0.009)


class CheapDetectorAgainstTheFixtures(unittest.TestCase):
    """The separation the prediction rests on, held against the real logs.

    These are the before-repair readings. They are asserted loosely -- a band
    rather than a count -- because what has to survive is the separation, not
    the arithmetic: a warm engine reads zero and a rough one reads roughly ten
    a minute, and no change to this file may blur those into each other.
    """

    @classmethod
    def setUpClass(cls):
        cls.cache = {}

    def rate(self, name, t_from=None, t_to=None):
        if name not in self.cache:
            self.cache[name] = read_log(os.path.join(FIXTURES, name))
        _, _, _, g = self.cache[name]
        found, idle_s = dips_cheap(g, t_from, t_to)
        self.assertGreater(idle_s, 5.0, f"{name}: too little settled idle")
        return len(found) * 60 / idle_s

    def test_a_warm_idle_reads_zero(self):
        self.assertEqual(self.rate("11_idle_noac_z1.txt"), 0.0)
        self.assertEqual(self.rate("12_idle_ac_z1.txt"), 0.0)

    def test_a_rough_idle_reads_about_ten_a_minute(self):
        self.assertGreater(self.rate("09_idle_60s_z1.txt"), 5.0)
        self.assertGreater(self.rate("18_coldstart_z1.txt", 50.0, 360.0), 5.0)

    def test_a_drive_contributes_almost_no_idle_and_no_events(self):
        _, _, _, g = read_log(os.path.join(FIXTURES,
                              "17_drive_property_z1.txt"))
        found, idle_s = dips_cheap(g)
        self.assertLess(idle_s, 30.0)
        self.assertEqual(found, [])


class KnockControl(unittest.TestCase):
    """0x605 b6 and 0x606 b6: KnockTrack is compute.c's oracle for the knock
    control's retard through a pull. The twin is test/test_compute.c -- the
    same frames, the same numbers; aqyecu's tools/test_knockbus.py holds
    KnockTrack against knockbus.py, the measurement it was cut down from."""

    def setUp(self):
        import idledips as i
        self.i = i
        self.k = i.KnockTrack()

    def flat(self, n, d=0, throttle=218):
        for _ in range(n):
            self.k.frame(throttle, 150, 150 + d)

    def rounds(self, n, bits):
        """n rounds of four frames, one of them `bits` over the other
        three, and a last frame that closes the last spike."""
        for _ in range(n):
            self.flat(3)
            self.flat(1, bits)
        self.flat(1)

    def read(self):
        return self.k.retard_byte(), self.k.knocks

    def test_unknown_until_a_pull_is_read(self):
        self.assertEqual(self.read(), (255, 255))
        self.flat(500, throttle=self.i.KNOCK_PULL_THROTTLE - 1)
        self.assertEqual(self.read(), (255, 255))
        self.flat(self.i.KNOCK_HOLD_FRAMES - 1)
        self.assertEqual(self.read(), (255, 255))
        self.flat(1)
        self.assertEqual(self.read(), (0, 0))
        self.flat(2000)
        self.assertEqual(self.read(), (0, 0))

    def test_a_knock_is_counted_once_with_its_size(self):
        self.flat(self.i.KNOCK_HOLD_FRAMES)
        self.rounds(4, 5)
        self.assertEqual(self.read(), (0, 0))
        self.rounds(2, 5)
        self.assertEqual(self.read(), (0x55, 1))
        self.rounds(50, 5)
        self.rounds(10, 4)
        self.rounds(10, 3)
        self.rounds(10, 2)
        self.assertEqual(self.read(), (0x55, 1))
        self.flat(self.i.KNOCK_CEIL)
        self.rounds(5, 3)
        self.assertEqual(self.read(), (0x55, 2))

    def test_a_larger_retard_on_top_is_another_knock(self):
        self.flat(self.i.KNOCK_HOLD_FRAMES)
        self.rounds(6, 3)
        self.assertEqual(self.k.knocks, 1)
        self.rounds(3, 4)
        self.assertEqual(self.read(), (0x44, 1))
        self.rounds(3, 5)
        self.assertEqual(self.k.knocks, 2)
        self.rounds(3, 6)
        self.assertEqual(self.k.knocks, 2)
        self.rounds(3, 7)
        self.assertEqual(self.read(), (0x77, 3))

    def test_what_is_not_a_knock(self):
        i = self.i
        self.flat(i.KNOCK_HOLD_FRAMES)
        self.rounds(2, 9)
        self.flat(200)
        self.flat(500, 6)
        self.flat(500, -4)
        self.rounds(100, 1)
        for d in (i.KNOCK_D_SPAN - i.KNOCK_D_BIAS + 1, -i.KNOCK_D_BIAS - 1):
            for _ in range(100):
                self.flat(3)
                self.flat(1, d)
        self.assertEqual(self.read(), (0, 0))
        self.rounds(5, i.KNOCK_D_SPAN - i.KNOCK_D_BIAS)
        self.assertEqual(self.read(), (0xEE, 1))

    def test_the_first_second_and_a_lift_are_not_read(self):
        i = self.i
        self.rounds(24, 8)
        self.flat(3)
        self.assertEqual(self.read(), (0, 0))
        self.rounds(4, 8)
        self.flat(1, throttle=i.KNOCK_PULL_THROTTLE - 1)
        self.flat(i.KNOCK_HOLD_FRAMES)
        self.rounds(4, 8)
        self.assertEqual(self.read(), (0, 0))

    def test_pull_retard_is_the_pull_and_drv_retard_the_drive(self):
        i = self.i
        self.flat(i.KNOCK_HOLD_FRAMES)
        self.rounds(5, 6)
        self.assertEqual(self.read(), (0x66, 1))
        self.flat(5000, throttle=60)
        self.assertEqual(self.read(), (0x66, 1))
        self.flat(i.KNOCK_HOLD_FRAMES - 1)
        self.assertEqual(self.read(), (0x66, 1))
        self.flat(1)
        self.assertEqual(self.read(), (0x60, 1))
        self.rounds(5, 2)
        self.assertEqual(self.read(), (0x62, 2))

    def test_the_count_saturates_short_of_unknown(self):
        i = self.i
        for _ in range(i.KNOCK_COUNT_MAX + 20):
            self.flat(i.KNOCK_HOLD_FRAMES)
            self.rounds(5, 3)
            self.flat(1, throttle=60)
        self.assertEqual(self.read(), (0x33, i.KNOCK_COUNT_MAX))

    def test_the_fixtures(self):
        """The numbers test/test_compute.c holds the C core to."""
        import canlog
        for name, want in (("18_coldstart_z1.txt", (0xFF, 255)),
                           ("19_postfix_drive_z1.txt", (0xE4, 15)),
                           ("24_mafswap_drive_z1.txt", (0x70, 2)),
                           ("31_step4_drive_z1.txt", (0x00, 0)),
                           ("50_queue_drive_z1.txt", (0xEE, 1)),
                           ("54_8z_first_drive_z1.txt", (0xEE, 33))):
            frames = canlog.parse_file(os.path.join(FIXTURES, name))
            self.assertEqual(self.i.knock_summary(frames), want, name)


if __name__ == "__main__":
    unittest.main()


class Roughness(unittest.TestCase):
    """Grading the idle rather than counting events past a threshold."""

    def test_the_frozen_constants_are_the_frozen_constants(self):
        """The same tripwire as for the cheap detector, and a stronger one.

        The 100 point of the index IS the engine before the repair. That
        engine is gone, so nothing can re-anchor the scale -- moving any of
        these silently re-bases every reading ever taken against them.
        """
        self.assertEqual(
            (ROUGH_DEADBAND_RPM, ROUGH_SHIFT, ROUGH_OUT_SHIFT,
             IDLE_ROUGH_100, IDLE_INDEX_MAX),
            (3, 8, 5, 64, 200))

    def test_the_first_steps_read_the_level_at_once(self):
        """The owner, 18/12: a figure in about 5 s. The gears give the
        level of a steady idle from the first known step, where the old
        filter from zero read a third of it at one time constant."""
        from idledips import rough_step, rough_scaled, IDLE_FIRST_STEPS
        acc = n = 0
        for k in range(1, 2000):
            acc, n = rough_step(acc, n, 20)
            if k >= IDLE_FIRST_STEPS:
                self.assertAlmostEqual(rough_scaled(acc, n), 20 << ROUGH_SHIFT,
                                       delta=20 << (ROUGH_SHIFT - 5), msg=k)
        self.assertEqual(n, 1 << ROUGH_SHIFT)

    def test_a_perfectly_steady_idle_grades_zero(self):
        mean_rpm, counts, n, idle_s = roughness(gated(30.0))
        self.assertEqual((mean_rpm, counts), (0.0, 0))
        self.assertGreater(idle_s, 20.0)

    def test_steps_under_the_deadband_contribute_nothing(self):
        """A 2 rpm wobble is the idle's own noise, not combustion."""
        wobble = [(t, int(round((800 + (2 if i % 2 else 0)) * 4)), 38, 5)
                  for i, (t, _) in enumerate(series(30.0))]
        mean_rpm, counts, n, _ = roughness(wobble)
        self.assertGreater(n, 100)          # it did see the steps
        self.assertEqual((mean_rpm, counts), (0.0, 0))   # and graded them zero

    def test_a_repeated_value_is_not_a_step(self):
        """0x280 holds its speed field for three or four frames at idle.

        Stepping per frame instead of per change would make the answer depend
        on idle speed through the hold ratio, which is an artefact. The two
        series below are the same engine sampled at two hold lengths and must
        grade the same.
        """
        def held(hold):
            out, v = [], 800.0
            for i, (t, _) in enumerate(series(60.0)):
                if i % hold == 0:
                    v = 800.0 + (10.0 if (i // hold) % 2 else 0.0)
                out.append((t, int(round(v * 4)), 38, 5))
            return out
        three = roughness(held(3))[0]
        five = roughness(held(5))[0]
        self.assertAlmostEqual(three, five, delta=0.01)

    def test_it_grades_a_ramp_at_zero_where_a_baseline_would_not(self):
        """The whole reason the step is used instead of a deviation.

        A lagging first-order baseline sits above a falling idle and reports a
        permanent one-sided deviation out of nothing. The step does not.
        """
        mean_rpm, counts, _, _ = roughness(gated(60.0, ramp=-2.0))
        self.assertEqual(counts, 0)
        self.assertLess(mean_rpm, 0.01)

    def test_deeper_events_grade_higher_with_no_threshold_to_cross(self):
        """The property the count cannot have: it degrades gracefully.

        Three series whose events are under, around and over TRIP_RPM. The
        count would read zero, zero and three; the grade must rise throughout.
        """
        def graded(depth):
            ev = [(5.0 + 4 * i, 0.1, depth) for i in range(6)]
            return roughness(gated(40.0, events=ev))[0]
        under, at, over = graded(8), graded(20), graded(40)
        self.assertLess(under, at)
        self.assertLess(at, over)
        self.assertGreater(under, 0.0)      # and the small one is NOT zero

    def test_the_index_puts_the_old_engine_at_a_hundred_and_clamps(self):
        self.assertEqual(idle_index(IDLE_ROUGH_100), 100)
        self.assertEqual(idle_index(0), 0)
        self.assertEqual(idle_index(255), IDLE_INDEX_MAX)
        self.assertLess(idle_index(IDLE_ROUGH_100 // 2), 100)


class TheSettledIdle(unittest.TestCase):
    """What IdleHealth is taken over (version 7.5; the owner, 24/12/2026: the
    car's pulling away and its coming to a stop were in it). The twins of
    test/test_compute.c's tests of the same names; src/config.h, "THE SETTLED
    IDLE", has the measurements."""

    def setUp(self):
        self.k = IdleTrack(keep=True)
        self.ms = 1000
        self.target = IDLE_NO_TARGET

    def idle(self, ms, rpm, wobble=0, hold=4, warm=False):
        """`rpm` and `rpm + wobble` in turn, each for `hold` frames of 10 ms."""
        for n in range(ms // 10):
            v = rpm + (wobble if (n // hold) & 1 else 0)
            self.k.frame(self.ms, v * 4, GATE_THROTTLE, 5, self.target, warm)
            self.ms += 10

    def leave(self):
        self.k.frame(self.ms, 4000, GATE_THROTTLE + 40, 3000, self.target)
        self.ms += 1000

    def test_a_speed_hanging_over_its_target_is_not_settled(self):
        self.target = 78
        self.idle(IDLE_STAND_MS - 100, 780 + IDLE_OVER_RPM)
        self.assertFalse(self.k.idling)
        self.idle(1000, 780 + IDLE_OVER_RPM)
        self.assertTrue(self.k.idling)          # whatever the engine does
        self.leave()
        self.idle(IDLE_SETTLE_MS + 100, 779 + IDLE_OVER_RPM)
        self.assertTrue(self.k.idling)
        self.leave()
        self.target = IDLE_NO_TARGET            # no 0x288: it asks for nothing
        self.idle(IDLE_SETTLE_MS + 100, 1100)
        self.assertTrue(self.k.idling)

    def test_a_sick_engine_is_graded_all_the_same(self):
        for _ in range(19):
            self.idle(800, 800)
            self.idle(200, 770)
        self.assertEqual(self.k.idle_ms, 0)
        for _ in range(40):
            self.idle(200, 800, 25)
            self.idle(100, 765, 25)
        self.assertEqual(self.k.shown, IDLE_INDEX_MAX)

    def test_the_car_leaving_never_counts(self):
        self.idle(60000, 800, 5)
        calm = self.k.shown
        self.assertAlmostEqual(calm, 100, delta=3)      # 5 rpm less 3: 2 rpm
        self.idle(1500, 760, 60)
        self.assertEqual(self.k.shown, calm)
        self.assertGreater(self.k.counts(), 2 * IDLE_ROUGH_100)
        self.leave()
        self.assertEqual(self.k.shown, calm)
        self.assertAlmostEqual(self.k.counts(), IDLE_ROUGH_100, delta=2)
        self.assertEqual({d for _, d in self.k.steps}, {20})    # none of the 60s
        # the next stop: the figure stands until two ticks of its own idle
        self.idle(IDLE_SETTLE_MS + 2 * IDLE_TICK_MS - 100, 800, 40)
        self.assertEqual(self.k.shown, calm)
        self.leave()
        self.assertAlmostEqual(self.k.counts(), IDLE_ROUGH_100, delta=2)
        self.idle(IDLE_SETTLE_MS + 2 * IDLE_TICK_MS + 100, 800, 40)
        self.assertGreater(self.k.shown, calm)

    def test_a_deep_fall_waits_to_see_whether_the_car_leaves(self):
        def calmed():
            self.k = IdleTrack(keep=True)
            self.idle(60000, 800, 5)
            return self.k.shown
        calm = calmed()
        self.idle(300, 800 - IDLE_DROP_RPM - 5)
        self.idle(IDLE_DROP_MS - 500, 800, 9)
        self.assertEqual(self.k.shown, calm)
        self.leave()
        self.assertAlmostEqual(self.k.counts(), IDLE_ROUGH_100, delta=2)
        calmed()
        self.idle(300, 800 - IDLE_DROP_RPM - 5)
        self.idle(IDLE_DROP_MS + IDLE_TICK_MS, 800, 9)
        self.assertGreater(self.k.shown, calm + 20)     # it stood on: counted
        calmed()
        for _ in range(40):                             # and by itself: followed
            self.idle(700, 800, 9)
            self.idle(300, 800 - IDLE_DROP_RPM - 40)
        self.assertGreater(self.k.shown, calm + 50)

    def test_the_drives_mean_is_of_the_figure_shown(self):
        self.idle(60000, 800, 5)                        # cold: nothing
        self.assertEqual((self.k.health(), self.k.warm_ms), (UNKNOWN, 0))
        self.idle(60000, 800, 5, warm=True)
        calm = self.k.shown
        self.idle(1500, 760, 60, warm=True)
        self.leave()
        self.assertAlmostEqual(self.k.health(), calm, delta=1)
        self.assertEqual(self.k.hn, 30)
        self.assertEqual(self.k.warm_ms // 1000, 61)

    def test_leaving_keeps_the_figure_whatever_it_is(self):
        """The grade begins again from an accumulator that reads the figure
        shown: one product and a shift, right for every figure there is."""
        for counts in range(256):
            v = self.k.shown = idle_index(counts)
            self.k._from_shown()
            self.assertEqual(self.k.index(), v)

    def test_the_steps_kept_are_the_ones_the_figure_took_in(self):
        """`steps` and `spans`, which every tool that grades an idle reads:
        nothing before it settled, nothing of the last two ticks before the car
        left, nothing at all of a stop that never showed a figure."""
        self.idle(IDLE_SETTLE_MS + 3000, 800, 9)
        self.leave()                                    # too short after a start
        self.assertEqual((self.k.steps, self.k.spans), ([], []))
        t0 = self.ms
        self.idle(30000, 800, 9)
        t1 = self.ms
        self.leave()
        s, = self.k.spans
        self.assertEqual((s.gate, s.first, s.last), (t0, 0, len(self.k.steps)))
        self.assertAlmostEqual(s.start - t0, IDLE_SETTLE_MS, delta=10)
        self.assertGreaterEqual(t1 - s.end, IDLE_TICK_MS)
        self.assertLessEqual(t1 - s.end, 2 * IDLE_TICK_MS + 10)
        self.assertTrue(all(s.start <= t <= s.end for t, _ in self.k.steps))
        self.assertAlmostEqual(s.last, (s.end - s.start) / 40, delta=2)
        self.idle(20000, 800, 9)                        # the log ends in an idle
        self.k.end()
        s = self.k.spans[-1]
        self.assertEqual(s.end, self.ms - 10)
        self.assertEqual(self.k.steps[s.first][0], next(
            t for t, _ in self.k.steps if t >= s.start))
        self.assertEqual(s.last, len(self.k.steps))

    def test_the_mean_of_a_stretch(self):
        t0 = self.ms
        self.idle(30000, 800, 9)                        # 6 rpm past the band
        self.idle(30000, 800, 5)                        # and then 2
        self.k.end()
        rpm, n = self.k.mean(t0 + 10000, t0 + 20000)
        self.assertAlmostEqual(rpm, 6.0)
        self.assertAlmostEqual(n, 10000 / 40, delta=1)
        self.assertAlmostEqual(self.k.mean(t0 + 31000)[0], 2.0)
        self.assertEqual(self.k.mean()[1], len(self.k.steps))
        self.assertEqual(self.k.mean(t0, t0), (0.0, 0))


class RoughnessAgainstTheFixtures(unittest.TestCase):
    """The separation, and the scale's anchor, held against the real logs.

    ⚠ These are all BEFORE-repair recordings, so the separation below is
    between temperature states of one engine and not between a sick engine
    and a well one. That is still the whole of what is available: the
    post-repair idle was not healthy either.
    """

    @classmethod
    def setUpClass(cls):
        cls.cache = {}

    def read(self, name, t_from=None, t_to=None):
        if name not in self.cache:
            self.cache[name] = read_log(os.path.join(FIXTURES, name))
        return roughness(self.cache[name][3], t_from, t_to)

    def test_a_standing_idle_is_the_counts_but_for_its_settling(self):
        """The count kept its gate and its settle rule when the grade got its
        own (version 7.5). On a log that only idles the two still take the same
        samples, the grade a second and a few hundredths later, so that they
        can go on being quoted side by side."""
        later = (IDLE_SETTLE_MS - SETTLE_S * 1000) / 1000
        for name, lo, hi in (("09_idle_60s_z1.txt", None, None),
                             ("11_idle_noac_z1.txt", None, None)):
            g = self.cache.setdefault(
                name, read_log(os.path.join(FIXTURES, name)))[3]
            self.assertAlmostEqual(roughness(g, lo, hi)[3],
                                   dips_cheap(g, lo, hi)[1] - later, delta=0.02)

    def test_the_rough_engine_is_the_anchor_of_the_scale(self):
        """Two independent recordings of it, agreeing -- which is what makes
        the 100 point worth pinning to them."""
        for name, lo, hi in (("09_idle_60s_z1.txt", None, None),
                             ("18_coldstart_z1.txt", 50.0, 360.0)):
            self.assertAlmostEqual(self.read(name, lo, hi)[0], 2.12, delta=0.10)

    def test_the_smooth_readings_sit_well_under_it(self):
        for name in ("11_idle_noac_z1.txt", "12_idle_ac_z1.txt"):
            self.assertLess(self.read(name)[0], 1.1)

    def test_the_smooth_readings_are_not_at_the_floor(self):
        """The reason the deadband is 3 and not 8. A grade that has already
        reached zero on the smoothest thing ever recorded has nothing left to
        say when the engine gets better."""
        for name in ("11_idle_noac_z1.txt", "12_idle_ac_z1.txt"):
            self.assertGreater(self.read(name)[1], 10)

    def test_the_band_the_count_throws_away_is_where_the_contrast_lives(self):
        """TRIP_RPM is 20 and sits just above the 10-20 rpm band. On the rough
        logs that band carries about a third of the deviation while everything
        at 20 rpm and over carries a few per cent; on the smooth ones the
        latter is exactly nothing."""
        g = self.cache.setdefault(
            "09_idle_60s_z1.txt",
            read_log(os.path.join(FIXTURES, "09_idle_60s_z1.txt")))[3]
        _, parts = rough_bands(g)
        self.assertGreater(parts[2], 20.0)      # 10-20 rpm
        self.assertLess(parts[3], 10.0)         # >= 20 rpm
        gs = self.cache.setdefault(
            "11_idle_noac_z1.txt",
            read_log(os.path.join(FIXTURES, "11_idle_noac_z1.txt")))[3]
        self.assertEqual(rough_bands(gs)[1][3], 0.0)

    def test_the_firmware_shaped_ewma_agrees_with_the_exact_mean(self):
        """The byte that would go on the bus against the number the tables
        quote, on a steady idle where the two have the same meaning."""
        mean_rpm, counts, _, _ = self.read("09_idle_60s_z1.txt")
        self.assertAlmostEqual(counts / 32.0, mean_rpm, delta=0.25)


class StepDistribution(unittest.TestCase):
    """The shape the grade is a summary of.

    This is what `--roughness --hist` prints and what docs/firmware/can-decoding.md shows,
    and it is the answer to "what is being measured" -- not an event and not a
    threshold, but how often each size of step between firing events happens.
    """

    def test_a_steady_idle_has_no_steps_at_all(self):
        hist, n = step_hist(gated(30.0))
        self.assertEqual(n, 0)

    def test_the_shares_are_shares(self):
        g = read_log(os.path.join(FIXTURES, "09_idle_60s_z1.txt"))[3]
        hist, n = step_hist(g)
        self.assertGreater(n, 1000)
        self.assertAlmostEqual(sum(hist), 100.0, delta=0.01)

    def test_it_walks_the_same_events_roughness_does(self):
        """Not decoration: the table and the grade are quoted side by side and
        would be incomparable if they were built from different samples."""
        for name, lo, hi in (("09_idle_60s_z1.txt", None, None),
                             ("11_idle_noac_z1.txt", None, None)):
            g = read_log(os.path.join(FIXTURES, name))[3]
            self.assertEqual(step_hist(g, lo, hi)[1], roughness(g, lo, hi)[2])

    def test_the_rough_engine_has_the_fatter_tail(self):
        """The whole claim, held as a property rather than as a copy of the
        published percentages: the pairs differ in the 6-15 rpm columns and
        the smooth one piles up under 4 rpm."""
        def hist(name, lo=None, hi=None):
            return step_hist(read_log(os.path.join(FIXTURES, name))[3], lo, hi)[0]
        rough = hist("09_idle_60s_z1.txt")
        smooth = hist("12_idle_ac_z1.txt")
        self.assertGreater(rough[3], 2 * smooth[3])      # 6-10 rpm
        self.assertGreater(rough[4], 4 * smooth[4])      # 10-15 rpm
        self.assertLess(rough[0] + rough[1], smooth[0] + smooth[1])   # 0-4 rpm


class SegmentDegrees(unittest.TestCase):
    """The gap as crank ANGLE, which is what makes it a mechanism and not a
    coincidence. A four-stroke four fires every 180 deg."""

    @classmethod
    def setUpClass(cls):
        cls.rpm = read_log(os.path.join(FIXTURES,
                           "17_drive_property_z1.txt"))[0]

    def test_the_angle_is_180_degrees_until_the_frame_period_stops_it(self):
        rows = segment_degrees(self.rpm)
        self.assertGreater(len(rows), 5)
        for lo, hi, n, gap, deg in rows:
            if firing_interval_s((lo + hi) / 2.0) < 0.0104:
                continue        # the bus cannot carry 180 deg this fast
            self.assertLess(abs(deg - 180.0), 25.0,
                            f"{lo}-{hi} rpm: {deg:.0f} deg")

    def test_above_three_thousand_it_inflates_rather_than_holding(self):
        """The confirmation, not an exception: a TIME-based mechanism would
        have carried on unchanged where this one cannot."""
        top = [r for r in segment_degrees(self.rpm) if r[0] >= 3200]
        self.assertTrue(top)
        self.assertGreater(top[-1][4], 205.0)

    def test_it_is_a_constant_angle_and_not_a_constant_time(self):
        """The whole argument in one assertion: across the bands the bus can
        carry, the TIME changes several-fold and the ANGLE does not."""
        rows = [r for r in segment_degrees(self.rpm)
                if firing_interval_s((r[0] + r[1]) / 2.0) >= 0.0104]
        gaps = [r[3] for r in rows]
        degs = [r[4] for r in rows]
        self.assertGreater(max(gaps) / min(gaps), 2.0)
        self.assertLess(max(degs) / min(degs), 1.3)


class PerCylinderStructure(unittest.TestCase):
    """A cylinder comes round every four windows, so one that differs from its
    neighbours is a period-4 component. What the tests hold is the METHOD --
    that it finds a planted period and does not invent one -- plus the single
    conclusion that matters, which is that the line is in the smooth recording
    too and is therefore not a fault signature."""

    @classmethod
    def setUpClass(cls):
        cls.cache = {}

    def runs(self, name, t_from=None, t_to=None):
        if name not in self.cache:
            self.cache[name] = read_log(os.path.join(FIXTURES, name))
        return cylinder_runs(self.cache[name][3], t_from, t_to)

    def test_a_planted_weak_cylinder_is_found(self):
        """Every fourth window 3 rpm low, on an otherwise steady idle."""
        g = []
        for i, (t, _) in enumerate(series(120.0)):
            v = 800.0 + (0.5 if (i // 4) % 2 else 0.0)     # something to move
            if (i // 4) % 4 == 0:
                v -= 3.0
            g.append((t, int(round(v * 4)), 38, 5))
        runs = cylinder_runs(g)
        self.assertTrue(runs)
        ratio, n = period_power(runs, 0.25)
        self.assertGreater(ratio, 5.0)

    def test_a_steady_idle_invents_no_cylinder(self):
        """The control the finding needs: no period where none was planted."""
        g = [(t, int(round((800.0 + (i % 7) * 0.25) * 4)), 38, 5)
             for i, (t, _) in enumerate(series(120.0))]
        runs = cylinder_runs(g)
        ratio, n = period_power(runs, 0.25)
        if ratio is not None:
            self.assertLess(ratio, 5.0)

    def test_the_line_is_in_the_smooth_log_too(self):
        """THE conclusion. If this ever fails one way, the line has become a
        fault signature and aqyecu's docs/engine-health/refuted.md A5 is wrong; if it fails the other,
        the method has stopped finding what it found."""
        rough = period_power(self.runs("09_idle_60s_z1.txt"), 0.25)[0]
        smooth = period_power(self.runs("11_idle_noac_z1.txt"), 0.25)[0]
        self.assertGreater(rough, 5.0)
        self.assertGreater(smooth, 5.0)
        self.assertLess(abs(rough - smooth) / max(rough, smooth), 0.5)

    def test_the_control_frequencies_carry_nothing(self):
        for name in ("09_idle_60s_z1.txt", "11_idle_noac_z1.txt"):
            for f in (0.20, 0.30):
                self.assertLess(period_power(self.runs(name), f)[0], 3.0,
                                f"{name} at f={f}")

    def test_no_slot_is_a_consistent_outlier(self):
        """A single failing cylinder would put one slot far below the other
        three. The spread stays a few rpm and no slot runs away."""
        for name in ("09_idle_60s_z1.txt", "11_idle_noac_z1.txt"):
            for r in cylinder_runs(self.cache.setdefault(
                    name, read_log(os.path.join(FIXTURES, name)))[3]):
                got = slot_means(r)
                if got is None or got[3] < 80:
                    continue
                means, spread, se, n, sd_true = got
                self.assertLess(spread, 12.0, name)
                self.assertLess(sd_true, spread, name)   # the bias is real

    def test_the_phase_is_lost_between_runs_so_runs_are_not_pooled(self):
        """Not decoration: pooling them would average four cylinders over a
        random relabelling and delete the effect being looked for."""
        runs = self.runs("18_coldstart_z1.txt", 50.0, 360.0)
        self.assertGreater(len(runs), 5)


class SlotSpreadIsBiased(unittest.TestCase):
    """The plain max-minus-min of four slot means is biased upward by noise.

    This is the trap that would turn a short healthy recording into an
    apparently worse engine than a long sick one, so it is held here rather
    than only warned about in a docstring.
    """

    @staticmethod
    def windowed(seconds, weak_slot=None, weak_rpm=0.0, sigma=3.0, seed=1,
                 hold=4):
        """A synthetic idle in the shape 0x280 really has.

        ⚠ EACH VALUE IS HELD FOR `hold` FRAMES, because that is what the ECU
        does (docs/firmware/can-decoding.md trap 6) and because the window index is what a
        planted per-cylinder effect has to be planted on. Drawing fresh noise
        every FRAME instead makes every frame its own window, which silently
        moves a planted period 4 to period 16 -- that is not hypothetical, it
        is how the first version of this test failed.
        """
        import random
        rnd = random.Random(seed)
        out, w, v = [], -1, 800.0
        for i, (t, _) in enumerate(series(seconds)):
            if i // hold != w:
                w = i // hold
                v = 800.0 + rnd.gauss(0, sigma)
                if weak_slot is not None and w % 4 == weak_slot:
                    v -= weak_rpm
            out.append((t, int(round(v * 4)), 38, 5))
        return out

    def longest(self, gated):
        best = None
        for r in cylinder_runs(gated):
            got = slot_means(r)
            if got is None or got[3] < 80:
                continue
            if best is None or got[3] > best[3]:
                best = got
        return best

    def test_identical_cylinders_still_show_a_spread(self):
        """An engine whose four cylinders are the same, with ordinary noise."""
        got = self.longest(self.windowed(120.0, seed=11))
        self.assertIsNotNone(got, "no run long enough to test")
        means, spread, se, n, sd_true = got
        self.assertGreater(spread, 0.3)      # noise alone makes a spread
        self.assertLess(sd_true, spread)     # and sd_true removes most of it
        self.assertLess(sd_true, 1.0)        # ...leaving nearly nothing

    def test_a_planted_difference_survives_the_correction(self):
        """The other direction: correcting must not delete a real effect."""
        got = self.longest(
            self.windowed(120.0, weak_slot=0, weak_rpm=4.0, seed=3))
        self.assertIsNotNone(got)
        means, spread, se, n, sd_true = got
        self.assertGreater(sd_true, 1.0)
        self.assertEqual(means.index(min(means)), 0)   # and it names the slot



# --- 0x604: what the firmware carries, and its twin in test/test_compute.c ----

CONFIG_H = os.path.join(os.path.dirname(os.path.abspath(__file__)),
                        os.pardir, "src", "config.h")


def _config_defines():
    out = {}
    with open(CONFIG_H, encoding="utf-8") as fh:
        for line in fh:
            parts = line.split()
            if len(parts) >= 3 and parts[0] == "#define":
                out[parts[1]] = parts[2].rstrip("uUlL")
    return out


class TheFirmwareCarriesTheseConstants(unittest.TestCase):
    """src/config.h must hold the frozen constants VERBATIM.

    The frozen-constants tests above stop this file moving; this stops the
    firmware drifting away from it, which would be the same re-basing of every
    reading done from the other side.
    """

    def test_the_grade(self):
        d = _config_defines()
        self.assertEqual(
            (int(d["ROUGH_DEADBAND_RPM"]), int(d["ROUGH_SHIFT"]),
             int(d["ROUGH_OUT_SHIFT"]), int(d["IDLE_ROUGH_100"]),
             int(d["IDLE_INDEX_MAX"])),
            (ROUGH_DEADBAND_RPM, ROUGH_SHIFT, ROUGH_OUT_SHIFT,
             IDLE_ROUGH_100, IDLE_INDEX_MAX))

    def test_the_gate_and_the_settled_idle(self):
        """Proved, not asserted: the gate is the torque rule's two constants."""
        d = _config_defines()
        self.assertEqual(int(d["IDLE_BASE_SHIFT"]), BASE_SHIFT)
        self.assertEqual(int(d["STANDSTILL_MMH"]), GATE_SPEED_MMH)
        self.assertEqual(int(d["THROTTLE_REST"]), GATE_THROTTLE)
        self.assertEqual(
            [int(d[k], 0) for k in (
                "IDLE_TRIP_RPM", "IDLE_OVER_RPM", "IDLE_SETTLE_MS", "IDLE_STAND_MS",
                "IDLE_NO_TARGET", "IDLE_TICK_MS", "IDLE_DROP_RPM", "IDLE_DROP_MS")],
            [IDLE_TRIP_RPM, IDLE_OVER_RPM, IDLE_SETTLE_MS, IDLE_STAND_MS,
             IDLE_NO_TARGET, IDLE_TICK_MS, IDLE_DROP_RPM, IDLE_DROP_MS])

def _engine(t_ms, rpm):
    q4 = int(rpm * 4)
    return Frame(t_ms, 0x280, bytes([0, 0, q4 & 0xFF, q4 >> 8, 0, 38, 0, 0]))


def _coolant(t_ms, raw):
    return Frame(t_ms, 0x288, bytes([0, raw, 0, 0, 0, 0, 0, 0]))


class TheStart(unittest.TestCase):
    """start_fields(), the oracle for the start detector in src/compute.c."""

    def a_start(self, crank_ms, low, stopped_first=True, clt_raw=80):
        frames = [_coolant(0, clt_raw)]
        t = 10
        if stopped_first:
            frames.append(_engine(t, 0))
            t += 10
        t0 = t
        while t < t0 + crank_ms:
            frames.append(_engine(t, 250))
            t += 10
        frames += [_engine(t, 450), _engine(t + 10, low)]
        t += 20
        for k in range(300):
            frames.append(_engine(t + 10 * k, 900))
        return start_fields(frames)

    def test_a_start_seen_from_rest_is_measured(self):
        crank, dip, clt = self.a_start(832, 331)
        self.assertEqual(crank, 832 >> START_CRANK_SHIFT)
        self.assertEqual(dip, 450 - 331)
        self.assertEqual(clt, 12 + 50)          # raw 80 is 12.00 C

    def test_a_start_not_seen_from_rest_is_not_published(self):
        """The one wrong answer that would be believed: a late crank clock."""
        self.assertEqual(self.a_start(832, 331, stopped_first=False),
                         (START_INVALID, START_INVALID, START_INVALID))

    def test_a_coolant_fault_is_not_a_temperature(self):
        self.assertEqual(self.a_start(832, 331, clt_raw=0xFF)[2], START_INVALID)


class HealthAgainstTheFixtures(unittest.TestCase):
    """The twin of test_the_fixtures_grade_exactly_as_the_oracle in
    test/test_compute.c: the same logs, the same running grade and the same
    figure shown at their end (17 leaves before its first figure).
    `replay.py --host-build` checks every other timestamped fixture."""

    WANT = {
        "09_idle_60s_z1.txt":       (72, 110, 255, 255, 255),
        "11_idle_noac_z1.txt":      (35, 51, 255, 255, 255),
        "12_idle_ac_z1.txt":        (23, 32, 255, 255, 255),
        "17_drive_property_z1.txt": (0, 255, 255, 255, 255),
        "18_coldstart_z1.txt":      (85, 126, 38, 141, 66),
        "19_postfix_drive_z1.txt":  (94, 137, 26, 118, 62),
        "24_mafswap_drive_z1.txt":  (54, 79, 27, 0, 77),
    }

    def test_every_log_grades_as_the_firmware_does(self):
        for name, want in self.WANT.items():
            path = os.path.join(FIXTURES, name)
            h = health_summary(path)
            self.assertEqual((h["idle_rough"], h["idle_health"], h["start_crank"],
                              h["start_dip"], h["start_clt"]), want, name)
            f = firmware_summary(path)      # the whole log's walk ends the same
            for key in ("idle_rough", "idle_steps", "idle_health"):
                self.assertEqual(f[key], h[key], (name, key))

    def test_the_two_recorded_cold_starts_are_the_ones_in_the_docs(self):
        """1.24 s against 0.83 s of cranking, 140 against 118 rpm lost: the
        numbers aqyecu's docs/engine-health/open.md (S7) quotes, to the resolution of the byte."""
        cold = health_summary(os.path.join(FIXTURES, "18_coldstart_z1.txt"))
        fixed = health_summary(os.path.join(FIXTURES, "19_postfix_drive_z1.txt"))
        self.assertAlmostEqual(cold["start_crank"] * 0.032, 1.24, delta=0.032)
        self.assertAlmostEqual(fixed["start_crank"] * 0.032, 0.83, delta=0.032)
        self.assertAlmostEqual(cold["start_dip"], 140, delta=1)
        self.assertEqual(fixed["start_dip"], 118)


class Cylinders(unittest.TestCase):
    """0x605: CylTrack is compute.c's oracle, and it has to read as
    cylscan.py reads -- the measurement it was cut down from. cylscan.py is
    aqyecu's since 17/12/2026, and the tests that hold the two together
    (the constants derived from it, the same reading on the captures, warm
    meaning the same oil temperature) went with it:
    `tools/test_idledips_cylscan.py` there."""

    def test_nothing_is_known_before_a_figure(self):
        import idledips as i
        dev, weak, blocks, named = i.cylinders([])
        self.assertEqual(dev, [255, 255, 255, 255])
        self.assertEqual((weak, blocks, named), (255, 0, False))

    def test_no_mark_no_name_and_no_figure(self):
        """Frames exactly 10 ms apart carry no late stroke: a steady idle
        of them, with one cylinder plainly weak, is never named and never
        given a figure -- nothing is sent under a guessed name."""
        import idledips as i
        t = i.CylTrack()
        ms, k = 0, 0
        for n in range(60000):
            ms += 10
            if n % 4 == 0:              # 40 ms a stroke: 750 rpm
                k += 1
            t.frame(ms, 3000 + (0 if k % 4 else -40) + (k % 2), 0)
        self.assertEqual(t.name, i.CYL_NO_NAME)
        self.assertEqual(t.out, [])

    def test_the_late_stroke_is_cylinder_four(self):
        """The same idle with the two frames after one slot's change sent
        late, as the ECU does after cylinder 4's: that slot is 4, the weak
        one -- the slot after it but one -- is cylinder 1 (4, 2, 1, 3)."""
        import idledips as i
        t = i.CylTrack()
        ms, k = 0, 0
        for n in range(60000):
            ms += 10
            late = 0
            if n % 4 == 0:
                k += 1
            if k % 4 == 2 and n % 4 in (1, 2):
                late = 1                # held back, given back by the third
            t.frame(ms + late, 3000 + (0 if k % 4 else -40) + (k % 2), 0)
        self.assertNotEqual(t.name, i.CYL_NO_NAME)
        self.assertTrue(t.out)
        self.assertEqual(t.weak, 1)

    def test_20_ends_at_an_idle_with_a_name(self):
        import idledips as i
        h = i.health_summary(os.path.join(FIXTURES, "20_postfix_final_z1.txt"))
        self.assertEqual(h["cyl_named"], 1)
        self.assertEqual(h["cyl_weak"], 3)
        self.assertGreater(h["cyl2"], h["cyl4"])


class DriveSummary(unittest.TestCase):
    """The drive's warm idles, across every restart of one power-up: the
    idle's length and IdleHealth's mean as 0x609 has them, the rest as 0x606
    had it until version 3.0."""

    def test_the_firmware_carries_these_constants(self):
        import idledips as i
        d = _config_defines()
        self.assertEqual(int(d["HIST_WARM_OIL_C100"]), i.HIST_WARM_OIL_C * 100)
        self.assertEqual(int(d["IDLE_FIRST_STEPS"]), i.IDLE_FIRST_STEPS)

    def test_a_cold_drive_knows_nothing(self):
        import canlog
        import idledips as i
        frames = canlog.parse_file(os.path.join(FIXTURES, "18_coldstart_z1.txt"))
        self.assertEqual(i.drive_summary(frames), (0, 255, 255, 255, 255))

    def test_the_first_drive_on_the_new_gasket(self):
        """`54`: 22.6 minutes of warm idle, cylinder 3 the weakest."""
        import canlog
        import idledips as i
        frames = canlog.parse_file(os.path.join(FIXTURES, "54_8z_first_drive_z1.txt"))
        self.assertEqual(i.drive_summary(frames), (1359, 67, 71, 103, 3))


class TheEcusFrames(unittest.TestCase):
    """The figures from the ECU's own frames 0x6B4 to 0x6B6 -- the twin of
    test/test_compute.c's and test_txframes.c's, on the one capture of the
    frozen set that carries them, in the older 0x6B0 (`reframed()`).
    `replay.py --host-build` holds the two walks to the bit; this pins the
    numbers."""

    def test_the_older_frame_made_into_the_new_ones(self):
        """A cell for a cell, and a capture without it left as it is."""
        import canlog
        import idledips as i
        old = [canlog.Frame(10 * n, 0x6B0, bytes((n & 15,) + {
            0: (1, 2, 3, 4, 0x40, 55, 0), 1: (5, 6, 7, 8, 130, 0xFA, 135),
            2: (11, 13, 14, 12, 1, 0x81, 90), 3: (21, 23, 24, 22, 2, 0x82, 120)}[n & 3]))
            for n in range(40)]
        new = i.reframed(old)
        self.assertEqual({f.can_id for f in new[:2]}, {0x6B4, 0x6B5})
        self.assertEqual(new[0].ts_ms, 30)      # the first with all four pages in
        fast = [f.data for f in new if f.can_id == 0x6B4]
        self.assertEqual((fast[0][0], fast[0][5:]), (3, bytes((90, 2, 0x82))))
        cyls = {f.data[0] & 3: f.data[1:5] for f in new if f.can_id == 0x6B5}
        self.assertEqual(cyls, {0: bytes((1, 2, 21, 11)), 1: bytes((7, 8, 22, 12)),
                                2: bytes((3, 4, 23, 13)), 3: bytes((5, 6, 24, 14))})
        self.assertTrue(all(f.data[0] & 0x80 for f in new if f.can_id == 0x6B5))
        rest = {f.data[0] >> 4: f.data for f in new if f.can_id == 0x6B6}
        self.assertEqual(sorted(rest), list(range(9)))
        self.assertEqual(rest[0][1:6], bytes((5500 & 255, 5500 >> 8,
                                              i.TEL_CAP & 255, i.TEL_CAP >> 8, 120)))
        self.assertEqual((rest[1][1], rest[1][4], rest[1][5]), (130, 0xFA, 135))
        self.assertIs(i.reframed(new), new)

    def test_the_first_drive_with_the_frame(self):
        import canlog
        import idledips as i
        s = i.tel_summary(canlog.parse_file(os.path.join(FIXTURES, "91_wot3tel2b_z1.txt")))
        self.assertEqual((s["tel_knocks"], s["tel_drv_ret"], s["tel_drv_cyl"]), (255, 6, 2))
        self.assertEqual((s["drv_misf"], s["drv_weak_cyl"], s["drv_weak_by"]), (9, 4, 12))
        self.assertEqual(s["drv_misf_all"], 11)
        self.assertEqual(s["tel_seconds"], 2053)

    def test_no_frame_no_figure(self):
        import canlog
        import idledips as i
        s = i.tel_summary(canlog.parse_file(os.path.join(FIXTURES, "54_8z_first_drive_z1.txt")))
        self.assertEqual((s["tel_knocks"], s["drv_misf"], s["drv_misf_all"], s["drv_weak_cyl"]),
                         (255, 255, 255, 255))

    def test_the_shown_roughness_is_the_last_five_seconds(self):
        """0x605 (version 5.1), test_compute.c's twin: the mean of every word
        of the last TEL_SHOW_S seconds; the drive's weakest the seconds' own."""
        import idledips as i
        self.assertEqual(int(_config_defines()["TEL_SHOW_S"]), i.TEL_SHOW_S)
        t = i.TelTrack()

        def second(words):
            for _ in range(25):
                t.rsum = [t.rsum[k] + words[k] for k in range(4)]
                t.rn = [t.rn[k] + 1 for k in range(4)]
                t.fast = t.one = True
            t.second(9000)

        for _ in range(20):
            second((256, 256, 256, 256))
        self.assertEqual(t.rshow[2], 100)
        for k in (1, 2, 3):
            second((256, 256, 768, 256))
            self.assertEqual(t.rough[2], 300)
            self.assertEqual(t.rshow[2], 100 + 200 * k // i.TEL_SHOW_S)
        self.assertEqual(t.dw_sum[2], 20 * 100 + 3 * 300)
        self.assertEqual(t.hist()[2], 3)
        for _ in range(i.TEL_SHOW_S):
            second((256, 256, 256, 256))
        self.assertEqual(t.rshow[2], 100)
        for _ in range(i.TEL_SHOW_S):
            t.second(9000)
            self.assertEqual(t.rough[0], i.TEL_S16_UNKNOWN)
        self.assertEqual(t.rshow[0], i.TEL_S16_UNKNOWN)


class TheEcusOwnKnocks(unittest.TestCase):
    """Knock1 to Knock4 and Knocks (10.0; src/config.h, "the knock frame"):
    test_compute.c's twins on TelTrack."""

    def round(self, t, ref, level=(0, 0, 0, 0)):
        import idledips as i
        for slot, cyl in enumerate((0, 2, 3, 1)):
            d = bytes((i.TEL_PAGE_KNOCK << 4, slot | 0x5C, ref[cyl] & 255, level[cyl] & 255,
                       9, 7, 0, 0))
            t.frame(i.TEL_REST, d, 0, 38, 3200)

    def pedal(self, t, throttle):
        import idledips as i
        for _ in range(i.KNOCK_HOLD_FRAMES):
            t.engine(throttle)

    def test_a_pull_has_the_counts_that_came_in_it_and_the_page_behind(self):
        t = __import__("idledips").TelTrack()
        self.assertEqual(t.knocks, 255)
        self.round(t, (5, 200, 0, 255), (0, 100, 0, 3))     # what stood before
        self.round(t, (5, 209, 0, 255), (0, 100, 0, 3))     # 2 at pulling away
        self.assertEqual((t.kn, t.knocks), ([0, 0, 0, 0], 0))
        self.pedal(t, 218)
        self.round(t, (5, 211, 1, 255), (0, 101, 0, 3))
        self.assertEqual((t.kn, t.knocks), ([0, 3, 1, 0], 4))
        self.pedal(t, 35)
        self.round(t, (5, 211, 1, 256), (0, 101, 0, 3))     # its last, over 255
        self.round(t, (5, 216, 1, 256), (0, 101, 0, 3))     # and no more
        self.assertEqual((t.kn, t.knocks), ([0, 3, 1, 1], 5))
        self.pedal(t, 218)
        self.assertEqual((t.kn, t.knocks), ([0, 0, 0, 0], 5))

    def test_one_count_unheard_is_not_known(self):
        i = __import__("idledips")
        t = i.TelTrack()
        t.frame(i.TEL_REST, bytes((0xB0, 1, 9, 0, 0, 0, 0, 0)), 0, 38, 3200)
        self.assertEqual((t.kprev, t.knocks), ([None, None, 9, None], 255))


class TheMisfiresRunOnTheRoadToo(unittest.TestCase):
    """0x606's window (10.0): every counting second, and known for good from
    the first; DrvMisfIdle the warm idle's alone."""

    def test_it(self):
        i = __import__("idledips")
        t = i.TelTrack()

        def second(count, idle=True, counting=True):
            t.fast = t.one = True
            t.not_idle, t.not_count = not idle, not counting
            t.pend = [0, 0, count, 0]
            t.second(9000)

        second(4, counting=False)
        self.assertEqual(t.misf(2), 255)
        second(1)
        second(3, idle=False)
        self.assertEqual((t.misf(2), t.drv(2), t.warm_misf), (4, 4, 1))
        second(9, counting=False)
        self.assertEqual(t.misf(2), 4)
        for _ in range(i.TEL_WINDOW_S):
            second(0, idle=False)
        self.assertEqual((t.misf(2), t.drv(2)), (0, 4))


def _air_page(reg, word, c5=0x26):
    """A page 2 of 0x6B6: the regulator and the learnt word, counts off nought."""
    r, w = 0x8000 + reg, 0x8000 + word
    return bytes((0x20, r & 255, r >> 8, w & 255, w >> 8, c5, 0, 0))


class TheIdlesAir(unittest.TestCase):
    """A digit of Learn (version 8.0; src/config.h, AIR_*): test_compute.c's
    twins on TelTrack, and the rule through tel_summary()'s own walk."""

    WARM = 8550

    def pages(self, t, n, reg, word, in_gate=True, clt=WARM, c5=0x26):
        import idledips as i
        for _ in range(n):
            t.frame(i.TEL_REST, _air_page(reg, word, c5), 0, 38, 3200, in_gate, clt)

    def test_the_constants_are_config_hs(self):
        import idledips as i
        d = _config_defines()
        self.assertEqual(
            [int(d[k], 0) for k in (
                "AIR_AC", "AIR_ZERO", "AIR_OWN", "AIR_IN", "AIR_OUT", "AIR_WARM_C100", "AIR_WAIT",
                "AIR_IN_PAGES", "AIR_OUT_PAGES", "LEARN_NONE", "LEARN_BAND1",
                "LEARN_TRIM", "LEARN_AIR", "LEARN_LAW")],
            [i.AIR_AC, i.AIR_ZERO, i.AIR_OWN, i.AIR_IN, i.AIR_OUT, i.AIR_WARM_C100, i.AIR_WAIT,
             i.AIR_IN_PAGES, i.AIR_OUT_PAGES, i.LEARN_NONE, i.LEARN_BAND1,
             i.LEARN_TRIM, i.LEARN_AIR, i.LEARN_LAW])
        self.assertEqual(int(d["TEL_PAGE_IDLE"], 0), i.TEL_PAGE_IDLE << 4)
        self.assertEqual(int(d["TEL_PAGE_KNOCK"], 0), i.TEL_PAGE_KNOCK << 4)
        # one byte counts the wait and the longest run
        self.assertLess(i.AIR_WAIT + i.AIR_OUT_PAGES, 256)

    def test_learnt_until_an_idle_says_not(self):
        import idledips as i
        t = i.TelTrack()
        self.assertEqual(t.learn(), 1211)
        self.pages(t, 300, -3000, 0, in_gate=False)         # driving, stopped
        self.pages(t, 300, -3000, 0, c5=0x67)               # the A/C asked for
        self.pages(t, 300, -3000, -512, clt=self.WARM - 75)  # cold
        self.pages(t, 300, -3000, -512, clt=None)
        self.assertFalse(t.air_short)
        self.pages(t, i.AIR_OUT_PAGES - 1, -3000, -512)
        self.assertFalse(t.air_short)
        self.pages(t, 1, -3000, -512)
        self.assertTrue(t.air_short)
        self.assertEqual(t.learn(), 1111)
        t.sec_flags = i.FLAG_BAND1
        self.assertEqual((t.learn(), t.learn(trim=True)), (2111, 2121))
        t.air_short = False
        self.assertEqual((t.learn(trim=True), t.learn(trim=True, law=True)), (2221, 2222))

    def test_a_word_never_learnt_at_the_idles_second_page(self):
        import idledips as i
        t = i.TelTrack()
        for _ in range(50):                                 # idles of one page
            self.pages(t, 1, 0, 0, clt=None)
            self.pages(t, 1, 0, 0, c5=0x67)
        self.assertFalse(t.air_short)
        self.pages(t, 1, 0, 0, clt=None)
        self.assertFalse(t.air_short)
        self.pages(t, 1, 0, 0, clt=None)
        self.assertTrue(t.air_short)
        self.pages(t, 600, 0, 0, clt=None)                  # at nought, but cold
        self.assertTrue(t.air_short)

    def test_a_word_of_a_writes_own_is_borne_out_by_an_idle(self):
        """0x7800, what a write of release 18 or later leaves (10.0): not learnt
        at the second page, learnt after its ten seconds though it never
        moved, and no news to this key's later idles."""
        import idledips as i
        for word in (0, i.AIR_OWN - i.AIR_ZERO):
            t = i.TelTrack()
            self.pages(t, 1, 0, word)
            self.assertFalse(t.air_short)
            self.pages(t, i.AIR_WAIT + i.AIR_IN_PAGES - 2, 0, word)
            self.assertTrue(t.air_short)
            self.pages(t, 1, 0, word)
            self.assertFalse(t.air_short)
            self.pages(t, 5, 0, word, in_gate=False)
            self.pages(t, 5, 0, word)
            self.assertFalse(t.air_short)
        t = i.TelTrack()
        self.pages(t, 5, 0, i.AIR_OWN - i.AIR_ZERO + 1)
        self.assertFalse(t.air_short)

    def test_learnt_after_ten_seconds_at_nought(self):
        import idledips as i
        first = i.AIR_WAIT + 1
        for reg in (0, i.AIR_IN, -i.AIR_IN):
            t = i.TelTrack()
            t.air_short = True
            self.pages(t, first + i.AIR_IN_PAGES - 2, reg, -1024)
            self.assertTrue(t.air_short)
            self.pages(t, 1, reg, -1024)
            self.assertFalse(t.air_short)
        for reg in (i.AIR_IN + 1, -i.AIR_IN - 1, 3000, -3000, 32767, -32768):
            t = i.TelTrack()
            t.air_short = True
            self.pages(t, 600, reg, -1024)
            self.assertTrue(t.air_short)
        t = i.TelTrack()
        t.air_short = True
        self.pages(t, first + i.AIR_IN_PAGES - 2, 100, -1024)
        self.pages(t, 1, 371, -1024)                        # one page outside
        self.pages(t, i.AIR_IN_PAGES - 1, 100, -1024)
        self.assertTrue(t.air_short)
        self.pages(t, 1, 100, -1024, clt=self.WARM - 75)    # a cold one
        self.pages(t, i.AIR_IN_PAGES - 1, 100, -1024)
        self.assertTrue(t.air_short)
        self.pages(t, 1, 100, -1024, in_gate=False)         # the idle left
        self.pages(t, first + i.AIR_IN_PAGES - 2, 100, -1024)
        self.assertTrue(t.air_short)
        self.pages(t, 1, 100, -1024)
        self.assertFalse(t.air_short)

    def test_not_learnt_after_a_minute_far_under(self):
        import idledips as i
        first = i.AIR_WAIT + 1
        t = i.TelTrack()
        self.pages(t, first + i.AIR_OUT_PAGES - 2, -i.AIR_OUT - 1, -1024)
        self.assertFalse(t.air_short)
        self.pages(t, 1, -i.AIR_OUT - 1, -1024)
        self.assertTrue(t.air_short)
        t = i.TelTrack()
        self.pages(t, 1000, -i.AIR_OUT, -1024)              # at it: no
        self.pages(t, 1000, 6000, -1024)                    # a load
        self.pages(t, 1000, 32767, -1024)
        self.assertFalse(t.air_short)
        self.pages(t, i.AIR_OUT_PAGES - 1, -2000, -1024)
        self.pages(t, 1, -900, -1024)                       # a page back inside
        self.pages(t, i.AIR_OUT_PAGES - 1, -2000, -1024)
        self.assertFalse(t.air_short)
        self.pages(t, 1, -2000, -1024)
        self.assertTrue(t.air_short)
        self.pages(t, 1000, -2000, -1024)                   # and it does not flicker
        self.assertTrue(t.air_short)

    def test_through_the_summarys_own_walk(self):
        """0x280, 0x1A0 and 0x288 make the gate and the coolant, as the
        converter has them: a word never learnt at a standing idle, and the
        same pages while the car rolls."""
        import canlog
        import idledips as i

        def log(speed_raw):
            out = []
            for k in range(400):
                ts = 1000 + 480 * k
                out.append(Frame(ts, 0x1A0, bytes((0, 0x40, speed_raw & 255, speed_raw >> 8,
                                                   0, 0, 0, 0))))
                out.append(_coolant(ts, 178))
                out.append(_engine(ts, 800))
                out.append(Frame(ts, 0x6B6, _air_page(-2400, 0)))
            return out

        self.assertEqual(i.tel_summary(log(1))["air_learnt"], 0)
        self.assertEqual(i.tel_summary(log(2000))["air_learnt"], 1)
        s = i.tel_summary(canlog.parse_file(os.path.join(FIXTURES, "91_wot3tel2b_z1.txt")))
        self.assertEqual(s["air_learnt"], 1)                # no page 2: never said

