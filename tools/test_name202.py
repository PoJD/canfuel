"""name202.py: the cylinders named from VCDS block 202, with no cut."""
import os
import random
import unittest

import cutscan
import cylscan
import drivescan
import fixturesummary
import name202

HERE = os.path.dirname(os.path.abspath(__file__))
FIX = os.path.join(HERE, "..", "test", "fixtures")


def synthetic(slot2, noise, n=4000, seed=7):
    """Strokes every 37.5 ms with a random step each, and 202 sampled
    every 0.9 s as minus the last step of each cylinder, in VCDS's 1.8
    steps, on a clock 1.3 s behind the bus."""
    rnd = random.Random(seed)
    T = [i * 0.0375 for i in range(n)]
    S = [None] + [rnd.gauss(0.0, 6.0) for _ in range(n - 1)]
    samples = []
    t = 5.0
    while t < T[-1] - 5.0:
        i = int((t + 1.3) / 0.0375)
        seen = {}
        while len(seen) < 4:
            c = name202.ORDER[(i - slot2) % 4]
            seen.setdefault(c, S[i])
            i -= 1
        samples.append((t, [1.8 * round((-0.3 * seen[c] + rnd.gauss(0.0, noise)) / 1.8)
                            for c in (1, 2, 3, 4)]))
        t += 0.9
    return T, S, samples


class Synthetic(unittest.TestCase):
    def test_each_of_the_four_namings_is_found_with_its_clock(self):
        for slot2 in range(4):
            T, S, samples = synthetic(slot2, noise=1.5)
            found = name202.best_naming(T, S, samples[:70], 0.0, scan=2.0)
            got, _ = name202.verdict(found)
            self.assertEqual(got, slot2)
            self.assertAlmostEqual(found[slot2][1], 1.3, delta=0.04)

    def test_a_block_that_does_not_follow_the_strokes_names_nothing(self):
        T, S, samples = synthetic(1, noise=1.5)
        rnd = random.Random(3)
        shuffled = [(t, v) for (t, _), v in
                    zip(samples[:70], rnd.sample([v for _, v in samples], 70))]
        found = name202.best_naming(T, S, shuffled, 0.0, scan=2.0)
        self.assertIsNone(name202.verdict(found)[0])


@unittest.skipUnless(os.environ.get(fixturesummary.FULL_ENV),
                     "reads a whole capture; CI runs it")
class TheMinuteOf17December(unittest.TestCase):
    """`85`: 202 for a minute, seven minutes after the cut of injector 4."""

    def test_202_gives_the_names_the_cut_gave(self):
        cap = "85_image_z1.txt"
        run = [r for r in cylscan.idle_runs(cylscan.read(os.path.join(FIX, cap)))
               if r.T[0] < 4346.0 < r.T[-1]][0]
        g = cutscan.read_vcds(os.path.join(
            FIX, "vcds", "vcds-image-wheel-202-203-204.csv"))["202"]
        samples = [(t, [float(x) for x in v[:4]]) for t, v in g]
        found = name202.best_naming(run.T, run.S, samples, 4346.14)
        slot2, _ = name202.verdict(found)
        (t0, t1), cyl = cylscan.KNOWN_CUTS[cap]
        self.assertTrue(run.name_by_cut(t0, t1, cyl))
        self.assertEqual(slot2, run.slot2)
        # a wrong minute of the same idle names nothing
        self.assertIsNone(name202.verdict(
            name202.best_naming(run.T, run.S, samples, 4146.0))[0])

    def test_202_alone_reads_the_stop_as_the_cut_did(self):
        """The audit's A011.1: with the cut withheld the rule read the
        first 25 minutes with 2's deficit on 3 (+1.68 / -10.81 / +8.17 /
        +0.97 for 1, 3, 4, 2). 202's registered stroke gives the cut's
        row, and with neither the run has no names."""
        cap = "85_image_z1.txt"
        data = cylscan.read(os.path.join(FIX, cap))
        cut, bound = cylscan.KNOWN_CUTS.pop(cap), cylscan.NAMED_202.pop(cap)
        try:
            bare = [r for r in cylscan.idle_runs(data) if r.T[0] < 4346.0 < r.T[-1]][0]
            self.assertFalse(bare.named)
            g = cutscan.read_vcds(os.path.join(FIX, "vcds", bound[4]))["202"]
            samples = [(t, [float(x) for x in v[:4]]) for t, v in g]
            slot2, lines, found = name202.confirm(data, bare, samples, 4346.14)
            self.assertIsNotNone(slot2, lines)
            self.assertIn("1 and 4 where 202 puts them", " ".join(lines))
            entry = name202.binding(bare, samples, 4346.14, slot2, found, bound[4])
            self.assertEqual(entry, bound)
            cylscan.NAMED_202[cap] = entry
            run = [r for r in cylscan.idle_runs(data) if r.T[0] < 4346.0 < r.T[-1]][0]
        finally:
            cylscan.KNOWN_CUTS[cap], cylscan.NAMED_202[cap] = cut, bound
        self.assertTrue(run.by_202 and not run.by_cut and run.named)
        got = cylscan.deviation(run, *run.span(2051.163, 3551.163))
        for c, want in ((1, 8.17), (3, 0.97), (4, 1.68), (2, -10.81)):
            self.assertAlmostEqual(got[c], want, places=2)
        # and the cut, where both are registered, says the same
        both = [r for r in cylscan.idle_runs(data) if r.T[0] < 4346.0 < r.T[-1]][0]
        self.assertTrue(both.by_cut and both.slot2 == run.slot2)

    def test_the_drive_takes_202s_names_too(self):
        """`drivescan.py` counts the strokes its own way: the stroke 202
        registered names its whole engine run there as the cut does, for
        every stroke of the drive, and with neither nothing is named."""
        cap = "85_image_z1.txt"
        path = os.path.join(FIX, cap)
        by_cut = drivescan.Drive(drivescan.read(path))
        self.assertIsNotNone(by_cut.cut)
        cut = cylscan.KNOWN_CUTS.pop(cap)
        try:
            by_202 = drivescan.Drive(drivescan.read(path))
            bound = cylscan.NAMED_202.pop(cap)
            try:
                bare = drivescan.Drive(drivescan.read(path))
            finally:
                cylscan.NAMED_202[cap] = bound
        finally:
            cylscan.KNOWN_CUTS[cap] = cut
        self.assertIsNone(by_202.cut)
        self.assertEqual(by_202.SLOT2, by_cut.SLOT2)
        self.assertTrue(any(x is not None for x in by_202.SLOT2))
        self.assertTrue(all(x is None for x in bare.SLOT2))


if __name__ == "__main__":
    unittest.main()
