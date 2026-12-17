#!/usr/bin/env python3
"""Tests for cylscan.py -- every stroke of an idle put to its cylinder.

Synthetic streams hold the three rules the reading rests on: the stroke
count does not slip across held values and missing frames, the crank
wheel's alternation is taken out, and a stroke's loss is gathered back from
the slot before its own. Two real captures hold what the corpus is read by:
the injector cut names cylinder 4 where the strongest slot named cylinder 2,
group 014's rises fall on cylinder 3, and the overrun shows the wheel.
"""

from __future__ import annotations

import fixturecache  # noqa: F401 -- before any canlog import; see its docstring
import os
import unittest

import cylscan
from cylscan import (FIRING_ORDER, OWN_SHARE, STROKE_RPM, WHEEL_ALT, Run,
                     deviation, invert, track, weak)
from idledips import FIXTURES

FRAME_S = 0.01065


def stream(stroke_rpm, drop_every=0):
    """0x280 samples (t, rpm, throttle, speed) for a list of per-stroke
    speeds: each value is reported from the end of its stroke on, on the
    frame grid, some frames lost."""
    edges, t = [], 0.0
    for r in stroke_rpm:
        t += 30.0 / r
        edges.append(t)
    out, k, n = [], 0, 0
    t = edges[0]
    while t < edges[-1]:
        while k + 1 < len(edges) and edges[k + 1] <= t:
            k += 1
        n += 1
        if not (drop_every and n % drop_every == 0):
            out.append((t, stroke_rpm[k], 35, 0))
        t += FRAME_S
    return out


def pattern_run(p, strokes=2000, rpm=800.0):
    """A Run whose steps repeat p (in firing order from cylinder 2's slot:
    2, 1, 3, 4) around `rpm`."""
    level, ev = rpm, []
    for k in range(strokes):
        level += p[k % 4]
        if k % 4 == 3:
            level = rpm          # p sums to nothing; keep rounding out
        ev.append((k * 30.0 / rpm, level, k))
    return Run(ev)


class Counting(unittest.TestCase):

    def test_no_slip_across_held_values_and_lost_frames(self):
        # a period-4 pattern, two neighbours equal now and then (a held
        # value), one frame in 17 lost
        base = [800.0, 812.0, 790.0, 778.0]
        rpm = []
        for k in range(4000):
            v = base[k % 4] + (k * 7 % 5) * 0.25
            if k % 53 == 20:
                v = rpm[-1]
            rpm.append(v)
        ev = track(stream(rpm, drop_every=17), 0, None)
        self.assertGreater(len(ev), 3500)
        # the value of stroke k is base[k % 4] and a little: every event's
        # index has to sit on the slot its value came from
        first = ev[0][2]
        slot_of = {}
        for _, r, k in ev:
            q = min(range(4), key=lambda j: abs(base[j] + 0.5 - r))
            slot_of.setdefault((k - first) % 4, []).append(q)
        for q, seen in slot_of.items():
            top = max(set(seen), key=seen.count)
            self.assertGreater(seen.count(top) / len(seen), 0.97)
        self.assertEqual(len({max(set(s), key=s.count)
                              for s in slot_of.values()}), 4)

    def test_invert_undoes_the_spread(self):
        d = [3.0, -5.0, 0.5, 1.5]
        p = [OWN_SHARE * d[k] + (1 - OWN_SHARE) * d[(k + 1) % 4] for k in range(4)]
        for got, want in zip(invert(p), d):
            self.assertAlmostEqual(got, want, places=9)


