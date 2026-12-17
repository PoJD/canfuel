"""Reproduce A010 on the fixtures at fd1f2579. Read only, standard library.

From the canfuel root, run python3 -I docs/audit/engine-health/A010.py
Optionally pass the private original V04 for the throttle tables.
--realign repeats the slow rpm search for the three saved time offsets.
"""
import argparse
from bisect import bisect_right
from collections import Counter
from hashlib import sha256
from itertools import groupby
from pathlib import Path
from statistics import mean, median, pstdev
import io
import sys

sys.path[:0] = [str(Path(d).resolve()) for d in ("tools", "ecu")]
import altfactor as af
import canlog
import changecheck as cc
import cutscan
import cylscan as cy
import drivescan as ds
import swingscan as sw

FIX = Path("test/fixtures")
VCDS = FIX / "vcds"
# Long running sections only. alt2's short initial log ends at cranking.
LOG = {82: "alt1-014-006-003", 83: "alt2-014-033-003-2", 84: "alt3-014-033-003"}
OFF = {82: 196.70, 83: 119.58, 84: 42.71}


def snapshots(n):
    label = "alt" + str(n - 81)
    faults = sorted(VCDS.glob(f"vcds-{label}-*-faults-*.txt"))
    clean = [f for f in faults if "Nenalezena žádná chyba" in f.read_text(encoding="utf-8")]
    print("fault reads clear", len(clean), "/", len(faults))
    for when in ("before", "end"):
        vc = cutscan.read_vcds(VCDS / f"vcds-{label}-{when}-032-055-006.csv")
        print(when, "032.1, 032.2, 055.3, 006.4, 006.1 range")
        for g, k in (("032", 0), ("032", 1), ("055", 2), ("006", 3), ("006", 0)):
            values = [float(f[k]) for t, f in vc[g]]
            print(g, k + 1, min(values), max(values))


def throttle(n, rom):
    import m59img
    if sha256(rom.read_bytes()).hexdigest() != m59img.ORIGINAL_SHA256:
        raise ValueError("Expected the original V04")
    base = af.Maps.from_image(rom)
    new = af.remapped(base, af.recipe_remap())
    paths = sorted(VCDS.glob(f"vcds-alt{n - 81}-014-033-003*.csv"))
    logs = [af.read(str(p)) for p in paths]
    print("parts", [(p.name, len(ss)) for p, ss in zip(paths, logs)])
    for name, maps in (("original", base), ("fixed recipe", new)):
        verdict, cells, bins, _ = af.check_drive(logs, maps)
        ratios = [m for m, k in cells.values()]
        print(name, verdict, len(cells), min(ratios), max(ratios), "bins", bins)
    points = [p for ss in logs for p in af.fit_points(ss)
              if p[0] >= 1800 and 10 <= p[1] * af.THROTTLE_DEG <= 45]
    all_cells = af.cell_table(points, new, least=1)
    ra, ca, _ = new.model_t
    print("40 deg", [(ra[i]*40, x) for (i, j), x in all_cells.items() if ca[j] == 92],
          "max measured angle", max(p[1] * af.THROTTLE_DEG for p in points))
    # Delete one continuous visit to 25-35 degrees at a time, keeping the map fixed.
    visits, upper = [], []
    for ss in logs:
        last = None
        for s in af.steady(ss):
            b9 = s.throttle / af.THROTTLE_DEG
            if s.load >= 97 or not new.in_window(s.rpm, b9):
                continue
            if 35 <= s.throttle < 50:
                upper.append(s.throttle)
            if 25 <= s.throttle < 35:
                if last is None or s.section != last.section or s.t - last.t > 1.4:
                    visits.append([])
                visits[-1].append(af.a6_of(s.air, s.rpm) /
                                  (new.model(s.rpm, b9) * (s.term or af.AIR_TERM)))
                last = s
    values = [x for v in visits for x in v]
    expected, count = bins[25, 35]
    assert len(values) == count and abs(median(values) - expected) < 1e-10
    omitted = [median(x for v in visits if v is not visit for x in v) for visit in visits]
    print("visits, longest, deletion range", len(visits), max(map(len, visits)),
          min(omitted), max(omitted), "upper bin", upper)


def spans(data):
    """Time limits of the actual CAN pulls, before skipping their first 0.5 s."""
    e = data["e"]

    def full(i):
        return e[i][2] >= ds.PULL_THROTTLE and data["b7"][i] >= ds.PULL_B7

    for flag, indices in groupby(range(len(e)), full):
        if flag:
            group = list(indices)
            a, b = e[group[0]][0], e[group[-1]][0]
            if b - a >= ds.PULL_MIN_S:
                yield a, b


