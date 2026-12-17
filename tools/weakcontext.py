#!/usr/bin/env python3
"""Around a weak stroke, by cylinder -- what the bus and VCDS show before and after.

docs/engine-health/open.md S1, *Around a weak stroke, by cylinder*. Written
29/11/2026 for the owner's question: now that every stroke has its
cylinder (`cylscan.py`), what do the bus and VCDS show in the seconds
before and after each weak one -- the air, the lambda controller, the
injection -- and how far ahead of a weak stroke does anything move at all?
`dipcontext.py` (10/10) asked the same of the dips of engine speed, which
name no cylinder, over a second either side; this asks it of 3's weak
strokes and of the other three's apart, over six seconds before and four
after. Kept as a tool for the reason idledips.py gives for itself: a
reading made by a script that is not kept cannot be checked.

What a reading is
-----------------

Every stroke of a warm, named standing idle (`cylscan.idle_runs`, oil at
least `cylscan.WARM_OIL_C`, the A/C off, no injector cut) whose window,
`PRE_S` before to `POST_S` after, lies inside its run is a moment. A
**weak** stroke is one `cylscan.WEAK_RPM` or more under its own cylinder's
median step (`cylscan.weak`); every `CONTROL_EVERY`-th moment, weak or
not, is a **control**. Each channel is read at `OFFSETS` from the stroke,
less its own mean over `BASE` (6-10 s before), and averaged over the
weak strokes of a group -- cylinder 3 (all, the deep ones, the isolated
ones), or 1, 4 and 2 together -- and over the controls. **A group is
printed less the controls**, so what is left moved around that group's
weak strokes and not at a moment picked at random; the controls' own
mean is printed beside, for the drift every moment shares.

``--phase``
    The strokes against the lambda controller's own swing (1/12, *the
    owner's question*: does the ECU reckon the mixture wrong?). Every
    moment is given the controller's value (001 or 033) of the nearest
    VCDS sample within `PHASE_TOL_S`, less the mean of the samples
    `PHASE_DETREND_S` either side, so only the swing about λ 1 is left;
    the moments are split at ±`PHASE_BAND_PCT` into the lean phase (the
    controller taking fuel away), the middle and the rich phase, and
    each phase gives 3's and the others' weak strokes per 1000 and the
    spread of the others' residuals (the common part's). The same is
    read with the controller shifted by `PHASE_NULL_LAGS`, where no
    stroke shares a phase with its sample, for the spread chance gives.

``--bus``
    The bus channels: engine speed averaged over one engine cycle; the
    injection time (0x288 b6, about 0.08 ms a count), and the fuel
    counter's rate (0x480), as per cent of their level; 0x280 b1, b4 and
    b7 (the inner torque with and without external interventions and
    the driver's demand by opendbc's names, b7's 1.06 Nm a count
    measured -- docs/firmware/can-decoding.md, *The bus byte by byte*);
    and the strokes themselves, the weak stroke's own cylinder and the
    other three, each as its residual (`cylscan`'s E) averaged over
    `STROKE_WIN_S` either side. At idle b1, b4, b7 and b6 move in steps
    of two counts, so only a mean over many strokes reads them finer.

``--strokes``
    The residuals stroke by stroke, k strokes from the weak one (k = 4 is
    the same cylinder one cycle before or after), not less the controls.

``--vcds``
    The same for every VCDS field `FIELDS` names, for the logs `SESSIONS`
    lists beside each capture given. VCDS samples a group at 1.1 a
    second (three groups) or 3.3 (one alone), so a field is read by lag,
    in bins of `VCDS_BIN_S`: every sample within the window of a weak
    stroke goes to the bin of its lag. Each log is put on the capture's
    clock by `offsets()`; ``--offsets`` prints them alone.

``--split CHANNEL``
    Per capture: the mean of a bus channel over each of `SPLIT_WINDOWS`,
    3's weak strokes less the controls, so that a mean carried by one
    capture shows as such.

``--svg OUT [--lang cs]``
    The figure (docs/engine-health/weak-stroke-context.svg): engine speed,
    the injection and b1 from the bus, the advance, the lambda controller
    and the air mass from VCDS, each group less the controls with a band
    of two standard errors on 3's, and the strokes one by one. A light
    card with a dark variant for a dark page; no script.

``--coupling``
    How a stroke follows the strokes before it, every moment: the
    correlation of each cylinder's residual with the residual k strokes
    before (k = 1 is mostly how `cylscan` reads a stroke -- a quarter of
    its loss shows in the slot before, `cylscan.OWN_SHARE`); and the share
    of weak strokes on 3 and on the others by the quintile of the same
    cylinder's residual one cycle before.

``--spark``
    The governor's spark, from every 003 sample at a warm, A/C-off
    standing idle in the logs `SESSIONS` lists (not only round weak
    strokes): the advance less its mean over `SPARK_LOCAL_S` either side,
    against engine speed averaged over one cycle at `SPARK_LAGS` before
    the sample, less its own mean -- the correlation and the slope, degrees
    per rpm. How much spark the ECU takes for a stroke's overshoot.

How a log is set against its capture (`offsets`)
------------------------------------------------

A log with driving in it aligns on engine speed (`coarse_align`, the
reading `cutscan.align` makes, faster). A log taken wholly at a standing
idle does not (docs/engine-health/vcds.md, *Recording VCDS and the CAN
bus together*), and is first set by its header's clock -- whole seconds --
against the capture's start that the session's driving log nearest in
time gives. Either way the offset is then **trimmed on the idle itself**
(`trim`): VCDS reads the idle in steps of 40 rpm (10 in 055), and where
the true speed sits near a step's edge the step flips with the 0.8 Hz
swing, so its correlation with the bus's cycle-averaged speed peaks
sharply -- on 55's petrol station (a driving log, so the answer is
known) 0.05 s from the alignment on the whole drive, r 0.74 against 0.4
at 0.3 s either side. A log whose trimmed peak is under `TRIM_MIN_R` is
not used.

    python weakcontext.py --bus FILE [FILE ...]
    python weakcontext.py --strokes FILE [FILE ...]
    python weakcontext.py --vcds FILE [FILE ...]
    python weakcontext.py --split CHANNEL FILE [FILE ...]
    python weakcontext.py --coupling FILE [FILE ...]
    python weakcontext.py --spark FILE [FILE ...]
    python weakcontext.py --offsets FILE [FILE ...]
    python weakcontext.py --svg OUT [--lang cs] FILE [FILE ...]
"""
from __future__ import annotations

import argparse
import bisect
import os
import statistics
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import canlog  # noqa: E402
import cutscan  # noqa: E402
import cylscan  # noqa: E402

#: The window read around each stroke, and the baseline inside it.
PRE_S = 10.0
POST_S = 4.0
BASE = (-10.0, -6.0)
#: The offsets read, seconds from the weak stroke, and those printed.
OFFSETS = tuple(round(-6.0 + 0.1 * i, 1) for i in range(101))
SHOWN = (-6.0, -5.0, -4.0, -3.0, -2.5, -2.0, -1.6, -1.2, -1.0, -0.8, -0.6,
         -0.4, -0.3, -0.2, -0.1, 0.0, 0.1, 0.2, 0.3, 0.4, 0.6, 0.8, 1.0,
         1.2, 1.6, 2.0, 3.0, 4.0)
