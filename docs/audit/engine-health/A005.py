"""Run from the root with python3 -I docs/audit/engine-health/A005.py."""
import sys
from pathlib import Path

sys.path.insert(0, str(Path("tools").resolve()))
import cutscan
import cylscan as cy
import swingscan as sw
import weakcontext as wc


def intervals(g, a, b):
    for (t, x), (u, y) in zip(g, g[1:]):
        if a <= t < u <= b and u-t <= 2.5:
            active = all(z[3].startswith("aktiv") for z in (x, y))
            yield t, u, active, max(0, int(y[2])-int(x[2])) / 12


def report(g, a, b):
    rows = list(intervals(g, a, b))
    seconds = sum(u-t for t, u, on, _ in rows if on)
    events = sum(n for _, _, on, n in rows if on)
    print(round(a, 2), round(b, 2), round(seconds, 2), events,
          round(60*events/seconds, 3) if seconds else None)


# Same length, anchored to the first high count during each deliberate cut.
for name in ("fuel134", "fuel134b", "fuel134-adv8"):
    suffix = "-2" if name.endswith("adv8") else ""
    path = f"test/fixtures/vcds/vcds-{name}-014-033-003{suffix}.csv"
    g = cutscan.read_vcds(path)["014"]
    end = next(t for t, f in g if int(f[2]) >= 120) - 15
    print(name, "25 min ending 15 s before 014 >= 120")
    report(g, end-1500, end)

cap, (r,), (det,) = sw.capture_series("81")
start = r.T[1]
cut = r.T[r.cut.index(True)]
off = wc.offsets(cap, [path])[0][0][3]
print("start, cut, offset", start, cut, off)
g = [(t+off, f) for t, f in g]
report(g, start, cut-5)
resume = r.T[len(r.cut)-1-r.cut[::-1].index(True)] + 5
report(g, resume, r.T[-1])
print("eligible pairs and depth bins")
bins = [[0, 0] for _ in range(5)]
for t, u, on, n in intervals(g, start, r.T[-1]):
    if not on or not (u <= cut-5 or t >= resume):
        continue
    a, b = r.span(t-cy.LAG_BEFORE_S, u-cy.LAG_AFTER_S)
    depth = -min(e for e in r.E[a:b] if e is not None)
    cell = bins[sum(depth >= lim for lim in (8, 12, 18, 25))]
    cell[0] += n > 0
    cell[1] += 1
print(bins, sum(k for _, k in bins))
for a, b in [(0, 8), (8, 13), (13, 21), (21, 26)]:
    report(g, start+a*60, start+b*60)
for a, b in [(start, cut), (start, start+600), (start+600, start+1200),
             (start+1200, cut)]:
    span = r.span(a, b)
    print(cy.deviation(r, *span), cy.weak(r, *span))
print("2 below -10", [m for m in range(int((cut-start)//60))
                      if cy.deviation(r, *r.span(start+60*m, start+60*(m+1)))[2] < -10])
for stop in (cut, r.T[-1]):
    mom = [(t, c, e) for t, c, e, run, _ in cap.moments() if run is r and t < stop]
    for phase, xs in wc.phase_bins(mom, det).items():
        print(stop, phase, [(c, sum(e <= -cy.WEAK_RPM for k, e in xs if k == c),
                             sum(k == c for k, e in xs)) for c in (2, 3)])
