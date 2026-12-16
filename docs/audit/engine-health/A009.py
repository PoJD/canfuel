"""A009, read-only checks from the canfuel root at 7d3fadd.

python3 -I docs/audit/engine-health/A009.py path/to/original.bin
Add --can for the long stops or --controls for the slower 014 checks.
--logs PATH ... prints additional single-section files against the frozen map.
--idle033 PATH describes a single 033 interval already verified on the bus.
Uses the original only in memory. Prints evidence, never a write decision.
"""
import argparse
from bisect import bisect_left
from collections import Counter
import csv
from hashlib import sha256
from pathlib import Path
from statistics import median, pstdev
import sys

sys.path[:0] = [str(Path(d).resolve()) for d in ("tools", "ecu")]
import altfactor as af
import changecheck as cc
import cutscan
import cylscan
import drivescan as ds
import loadaxis as la
import m59img
import swingscan
import weakcontext

FIX = Path("test/fixtures")
VCDS = FIX / "vcds"
ALT = VCDS / "vcds-alt1-014-006-003.csv"
ADV = VCDS / "vcds-fuel134-adv8-014-033-003-2.csv"
RECIPE = "fuel134-adv8-swing6-throttle"


def check_image(path):
    rom = path.read_bytes()
    if sha256(rom).hexdigest() != m59img.ORIGINAL_SHA256:
        raise ValueError("Expected the original V04")
    base, _ = m59img.shaped(rom, "fuel134-adv8")
    combined, changes = m59img.shaped(rom, RECIPE)
    failures = m59img.verify(rom, combined, 0, recipe=RECIPE)
    if failures:
        raise ValueError(failures)
    changed = {i for i, (a, b) in enumerate(zip(base, combined))
               if a != b and i not in range(*m59img.BALANCE)}
    print("combined", sha256(combined).hexdigest(), len(changes),
          "vs current outside balance", len(changed))
    stock = af.Maps.from_image(path)
    fitted = af.remapped(stock, m59img.THROTTLE_REMAP)
    expected = {base_addr + j for base_addr in
                (m59img.LAMBDA_RAMP_DATA, m59img.LAMBDA_JUMP_DATA) for j in (0, 1)}
    for address, start in m59img.THROTTLE_MODELS.items():
        subset = {i for i in changed if start <= i < start + 16 * 16}
        print("model cells", len(subset), "increases", sum(combined[i] > base[i] for i in subset))
        expected.update(subset)
        rows = m59img.table(combined, address)[3]
        if rows != fitted.model_t[2]:
            raise ValueError("The scoring map differs from the recipe")
    if changed != expected:
        raise ValueError("Unexpected difference against fuel134-adv8")
    print("dead band", rom[0x734C])
    for model in (stock, fitted):
        print("2000 rpm, 10/20/30/40 degrees",
              [round(model.model(2000, a / af.THROTTLE_DEG), 3)
               for a in (10, 20, 30, 40)])
        step = model.model(2000, 92) - model.model(2000, 69)
        print("B9 69 to 92, static step and excess for one update from zero",
              step, max(0, step - rom[0x734C]))
    return stock, fitted


def cells(samples, model, raw_first):
    points = af.fit_points(samples)
    if raw_first:
        points = [(rpm, b, v) for rpm, b, v in points
                  if rpm >= 1800 and 10 <= b * af.THROTTLE_DEG <= 45]
    ra, ca, _ = model.model_t
    # Match the column labels in _print_cells, including B9=23 at 9.982 deg.
    return {(int(ra[i] * af.RPM_UNIT), round(ca[j] * af.THROTTLE_DEG)): value
            for (i, j), value in af.cell_table(points, model, least=8).items()
            if ra[i] * af.RPM_UNIT >= 1800 and 10 <= round(ca[j] * af.THROTTLE_DEG) <= 45}