#: A weak stroke at least this deep is counted as deep as well.
DEEP_RPM = 20.0
#: A weak stroke with no other weak stroke this long before it is isolated.
ISOLATE_S = 2.0
#: Every this-many-th moment is a control (prime to 4: every cylinder).
CONTROL_EVERY = 17
#: One engine cycle at idle: engine speed is averaged over it, on a grid
#: of this step.
CYCLE_S = 0.152
GRID_S = 0.01
#: The strokes' residuals and the fuel counter are averaged this far either
#: side of each offset.
STROKE_WIN_S = 0.2
FUEL_WIN_S = 0.25
#: --strokes: strokes either side of the weak one.
STROKE_K = 8
#: --coupling: the lags read, and residuals past this left out of the
#: correlation (a stroke that far out is a misfire, not scatter).
COUPLE_K = 12
COUPLE_CLIP_RPM = 40.0
#: --coupling, by capture: a capture is read with this many weak strokes on
#: 3 after the two ends together.
COUPLE_MIN_WEAK = 8
#: --vcds: lag bins, and how far the trim looks either side of the first
#: offset, in what steps, and the least peak it accepts.
VCDS_BIN_S = 0.3
TRIM_S = 4.0
TRIM_STEP_S = 0.05
TRIM_MIN_R = 0.4
#: --spark: the lags read (engine speed this long before the sample), and
#: the window either side that the advance and the speed are taken from.
SPARK_LAGS = tuple(round(-0.6 + 0.05 * i, 2) for i in range(25))
SPARK_LOCAL_S = 5.0
#: --split: the windows, seconds from the weak stroke.
#: --phase: the nearest VCDS sample within this much of a stroke.
PHASE_TOL_S = 0.15
#: --phase: the controller's level, the mean of its samples this far either side.
PHASE_DETREND_S = 5.0
#: --phase: lean and rich at this much of the controller under and over its level.
PHASE_BAND_PCT = 1.0
#: --phase: the shifts that read chance (no phase shared at 3 s and more).
PHASE_NULL_LAGS = tuple(round(k * 0.37, 2) for k in range(8, 60)) + \
    tuple(round(-k * 0.37, 2) for k in range(8, 60))
PHASES = ("lean", "middle", "rich")

SPLIT_WINDOWS = ((-6.0, -3.0), (-3.0, -1.5), (-1.5, -0.5), (-0.5, -0.05),
                 (0.0, 0.5), (0.5, 1.5), (1.5, 4.0))

#: The fields read, by group: (index after the time column, name). Engine
#: speed is index 0 in every group that has it (033 and 020 do not).
FIELDS = {
    "001": ((2, "lambda controller %"),),
    "002": ((1, "load %"), (2, "injection ms"), (3, "air g/s")),
    "003": ((1, "air g/s"), (2, "throttle deg"), (3, "advance deg BTDC")),
    "004": ((1, "supply V"),),
    "014": ((1, "load %"),),
    "033": ((0, "lambda controller %"), (1, "front probe V")),
    "036": ((0, "rear probe V"),),
    "055": ((1, "idle regulator g/s"), (2, "learnt idle air g/s")),
}
RPM_GROUPS = ("055", "003", "014", "001", "002", "004")

#: The VCDS logs beside each capture (test/fixtures/README.md). Logs of
#: loads, pulls, holds above idle and basic settings are left out: none is
#: a plain warm idle. Not here: `28` (sessionA2's logs fit it nowhere on
#: engine speed, the best 173 rpm out) and `36` (item5's second log
#: neither); `35` has no warm named idle.
SESSIONS = {
    "19": ("vcds-postfix-drive-003-014.csv",),
    "24": ("vcds-mafswap-002-032.csv", "vcds-mafswap-002-014.csv"),
    "25": ("vcds-sessionA-003-014-055.csv",),
    "26": ("vcds-sessionA-003-014-055.csv",),
    "27": ("vcds-sessionA2-003-014-055.csv",),
    "29": ("vcds-sessionB-014-055-033.csv",),
    "30": ("vcds-step2b-014-055-033.csv", "vcds-step2b-a3-014-055-003.csv",
           "vcds-step2c-home-014-055-003.csv"),
    "31": ("vcds-step4-014-003-020.csv", "vcds-step5-014-055-003.csv"),
    "32": ("vcds-step3-1-drive-014-001-020.csv", "vcds-step3-1-warm-001.csv"),
    "37": ("vcds-item5-drive3-014-001-003.csv",),
    "39": ("vcds-drive-home-014-001-003-2.csv",),
    "42": ("vcds-step5a-014-055-003.csv", "vcds-step5a-warm-014-055-003.csv"),
    "43": ("vcds-step5b-014-055-003.csv", "vcds-step5b-warm-014-055-003.csv"),
    "44": ("vcds-step8-home-2-014-001-003.csv",
           "vcds-step8-wait-014-001-003.csv"),
    "46": ("vcds-step8-after-014-001-003.csv",),
    "47": ("vcds-step8d-drive-014-032-036-2.csv",),
    "49": ("vcds-step6w-drive-014-020-033-2.csv",
           "vcds-step6w-stop-014-032-036.csv"),
    "50": ("vcds-step6q-A-014-004-003.csv", "vcds-step6q-B-003.csv",
           "vcds-step6q-C-001.csv", "vcds-step6q-stop-003.csv",
           "vcds-step6q-stop-001.csv", "vcds-step6q-stop-004-055-014.csv"),
    "51": ("vcds-step8a-drive-014-001-003-2.csv",
           "vcds-step8a-refuel-014-001-003.csv",
           "vcds-step8a-refuel-014-001-003-2.csv",
           "vcds-step8a-home-014-001-003.csv"),
    "52": ("vcds-step8a2-drive-014-070-004-2.csv",),
    "53": ("vcds-step8h-warmup-014-001-003-2.csv",
           "vcds-step8h-idle-014-055-036.csv"),
    "54": ("vcds-step8z-cold-001-032-070-2.csv",
           "vcds-step8z-stop-014-032-070.csv",
           "vcds-step8z-home-014-001-003.csv"),
    "55": ("vcds-step8ad-drive-b-014-020-033.csv",
           "vcds-step8ad-home-014-020-033.csv",
           "vcds-step8ad-home-stop-014-001-003.csv"),
    "56": ("vcds-step8e-drive-2-014-033-036.csv",
           "vcds-step8e-home-014-033-036.csv"),
}
VCDS_DIR = os.path.join(os.path.dirname(os.path.abspath(__file__)),
                        "..", "test", "fixtures", "vcds")
#: A log is "driving" -- aligned on engine speed -- with this many samples
#: above this speed.
DRIVE_RPM = 1500.0
DRIVE_SAMPLES = 30


# --- the capture --------------------------------------------------------------

class Series:
    """A step function of time, read by bisection; means over windows."""

    def __init__(self, pairs):
        self.t = [t for t, _ in pairs]
        self.v = [v for _, v in pairs]
        self.acc = [0.0]
        for v in self.v:
            self.acc.append(self.acc[-1] + v)

    def at(self, t):
        i = bisect.bisect_right(self.t, t) - 1
        return self.v[i] if i >= 0 else None

    def mean(self, a, b):
        lo = bisect.bisect_left(self.t, a)
        hi = bisect.bisect_right(self.t, b)
        return (self.acc[hi] - self.acc[lo]) / (hi - lo) if hi > lo else None

    def total(self, a, b):
        lo = bisect.bisect_left(self.t, a)
        hi = bisect.bisect_right(self.t, b)
        return self.acc[hi] - self.acc[lo]