def pulls(path, vc, data, off):
    limits, rows = list(spans(data)), ds.pulls(data)
    print("CAN pulls", len(limits), "b7", cc.wot_b7(rows), cc.wot_pulls(rows),
          "torque ratio", ds.report_pulls([("one", rows)], out=io.StringIO()))

    def number(t):
        return next((j for j, (a, b) in enumerate(limits, 1) if a <= t + off <= b), 0)

    def direct(pad=0, shift=0):
        out = []
        for a, b in limits:
            values = [float(x[1]) for t, x in vc["014"]
                      if a + pad <= t + off + shift <= b - pad
                      and 2500 <= float(x[0]) <= 5300]
            out.append((sum(map(af.clipped, values)), len(values)))
        return out

    pairs = Counter()
    timediff = []
    assert len(vc["003"]) == len(vc["014"])
    for (t, x), (s, y) in zip(vc["003"], vc["014"]):
        timediff.append(t - s)
        if not (2500 <= float(x[0]) <= 5300 and float(x[2]) >= 80):
            continue
        j = number(t)
        pairs[j, "raw"] += 1
        if abs(float(x[0]) - float(y[0])) <= 80 and float(y[1]) > 0:
            pairs[j, "row"] += 1
            pairs[j, "cap"] += af.clipped(float(y[1]))
            if j and number(s) == j:
                pairs[j, "both"] += 1
                pairs[j, "both_cap"] += af.clipped(float(y[1]))
    keys = ("raw", "row", "cap", "both", "both_cap")
    print("003 minus 014 (median seconds)", median(timediff), keys)
    total = [sum(pairs[j, key] for j in range(len(limits) + 1)) for key in keys]
    print("whole file", total, "003 outside CAN pulls", [pairs[0, key] for key in keys])
    samples = [s for s in af.read(str(path)) if s.throttle >= 80 and 2500 <= s.rpm <= 5300]
    assert total[:3] == [af.pull_samples(str(path)), len(samples),
                         sum(af.clipped(s.load) for s in samples)]
    for j, ((a, b), direct_counts) in enumerate(zip(limits, direct()), 1):
        own = [r for r in rows if r[0] == j]
        b7 = [v - cc.WOT_B7_SLOPE * (rpm - cc.WOT_B7_AT) / 1000
              for _, rpm, kph, _, _, v in own
              if 1 + bisect_right(ds.GEAR_EDGES, kph) in (3, 4)
              and cc.WOT_B7_RPM[0] <= rpm < cc.WOT_B7_RPM[1]]
        print(j, (a, b), "b7", cc.wot_pulls(own) or "-", len(b7),
              round(median(b7), 3) if b7 else None, [pairs[j, key] for key in keys],
              "014 top/all", direct_counts)
    for pad, shift in ((0, 0), (0.30, 0), (0.30, -0.10), (0.30, 0.10)):
        counts = direct(pad, shift)
        print("trim/shift", pad, shift, "014 top/all", tuple(map(sum, zip(*counts))),
              "pulls with at least one top", sum(hit > 0 for hit, n in counts))


def rises(n, vc, data, off):
    idle = ds._idle_spans(data)
    cut = cy.KNOWN_CUTS.get(data["file"])
    e = data["e"]
    times = [x[0] for x in e]
    z, first = Counter(), []

    def classify(t):
        return next((j for j, (a, b) in enumerate(idle, 1) if a <= t <= b), 0)

    for (s, x), (t, y) in zip(vc["014"], vc["014"][1:]):
        a, b = s + off, t + off
        if not (0 < t - s <= 2.5 and x[3].startswith("aktiv") and y[3].startswith("aktiv")):
            continue
        if cut and a <= cut[0][1] + ds.CUT_PAD_S and b >= cut[0][0] - ds.CUT_PAD_S:
            continue
        j = classify(a)
        if j != classify(b):
            continue
        delta = max(0, int(y[2]) - int(x[2]))
        groups = [j]
        if not j:
            r0, r1 = int(x[0]), int(y[0])
            if max(r0, r1) <= 1200:
                groups.append("<=1200")
            if min(r0, r1) > 1200:
                groups.append(">1200")
            if min(r0, r1) >= 1700 and max(r0, r1) <= 2900:
                groups.append("1700-2900")
                i0, i1 = [bisect_right(times, u) - 1 for u in (a, b)]
                if max(data["b7"][i0], data["b7"][i1]) < 45:
                    groups.append("light")
                    if delta:
                        print("light rise", s, t, x, y, "CAN", b, "b7",
                              data["b7"][i0], data["b7"][i1], "km/h", e[i1][3]/1000)
        elif j == 1 and delta:
            first.append((a, b))
        for g in groups:
            z[g, "on"] += t - s
            z[g, "rise"] += bool(delta)
            z[g, "sum"] += delta
    for j, (a, b) in enumerate(idle, 1):
        print("stop", j, a, b, "oil endpoints", cy._at(data["oil"], a), cy._at(data["oil"], b))
    for g in [*range(len(idle) + 1), "<=1200", ">1200", "1700-2900", "light"]:
        seconds = z[g, "on"]
        print("group", g, "active s, rises, counter sum, rises/min", round(seconds, 2),
              z[g, "rise"], z[g, "sum"], round(60*z[g, "rise"]/seconds, 4) if seconds else None)
    if n == 84:
        print("both stops", sum(z[j, "rise"] for j in (1, 2)), sum(z[j, "on"] for j in (1, 2)))
    return first


