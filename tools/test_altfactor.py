"""altfactor.py: the load field's top is the cap, and the factor rebuilt from it."""
import io
import os
import unittest

import loadaxis
import altfactor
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


# A made-up model for the fit: three speeds, ten columns, rising with the
# throttle; a window open from 20 to 60 degrees at every speed.
FIT_COLS = (7, 12, 23, 35, 46, 69, 81, 92, 104, 185)
FIT = Maps(cap=((25, 100), (90, 180), [[250, 250], [250, 250]]),
           model=((25, 62, 100), FIT_COLS,
                  [[26, 30, 40, 58, 80, 112, 122, 127, 130, 140],
                   [26, 28, 36, 50, 70, 108, 120, 126, 130, 138],
                   [26, 27, 30, 40, 56, 96, 114, 125, 132, 140]]),
           up=((25, 100), (138, 138)), lo=((25, 100), (46, 46)))
#: The misread the samples are made with: a column -> the model's own B9.
TRUE = {35: 33, 46: 39, 69: 48, 81: 63, 92: 88}


def _misread(b9):
    cols = list(FIT_COLS)
    return curve(cols, [TRUE.get(c, c) for c in cols], b9)


def _fit_samples(term=None, rpms=(1800, 2400, 3000, 3600), scale=1.0):
    """Steady triples at every speed and throttle: the air the model holds
    at the misread angle, at the reference factor."""
    out, t = [], 0.0
    for rpm in rpms:
        for b9 in range(20, 100, 2):
            a6 = (FIT.model(rpm, _misread(b9)) * (term or altfactor.AIR_TERM)
                  * altfactor.REFERENCE * scale)
            air = (a6 - altfactor.A6_ICPT) / altfactor.A6_SLOPE * rpm / 30000.0
            for _ in range(3):
                out.append(Sample(t, rpm, air, b9 * altfactor.THROTTLE_DEG, 60.0, term))
                t += 0.9
    return out


class Fit(unittest.TestCase):
    def test_the_curve_the_samples_were_made_with_comes_back(self):
        remap, count = altfactor.fit_remap(
            altfactor.fit_points(_fit_samples()), FIT)
        for col, true in TRUE.items():
            self.assertAlmostEqual(remap[col], true, delta=1.0, msg=col)
            self.assertGreaterEqual(count[col], altfactor.FIT_MIN_N)
        self.assertAlmostEqual(remap[23], 23, delta=1.0)    # no misread there
        self.assertNotIn(7, remap)                          # the ends are held
        self.assertNotIn(185, remap)

    def test_a_logs_own_intake_air_term_is_used(self):
        # the same air read with 006's term gives the same curve as the
        # default does for a log without it
        a = altfactor.fit_remap(altfactor.fit_points(_fit_samples(term=0.95)), FIT)[0]
        b = altfactor.fit_remap(altfactor.fit_points(_fit_samples()), FIT)[0]
        for col in TRUE:
            self.assertAlmostEqual(a[col], b[col], places=6)

    def test_samples_near_the_cap_and_unsteady_ones_are_left_out(self):
        ss = _fit_samples()
        near = [s._replace(load=97.0) for s in ss]
        self.assertEqual(altfactor.fit_points(near), [])
        absurd = [s._replace(air=s.air * 20) for s in ss]     # no byte holds it
        self.assertEqual(altfactor.fit_points(absurd), [])
        moving = [s._replace(throttle=s.throttle + 3 * (i % 2))
                  for i, s in enumerate(ss)]
        self.assertEqual(altfactor.fit_points(moving), [])

    def test_too_few_samples_leave_a_column_alone(self):
        few = [p for p in altfactor.fit_points(_fit_samples()) if p[1] < 40]
        remap, _ = altfactor.fit_remap(few, FIT)
        self.assertNotIn(81, remap)
        self.assertNotIn(92, remap)

    def test_the_fitted_model_holds_the_air_in_every_cell_and_bin(self):
        ss = _fit_samples()
        new = altfactor.remapped(FIT, TRUE)
        self.assertEqual(new.model_t[2][1][3:8], [48, 57, 73, 98, 124])
        before = altfactor.cell_table(altfactor.fit_points(ss), FIT)
        after = altfactor.cell_table(altfactor.fit_points(ss), new)
        self.assertLess(min(m for m, _ in before.values()), 0.75)
        for cell, (m, n) in after.items():
            self.assertAlmostEqual(m, 1.0, delta=0.04, msg=cell)
        old, fit = altfactor.settled(ss, FIT), altfactor.settled(ss, new)
        self.assertLess(old[(25, 35)][0], 0.75)
        for b, (f, n) in fit.items():
            self.assertAlmostEqual(f, altfactor.REFERENCE, delta=0.04, msg=b)

    def test_the_settled_factor_follows_the_air(self):
        new = altfactor.remapped(FIT, TRUE)
        thin = altfactor.settled(_fit_samples(scale=0.9), new)
        self.assertAlmostEqual(thin[(25, 35)][0], 0.9 * altfactor.REFERENCE,
                               delta=0.04)

    def test_a_headers_day_is_read_and_a_strange_one_is_none(self):
        self.assertEqual(altfactor.log_date(LOW).year, 2026)
        self.assertGreaterEqual(altfactor.log_date(LOW), altfactor.BODY_SINCE)
        self.assertLess(altfactor.log_date(HIGH), altfactor.BODY_SINCE)
        self.assertIsNone(altfactor.log_date(__file__))

    def test_the_report_fits_only_logs_since_the_body(self):
        out = io.StringIO()
        altfactor.report_fit([HIGH, LOW], FIT, out=out)
        self.assertIn("1 logs since 03/10/2026", out.getvalue())
        self.assertIn("1 before it or undated", out.getvalue())
        self.assertIn("THROTTLE_REMAP", out.getvalue())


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