def inspect_log(path, ss, model):
    print(path.name)
    for mode in (False, True):
        table = cells(ss, model, mode)
        out = {k: v for k, v in table.items() if not 0.93 <= v[0] <= 1.07}
        print("raw limits first" if mode else "printed labels", len(table),
              "range", (min(table.values()), max(table.values())) if table else None,
              "outside", out)
    if path == ADV:
        ra, ca, _ = model.model_t
        for row in (3040, 4000, 5040):
            angles = [b * af.THROTTLE_DEG for r, b, v in af.fit_points(ss)
                      if min(ra, key=lambda x: abs(x * af.RPM_UNIT - r)) * af.RPM_UNIT == row
                      and min(ca, key=lambda x: abs(x - b)) == 23]
            print(row, "at 10 deg label, all / at least 10 deg",
                  len(angles), sum(a >= 10 for a in angles))
    bins = af.settled(ss, model)
    for lo, hi in bins:
        angles = [s.throttle for s in af.steady(ss)
                  if s.load < af.NEAR_CAP_PCT and lo <= s.throttle < hi
                  and model.in_window(s.rpm, s.throttle / af.THROTTLE_DEG)]
        print("observed inside", (lo, hi), min(angles), max(angles),
              "at least 37.5 degrees", sum(a >= 37.5 for a in angles))
    print("window", bins, "eligible", [k for k, (_, n) in bins.items() if n >= 20])
    print("eligible outside 0.90 to 1.05",
          {k: (v, n) for k, (v, n) in bins.items() if n >= 20 and not 0.90 <= v <= 1.05})
    if not any(n >= 20 for _, n in bins.values()):
        print("No window bin reaches the stated minimum")
    w = [s for s in ss if 2500 <= s.rpm <= 5300 and s.throttle >= 80]
    raw = cutscan.read_vcds(path)["003"]
    total = 0
    for _, f in raw:
        try:
            total += int(2500 <= float(f[0]) <= 5300 and float(f[2]) >= 80)
        except (ValueError, IndexError):
            continue
    print("wide 003 / paired / paired at cap", total, len(w), sum(af.clipped(s.load) for s in w))


def reconnect(path):
    """For s18-home both groups have one complete entry per row."""
    groups = cutscan.read_vcds(path)
    return [af.Sample(t, float(f[0]), float(f[1]), float(f[2]), float(g[1]))
            for (t, f), (_, g) in zip(groups["003"], groups["014"], strict=True)
            if float(f[0]) >= 600 and float(g[1]) > 0
            and abs(float(f[0]) - float(g[0])) <= 80]


def historical(stock, model, exclude):
    logs = {}
    for path in sorted(VCDS.glob("*.csv")):
        if "adv8" in path.name or "alt1" in path.name or path.resolve() in exclude:
            continue
        day = af.log_date(path)
        if day is None or day < af.BODY_SINCE:
            continue
        try:
            logs[path] = af.read(path)
        except ValueError:
            continue
    print("training logs", len(logs))
    if len(logs) != 92:
        print("Corpus differs from A009. Reproduce the review with data at 7d3fadd.")
    print("logs with a second header", [p.name for p in logs
          if p.read_bytes().count(b"Skupina A") > 1])
    for raw in (False, True):
        tally = Counter()
        for ss in logs.values():
            table = cells(ss, model, raw)
            bins = [x for x, n in af.settled(ss, model).values() if n >= 20]
            tally["has cells"] += bool(table)
            tally["has bins"] += bool(bins)
            tally["both"] += bool(table and bins)
            tally["all inside with both"] += bool(table and bins) and (
                all(0.93 <= x <= 1.07 for x, n in table.values())
                and all(0.90 <= x <= 1.05 for x in bins))
        print("raw limits first" if raw else "printed labels", dict(tally))
    path = VCDS / "vcds-s18-home-014-001-003.csv"
    for ss in (logs[path], reconnect(path)):
        logs[path] = ss
        points = [q for data in logs.values() for q in af.fit_points(data)]
        curve, _ = af.fit_remap(points, stock)
        print("s18-home / total points", len(af.fit_points(ss)), len(points),
              "rounded changes", {k: round(v) for k, v in curve.items() if k != round(v)})


def alt1(stock, model):
    ss = af.read(ALT)
    rows = la.read(ALT)
    direct = af.direct_windows(af.direct_errors(rows, stock))
    print("direct", len(direct), sum(abs(e) > .02 for _, _, e in direct))
    # One uninterrupted file, with 006 between 014 and 003 in column order.
    with ALT.open(encoding="cp1250") as f:
        by_time = {float(line[11]): r for line, r in
                   zip(list(csv.reader(f))[7:], rows, strict=True)}
    print("alt1 missing term", sum(s.term is None for s in ss), "of", len(ss))
    for i in (0, 1):
        replaced = [s._replace(term=la.d0d5(la.t9a_of(by_time[s.t].iat)[i]) / 128)
                    for s in ss]
        print("006.3 candidate", i, af.settled(replaced, model))
    off = [s for s in ss if not af.clipped(s.load)]
    held = set(af.steady(off))
    for product in (True, False):
        errors = []
        for s in off:
            r = by_time[s.t]
            a = la.c00d_of(r.alt) / 128
            targets = [a * la.d0d5(t) / 128 for t in la.t9a_of(r.iat)] if product else [a]
            err = min((af.factor(s, stock) - v for v in targets), key=abs)
            errors.append((r.t, err, s in held))
        windows = af.direct_windows(errors)
        print("014 vs", "product" if product else "006.4 factor alone",
              len(windows), "outside .02", sum(abs(x) > .02 for _, _, x in windows),
              "range", min(x for _, _, x in windows), max(x for _, _, x in windows))
    # See the aligned interval of capture 82. Stay before the cut mask.
    stop = [r for r in rows if 2845 <= r.t + 196.7 < 6040]
    print("stop 006.4", set(r.alt for r in stop), "intake range",
          min(r.iat for r in stop), max(r.iat for r in stop))
    product = [la.c00d_of(r.alt) * la.d0d5(t) / 128**2
               for r in stop for t in la.t9a_of(r.iat)]
    print("direct product, both codes", min(product), max(product))
    print("example 116/128 at 66 C", [116 * la.d0d5(t) / 128**2 for t in la.t9a_of(66)])
    for name in ("before", "after"):
        txt = ALT.with_name(ALT.stem + "-faults-" + name + ".txt").read_bytes()
        print(name, "P0302", b"P0302" in txt)


