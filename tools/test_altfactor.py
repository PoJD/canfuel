"""altfactor.py: the load field's top is the cap, and the factor rebuilt from it."""
import io
import os
import unittest

from altfactor import (Maps, Sample, a6_of, clipped, curve, factor, read,
                       report, steady, surface)

HERE = os.path.dirname(os.path.abspath(__file__))
VCDS = os.path.join(HERE, "..", "test", "fixtures", "vcds")
LOW = os.path.join(VCDS, "vcds-first1-014-001-003.csv")          # every pull low
HIGH = os.path.join(VCDS, "vcds-postfix-drive-003-014.csv")      # 24/9, none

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


class Logs(unittest.TestCase):
    def test_a_low_drive_sits_on_the_cap_at_full_throttle(self):
        wot = [s for s in read(LOW) if s.throttle >= 80 and 2500 <= s.rpm <= 5300]
        self.assertGreater(len(wot), 40)
        self.assertGreater(sum(clipped(s.load) for s in wot) / len(wot), 0.9)

    def test_the_first_drive_on_the_new_meter_never_reached_it(self):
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
