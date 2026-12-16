"""loadaxis.py: D rebuilt as the ECU builds it, and the inversion that refuses."""
import os
import tempfile
import unittest

from loadaxis import (c00d_of, d0d5, divisor, field, invert, read, solve,
                      t9a_of, Sample)

HERE = os.path.dirname(os.path.abspath(__file__))
LOOP1 = os.path.join(HERE, "..", "test", "fixtures", "vcds", "vcds-loop1-006-003.csv")


class Divisor(unittest.TestCase):
    def test_the_curve_floors_between_its_points_and_holds_its_ends(self):
        self.assertEqual(d0d5(94), 128)
        self.assertEqual(d0d5(96), 127)       # 127.72
        self.assertEqual(d0d5(137), 122)
        self.assertEqual(d0d5(0), 138)
        self.assertEqual(d0d5(255), 117)

    def test_the_corner_at_unity_is_155(self):
        self.assertEqual(divisor(128, 94), 155)

    def test_loop1s_altitude_factor_gives_about_99(self):
        # 006.4 -35.2 % is C00D 83; 006.3 24 degC is 9A 96 or 97
        self.assertEqual(c00d_of(-35.2), 83)
        self.assertEqual(t9a_of(24.0), (96, 97))
        self.assertEqual(divisor(83, 96), 99)

    def test_c00d_is_clamped(self):
        self.assertEqual(divisor(10, 94), divisor(64, 94))
        self.assertEqual(divisor(250, 94), divisor(154, 94))


class Inversion(unittest.TestCase):
    def test_a_code_d_cannot_show_admits_nothing(self):
        # at D 99: 28 -> 72, 29 -> 74, so 73 is never shown
        self.assertEqual(field(28, 99), 72)
        self.assertEqual(field(29, 99), 74)
        self.assertEqual(invert(73, {99}), set())
        self.assertEqual(invert(74, {99}), {29})

    def test_a_saturated_field_reads_255(self):
        self.assertEqual(field(120, 99), 255)

    def test_a_sample_round_trips(self):
        s = Sample(0, 760, 28.9, 24.0, -35.2, None, None, None, None)
        got, ds = solve(s)
        self.assertEqual(ds, {99})
        self.assertEqual(got, {29})


class Reading(unittest.TestCase):
    def test_a_log_without_006_is_refused(self):
        with tempfile.NamedTemporaryFile("w", suffix=".csv", delete=False,
                                         encoding="cp1250") as fh:
            fh.write("x\n\n\n,Skupina A:,'014,,,,\n,1,800,25.0,0,0\n")
        try:
            with self.assertRaises(ValueError):
                read(fh.name)
        finally:
            os.unlink(fh.name)

    @unittest.skipUnless(os.path.exists(LOOP1), "loop1's log")
    def test_loop1_inverts_with_five_rejections(self):
        samples = read(LOOP1)
        self.assertEqual(len(samples), 2728)
        rejected = sum(1 for s in samples if not solve(s)[0])
        self.assertEqual(rejected, 5)
        self.assertIsNotNone(samples[0].air)


if __name__ == "__main__":
    unittest.main()
