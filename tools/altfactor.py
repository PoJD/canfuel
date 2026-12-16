#!/usr/bin/env python3
"""The ECU's altitude factor and its cap on the load, read from VCDS logs.

docs/engine-health/open.md H23, *The low state is the load's cap*;
ecu/README.md, *The altitude factor, the throttle model and the cap*.
Written 16/12/2026, when `loop1`'s 006.4 (-35.2 %) was traced in the code.

What the code does (read in `ecu/m96dis.py`'s listing of the original):

    model  = map 0x8E08 (rpm x throttle B9)         the load the throttle predicts
    CA98   = model x D0D5 / 128 x C00C / 32768      ... at this air and altitude
    CA92   = map 0x8D26 (rpm x B9) x C00F / 128 x D0D5 / 128     the cap
    load   = min(filtered air-mass load, CA92)      `A6` = load / 100
    C00C  += k x (load - CA98)                      only inside a throttle window
                                                    (curves 0x8C98 < B9 < 0x8C80)

and every VCDS load field (002.2, 014.2 ...) is floor(256 x A6 / D), D =
CA92 / 100: **a field at its top, 255 (99.5 %), is the load on the cap**.

Three readings, per log:

- **the cap's share**: of the full-throttle samples, how many show 99.5 %;
- **the factor rebuilt**: C00D / 128 x D0D5 / 128 from the load field, 003's
  air a stroke (`A6` = 0.2707 x mg + 0.24, `loop1`'s fit, `loadaxis.py
  --air`) and the cap map; the intake air's part (D0D5 / 128, 1.08 at
  -20 degC to 0.95 at 55 degC) cannot be told from it without 004 or 006;
- **the load against the throttle model**, `A6` / model, by throttle angle
  on steady samples - what the adaptation sees inside its window.

**003's air is not a second measurement** (the audit's A008.4, read in the
listing): 003.2 is register `4E`, reckoned at `0x186A6` from `CA90` -- the
load *after* the cap -- times the engine speed. So `A6` from 003's air is the
ECU's own load to the display's rounding, and on the cap 003 shows the cap's
air, not the engine's: the rebuild holds there, and nothing in a log says how
much air the cap took away.

- **the rebuild against the ECU's own value** (`--direct`, the audit's
  A008.5), on a log with 006: the factor from 006.2 and the same row's 003
  against `C00D` / 128 x `D0D5` / 128 from 006.4 and 006.3 -- minute by
  minute on steady samples off the cap (the medians are what a tolerance is
  read on), the single samples and the coverage beside them. At an idle one
  count of `A6` is 3-4 % of the factor, so single samples miss by rounding.

The maps are read from the image at run time and never kept here (no image
enters the repository, `ecu/README.md`). Without `--image` only the cap's
share is printed.

    python altfactor.py LOG... [--image original.bin] [--direct]
"""
from __future__ import annotations

import argparse
import collections
import csv
import os
import statistics
import sys

#: Map offsets in the image: the cap, the throttle model, the window's
#: upper and lower throttle limits on engine speed.
CAP, MODEL, WINDOW_UP, WINDOW_LO = 0x8D26, 0x8E08, 0x8C80, 0x8C98
#: The load field's top code and scale (type 2, 0.002 x 195 a count).
TOP_CODE, LOAD_PCT = 255, 0.39
#: `A6` from 003's air a stroke in mg (`loadaxis.py --air` on `loop1`).
A6_SLOPE, A6_ICPT = 0.2707, 0.24
#: 003.3, degrees a count of the throttle `B9`.
THROTTLE_DEG = 0.434
#: The rpm axes' unit.
RPM_UNIT = 40.0
#: Groups whose second field is the load field (one handler, `0x2D88E`).
LOAD_GROUPS = ("014", "002", "005", "006", "010", "022", "023", "028")
#: `--direct`: the tolerance the rebuild is held to, the width of a stable
#: window in seconds and the steady samples it needs (decisions, written
#: before `alt1` was read; met on it: `docs/engine-health/open.md` H23,
#: *`alt1` read*).
DIRECT_TOL, DIRECT_WINDOW_S, DIRECT_MIN_N = 0.02, 60.0, 20
#: Throttle bins of the last reading, degrees.
BINS = ((6, 12), (12, 20), (20, 25), (25, 35), (35, 50), (50, 80), (80, 95))

Sample = collections.namedtuple("Sample", "t rpm air throttle load")


def clipped(load_pct: float) -> bool:
    """A load field at its top code: the load on the cap."""
    return round(load_pct / LOAD_PCT) >= TOP_CODE


def a6_of(air_gs: float, rpm: float) -> float:
    """`A6` from 003's air and engine speed (four strokes in two turns)."""
    return A6_SLOPE * air_gs * 30000.0 / rpm + A6_ICPT