class Capture:
    """One capture's channels, its named warm runs, and their moments."""

    def __init__(self, path, frames=None):
        if frames is None:
            frames = canlog.parse_file(path)
        self.path = path
        self.name = os.path.basename(path).split("_")[0]
        self.data = cylscan.read(path, frames)
        t0 = frames[0].ts_ms
        b1, b4, b7, inj, fuel = [], [], [], [], []
        last = None
        for f in frames:
            t = (f.ts_ms - t0) / 1000.0
            d = f.data
            if f.can_id == 0x280 and len(d) >= 8:
                b1.append((t, d[1]))
                b4.append((t, d[4]))
                b7.append((t, d[7]))
            elif f.can_id == 0x288 and len(d) >= 7:
                inj.append((t, d[6]))
            elif f.can_id == 0x480 and len(d) >= 4:
                c = (d[2] | d[3] << 8) & 0x7FFF
                if last is not None:
                    fuel.append((t, (c - last) % 32768))
                last = c
        self.ch = {"b1": Series(b1), "b4": Series(b4), "b7": Series(b7),
                   "inj": Series(inj)}
        self.fuel = Series(fuel)
        self.rpm = Series([(x[0], x[1]) for x in self.data["e"]])
        self.oil = Series(self.data["oil"])
        self.ac_on = _intervals(self.data["ac"])
        #: every standing idle run, named or not (`changecheck.py` reads
        #: VCDS and the governor on an unnamed stop too)
        self.all_runs = cylscan.idle_runs(self.data)
        self.runs = [r for r in self.all_runs if r.named]
        #: the runs a VCDS log is set on the bus by. An offset needs no
        #: names: through `75` it is the named runs, as every published
        #: figure was read; after it (`cylscan.RULE_UNTIL`) only a cut or
        #: a log of 202 names a run, and a capture with neither would
        #: lose its logs whole, so there it is every run.
        self.align_runs = (self.all_runs
                           if cylscan.rule_void(os.path.basename(path))
                           else self.runs)
        self._moments = None
        self._grid = None

    def ac_between(self, a, b):
        return any(x < b and a < y for x, y in self.ac_on)

    def moments(self):
        """[(t, cylinder, residual, run, stroke index)] for every stroke whose
        window is warm, A/C-off, cut-free standing idle inside its run."""
        if self._moments is not None:
            return self._moments
        out = []
        for run in self.runs:
            cut_acc = [0]
            for c in run.cut:
                cut_acc.append(cut_acc[-1] + c)
            t_first, t_last = run.T[0], run.T[-1]
            for i in range(1, len(run)):
                e = run.E[i]
                if e is None:
                    continue
                t = run.T[i]
                if t - PRE_S < t_first or t + POST_S > t_last:
                    continue
                i0, i1 = run.span(t - PRE_S, t + POST_S)
                if cut_acc[i1] - cut_acc[i0]:
                    continue
                oil = self.oil.at(t)
                if oil is None or oil < cylscan.WARM_OIL_C:
                    continue
                if self.ac_between(t - PRE_S, t + POST_S):
                    continue
                out.append((t, run.cyl(i), e, run, i))
        self._moments = out
        return out

    def weak(self):
        """The moments that are weak strokes, each with whether it is
        isolated: (t, cylinder, residual, run, index, isolated)."""
        m = self.moments()
        weak_t = sorted(t for t, _, e, _, _ in m if e <= -cylscan.WEAK_RPM)
        out = []
        for x in m:
            if x[2] > -cylscan.WEAK_RPM:
                continue
            j = bisect.bisect_left(weak_t, x[0] - ISOLATE_S)
            out.append(x + (weak_t[j] >= x[0],))
        return out

    def controls(self):
        return self.moments()[::CONTROL_EVERY]

    def speed(self, t):
        """Engine speed averaged over one cycle centred on t, off a grid of
        `GRID_S` built on first use."""
        if self._grid is None:
            t0, t1 = self.rpm.t[0], self.rpm.t[-1]
            n = int((t1 - t0) / GRID_S) + 1
            self._grid = (t0, [self.rpm.mean(t0 + k * GRID_S - CYCLE_S / 2,
                                             t0 + k * GRID_S + CYCLE_S / 2)
                               for k in range(n)])
        t0, g = self._grid
        k = int(round((t - t0) / GRID_S))
        return g[k] if 0 <= k < len(g) else None

    def fuel_rate(self, a, b):
        return self.fuel.total(a, b) / (b - a)


def _intervals(pairs):
    """[(on, off)] of a boolean step series."""
    out, start = [], None
    for t, on in pairs:
        if on and start is None:
            start = t
        elif not on and start is not None:
            out.append((start, t))
            start = None
    if start is not None:
        out.append((start, float("inf")))
    return out


# --- the bus around a moment ------------------------------------------------------

BUS = ("speed rpm", "injection %", "fuel rate %", "b1", "b4", "b7",
       "own cylinder rpm", "other three rpm")


def bus_rows(cap, m):
    """{channel: [value at each of OFFSETS, less its BASE mean]} for one
    moment m = (t, cylinder, residual, run, index); None if a channel has no
    baseline."""
    t, cyl, _, run, _ = m
    a, b = t + BASE[0], t + BASE[1]
    out = {}
    base = cap.rpm.mean(a, b)
    out["speed rpm"] = [cap.speed(t + o) - base for o in OFFSETS]
    s = cap.ch["inj"]
    base = s.mean(a, b)
    if not base:
        return None
    out["injection %"] = [100.0 * (s.at(t + o) / base - 1.0) for o in OFFSETS]
    base = cap.fuel_rate(a, b)
    if not base:
        return None
    out["fuel rate %"] = [100.0 * (cap.fuel_rate(t + o - FUEL_WIN_S,
                                                 t + o + FUEL_WIN_S)
                                   / base - 1.0) for o in OFFSETS]
    for key in ("b1", "b4", "b7"):
        s = cap.ch[key]
        base = s.mean(a, b)
        out[key] = [s.at(t + o) - base for o in OFFSETS]
    own_b, oth_b = _resid(run, cyl, a, b)
    if own_b is None or oth_b is None:
        return None
    own, oth = [], []
    for o in OFFSETS:
        x, y = _resid(run, cyl, t + o - STROKE_WIN_S, t + o + STROKE_WIN_S)
        own.append(None if x is None else x - own_b)
        oth.append(None if y is None else y - oth_b)
    out["own cylinder rpm"] = own
    out["other three rpm"] = oth
    return out


def _resid(run, cyl, a, b):
    """Mean residual of cylinder `cyl`'s strokes and of the other three's in
    [a, b]."""
    i0, i1 = run.span(a, b)
    s_own = s_oth = 0.0
    n_own = n_oth = 0
    for i in range(i0, i1):
        e = run.E[i]
        if e is None:
            continue
        if run.cyl(i) == cyl:
            s_own += e
            n_own += 1
        else:
            s_oth += e
            n_oth += 1
    return (s_own / n_own if n_own else None, s_oth / n_oth if n_oth else None)


class Acc:
    """Means and standard errors of profiles, offset by offset."""

    def __init__(self, n):
        self.s = [0.0] * n
        self.q = [0.0] * n
        self.c = [0] * n
        self.events = 0

    def add(self, vals):
        self.events += 1
        for k, v in enumerate(vals):
            if v is not None:
                self.s[k] += v
                self.q[k] += v * v
                self.c[k] += 1

    def mean(self, k):
        return self.s[k] / self.c[k] if self.c[k] else None

    def se(self, k):
        n = self.c[k]
        if n < 2:
            return None
        m = self.s[k] / n
        var = max(self.q[k] / n - m * m, 0.0)
        return (var / (n - 1)) ** 0.5


GROUPS = ("3", "3 deep", "3 isolated", "1, 4, 2", "control")


def _groups_of(m):
    """The groups a weak moment (with its isolated flag) belongs to."""
    cyl, e, isolated = m[1], m[2], m[5]
    if cyl != 3:
        return ["1, 4, 2"]
    g = ["3"]
    if e <= -DEEP_RPM:
        g.append("3 deep")
    if isolated:
        g.append("3 isolated")
    return g


def bus_profiles(caps):
    """{group: {channel: Acc over OFFSETS}}."""
    acc = {g: {c: Acc(len(OFFSETS)) for c in BUS} for g in GROUPS}
    for cap in caps:
        items = [(m[:5], _groups_of(m)) for m in cap.weak()]
        items += [(m, ["control"]) for m in cap.controls()]
        for m, gs in items:
            rows = bus_rows(cap, m)
            if rows is None:
                continue
            for g in gs:
                for c in BUS:
                    acc[g][c].add(rows[c])
    return acc


def stroke_profiles(caps):
    """{group: Acc over k = -STROKE_K..STROKE_K}, each stroke's residual."""
    acc = {g: Acc(2 * STROKE_K + 1) for g in GROUPS}
    for cap in caps:
        items = [(m[:5], _groups_of(m)) for m in cap.weak()]
        items += [(m, ["control"]) for m in cap.controls()]
        for (_, _, _, run, i), gs in items:
            vals = [run.E[i + k] if 0 <= i + k < len(run) else None
                    for k in range(-STROKE_K, STROKE_K + 1)]
            for g in gs:
                acc[g].add(vals)
    return acc


