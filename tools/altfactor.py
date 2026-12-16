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

- **the throttle model fitted to the throttle body** (`--fit`, 16/12 night;
  docs/engine-health/plan.md Part 2, *The throttle model's fit*). Over the
  steady samples of every log with 003 and a load field since the body was
  fitted (2/10) and off the cap (a load field under 97 %): the model's value
  each sample asks for is `A6` / (the intake air's term x 0.96) -- 0.96 an
  assumed reference for the factor, the air's term 006.3's where a log has
  006 and 0.98 elsewhere (`alt1`'s median through its drive), both
  decisions. **The air against the model reads as an angle misread, the
  same at every engine speed**, so what is fitted is one curve: the `B9` a
  column of the map stands at -> the `B9` at which the original model
  holds that air. Each sample on the model's rise is inverted along its
  own speed to the `B9` that would give its air; a column's value is the
  weighted median of those around it, a few passes. Printed: the curve,
  in whole counts as `ecu/m59img.py`'s `THROTTLE_REMAP` holds it; the air
  over the model by the map's cells before and after, with the samples
  behind each; and, for the logs held out with `--hold`, the same table
  and the factor the adaptation would settle at inside its window, by
  throttle -- its proof is that this stands still across the bins. A
  `--hold` name no log answers to is an error, and the curve is set
  against the recipe's (`THROTTLE_REMAP`).

- **the recipe checked on drives it has not seen** (`--check`, the
  audit's A009.1): nothing is fitted; each drive (the parts of one log
  together) is read on its own against the model as `ecu/m59img.py`'s
  `THROTTLE_REMAP` writes it. **The limits are applied to the measured
  speed and throttle, unrounded, before a sample is given its cell**
  (the 10-degree column stands at 9.98 and its cell reaches down to
  where the map stands on its floor); what that leaves out is printed
  apart. Fits: every covered cell and bin inside its limits, at least one
  of each. Does not fit: any outside. Otherwise insufficient evidence.

The maps are read from the image at run time and never kept here (no image
enters the repository, `ecu/README.md`). Without `--image` only the cap's
share is printed.

    python altfactor.py LOG... [--image original.bin] [--direct]
    python altfactor.py LOG... --image original.bin --fit [--hold NAME...]
    python altfactor.py LOG... --image original.bin --check
"""
from __future__ import annotations

import argparse
import collections
import csv
import datetime
import os
import re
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

#: `--fit`: the factor the model is fitted to (an assumed reference: the
#: air's pressure at about 300 m, nothing on the car measures it); the
#: intake air's term where a log has no 006 (`alt1`'s median through its
#: drive, 0.984); the first day of the throttle body of 2/10; the load
#: field from which a sample may be marked by the cap; the samples the
#: curve is fitted on -- from 1,500 rpm and 8 to 52 degrees, on the
#: model's rise (counts of the model a count of `B9`), where an angle
#: can be read off the air -- and the fewest a column needs. Decisions.
REFERENCE, AIR_TERM = 0.96, 0.98
#: `A6` is a byte: a sample whose air gives more is a misread row (one log,
#: `s18-home`, holds 181 of them at a closed throttle).
A6_MAX = 255.0
BODY_SINCE = datetime.date(2026, 10, 3)
NEAR_CAP_PCT = 97.0
FIT_MIN_RPM, FIT_B9, FIT_MIN_SLOPE, FIT_MIN_N, FIT_PASSES = 1500, (18, 120), 0.6, 30, 6
#: `--check`: the speeds and angles judged, the fewest samples of a cell and
#: of a bin of the window, and the limits of their medians (decisions of
#: 16/12, `docs/engine-health/plan.md` Part 1, *Before the write*).
CHECK_MIN_RPM, CHECK_DEG = 1800, (10.0, 45.0)
CHECK_CELL_N, CHECK_CELL = 8, (0.93, 1.07)
CHECK_BIN_N, CHECK_BIN = 20, (0.90, 1.05)
#: The months of a Czech VCDS header.
MONTHS = {"září": 9, "říjen": 10, "listopad": 11, "prosinec": 12, "leden": 1,
          "únor": 2, "březen": 3, "duben": 4, "květen": 5, "červen": 6,
          "červenec": 7, "srpen": 8}

Sample = collections.namedtuple("Sample", "t rpm air throttle load term section",
                                defaults=(None, 0))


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


def log_date(path: str):
    """The day in a log's header, or None."""
    with open(path, encoding="cp1250", errors="replace") as fh:
        h = fh.readline().split(",")
    try:
        return datetime.date(int(h[3]), MONTHS[h[2].strip().lower()], int(h[1]))
    except (IndexError, KeyError, ValueError):
        return None


def _sections(rows):
    """[({group: its first column}, the section's rows)]: a log VCDS
    reconnected into holds several, each with its own header, and the order
    of the groups can change between them (`vcds-s18-home-014-001-003.csv`,
    the audit's A009.2)."""
    heads = [i for i, r in enumerate(rows) if any("Skupina" in c for c in r)]
    for i, end in zip(heads, heads[1:] + [len(rows)]):
        r = rows[i]
        yield ({r[k + 1].strip().lstrip("'"): k for k, c in enumerate(r)
                if "Skupina" in c and k + 1 < len(r)}, rows[i + 1:end])


def read(path: str) -> list[Sample]:
    """A log's samples: 003 with the load field of the group beside it, and
    the intake air's term (`D0D5` / 128) wherever the log has 006, whichever
    group the load came from. Each section is read by its own header; its
    times are its own, so a sample carries its section's number."""
    import loadaxis as la
    with open(path, encoding="cp1250", errors="replace") as fh:
        rows = list(csv.reader(fh))
    out, usable = [], False
    for n, (groups, body) in enumerate(_sections(rows)):
        lg = next((g for g in LOAD_GROUPS if g in groups), None)
        if lg is None or "003" not in groups:
            continue
        usable = True
        a, g3, g6 = groups[lg], groups["003"], groups.get("006")
        for r in body:
            try:
                rpm, load = float(r[a + 1]), float(r[a + 2])
                t, rpm3, air, thr = (float(r[g3 + k]) for k in range(4))
            except (ValueError, IndexError):
                continue
            if rpm3 < 600 or abs(rpm - rpm3) > 80 or load <= 0:
                continue
            term = None
            if g6 is not None:
                try:
                    term = la.d0d5(la.t9a_of(float(r[g6 + 3]))[0]) / 128.0
                except (ValueError, IndexError):
                    pass
            out.append(Sample(t, rpm3, air, thr, load, term, n))
    if not usable:
        raise ValueError(f"{path}: needs 003 and a group with the load field")
    return out


def pull_samples(path: str) -> int:
    """003's own samples at a full-throttle pull, before any is paired with a
    load field: `read()` drops those whose two speeds differ by over 80."""
    with open(path, encoding="cp1250", errors="replace") as fh:
        rows = list(csv.reader(fh))
    n = 0
    for groups, body in _sections(rows):
        g3 = groups.get("003")
        for r in body if g3 is not None else ():
            try:
                n += 2500 <= float(r[g3 + 1]) <= 5300 and float(r[g3 + 3]) >= 80
            except (ValueError, IndexError):
                pass
    return n


def steady(samples):
    """Samples whose throttle and speed hold from the one before to the one
    after, all three in one section of the log."""
    for p, s, n in zip(samples, samples[1:], samples[2:]):
        if (p.section == s.section == n.section
                and abs(s.throttle - p.throttle) <= 1.5
                and abs(n.throttle - s.throttle) <= 1.5
                and abs(s.rpm - p.rpm) <= 120):
            yield s


# --- the throttle model's fit ------------------------------------------------

def fit_points(samples):
    """[(rpm, B9, the model's value the sample asks for)] over a log's
    steady samples off the cap."""
    return [(s.rpm, s.throttle / THROTTLE_DEG,
             a6_of(s.air, s.rpm) / ((s.term or AIR_TERM) * REFERENCE))
            for s in steady(samples)
            if s.load < NEAR_CAP_PCT and a6_of(s.air, s.rpm) <= A6_MAX]


def model_inverse(maps, rpm, value):
    """(the `B9` at which the model reads `value` at this speed, its slope
    there), or None where the model does not rise through it."""
    ra, ca, rows = maps.model_t
    at = [surface(ra, ca, rows, rpm / RPM_UNIT, c) for c in ca]
    for j in range(len(ca) - 1):
        a, b = at[j], at[j + 1]
        if a <= value <= b and b > a:
            slope = (b - a) / (ca[j + 1] - ca[j])
            return ca[j] + (value - a) / slope, slope
    return None


def _weighted_median(pairs):
    pairs = sorted(pairs)
    half, acc = sum(w for _, w in pairs) / 2.0, 0.0
    for v, w in pairs:
        acc += w
        if acc >= half:
            return v
    return 0.0


def fit_remap(points, maps):
    """The angle curve: {column `B9`: the `B9` whose air the body lets in
    there}, for the columns inside `FIT_B9` that at least `FIT_MIN_N`
    samples on the model's rise speak for; and how many spoke for each."""
    ca = list(maps.model_t[1])
    inv = []
    for rpm, b9, value in points:
        if rpm < FIT_MIN_RPM or not FIT_B9[0] <= b9 <= FIT_B9[1]:
            continue
        x = model_inverse(maps, rpm, value)
        if x and x[1] >= FIT_MIN_SLOPE:
            inv.append((b9, x[0]))
    g, count = [float(c) for c in ca], {}
    free = [j for j in range(1, len(ca) - 1) if FIT_B9[0] <= ca[j] <= FIT_B9[1]]
    for _ in range(FIT_PASSES):
        for j in free:
            lo, mid, hi = ca[j - 1], ca[j], ca[j + 1]
            near = [(t - curve(ca, g, b), (b - lo) / (mid - lo) if b <= mid
                     else (hi - b) / (hi - mid)) for b, t in inv if lo < b < hi]
            count[ca[j]] = len(near)
            if len(near) >= FIT_MIN_N:
                g[j] += _weighted_median(near)
    return ({ca[j]: g[j] for j in free if count.get(ca[j], 0) >= FIT_MIN_N},
            count)


def remapped(maps, remap):
    """`maps` with the model's columns read at `remap`'s whole counts, as
    `ecu/m59img.py`'s recipe writes them."""
    sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)),
                                    "..", "ecu"))
    import m59img
    ra, ca, rows = maps.model_t
    return Maps(maps.cap_t, (ra, ca, m59img.remap_rows(list(ca), rows, remap)),
                maps.up_t, maps.lo_t)


