"""Reproduce the lambda and weak-stroke analysis, read only. Standard library.
Run from the root with python3 -I docs/audit/engine-health/A006.py [79 80 81].
"""
import bisect
from collections import defaultdict
from itertools import accumulate
from math import isfinite, nan
from pathlib import Path
import random
import statistics as st
import sys

sys.path.insert(0, str(Path("tools").resolve()))
import cylscan as cy
import swingscan as sw
import weakcontext as wc


class Fuel:
    """Local change in ECU counter volume per inferred event, in percent.

    A nonzero counter update can combine several increments. Estimate
    multiplicity from the run mean. No CAN frame is labelled by cylinder.
    The whole pre-mask mean only sets the scale for rounding multiplicity.
    """
    def __init__(self, cap, run, end, small=False):
        a, b = run.T[0], run.T[end]
        steps = [(t, q) for t, q in zip(cap.fuel.t, cap.fuel.v) if a <= t < b and q]
        self.unit = sum(q for _, q in steps) / end
        events = [(t, q, max(1, round(q/self.unit))) for t, q in steps]
        self.err = sum(k for _, _, k in events) - end
        self.t, q, h = zip(*(v for v in events if not small or v[2] <= 4))
        self.q = list(accumulate(q, initial=0))
        self.h = list(accumulate(h, initial=0))

    def change(self, t, width=0.30, gap=0.05):
        end = t-gap
        i, j, k = (bisect.bisect_left(self.t, s) for s in (end-4, end-width, end))
        n, m = self.h[k]-self.h[j], self.h[k]-self.h[i]
        if not (4 <= n <= 13 and m >= 60):
            return nan
        v = 100*((self.q[k]-self.q[j])*m / ((self.q[k]-self.q[i])*n) - 1)
        return v if abs(v) < 5 else nan


def corr(x, y):
    p = [(u, v) for u, v in zip(x, y) if isfinite(v)]
    return len(p), st.correlation(*zip(*p))


def timing(fuel, times, det, volts):
    # Centre the short window on the sample only for timing validation.
    def scan(signal):
        return {k: corr(signal, [fuel.change(t+k/20, gap=-0.15) for t in times])
                for k in range(-40, 41)}
    for sig, windows in ((det, [(-40, -20), (-4, 4), (20, 40)]),
                         (volts, [(-16, -4)])):
        cs = scan(sig)
        print("r0", len(times), cs[0], "peak (s,r)",
              [(k/20, round(cs[k][1], 3)) for lo, hi in windows
               for k in [max(range(lo, hi+1), key=lambda x: cs[x][1])]])


def counts(rows, cyl, values, depth=12):
    cells = [[0, 0] for _ in range(3)]
    for (_, c, e, _), v in zip(rows, values):
        if c in cyl and isfinite(v):
            k = 0 if v <= -1 else 2 if v >= 1 else 1
            cells[k][0] += e <= -depth
            cells[k][1] += 1
    return cells


def ratio(cells):
    (w, n), _, (v, m) = cells
    return (w*m)/(n*v) if n*v and m else nan


def display(label, cells):
    print(label, *(f"{w}/{n}={1000*w/n:.2f}" if n else "-" for w, n in cells),
          f"ratio {ratio(cells):.2f}")