def coupling(caps):
    """({cylinder: [corr(E[i], E[i-k]) for k in 1..COUPLE_K]},
    {"3" or "1, 4, 2": [(quintile's upper edge, weak %, strokes)]},
    [(capture, 3's weak % after the weakest two fifths, after the strongest
    fifth, weak strokes)]) -- the second and third by the quintile of the
    same cylinder's residual one cycle before (k = 4), the edges pooled."""
    sums = {c: [[0.0] * 5 + [0] for _ in range(COUPLE_K)] for c in (1, 3, 4, 2)}
    prev = {"3": [], "1, 4, 2": []}
    by_cap = {}
    for cap in caps:
        for _, cyl, e, run, i in cap.moments():
            a4 = run.E[i - 4] if i >= 4 else None
            if a4 is not None:
                prev["3" if cyl == 3 else "1, 4, 2"].append((a4, e))
                if cyl == 3:
                    by_cap.setdefault(cap.name, []).append((a4, e))
            if abs(e) >= COUPLE_CLIP_RPM:
                continue
            for k in range(1, COUPLE_K + 1):
                a = run.E[i - k] if i >= k else None
                if a is None or abs(a) >= COUPLE_CLIP_RPM:
                    continue
                s = sums[cyl][k - 1]
                s[0] += e
                s[1] += a
                s[2] += e * e
                s[3] += a * a
                s[4] += e * a
                s[5] += 1
    corr = {}
    for c, rows in sums.items():
        out = []
        for s0, s1, s2, s3, s4, n in rows:
            if n < 2:
                out.append(None)
                continue
            mx, my = s0 / n, s1 / n
            den = ((s2 / n - mx * mx) * (s3 / n - my * my)) ** 0.5
            out.append((s4 / n - mx * my) / den if den > 0 else None)
        corr[c] = out
    rates = {}
    for g, pairs in prev.items():
        if len(pairs) < 50:
            rates[g] = []
            continue
        pairs.sort()
        out = []
        for q in range(5):
            part = pairs[len(pairs) * q // 5:len(pairs) * (q + 1) // 5]
            w = sum(1 for _, e in part if e <= -cylscan.WEAK_RPM)
            out.append((part[-1][0], 100.0 * w / len(part), len(part)))
        rates[g] = out
    per = []
    q3 = rates["3"]
    if q3:
        lo_edge, hi_edge = q3[1][0], q3[3][0]
        for name, pairs in by_cap.items():
            lo = [e for a, e in pairs if a <= lo_edge]
            hi = [e for a, e in pairs if a > hi_edge]
            w_lo = sum(1 for e in lo if e <= -cylscan.WEAK_RPM)
            w_hi = sum(1 for e in hi if e <= -cylscan.WEAK_RPM)
            if w_lo + w_hi >= COUPLE_MIN_WEAK and lo and hi:
                per.append((name, 100.0 * w_lo / len(lo), 100.0 * w_hi / len(hi),
                            w_lo + w_hi))
    return corr, rates, per


# --- VCDS ----------------------------------------------------------------------

def header_clock(path):
    """The log's start on the laptop's clock, seconds since midnight."""
    with open(path, encoding="cp1250", newline="") as fh:
        first = fh.readline()
    for p in first.split(","):
        bits = p.split(":")
        if len(bits) >= 3 and all(b.strip().isdigit() for b in bits[:3]):
            h, mi, s = (int(b) for b in bits[:3])
            if h < 24 and mi < 60 and s < 60:
                return h * 3600 + mi * 60 + s
    raise SystemExit(f"{path}: no clock in its header")


def _rpm_samples(vc):
    out = []
    for g in RPM_GROUPS:
        for t, f in vc.get(g, ()):
            try:
                out.append((t, float(f[0])))
            except (ValueError, IndexError):
                continue
    return sorted(out)


def _is_driving(rpm):
    return sum(r > DRIVE_RPM for _, r in rpm) >= DRIVE_SAMPLES


def _corr(xs, ys):
    n = len(xs)
    mx, my = sum(xs) / n, sum(ys) / n
    sxy = sum((x - mx) * (y - my) for x, y in zip(xs, ys))
    sxx = sum((x - mx) ** 2 for x in xs)
    syy = sum((y - my) ** 2 for y in ys)
    return sxy / (sxx * syy) ** 0.5 if sxx > 0 and syy > 0 else None


def trim(cap, rpm, first, span=TRIM_S, step=TRIM_STEP_S):
    """(offset, r): the offset within `span` of `first` at which VCDS's idle
    engine speed correlates best with the bus's cycle-averaged speed;
    (None, -2.0) with fewer than 30 idle samples inside a run the logs
    are set by (`Capture.align_runs`)."""
    spans = [(run.T[0] + span, run.T[-1] - span) for run in cap.align_runs]
    idle = [(t, r) for t, r in rpm if 600.0 <= r <= 1000.0
            and any(a <= t + first <= b for a, b in spans)]
    best = (None, -2.0)
    m = int(round(span / step))
    for k in range(-m, m + 1):
        off = first + k * step
        xs, ys = [], []
        for t, r in idle:
            c = cap.speed(t + off)
            if c is not None:
                xs.append(c)
                ys.append(r)
        if len(xs) < 30:
            continue
        r_ = _corr(xs, ys)
        if r_ is not None and r_ > best[1]:
            best = (off, r_)
    return best


def coarse_align(cap, rpm, step=1.0, grid=0.25, max_err=40.0):
    """Seconds to add to VCDS time for capture time, by engine speed over the
    whole log: `step`-second offsets against the cycle-averaged speed on a
    `grid`, then 0.05 s within two steps of the best -- cutscan.align()'s
    reading, faster; None if nothing fits within `max_err` rpm."""
    cap.speed(cap.rpm.t[0])
    t0, fine = cap._grid
    g = fine[::int(round(grid / GRID_S))]
    sample = rpm[::3]

    def err(off, pts, arr, dt):
        tot, n = 0.0, 0
        for t, r in pts:
            k = int((t + off - t0) / dt + 0.5)
            if 0 <= k < len(arr) and arr[k] is not None:
                tot += abs(arr[k] - r)
                n += 1
        return (tot / n, n) if n else (float("inf"), 0)

    best = None
    off = -rpm[-1][0]
    while off <= cap.rpm.t[-1]:
        e, n = err(off, sample, g, grid)
        if n >= max(10, len(sample) // 3) and (best is None or e < best[0]):
            best = (e, off)
        off += step
    if best is None:
        return None
    centre, best = best[1], None
    for k in range(int(-2 * step / 0.05), int(2 * step / 0.05) + 1):
        off = centre + k * 0.05
        e, n = err(off, rpm, fine, GRID_S)
        if n and (best is None or e < best[0]):
            best = (e, off)
    if best is None or best[0] > max_err:
        return None
    return best[1]


def offsets(cap, logs):
    """([(log, how, first offset, trimmed offset, r)], {log: read log}) for a
    capture's logs: driving logs on engine speed, then standing ones by
    their header against the capture's start from the driving log nearest
    in time; every offset then trimmed on the idle."""
    vcs = {p: cutscan.read_vcds(p) for p in logs}
    starts, first = [], {}
    for p in logs:
        rpm = _rpm_samples(vcs[p])
        if rpm and _is_driving(rpm):
            off = coarse_align(cap, rpm)
            if off is not None:
                first[p] = ("engine speed", off)
                starts.append((header_clock(p), header_clock(p) - off))
    for p in logs:
        if p not in first and starts:
            h = header_clock(p)
            _, start = min(starts, key=lambda s: abs(s[0] - h))
            first[p] = ("header", h - start)
    out = []
    for p in logs:
        if p not in first:
            out.append((p, "none", None, None, None))
            continue
        how, off = first[p]
        t_off, r = trim(cap, _rpm_samples(vcs[p]), off)
        out.append((p, how, off, t_off, r))
    return out, vcs


def vcds_samples(vc, off):
    """{field name: [(capture time, value)]} for one log at offset off."""
    out = {}
    for g, fields in FIELDS.items():
        for t, f in vc.get(g, ()):
            for k, name in fields:
                try:
                    v = float(f[k].replace(",", "."))
                except (ValueError, IndexError):
                    continue
                out.setdefault(name, []).append((t + off, v))
    for v in out.values():
        v.sort()
    return out


VCDS_BINS = tuple(round(-6.0 + VCDS_BIN_S * (k + 0.5), 2)
                  for k in range(int(round(10.0 / VCDS_BIN_S))))


def vcds_profiles(caps, vcds_dir=VCDS_DIR):
    """({field: {group: Acc over VCDS_BINS}}, [the logs and their offsets])."""
    acc, used = {}, []
    for cap in caps:
        logs = [os.path.join(vcds_dir, n) for n in SESSIONS.get(cap.name, ())]
        if not logs:
            continue
        offs, vcs = offsets(cap, logs)
        items = [(m[0], _groups_of(m)) for m in cap.weak()]
        items += [(m[0], ["control"]) for m in cap.controls()]
        for p, how, first, off, r in offs:
            used.append((cap.name, os.path.basename(p), how, first, off, r))
            if off is None or r is None or r < TRIM_MIN_R:
                continue
            for name, pts in vcds_samples(vcs[p], off).items():
                ts = [t for t, _ in pts]
                if not ts or ts[-1] < cap.rpm.t[0] or ts[0] > cap.rpm.t[-1]:
                    continue
                fa = acc.setdefault(name, {g: Acc(len(VCDS_BINS)) for g in GROUPS})
                for t, gs in items:
                    lo = bisect.bisect_left(ts, t + BASE[0])
                    hi = bisect.bisect_right(ts, t + BASE[1])
                    if hi - lo < 2:
                        continue
                    base = sum(v for _, v in pts[lo:hi]) / (hi - lo)
                    sums = [0.0] * len(VCDS_BINS)
                    cnt = [0] * len(VCDS_BINS)
                    a = bisect.bisect_left(ts, OFFSETS[0] + t)
                    b = bisect.bisect_left(ts, OFFSETS[-1] + t)
                    for j in range(a, b):
                        k = int((ts[j] - t - OFFSETS[0]) / VCDS_BIN_S)
                        if 0 <= k < len(VCDS_BINS):
                            sums[k] += pts[j][1] - base
                            cnt[k] += 1
                    if not any(cnt):
                        continue
                    vals = [s / c if c else None for s, c in zip(sums, cnt)]
                    for g in gs:
                        fa[g].add(vals)
    return acc, used


def spark(caps, vcds_dir=VCDS_DIR, logs=None):
    """([(lag, r, degrees per rpm)], samples): group 003's advance against
    engine speed `lag` seconds before it, at a warm, A/C-off standing idle.
    `logs` narrows SESSIONS' logs to these names (a test)."""
    sums = {lag: [0, 0.0, 0.0, 0.0, 0.0, 0.0] for lag in SPARK_LAGS}
    n = 0
    for cap in caps:
        names = [x for x in SESSIONS.get(cap.name, ())
                 if logs is None or x in logs]
        if not names:
            continue
        offs, vcs = offsets(cap, [os.path.join(vcds_dir, x) for x in names])
        n += spark_sums(cap, offs, vcs, sums)
    return spark_rows(sums), n


def spark_sums(cap, offs, vcs, sums):
    """Add one capture's 003 samples to `sums` ({lag: [n, sx, sy, sxx, syy,
    sxy]}); the samples added. `offs`, `vcs`: offsets()'s answer."""
    n = 0
    inner = [(run.T[0] + SPARK_LOCAL_S, run.T[-1] - SPARK_LOCAL_S)
             for run in cap.align_runs]
    for p, _, _, off, r in offs:
        if off is None or r is None or r < TRIM_MIN_R:
            continue
        pts = []
        for t, f in vcs[p].get("003", ()):
            try:
                v = float(f[3].replace(",", "."))
            except (ValueError, IndexError):
                continue
            tc = t + off
            if (any(a <= tc <= b for a, b in inner)
                    and (cap.oil.at(tc) or 0.0) >= cylscan.WARM_OIL_C
                    and not cap.ac_between(tc - SPARK_LOCAL_S,
                                           tc + SPARK_LOCAL_S)):
                pts.append((tc, v))
        ts = [t for t, _ in pts]
        for t, v in pts:
            lo = bisect.bisect_left(ts, t - SPARK_LOCAL_S)
            hi = bisect.bisect_right(ts, t + SPARK_LOCAL_S)
            base = cap.rpm.mean(t - SPARK_LOCAL_S, t + SPARK_LOCAL_S)
            if hi - lo < 5 or base is None:
                continue
            dv = v - sum(x for _, x in pts[lo:hi]) / (hi - lo)
            n += 1
            for lag in SPARK_LAGS:
                sp = cap.speed(t - lag)
                if sp is None:
                    continue
                ds = sp - base
                a = sums[lag]
                a[0] += 1
                a[1] += dv
                a[2] += ds
                a[3] += dv * dv
                a[4] += ds * ds
                a[5] += dv * ds
    return n


def spark_rows(sums):
    """[(lag, r, degrees per rpm)] from spark_sums()'s sums."""
    out = []
    for lag in SPARK_LAGS:
        c, sx, sy, sxx, syy, sxy = sums[lag]
        if c < 30:
            continue
        cov = sxy / c - (sx / c) * (sy / c)
        vx = sxx / c - (sx / c) ** 2
        vy = syy / c - (sy / c) ** 2
        if vx > 0 and vy > 0:
            out.append((lag, cov / (vx * vy) ** 0.5, cov / vy))
    return out


# --- per capture -----------------------------------------------------------------

def detrended(pts, span=PHASE_DETREND_S):
    """[(t, v - the mean of the samples within span either side)]."""
    ts = [t for t, _ in pts]
    out = []
    for t, v in pts:
        a, b = bisect.bisect_left(ts, t - span), bisect.bisect_right(ts, t + span)
        out.append((t, v - sum(x for _, x in pts[a:b]) / (b - a)))
    return out


def phase_bins(strokes, pts, lag=0.0, tol=PHASE_TOL_S, band=PHASE_BAND_PCT):
    """{phase: [(cylinder, residual)]}: each stroke (t, cylinder, residual)
    put to the phase of the nearest of `pts` (t, detrended controller %)
    within tol of t + lag."""
    ts = [t for t, _ in pts]
    out = {k: [] for k in PHASES}
    for t, cyl, e in strokes:
        x = t + lag
        i = bisect.bisect_left(ts, x)
        near = [j for j in (i - 1, i) if 0 <= j < len(ts) and abs(ts[j] - x) <= tol]
        if not near:
            continue
        v = pts[min(near, key=lambda j: abs(ts[j] - x))][1]
        out["lean" if v <= -band else "rich" if v >= band else "middle"].append((cyl, e))
    return out


def phase_figures(bins, depth=cylscan.WEAK_RPM):
    """{phase: (strokes, 3's weak per 1000, the others' weak per 1000, the
    others' residuals' spread rpm)} or None where a phase is too thin."""
    out = {}
    for k, xs in bins.items():
        three = [e for c, e in xs if c == 3]
        rest = [e for c, e in xs if c != 3]
        if len(three) < 50 or len(rest) < 150:
            out[k] = None
            continue
        out[k] = (len(xs), 1000.0 * sum(e <= -depth for e in three) / len(three),
                  1000.0 * sum(e <= -depth for e in rest) / len(rest),
                  statistics.pstdev(rest))
    return out


def phase_series(caps, vcds_dir=VCDS_DIR):
    """[(strokes, detrended controller samples)], one per log of SESSIONS
    that carries the controller and aligns."""
    out = []
    for cap in caps:
        names = SESSIONS.get(cap.name, ())
        if not names:
            continue
        mom = [(t, c, e) for t, c, e, _, _ in cap.moments()]
        if not mom:
            continue
        offs, vcs = offsets(cap, [os.path.join(vcds_dir, n) for n in names])
        for p, how, first, off, r in offs:
            if off is None or r is None or r < TRIM_MIN_R:
                continue
            pts = vcds_samples(vcs[p], off).get("lambda controller %")
            if pts and len(pts) > 10:
                out.append((mom, detrended(pts)))
    return out


def phase(series, lag=0.0):
    """phase_figures over every log of `series` pooled, at one shift."""
    pooled = {k: [] for k in PHASES}
    for mom, pts in series:
        for k, xs in phase_bins(mom, pts, lag).items():
            pooled[k].extend(xs)
    return phase_figures(pooled)


def split(caps, channel):
    """[(capture, weak strokes on 3, [3 less controls in each SPLIT_WINDOW])]."""
    out = []
    for cap in caps:
        a3, ac = Acc(len(OFFSETS)), Acc(len(OFFSETS))
        for m in cap.weak():
            if m[1] == 3:
                rows = bus_rows(cap, m[:5])
                if rows is not None:
                    a3.add(rows[channel])
        for m in cap.controls():
            rows = bus_rows(cap, m)
            if rows is not None:
                ac.add(rows[channel])
        if a3.events < 5:
            continue
        diffs = []
        for lo, hi in SPLIT_WINDOWS:
            ks = [k for k, o in enumerate(OFFSETS) if lo <= o <= hi]
            m3 = [a3.mean(k) for k in ks if a3.mean(k) is not None]
            mc = [ac.mean(k) for k in ks if ac.mean(k) is not None]
            diffs.append(statistics.mean(m3) - statistics.mean(mc)
                         if m3 and mc else None)
        out.append((cap.name, a3.events, diffs))
    return out


# --- printing ---------------------------------------------------------------------

def _cell(a, ctl, k):
    """A group's mean less the controls', with its standard error."""
    m, se, c = a.mean(k), a.se(k), ctl.mean(k)
    if None in (m, se, c):
        return " " * 15
    return f"{m - c:+7.2f} ±{se:5.2f}"


def _table(head, rows, acc, ctl, out):
    print(f"  {head:>8} " + "".join(f"{g:>16}" for g in GROUPS[:-1])
          + f"{'control':>11}", file=out)
    for label, k in rows:
        line = f"  {label:>8} "
        for g in GROUPS[:-1]:
            line += f" {_cell(acc[g], ctl, k)}"
        c = ctl.mean(k)
        line += f"   {c:+7.2f}" if c is not None else ""
        print(line, file=out)


def print_bus(acc, out=sys.stdout):
    n = {g: acc[g]["speed rpm"].events for g in GROUPS}
    print("weak strokes: " + ", ".join(f"{g} {n[g]}" for g in GROUPS[:-1])
          + f"; controls {n['control']}", file=out)
    print(f"each channel less its mean {-BASE[1]:g}-{-BASE[0]:g} s before; "
          "a group's mean less the controls' ±se, and the controls' own",
          file=out)
    for c in BUS:
        print(f"\n{c}", file=out)
        _table("offset s", [(f"{o:+.1f}", OFFSETS.index(o)) for o in SHOWN],
               {g: acc[g][c] for g in GROUPS}, acc["control"][c], out)


def print_strokes(acc, out=sys.stdout):
    print("each stroke's residual, rpm against its own cylinder's median, "
          "k strokes from the weak one (not less the controls)", file=out)
    print("       k " + "".join(f"{g:>16}" for g in GROUPS), file=out)
    for j, k in enumerate(range(-STROKE_K, STROKE_K + 1)):
        line = f"  {k:+6d} "
        for g in GROUPS:
            a = acc[g]
            m, se = a.mean(j), a.se(j)
            line += f" {m:+7.2f} ±{se:5.2f}" if None not in (m, se) else " " * 16
        print(line, file=out)


def print_coupling(corr, rates, per, out=sys.stdout):
    print("corr(E[i], E[i-k]): each stroke's residual against the one k "
          "strokes before, by the cylinder of stroke i", file=out)
    print("      k" + "".join(f"{'cyl ' + str(c):>9}" for c in (1, 3, 4, 2)),
          file=out)
    for k in range(1, COUPLE_K + 1):
        print(f"  {k:5d}" + "".join(
            f"{corr[c][k - 1]:+9.3f}" if corr[c][k - 1] is not None else " " * 9
            for c in (1, 3, 4, 2)), file=out)
    print("\nweak strokes by the quintile of the same cylinder's residual one "
          "cycle before (k = 4)", file=out)
    for g, rows in rates.items():
        print(f"  {g:8}" + "".join(f"   to {edge:+6.1f}: {pc:5.2f} % of {n:6d}"
                                    for edge, pc, n in rows), file=out)
    print("\nby capture, 3's weak strokes after its own stroke one cycle before "
          "was in the weakest two fifths and in the strongest fifth", file=out)
    for name, lo, hi, n in sorted(per):
        print(f"  {name:7} {lo:5.2f} %  {hi:5.2f} %  ({n} weak)", file=out)
    more = sum(1 for _, lo, hi, _ in per if hi > lo)
    print(f"  more after the strongest in {more} of {len(per)}", file=out)


def print_vcds(acc, used, out=sys.stdout):
    print("logs (capture, log, how set, first offset, trimmed, r):", file=out)
    for name, log, how, first, off, r in used:
        flag = "" if (r is not None and r >= TRIM_MIN_R) else "  NOT USED"
        f1 = f"{first:9.2f}" if first is not None else "        -"
        f2 = f"{off:9.2f}" if off is not None else "        -"
        rr = f"{r:5.2f}" if r is not None else "    -"
        print(f"  {name} {log:44} {how:12} {f1} {f2} r {rr}{flag}", file=out)
    for field in sorted(acc):
        a = acc[field]
        print(f"\n{field}: samples less their mean {-BASE[1]:g}-{-BASE[0]:g} s "
              "before, a group's less the controls'; weak strokes "
              + ", ".join(f"{g} {a[g].events}" for g in GROUPS), file=out)
        _table("lag s", [(f"{o:+.2f}", k) for k, o in enumerate(VCDS_BINS)],
               a, a["control"], out)


# --- the figure -------------------------------------------------------------------

#: --svg: the two series' colours, light and dark (cylinder 3 as in
#: cylinders-share.svg; both checked for colour-blind separation and contrast).
SVG_C3 = ("#c0503a", "#e0674f")
SVG_OTHERS = ("#257de0", "#338ced")
#: --svg: the panels, (source, channel or field, y range, ticks).
SVG_PANELS = (
    ("bus", "speed rpm", (-10.0, 5.0), (-10, -5, 0, 5)),
    ("bus", "injection %", (-0.8, 0.6), (-0.5, 0, 0.5)),
    ("bus", "b1", (-0.6, 1.2), (-0.5, 0, 0.5, 1.0)),
    ("vcds", "advance deg BTDC", (-1.0, 1.5), (-1, 0, 1)),
    ("vcds", "lambda controller %", (-0.8, 0.6), (-0.5, 0, 0.5)),
    ("vcds", "air g/s", (-0.04, 0.02), (-0.04, -0.02, 0, 0.02)),
    ("strokes", None, (-6.0, 9.0), (-5, 0, 5)),
)
SVG_TEXT = {
    "en": {
        "title": "Around a weak stroke: what the bus and VCDS show",
        "sub1": "Mean of {n3} weak strokes on cylinder 3 and {no} on 1, 4 and 2, "
                "warm standing idle, {caps}; each less random moments",
        "sub2": "(0 = no different from any moment). Band: ±2 standard errors on "
                "cylinder 3. Seconds from the weak stroke.",
        "c3": "cylinder 3", "others": "cylinders 1, 4, 2",
        "bus": "On the bus, every stroke",
        "vcds": "In VCDS, 1–3 samples a second, in 0.3 s bins",
        "strokes": "Stroke by stroke",
        "speed rpm": "Engine speed, rpm (0x280, one cycle's mean)",
        "injection %": "Injection time, % (0x288 b6)",
        "b1": "Torque the ECU sets, counts (0x280 b1)",
        "advance deg BTDC": "Ignition advance, ° (003)",
        "lambda controller %": "Lambda controller, points (001, 033)",
        "air g/s": "Air mass, g/s (003)",
        "stroke panel": "Each stroke against its cylinder's median, rpm; k strokes "
                        "from the weak one (k = −4: the same cylinder a cycle before)",
        "before": "6 s to ½ s before: nothing moves",
        "cycle": "last cycle: a little fast, torque taken",
        "catch": "the catch: +1° of advance",
        "weak": "k = 0, the weak stroke itself: {v:+.1f}, below the scale",
        "s": "s", "k": "k",
    },
    "cs": {
        "title": "Kolem slabého taktu: co ukazuje sběrnice a VCDS",
        "sub1": "Průměr {n3} slabých taktů na válci 3 a {no} na 1, 4 a 2, "
                "teplý stojící volnoběh, {caps}; vždy minus náhodné okamžiky",
        "sub2": "(0 = nic jiného než kdykoli jindy). Pás: ±2 směrodatné chyby "
                "u válce 3. Sekundy od slabého taktu.",
        "c3": "válec 3", "others": "válce 1, 4, 2",
        "bus": "Na sběrnici, každý takt",
        "vcds": "Ve VCDS, 1–3 vzorky za sekundu, po 0,3 s",
        "strokes": "Takt po taktu",
        "speed rpm": "Otáčky, ot/min (0x280, průměr přes cyklus)",
        "injection %": "Doba vstřiku, % (0x288 b6)",
        "b1": "Moment nastavený ECU, dílky (0x280 b1)",
        "advance deg BTDC": "Předstih, ° (003)",
        "lambda controller %": "Lambda regulace, body (001, 033)",
        "air g/s": "Hmotnost vzduchu, g/s (003)",
        "stroke panel": "Každý takt proti mediánu svého válce, ot/min; k taktů "
                        "od slabého (k = −4: týž válec o cyklus dřív)",
        "before": "6 s až ½ s předem: nic se nehýbe",
        "cycle": "poslední cyklus: trochu rychleji, ECU ubírá",
        "catch": "zachycení: +1° předstihu",
        "weak": "k = 0, sám slabý takt: {v:+.1f}, pod stupnicí",
        "s": "s", "k": "k",
    },
}


def _num(v, lang):
    s = f"{v:g}".replace("-", "−")
    if not s.startswith("−") and v > 0:
        s = "+" + s
    return s.replace(".", ",") if lang == "cs" else s


def _less(a, ctl, k):
    """(a group's mean less the controls', its standard error) at k."""
    m, c, se, sec = a.mean(k), ctl.mean(k), a.se(k), ctl.se(k)
    if None in (m, c, se, sec):
        return None, None
    return m - c, (se * se + sec * sec) ** 0.5


def render_svg(bus, strokes, vcds, captures, lang="en"):
    """The figure: three bus panels and three VCDS panels in seconds from
    the weak stroke, and the strokes one by one; each group less the
    controls. Light, with a dark variant for a dark page; no script."""
    tx = SVG_TEXT[lang]
    w, left, right = 780, 64, 24
    pw = w - left - right
    ph, gap = 78, 40
    n3 = bus["3"]["speed rpm"].events
    no = bus["1, 4, 2"]["speed rpm"].events
    caps = f"{captures[0]}–{captures[-1]}" if captures else ""
    tops, y, prev = [], 104, None
    for src, _, _, _ in SVG_PANELS:
        y += 48 if src != prev else 0        # a section's header
        tops.append(y + 22)                  # the panel's title above it
        y += 22 + ph + gap
        prev = src
    h = y

    def xs(o):
        return left + (o + 6.0) / 10.0 * pw

    def xk(k):
        return left + (k + STROKE_K) / (2.0 * STROKE_K) * pw

    style = (
        "<style>"
        ".bg{fill:#fcfcfb}.t1{fill:#111}.t2{fill:#555}.grid{stroke:#e7e7e7}"
        ".zero{stroke:#a8a8a8}.band{fill:#8a8a8a;fill-opacity:.07}"
        f".c3{{stroke:{SVG_C3[0]}}}.c3f{{fill:{SVG_C3[0]}}}"
        f".ot{{stroke:{SVG_OTHERS[0]}}}.otf{{fill:{SVG_OTHERS[0]}}}.ring{{stroke:#fcfcfb}}"
        "@media (prefers-color-scheme: dark){"
        ".bg{fill:#191919}.t1{fill:#efefef}.t2{fill:#9c9c9c}.grid{stroke:#303030}"
        ".zero{stroke:#5a5a5a}.band{fill:#bbbbbb;fill-opacity:.08}"
        f".c3{{stroke:{SVG_C3[1]}}}.c3f{{fill:{SVG_C3[1]}}}"
        f".ot{{stroke:{SVG_OTHERS[1]}}}.otf{{fill:{SVG_OTHERS[1]}}}.ring{{stroke:#191919}}}}"
        "</style>")
    out = [f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {w} {h}" '
           f'width="100%" style="max-width:{w}px" '
           'font-family="system-ui,-apple-system,Segoe UI,Helvetica,Arial,sans-serif" '
           f'role="img" aria-label="{tx["title"]}">', style,
           f'<rect class="bg" width="{w}" height="{h}"/>',
           f'<text class="t1" x="20" y="30" font-size="17" font-weight="600">'
           f'{tx["title"]}</text>']
    sep = "\u202f" if lang == "cs" else ","
    sub1 = tx["sub1"].format(n3=f"{n3:,}".replace(",", sep),
                             no=f"{no:,}".replace(",", sep), caps=caps)
    out.append(f'<text class="t2" x="20" y="50" font-size="12">{sub1}</text>')
    out.append(f'<text class="t2" x="20" y="66" font-size="12">{tx["sub2"]}</text>')
    lx = 20
    for cls, label in (("c3", tx["c3"]), ("ot", tx["others"])):
        out.append(f'<line class="{cls}" x1="{lx}" x2="{lx + 18}" y1="88" y2="88" '
                   'stroke-width="2" stroke-linecap="round"/>')
        out.append(f'<text class="t1" x="{lx + 24}" y="92" font-size="12">{label}</text>')
        lx += 24 + 8 * len(label) + 24
    for i, (src, key, (lo, hi), ticks) in enumerate(SVG_PANELS):
        top = tops[i]
        if i == 0 or src != SVG_PANELS[i - 1][0]:
            head = tx[src]
            out.append(f'<text class="t1" x="20" y="{top - 34}" font-size="13" '
                       f'font-weight="600">{head}</text>')
        title = tx["stroke panel"] if src == "strokes" else tx[key]
        out.append(f'<text class="t1" x="{left}" y="{top - 8}" font-size="12">{title}</text>')

        def ys(v, top=top, lo=lo, hi=hi):
            return top + ph - (max(lo, min(hi, v)) - lo) / (hi - lo) * ph

        if src != "strokes":
            a, b = xs(-0.25), xs(0.35)
            out.append(f'<rect class="band" x="{a:.1f}" y="{top}" width="{b - a:.1f}" '
                       f'height="{ph}"/>')
            for sec in range(-6, 5):
                out.append(f'<line class="{"zero" if sec == 0 else "grid"}" '
                           f'x1="{xs(sec):.1f}" x2="{xs(sec):.1f}" y1="{top}" '
                           f'y2="{top + ph}" stroke-width="1"/>')
        else:
            for k in range(-STROKE_K, STROKE_K + 1, 4):
                out.append(f'<line class="{"zero" if k == 0 else "grid"}" '
                           f'x1="{xk(k):.1f}" x2="{xk(k):.1f}" y1="{top}" '
                           f'y2="{top + ph}" stroke-width="1"/>')
        for tk in ticks:
            out.append(f'<line class="{"zero" if tk == 0 else "grid"}" x1="{left}" '
                       f'x2="{w - right}" y1="{ys(tk):.1f}" y2="{ys(tk):.1f}" '
                       'stroke-width="1"/>')
            out.append(f'<text class="t2" x="{left - 6}" y="{ys(tk) + 4:.1f}" '
                       f'font-size="10.5" text-anchor="end">{_num(tk, lang)}</text>')
        # the series
        series = []
        for g, cls in (("1, 4, 2", "ot"), ("3", "c3")):
            pts = []
            if src == "bus":
                a, ctl = bus[g][key], bus["control"][key]
                for k, o in enumerate(OFFSETS):
                    m, se = _less(a, ctl, k)
                    if m is not None:
                        pts.append((xs(o), m, se))
            elif src == "vcds":
                if key not in vcds:
                    continue
                a, ctl = vcds[key][g], vcds[key]["control"]
                for k, o in enumerate(VCDS_BINS):
                    m, se = _less(a, ctl, k)
                    if m is not None:
                        pts.append((xs(o), m, se))
            else:
                a, ctl = strokes[g], strokes["control"]
                for j, k in enumerate(range(-STROKE_K, STROKE_K + 1)):
                    m, se = _less(a, ctl, j)
                    if m is not None:
                        pts.append((xk(k), m, se))
            series.append((g, cls, pts))
        for g, cls, pts in series:
            if g == "3" and pts:
                upper = " ".join(f"{x:.1f},{ys(m + 2 * se):.1f}" for x, m, se in pts)
                lower = " ".join(f"{x:.1f},{ys(m - 2 * se):.1f}" for x, m, se in reversed(pts))
                out.append(f'<polygon class="{cls}f" fill-opacity="0.12" '
                           f'points="{upper} {lower}"/>')
        for g, cls, pts in series:
            line = " ".join(f"{x:.1f},{ys(m):.1f}" for x, m, _ in pts)
            out.append(f'<polyline class="{cls}" points="{line}" fill="none" '
                       'stroke-width="2" stroke-linejoin="round" stroke-linecap="round"/>')
            if src == "strokes":
                for x, m, _ in pts:
                    out.append(f'<circle class="{cls}f ring" cx="{x:.1f}" cy="{ys(m):.1f}" '
                               'r="4" stroke-width="2"/>')
        if src == "strokes":
            m0 = _less(strokes["3"], strokes["control"], STROKE_K)[0]
            lab = tx["weak"].format(v=m0).replace("-", "−")
            if lang == "cs":
                lab = lab.replace(".", ",")
            out.append(f'<text class="t2" x="{xk(0) + 6:.1f}" y="{top + 12:.1f}" '
                       f'font-size="10.5">{lab}</text>')
            for k in range(-STROKE_K, STROKE_K + 1, 4):
                out.append(f'<text class="t2" x="{xk(k):.1f}" y="{top + ph + 15}" '
                           f'font-size="10.5" text-anchor="middle">'
                           f'{tx["k"]} = {_num(k, lang) if k else "0"}</text>')
        if i == 0:
            out.append(f'<text class="t2" x="{xs(-3.3):.1f}" y="{top + 14}" '
                       f'font-size="11" text-anchor="middle">{tx["before"]}</text>')
        if src != "strokes" and (i + 1 == len(SVG_PANELS) or SVG_PANELS[i + 1][0] != src):
            for sec in range(-6, 5):
                lab = f"{_num(sec, lang) if sec else '0'} {tx['s']}"
                out.append(f'<text class="t2" x="{xs(sec):.1f}" y="{top + ph + 15}" '
                           f'font-size="10.5" text-anchor="middle">{lab}</text>')
        if src == "bus" and i == 2:
            out.append(f'<text class="t2" x="{xs(-0.3):.1f}" y="{top + 12}" font-size="11" '
                       f'text-anchor="end">{tx["cycle"]}</text>')
        if src == "vcds" and key == "advance deg BTDC":
            out.append(f'<text class="t2" x="{xs(0.45):.1f}" y="{top + 12}" font-size="11">'
                       f'{tx["catch"]}</text>')
    out.append("</svg>")
    return "\n".join(out) + "\n"


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__.split("\n\n")[0])
    ap.add_argument("files", nargs="+")
    g = ap.add_mutually_exclusive_group(required=True)
    g.add_argument("--bus", action="store_true")
    g.add_argument("--strokes", action="store_true")
    g.add_argument("--vcds", action="store_true")
    g.add_argument("--offsets", action="store_true")
    g.add_argument("--coupling", action="store_true")
    g.add_argument("--spark", action="store_true")
    g.add_argument("--phase", action="store_true",
                   help="the strokes against the lambda controller's swing")
    g.add_argument("--split", metavar="CHANNEL", choices=BUS)
    g.add_argument("--svg", metavar="OUT", help="the figure: bus, VCDS and "
                   "the strokes one by one, every capture given")
    ap.add_argument("--lang", choices=sorted(SVG_TEXT), default="en",
                    help="--svg: the figure's language")
    args = ap.parse_args(argv)
    caps = [Capture(p) for p in args.files]
    if args.bus:
        print_bus(bus_profiles(caps))
    elif args.strokes:
        print_strokes(stroke_profiles(caps))
    elif args.coupling:
        print_coupling(*coupling(caps))
    elif args.spark:
        rows, n = spark(caps)
        print(f"{n} samples of 003's advance at a warm standing idle, each "
              "against engine speed lag s before it")
        print("    lag s       r   deg per rpm")
        for lag, r, slope in rows:
            print(f"  {lag:+7.2f}  {r:+6.3f}  {slope:+8.4f}")
    elif args.phase:
        series = phase_series(caps)
        print(f"{sum(len(m) for m, _ in series)} strokes on {len(series)} logs; "
              "the lambda controller's swing about its level, lean at "
              f"-{PHASE_BAND_PCT:g} % and under, rich at +{PHASE_BAND_PCT:g} and over")
        print("    lag s  phase    strokes  3 weak/1000  others weak/1000  others' spread rpm")
        for lag in (-0.3, -0.15, 0.0, 0.15, 0.3, 0.45, 0.6):
            for k, f in phase(series, lag).items():
                if f:
                    print(f"  {lag:+6.2f}  {k:7} {f[0]:8d} {f[1]:12.1f} {f[2]:17.1f} {f[3]:19.2f}")
        obs = phase(series)
        nul = [phase(series, lag) for lag in PHASE_NULL_LAGS]
        print("lean less rich at no shift, against the shifts of 3 s and more:")
        for i, name in ((1, "3's weak strokes per 1000"),
                        (2, "the others' weak strokes per 1000"),
                        (3, "the others' spread, rpm")):
            d = obs["lean"][i] - obs["rich"][i]
            v = [n["lean"][i] - n["rich"][i] for n in nul if n["lean"] and n["rich"]]
            print(f"  {name:34} {d:+7.2f}  chance {statistics.mean(v):+.2f} "
                  f"sd {statistics.pstdev(v):.2f}, as large {sum(abs(x) >= abs(d) for x in v)} of {len(v)}")
    elif args.svg:
        names = sorted(c.name for c in caps if c.weak())
        fig = render_svg(bus_profiles(caps), stroke_profiles(caps),
                         vcds_profiles(caps)[0], names, args.lang)
        with open(args.svg, "w", encoding="utf-8", newline="\n") as fh:
            fh.write(fig)
    elif args.vcds:
        print_vcds(*vcds_profiles(caps))
    elif args.offsets:
        for cap in caps:
            logs = [os.path.join(VCDS_DIR, n) for n in SESSIONS.get(cap.name, ())]
            for p, how, first, off, r in offsets(cap, logs)[0]:
                print(f"  {cap.name} {os.path.basename(p):44} {how:12} "
                      f"{'-' if first is None else round(first, 2)} "
                      f"{'-' if off is None else round(off, 2)} "
                      f"r {'-' if r is None else round(r, 2)}")
    else:
        print(f"{args.split}: 3's weak strokes less the controls, by window (s)")
        print("  capture  weak " + "".join(f"{f'{a:+g}..{b:+g}':>12}"
                                          for a, b in SPLIT_WINDOWS))
        res = split(caps, args.split)
        for name, n, diffs in res:
            print(f"  {name:7} {n:5d} " + "".join(
                f"{d:+12.2f}" if d is not None else " " * 12 for d in diffs))
        below = [sum(1 for _, _, d in res if d[k] is not None and d[k] < 0)
                 for k in range(len(SPLIT_WINDOWS))]
        print(f"  {'below':13} " + "".join(f"{f'{b} of {len(res)}':>12}"
                                          for b in below))
    return 0


if __name__ == "__main__":
    sys.exit(main())
