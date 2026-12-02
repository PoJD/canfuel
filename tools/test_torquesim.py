"""tools/torquesim.py: today's rule as compute_torque_d() has it, and the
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
