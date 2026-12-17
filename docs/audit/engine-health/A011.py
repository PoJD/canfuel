"""Reproduce A011 at 0c604e54. Run at the canfuel root, standard library only.

python3 -I docs/audit/engine-health/A011.py [path-to-private-original] [--row]
No output file. The optional firmware checks use transient copies in memory.
"""
from bisect import bisect_right
from hashlib import sha256
from itertools import groupby
from pathlib import Path
from statistics import median, mean
import argparse
import re
import sys

sys.path[:0] = [str(Path(p).resolve()) for p in ("tools", "ecu")]
import altfactor as af
import changecheck as cc
import cutscan
import cylscan as cy
import drivescan as ds
import name202 as nm
import pairscan as ps
import swingscan as sw

FIX = Path("test/fixtures")
CAP = str(FIX / "85_image_z1.txt")
V = FIX / "vcds"


def path(key):
    return str(V / ("vcds-image-" + key + ".csv"))


def log(key):
    return cutscan.read_vcds(path(key))


def software(filename):
    import m59img as m
    import m96dis as dis
    rom = Path(filename).read_bytes()
    if sha256(rom).hexdigest() != m.ORIGINAL_SHA256:
        raise ValueError("V04 original required")
    current = "fuel134-adv8-swing6-throttle"
    fuel = "fuel34b-adv8-swing6-throttle-gate"
    images = []
    for recipe in (current, fuel, fuel + "-wot", current + "-gate-wot"):
        img, changes = m.shaped(rom, recipe)
        assert not m.verify(rom, img, None, recipe=recipe)
        images.append(img)
        print(recipe, len(changes), sha256(img).hexdigest())

    def difference(x, y):
        return {i for i, (a, b) in enumerate(zip(x, y))
                if a != b and not m.BALANCE[0] <= i < m.BALANCE[1]}

    old, no_wot, new, fallback = images
    d = difference(old, new)
    assert d == ({m.CYL_MASK} | set(range(0x92de, 0x92ee))
                 | {0x9380, 0x9381} | set(m.WOT_CELLS))
    assert difference(no_wot, new) == set(m.WOT_CELLS)
    print("against 85 / fuel fallback / no WOT", len(d),
          len(difference(new, fallback)), len(difference(new, no_wot)))
    print("mask", old[0x6d8c], new[0x6d8c], "gate", list(new[0x9380:0x9388]))
    print("last fuel row", m.table(new, 0x92cc)[-1][-1])
    for slot in (0x440, 0x448, 0x454):
        a = 0x855a + slot
        print("slot", hex(slot), hex(int.from_bytes(rom[a:a+2], "little")))
    for a, b in ((0x20f85, 0x20fe5), (0x1f08a, 0x1f0d0),
                 (0x125d4, 0x125d7), (0x2de90, 0x2dea3)):
        print(dis.listing(rom, a, b))
    xa, ya, addr, base = m.table(old, 0xb72c)
    assert tuple(k*40 for k in xa[2]) == m.SPARK_MAP_RPM
    assert tuple(ya[2]) == m.SPARK_MAP_LOAD and addr == m.SPARK_MAP_DATA
    out = m.table(new, 0xb72c)[-1]
    delta = [[0.75*(v-u) for u, v in zip(x, y)] for x, y in zip(base, out)]
    return xa[2], ya[2], delta


def idle(data):
    run = ps.longest_stop(data)
    samples = [(t, list(map(float, s[:4]))) for t, s in log("wheel-202-203-204")["202"]]
    for part in (samples, samples[:33], samples[33:]):
        found = nm.best_naming(run.T, run.S, part, 4346.14)
        print("202", len(part), found, nm.verdict(found))
        if part is samples:
            assert run.by_cut and nm.verdict(found)[0] == run.slot2
    print("cut", run.slot2, cy.deviation(run))
    # Simulate the input known to idle_runs before the physical cut.
    short = dict(data, file=None, e=[q for q in data["e"] if q[0] < 3870])
    guess = ps.longest_stop(short)
    assert guess.T[1] == run.T[1] and guess.named
    for r in (run, guess):
        x, y, i, j = ps.interval(r, 0, 1500)
        print("first 25", x, y, r.slot2, r.named, cy.deviation(r, i, j))
    for start, duration in [(0, 1500), (0, 1800), (0, 300), (1200, 300)]:
        x, y, i, j = ps.interval(run, start, duration)
        w, n = cy.weak(run, i, j)
        print("interval", x, y, cy.deviation(run, i, j), w, n,
              "per 1000", [1000*sum(w[c] for c in p)/sum(n[c] for c in p)
                           for p in ((1,4), (2,3), (1,2,3,4))])
    print("pre-cut", ps.rates(data, run, before_cut=True), ps.rates_by_cut(data, run))
    for key, lo, hi in (("014-033-003-2", 230, 1730), ("swing-033", 0, 181)):
        vc = log(key)
        q = [(t, x) for t, x in sw.controller(vc, standing=key.startswith("swing"))
             if lo <= t < hi]
        print(key, len(q), sw.shape(q)["sd"], sw.crossings(vc, lo, hi))
    for key in ("before-032-055-006", "end-032-055-006", "konec-032-055"):
        print(key, {g: (v[0][1], v[-1][1]) for g, v in log(key).items()})
    faults = sorted(V.glob("vcds-image-*-faults-*.txt"))
    codes = [re.findall(rb'P[0-9]{4}', p.read_bytes()) for p in faults]
    print("fault reads", len(faults), codes.count([]), codes.count([b'P1240']))
    home = log("home-014-203-204")
    for mask in (1, 16, 32):
        t, f = next((t, f) for t, f in home["204"] if int(f[0], 2) & mask)
        print("204", mask, t, f[0], "CAN", t+4547.38)
    for k, off in (("home-014-203-204", 4547.38), ("home-004-014-204", 6293.08)):
        for shift in (-0.1, 0, 0.1):
            hits = cy.misfires_014(path(k), data, cy.idle_runs(data), offset=off+shift)
            print(k, shift, [(round(t, 2), e) for t, _, e, _ in hits])