def cell_table(points, maps, least=8):
    """{(row, column): (median of the asked value over the model's, n)} by
    the map's nearest cell."""
    ra, ca, _ = maps.model_t
    cells = collections.defaultdict(list)
    for rpm, b9, value in points:
        i = min(range(len(ra)), key=lambda k: abs(ra[k] - rpm / RPM_UNIT))
        j = min(range(len(ca)), key=lambda k: abs(ca[k] - b9))
        cells[(i, j)].append(value / maps.model(rpm, b9))
    return {k: (statistics.median(v), len(v)) for k, v in cells.items()
            if len(v) >= least}


def settled(samples, maps):
    """{throttle bin: (the factor the adaptation would settle at, n)} over
    the steady samples inside its window and off the cap: the load over
    model x the intake air's term."""
    bins = collections.defaultdict(list)
    for s in steady(samples):
        b9 = s.throttle / THROTTLE_DEG
        if s.load >= NEAR_CAP_PCT or not maps.in_window(s.rpm, b9):
            continue
        f = a6_of(s.air, s.rpm) / (maps.model(s.rpm, b9) * (s.term or AIR_TERM))
        for lo, hi in BINS:
            if lo <= s.throttle < hi:
                bins[(lo, hi)].append(f)
    return {k: (statistics.median(v), len(v)) for k, v in bins.items()
            if len(v) >= 5}