class Deviation(unittest.TestCase):

    def steps(self, d, rpm=800.0):
        """Steps in slot order 2, 1, 3, 4 for deviations d by cylinder, the
        wheel's alternation added."""
        alt = WHEEL_ALT * rpm
        wheel = {1: -alt, 3: alt, 4: -alt, 2: alt}
        order = (2, 1, 3, 4)
        return [OWN_SHARE * d[c] + (1 - OWN_SHARE) * d[order[(i + 1) % 4]]
                + wheel[c] for i, c in enumerate(order)]

    def test_the_wheel_is_taken_out(self):
        # 1 and 4 level with the mean: the raw steps put both 1.7 rpm under
        d = {1: 0.0, 3: -2.0, 4: 0.0, 2: 2.0}
        run = pattern_run(self.steps(d))
        self.assertTrue(run.named)
        got = deviation(run)
        for c in FIRING_ORDER:
            self.assertAlmostEqual(got[c], 100.0 * d[c] / STROKE_RPM, delta=0.4)

    def test_the_wheel_alone_names_nothing(self):
        # four equal cylinders: slots 2 and 3 are both the strongest
        run = pattern_run(self.steps({1: 0.0, 3: 0.0, 4: 0.0, 2: 0.0}))
        self.assertFalse(run.named)

    def phases_run(self, phases, rpm=800.0):
        """A Run of `pattern_run`'s kind through several phases, each
        (strokes, deviations by cylinder)."""
        level, ev, k = rpm, [], 0
        for n, d in phases:
            p = self.steps(d, rpm)
            for _ in range(n):
                level += p[k % 4]
                if k % 4 == 3:
                    level = rpm
                ev.append((k * 30.0 / rpm, level, k))
                k += 1
        return Run(ev)

    def test_a_weak_start_names_an_even_floor_after_it(self):
        # `58`'s stop: 3 weak for its first minutes, then level for the
        # rest -- the whole run's margin is too small, its first windows
        # name it
        even = {1: 0.0, 3: 0.0, 4: 0.0, 2: 0.0}
        run = self.phases_run([(2000, {1: 1.0, 3: -4.0, 4: 0.0, 2: 3.0}),
                               (8000, even)])
        self.assertTrue(run.named)
        self.assertTrue(run.by_windows)
        i0 = 2400
        got = deviation(run, i0)
        for c in FIRING_ORDER:
            self.assertAlmostEqual(got[c], 0.0, delta=0.4)
        self.assertLess(deviation(run, 1, 1990)[3], -9.0)

    def test_windows_that_disagree_name_nothing(self):
        # a weak 3 at the start, a weak 1 later: one slot cannot hold both
        run = self.phases_run([(2000, {1: 1.0, 3: -4.0, 4: 0.0, 2: 3.0}),
                               (4000, {1: -4.0, 3: 3.0, 4: 0.0, 2: 1.0}),
                               (6000, {1: 0.0, 3: 0.0, 4: 0.0, 2: 0.0})])
        self.assertFalse(run.named)

    def test_a_weak_three_is_not_read_as_a_weak_four(self):
        # `46`'s shape: 3 gives 10 % less, 4 hardly less, 2 and 1 more
        d = {1: 1.2, 3: -3.5, 4: -0.9, 2: 3.2}
        run = pattern_run(self.steps(d))
        got = deviation(run)
        self.assertAlmostEqual(got[3], -10.3, delta=0.5)
        self.assertAlmostEqual(got[4], -2.6, delta=0.5)
        # without the wheel taken out the same steps would put 4 below 3:
        # that is the reading this tool replaces
        raw = dict(zip((2, 1, 3, 4), self.steps(d)))
        self.assertLess(raw[4], raw[3])

    def test_a_weak_stroke_is_put_to_its_own_cylinder(self):
        d = {1: 0.0, 3: -1.0, 4: 0.0, 2: 1.0}
        p = self.steps(d)
        level, ev = 800.0, []
        for k in range(4000):
            level += p[k % 4]
            if k % 4 == 3:
                level = 800.0
            r = level
            if k % 400 == 202:              # cylinder 3's slot (2, 1, 3, 4)
                r = level - 20.0
            ev.append((k * 0.0375, r, k))
        run = Run(ev)
        w, n = weak(run)
        self.assertEqual(w[3], 10)
        self.assertEqual(w[1] + w[2] + w[4], 0)