def swing():
    vc = cutscan.read_vcds(ADV)
    only = {"033": vc["033"]}
    print("033 rows, idle selected with rpm / without", len(only["033"]),
          len(swingscan.controller(vc)), len(swingscan.controller(only)))
    start = 1770.316 - 144.55
    pts = [(t, float(f[0])) for t, f in only["033"] if start <= t < start + 1500]
    print("81 first 1500 s", len(pts), "detrended sd",
          pstdev(v for _, v in weakcontext.detrended(pts, span=5)))
    volts = [float(f[1]) for t, f in only["033"] if start <= t < start + 1500]
    print("strict crossings", sum((a - .45) * (b - .45) < 0
                                  for a, b in zip(volts, volts[1:])))
    print("81 all idle SD", swingscan.shape(swingscan.controller(vc))["sd"])
    fast = swingscan.controller(cutscan.read_vcds(VCDS / "vcds-step6q-stop-001.csv"))
    print("step6q-stop, full and every third point at each phase",
          [swingscan.shape(q)["sd"] for q in [fast] + [fast[j::3] for j in range(3)]])


def idle033(path):
    """Report only a confirmed stationary interval, without inferring idle from 033."""
    if sum(b"Skupina" in line for line in path.read_bytes().splitlines()) != 1:
        raise ValueError("Expected one continuous section")
    vc = cutscan.read_vcds(path)
    if set(vc) != {"033"}:
        raise ValueError("Expected a group 033 log on its own")
    pts = [(t, float(f[0].replace(",", "."))) for t, f in vc["033"]]
    dt = [b[0] - a[0] for a, b in zip(pts, pts[1:])]
    if len(pts) < 60 or min(dt) <= 0 or max(dt) > 2 * median(dt):
        raise ValueError("Check timestamps and gaps in the 033 interval")
    shape = swingscan.shape(pts)
    print("033-only, idle assumed from external check", len(pts),
          "duration, dt, SD, median sign run (s)",
          pts[-1][0] - pts[0][0], shape["dt"], shape["sd"], shape["half"])


def scores():
    rows = [r for r in cc.load() if int(r["cap"]) <= 82]
    for key in ("wot_b7", "weak3", "weak23"):
        change = cc.compare(rows, "82", key, base=["81"])
        print("through 82", key, "threshold vs 81",
              cc.needs(rows, change, key, 1 if key == "wot_b7" else -1))


def one_stop(nn):
    cap = weakcontext.Capture(str(next(FIX.glob(str(nn) + "_*_z1.txt"))))
    if nn in (81, 82):
        log = ADV if nn == 81 else ALT
        stats = cc.vcds_part(cap, [str(log)])
        print(nn, "warm standing recognition pct / 014 in 1,3,4,2 order",
              stats["cover014"],
              [stats["rises014_" + c] / cc.MISF_WEIGHT for c in "1342"])
    run, = [r for r in cap.runs if getattr(r, "by_cut", False)]
    start, stop = run.T[0], run.T[run.cut.index(True)]
    print(nn, "start, first masked, end", start, stop, run.T[-1])
    for seconds in (1500, None):
        if seconds and start + seconds > stop:
            continue
        limits = run.span(start, start + seconds) if seconds else (1, len(run))
        levels = cylscan.deviation(run, *limits)
        weak, total = cylscan.weak(run, *limits)
        print(nn, seconds or "whole", "level, weak, n for 2 then 3",
              [(round(levels[c], 3), weak[c], total[c]) for c in (2, 3)])
    # Same command definition and stroke eligibility as swingscan command.
    strokes = run.cut.index(True) - 1
    ups = [(t, q) for t, q in zip(cap.fuel.t, cap.fuel.v) if start <= t < stop]
    cmd = swingscan.Command(swingscan.events(ups, strokes)[1])
    counts = Counter()
    for t, c, e, r, _ in cap.moments():
        if r is not run or t >= stop or c not in (2, 3):
            continue
        v = cmd.change(t)
        if v is not None:
            band = swingscan.command_band(v)
            counts[c, band, "n"] += 1
            counts[c, band, "weak"] += int(e <= -cylscan.WEAK_RPM)
    return counts


