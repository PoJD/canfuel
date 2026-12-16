#!/usr/bin/env python3
"""Tests for changecheck.py -- every capture against every capture before it.

What is held:

- the table of figures is whole: every key once, the data file's columns
  in the same order, every figure printable in both languages
- the verdict: below, above or inside the range of the earlier captures,
  better or worse by the figure's own sense; the shift against the
  captures before the last change, in the drive-to-drive noise of captures
  with no change between (the pair across a change left out); a
  prediction -- KEY+, KEY-, KEY=, with its hypothesis -- read on the
  shift, kept, and scored by hypothesis
- the longest stop's phases, minutes 2-10 and 10-25
- the slow swing is read in its band and nowhere else
- the air mass meter's state: b7 at full throttle in 3rd and 4th brought
  to 4,500 rpm, too few seconds no state, the edges in the gaps; `49`
  reads low (H23's list), and `check` says the state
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
import statistics
import tempfile
import unittest

import changecheck as cc
import idledips
from idledips import FIXTURES


class TableTest(unittest.TestCase):

    def test_keys(self):
        self.assertEqual(len(cc.KEYS), len(set(cc.KEYS)))
        self.assertEqual(cc.FIELDS[2:-3], cc.KEYS + cc.RISES)
        self.assertEqual(cc.FIELDS[-3:], ("wot_pulls", "event_en", "event_cs"))
        for m in cc.METRICS:
            if m[0] == "--":
                self.assertEqual(len(m), 3)
            else:
                self.assertEqual(len(m), 6)
                self.assertIn(m[4], (-1, 0, 1))
        for key in cc.FIGURE:
            self.assertIn(key, cc.SPEC)


def _rows(values, key="grade", event_at=None):
    rows = [{"cap": str(19 + i), key: "" if v is None else str(v)}
            for i, v in enumerate(values)]
    if event_at is not None:
        rows[event_at - 19]["event_en"] = "a change"
    return rows


#: 19-27 before a change at 28, 28-29 after it.
BEFORE = [60, 62, 58, 61, 59, 60, 63, 57, 60]


class CheckTest(unittest.TestCase):

    def test_compare_against_everything(self):
        rows = _rows([60, 55, 65, 50, 70, 40])
        c = cc.compare(rows, "24", "grade")
        self.assertEqual((c["new"], c["lo"], c["hi"], c["n"], c["rank"], c["verdict"]),
                         (40.0, 50.0, 70.0, 5, 1, "below"))
        self.assertEqual(c["median"], 60.0)
        self.assertEqual(cc.compare(_rows([60, 55, 65, 50, 70, 62]), "24",
                                    "grade")["verdict"], "inside")
        self.assertIsNone(cc.compare(_rows([60, 55, None, 62]), "22",
                                     "grade")["verdict"])   # two earlier

    def test_later_captures_are_not_the_reference(self):
        rows = _rows([60, 55, 65, 40, 10, 100])
        self.assertEqual(cc.compare(rows, "22", "grade")["n"], 3)

    def test_recent_and_noise(self):
        rows = _rows(BEFORE + [40, 42], event_at=28)
        self.assertEqual([r["cap"] for r in cc.recent(rows, "28")],
                         [str(c) for c in range(19, 28)])
        self.assertEqual([r["cap"] for r in cc.recent(rows, "29")],
                         [str(c) for c in range(19, 28)])
        # the pair across the change (60 -> 40) is not noise
        diffs = [abs(b - a) for a, b in zip(BEFORE, BEFORE[1:])] + [2.0]
        sd = 1.4826 * statistics.median(diffs) / math.sqrt(2.0)
        self.assertAlmostEqual(cc.noise(rows, "grade"), sd)
        c = cc.compare(rows, "28", "grade")
        self.assertAlmostEqual(c["before"], sum(BEFORE) / len(BEFORE))
        self.assertLess(c["z"], -cc.Z_MOVED)

    def test_outcome(self):
        self.assertEqual(cc.outcome(-1, -3.0), "hit")
        self.assertEqual(cc.outcome(1, -3.0), "miss")
        self.assertEqual(cc.outcome(1, 0.5), "not shown")
        self.assertEqual(cc.outcome(0, 0.5), "hit")
        self.assertEqual(cc.outcome(0, 2.5), "miss")
        self.assertEqual(cc.outcome(1, None), "not read")

    def test_words(self):
        rows = _rows(BEFORE + [40, 42], event_at=28)
        out = io.StringIO()
        got, oc = cc.check(rows, "28", ["grade-@H1", "grade_e="], out=out)
        text = out.getvalue()
        self.assertEqual(got["grade"]["verdict"], "below")
        self.assertIn("as predicted", text)
        self.assertEqual(oc[0], ("grade", -1, "H1", "hit"))
        self.assertEqual(oc[1][3], "not read")       # no grade_e in these rows
        out = io.StringIO()
        cc.check(rows, "28", ["grade+"], out=out)
        self.assertIn("AGAINST the prediction", out.getvalue())
        out = io.StringIO()
        cc.check(rows, "28", ["grade="], lang="cs", out=out)
        self.assertIn("PROTI předpovědi", out.getvalue())
        with self.assertRaises(SystemExit):
            cc.check(rows, "28", ["nonsense+"], out=io.StringIO())

    def test_a_predicted_move_says_what_it_needs(self):
        rows = _rows(BEFORE + [40, 42], event_at=28)
        c = cc.compare(rows, "28", "grade")
        sd = cc.noise(rows, "grade")
        want = c["before"] - cc.Z_MOVED * sd * math.sqrt(1 + 1 / len(BEFORE))
        self.assertAlmostEqual(cc.needs(rows, c, "grade", -1), want)
        self.assertAlmostEqual(cc.needs(rows, c, "grade", 1),
                               2 * c["before"] - want)
        self.assertIsNone(cc.needs(rows, c, "grade", 0))
        # the shift at that value is exactly the move's edge
        edge = _rows(BEFORE + [want], event_at=28)
        self.assertAlmostEqual(cc.compare(edge, "28", "grade")["z"], -cc.Z_MOVED)
        out = io.StringIO()
        cc.check(rows, "28", ["grade-"], out=out)
        self.assertIn("a move needs <= ", out.getvalue())
        self.assertNotIn("OUT OF REACH", out.getvalue())

    def test_a_fall_no_drive_could_show_is_out_of_reach(self):
        # the audit's A008.2: one reference capture, a rate near zero and
        # a wide noise -- not even no weak strokes at all would be a move
        before = [8.0, 2.0, 9.0, 1.0, 7.0, 3.0, 8.0, 2.0, 7.5]
        rows = _rows(before + [0.0], key="weak23", event_at=28)
        out = io.StringIO()
        got, oc = cc.check(rows, "28", ["weak23-"], out=out, base=["27"])
        self.assertLess(cc.needs(rows, got["weak23"], "weak23", -1), 0.0)
        self.assertEqual(oc[0][3], "not shown")
        self.assertIn("OUT OF REACH", out.getvalue())
        out = io.StringIO()
        cc.check(rows, "28", ["weak23-"], lang="cs", out=out, base=["27"])
        self.assertIn("MIMO DOSAH", out.getvalue())

    def test_unpredicted_is_watched(self):
        rows = _rows(BEFORE + [90], event_at=28)
        out = io.StringIO()
        cc.check(rows, "28", [], out=out)
        self.assertIn("moved -- to watch, worse", out.getvalue())

    def test_record_and_score(self):
        rows = _rows(BEFORE + [40, 42], event_at=28)
        got, oc = cc.check(rows, "28", ["grade-@H1", "grade+@H2"],
                           out=io.StringIO())
        with tempfile.TemporaryDirectory() as d:
            path = os.path.join(d, "p.csv")
            cc.record("a change", rows, "28", got, oc, path)
            cc.record("a change", rows, "28", got, oc, path)   # replaced, not doubled
            self.assertEqual(len(cc.load_predictions(path)), 2)
            tab = cc.score(path, out=io.StringIO())
        self.assertEqual(tab, {"H1": {"hit": 1}, "H2": {"miss": 1}})


class ShareTest(unittest.TestCase):

    def test_last_month_pooled(self):
        rows = [{"cap": "40", "date": "2026-10-01", "rises014_3": "100",
                 "rises014_4": "0", "rises014_1": "0", "rises014_2": "0"},
                {"cap": "50", "date": "2026-11-10", "rises014_3": "80",
                 "rises014_4": "20", "rises014_1": "", "rises014_2": ""},
                {"cap": "55", "date": "2026-11-26", "rises014_3": "90",
                 "rises014_4": "0", "rises014_1": "10", "rises014_2": "0"}]
        pct, total, caps, d0, d1 = cc.share014(rows)
        self.assertEqual((total, caps, d0, d1), (200.0, ["50", "55"],
                                                 "2026-11-10", "2026-11-26"))
        self.assertAlmostEqual(pct[3], 85.0)
        self.assertIsNone(cc.share014([{"cap": "1"}]))


class PhasesTest(unittest.TestCase):

    def test_phases(self):
        read = []
        for k in range(50):                       # 25 minutes of windows
            read.append({"into": 30.0 * k, "grade": 50.0, "common": 3.0,
                         "d3": -8.0 if k < 20 else -20.0, "n": 400,
                         "w1": 0, "w2": 0, "w3": 2, "w4": 0})
        got = cc.phases(read)
        self.assertAlmostEqual(got["d3_e"], -8.0)
        self.assertAlmostEqual(got["weak3_e"], 20.0)   # 2 of 100 strokes
        self.assertAlmostEqual(got["swell_l"], 100.0)
        self.assertNotIn("grade_l", cc.phases(read[:24]))   # too little late


class BandTest(unittest.TestCase):

    def test_band(self):
        dt, n = cc.HUNT_STEP_S, int(cc.HUNT_WINDOW_S / cc.HUNT_STEP_S)
        inside = [2.0 * math.sin(2 * math.pi * 0.8 * j * dt) for j in range(n)]
        outside = [2.0 * math.sin(2 * math.pi * 3.0 * j * dt) for j in range(n)]
        self.assertAlmostEqual(cc._band_rms(inside, dt, cc.HUNT_BAND),
                               2.0 / math.sqrt(2.0), places=3)
        self.assertLess(cc._band_rms(outside, dt, cc.HUNT_BAND), 0.01)


class LogsTest(unittest.TestCase):

    def test_session_date(self):
        self.assertEqual(cc.session_date(cc.logs_of("55")), "2026-11-26")
        self.assertEqual(cc.session_date(cc.logs_of("19")), "2026-09-24")
        self.assertIsNone(cc.session_date([]))
        # 65's session runs over midnight: the date is the start's
        self.assertEqual(cc.session_date(cc.logs_of("65")), "2026-12-08")

    def test_a_session_over_midnight_keeps_its_order(self):
        """65: 032 cold at 23:02 on 8/12 and on the way home at 00:01 on
        9/12 -- the clock alone put the second first."""
        names = {os.path.basename(p): p for p in cc.logs_of("65")}
        start = cc.header_seconds(names["vcds-first1-start-adaptations-032-055.csv"])
        end = cc.header_seconds(names["vcds-first1-end-adaptations-032-055.csv"])
        self.assertAlmostEqual(end - start, 3529.0)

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
        self.assertEqual(r["date"], "2026-11-12")
        self.assertEqual(r["adapt_fresh"], 0.0)
        self.assertTrue(90.0 < r["oil_idle"] < 110.0)
        self.assertTrue(0.0 < r["tank"] < 60.0)
        self.assertIsNotNone(r["grade_e"])
        self.assertIsNone(r.get("spark_gain"))      # no 003 in 49's logs
        # open.md H23, *Not one night*: 49 among the low drives
        self.assertEqual(cc.maf_state(r["wot_b7"]), "low")
        # A005.1: 014's rate is over the time recognition was on, and
        # cover014 says how much of the warm idle that was -- all of it on
        # 49 (captures.csv)
        self.assertGreater(r["cover014"], 99.0)
        self.assertIn("cover014", cc.CIRCUMSTANCES)

    def test_until(self):
        short = cc.measure(self.path, logs=[], until=600.0)
        self.assertIsNone(short.get("idle_min"))     # the stop comes later
        self.assertIsNone(short.get("a032_idle_before"))


class MeterStateTest(unittest.TestCase):

    @staticmethod
    def _second(rpm, b7, gear=3):
        # km/h per 1,000 rpm in the middle of the gear's band
        edges = (0.0,) + cc.drivescan.GEAR_EDGES + (40.0,)
        kph = (edges[gear - 1] + edges[gear]) / 2.0
        return (1, rpm, kph, 0.0, 0.0, b7)

    def test_brought_to_one_speed(self):
        at = self._second(cc.WOT_B7_AT, 170.0)
        above = self._second(cc.WOT_B7_AT + 500.0, 170.0 + cc.WOT_B7_SLOPE / 2)
        self.assertAlmostEqual(cc.wot_b7([at] * 3 + [above] * 3), 170.0)

    def test_only_3rd_and_4th_in_the_band(self):
        good = [self._second(4000.0, 190.0, gear) for gear in (3, 4)] * 3
        bad = [self._second(4000.0, 150.0, 2), self._second(4000.0, 150.0, 5),
               self._second(3000.0, 150.0), self._second(5500.0, 150.0)] * 3
        self.assertGreater(cc.wot_b7(good + bad), 185.0)

    def test_too_few_seconds(self):
        rows = [self._second(4500.0, 190.0)] * (cc.WOT_B7_MIN_S - 1)
        self.assertIsNone(cc.wot_b7(rows))
        self.assertIsNone(cc.wot_b7([]))

    def test_states(self):
        self.assertEqual(cc.maf_state(160.0), "low")
        self.assertEqual(cc.maf_state("172.4"), "low")
        self.assertEqual(cc.maf_state(177.0), "between")
        self.assertEqual(cc.maf_state(183.0), "high")
        self.assertIsNone(cc.maf_state(None))
        self.assertIsNone(cc.maf_state(""))

    def test_pull_by_pull(self):
        def pull(n, b7, seconds=3):
            return [(n,) + self._second(4500.0, b7)[1:]] * seconds
        rows = (pull(1, 155.0) + pull(2, 158.0) + pull(3, 177.0)
                + pull(4, 184.0) + pull(5, 186.0, cc.WOT_B7_PULL_S - 1))
        # pull 5 too short to be read; the long low ones outvote the rest
        self.assertEqual(cc.wot_pulls(rows), "LLbH")
        self.assertTrue(cc.maf_switched("LLbH"))
        self.assertFalse(cc.maf_switched("LLbb"))
        self.assertFalse(cc.maf_switched(""))
        self.assertEqual(cc.wot_pulls([]), "")

    def test_check_says_a_switch(self):
        rows = _rows([60, 62, 58, 61])
        rows[-1]["wot_b7"] = "157.0"
        rows[-1]["wot_pulls"] = "LLLLLLLLLHHHHHHH"
        for lang, word in (("en", "BOTH STATES"), ("cs", "OBA STAVY")):
            out = io.StringIO()
            cc.check(rows, "22", lang=lang, out=out)
            self.assertIn(word, out.getvalue())
        rows[-1]["wot_pulls"] = "LLL"
        out = io.StringIO()
        cc.check(rows, "22", out=out)
        self.assertIn("pull by pull: LLL", out.getvalue())
        self.assertNotIn("BOTH STATES", out.getvalue())

    def test_check_says_it(self):
        rows = _rows([60, 62, 58, 61])
        rows[-1]["wot_b7"] = "158.0"
        for lang, word in (("en", "LOW"), ("cs", "NÍZKÝ")):
            out = io.StringIO()
            cc.check(rows, "22", lang=lang, out=out)
            self.assertIn(word, out.getvalue())
        out = io.StringIO()
        cc.check(rows, "21", out=out)
        self.assertIn("not known", out.getvalue())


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