class NamedByAKnownCut(unittest.TestCase):
    """`KNOWN_CUTS`: on an image that moves the fuel factor the strongest
    slot is not 2 (`79`: 1 the strongest), and the owner's cut of one
    injector names the run instead."""

    def run_with_cut(self, d, cut_cyl, strokes=6000, cut_from=5000, cut_len=600):
        steps = Deviation.steps(None, d)
        order = (2, 1, 3, 4)
        level, ev = 800.0, []
        for k in range(strokes):
            s = steps[k % 4]
            if cut_from <= k < cut_from + cut_len:
                # a dead stroke, the three live ones making it up
                s += -25.0 if order[k % 4] == cut_cyl else 25.0 / 3.0
            level += s
            if k % 4 == 3:
                level = 800.0
            ev.append((k * 30.0 / 800.0, level, k))
        return Run(ev), cut_from * 30.0 / 800.0, (cut_from + cut_len) * 30.0 / 800.0

    def test_the_cut_names_a_run_whose_strongest_slot_is_not_two(self):
        # 1 the strongest, 2 the weakest: the rule would call 1 "2"
        d = {1: 3.0, 3: -1.0, 4: 1.0, 2: -3.0}
        run, t0, t1 = self.run_with_cut(d, 4)
        self.assertTrue(run.name_by_cut(t0 + 2.0, t1 - 2.0, 4))
        self.assertTrue(run.by_cut and run.named)
        self.assertEqual(cylscan.cut_cylinder(run), 4)
        got = deviation(run, 1, int(4900))
        self.assertEqual(max(got, key=got.get), 1)
        self.assertEqual(min(got, key=got.get), 2)
        self.assertAlmostEqual(got[1], 100.0 * 3.0 / STROKE_RPM, delta=0.5)

    def test_an_interval_outside_the_run_names_nothing(self):
        d = {1: 3.0, 3: -1.0, 4: 1.0, 2: -3.0}
        run, t0, t1 = self.run_with_cut(d, 4)
        slot2 = run.slot2
        self.assertFalse(run.name_by_cut(t1 + 1000.0, t1 + 1010.0, 4))
        self.assertEqual(run.slot2, slot2)
        self.assertFalse(run.by_cut)

    def test_no_dead_slot_names_nothing(self):
        d = {1: 3.0, 3: -1.0, 4: 1.0, 2: -3.0}
        run, t0, t1 = self.run_with_cut(d, 4)
        self.assertFalse(run.name_by_cut(10.0, 40.0, 4))

    def test_79s_cut_of_four_names_its_warm_stop(self):
        data = cylscan.read(os.path.join(FIXTURES, "79_fuel134_z1.txt"))
        run = max(cylscan.idle_runs(data), key=lambda r: r.T[-1] - r.T[0])
        self.assertTrue(run.by_cut)
        self.assertEqual(cylscan.cut_cylinder(run), 4)
        got = deviation(run)
        # 1 the strongest, as the factor on 1, 3 and 4 against 2 predicts
        self.assertEqual(max(got, key=got.get), 1)

    def test_79s_minutes_mark_the_cut_and_keep_the_limit_unrounded(self):
        # A001: a minute holding the cut is not the stop before it, and
        # minute 20's -9.995 prints as -10.0 but is not under -10
        import io
        data = cylscan.read(os.path.join(FIXTURES, "79_fuel134_z1.txt"))
        runs = cylscan.idle_runs(data)
        out = io.StringIO()
        cylscan.report("79", data, runs, minutes=True, out=out)
        marked = [ln.split("min")[0].strip() for ln in out.getvalue().splitlines()
                  if ln.rstrip().endswith("cut in it")]
        self.assertEqual(marked, ["+29.0", "+30.0"])
        run = max(runs, key=lambda r: r.T[-1] - r.T[0])
        t0 = run.T[1]
        under = [m for m in range(29)
                 if deviation(run, *run.span(t0 + 60.0 * m, t0 + 60.0 * m + 60.0))[2] < -10.0]
        self.assertEqual(under, list(range(21, 29)))


