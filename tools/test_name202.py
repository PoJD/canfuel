"""name202.py: the cylinders named from VCDS block 202, with no cut."""
import os
import random
import unittest

import cutscan
import cylscan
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


if __name__ == "__main__":
    unittest.main()
