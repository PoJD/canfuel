#!/usr/bin/env python3
"""The lambda controller's swing at a warm standing idle, and the weak
strokes it holds (docs/engine-health/open.md S1, *The swing measured*;
the audit's A003.1 and A004.1).

    python tools/swingscan.py shape LOG...       the swing's shape and spread
    python tools/swingscan.py dose NN...         weak strokes by the controller's value
    python tools/swingscan.py phase NN...        lean / middle / rich by cylinder,
                                                 state and load, counts and denominators
    python tools/swingscan.py command NN...      weak strokes by the ECU's own fuel
                                                 command off 0x480 (A006.1)
    python tools/swingscan.py command --min-seconds 1500 NN...   only runs that
                                                 long, and their pool (A007.4)

``shape`` reads one VCDS log at a time (001 or 033, the controller field;
engine speed from any group of the same log, 700-900 rpm within 1.5 s):
the sample interval, the detrended spread (`weakcontext.detrended`), the
value grid, the autocorrelation, the median half cycle and its peaks. Only
a log that samples the controller faster than its period (001 alone, 0.3 s)
gives the period; three groups sample every 0.9 s.

``dose`` puts every warm, A/C-off, cut-free standing-idle stroke
(`weakcontext.Capture.moments`) of each capture, on each of its logs that
aligns (`weakcontext.offsets`, r >= `weakcontext.TRIM_MIN_R`), to the
nearest controller sample within `weakcontext.PHASE_TOL_S`, by that
sample's detrended value into `DOSE_EDGES`, and counts weak strokes
(`cylscan.WEAK_RPM`) per bin: cylinder 3 against the other three, or with
``--pairs`` 2 and 3 against 1 and 4. Then `scenario()`: the share of the
weak strokes in the bins at or under -1 %, and what moving only those bins
to the middle bin's rate would remove -- **a scenario, not a ceiling or a
prediction of a controller change** (A004.1).

``phase`` the same strokes in `weakcontext.PHASES` (±`PHASE_BAND_PCT`), each
cylinder's weak strokes and strokes by the stop's state (the lower of 2 and
3 over each minute, `cylscan.deviation`) and by load (0x280 b7 at the
stroke, under or over `LOAD_SPLIT_B7`); then lean/rich ratios for 2, 3,
1 + 4 and all four against `weakcontext.PHASE_NULL_LAGS`, and 2's ratio
against 3's (`ratio_z`).

``command`` reads the controller off the bus instead (the audit's A006.1):
0x480's fuel counter (`weakcontext.Capture.fuel`) carries the volume the
ECU commanded, one or two injections per update at idle. `events()` turns
each nonzero update q into max(1, round(q / u)) injections, u the run's
counter total over its strokes (the inferred count is printed beside the
strokes engine speed counts: they agree to a few in 40,000); then
`command_change()` is the counter per injection over the `CMD_WINDOW_S`
ending `CMD_GAP_S` before a stroke against the `CMD_BASE_S` before that,
in per cent, and `command_band()` puts it low / middle / high at
±`CMD_BAND_PCT`. **The window holds the stroke's own injection** (about
two revolutions before it), so this is the fuel the ECU sent that charge
relative to its own recent mean -- a command, not a delivered mass nor a
lambda, and the mean of every cylinder's injections in it, not that
cylinder's. Printed: the counter's correlation with 033.1 (the window
centred on each sample, where a log aligns), each cylinder's weak
strokes and strokes by band, the low/high ratio, the thirds of the stop
and the two loads, and `scenario()` with the low band at the middle's
rate -- **an association within a stop, not the result of a change**
(A006.1). On a capture with a cut it reads to the padded cut mask
(A005.2's scope), on any other every named run whole.

A capture listed in `cylscan.KNOWN_CUTS` is read on the run its cut names
alone; any other on every named run (`cylscan.py`'s rule, sound only on
the factory's fuel factor). Its logs are `weakcontext.SESSIONS`' and
`EXTRA_SESSIONS`'. Standard library only.
"""

import argparse
import bisect
import glob
import math
import os
import statistics
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import cutscan  # noqa: E402
import cylscan  # noqa: E402
import weakcontext as wc  # noqa: E402

FIXTURES = os.path.join(os.path.dirname(os.path.abspath(__file__)),
                        "..", "test", "fixtures")