class NamedByBlock202OrNotAtAll(unittest.TestCase):
    """The audit's A011.1: on an image that moves the fuel factor the
    strongest slot is whichever cylinder the image and the wheel make it,
    so a run is named by a cut, by 202's stroke, or not at all."""

    #: about `85`'s warm stop, in rpm of step: 1 +8 %, 2 -11 %
    D = {1: 2.8, 3: 0.5, 4: 0.6, 2: -3.9}

    def stop(self):
        return pattern_run(Deviation.steps(None, self.D))

    def test_the_rule_ends_with_75(self):
        self.assertFalse(cylscan.rule_void("75_idle860_z1.txt"))
        self.assertTrue(cylscan.rule_void("76_fuel3_z1.txt"))
        self.assertTrue(cylscan.rule_void("86_next_z1.txt"))
        self.assertTrue(cylscan.rule_void("123_later_z1.txt"))
        self.assertFalse(cylscan.rule_void(None))
        self.assertFalse(cylscan.rule_void("idle_z1.txt"))

    def test_the_rule_would_put_2s_name_on_3(self):
        # as on `85`'s first 25 minutes: 3's raw step is the largest
        run = self.stop()
        self.assertTrue(run.named)
        self.assertEqual(run.slot2, 2)             # 3's slot of 2, 1, 3, 4
        self.assertLess(deviation(run)[3], -8.0)   # 2's deficit, called 3's
        run.rule_void = True
        self.assertFalse(run.named)

    def test_one_stroke_names_the_run_whichever_cylinder_is_strong(self):
        for i in (400, 401, 402, 403):
            run = self.stop()
            run.rule_void = True
            self.assertTrue(run.name_by_stroke(run.T[i] + 0.004,
                                               (2, 1, 3, 4)[i % 4]))
            self.assertTrue(run.by_202 and run.named)
            self.assertEqual(run.slot2, 0)
            got = deviation(run)
            for c in FIRING_ORDER:
                self.assertAlmostEqual(got[c], 100.0 * self.D[c] / STROKE_RPM,
                                       delta=0.4)

    def test_a_stroke_outside_the_run_names_nothing(self):
        run = self.stop()
        run.rule_void = True
        self.assertFalse(run.name_by_stroke(run.T[-1] + 60.0, 2))
        self.assertFalse(run.by_202 or run.named)

    def test_a_cut_keeps_its_names(self):
        run = self.stop()
        run.by_cut = True
        slot2 = run.slot2
        self.assertFalse(run.name_by_stroke(run.T[400], 4))
        self.assertEqual(run.slot2, slot2)

    def test_the_registry_names_the_run_that_holds_its_stroke(self):
        steps = Deviation.steps(None, self.D)
        level, rpm = 800.0, []
        for k in range(2400):
            level = 800.0 if k % 4 == 3 else level + steps[k % 4]
            rpm.append(level)
        data = {"e": stream(rpm), "fuel": [], "oil": [], "ac": []}
        runs = cylscan.idle_runs(dict(data, file="75_x_z1.txt"))
        self.assertTrue(len(runs) == 1 and runs[0].named)       # the rule
        name = "86_x_z1.txt"
        runs = cylscan.idle_runs(dict(data, file=name))
        self.assertFalse(runs[0].named)                         # no guess
        t = runs[0].T[300]
        for c in FIRING_ORDER:
            cylscan.NAMED_202[name] = (t, c, -0.5, -0.2, "x.csv")
            try:
                run = cylscan.idle_runs(dict(data, file=name))[0]
            finally:
                del cylscan.NAMED_202[name]
            self.assertTrue(run.by_202 and run.named)
            self.assertEqual(run.cyl(300), c)
        cylscan.NAMED_202[name] = (t + 600.0, 2, -0.5, -0.2, "x.csv")
        try:
            self.assertFalse(cylscan.idle_runs(dict(data, file=name))[0].named)
        finally:
            del cylscan.NAMED_202[name]


