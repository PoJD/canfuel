#!/usr/bin/env python3
"""The lambda gain maps' load `A6`, recovered from a VCDS 006 log.

docs/engine-health/plan.md Part 2, *The lambda loop in the code*;
ecu/README.md, *The lambda controller* and *The load field*. Written
16/12/2026 for `loop1` (the audit's A006.2 proposed the method, A007.2
the windows, A007.3 the rule that an inconsistent inversion is not used).

The gain maps `0xA57F` (the ramp) and `0xA5D3` (the jump) read `A6`, and
no VCDS group shows it: the load field of 002.2, 005.2, 006.2, 014.2 ...
is floor(256 x A6 / D), with D = floor(CA92 / 100) moving with the
ECU's altitude factor and the intake air. Group 006 carries the load
field, the intake air `9A` (006.3) and the altitude factor `C00D`
(006.4) together, so D can be rebuilt sample by sample and the field
inverted to the whole values of `A6` it admits.

**What D is built from** (read in `m96dis.py`'s listing of the original;
the ECU's own arithmetic, every step a floor):

    CA92 = 15500 x clamp(C00D, 64, 154) / 128      (the corner of 0x8D26 /
           x D0D5 / 128                             0x8D7A, 155 x 100)
           x 128 / 128                             (0x8DEE, flat)
    D0D5 = the curve 0x9298 on 9A, interpolated and floored
    D    = CA92 / 100

The corner holds only below 1,040 rpm with the throttle `B9` under 92
(003.3 reads about 4 at a warm idle): a log outside it is refused, not
read. The slot table's pointer offset `C5DD` is taken as 0, the one
offset that points the blend at two load maps (*a decision*: no write to
`C5DD` was found). Floor rather than rounding in the curve, and the
clamp's limits, are what `loop1` itself confirmed: with them 5 of 2,728
samples admit no `A6`; with the curve rounded, 539; with C00D one off
either way, over 2,000.

**The display's scales** (the handlers' format bytes, KWP1281's types):
006.2 type 2, 0.002 x 195 x code % (0.39 a count); 006.3 type 5,
1.5 x (9A / 2 + 68 - 100) degC, so each shown value is two values of
`9A`; 006.4 type 20, 100 x (C00D - 128) / 128 %.

    python loadaxis.py LOG [--window 300]   A6 by window: kept, rejected, D, A6
    python loadaxis.py LOG --air            A6 against 003's air a revolution
"""
from __future__ import annotations

import argparse
import collections
import csv
import statistics
import sys

#: The curve 0x9298 (D0D5) on the intake air `9A`: axis and values.
D0D5_AXIS = (37, 64, 94, 137, 171)
D0D5_VALUES = (138, 133, 128, 122, 117)
#: 0x8D26 / 0x8D7A at their corner, x 100 (`MULUB F0,F1,#64`).
CORNER = 15500
#: The clamp of C00F on C00D.
C00F_MIN, C00F_MAX = 64, 154
#: The load field's scale, % a count (type 2, 0.002 x 195).
LOAD_PCT = 0.39
#: The corner's limits: the rpm axis' first point and the throttle's.
CORNER_RPM = 1040
CORNER_B9 = 92
THROTTLE_DEG = 0.434        # 003.3, type 3, 0.002 x 217 a count


def d0d5(t9a: int) -> int:
    """The curve 0x9298 at `9A`, interpolated and floored, ends held."""
    if t9a <= D0D5_AXIS[0]:
        return D0D5_VALUES[0]
    if t9a >= D0D5_AXIS[-1]:
        return D0D5_VALUES[-1]
    for i in range(len(D0D5_AXIS) - 1):
        x0, x1 = D0D5_AXIS[i], D0D5_AXIS[i + 1]
        if x0 <= t9a <= x1:
            y0, y1 = D0D5_VALUES[i], D0D5_VALUES[i + 1]
            return (y0 * (x1 - x0) * 256 + (y1 - y0) * (t9a - x0) * 256) // (x1 - x0) // 256
    raise AssertionError(t9a)


def divisor(c00d: int, t9a: int) -> int:
    """D = floor(CA92 / 100) at the maps' corner."""
    c = min(max(c00d, C00F_MIN), C00F_MAX)
    x = CORNER * c // 128
    x = x * d0d5(t9a) // 128
    return x // 100


def field(a6: int, d: int) -> int:
    """The load field's code for `A6` at D (255 when A6 >= D)."""
    return 255 if a6 >= d else 256 * a6 // d


def c00d_of(pct: float) -> int:
    """006.4's % back to `C00D`."""
    return round(pct * 128 / 100 + 128)


def t9a_of(deg_c: float) -> tuple[int, int]:
    """006.3's degC back to the two values of `9A` it shows alike."""
    b = round(deg_c / 1.5) + 100
    return 2 * (b - 68), 2 * (b - 68) + 1