def matched(rows, c, values, start):
    # Standard Mantel-Haenszel incidence rate ratio. Aggregate within
    # minute and the two b7 bands. Resample whole minutes, including
    # minutes without weak events. This is within-stop variation only.
    tab = defaultdict(lambda: [0]*4)
    for (t, cyl, e, load), v in zip(rows, values):
        if cyl != c or not isfinite(v) or abs(v) < 1:
            continue
        a = tab[int((t-start)//60), load <= 21]
        i = 0 if v < 0 else 2
        a[i] += e <= -cy.WEAK_RPM
        a[i+1] += 1
    minutes = [[0., 0.] for _ in range(int((rows[-1][0]-start)//60)+1)]
    for (i, _), (w, n, v, m) in tab.items():
        minutes[i][0] += w*m/(m+n)
        minutes[i][1] += v*n/(m+n)

    def estimate(sample):
        a, b = map(sum, zip(*sample))
        return a/b if b else float("inf")

    rng = random.Random(600)
    boot = sorted(estimate(rng.choices(minutes, k=len(minutes))) for _ in range(5000))
    print("MH by minute and b7", c, "ratio, block percentiles",
          *(round(x, 2) for x in (estimate(minutes), boot[125], boot[4874])))


def drive(nn):
    cap, (run,), (pts,) = sw.capture_series(nn)
    assert run.by_cut and cy.WEAK_RPM == 12
    start, end = run.T[0], run.cut.index(True)
    stop = run.T[end]
    rows = [(t, c, e, cap.ch["b7"].at(t)) for t, c, e, r, _ in cap.moments()
            if r is run and t < stop]
    path = str(Path(wc.VCDS_DIR) / sw.EXTRA_SESSIONS[nn][0])
    ((_, _, _, off, strength),), logs = wc.offsets(cap, [path])
    vs = dict(wc.vcds_samples(logs[path], off)["front probe V"])
    times, det = zip(*[(t, y) for t, y in pts if start <= t < stop])
    fuel = Fuel(cap, run, end)
    print("Drive", nn, "start, mask, offset, rpm r", start, stop, off, strength)
    print("counter unit, event count error, run intervals", fuel.unit, fuel.err, end)
    timing(fuel, times, det, [vs[t] for t in times])

    def sample(t, past):
        # Original +/-150 ms definition or the preceding 300 ms alone.
        j = bisect.bisect_left(times, t)
        if past:
            return det[j-1] if j and t-times[j-1] <= .30 else nan
        k = min((i for i in (j-1, j) if 0 <= i < len(times)),
                key=lambda i: abs(t-times[i]))
        return det[k] if abs(times[k]-t) <= .15 else nan

    near = [sample(t, False) for t, *_ in rows]
    prev = [sample(t, True) for t, *_ in rows]
    dose = [fuel.change(t) for t, *_ in rows]
    extra = [v if not isfinite(z) else nan for z, v in zip(prev, dose)]
    small = Fuel(cap, run, end, True)
    variants = [[fuel.change(t, width, gap) for t, *_ in rows]
                for width, gap in ((.30, 0), (.30, .10), (.20, .05), (.40, .05))]
    variants.append([small.change(t) for t, *_ in rows])
    # Negative controls shift the time series, preserving its local
    # structure. Only compare strokes at least 11 s from both edges.
    shifts = (0, -.7, .7, *[i/10 for i in range(-110, 111, 2) if abs(i) >= 30])
    check = [row for row in rows if row[1] in (2, 3) and start+11 <= row[0] < stop-11]
    for c in (2, 3):
        q = [row for row in check if row[1] == c]
        rr = [ratio(counts(q, (c,), [fuel.change(t+dt) for t, *_ in q])) for dt in shifts]
        far = sorted(x for x in rr[3:] if isfinite(x))
        print("control", c, "0, -0.7, +0.7, far median, far max, finite far shifts",
              *(round(x, 2) for x in [*rr[:3], st.median(far), max(far)]), len(far))
    print("Bins low, middle, high. Weak/strokes = per 1000")
    for group in ((1,), (2,), (3,), (4,), (1, 4), (2, 3)):
        for name, x in (("near", near), ("prior", prev), ("CAN", dose)):
            display(f"{group} {name}", counts(rows, group, x))
        if group not in ((2,), (3,)):
            continue
        c = group[0]
        matched(rows, c, dose, start)
        display("no prior VCDS", counts(rows, group, extra))
        print("sensitivity ratio gap0 gap100 width200 width400 small",
              *(round(ratio(counts(rows, group, x)), 2) for x in variants))
        for label, fn in (("early", lambda t, b: t-start < 600),
                          ("middle", lambda t, b: 600 <= t-start < 1200),
                          ("late", lambda t, b: 1200 <= t-start),
                          ("b7<=21", lambda t, b: b <= 21),
                          ("b7>21", lambda t, b: b > 21)):
            display(label, counts(rows, group,
                                  [v if fn(t, b) else nan
                                   for (t, _, _, b), v in zip(rows, dose)]))
        for depth in (10, 15, 18):
            display("depth "+str(depth), counts(rows, group, dose, depth))
    print(flush=True)


if __name__ == "__main__":
    for number in sys.argv[1:] or ("79", "80", "81"):
        drive(number)