def shape(vc, lo, hi, raw=False):
    lam = [(t, float(f[0])) for t, f in vc["033"]] if raw else sw.controller(vc)
    q = [(t, v) for t, v in lam if lo <= t < hi]
    r = sw.shape(q)
    print("033", lo, hi, "raw" if raw else "rpm filtered", len(q),
          "plain", pstdev(v for t, v in q), "detrended", r["sd"], "sign run", r["half"],
          "peaks", r["rich"], r["lean"], "crossings", sw.crossings(vc, lo, hi),
          "max", max((v, t) for t, v in q))


def anonymous(vc, data, off, first, run):
    a, b = ds._idle_spans(data)[0]
    for lo, hi in [(90, 600), (a-off, b-off), (90, 260), (260, 430), (430, 600)]:
        shape(vc, lo, hi)
    # Index modulo four is local to this run. No cylinder assignments.
    assert not run.named and not any(run.cut)
    for slot in range(4):
        residuals = [x for i, x in enumerate(run.E) if x is not None and i % 4 == slot]
        print("slot", slot, len(residuals), "weak by depth 10/12/15",
              [sum(x <= -d for x in residuals) for d in (10, 12, 15)])
    for shifts in ((0,), (-0.10,), (0.10,), (-2, 2), (-3, 3), (-5, 5), (-7, 7), (-10, 10)):
        picks = []
        for a, b in first:
            for shift in shifts:
                lo, hi = a + shift - cy.LAG_BEFORE_S, b + shift - cy.LAG_AFTER_S
                if not run.T[0] <= lo < hi <= run.T[-1]:
                    continue
                i, j = run.span(lo, hi)
                ids = [k for k in range(i, j) if run.E[k] is not None]
                if len(ids) >= 5:
                    picks.append(min(ids, key=lambda k: run.E[k]))
        print("shift", shifts, "minimum by slot", Counter(k % 4 for k in picks),
              "odd", sum(k % 2 for k in picks), "/", len(picks),
              "also <= -12", Counter(k % 4 for k in picks if run.E[k] <= -12))


def scores():
    history = cc.load()
    for last in (82, 83, 84):
        rows = [r for r in history if int(r["cap"]) <= last]
        cmp = cc.compare(rows, str(last), "wot_b7", base=["81"])
        print("through", last, "vs 81", cmp["before"], "noise", cc.noise(rows, "wot_b7"),
              "threshold", cc.needs(rows, cmp, "wot_b7", 1), "z", cmp["z"])


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("original", type=Path, nargs="?")
    parser.add_argument("--realign", action="store_true")
    args = parser.parse_args()
    scores()
    ref = cutscan.read_vcds(VCDS / "vcds-fuel134-adv8-014-033-003-2.csv")
    start = 1770.316 - 144.55  # A009.5
    shape(ref, 0, float("inf"))
    for raw in (False, True):
        shape(ref, start, start + 1500, raw)
    for n in (83, 84, 82):
        print("==", n, flush=True)
        if n != 82:
            snapshots(n)
            if args.original:
                throttle(n, args.original)
        path = next(FIX.glob(f"{n}_*_z1.txt"))
        frames = canlog.parse_file(str(path))
        data = ds.read(str(path), frames)
        if n != 82:
            print("MIL", [q for q in canlog.states(frames) if "lamp" in q[0]])
        del frames
        log = VCDS / ("vcds-" + LOG[n] + ".csv")
        vc = cutscan.read_vcds(log)
        rpm = [(t, float(f[0])) for t, f in vc["014"]]
        off = cy.align(rpm, data["e"]) if args.realign else OFF[n]
        ts = [x[0] for x in data["e"]]
        error = mean(abs(data["e"][bisect_right(ts, t + off)-1][1] - r)
                     for t, r in rpm if ts[0] <= t + off <= ts[-1])
        print("offset, mean absolute rpm error", off, error)
        assert abs(off - OFF[n]) < 0.01 and error < 40
        first = rises(n, vc, data, off)
        if n != 82:
            pulls(log, vc, data, off)
            runs = cy.idle_runs(data)
            print("named, margins", [(r.named, r.margin) for r in runs])
            if n == 84:
                anonymous(vc, data, off, first, runs[0])


if __name__ == "__main__":
    main()