#: Logs beside the captures weakcontext.SESSIONS does not list.
EXTRA_SESSIONS = {
    "79": ("vcds-fuel134-014-033-003.csv",),
    "80": ("vcds-fuel134b-014-033-003.csv",),
    "81": ("vcds-fuel134-adv8-014-033-003-2.csv",),
    "85": ("vcds-image-014-033-003-2.csv",),
}
#: The dose bins, the detrended controller value in per cent.
DOSE_EDGES = (-2.0, -1.0, -0.3, 0.3, 1.0, 2.0)
DOSE_LABELS = ("<=-2", "-2..-1", "-1..-0.3", "middle", "0.3..1", "1..2",
               ">=2")
#: `scenario`: the bins at or under -1 % and the middle bin.
LEAN_BINS = (0, 1)
MIDDLE_BIN = 3
#: `phase`: the load split, 0x280 b7 (open.md S1: the lean half's effect
#: is all at b7 21 and under).
LOAD_SPLIT_B7 = 21
IDLE_RPM = (700.0, 900.0)
#: `command` (A006.1): the short window and its gap before the stroke,
#: the baseline before it, the injections each must hold, the largest
#: change kept (a larger one is a load step, not the loop) and the band.
CMD_WINDOW_S = 0.30
CMD_GAP_S = 0.05
CMD_BASE_S = 4.0
CMD_EVENTS = (4, 13)
CMD_BASE_EVENTS = 60
CMD_MAX_PCT = 5.0
CMD_BAND_PCT = 1.0
CMD_BANDS = ("low", "middle", "high")
#: A weak stroke at least this far under its block median is also
#: counted as deep (the audit's A007.1: depth kept apart from the rate).
CMD_DEEP_RPM = 15


# --- pure ------------------------------------------------------------------------

def dose_bin(v, edges=DOSE_EDGES):
    """The bin of a detrended value: edges are upper bounds, inclusive."""
    for k, e in enumerate(edges):
        if v <= e:
            return k
    return len(edges)


def scenario(weak, n, lean=LEAN_BINS, middle=MIDDLE_BIN):
    """(total weak, the lean bins' share of them, the fraction removed if
    only the lean bins ran at the middle bin's rate) from per-bin weak
    counts and strokes. A scenario on observed rates, not a prediction."""
    total = sum(weak)
    lw = sum(weak[k] for k in lean)
    ln = sum(n[k] for k in lean)
    rate = weak[middle] / n[middle]
    return total, lw / total, (lw - ln * rate) / total


def ratio_z(a, b):
    """z of the difference of two lean/rich rate ratios on the log scale,
    each given as (lean weak, lean n, rich weak, rich n); Poisson errors."""
    def lr(x):
        wl, nl, wr, nr = x
        return math.log((wl / nl) / (wr / nr)), 1 / wl + 1 / wr
    (la, va), (lb, vb) = lr(a), lr(b)
    return (la - lb) / math.sqrt(va + vb)


def events(updates, strokes):
    """(u, [(t, q, injections)]) from [(t, counter increment)] over a run
    of `strokes` strokes: u the counter per stroke, each nonzero q taken as
    max(1, round(q / u)) injections."""
    ups = [(t, q) for t, q in updates if q]
    u = sum(q for _, q in ups) / strokes
    return u, [(t, q, max(1, round(q / u))) for t, q in ups]


class Command:
    """The counter per injection around any time, off `events()`."""

    def __init__(self, evs):
        self.t = [t for t, _, _ in evs]
        self.q, self.k = [0], [0]
        for _, q, k in evs:
            self.q.append(self.q[-1] + q)
            self.k.append(self.k[-1] + k)

    def change(self, t, width=CMD_WINDOW_S, gap=CMD_GAP_S):
        """Per cent, the window ending `gap` before t against the
        `CMD_BASE_S` before that; None outside the limits."""
        end = t - gap
        i, j, k = (bisect.bisect_left(self.t, x)
                   for x in (end - CMD_BASE_S, end - width, end))
        n, m = self.k[k] - self.k[j], self.k[k] - self.k[i]
        if not (CMD_EVENTS[0] <= n <= CMD_EVENTS[1]) or m < CMD_BASE_EVENTS:
            return None
        v = 100.0 * ((self.q[k] - self.q[j]) * m
                     / ((self.q[k] - self.q[i]) * n) - 1)
        return v if abs(v) < CMD_MAX_PCT else None


