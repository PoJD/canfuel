#!/usr/bin/env python3
"""Tests for livewatch.py: the standstill it finds, and the line it prints."""

from __future__ import annotations

import fixturecache  # noqa: F401 -- before any canlog import; see its docstring
import os
import unittest

import idledips
from livewatch import STANDSTILL_MMH, fmt, status, stop_start

FIXTURES = os.path.join(os.path.dirname(os.path.abspath(__file__)),
                        os.pardir, "test", "fixtures")


def g(t, rpm, speed_mmh):
    return (t, int(rpm * 4), 0, speed_mmh)


class StopStart(unittest.TestCase):
    def test_moving_at_the_end_is_no_stop(self):
        self.assertIsNone(stop_start([g(0, 800, 0), g(1, 1500, 20000)]))

    def test_the_last_standstill_counts_not_the_first(self):
        gated = [g(0, 800, 0), g(1, 1500, 20000), g(2, 800, 5), g(3, 800, 5)]
        self.assertEqual(stop_start(gated), 2)

    def test_the_rest_reading_of_0x1A0_is_standing(self):
        self.assertLessEqual(5, STANDSTILL_MMH)
        self.assertEqual(stop_start([g(0, 800, 5)]), 0)

    def test_engine_off_is_no_stop(self):
        self.assertIsNone(stop_start([g(0, 800, 0), g(1, 0, 0)]))


class OnARealStop(unittest.TestCase):
    """47 ends on a warm stop in the everyday state, engine running."""

    def test_the_figures_are_idledips_own(self):
        path = os.path.join(FIXTURES, "47_relearn_drive_z1.txt")
        rpm, oil, clt, gated = idledips.series(path)
        s = status(rpm, oil, clt, gated)
        self.assertIsNotNone(s["stop_s"])
        self.assertGreater(s["stop_s"], 60)
        t0 = gated[-1][0] - s["stop_s"]
        mean, _, _, _ = idledips.roughness(gated, t_from=max(t0, gated[-1][0] - 60))
        self.assertAlmostEqual(s["idle_health"], mean * 50.0)
        _, total, _ = idledips.misfires(gated, t_from=t0)
        self.assertEqual(s["misf_total"], total)
        line = fmt(s, "12:00:00")
        self.assertIn("standing", line)
        self.assertIn("IdleHealth", line)

    def test_the_cylinders_are_0x605s_own(self):
        path = os.path.join(FIXTURES, "47_relearn_drive_z1.txt")
        rpm, oil, clt, gated = idledips.series(path)
        s = status(rpm, oil, clt, gated)
        t0 = gated[-1][0] - s["stop_s"]
        dev, weak, _, named = idledips.cylinders(gated, t_from=t0)
        self.assertEqual(s["cyl"]["share_pct"], [(d - 128) * 0.5 for d in dev])
        self.assertEqual(s["cyl"]["weak"], weak)
        self.assertEqual(s["cyl"]["named"], named)
        self.assertIn("weakest", fmt(s, "12:00:00"))


if __name__ == "__main__":
    unittest.main()


# --- --maf (plan.md 8ah) ------------------------------------------------------

from canlog import Frame  # noqa: E402
from livewatch import MAF_SECONDS, MafWatch  # noqa: E402


def idle_frames(t0, seconds, b6=37, b7=23, lamp=False, rpm=800):
    """A warm idle as the bus carries it: 0x280 and 0x288 every 10 ms,
    0x480 every 50 ms, b6 scattering by one bit as it does."""
    out = []
    n = int(seconds * 100)
    for i in range(n):
        t = t0 + i * 0.01
        q = int(rpm * 4)
        out.append((t, Frame(None, 0x280, bytes([1, 0, q & 0xFF, q >> 8, 0, 0x23, 0, b7]))))
        out.append((t, Frame(None, 0x288, bytes([0, 0x54, 0x10, 0, 0, 78, b6 + (i % 3 == 0), 0]))))
        if i % 5 == 0:
            out.append((t, Frame(None, 0x480, bytes([0, 0x08 if lamp else 0, 0, 0]))))
        if i % 20 == 0:
            out.append((t, Frame(None, 0x420, bytes([1, 0, 0, 160, 0x4D, 0, 0xFF, 0]))))  # oil 100 C
    return out


def run(w, frames):
    lines = []
    for t, f in frames:
        lines += w.feed(t, f)
    return lines


class MafWatchTimes(unittest.TestCase):
    def test_a_steady_idle_starts_nothing(self):
        w = MafWatch()
        self.assertEqual(run(w, idle_frames(1000.0, 60)), [])
        self.assertIsNone(w.t_pull)

    def test_the_lamp_starts_the_clock_and_two_minutes_end_it(self):
        w = MafWatch()
        lines = run(w, idle_frames(1000.0, 30))
        lines += run(w, idle_frames(1030.0, MAF_SECONDS + 5, lamp=True))
        self.assertAlmostEqual(w.t_pull, 1030.0, delta=0.06)
        self.assertTrue(any("METER OFF seen (the engine lamp)" in x for x in lines))
        self.assertTrue(any("PLUG BACK NOW" in x for x in lines))
        self.assertEqual(sum("s left" in x for x in lines), 3)

    def test_a_held_step_in_b6_starts_it_without_the_lamp(self):
        w = MafWatch()
        run(w, idle_frames(1000.0, 30))
        lines = run(w, idle_frames(1030.0, 8, b6=50))
        self.assertTrue(any("a step, b6 37 -> 50" in x for x in lines))
        self.assertAlmostEqual(w.t_pull, 1030.0, delta=2.5)

    def test_a_brief_spike_is_not_a_pull(self):
        w = MafWatch()
        run(w, idle_frames(1000.0, 30))
        run(w, idle_frames(1030.0, 0.5, b6=50))
        run(w, idle_frames(1030.5, 10))
        self.assertIsNone(w.t_pull)

    def test_start_now_counts_from_its_own_moment(self):
        w = MafWatch(start_now_at=1000.0)
        lines = run(w, idle_frames(1000.0, MAF_SECONDS + 1))
        self.assertTrue(any("PLUG BACK NOW" in x for x in lines))

    def test_the_restart_is_noted_after_the_pull(self):
        w = MafWatch(start_now_at=1000.0)
        lines = run(w, idle_frames(1000.0, 5))
        lines += run(w, idle_frames(1005.0, 2, rpm=0))
        lines += run(w, idle_frames(1007.0, 2))
        self.assertTrue(any("engine stopped" in x for x in lines))
        self.assertTrue(any("engine started" in x for x in lines))


class MafWatchOnRealIdles(unittest.TestCase):
    """No plug was ever pulled on these: the watch must stay quiet through
    their drives, their warm stops and the moving-off at idle on the clutch
    (49), and through 53's loads switched one at a time at a warm stop."""

    def test_no_false_pull(self):
        import canlog
        for name in ("49_warm_drive_z1.txt", "53_8h_loads_z1.txt"):
            frames = canlog.parse_file(os.path.join(FIXTURES, name))
            ms = canlog.unwrap_timestamps([f.ts_ms for f in frames])
            w, pulled = MafWatch(), []
            for m, f in zip(ms, frames):
                t = (m - ms[0]) / 1000.0
                w.feed(t, f)
                if w.t_pull is not None:
                    pulled.append((round(w.t_pull), w.why))
                    w = MafWatch()
            self.assertEqual(pulled, [], name)