def _place(points, x):
    if x <= points[0]:
        return 0, 0, 0.0
    if x >= points[-1]:
        return len(points) - 1, len(points) - 1, 0.0
    for i in range(len(points) - 1):
        if points[i] <= x <= points[i + 1]:
            return i, i + 1, (x - points[i]) / (points[i + 1] - points[i])
    raise ValueError("axis not ascending")


def curve(points, values, x: float) -> float:
    """A curve interpolated, its ends held."""
    i, j, f = _place(points, x)
    return values[i] + (values[j] - values[i]) * f


def surface(rows_axis, cols_axis, rows, r: float, c: float) -> float:
    """A map interpolated both ways, its edges held."""
    i0, i1, fr = _place(rows_axis, r)
    j0, j1, fc = _place(cols_axis, c)
    top = rows[i0][j0] + (rows[i0][j1] - rows[i0][j0]) * fc
    bottom = rows[i1][j0] + (rows[i1][j1] - rows[i1][j0]) * fc
    return top + (bottom - top) * fr


class Maps:
    """The four tables, as (axis..., data) tuples; `from_image` reads them."""

    def __init__(self, cap, model, up, lo):
        self.cap_t, self.model_t, self.up_t, self.lo_t = cap, model, up, lo

    @classmethod
    def from_image(cls, path):
        sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)),
                                        "..", "ecu"))
        import m59img
        img = m59img.load(path)

        def two(o):
            r, c, _, rows = m59img.table(img, o)
            return r[2], c[2], rows

        def one(o):
            _, n, pts, end = m59img.axis(img, o)
            return pts, list(img[end:end + n])

        return cls(two(CAP), two(MODEL), one(WINDOW_UP), one(WINDOW_LO))

    def cap(self, rpm, b9):
        return surface(*self.cap_t, rpm / RPM_UNIT, b9)

    def model(self, rpm, b9):
        return surface(*self.model_t, rpm / RPM_UNIT, b9)

    def in_window(self, rpm, b9):
        x = rpm / RPM_UNIT
        return curve(*self.lo_t, x) < b9 < curve(*self.up_t, x)


def factor(s: Sample, maps: Maps) -> float:
    """C00D / 128 x D0D5 / 128 from one sample: D over the cap map."""
    a6 = a6_of(s.air, s.rpm)
    d = a6 if clipped(s.load) else 256 * LOAD_PCT * a6 / s.load
    return d / maps.cap(s.rpm, s.throttle / THROTTLE_DEG)


def read(path: str) -> list[Sample]:
    """A log's samples: 003 with the load field of the group beside it."""
    with open(path, encoding="cp1250", errors="replace") as fh:
        rows = list(csv.reader(fh))
    head = next((r for r in rows if any("Skupina" in c for c in r)), None)
    if head is None:
        raise ValueError(f"{path}: no group header")
    groups = {head[i + 1].strip().lstrip("'"): i
              for i, c in enumerate(head) if "Skupina" in c and i + 1 < len(head)}
    lg = next((g for g in LOAD_GROUPS if g in groups), None)
    if lg is None or "003" not in groups:
        raise ValueError(f"{path}: needs 003 and a group with the load field")
    a, g3 = groups[lg], groups["003"]
    out = []
    for r in rows:
        try:
            rpm, load = float(r[a + 1]), float(r[a + 2])
            t, rpm3, air, thr = (float(r[g3 + k]) for k in range(4))
        except (ValueError, IndexError):
            continue
        if rpm3 < 600 or abs(rpm - rpm3) > 80 or load <= 0:
            continue
        out.append(Sample(t, rpm3, air, thr, load))
    return out


def steady(samples):
    """Samples whose throttle and speed hold from the one before to the one after."""
    for p, s, n in zip(samples, samples[1:], samples[2:]):
        if (abs(s.throttle - p.throttle) <= 1.5 and abs(n.throttle - s.throttle) <= 1.5
                and abs(s.rpm - p.rpm) <= 120):
            yield s


def direct_errors(rows, maps):
    """[(t, rebuilt - direct, steady)] for `loadaxis.Sample` rows: the factor
    rebuilt from 006.2 and the row's own 003 less the ECU's own, `C00D` / 128
    x `D0D5` / 128 from 006.4 and 006.3. 006.3 shows two values of the intake
    air's code alike; the nearer is taken. Rows on the cap, without 003 or
    under 600 rpm are left out; steady is `steady()`'s rule on what is left."""
    import loadaxis as la
    kept = [r for r in rows
            if r.air is not None and r.rpm3 >= 600 and r.load > 0
            and not clipped(r.load)]
    ss = [Sample(r.t, r.rpm3, r.air, r.throttle, r.load) for r in kept]
    held = {s.t for s in steady(ss)}
    out = []
    for r, s in zip(kept, ss):
        own = [la.c00d_of(r.alt) * la.d0d5(t) / 128.0 ** 2 for t in la.t9a_of(r.iat)]
        e = min((factor(s, maps) - o for o in own), key=abs)
        out.append((r.t, e, r.t in held))
    return out