def command_band(v, band=CMD_BAND_PCT):
    """0 low, 1 middle, 2 high; the edges belong to the outer bands."""
    return 0 if v <= -band else 2 if v >= band else 1


def shape(lam):
    """The swing's figures from [(t, controller %)] at idle: sample
    interval, detrended sd, autocorrelation [(lag s, r)] to 15 samples,
    median half cycle (s) and the medians of the rich and lean half
    cycles' peaks."""
    det = [d for _, d in wc.detrended(lam)]
    dt = statistics.median(b[0] - a[0] for a, b in zip(lam, lam[1:]))
    m, var = statistics.mean(det), statistics.pvariance(det)
    ac = []
    for k in range(1, 16):
        if k >= len(det):
            break
        c = sum((det[i] - m) * (det[i + k] - m)
                for i in range(len(det) - k)) / (len(det) - k)
        ac.append((k * dt, c / var if var else 0.0))
    runs, peaks, seg = [], [], [det[0]]
    for a, b in zip(det, det[1:]):
        if (a > 0) == (b > 0):
            seg.append(b)
        else:
            runs.append(len(seg))
            peaks.append(max(seg, key=abs))
            seg = [b]
    pos = [p for p in peaks if p > 0] or [0.0]
    neg = [p for p in peaks if p < 0] or [0.0]
    return dict(dt=dt, sd=var ** 0.5, ac=ac,
                half=statistics.median(runs) * dt if runs else None,
                rich=statistics.median(pos), lean=statistics.median(neg))


# --- reading ---------------------------------------------------------------------

#: A gap over this many sample intervals breaks a log vouched for as one idle.
STANDING_GAP = 2.0
#: 033.2 crosses this voltage when the probe switches.
PROBE_V = 0.45


def crossings(vc, lo=None, hi=None):
    """Strict crossings of `PROBE_V` by 033.2 in [lo, hi) of the log's time."""
    v = []
    for t, f in vc.get("033", ()):
        if (lo is None or t >= lo) and (hi is None or t < hi):
            try:
                v.append(float(f[1].replace(",", ".")))
            except (ValueError, IndexError):
                pass
    return sum((a - PROBE_V) * (b - PROBE_V) < 0 for a, b in zip(v, v[1:]))


def controller(vc, standing=False):
    """[(t, controller %)] at idle from a read log, or []. 033 alone carries
    no engine speed, so nothing in such a log says it is an idle: `standing`
    is the caller's word, checked on the bus, that all of it is one (the
    audit's A009.5); a gap in it is then refused."""
    g = "033" if "033" in vc else "001" if "001" in vc else None
    if not g:
        return []
    k = 0 if g == "033" else 2
    lam, rpm = [], []
    for t, f in vc[g]:
        try:
            lam.append((t, float(f[k].replace(",", "."))))
        except (ValueError, IndexError):
            pass
    for gg in wc.RPM_GROUPS:
        for t, f in vc.get(gg, ()):
            try:
                rpm.append((t, float(f[0].replace(",", "."))))
            except (ValueError, IndexError):
                pass
    if standing:
        dt = [b[0] - a[0] for a, b in zip(lam, lam[1:])]
        if not dt or min(dt) <= 0 or max(dt) > STANDING_GAP * statistics.median(dt):
            raise ValueError("a gap or a step back in time: not one standing log")
        return lam
    rpm.sort()
    rt = [t for t, _ in rpm]

    def idle(t):
        i = bisect.bisect_left(rt, t)
        near = [rpm[j][1] for j in (i - 1, i)
                if 0 <= j < len(rpm) and abs(rpm[j][0] - t) < 1.5]
        return bool(near) and all(IDLE_RPM[0] <= r <= IDLE_RPM[1]
                                  for r in near)
    return [(t, v) for t, v in lam if idle(t)]


def capture_series(nn):
    """(capture, the runs read, [detrended controller samples per log])."""
    fs = glob.glob(os.path.join(FIXTURES, f"{nn}_*.txt"))
    if not fs:
        return None
    cap = wc.Capture(fs[0])
    cut = os.path.basename(fs[0]) in cylscan.KNOWN_CUTS
    runs = [r for r in cap.runs if getattr(r, "by_cut", False)] if cut \
        else cap.runs
    logs = wc.SESSIONS.get(nn, ()) + EXTRA_SESSIONS.get(nn, ())
    dets = []
    if logs:
        offs, vcs = wc.offsets(cap, [os.path.join(wc.VCDS_DIR, n)
                                     for n in logs])
        for p, how, first, off, r in offs:
            if off is None or r is None or r < wc.TRIM_MIN_R:
                continue
            pts = wc.vcds_samples(vcs[p], off).get("lambda controller %")
            if pts and len(pts) > 10:
                dets.append(wc.detrended(pts))
    return cap, runs, dets


