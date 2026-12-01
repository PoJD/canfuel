#!/usr/bin/env python3
"""Tests for weakcontext.py -- around a weak stroke, by cylinder.

What is held:

- the small pieces: A/C intervals, the means and standard errors, a log
  header's clock
- on a real warm stop (`49`): every moment is warm, A/C-off standing idle
  inside its run; most weak strokes are 3's; the controls do not dip; the
  weak stroke shows where it is put, and the strokes after it are the
  ECU's catch
- the coupling the reading in open.md rests on: a stroke shares its loss
  with the slot before (k = 1 positive) and is weaker three to five
  strokes after a strong one on every cylinder (k = 4 negative)
- the logs of `49` are set where test/fixtures/README.md has them: the
  drive on engine speed, the standing stop by its header and the trim; a
  trim started two seconds out comes back
"""

from __future__ import annotations

import fixturecache  # noqa: F401 -- before any canlog import; see its docstring
import os
import unittest

import cutscan
import cylscan
import weakcontext as w
from idledips import FIXTURES


class PiecesTest(unittest.TestCase):

    def test_intervals(self):
        pairs = [(0.0, False), (1.0, True), (2.0, True), (3.0, False), (5.0, True)]
        self.assertEqual(w._intervals(pairs), [(1.0, 3.0), (5.0, float("inf"))])

    def test_acc(self):
        a = w.Acc(2)
        for v in ([1.0, None], [3.0, 2.0], [5.0, None]):
            a.add(v)
        self.assertEqual(a.events, 3)
        self.assertAlmostEqual(a.mean(0), 3.0)
        self.assertAlmostEqual(a.se(0), 2.0 / 3 ** 0.5)
        self.assertAlmostEqual(a.mean(1), 2.0)
        self.assertIsNone(a.se(1))

    def test_detrended(self):
        pts = [(float(t), 10.0 + (1.0 if t % 2 else -1.0)) for t in range(30)]
        d = w.detrended(pts, span=5.0)
        self.assertAlmostEqual(sum(v for _, v in d[5:25]) / 20, 0.0, places=1)
        self.assertGreater(d[11][1], 0.5)
        self.assertLess(d[12][1], -0.5)

    def test_phase_bins_and_figures(self):
        # the controller -2 % at even seconds, +2 % at odd; 3 weak only on the lean ones
        pts = [(float(t), -2.0 if t % 2 == 0 else 2.0) for t in range(400)]
        strokes = []
        for t in range(400):
            for j in range(80):
                cyl = (1, 3, 4, 2)[j % 4]
                weak = cyl == 3 and t % 2 == 0 and j % 8 == 1
                strokes.append((t + 0.001 * j, cyl, -20.0 if weak else 0.5 * (-1) ** j))
        bins = w.phase_bins(strokes, pts)
        self.assertFalse(bins["middle"])
        f = w.phase_figures(bins)
        self.assertGreater(f["lean"][1], 100.0)
        self.assertEqual(f["rich"][1], 0.0)
        self.assertEqual(f["lean"][2], 0.0)
        # a stroke farther than the tolerance from every sample is left out
        self.assertEqual(sum(map(len, w.phase_bins([(0.5, 3, 0.0)], pts).values())), 0)

    def test_header_clock(self):
        p = os.path.join(w.VCDS_DIR, "vcds-step6q-stop-003.csv")
        self.assertEqual(w.header_clock(p), 17 * 3600 + 12 * 60 + 46)