def invert(code: int, ds) -> set[int]:
    """Every `A6` that some D in ds shows as code."""
    return {a for d in ds for a in range(256) if field(a, d) == code}


Sample = collections.namedtuple("Sample", "t rpm load iat alt rpm3 air throttle advance")


def read(path: str) -> list[Sample]:
    """The 006 samples of a VCDS log, with 003's beside them if it was logged."""
    with open(path, encoding="cp1250", errors="replace") as fh:
        rows = list(csv.reader(fh))
    head = next((r for r in rows if any("Skupina" in c for c in r)), None)
    if head is None:
        raise ValueError(f"{path}: no group header")
    groups = {}
    for i, c in enumerate(head):
        if "Skupina" in c and i + 1 < len(head):
            groups[head[i + 1].strip().lstrip("'")] = i
    if "006" not in groups:
        raise ValueError(f"{path}: no group 006")
    a = groups["006"]
    g3 = groups.get("003")
    out = []
    for r in rows:
        try:
            t, rpm, load, iat, alt = (float(r[a + k]) for k in range(5))
        except (ValueError, IndexError):
            continue
        rest = (None,) * 4
        if g3 is not None:
            try:
                rest = tuple(float(r[g3 + k]) for k in (1, 2, 3, 4))
            except (ValueError, IndexError):
                pass
        out.append(Sample(t, rpm, load, iat, alt, *rest))
    return out


def outside_corner(s: Sample) -> bool:
    if s.rpm >= CORNER_RPM:
        return True
    return s.throttle is not None and s.throttle / THROTTLE_DEG >= CORNER_B9


def solve(s: Sample) -> tuple[set[int], set[int]]:
    """(the A6 the sample admits, the D it was read with)."""
    code = round(s.load / LOAD_PCT)
    c00d = c00d_of(s.alt)
    ds = {divisor(c00d, t) for t in t9a_of(s.iat)}
    return invert(code, ds), ds


def windows(samples, width):
    out = collections.OrderedDict()
    for s in samples:
        out.setdefault(int(s.t // width), []).append(s)
    return out


def report(samples, width=300, out=sys.stdout):
    total = kept_all = 0
    pooled = collections.Counter()
    for w, ss in windows(samples, width).items():
        a6 = collections.Counter()
        dset = collections.Counter()
        kept = rejected = outside = 0
        for s in ss:
            if outside_corner(s):
                outside += 1
                continue
            got, ds = solve(s)
            for d in ds:
                dset[d] += 1
            if not got:
                rejected += 1
                continue
            kept += 1
            for a in got:
                a6[a] += 1 / len(got)
        pooled.update(a6)
        total += len(ss)
        kept_all += kept
        mean = sum(k * v for k, v in a6.items()) / kept if kept else float("nan")
        ids = " ".join(f"{k}:{round(v)}" for k, v in sorted(a6.items()))
        print(f"{w * width / 60:5.1f}-{(w + 1) * width / 60:5.1f} min  kept {kept:4d}  "
              f"rejected {rejected:3d}  outside {outside:3d}  D {min(dset) if dset else '-'}"
              f"-{max(dset) if dset else '-'}  A6 mean {mean:5.2f}  [{ids}]", file=out)
    print(f"all: {kept_all} of {total} kept; A6 "
          + " ".join(f"{k}:{round(v)}" for k, v in sorted(pooled.items())), file=out)


def air_fit(samples):
    """A6 against 003's air a revolution: (slope, intercept, r over 15-sample means, n)."""
    xs, ys = [], []
    for s in samples:
        if s.air is None or outside_corner(s) or not s.rpm3:
            continue
        got, _ = solve(s)
        if len(got) != 1:
            continue
        xs.append(s.air / s.rpm3 * 1000)
        ys.append(next(iter(got)))
    n = 15
    mx = [statistics.mean(xs[i:i + n]) for i in range(0, len(xs) - n + 1, n)]
    my = [statistics.mean(ys[i:i + n]) for i in range(0, len(ys) - n + 1, n)]
    fit = statistics.linear_regression(mx, my)
    return fit.slope, fit.intercept, statistics.correlation(mx, my), len(xs)


def main(argv=None):
    p = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    p.add_argument("log")
    p.add_argument("--window", type=float, default=300, help="seconds (300)")
    p.add_argument("--air", action="store_true", help="A6 against 003's g/s a revolution")
    args = p.parse_args(argv)
    samples = read(args.log)
    if args.air:
        slope, icpt, r, n = air_fit(samples)
        print(f"A6 = {slope:.2f} x g/s / rpm x 1000 {icpt:+.2f}  (r {r:.2f} over 15-sample means, {n} samples)")
    else:
        report(samples, args.window)


if __name__ == "__main__":
    main()