def minute_states(run):
    """{minute from the run's start: '3 low' or '2 low'}."""
    out, t0, m = {}, run.T[0], 0
    while t0 + 60 * (m + 1) <= run.T[-1]:
        i0, i1 = run.span(t0 + 60 * m, t0 + 60 * (m + 1))
        d = cylscan.deviation(run, i0, i1)
        if d:
            out[m] = "3 low" if d[3] < d[2] else "2 low"
        m += 1
    return out


# --- commands --------------------------------------------------------------------

def cmd_shape(paths, lo=None, hi=None, standing=False):
    """The window is cut before the detrending, in the log's own time."""
    for p in paths:
        vc = cutscan.read_vcds(p)
        if not standing and "033" in vc and not any(g in vc for g in wc.RPM_GROUPS):
            print(f"{os.path.basename(p)}: no engine speed in the log; check on "
                  "the bus that all of it is a standing idle, then --standing")
            continue
        lam = [(t, v) for t, v in controller(vc, standing)
               if (lo is None or t >= lo) and (hi is None or t < hi)]
        if len(lam) < 60:
            print(f"{os.path.basename(p)}: too few idle samples")
            continue
        s = shape(lam)
        print(f"{os.path.basename(p)}: {len(lam)} idle samples every "
              f"{s['dt']:.2f} s; detrended sd {s['sd']:.2f} %; half cycle "
              f"{s['half']:.2f} s, peaks {s['rich']:+.2f} / {s['lean']:+.2f} %"
              + (f"; {crossings(vc, lo, hi)} crossings of {PROBE_V} V"
                 if "033" in vc else ""))
        print("   autocorrelation: " + " ".join(f"{l:.1f}:{r:+.2f}"
                                               for l, r in s["ac"]))


def cmd_dose(nns, pairs):
    keys = ("2+3", "1+4") if pairs else ("3", "others")
    tot = {k: ([0] * len(DOSE_LABELS), [0] * len(DOSE_LABELS)) for k in keys}
    for nn in nns:
        got = capture_series(nn)
        if not got:
            continue
        cap, runs, dets = got
        mom = [(t, c, e) for t, c, e, rr, _ in cap.moments() if rr in runs]
        for det in dets:
            ts = [x for x, _ in det]
            for t, c, e in mom:
                i = bisect.bisect_left(ts, t)
                near = [j for j in (i - 1, i) if 0 <= j < len(ts)
                        and abs(ts[j] - t) <= wc.PHASE_TOL_S]
                if not near:
                    continue
                v = det[min(near, key=lambda j: abs(ts[j] - t))][1]
                k = dose_bin(v)
                g = keys[0] if (c in (2, 3) if pairs else c == 3) else keys[1]
                tot[g][0][k] += e <= -cylscan.WEAK_RPM
                tot[g][1][k] += 1
        print(f"{nn}: read", flush=True)
    print("bins: " + " / ".join(DOSE_LABELS))
    for g, (w, n) in tot.items():
        print(f"{g:7} " + " ".join(
            f"{1000 * a / b:5.1f} ({a}/{b})" if b else "-" for a, b in zip(w, n)))
        if n[MIDDLE_BIN] and sum(w):
            total, share, removed = scenario(w, n)
            print(f"        {total} weak; at or under -1 %: {100 * share:.1f} % "
                  f"of them; those bins at the middle's rate: "
                  f"{100 * removed:.1f} % fewer (a scenario)")


