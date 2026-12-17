"""pairscan.py, scatterscan.py and the reading of a stop cylscan cannot name.

The pairs 1/4 and 2/3 come from the crank wheel's halves on the overrun
before a stop (`pairscan.py`); the figures pinned here are the ones
`docs/engine-health/plan.md`, *`fuel34`*, and `changecheck.py`'s rows quote.
"""
import contextlib
import io
import math
import os
import sys
import unittest

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import changecheck  # noqa: E402
import cylscan  # noqa: E402
import pairscan  # noqa: E402
import scatterscan  # noqa: E402
import swellscan  # noqa: E402

FIXTURES = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..",
                        "test", "fixtures")


def _path(name):
    return os.path.join(FIXTURES, name)


class Fuel3(unittest.TestCase):
    """`76`: the weak cylinder in pair 1/4, pair 2/3 calm (3 fed)."""

    @classmethod
    def setUpClass(cls):
        cls.data = cylscan.read(_path("76_fuel3_z1.txt"))

    def test_rates(self):
        r = pairscan.rates(self.data)
        self.assertAlmostEqual(r["1/4"], 1000.0 * 230 / 19530)
        self.assertAlmostEqual(r["2/3"], 1000.0 * 29 / 19529)
        self.assertTrue(r["settled"])

    def test_the_pairs_hold_cylscans_names_here(self):
        # 76's stop is named (the strongest slot 2.2 rpm clear): cylscan's 1
        # and 4 fall on the wheel's 1/4 half, whichever of the pair is which
        run = pairscan.longest_stop(self.data)
        x, y, lo, hi = pairscan.interval(run)
        a, b, e, _ = pairscan.coast_events(self.data, x, y)
        signs = pairscan.phase_signs(run, e, b, x, y, lo, hi,
                                     *pairscan.SETTINGS[0])[0]
        for q in range(4):
            self.assertEqual(signs[q], run.cyl(q) in (1, 4))

    def test_no_overrun_is_unreadable_not_an_exit(self):
        data = dict(self.data, fuel=self.data["fuel"][:1])
        with self.assertRaises(pairscan.Unreadable):
            pairscan.rates(data)


class Fuel134(unittest.TestCase):
    """`79`: the warm stop ends in the owner's cut of injector 4, which
    names it (`cylscan.KNOWN_CUTS`); pair 1/4 calm, pair 2/3 not."""

    @classmethod
    def setUpClass(cls):
        cls.data = cylscan.read(_path("79_fuel134_z1.txt"))

    def test_the_stop_is_refused_whole_and_read_up_to_the_cut(self):
        with self.assertRaises(pairscan.Unreadable):
            pairscan.rates(self.data)
        r = pairscan.rates(self.data, before_cut=True)
        self.assertAlmostEqual(r["1/4"], 1.45, delta=0.01)
        self.assertAlmostEqual(r["2/3"], 5.50, delta=0.01)

    def test_the_wheels_pairs_agree_with_the_cuts_names(self):
        run = pairscan.longest_stop(self.data)
        self.assertTrue(run.by_cut)
        x, y, lo, hi = pairscan.interval(run, 0.0, 1710.0)
        a, b, e, _ = pairscan.coast_events(self.data, x, y)
        signs = pairscan.phase_signs(run, e, b, x, y, lo, hi,
                                     *pairscan.SETTINGS[0])[0]
        for q in range(4):
            self.assertEqual(signs[q], run.cyl(q) in (1, 4))


    def test_the_cuts_names_give_the_wheels_figures(self):
        r = pairscan.rates_by_cut(self.data)
        self.assertAlmostEqual(r["1/4"], 1.45, delta=0.01)
        self.assertAlmostEqual(r["2/3"], 5.50, delta=0.01)