def _print_cells(title, table, maps, out):
    ra, ca, _ = maps.model_t
    cols = [j for j in range(len(ca)) if any(k[1] == j for k in table)]
    print(title, file=out)
    print("    rpm " + "".join(f"{ca[j] * THROTTLE_DEG:11.0f}" for j in cols),
          file=out)
    for i, r in enumerate(ra):
        if any(k[0] == i for k in table):
            print(f"  {r * RPM_UNIT:5.0f} " + "".join(
                f"{table[(i, j)][0]:5.2f}/{table[(i, j)][1]:<5d}"
                if (i, j) in table else "     .     " for j in cols), file=out)


def recipe_remap():
    """The curve as the recipe holds it."""
    sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)),
                                    "..", "ecu"))
    import m59img
    return dict(m59img.THROTTLE_REMAP)


def drives(paths):
    """{drive: [its logs]}: `-2`, `-3` ... are parts of one log."""
    out = collections.OrderedDict()
    for p in paths:
        stem = os.path.splitext(os.path.basename(p))[0]
        out.setdefault(re.sub(r"-\d{1,2}$", "", stem), []).append(p)
    return out


def check_drive(logs, maps):
    """One drive against the model in `maps`, `logs` its parts' samples:
    (verdict, {cell: (median, n)}, {bin: (median, n)}, the cells with the
    samples outside the limits kept in). The limits are put to the measured
    speed and throttle before the cells (the audit's A009.1)."""
    everything = [p for ss in logs for p in fit_points(ss)]
    points = [p for p in everything if p[0] >= CHECK_MIN_RPM
              and CHECK_DEG[0] <= p[1] * THROTTLE_DEG <= CHECK_DEG[1]]
    cells = cell_table(points, maps, least=CHECK_CELL_N)
    joined = [s._replace(section=(k, s.section))
              for k, ss in enumerate(logs) for s in ss]
    bins = {k: v for k, v in settled(joined, maps).items() if v[1] >= CHECK_BIN_N}
    bad = (any(not CHECK_CELL[0] <= m <= CHECK_CELL[1] for m, _ in cells.values())
           or any(not CHECK_BIN[0] <= m <= CHECK_BIN[1] for m, _ in bins.values()))
    verdict = ("does not fit" if bad else
               "fits" if cells and bins else "insufficient evidence")
    return verdict, cells, bins, cell_table(everything, maps, least=CHECK_CELL_N)