def cmd_phase(nns):
    groups = {"2": (2,), "3": (3,), "1+4": (1, 4), "all": (1, 2, 3, 4)}
    series = []
    for nn in nns:
        got = capture_series(nn)
        if not got:
            continue
        cap, runs, dets = got
        for run in runs:
            states = minute_states(run)
            mom = []
            for t, c, e, rr, _ in cap.moments():
                if rr is not run:
                    continue
                s = states.get(int((t - run.T[0]) // 60), "-")
                b7 = cap.ch["b7"].at(t)
                load = "-" if b7 is None else (
                    f"b7<={LOAD_SPLIT_B7}" if b7 <= LOAD_SPLIT_B7
                    else f"b7>{LOAD_SPLIT_B7}")
                mom.append((t, c, e, s, load))
            for det in dets:
                series.append((nn, mom, det))
                cells = {}
                for ph, xs in wc.phase_bins([(t, (c, s, l), e) for t, c, e, s, l in mom],
                                            det).items():
                    for (c, s, l), e in xs:
                        for key in ((s, l), (s, "*"), ("*", l), ("*", "*")):
                            cell = cells.setdefault(key + (ph, c), [0, 0])
                            cell[0] += e <= -cylscan.WEAK_RPM
                            cell[1] += 1
                print(f"== {nn}, run {run.T[0]:.0f}-{run.T[-1]:.0f} s")
                for key in sorted({k[:2] for k in cells}):
                    for ph in wc.PHASES:
                        row = " ".join(
                            f"{c}:{cells.get(key + (ph, c), [0, 0])[0]}/"
                            f"{cells.get(key + (ph, c), [0, 0])[1]}"
                            for c in (1, 4, 3, 2))
                        print(f"   {key[0]:6} {key[1]:7} {ph:6} {row}")

    def counts(lag):
        out = {g: [0, 0, 0, 0] for g in groups}
        for _, mom, det in series:
            b = wc.phase_bins([(t, c, e) for t, c, e, _, _ in mom], det, lag)
            for ph, off in (("lean", 0), ("rich", 2)):
                for c, e in b[ph]:
                    for g, cs in groups.items():
                        if c in cs:
                            out[g][off] += e <= -cylscan.WEAK_RPM
                            out[g][off + 1] += 1
        return out

    obs = counts(0.0)
    null = [counts(l) for l in wc.PHASE_NULL_LAGS]

    def ratio(x):
        wl, nl, wr, nr = x
        return (wl / nl) / (wr / nr) if wr and nl and nr else float("inf")
    print("pooled, lean against rich:")
    for g in groups:
        r = ratio(obs[g])
        rs = [ratio(o[g]) for o in null]
        wl, nl, wr, nr = obs[g]
        print(f"   {g:4} {wl}/{nl} against {wr}/{nr}: ratio {r:.2f}; shifted "
              f"median {statistics.median(rs):.2f}, {sum(x >= r for x in rs)} "
              f"of {len(rs)} as high")
    if all(obs["2"]) and all(obs["3"]):
        print(f"   2's ratio against 3's: z {ratio_z(obs['2'], obs['3']):+.2f}")


def pool_cells(total, cells):
    """Add one run's `all` cells into `total`, in place: per group three
    bands of [weak, eligible, deep]. The pooled rate is the sum of the
    numerators over the sum of the denominators (A007.4), never a mean
    of the runs' rates."""
    for (key, g), x in cells.items():
        if key != "all":
            continue
        t = total.setdefault(g, [[0, 0, 0], [0, 0, 0], [0, 0, 0]])
        for band in range(3):
            for i in range(3):
                t[band][i] += x[band][i]
    return total


def _command_row(x):
    row = "  ".join(f"{b} {w}/{n} ({d} deep)" for b, (w, n, d) in zip(CMD_BANDS, x))
    (wl, nl, _), _, (wh, nh, _) = x
    r = f"{(wl / nl) / (wh / nh):.2f}" if wh and nl and nh else "-"
    return row, r


def cmd_command(nns, min_seconds=0.0):
    pooled, kept = {}, []
    for nn in nns:
        got = capture_series(nn)
        if not got:
            continue
        cap, runs, dets = got
        for run in runs:
            stop = run.T[run.cut.index(True)] if getattr(run, "by_cut", False) \
                and True in run.cut else run.T[-1]
            if stop - run.T[0] < min_seconds:
                continue
            strokes = bisect.bisect_left(run.T, stop) - 1
            ups = [(t, q) for t, q in zip(cap.fuel.t, cap.fuel.v)
                   if run.T[0] <= t < stop]
            u, evs = events(ups, strokes)
            cmd = Command(evs)
            print(f"== {nn}, run {run.T[0]:.0f}-{stop:.0f} s: {strokes} strokes, "
                  f"{sum(k for *_, k in evs)} injections inferred, "
                  f"{u:.2f} counts each")
            for det in dets:
                xy = [(y, cmd.change(t, gap=-CMD_WINDOW_S / 2)) for t, y in det
                      if run.T[0] <= t < stop]
                xy = [(a, b) for a, b in xy if b is not None]
                if len(xy) > 10:
                    print(f"   against 033.1, centred: r {statistics.correlation(*zip(*xy)):.3f}"
                          f" on {len(xy)} samples")
            cells = {}
            for t, c, e, rr, _ in cap.moments():
                if rr is not run or t >= stop:
                    continue
                v = cmd.change(t)
                if v is None:
                    continue
                b7 = cap.ch["b7"].at(t)
                minute = (t - run.T[0]) / 60
                keys = ("all", "min 0-10" if minute < 10 else
                        "min 10-20" if minute < 20 else "min 20-",
                        "-" if b7 is None else
                        f"b7<={LOAD_SPLIT_B7}" if b7 <= LOAD_SPLIT_B7
                        else f"b7>{LOAD_SPLIT_B7}")
                for key in keys:
                    for g in (str(c), "1+4" if c in (1, 4) else "2+3"):
                        cell = cells.setdefault((key, g), [[0, 0, 0], [0, 0, 0], [0, 0, 0]])
                        cell[command_band(v)][0] += e <= -cylscan.WEAK_RPM
                        cell[command_band(v)][1] += 1
                        cell[command_band(v)][2] += e <= -CMD_DEEP_RPM
            for key in ("all", "min 0-10", "min 10-20", "min 20-",
                        f"b7<={LOAD_SPLIT_B7}", f"b7>{LOAD_SPLIT_B7}"):
                for g in ("1", "2", "3", "4", "1+4", "2+3"):
                    if (key, g) not in cells:
                        continue
                    x = cells[(key, g)]
                    row, r = _command_row(x)
                    extra = ""
                    if key == "all" and g in ("2", "3") and x[1][1] and sum(w for w, *_ in x):
                        tot, share, rem = scenario([w for w, *_ in x], [n for _, n, _ in x],
                                                   lean=(0,), middle=1)
                        extra = (f"; the low band at the middle's rate: "
                                 f"{tot} -> {tot * (1 - rem):.0f}")
                    print(f"   {key:9} {g:3}  {row}  low/high {r}{extra}")
            pool_cells(pooled, cells)
            kept.append(f"{nn} {run.T[0]:.1f}-{stop:.1f}")
    if len(kept) > 1:
        print(f"== pooled, {len(kept)} runs"
              + (f" of at least {min_seconds:.0f} s" if min_seconds else "")
              + ": " + ", ".join(kept))
        for g in ("1", "2", "3", "4", "1+4", "2+3"):
            if g in pooled:
                row, r = _command_row(pooled[g])
                print(f"   all       {g:3}  {row}  low/high {r}")


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__.split("\n\n")[0])
    sub = ap.add_subparsers(dest="cmd", required=True)
    s = sub.add_parser("shape")
    s.add_argument("logs", nargs="+")
    s.add_argument("--from", dest="lo", type=float, help="seconds, the log's own time")
    s.add_argument("--to", dest="hi", type=float, help="seconds, the log's own time")
    s.add_argument("--standing", action="store_true",
                   help="all of the log is a standing idle, checked on the bus "
                        "(033 alone has no engine speed)")
    s = sub.add_parser("dose")
    s.add_argument("captures", nargs="+")
    s.add_argument("--pairs", action="store_true",
                   help="2 and 3 against 1 and 4 (the fuel images)")
    s = sub.add_parser("phase")
    s.add_argument("captures", nargs="+")
    s = sub.add_parser("command")
    s.add_argument("captures", nargs="+")
    s.add_argument("--min-seconds", type=float, default=0.0,
                   help="read only runs at least this long (to the cut "
                        "mask); more than one run read adds a pooled line")
    a = ap.parse_args(argv)
    if a.cmd == "shape":
        cmd_shape(a.logs, a.lo, a.hi, a.standing)
    elif a.cmd == "dose":
        cmd_dose(a.captures, a.pairs)
    elif a.cmd == "command":
        cmd_command(a.captures, a.min_seconds)
    else:
        cmd_phase(a.captures)
    return 0


if __name__ == "__main__":
    sys.exit(main())