class Corpus(unittest.TestCase):

    @classmethod
    def setUpClass(cls):
        cls.cold = cylscan.read(os.path.join(FIXTURES, "41_item6d_cold_cut_z1.txt"))
        cls.runs = cylscan.idle_runs(cls.cold)

    def test_one_run_holds_the_whole_idle_and_the_cut_names_four(self):
        run = max(self.runs, key=len)
        self.assertGreater(run.T[-1] - run.T[1], 600.0)
        self.assertTrue(run.named)
        # named by its strongest slot being cylinder 2; the cut was on 4
        self.assertEqual(cylscan.cut_cylinder(run), 4)

    def test_cylinder_three_gives_the_least_and_has_the_weak_strokes(self):
        run = max(self.runs, key=len)
        d = deviation(run)
        self.assertLess(d[3], -10.0)
        self.assertEqual(min(d, key=d.get), 3)
        w, _ = weak(run)
        self.assertGreater(w[3], w[1] + w[2] + w[4] - 1)

    def test_what_014_counted_was_cylinder_three(self):
        got = cylscan.misfires_014(
            os.path.join(FIXTURES, "vcds", "vcds-step6d-cold-cut-014-001-003.csv"),
            self.cold, self.runs)
        self.assertGreater(len(got), 40)
        on3 = sum(1 for x in got if x[1] == 3)
        self.assertGreater(on3 / len(got), 0.65)

    def test_the_wheel_alternates_where_nothing_burns(self):
        data = cylscan.read(os.path.join(FIXTURES, "43_stockmap_drive2_z1.txt"))
        rows = cylscan.wheel_windows(data)
        self.assertGreaterEqual(len(rows), 10)
        rel = sorted(a / r for r, a in rows)
        self.assertAlmostEqual(rel[len(rel) // 2], WHEEL_ALT, delta=0.0002)

    def test_the_wheel_reads_two_and_three_high_and_nothing_else(self):
        data = cylscan.read(os.path.join(FIXTURES, "37_item5_drive3_z1.txt"))
        got, linked = cylscan.wheel_named(data)
        self.assertGreaterEqual(linked, 1)
        for c, sign in ((1, -1), (3, 1), (4, -1), (2, 1)):
            mean = sum(got[c]) / len(got[c])
            self.assertAlmostEqual(mean, sign * WHEEL_ALT, delta=0.0004)


class TheHeaderClockForAStandingLog(unittest.TestCase):
    """55's home stop: 014 001 003 taken wholly at a standing idle, which
    engine speed aligns 2.6 s out (5,210.7 s); its header against the drive
    log's sets it at 5,208.2 s, and only that puts the rises where the
    driving logs of the same session put theirs, on 3."""

    def test_the_offset_from_the_header_puts_the_rises_on_three(self):
        data = cylscan.read(os.path.join(FIXTURES, "55_8ad_harness_drive_z1.txt"))
        runs = cylscan.idle_runs(data)
        log = os.path.join(FIXTURES, "vcds", "vcds-step8ad-home-stop-014-001-003.csv")
        got = cylscan.misfires_014(log, data, runs, offset=5208.2)
        self.assertEqual(len(got), 18)
        self.assertGreaterEqual(sum(1 for x in got if x[1] == 3), 15)
        by_speed = cylscan.misfires_014(log, data, runs)
        self.assertLess(sum(1 for x in by_speed if x[1] == 3), 12)

    def test_offset_needs_a_vcds_log(self):
        with self.assertRaises(SystemExit):
            cylscan.main(["--offset", "1", "x.txt"])


if __name__ == "__main__":
    unittest.main()
