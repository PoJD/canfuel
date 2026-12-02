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


if __name__ == "__main__":
    unittest.main()