class Fuel134b(unittest.TestCase):
    """`80`: the warm stop has no clean overrun before it, so the wheel
    cannot read it; the cut of 4 at its end names it, and the pairs come
    from the names (pair 1/4 under 3, pair 2/3 over 4)."""

    @classmethod
    def setUpClass(cls):
        cls.data = cylscan.read(_path("80_fuel134b_z1.txt"))

    def test_the_wheel_cannot_read_the_stop(self):
        with self.assertRaises(pairscan.Unreadable):
            pairscan.rates(self.data, before_cut=True)

    def test_the_pairs_by_the_cuts_names(self):
        self.assertTrue(pairscan.longest_stop(self.data).by_cut)
        r = pairscan.rates_by_cut(self.data)
        self.assertAlmostEqual(r["1/4"], 1.82, delta=0.01)
        self.assertAlmostEqual(r["2/3"], 4.92, delta=0.01)
        part = changecheck.pair_part(self.data)
        self.assertNotIn("pairs_settled", part)
        self.assertAlmostEqual(part["weak23"], r["2/3"])

    def test_a_stop_named_by_no_cut_is_unreadable(self):
        data = cylscan.read(_path("76_fuel3_z1.txt"))
        with self.assertRaises(pairscan.Unreadable):
            pairscan.rates_by_cut(data)


class Calibration(unittest.TestCase):
    """The owner's injector cuts in `31` sit on the 1/4 half."""

    def test_the_cuts_agree(self):
        data = cylscan.read(_path("31_step4_drive_z1.txt"))
        with contextlib.redirect_stdout(io.StringIO()):
            results = pairscan.run_cal(data, pairscan.CAL["31"])
        self.assertEqual(len(set(results)), 1)
        self.assertEqual(len(results), len(pairscan.SETTINGS))


class Scatter(unittest.TestCase):

    def test_76_as_the_review_read_it(self):
        out = io.StringIO()
        with contextlib.redirect_stdout(out):
            scatterscan.single(scatterscan.FIXTURES / "76_fuel3_z1.txt")
        self.assertIn("half minutes used 48/48", out.getvalue())
        self.assertIn("named 1, 2, 3, 4 and all   3.66   3.25   2.82   4.22"
                      "   3.53", out.getvalue())


class Unnamed(unittest.TestCase):
    """`77`: an image that moves the fuel factor, with neither a cut nor
    a log of 202 — nothing in it is named (`cylscan.RULE_UNTIL`; until
    the audit's A011.1 the short stops around its 25-minute warm stop
    were, by the strongest slot), and it is read for what needs no
    names."""

    @classmethod
    def setUpClass(cls):
        cls.named = swellscan.Capture(_path("77_fuel13_z1.txt"))
        cls.all = swellscan.Capture(_path("77_fuel13_z1.txt"), unnamed=True)

    def test_nothing_is_named_and_the_long_stop_is_kept_when_asked(self):
        longest = max(r.T[-1] - r.T[0] for r in self.all.runs)
        self.assertGreater(longest, 1400.0)
        self.assertFalse(any(r.named for r in self.all.runs))
        self.assertEqual(len(self.named.runs), 0)

    def test_no_figure_by_name_is_read(self):
        f = swellscan.floors(swellscan.floor_rows(swellscan.stops(self.all)))
        self.assertGreater(f["minutes"], 20.0)
        self.assertEqual(f["named_minutes"], 0.0)
        self.assertIsNone(
            swellscan.floors(swellscan.floor_rows(swellscan.stops(self.named))))
        for k in ("d1", "d3", "d4", "d2", "floor_share", "weak3"):
            self.assertTrue(math.isnan(f[k]), msg=k)
        self.assertFalse(math.isnan(f["weak_all"]))
        self.assertFalse(math.isnan(f["grade"]))

    def test_changecheck_writes_no_figure_by_name(self):
        # changecheck.NAMED_SHARE: 3.5 named minutes of 28 would read the
        # short stops around the long one as the drive's
        out = changecheck.idle_part(self.all)
        self.assertGreater(out["idle_min"], 20.0)
        self.assertIn("weak_all", out)
        for k in changecheck.BY_NAME:
            self.assertNotIn(k, out)


if __name__ == "__main__":
    unittest.main()