class RealStopTest(unittest.TestCase):

    @classmethod
    def setUpClass(cls):
        cls.cap = w.Capture(os.path.join(FIXTURES, "49_warm_drive_z1.txt"))

    def test_moments_are_warm_standing_idle(self):
        cap = self.cap
        m = cap.moments()
        self.assertGreater(len(m), 10000)
        for t, cyl, e, run, i in m[::97]:
            self.assertGreaterEqual(cap.oil.at(t), cylscan.WARM_OIL_C)
            self.assertFalse(cap.ac_between(t - w.PRE_S, t + w.POST_S))
            self.assertLessEqual(run.T[0], t - w.PRE_S)
            self.assertGreaterEqual(run.T[-1], t + w.POST_S)
            self.assertEqual(run.cyl(i), cyl)

    def test_most_weak_strokes_are_3s(self):
        by = {}
        for x in self.cap.weak():
            by[x[1]] = by.get(x[1], 0) + 1
        self.assertEqual(max(by, key=by.get), 3)
        self.assertGreater(by[3] / sum(by.values()), 0.4)

    def test_profiles(self):
        acc = w.bus_profiles([self.cap])
        ctl = acc["control"]["speed rpm"]
        for k in range(len(w.OFFSETS)):
            self.assertLess(abs(ctl.mean(k)), 1.5)
        k = w.OFFSETS.index(0.1)
        self.assertLess(acc["3"]["speed rpm"].mean(k) - ctl.mean(k), -5.0)
        st = w.stroke_profiles([self.cap])["3"]
        self.assertLessEqual(st.mean(w.STROKE_K), -cylscan.WEAK_RPM)
        self.assertGreater(st.mean(w.STROKE_K + 3), 1.0)
        self.assertGreater(st.mean(w.STROKE_K + 4), 1.0)

    def test_coupling(self):
        corr, rates, per = w.coupling([self.cap])
        for c in (1, 3, 4, 2):
            self.assertGreater(corr[c][0], 0.1)
            self.assertLess(corr[c][3], -0.1)
        q = rates["3"]
        self.assertEqual(len(q), 5)
        self.assertGreater(q[4][1], q[0][1])
        self.assertEqual(len(per), 1)
        name, lo, hi, n = per[0]
        self.assertEqual(name, "49")
        self.assertGreater(hi, lo)

    def test_offsets_of_49(self):
        logs = [os.path.join(w.VCDS_DIR, n) for n in w.SESSIONS["49"]]
        offs, vcs = w.offsets(self.cap, logs)
        got = {os.path.basename(p): (how, off, r) for p, how, _, off, r in offs}
        how, off, r = got["vcds-step6w-drive-014-020-033-2.csv"]
        self.assertEqual(how, "engine speed")
        self.assertAlmostEqual(off, 304.75, delta=0.2)
        how, off, r = got["vcds-step6w-stop-014-032-036.csv"]
        self.assertEqual(how, "header")
        self.assertAlmostEqual(off, 2255.5, delta=0.3)
        self.assertGreater(r, w.TRIM_MIN_R)
        p = os.path.join(w.VCDS_DIR, "vcds-step6w-stop-014-032-036.csv")
        rpm = w._rpm_samples(vcs[p])
        back, _ = w.trim(self.cap, rpm, off + 2.0)
        self.assertAlmostEqual(back, off, delta=0.1)

    def test_figure(self):
        bus = w.bus_profiles([self.cap])
        st = w.stroke_profiles([self.cap])
        for lang in ("en", "cs"):
            svg = w.render_svg(bus, st, {}, ["49"], lang)
            self.assertTrue(svg.startswith("<svg"))
            self.assertTrue(svg.rstrip().endswith("</svg>"))
            self.assertIn(w.SVG_TEXT[lang]["title"], svg)
            self.assertIn("prefers-color-scheme: dark", svg)
            self.assertNotIn("<script", svg)
        self.assertIn(">+0.5<", w.render_svg(bus, st, {}, ["49"], "en"))
        self.assertIn(">+0,5<", w.render_svg(bus, st, {}, ["49"], "cs"))

    def test_coarse_align_agrees_with_cutscan(self):
        p = os.path.join(w.VCDS_DIR, "vcds-step6w-drive-014-020-033-2.csv")
        rpm = w._rpm_samples(cutscan.read_vcds(p))
        self.assertAlmostEqual(w.coarse_align(self.cap, rpm), 304.75, delta=0.2)


class SparkTest(unittest.TestCase):
    """`50`'s queue and last stop, 003 read alone: the advance follows
    engine speed at once, a degree for a few rpm."""

    def test_spark_follows_speed(self):
        cap = w.Capture(os.path.join(FIXTURES, "50_queue_drive_z1.txt"))
        rows, n = w.spark([cap], logs=("vcds-step6q-B-003.csv",
                                       "vcds-step6q-stop-003.csv"))
        self.assertGreater(n, 500)
        best = min(rows, key=lambda x: x[1])
        self.assertLess(best[1], -0.5)
        self.assertLessEqual(abs(best[0]), 0.1)
        self.assertLess(best[2], -0.1)
        far = [r for lag, r, _ in rows if abs(lag) >= 0.5]
        self.assertTrue(all(abs(r) < 0.2 for r in far))


if __name__ == "__main__":
    unittest.main()