def scenarios(counts):
    for c in (2, 3):
        w = [counts[c, j, "weak"] for j in range(3)]
        n = [counts[c, j, "n"] for j in range(3)]
        mid = w[1] / n[1]
        print(c, w, n, "rates per 1000", [round(1000 * x / y, 3) for x, y in zip(w, n)],
              "low to middle", round(sum(w) - w[0] + n[0] * mid, 2),
              "both tails to middle", round(sum(n) * mid, 2))


def light(x):
    return 1200 < x[3] <= 2820 and x[4] < 45


def check_014(nn):
    path = str(next(FIX.glob(str(nn) + "_*_z1.txt")))
    log = ALT if nn == 82 else VCDS / swingscan.EXTRA_SESSIONS[str(nn)][0]
    data = ds.read(path)
    d = ds.Drive(data)
    ws = ds.windows(d)
    events, controls = ds.rises_014(log, data, d, ws)
    print(nn, "standing picks", Counter(x[1] for x in events if
           x[5] * 1000 <= cylscan.GATE_SPEED_MMH and x[3] < cylscan.IDLE_RPM[1]))
    # Reconstruct the project selection, retaining each control's parent event.
    rows = cutscan.read_vcds(log)["014"]
    pts = [(t, float(f[0]), int(float(f[2])), f[3].startswith("aktiv")) for t, f in rows]
    off = cylscan.align([(t, r) for t, r, _, _ in pts], data["e"])
    steps = sorted((d.T[m], m, s) for w in ws for m, s in w.steps(d) if w.cut < .5)
    ts = [x[0] for x in steps]
    (lo, hi), _ = cylscan.KNOWN_CUTS[data["file"]]

    def pick(a, b):
        i, j = bisect_left(ts, a), bisect_left(ts, b)
        if j - i < 5:
            return None
        t, m, _ = min(steps[i:j], key=lambda x: x[2])
        if lo - ds.CUT_PAD_S <= t <= hi + ds.CUT_PAD_S:
            return None
        return t, d.cyl(m), None, d.R[m], d.B7[m]

    counts, actual, shifted = Counter(), [], []
    for (t0, _, m0, a0), (t1, _, m1, a1) in zip(pts, pts[1:]):
        if not (a0 and a1 and m1 > m0 and t1 - t0 <= cylscan.VCDS_MAX_GAP_S):
            continue
        a, b = t0 + off - cylscan.LAG_BEFORE_S, t1 + off - cylscan.LAG_AFTER_S
        p = pick(a, b)
        if p is None:
            continue
        actual.append(p[:2])
        if light(p):
            counts["rise", p[1]] += 1
        for lag in (2, 3, 5, 7, 10):
            for shift in (-lag, lag):
                q = pick(a + shift, b + shift)
                if q is None:
                    continue
                if lag == 5:
                    shifted.append(q[:2])
                if light(q):
                    counts[lag, q[1]] += 1
                    if light(p):
                        counts[-lag, q[1]] += 1
    if actual != [p[:2] for p in events] or shifted != [p[:2] for p in controls]:
        raise ValueError("Check rise and control selection against drivescan")
    return counts


def controls_014():
    counts = Counter()
    for nn in (79, 80, 81, 82):
        counts.update(check_014(nn))
    for k in ("rise", 2, 3, 5, 7, 10):
        print("light pedal, order 1/3/4/2", k, [counts[k, c] for c in (1, 3, 4, 2)])
        if k != "rise":
            print("  same band as the rise", [counts[-k, c] for c in (1, 3, 4, 2)])


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("original", type=Path)
    parser.add_argument("--can", action="store_true")
    parser.add_argument("--controls", action="store_true")
    parser.add_argument("--idle033", type=Path)
    parser.add_argument("--logs", nargs="+", type=Path, default=[])
    args = parser.parse_args()
    stock, model = check_image(args.original)
    for path in [ADV, ALT] + args.logs:
        with path.open(encoding="cp1250", errors="replace") as f:
            if sum("Skupina" in line for line in f) != 1:
                raise ValueError(f"{path} requires a section-specific review")
        inspect_log(path, af.read(path), model)
    alt1(stock, model)
    swing()
    scores()
    if args.idle033:
        idle033(args.idle033)
    historical(stock, model, {path.resolve() for path in args.logs})
    if args.controls:
        controls_014()
    if args.can:
        pooled = Counter()
        for nn in (79, 80, 81, 82):
            counts = one_stop(nn)
            scenarios(counts)
            pooled.update(counts)
        print("pooled 79-82")
        scenarios(pooled)


if __name__ == "__main__":
    main()
