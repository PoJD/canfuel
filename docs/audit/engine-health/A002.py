"""Run from repo root with python3 -I docs/audit/engine-health/A002.py."""
import sys
from pathlib import Path

sys.path.insert(0, str(Path("tools").resolve()))
import cylscan as cy

data = cy.read("test/fixtures/80_fuel134b_z1.txt")
r, = [run for run in cy.idle_runs(data) if run.by_cut]
start = r.T[1]
end = r.T[r.cut.index(True)]
stop = start + 30 * int((end - 10 - start) // 30)


def stats(a, b):
    lo, hi = r.span(a, b)
    assert b <= end and not any(r.cut[lo:hi])
    dev = cy.deviation(r, lo, hi)
    groups = []
    for pair in ((1, 4), (2, 3)):
        values = [r.E[i] for i in range(lo, hi)
                  if r.E[i] is not None and r.cyl(i) in pair]
        groups.append((sum(x <= -cy.WEAK_RPM for x in values), len(values)))
    return dev, groups


print("Full run excluding masked strokes", cy.deviation(r))
print("Pair interval", start, stop, stats(start, stop))
for m, n in [(14, 19), (20, 25)]:
    print(m, n, stats(start + 60*m, start + 60*n))
minutes = [stats(start + 60*m, start + 60*(m+1))[0][2]
           for m in range(int((end-start)//60))]
print("Below -10", [(i, v) for i, v in enumerate(minutes) if v < -10])
assert all(v < -10 for v in minutes[19:25]) and len(minutes) == 25
print("Highest rolling minute after +20",
      max(cy.deviation(r, *r.span(start+i, start+i+60))[2]
          for i in range(1200, int(end-start)-59)))
