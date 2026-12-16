"""altfactor.py: the load field's top is the cap, and the factor rebuilt from it."""
import io
import os
import unittest

import loadaxis
from altfactor import (DIRECT_TOL, Maps, Sample, a6_of, clipped, curve,
                       direct_errors, direct_windows, factor, read, report,
                       steady, surface)

HERE = os.path.dirname(os.path.abspath(__file__))
VCDS = os.path.join(HERE, "..", "test", "fixtures", "vcds")
LOW = os.path.join(VCDS, "vcds-first1-014-001-003.csv")          # every pull low
# `19`, the morning of 24/9: still the old air mass meter (changed that
# afternoon, `idle-log.md`), the original throttle body -- none on the cap
HIGH = os.path.join(VCDS, "vcds-postfix-drive-003-014.csv")

# A made-up cap, model and window: no figure of the ECU's own.
FLAT = Maps(cap=((25, 100), (90, 180), [[200, 200], [200, 200]]),
            model=((25, 100), (10, 180), [[40, 150], [40, 150]]),
            up=((25, 100), (0, 180)), lo=((25, 100), (180, 60)))


class Tables(unittest.TestCase):
    def test_a_curve_holds_its_ends_and_interpolates(self):
        self.assertEqual(curve((10, 20), (100, 200), 0), 100)
        self.assertEqual(curve((10, 20), (100, 200), 15), 150)
        self.assertEqual(curve((10, 20), (100, 200), 99), 200)

    def test_a_surface_interpolates_both_ways(self):
        rows = [[0, 10], [20, 30]]
        self.assertEqual(surface((0, 10), (0, 10), rows, 5, 5), 15)
        self.assertEqual(surface((0, 10), (0, 10), rows, -1, 99), 10)

    def test_the_window_lies_between_the_two_curves(self):
        self.assertFalse(FLAT.in_window(1000, 100))      # lower 180, upper 0
        self.assertTrue(FLAT.in_window(4000, 100))       # lower 60, upper 180
        self.assertFalse(FLAT.in_window(4000, 50))


class Field(unittest.TestCase):
    def test_only_the_top_code_is_the_cap(self):
        self.assertTrue(clipped(99.5))        # 255
        self.assertFalse(clipped(99.1))       # 254
        self.assertFalse(clipped(79.6))

    def test_a_sample_on_the_cap_gives_the_factor_from_its_air(self):
        # 480 mg a stroke at 4,000 rpm is 64 g/s; A6 130.2 over a cap of 200
        s = Sample(0, 4000, 64.0, 88.0, 99.5)
        self.assertAlmostEqual(a6_of(64.0, 4000), 130.18, places=2)
        self.assertAlmostEqual(factor(s, FLAT), 0.651, places=3)

    def test_a_sample_under_the_cap_gives_it_from_the_field(self):
        # the same air shown as 80 %: D = 99.84 x A6 / 80
        s = Sample(0, 4000, 64.0, 88.0, 80.0)
        self.assertAlmostEqual(factor(s, FLAT), 99.84 * 130.18 / 80 / 200, places=3)

    def test_steady_drops_a_moving_throttle(self):
        ss = [Sample(i, 3000, 30.0, t, 50.0) for i, t in enumerate((20, 20, 20, 30, 30))]
        self.assertEqual([s.t for s in steady(ss)], [1])


def _row(t, a6, cap=200.0, alt=-35.2, iat=30.0, rpm=3000.0, throttle=30.0):
    """A 006 row with 003 beside it, as the ECU would show `a6` under FLAT's
    cap: D = cap x C00D / 128 x D0D5 / 128, the field floor(256 x A6 / D)."""
    own = (loadaxis.c00d_of(alt) * loadaxis.d0d5(loadaxis.t9a_of(iat)[0])
           / 128.0 ** 2)
    code = min(int(256 * a6 / (cap * own)), 255)
    air = (a6 - 0.24) / 0.2707 * rpm / 30000.0
    return loadaxis.Sample(t, rpm, code * 0.39, iat, alt, rpm, air, throttle, 10.0)


class Direct(unittest.TestCase):
    """The rebuild against 006.4 and 006.3 (the audit's A008.5)."""

    def test_the_rebuild_meets_the_ecus_own_value(self):
        errs = direct_errors([_row(t, 60) for t in range(5)], FLAT)
        self.assertEqual(len(errs), 5)
        for _, e, _ in errs:
            self.assertLess(abs(e), DIRECT_TOL / 2)
        # the first and the last have no neighbour on one side
        self.assertEqual([h for _, _, h in errs], [False, True, True, True, False])

    def test_a_wrong_cap_shows_in_every_sample(self):
        # the ECU capping at 250 where the map read says 200: D a quarter up
        errs = direct_errors([_row(t, 60, cap=250.0) for t in range(5)], FLAT)
        for _, e, _ in errs:
            self.assertGreater(e, 0.1)

    def test_rows_on_the_cap_or_without_003_are_left_out(self):
        rows = [_row(0, 60), _row(1, 200), _row(2, 60)._replace(air=None),
                _row(3, 60)._replace(rpm3=400.0)]
        self.assertTrue(clipped(rows[1].load))
        self.assertEqual([t for t, _, _ in direct_errors(rows, FLAT)], [0])

    def test_a_moving_throttle_is_not_steady(self):
        rows = [_row(t, 60, throttle=30.0 + 5 * t) for t in range(5)]
        self.assertFalse(any(h for _, _, h in direct_errors(rows, FLAT)))

    def test_a_window_is_the_median_of_its_steady_samples(self):
        errs = ([(t, 0.01, True) for t in range(0, 30)]
                + [(t, 0.50, False) for t in range(30, 60)]       # not steady
                + [(60 + t, 0.03, True) for t in range(5)])       # too few
        self.assertEqual(direct_windows(errs, width=60.0, least=20),
                         [(0.0, 30, 0.01)])


class Logs(unittest.TestCase):
    def test_a_low_drive_sits_on_the_cap_at_full_throttle(self):
        wot = [s for s in read(LOW) if s.throttle >= 80 and 2500 <= s.rpm <= 5300]
        self.assertGreater(len(wot), 40)
        self.assertGreater(sum(clipped(s.load) for s in wot) / len(wot), 0.9)

    def test_the_drive_of_24_9_on_the_old_meter_never_reached_it(self):
        # named "the first drive on the new meter" until the audit's A008.4:
        # `19` was driven before the meter was changed
        wot = [s for s in read(HIGH) if s.throttle >= 80 and 2500 <= s.rpm <= 5300]
        self.assertGreater(len(wot), 50)
        self.assertEqual(sum(clipped(s.load) for s in wot), 0)
        self.assertLess(max(s.load for s in wot), 90)

    def test_the_report_needs_no_image_for_the_caps_share(self):
        out = io.StringIO()
        report(LOW, None, out)
        self.assertIn("on the cap", out.getvalue())
        self.assertNotIn("factor", out.getvalue())


if __name__ == "__main__":
    unittest.main()
