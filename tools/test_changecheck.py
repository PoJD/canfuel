#!/usr/bin/env python3
"""Tests for changecheck.py -- every capture against every capture before it.

What is held:

- the table of figures is whole: every key once, the data file's columns
  in the same order, every figure printable in both languages
- the verdict: below, above or inside the range of the earlier captures,
  better or worse by the figure's own sense, and a prediction read --
  KEY+, KEY-, KEY= -- with too few earlier captures nothing judged
- the slow swing is read in its band and nowhere else
- each capture finds its own VCDS logs and no other session's
- on a real capture (`49`) the row carries what the other tools give:
  0x606's figures, 3's floor in its known range, the two 032 readings of
  test/fixtures/README.md, and nothing read past `--until`
- the figure draws, in both languages, with no script
"""

from __future__ import annotations

import fixturecache  # noqa: F401 -- before any canlog import; see its docstring
import io
import math
import os
import unittest

import changecheck as cc
import idledips
from idledips import FIXTURES


class TableTest(unittest.TestCase):

    def test_keys(self):
        self.assertEqual(len(cc.KEYS), len(set(cc.KEYS)))
        self.assertEqual(cc.FIELDS[1:-2], cc.KEYS)
        for m in cc.METRICS:
            if m[0] == "--":
                self.assertEqual(len(m), 3)
            else:
                self.assertEqual(len(m), 6)
                self.assertIn(m[4], (-1, 0, 1))
        for key in cc.FIGURE:
            self.assertIn(key, cc.SPEC)


def _rows(values, key="grade"):
    return [{"cap": str(19 + i), key: "" if v is None else str(v)}
            for i, v in enumerate(values)]


class CheckTest(unittest.TestCase):

    def test_compare(self):
        rows = _rows([60, 55, 65, 50, 70, 40])
        new, med, lo, hi, n, rank, verdict = cc.compare(rows, "24", "grade")
        self.assertEqual((new, lo, hi, n, rank, verdict),
                         (40.0, 50.0, 70.0, 5, 1, "below"))
        self.assertEqual(med, 60.0)
        rows = _rows([60, 55, 65, 50, 70, 62])
        self.assertEqual(cc.compare(rows, "24", "grade")[-1], "inside")
        rows = _rows([60, 55, None, 62])
        self.assertIsNone(cc.compare(rows, "22", "grade")[-1])  # two earlier

    def test_later_captures_are_not_the_reference(self):
        rows = _rows([60, 55, 65, 40, 10, 100])
        self.assertEqual(cc.compare(rows, "22", "grade")[4], 3)

    def test_words(self):
        rows = _rows([60, 55, 65, 50, 70, 40])
        out = io.StringIO()
        got = cc.check(rows, "24", ["grade-", "common="], out=out)
        text = out.getvalue()
        self.assertEqual(got["grade"], "below")
        self.assertIn("below the range, better -- expected", text)
        out = io.StringIO()
        cc.check(rows, "24", ["grade+"], out=out)
        self.assertIn("AGAINST the prediction", out.getvalue())
        rows = _rows([60, 55, 65, 50, 70, 62])
        out = io.StringIO()
        cc.check(rows, "24", ["grade="], out=out)
        self.assertIn("inside -- expected", out.getvalue())
        out = io.StringIO()
        cc.check(rows, "24", ["grade-"], lang="cs", out=out)
        self.assertIn("tato jízda neukázala", out.getvalue())
        with self.assertRaises(SystemExit):
            cc.check(rows, "24", ["nonsense+"], out=io.StringIO())

    def test_unpredicted_is_watched(self):
        rows = _rows([60, 55, 65, 50, 70, 90])
        out = io.StringIO()
        cc.check(rows, "24", [], out=out)
        self.assertIn("above the range, worse -- to watch", out.getvalue())


class BandTest(unittest.TestCase):

    def test_band(self):
        dt, n = cc.HUNT_STEP_S, int(cc.HUNT_WINDOW_S / cc.HUNT_STEP_S)
        inside = [2.0 * math.sin(2 * math.pi * 0.8 * j * dt) for j in range(n)]
        outside = [2.0 * math.sin(2 * math.pi * 3.0 * j * dt) for j in range(n)]
        self.assertAlmostEqual(cc._band_rms(inside, dt, cc.HUNT_BAND),
                               2.0 / math.sqrt(2.0), places=3)
        self.assertLess(cc._band_rms(outside, dt, cc.HUNT_BAND), 0.01)


class LogsTest(unittest.TestCase):

    def test_logs_of(self):
        names = [os.path.basename(p) for p in cc.logs_of("51")]
        self.assertTrue(names)
        self.assertTrue(all(n.startswith("vcds-step8a-") for n in names))
        names = [os.path.basename(p) for p in cc.logs_of("55")]
        self.assertIn("vcds-step8ad-home-stop-014-001-003.csv", names)
        self.assertEqual(cc.logs_of("99"), [])


class RealCaptureTest(unittest.TestCase):

    @classmethod
    def setUpClass(cls):
        cls.path = os.path.join(FIXTURES, "49_warm_drive_z1.txt")
        cls.row = cc.measure(cls.path)

    def test_row(self):
        r = self.row
        self.assertEqual(r["cap"], "49")
        frames = idledips.canlog.parse_file(self.path)
        s = idledips.drive_summary(frames)
        self.assertEqual(r["health606"], s[1])
        self.assertAlmostEqual(r["misf606"], s[2] / 10.0)
        self.assertTrue(-12.0 < r["floor_d3"] < -5.0)
        self.assertTrue(40.0 < r["grade"] < 80.0)
        self.assertTrue(2.0 < r["common"] < 4.0)
        self.assertGreater(r["stop_min"], 10.0)
        # test/fixtures/README.md, 49's row: 032 -14.8 before, -7.0 after
        self.assertEqual(r["a032_idle_before"], -14.8)
        self.assertEqual(r["a032_idle_after"], -7.0)
        self.assertGreaterEqual(r["pulls"], 3)
        self.assertIsNone(r.get("spark_gain"))      # no 003 in 49's logs

    def test_until(self):
        short = cc.measure(self.path, logs=[], until=600.0)
        self.assertIsNone(short.get("idle_min"))     # the stop comes later
        self.assertIsNone(short.get("a032_idle_before"))


class FigureTest(unittest.TestCase):

    def test_render(self):
        rows = _rows([60, 55, 65, 50, 70, 40])
        rows[2]["event_en"], rows[2]["event_cs"] = "the plugs", "svíčky"
        for lang in ("en", "cs"):
            svg = cc.render(rows, lang)
            self.assertTrue(svg.startswith("<svg"))
            self.assertNotIn("<script", svg)
            self.assertIn(cc.SPEC["grade"][1 if lang == "en" else 2], svg)
        self.assertIn("svíčky", cc.render(rows, "cs"))


if __name__ == "__main__":
    unittest.main()