def direct_windows(errors, width=DIRECT_WINDOW_S, least=DIRECT_MIN_N):
    """[(t0, n, median error)] over the steady samples of each window that
    holds at least `least` of them."""
    by = collections.defaultdict(list)
    for t, e, held in errors:
        if held:
            by[int(t // width)].append(e)
    return [(k * width, len(v), statistics.median(v))
            for k, v in sorted(by.items()) if len(v) >= least]


def report_direct(path, maps, out=sys.stdout):
    import loadaxis as la
    rows = la.read(path)
    errs = direct_errors(rows, maps)
    name = os.path.basename(path)
    if not errs:
        print(f"{name}: no 006 with 003 off the cap", file=out)
        return
    wins = direct_windows(errs)
    held = [e for _, e, h in errs if h]
    miss = sum(abs(e) > DIRECT_TOL for _, e, _ in errs)
    print(f"{name}: rebuild less 006.4 x 006.3's term, {len(errs)} of {len(rows)} "
          f"rows off the cap, {len(held)} steady", file=out)
    print(f"  single samples outside {DIRECT_TOL}: {miss} of {len(errs)} "
          f"(reported, not judged); median {statistics.median(e for _, e, _ in errs):+.3f}",
          file=out)
    if wins:
        bad = [(t, n, m) for t, n, m in wins if abs(m) > DIRECT_TOL]
        meds = [m for _, _, m in wins]
        print(f"  stable minutes ({DIRECT_MIN_N}+ steady samples): {len(wins)}, "
              f"medians {min(meds):+.3f} to {max(meds):+.3f}, "
              f"outside {DIRECT_TOL}: {len(bad)}", file=out)
        for t, n, m in bad:
            print(f"    minute {t / 60:.0f}: {m:+.3f} (n {n})", file=out)


def report(path, maps, out=sys.stdout):
    ss = read(path)
    wot = [s for s in ss if s.throttle >= 80 and 2500 <= s.rpm <= 5300]
    name = os.path.basename(path)
    line = f"{name}: {len(ss)} samples"
    if wot:
        on = sum(clipped(s.load) for s in wot)
        mg = statistics.median(s.air * 30000 / s.rpm for s in wot)
        line += (f"; full throttle {len(wot)}, on the cap {on} "
                 f"({100 * on // len(wot)} %), {mg:.0f} mg a stroke")
    print(line, file=out)
    if maps is None:
        return
    idle = [factor(s, maps) for s in ss
            if s.rpm < 1000 and s.throttle < 6 and not clipped(s.load)]
    cap = [factor(s, maps) for s in wot if clipped(s.load)]
    for label, v in (("at idle", idle), ("on the cap", cap)):
        if len(v) >= 5:
            print(f"  factor x air factor {label}: {statistics.median(v):.3f} "
                  f"(n {len(v)})", file=out)
    cells = collections.defaultdict(list)
    window = []
    for s in steady(ss):
        if not 1800 <= s.rpm <= 4500:
            continue
        b9 = s.throttle / THROTTLE_DEG
        ratio = a6_of(s.air, s.rpm) / maps.model(s.rpm, b9)
        if maps.in_window(s.rpm, b9):
            window.append(ratio)
        for lo, hi in BINS:
            if lo <= s.throttle < hi:
                cells[(lo, hi)].append(ratio)
    parts = [f"{lo}-{hi} deg {statistics.median(v):.2f} (n {len(v)})"
             for (lo, hi) in BINS for v in [cells[(lo, hi)]] if len(v) >= 5]
    if parts:
        print("  load / throttle model, steady, 1,800-4,500 rpm: " + ", ".join(parts),
              file=out)
    if len(window) >= 5:
        print(f"  inside the adaptation's window: {statistics.median(window):.2f} "
              f"(n {len(window)})", file=out)


def main(argv=None):
    p = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    p.add_argument("logs", nargs="+")
    p.add_argument("--image", help="the ECU image the maps are read from")
    p.add_argument("--direct", action="store_true",
                   help="on a log with 006: the rebuild against 006.4 and 006.3")
    args = p.parse_args(argv)
    maps = Maps.from_image(args.image) if args.image else None
    if args.direct and maps is None:
        p.error("--direct needs --image")
    for path in args.logs:
        try:
            if args.direct:
                report_direct(path, maps)
            else:
                report(path, maps)
        except ValueError as e:
            print(e, file=sys.stderr)


if __name__ == "__main__":
    main()