def pulls(data, surface):
    e = data["e"]
    et = [q[0] for q in e]
    def full(i):
        return e[i][2] >= ds.PULL_THROTTLE and data["b7"][i] >= ds.PULL_B7
    spans = []
    for flag, inds in groupby(range(len(e)), full):
        if flag:
            slots = list(inds)
            a, b = et[slots[0]], et[slots[-1]]
            if b-a >= ds.PULL_MIN_S:
                spans.append((a, b))
    def number(t):
        return next((j for j, (a, b) in enumerate(spans, 1) if a <= t <= b), 0)
    rows = ds.pulls(data)
    scores = [cc.wot_pulls([q for q in rows if q[0] == j]) for j in range(1,len(spans)+1)]
    gears = [1+bisect_right(ds.GEAR_EDGES, median(q[2] for q in rows if q[0]==j))
             for j in range(1,len(spans)+1)]
    print("CAN", len(spans), "through 5270", sum(a<5270 for a,b in spans),
          "whole classes", "".join(scores), "b7", cc.wot_b7(rows))
    air, load, pairs = [], [], []
    for key, o14, o3 in (("014-033-003",143.42,143.41), ("014-033-003-2",1825.12,1825.11)):
        vc = log(key)
        for group, off in (("014",o14), ("003",o3)):
            # Local fit to the midpoint of the displayed 40 rpm interval.
            pts = [(t,float(f[0])+20) for t,f in vc[group] if float(f[0])>2500]
            def err(s):
                return mean(abs(e[bisect_right(et,t+s)-1][1]-r) for t,r in pts)
            print(group, key, min((err(off+i/100),off+i/100) for i in range(-10,11)),
                  "139.5" if o14<200 else "", err(139.5) if o14<200 else "")
        print("003-014 s", median(b[0]-a[0] for a,b in zip(vc["014"],vc["003"])))
        for (t,x),(u,y) in zip(vc["003"],vc["014"]):
            rpm, gs, th, adv = map(float,x)
            i, j = number(t+o3), number(u+o14)
            if j:
                load.append((j,float(y[0]),float(y[1]),u+o14-spans[j-1][0]))
            if i and th>=80:
                air.append((i,rpm,af.a6_of(gs,rpm),adv))
                if 2500<=rpm<=5300 and i==j and abs(rpm-float(y[0]))<=80:
                    pairs.append((i,af.clipped(float(y[1]))))
    print("014 at cap", [q for q in load if af.clipped(q[2])])
    print("same pull pairs / top", len(pairs), sum(c for j,c in pairs))
    print("id gear b7 direct014 top paired top")
    for i, (gear, score) in enumerate(zip(gears, scores), 1):
        field = [l for j,_,l,_ in load if i==j]
        hits = [h for j,h in pairs if i==j]
        print(i, gear, score or "-", len(field), sum(map(af.clipped,field)), len(hits), sum(hits))
    for gear in (0,3):
        values = [l for j,r,l,_ in load if 4700<r<=6000 and (not gear or gears[j-1]==gear)]
        print("gear",gear,"under 80 / total",sum(l<80 for l in values),len(values))
        for lo in range(4000,6001,500):
            s = [(r,a,z) for j,r,a,z in air if lo<=r<lo+500 and (not gear or gears[j-1]==gear)]
            if not s:
                continue
            print(lo,len(s),"A6",median(a for r,a,z in s),"120..128",sum(120<=a<=128 for r,a,z in s),
                  "003.4",median(z for r,a,z in s),
                  "map delta",median(af.surface(*surface,r/40,a) for r,a,z in s) if surface else "-")
    hist = cutscan.read_vcds(str(V/"vcds-step8ad-drive-b-014-020-033.csv"))
    for hi in (6400,6000):
        v = [float(y[1]) for (t,x),(u,y) in zip(hist["014"],hist["020"])
             if 5300<float(x[0])<=hi and float(x[1])>=80]
        print("55 same-row sensitivity",hi,sum(x>0 for x in v),len(v))


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("original", nargs="?")
    parser.add_argument("--row", action="store_true")
    args = parser.parse_args()
    surface = software(args.original) if args.original else None
    data = ds.read(CAP)
    idle(data)
    pulls(data, surface)
    rows = [r for r in cc.load() if int(r["cap"])<=85]
    for k, sign in (("d1",-1),("d2",1),("weak23",-1),("weak14",1),("cover014",1)):
        c = cc.compare(rows, "85", k, ["85"])
        print(k,c["new"],cc.needs(rows,c,k,sign))
    if args.row:
        row = cc.measure(CAP, until=5270)
        saved = next(r for r in rows if r["cap"]=="85")
        print("differences",[(k,v,saved.get(k)) for k,v in row.items()
                             if cc._fmt(k,v)!=saved.get(k)])

if __name__ == "__main__":
    main()
