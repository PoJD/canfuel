"""tools/torquesim.py: the rule of 15/10/2026 (`today`), the
proposed rule's corners (a hard zero standing, no positive figure with the
pedal at rest, engine braking below zero, whole numbers)."""
import os
import sys
import unittest

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import torquesim as ts  # noqa: E402


def run(n, v, rpm, ped, b7, dt=0.01):
    return [(i * dt, v, False, rpm, ped, b7, False) for i in range(n)]


class Today(unittest.TestCase):
    def test_the_gate(self):
        self.assertEqual(ts.today(run(50, 0.005, 2000, 100, 120))[-1][1], 0.0)   # standing
        self.assertEqual(ts.today(run(50, 30.0, 2000, 38, 120))[-1][1], 0.0)     # pedal at rest
        self.assertEqual(ts.today(run(50, 30.0, 2000, 44, 10))[-1][1], 0.0)      # overrun, clamped
        tq = ts.today(run(50, 30.0, 2000, 100, 120))[-1][1]
        self.assertAlmostEqual(tq, round(120 * 1.06 - ts.drag_nm(2000), 1))


class Proposed(unittest.TestCase):
    P = dict(ts.DEFAULTS)

    def last(self, seg):
        return ts.proposed(seg, self.P)[0][-1]

    def test_standing_is_a_hard_zero(self):
        seg = run(300, 30.0, 2000, 100, 120) + [(3.0 + i * 0.01, 0.005, False, 2000, 100, 120, False) for i in range(30)]
        self.assertEqual(self.last(seg)[1:], (0, 0))

    def test_engine_braking_reads_below_zero(self):
        self.assertLess(self.last(run(500, 50.0, 2500, 35, 13))[1], -5)

    def test_the_pedal_at_rest_never_reads_above_zero(self):
        self.assertEqual(self.last(run(500, 10.0, 900, 35, 27))[1], 0)    # the governor's lift
        self.assertEqual(self.last(run(500, 50.0, 2000, 35, 40))[1], 0)

    def test_whole_numbers_at_the_publish_rate(self):
        out, _ = ts.proposed(run(500, 50.0, 2000, 100, 120), self.P)
        self.assertTrue(all(isinstance(r[1], int) and isinstance(r[2], int) for r in out))
        self.assertAlmostEqual(out[1][0] - out[0][0], self.P["publish_ms"] / 1000.0, delta=0.011)
        self.assertEqual(out[-1][1], round(120 * 1.06 - ts.drag_nm(2000)))


class Pedal(unittest.TestCase):
    P = dict(ts.DEFAULTS)

    def test_the_first_step_off_rest_creeps(self):
        seg = run(30, 20.0, 1500, 35, 30) + [(0.3 + i * 0.01, 20.0, False, 1500, 46, 30, False) for i in range(100)]
        shown = [r[2] for r in ts.pedal_shown(seg, self.P)]
        self.assertEqual(shown[2], 0)
        steps = [b - a for a, b in zip(shown, shown[1:])]
        self.assertLessEqual(max(steps), 2)          # no 0 -> 6 jump
        self.assertEqual(shown[-1], round(ts.pedal_pct(46)))

    def test_above_the_band_it_follows_at_once(self):
        seg = run(100, 50.0, 3000, 218, 150)
        out = ts.pedal_shown(seg, self.P)
        self.assertEqual(out[-1][2], 100)
        self.assertLessEqual(ts.lag_to(out, 90), self.P["pedal_band_s"] + 0.35)   # band, 94 % at 400 %/s, the 100 ms grid


if __name__ == "__main__":
    unittest.main()


class Firmware(unittest.TestCase):
    """The integer twin of compute.c's torque_step(). Its agreement with the
    C core is `replay.py --host-build`'s (tq_hash over every fixture); here
    only that it carries config.h's constants and the rule's shape."""

    def test_the_constants_are_config_hs(self):
        path = os.path.join(os.path.dirname(os.path.abspath(__file__)),
                            os.pardir, "src", "config.h")
        found = {}
        with open(path, encoding="utf-8") as fh:
            for line in fh:
                parts = line.split()
                if len(parts) >= 3 and parts[0] == "#define":
                    found[parts[1]] = parts[2].rstrip("uUlL")
        for name, value in ts.FW.items():
            self.assertEqual(int(found[name]), value, name)

    def test_standing_and_cranking_are_hard_zeros(self):
        self.assertIsNone(ts.fw_target_cnm(800, 5, 3000, True))
        self.assertIsNone(ts.fw_target_cnm(288, 20000, 20000, False))

    def test_a_released_pedal_shows_only_braking(self):
        self.assertEqual(ts.fw_target_cnm(2500, 40000, 120 * 106, True), 0)
        self.assertLess(ts.fw_target_cnm(2500, 40000, 7 * 106, True), 0)
        self.assertEqual(ts.fw_target_cnm(900, 40000, 0, True), 0)

    def test_the_pedal_scale(self):
        self.assertEqual(ts.fw_pedal_raw_cp(35), 0)
        self.assertEqual(ts.fw_pedal_raw_cp(38), 163)
        self.assertEqual(ts.fw_pedal_raw_cp(218), 10000)

    def test_a_held_pull_settles_in_whole_units(self):
        fw = ts.Firmware()
        for t in range(0, 5000, 10):
            fw.step(t, 3000, 60000, 90, 15000)
        self.assertIn(fw.nm, (119, 120))
        self.assertIn(fw.kw, (37, 38))
        self.assertEqual(fw.pedal_pct(), 30)
