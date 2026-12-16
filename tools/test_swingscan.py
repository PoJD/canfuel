"""tools/swingscan.py: the pure parts (open.md S1, *The swing measured*;
the audit's A004.1)."""
import math
import unittest

import swingscan as sw


class Standing(unittest.TestCase):
    """033 alone: no engine speed, so the idle is the caller's word (A009.5)."""
    LOG = {"033": [(0.3 * i, ["1.5" if i % 8 < 4 else "-1.5",
                              "0.7" if i % 8 < 4 else "0.1"])
                   for i in range(200)]}

    def test_without_engine_speed_nothing_is_taken_for_an_idle(self):
        self.assertEqual(sw.controller(self.LOG), [])

    def test_a_log_vouched_for_is_read_whole(self):
        self.assertEqual(len(sw.controller(self.LOG, standing=True)), 200)

    def test_a_gap_is_refused(self):
        holed = {"033": self.LOG["033"][:80] + self.LOG["033"][90:]}
        with self.assertRaises(ValueError):
            sw.controller(holed, standing=True)

    def test_the_probes_crossings_are_counted_in_the_window(self):
        self.assertEqual(sw.crossings(self.LOG), 49)
        self.assertEqual(sw.crossings(self.LOG, 0, 2.5), 2)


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

    def test_events_count_injections_off_the_counter(self):
        # 10 counts an injection; updates of one and two, a zero skipped
        ups = [(0.0, 10), (0.02, 0), (0.04, 21), (0.06, 9), (0.08, 20)]
        u, evs = sw.events(ups, 6)
        self.assertAlmostEqual(u, 10.0)
        self.assertEqual([k for *_, k in evs], [1, 2, 1, 2])
        self.assertEqual(sw.events([(0.0, 3)], 1)[1][0][2], 1)

    def test_command_change_compares_the_window_with_its_baseline(self):
        # one 10-count injection every 0.0375 s (800 rpm); from 9.9 s on
        # each 10 % smaller: the window before 10.3 s reads -10 %, a step
        evs = []
        t = 0.0
        while t < 10.4:
            evs.append((t, 9 if t >= 9.9 else 10, 1))
            t += 0.0375
        c = sw.Command(evs)
        v = c.change(10.3)
        self.assertIsNone(v)                    # over CMD_MAX_PCT: a step
        evs = [(t, q if q == 10 else 9.8, k) for t, q, k in evs]
        v = sw.Command(evs).change(10.3)
        self.assertAlmostEqual(v, -1.8, delta=0.3)
        self.assertEqual(sw.command_band(v), 0)
        self.assertIsNone(sw.Command(evs).change(1.0))  # no baseline yet

    def test_command_band_edges_belong_to_the_outer_bands(self):
        self.assertEqual(sw.command_band(-1.0), 0)
        self.assertEqual(sw.command_band(-0.99), 1)
        self.assertEqual(sw.command_band(1.0), 2)

    def test_pool_cells_sums_numerators_and_denominators(self):
        one = {("all", "3"): [[1, 100, 0], [2, 200, 1], [0, 100, 0]],
               ("min 0-10", "3"): [[9, 9, 9], [9, 9, 9], [9, 9, 9]]}
        two = {("all", "3"): [[3, 50, 2], [0, 100, 0], [1, 50, 1]]}
        total = sw.pool_cells(sw.pool_cells({}, one), two)
        self.assertEqual(total, {"3": [[4, 150, 2], [2, 300, 1], [1, 150, 1]]})

    def test_scenario_on_81s_command_bands(self):
        # A006.1: 3 on 81, the low band at the middle's rate, 95 -> 63
        tot, share, rem = sw.scenario([51, 31, 13], [2782, 4455, 2809],
                                      lean=(0,), middle=1)
        self.assertEqual(tot, 95)
        self.assertAlmostEqual(tot * (1 - rem), 63.4, places=1)


if __name__ == "__main__":
    unittest.main()
