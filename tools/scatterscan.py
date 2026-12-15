#!/usr/bin/env python3
"""Each cylinder's small scatter at a warm standing idle, its large dips left
out -- the part of the unrest `open.md` sorts under A (all cylinders), read
cylinder by cylinder.

    python tools/scatterscan.py --stock
    python tools/scatterscan.py test/fixtures/76_*_z1.txt test/fixtures/77_*_z1.txt

The scatter is the RMS from each phase's median, in rpm, over the strokes
left when every fall of 12 rpm or more below its phase's median is removed
with the two strokes either side of it. It holds the measuring noise and the
neighbours' share; a supplementary figure, never a verdict alone.

`--stock` compares within the same stop on `54`-`66` (the original image):
each half minute is sorted by 3's level over its first 15 s (on its swell
below -15 %, calm above -10 %) and its scatter measured over the second 15 s
-- the same engine state measured apart in time, the windows not independent
experiments; the cylinders are cylscan's names.

A single file takes the first 24 minutes of its longest unbroken stop; the
phases 0-3 are the order of the samples in that stop, not cylinder numbers.
The naming for `76` and `77` is the one their fuel changes argue for
(`plan.md` Part 2, *`fuel34`*), a hypothesis that holds for those two
fixtures only; the real pairs are `pairscan.py`'s.

Written by an independent review (15/12/2026, during the `fuel34` write),
translated and committed at the owner's request.
"""
from pathlib import Path
from statistics import median, mean
from math import sqrt
import argparse
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import cylscan as cy  # noqa: E402

FIXTURES = Path(os.path.dirname(os.path.abspath(__file__))).parent / "test" / "fixtures"
#: the naming argued for `76` and `77`: (the stop's start, s; the cylinder
#: of phases 0-3)
REFS = {"76_fuel3_z1.txt": (2243.217, [3, 4, 2, 1]),
        "77_fuel13_z1.txt": (1471.488, [2, 1, 3, 4])}
#: on the series, where the measured part of a stop ends (a hand on the car
#: after it; the drives' documentation)
STOCK_END = {56: 3454, 63: 4365}


def frames(data, run, limit):
    """Half minutes of `run` with oil at 90 degC and over, the A/C off and no
    fuel cut: (start, middle, end) as stroke indices."""
    oil, ac = data["oil"], data["ac"]
    t = run.T[1]
    while t + 30 <= min(limit, run.T[-1]):
        i, j = run.span(t, t + 30)
        temps = [v for a, v in oil if t <= a < t + 30]
        loads = [v for a, v in ac if t <= a < t + 30]
        if (temps and mean(temps) >= 90 and loads and not any(loads)
                and not any(run.cut[i:j])):
            yield i, run.span(t, t + 15)[1], j
        t += 30


def scatter(run, i, j):
    """The four phases' scatter and all four together, rpm RMS."""
    center = [median(run.S[k] for k in range(i + (q - i) % 4, j, 4))
              for q in range(4)]
    e = [run.S[k] - center[k % 4] for k in range(i, j)]
    valid = [True] * len(e)
    for k, s in enumerate(e):
        if s <= -12:
            for a in range(max(k - 2, 0), min(k + 3, len(e))):
                valid[a] = False

    def rms(q):
        v = [x * x for k, x in enumerate(e)
             if valid[k] and (q is None or (i + k) % 4 == q)]
        if len(v) < 10:
            raise ValueError("too few usable strokes")
        return sqrt(mean(v))
    return [rms(q) for q in range(4)] + [rms(None)]


def avg(rows):
    return [mean(col) for col in zip(*rows)]


def fmt(row):
    return " ".join(f"{x:6.2f}" for x in row)


def stock():
    changes, caps = [], set()
    print("the series, on 3's swell less calm: cylinders 1, 2, 3, 4 and all")
    for n in range(54, 67):
        path, = FIXTURES.glob(f"{n}_*_z1.txt")
        data = cy.read(str(path))
        stop = STOCK_END.get(n, float("inf"))
        for nr, r in enumerate(cy.idle_runs(data), 1):
            if not r.named:
                continue
            lo, hi = [], []
            for i, h, j in frames(data, r, stop):
                d3 = cy.deviation(r, i, h)[3]
                if -15 <= d3 <= -10:
                    continue
                v = scatter(r, h, j)
                by_cyl = {r.cyl(k): v[k] for k in range(4)}
                (lo if d3 < -15 else hi).append(
                    [by_cyl[k] for k in (1, 2, 3, 4)] + [v[4]])
            if lo and hi:
                diff = [u - v for u, v in zip(avg(lo), avg(hi))]
                print(f"{n} stop {nr}, windows {len(lo):2}/{len(hi):2}",
                      fmt(diff), flush=True)
                changes.append(diff)
                caps.add(n)
    if not changes:
        raise ValueError("no stop with both states")
    print(f"stops {len(changes)}, drives {len(caps)}, "
          f"3 worse on its swell {sum(x[2] > 0 for x in changes)} times")
    print("median of the differences", fmt([median(c) for c in zip(*changes)]))


def single(path):
    data = cy.read(str(path))
    run = max(cy.idle_runs(data), key=lambda r: r.T[-1] - r.T[1])
    rows = [scatter(run, i, j)
            for i, _, j in frames(data, run, run.T[1] + 1440.001)]
    if not rows:
        raise ValueError("no usable half minute in the stop's first 24 minutes")
    v = avg(rows)
    print(path.name, f"from {run.T[1]:.3f} s, half minutes used {len(rows)}/48")
    print("phases 0, 1, 2, 3 and all", fmt(v))
    if path.name in REFS:
        t, labels = REFS[path.name]
        if abs(run.T[1] - t) < .002:
            print("named 1, 2, 3, 4 and all",
                  fmt([v[labels.index(c)] for c in (1, 2, 3, 4)] + [v[-1]]))
    print("phases sorted, calmest first", fmt(sorted(v[:4])))


def main():
    ap = argparse.ArgumentParser(
        description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--stock", action="store_true")
    ap.add_argument("paths", nargs="*", type=Path)
    a = ap.parse_args()
    if not a.stock and not a.paths:
        ap.error("give --stock or _z1 captures")
    if a.stock:
        stock()
    for p in a.paths:
        single(p)


if __name__ == "__main__":
    main()
