"""minutetable.py: the minute table sent to the owner at the car.

Written at the car on 15/12/2026 with no test; the English labels lacked
four keys the table uses, so `--lang en` failed on its first line (found
by this test). Read here against `79`'s VCDS log and livewatch lines of
the shape `livewatch.py --once` prints.
"""
import os
import sys
import unittest

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import minutetable as mt  # noqa: E402

VCDS = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "test",
                    "fixtures", "vcds", "vcds-fuel134-014-033-003.csv")
STANDING = ("12:13:00  oil 100 C, coolant 97 C, 790 rpm, 0 km/h | standing 12.5 "
            "min: IdleHealth 40 (last 60 s idle), EWMA 45, Misfires 3 (stop 30, "
            "MisfAvg 5.2) | cylinders 1:+5.0% 2:+0.5% 3:-12.5% 4:+7.0%, weakest 3, "
            "block 12 4 s ago")
DRIVING = "11:40:00  oil 92 C, coolant 90 C, 2100 rpm, 48 km/h | -"


class Labels(unittest.TestCase):

    def test_both_languages_carry_the_same_keys(self):
        self.assertEqual(set(mt.LABELS["en"]), set(mt.LABELS["cs"]))


class TheVcdsLog(unittest.TestCase):

    @classmethod
    def setUpClass(cls):
        cls.values, cls.s014 = mt.read_vcds(VCDS)

    def test_the_last_row_by_the_label_files_names(self):
        for key in ("load", "maf", "throttle", "spark", "lambda", "probe",
                    "t014", "d014"):
            self.assertIn(key, self.values)
        self.assertTrue(self.values["d014"].startswith("aktiv"))

    def test_the_air_mass_is_003s_not_006s_intake_air_temperature(self):
        """`alt1` (16/12/2026) logged 014 006 003, and the table's air mass
        row printed 006.3, 60 degC: "vzduchu" stands in both labels and
        006 comes first. The last row holds 006.3 60.0 and 003.2 4.79."""
        values, _ = mt.read_vcds(os.path.join(os.path.dirname(VCDS),
                                              "vcds-alt1-014-006-003.csv"))
        self.assertEqual(values["maf"], "4.79")
        self.assertEqual(values["load"], "39.8")

    def test_014s_first_non_zero_by_the_headers_clock(self):
        # the owner's commit: 014's total first non-zero at 11:31:17 (15)
        self.assertEqual(self.s014["first"], (15, "11:31:17"))

    def test_the_minute_summary_counts_rows_of_the_last_minute(self):
        s = self.s014
        self.assertGreater(s["n"], 40)
        self.assertLessEqual(s["a"], s["n"])
        self.assertLessEqual(s["z"], s["n"])


class TheTable(unittest.TestCase):

    def setUp(self):
        self.values, self.s014 = mt.read_vcds(VCDS)

    def rows(self, lw, lang):
        t = mt.table(lw, "1.07 l/h", self.values, self.s014,
                     mt.LABELS[lang], lang, 25.0)
        return [r.split(" | ")[0].strip("| *") for r in t.splitlines()[2:]], t

    def test_standing_the_stop_comes_first_with_its_countdown(self):
        for lang in ("en", "cs"):
            names, t = self.rows(STANDING, lang)
            self.assertEqual(names[0], mt.LABELS[lang]["stop"].strip("*"))
            self.assertIn("12.5" if lang == "en" else "12,5", t.splitlines()[2])

    def test_driving_leaves_the_idle_rows_out(self):
        for lang in ("en", "cs"):
            names, t = self.rows(DRIVING, lang)
            L = mt.LABELS[lang]
            for key in ("stop", "slots", "ih", "misf"):
                self.assertNotIn(L[key].strip("*"), names)
            self.assertIn(L["driving"], t)

    def test_czech_decimal_commas_and_true_minus_signs(self):
        _, t = self.rows(STANDING, "cs")
        self.assertIn("3 −12,5", t)
        self.assertNotIn("-12", t)

    def test_no_vcds_row_yet_says_so(self):
        t = mt.table(STANDING, "-", None, None, mt.LABELS["en"], "en", 25.0)
        self.assertIn(mt.LABELS["en"]["norow"], t)


if __name__ == "__main__":
    unittest.main()