class Check(unittest.TestCase):
    """Each drive against the recipe's curve (the audit's A009.1)."""
    NEW = altfactor.remapped(FIT, TRUE)

    def test_a_drive_the_curve_holds_fits(self):
        self.assertEqual(altfactor.check_drive([_fit_samples()], self.NEW)[0], "fits")

    def test_air_the_curve_does_not_hold_does_not_fit(self):
        self.assertEqual(altfactor.check_drive([_fit_samples(scale=0.85)],
                                               self.NEW)[0], "does not fit")

    def test_a_drive_without_the_window_is_insufficient(self):
        ss = [s for s in _fit_samples() if s.throttle < 18]
        verdict, cells, bins, _ = altfactor.check_drive([ss], self.NEW)
        self.assertEqual((verdict, bins), ("insufficient evidence", {}))
        self.assertTrue(cells)
        self.assertEqual(altfactor.check_drive([], self.NEW)[0],
                         "insufficient evidence")

    def test_samples_under_ten_degrees_do_not_reach_the_10_degree_cell(self):
        # column 23 is 9.98 degrees: samples at 9.5 fall in its cell
        low = [Sample(t, 3000.0, 4.0, 9.5, 20.0) for t in range(12)]
        _, cells, _, everything = altfactor.check_drive([low], self.NEW)
        self.assertEqual(cells, {})
        self.assertEqual(len(everything), 1)

    def test_the_parts_of_a_log_are_one_drive(self):
        self.assertEqual(
            {k: len(v) for k, v in altfactor.drives(
                ["a/x-014-033-003.csv", "a/x-014-033-003-2.csv", "a/y.csv"]).items()},
            {"x-014-033-003": 2, "y": 1})

    def test_a_held_out_name_no_log_has_is_refused(self):
        with self.assertRaises(SystemExit):
            altfactor.report_fit([LOW], FIT, hold=["nosuchdrive"], out=io.StringIO())


class Logs(unittest.TestCase):
    def test_a_reconnected_log_is_read_by_each_sections_own_header(self):
        # 001/003/014, then 014/001/003 (the audit's A009.2)
        ss = read(os.path.join(VCDS, "vcds-s18-home-014-001-003.csv"))
        self.assertEqual({s.section for s in ss if s.section}, {1})
        self.assertEqual(sum(a6_of(s.air, s.rpm) > altfactor.A6_MAX for s in ss), 0)
        self.assertGreater(len(altfactor.fit_points(ss)), 700)

    def test_steadiness_does_not_reach_across_a_reconnect(self):
        ss = [Sample(i, 3000, 30.0, 20.0, 50.0, None, i // 3) for i in range(6)]
        self.assertEqual([s.t for s in steady(ss)], [1, 4])

    def test_the_intake_term_is_read_beside_014s_load(self):
        ss = read(os.path.join(VCDS, "vcds-alt1-014-006-003.csv"))
        self.assertTrue(all(s.term is not None for s in ss))
        self.assertGreater(len({s.term for s in ss}), 2)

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
