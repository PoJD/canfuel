"""tools/swingscan.py: the pure parts (open.md S1, *The swing measured*;
the audit's A004.1)."""
import math
import unittest

import swingscan as sw


class Pure(unittest.TestCase):
    def test_dose_bin_edges_are_inclusive_upper_bounds(self):
        self.assertEqual(sw.dose_bin(-2.5), 0)
        self.assertEqual(sw.dose_bin(-2.0), 0)
        self.assertEqual(sw.dose_bin(-1.0), 1)
        self.assertEqual(sw.dose_bin(0.0), 3)
        self.assertEqual(sw.dose_bin(2.0), 5)
        self.assertEqual(sw.dose_bin(2.1), 6)

    def test_scenario_reproduces_the_published_figures(self):
        # open.md S1: 3 on 14 captures 29-56; A004.1's arithmetic
        weak = [9, 85, 55, 36, 37, 47, 3]
        n = [707, 4329, 3838, 3237, 3515, 4622, 592]
        total, share, removed = sw.scenario(weak, n)
        self.assertEqual(total, 272)
        self.assertAlmostEqual(share, 94 / 272)
        self.assertAlmostEqual(removed, (94 - 5036 * 36 / 3237) / 272)
        self.assertAlmostEqual(removed, 0.1397, places=3)

    def test_ratio_z_of_2_against_3_on_79_80(self):
        z = sw.ratio_z((15, 1896, 5, 2052), (10, 1898, 7, 2059))
        self.assertAlmostEqual(z, 1.04, places=2)
        self.assertEqual(sw.ratio_z((10, 1000, 5, 1000), (10, 1000, 5, 1000)), 0)

    def test_shape_reads_a_jump_and_ramp_cycle(self):
        # +0.8 a sample ramp, a 2.4 jump back: a period of 4 samples
        cycle = [-0.8, 0.0, 0.8, 1.6]
        lam = [(0.3 * i, cycle[i % 4]) for i in range(400)]
        s = sw.shape(lam)
        self.assertAlmostEqual(s["dt"], 0.3)
        self.assertAlmostEqual(s["half"], 0.6)
        best = max(s["ac"], key=lambda x: x[1])
        self.assertAlmostEqual(best[0], 1.2)
        self.assertGreater(s["rich"], 0)
        self.assertLess(s["lean"], 0)
        self.assertTrue(math.isclose(s["sd"], 0.894, rel_tol=0.05))


if __name__ == "__main__":
    unittest.main()