def report_check(paths, maps, out=sys.stdout):
    remap = recipe_remap()
    new = remapped(maps, remap)
    ra, ca, _ = new.model_t
    print(f"against the recipe's curve {remap}; nothing is fitted", file=out)
    for name, parts in drives(paths).items():
        logs = []
        for p in parts:
            try:
                logs.append(read(p))
                print(f"{os.path.basename(p)}: {len(logs[-1])} samples", file=out)
            except ValueError as e:
                print(f"NOT READ: {e}", file=out)
        verdict, cells, bins, everything = check_drive(logs, new)
        print(f"{name}: {verdict.upper()}", file=out)
        _print_cells(f"  over the recipe's model, from {CHECK_MIN_RPM:,} rpm, "
                     f"{CHECK_DEG[0]:.0f}-{CHECK_DEG[1]:.0f} deg as measured "
                     f"(judged, {CHECK_CELL[0]}-{CHECK_CELL[1]}):", cells, new, out)
        print("  the factor inside the window: " + (", ".join(
            f"{lo}-{hi} deg {m:.3f} (n {n})" for (lo, hi), (m, n) in bins.items())
            or f"no bin with {CHECK_BIN_N} samples")
            + f" (judged, {CHECK_BIN[0]}-{CHECK_BIN[1]})", file=out)
        low = {k: v for k, v in everything.items()
               if ra[k[0]] * RPM_UNIT >= CHECK_MIN_RPM and k not in cells
               and 9.5 <= ca[k[1]] * THROTTLE_DEG <= CHECK_DEG[1]}
        if low:
            print("  left out by the limits, not judged: " + ", ".join(
                f"{ra[i] * RPM_UNIT:.0f} rpm {ca[j] * THROTTLE_DEG:.0f} deg "
                f"{m:.2f} (n {n})" for (i, j), (m, n) in sorted(low.items())),
                file=out)
        none = [c for c in sorted(remap) if not any(ca[j] == c for _, j in cells)]
        if none:
            print("  fitted columns this drive does not cover: " + ", ".join(
                f"{c * THROTTLE_DEG:.0f} deg" for c in none), file=out)


def report_fit(paths, maps, hold=(), out=sys.stdout):
    missing = [h for h in hold if not any(h in os.path.basename(p) for p in paths)]
    if missing:
        raise SystemExit(f"--hold: no log is named {', '.join(missing)}")
    fit, held, used, skipped = [], {}, 0, 0
    for path in paths:
        day = log_date(path)
        try:
            ss = read(path)
        except ValueError as e:
            if any(h in os.path.basename(path) for h in hold):
                print(f"held out and NOT READ: {e}", file=out)
            continue
        if day is None or day < BODY_SINCE:
            skipped += 1
            continue
        name = os.path.basename(path)
        if any(h in name for h in hold):
            held[name] = ss
        else:
            used += 1
            fit += fit_points(ss)
    remap, count = fit_remap(fit, maps)
    whole = {c: round(v) for c, v in remap.items() if round(v) != c}
    new = remapped(maps, whole)
    print(f"{used} logs since {BODY_SINCE:%d/%m/%Y} with 003 and a load field "
          f"({skipped} before it or undated, {len(held)} held out), "
          f"{len(fit)} steady samples off the cap", file=out)
    print("the angle curve, column -> the original model's angle "
          "(degrees; B9; samples):", file=out)
    for c, v in sorted(remap.items()):
        print(f"  {c * THROTTLE_DEG:5.1f} -> {v * THROTTLE_DEG:5.1f}   "
              f"{c:3d} -> {v:6.1f}   n {count[c]}"
              + ("" if c in whole else "   (left: under half a count)"), file=out)
    print(f"THROTTLE_REMAP = {whole}"
          + ("   (the recipe's)" if whole == recipe_remap()
             else f"   (NOT the recipe's {recipe_remap()})"), file=out)
    _print_cells("the asked value over the original model, median/n by cell "
                 "(throttle in degrees):", cell_table(fit, maps), maps, out)
    _print_cells("over the fitted model:", cell_table(fit, new), new, out)
    for name, ss in held.items():
        print(f"held out: {name}", file=out)
        _print_cells("  over the fitted model:", cell_table(fit_points(ss), new),
                     new, out)
        for label, m in (("original", maps), ("fitted", new)):
            st = settled(ss, m)
            print(f"  the factor inside the window, {label} model: " + ", ".join(
                f"{lo}-{hi} deg {st[(lo, hi)][0]:.2f} (n {st[(lo, hi)][1]})"
                for lo, hi in BINS if (lo, hi) in st), file=out)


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
    raw = pull_samples(path)
    if raw:
        line += f"; 003 alone {raw}, unpaired {raw - len(wot)}"
    print(line, file=out)
    if maps is None:
        return
    idle = [factor(s, maps) for s in ss
            if s.rpm < 1000 and s.throttle < 6 and not clipped(s.load)]
    cap = [factor(s, maps) for s in wot if clipped(s.load)]
    # the product with the intake air's term: 006.4 is the factor alone
    # (the audit's A009.3)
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
    p.add_argument("--fit", action="store_true",
                   help="the throttle model fitted to the logs' air: one angle curve")
    p.add_argument("--hold", nargs="*", default=(), metavar="NAME",
                   help="with --fit: logs whose names hold NAME are kept out "
                        "of the fit and read against it")
    p.add_argument("--check", action="store_true",
                   help="each drive against the recipe's curve, nothing fitted")
    args = p.parse_args(argv)
    maps = Maps.from_image(args.image) if args.image else None
    if (args.direct or args.fit or args.check) and maps is None:
        p.error("--direct, --fit and --check need --image")
    if args.check:
        report_check(args.logs, maps)
        return
    if args.fit:
        report_fit(args.logs, maps, args.hold)
        return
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
