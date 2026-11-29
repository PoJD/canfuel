#!/usr/bin/env python3
"""Every capture against every capture before it -- the reading after a change.

docs/engine-health/open.md S1, *Before and after each repair*, and
docs/engine-health/plan.md, *After a change*. Written 29/11/2026 at the
owner's request: until then a change on the car (the plugs, the gasket,
the probes' sockets) was read against the captures before it by hand and
mostly by `IdleHealth` alone; from now on every capture after a change is
run through every reading the tools make, and each figure is set against
the same figure of **every capture since 24/9** (the owner's choice).

Three commands
--------------

``add CAPTURE [--event-en .. --event-cs ..]``
    Measure one capture (`measure`) and put its row into `DATA`
    (docs/engine-health/captures.csv), replacing an older row of the same
    capture. Old captures are not read again: the file keeps them. The
    capture's VCDS logs are the files `LOGS` names for it in
    test/fixtures/vcds; a new capture gets its entry there first.
``check CAPTURE [--expect KEY+ KEY- ...]``
    The capture's row against every earlier row that has the figure: the
    median, the range, how many, the new one's rank, and a verdict --
    below the range, above it, or inside. ``--expect`` names what the
    change was predicted to move and which way (plan.md writes it down
    before the change; ``KEY=`` for a figure predicted not to move);
    those are printed first and judged; anything else
    outside the range is only to be watched -- with fifty figures one or
    two fall outside by chance on any drive.
``render [--lang cs] [--out FILE]``
    The figure (docs/engine-health/captures.svg): the figures that read a
    change best, capture by capture, the events under the axis.

What a row holds (`METRICS`)
----------------------------

**The idle**, over every warm (oil `IDLE_OIL_C` and over), A/C-off,
standing window of `swellscan.WINDOW_S` (`swellscan.floors`): the grade
on `IdleHealth`'s scale, on 3's floor and in its swells, the calmest
minute; 0x606's own figures as the display would give them for the drive
(`idledips.drive_summary`); the common part; the share of floor and swell
and the longest floor; 3's floor and deepest window; its swells -- each
from `swellscan.SWELL_FROM` back above `swellscan.FLOOR_FROM` -- an hour,
how deep, and minutes into the longest stop before the first; each
cylinder's level; weak strokes per 1000 on 3 and on the others; dips a
minute.

**The governor** (the bus, `weakcontext`): idle speed, b7, the injection
and the fuel counter's rate; the slow swing of engine speed and of the
injection, `HUNT_BAND` Hz, in minute windows (`hunt`); how a stroke follows
a strong one (`weakcontext.coupling`); the last cycle before 3's weak
strokes (`weakcontext.bus_profiles`).

**VCDS at the warm standing idle**, from every log set on the capture's
clock (`weakcontext.offsets`): the spark's gain (`weakcontext.spark_sums`),
the advance, the air, the throttle, the lambda controller and its swing,
055, 004's supply, 014's load and its misfires a minute and their share on
3 (`cylscan.misfires_014`); and 032's two cells, the session's first and
last reading.

**Cold and off idle**: the crank to first firing; 3 and 4 at a cold
standing idle (oil under `COLD_OIL_C`); the minutes to `WARMUP_OIL_C` of
oil; 3 less 2 and the scatter at a light pedal and under load
(`drivescan.report_cylinders`); the pulls -- the torque the acceleration
needs over what b7 claims (`drivescan.pulls`), and the air a stroke at full
throttle from 003 (`WOT_RPM`).

**Temperatures at the warm stop**: the coolant's highest and lowest (the
radiator fan's cycle) and the oil's highest.

A figure the capture cannot give (no 003 logged, no stop long enough, no
pull) is left empty and compared with nothing.

    python changecheck.py add test/fixtures/56_..._z1.txt --event-en "8e rear probe" --event-cs "8e zadní sonda"
    python changecheck.py check 56 --expect a032_idle_after+ rear_probe+
    python changecheck.py render --lang cs --out /tmp/zmeny.svg
"""
from __future__ import annotations

import argparse
import csv
import io
import math
import os
import statistics
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import canlog  # noqa: E402
import cutscan  # noqa: E402
import cylscan  # noqa: E402
import drivescan  # noqa: E402
import idledips  # noqa: E402
import swellscan  # noqa: E402
import weakcontext  # noqa: E402

DATA = os.path.join(HERE, "..", "docs", "engine-health", "captures.csv")
FIXTURES = os.path.join(HERE, "..", "test", "fixtures")
VCDS_DIR = os.path.join(FIXTURES, "vcds")

#: The warm idle every idle figure is read at (swellscan's floors).
IDLE_OIL_C = swellscan.FLOORS_OIL_C
#: The slow swing, Hz, read over windows of this many seconds sampled this
#: often -- the band of open.md H23's table (the old meter's 60 % more).
HUNT_BAND = (0.5, 1.2)
HUNT_WINDOW_S = 60.0
HUNT_STEP_S = 0.05
#: A swell is counted only in a stop with at least this many warm minutes.
SWELL_STOP_MIN = 10.0
#: Cold: a standing idle run with the oil under this; a run at least this
#: long. The warm-up is read to this oil temperature.
COLD_OIL_C = 60.0
COLD_RUN_S = 60.0
WARMUP_OIL_C = 80.0
#: Full throttle in 003: the plate at least this, engine speed inside this,
#: two samples running.
WOT_DEG = 80.0
WOT_RPM = (3000.0, 4500.0)
#: drivescan's bands read off idle: a light pedal and a load, at the speed
#: of town driving.
LIGHT_BAND = "1600-2100, b7 10-27"
LOAD_BAND = "1600-2100, b7 55-70"
#: VCDS samples this close to an injector cut are not read.
CUT_CLEAR_S = 5.0
#: 014 counts one misfire as this many at idle (misfshare.WEIGHT).
MISF_WEIGHT = 12.0
#: The fuel counter's count is a microlitre: counts a second to l/h.
UL_S_TO_LH = 3600.0 / 1e6

#: The VCDS logs of each capture: file names in test/fixtures/vcds that
#: start with "vcds-" and one of these. A new capture gets its line here
#: before `add` (CLAUDE.md, *Sessions at the car*).
LOGS = {
    "19": ("postfix-drive-",), "24": ("mafswap-",), "25": ("sessionA-",),
    "26": ("sessionA-",), "27": ("sessionA2-",), "28": ("sessionA2-",),
    "29": ("sessionB-",), "30": ("step2b-", "step2c-"),
    "31": ("step4-", "step5-"), "32": ("step3-1-",),
    "33": ("step3-2-gauge-cold-",), "34": ("step3-2-gauge-2500-",),
    "35": ("item5-drive-",), "36": ("item5-drive-014-001-003-2",),
    "37": ("item5-drive3-",), "38": ("item5-gauge-",), "39": ("drive-home-",),
    "40": ("step6b-",), "41": ("step6d-",), "42": ("step5a-",),
    "43": ("step5b-",), "44": ("step8-home", "step8-wait", "step8-pre"),
    "45": ("step8-clean",), "46": ("step8-after", "step8-post", "step8-end"),
    "47": ("step8d-",), "48": ("step8d-end",), "49": ("step6w-",),
    "50": ("step6q-",), "51": ("step8a-",), "52": ("step8a2-",),
    "53": ("step8h-",), "54": ("step8z-",), "55": ("step8ad-",),
}
#: The first capture read: the owner's choice, every capture since 24/9.
FIRST = 19

#: (key, English, Czech, unit, which way is better: -1 lower, +1 higher,
#: 0 neither, digits). The order is the order printed.
METRICS = (
    ("--", "The idle, warm, standing, A/C off", "Volnoběh, teplý, stání, bez klimatizace"),
    ("idle_min", "minutes of it", "minut", "min", 0, 1),
    ("stop_min", "the longest stop", "nejdelší stání", "min", 0, 1),
    ("high_s", "s above 4,000 rpm in 15 min before it", "s nad 4 000 ot. 15 min před ním", "s", 0, 0),
    ("grade", "grade (IdleHealth scale)", "známka (stupnice IdleHealth)", "", -1, 0),
    ("floor_grade", "grade on 3's floor", "známka na dně trojky", "", -1, 0),
    ("swell_grade", "grade in 3's swells", "známka ve vlnách trojky", "", -1, 0),
    ("calmest", "the calmest minute", "nejklidnější minuta", "", -1, 0),
    ("health606", "0x606 health", "0x606 health", "", -1, 0),
    ("misf606", "0x606 misfires a minute", "0x606 výpadky za minutu", "/min", -1, 1),
    ("common", "common part", "společná část", "rpm rms", -1, 2),
    ("dips", "dips a minute", "propady za minutu", "/min", -1, 1),
    ("--", "Cylinder 3 and the others", "Trojka a ostatní"),
    ("floor_share", "time on 3's floor", "čas na dně trojky", "%", 1, 0),
    ("swell_share", "time in 3's swells", "čas ve vlnách", "%", -1, 0),
    ("longest_floor", "longest unbroken floor", "nejdelší nepřerušené dno", "min", 1, 1),
    ("floor_d3", "3's floor", "dno trojky", "%", 1, 1),
    ("deepest", "3's deepest half minute", "nejhlubší půlminuta trojky", "%", 1, 1),
    ("swells_h", "3's swells an hour", "vlny trojky za hodinu", "/h", -1, 1),
    ("swell_depth", "3's swells, deepest each, mean", "hloubka vln, průměr", "%", 1, 1),
    ("first_swell", "first swell, minutes into the longest stop", "první vlna, minut od začátku stání", "min", 1, 1),
    ("d3", "3's level", "úroveň trojky", "%", 1, 1),
    ("d1", "1's level", "úroveň jedničky", "%", 0, 1),
    ("d4", "4's level", "úroveň čtyřky", "%", 0, 1),
    ("d2", "2's level", "úroveň dvojky", "%", 0, 1),
    ("weak3", "3's weak strokes per 1000", "slabé takty trojky na 1000", "", -1, 1),
    ("weak_others", "the others' weak strokes per 1000", "slabé takty ostatních na 1000", "", -1, 1),
    ("--", "The governor, on the bus", "Regulace, ze sběrnice"),
    ("rpm", "idle speed", "otáčky volnoběhu", "rpm", 0, 0),
    ("b7", "b7, the torque asked", "b7, žádaný moment", "", 0, 1),
    ("inj", "injection time (0x288 b6)", "doba vstřiku (0x288 b6)", "", 0, 1),
    ("fuel_lh", "fuel at idle", "spotřeba na volnoběhu", "l/h", 0, 2),
    ("hunt_rpm", "slow swing of engine speed, 0.5-1.2 Hz", "pomalé kývání otáček, 0,5–1,2 Hz", "rpm rms", -1, 2),
    ("hunt_inj", "slow swing of the injection", "pomalé kývání vstřiku", "%", 0, 2),
    ("couple_k4", "a stroke against the one a cycle before", "takt proti taktu o cyklus dřív", "r", 0, 2),
    ("after_strong", "3 weak after a strong stroke, against after a weak one", "slabá trojka po silném taktu proti po slabém", "x", 0, 1),
    ("pre_speed", "engine speed 0.1 s before 3's weak strokes", "otáčky 0,1 s před slabým taktem trojky", "rpm", 0, 1),
    ("--", "VCDS at the warm standing idle", "VCDS na teplém stání"),
    ("spark_gain", "the spark's gain (advance per rpm)", "zisk předstihu (° na ot/min)", "deg/rpm", 0, 3),
    ("advance", "advance (003)", "předstih (003)", "deg", 0, 1),
    ("air", "air (003)", "vzduch (003)", "g/s", 0, 2),
    ("throttle", "throttle plate (003)", "klapka (003)", "deg", 0, 2),
    ("lambda", "lambda controller (001, 033)", "lambda regulace (001, 033)", "%", 0, 2),
    ("lambda_sd", "its swing, sd", "její rozkmit, sd", "%", 0, 2),
    ("idle_reg", "idle regulator (055)", "regulátor volnoběhu (055)", "g/s", 0, 2),
    ("learnt_air", "learnt idle air (055)", "naučený vzduch (055)", "g/s", 0, 2),
    ("supply", "supply (004)", "napájení (004)", "V", 1, 2),
    ("load014", "load (014)", "zátěž (014)", "%", 0, 1),
    ("misf014", "014's misfires a minute", "výpadky 014 za minutu", "/min", -1, 2),
    ("misf014_3", "their share on 3", "z toho na trojce", "%", 0, 0),
    ("--", "032, the session's first and last reading", "032, první a poslední čtení"),
    ("a032_idle_before", "idle cell, first", "buňka volnoběhu, první", "%", 0, 1),
    ("a032_idle_after", "idle cell, last", "buňka volnoběhu, poslední", "%", 0, 1),
    ("a032_part_before", "part-load cell, first", "částečná zátěž, první", "%", 0, 1),
    ("a032_part_after", "part-load cell, last", "částečná zátěž, poslední", "%", 0, 1),
    ("--", "Cold, and off idle", "Za studena a mimo volnoběh"),
    ("crank_ms", "crank to first firing", "startování do prvního zážehu", "ms", -1, 0),
    ("cold_d3", "3 at a cold standing idle", "trojka na studeném stání", "%", 1, 1),
    ("cold_d4", "4 at a cold standing idle", "čtyřka na studeném stání", "%", 1, 1),
    ("warmup_min", "minutes to oil 80 C", "minut do oleje 80 °C", "min", 0, 1),
    ("light_32", "3 less 2 at a light pedal", "trojka minus dvojka, mírný plyn", "%", 1, 1),
    ("load_32", "3 less 2 under load", "trojka minus dvojka, v zátěži", "%", 1, 1),
    ("light_scatter", "scatter at a light pedal", "rozptyl při mírném plynu", "%", -1, 0),
    ("load_scatter", "scatter under load", "rozptyl v zátěži", "%", -1, 0),
    ("pulls", "full-throttle pulls", "tahy na plný plyn", "", 0, 0),
    ("pull_ratio", "torque the pulls need over b7's", "moment potřebný na tah proti b7", "", 0, 2),
    ("wot_mg", "air a stroke at full throttle, 3,000-4,500 rpm", "vzduch na zdvih na plný plyn, 3 000–4 500 ot.", "mg", 1, 0),
    ("--", "Temperatures at the warm stop", "Teploty na teplém stání"),
    ("cool_max", "coolant, highest", "chladicí kapalina, nejvýš", "C", 0, 1),
    ("cool_min", "coolant, lowest", "chladicí kapalina, nejníž", "C", 0, 1),
    ("oil_max", "oil, highest", "olej, nejvýš", "C", 0, 0),
)
KEYS = tuple(m[0] for m in METRICS if m[0] != "--")
SPEC = {m[0]: m for m in METRICS if m[0] != "--"}
FIELDS = ("cap",) + KEYS + ("event_en", "event_cs")


# --- measuring one capture ----------------------------------------------------

def logs_of(name, vcds_dir=VCDS_DIR):
    """The capture's VCDS logs, by `LOGS`."""
    pre = LOGS.get(name, ())
    try:
        files = sorted(os.listdir(vcds_dir))
    except OSError:
        return []
    return [os.path.join(vcds_dir, f) for f in files
            if f.endswith(".csv") and any(f.startswith("vcds-" + p) for p in pre)]


def _mean(v):
    return sum(v) / len(v) if v else None


def _num(x):
    return None if x is None or x != x else x


def idle_part(scap):
    """The idle's figures from swellscan's windows."""
    st = swellscan.stops(scap)
    fr = swellscan.floor_rows(st)
    f = swellscan.floors(fr)
    out = {}
    if f is None:
        return out
    out.update(idle_min=f["minutes"], grade=f["grade"],
               floor_grade=f["floor_grade"], swell_grade=f["swell_grade"],
               common=f["common"], dips=f["dips"],
               floor_share=f["floor_share"], swell_share=f["swell_share"],
               longest_floor=f["longest_floor_min"], floor_d3=f["floor_d3"],
               deepest=f["deepest"], weak3=f["weak3"],
               weak_others=f["weak_others"])
    for c in (1, 3, 4, 2):
        out[f"d{c}"] = f[f"d{c}"]
    calm, stops, swells, depths = [], [], 0, []
    swell_min = 0.0
    for (run, rows), warm in zip(st, fr):
        for a, b in zip(warm, warm[1:]):
            if a is not None and b is not None:
                calm.append((a["grade"] + b["grade"]) / 2.0)
        read = [r for r in warm if r is not None]
        if not read:
            continue
        stops.append((len(read), read, warm))
        if len(read) * swellscan.WINDOW_S / 60.0 < SWELL_STOP_MIN:
            continue
        swell_min += len(read) * swellscan.WINDOW_S / 60.0
        inside, deepest = False, 0.0
        for r in warm:
            if r is None:
                continue
            if not inside and swellscan.is_swell(r):
                inside, deepest = True, r["d3"]
                swells += 1
            elif inside:
                deepest = min(deepest, r["d3"])
                if r["d3"] > swellscan.FLOOR_FROM:
                    inside = False
                    depths.append(deepest)
        if inside:
            depths.append(deepest)
    out["calmest"] = min(calm) if calm else None
    if swell_min:
        out["swells_h"] = 60.0 * swells / swell_min
        out["swell_depth"] = _mean(depths)
    if stops:
        n, read, warm = max(stops, key=lambda s: s[0])
        out["stop_min"] = n * swellscan.WINDOW_S / 60.0
        out["high_s"] = read[0]["high"]
        if n * swellscan.WINDOW_S / 60.0 >= SWELL_STOP_MIN:
            first = next((r for r in read if swellscan.is_swell(r)), None)
            # no swell in the stop: the stop's length, a floor at least that long
            out["first_swell"] = ((first["into"] if first else read[-1]["into"])
                                  / 60.0)
        cools = [r["cool"] for r in read if r["cool"] == r["cool"]]
        if cools:
            out["cool_max"], out["cool_min"] = max(cools), min(cools)
        oils = [r["oil"] for r in read if r["oil"] == r["oil"]]
        if oils:
            out["oil_max"] = max(oils)
        for k, key in (("rpm", "rpm"), ("b7", "b7"), ("inj", "inj")):
            v = [r[k] for rows_ in fr for r in rows_ if r is not None
                 and r[k] == r[k]]
            out[key] = _mean(v)
        fuel = [r["fuel"] for rows_ in fr for r in rows_ if r is not None
                and r["fuel"] == r["fuel"]]
        if fuel:
            out["fuel_lh"] = _mean(fuel) * UL_S_TO_LH
    return out


def _band_rms(x, dt, band):
    """rms of x's part inside `band` Hz, by the discrete Fourier sum over the
    band's bins alone; x's mean taken out."""
    n = len(x)
    m = sum(x) / n
    x = [v - m for v in x]
    span = n * dt
    k0, k1 = int(math.ceil(band[0] * span)), int(math.floor(band[1] * span))
    power = 0.0
    for k in range(k0, k1 + 1):
        w = 2.0 * math.pi * k / n
        re = sum(v * math.cos(w * j) for j, v in enumerate(x))
        im = sum(v * math.sin(w * j) for j, v in enumerate(x))
        power += 2.0 * (re * re + im * im) / (n * n)
    return math.sqrt(power)


def hunt(wcap):
    """(engine speed's rms in `HUNT_BAND`, the injection's, per cent of its
    level): medians over minute windows of warm, A/C-off standing idle."""
    sp, ij = [], []
    n = int(round(HUNT_WINDOW_S / HUNT_STEP_S))
    for run in wcap.runs:
        t = run.T[1]
        while t + HUNT_WINDOW_S <= run.T[-1]:
            t0, t = t, t + HUNT_WINDOW_S
            i0, i1 = run.span(t0, t)
            if any(run.cut[i0:i1]) or wcap.ac_between(t0, t):
                continue
            oil = wcap.oil.at(t0)
            if oil is None or oil < IDLE_OIL_C:
                continue
            xs = [wcap.speed(t0 + j * HUNT_STEP_S) for j in range(n)]
            js = [wcap.ch["inj"].at(t0 + j * HUNT_STEP_S) for j in range(n)]
            if None in xs or None in js:
                continue
            sp.append(_band_rms(xs, HUNT_STEP_S, HUNT_BAND))
            level = sum(js) / n
            if level:
                ij.append(100.0 * _band_rms(js, HUNT_STEP_S, HUNT_BAND) / level)
    return (statistics.median(sp) if sp else None,
            statistics.median(ij) if ij else None)


def governor_part(wcap):
    """The bus's figures of `weakcontext`."""
    out = {}
    out["hunt_rpm"], out["hunt_inj"] = hunt(wcap)
    if not wcap.moments():
        return out
    corr, rates, _ = weakcontext.coupling([wcap])
    k4 = [corr[c][3] for c in (1, 3, 4, 2) if corr[c][3] is not None]
    out["couple_k4"] = _mean(k4)
    q = rates.get("3") or []
    if len(q) == 5 and q[0][1] > 0:
        out["after_strong"] = q[4][1] / q[0][1]
    acc = weakcontext.bus_profiles([wcap])
    k = weakcontext.OFFSETS.index(-0.1)
    a, c = acc["3"]["speed rpm"], acc["control"]["speed rpm"]
    if a.events >= 5 and a.mean(k) is not None and c.mean(k) is not None:
        out["pre_speed"] = a.mean(k) - c.mean(k)
    return out


def _f(fields, k):
    try:
        return float(fields[k].replace(",", "."))
    except (ValueError, IndexError, AttributeError):
        return None


def vcds_part(wcap, logs):
    """VCDS's figures at the warm standing idle, and 032's first and last."""
    out = {}
    if not logs:
        return out
    offs, vcs = weakcontext.offsets(wcap, logs)
    sums = {lag: [0, 0.0, 0.0, 0.0, 0.0, 0.0] for lag in weakcontext.SPARK_LAGS}
    if weakcontext.spark_sums(wcap, offs, vcs, sums) >= 30:
        rows = weakcontext.spark_rows(sums)
        at0 = [s for lag, _, s in rows if lag == 0.0]
        if at0:
            out["spark_gain"] = at0[0]

    def warm_idle(tc):
        """Inside a named standing run, warm, the A/C off, and no injector
        cut within `CUT_CLEAR_S` (a dead cylinder is what 014 counts then)."""
        run = next((r for r in wcap.runs if r.T[0] <= tc <= r.T[-1]), None)
        if run is None:
            return False
        i0, i1 = run.span(tc - CUT_CLEAR_S, tc + CUT_CLEAR_S)
        return (not any(run.cut[i0:i1])
                and (wcap.oil.at(tc) or 0.0) >= IDLE_OIL_C
                and not wcap.ac_between(tc - 1.0, tc + 1.0))

    vals = {k: [] for k in ("advance", "air", "throttle", "lambda", "idle_reg",
                            "learnt_air", "supply", "load014")}
    picks = {"003": ((3, "advance"), (1, "air"), (2, "throttle")),
             "001": ((2, "lambda"),), "033": ((0, "lambda"),),
             "055": ((1, "idle_reg"), (2, "learnt_air")),
             "004": ((1, "supply"),), "014": ((1, "load014"),)}
    mis = idle = 0.0
    rises = []
    for p, _, _, off, r in offs:
        if off is None or r is None or r < weakcontext.TRIM_MIN_R:
            continue
        vc = vcs[p]
        for g, fields in picks.items():
            for t, f in vc.get(g, ()):
                if not warm_idle(t + off):
                    continue
                for k, key in fields:
                    v = _f(f, k)
                    if v is not None:
                        vals[key].append(v)
        g14 = vc.get("014", ())
        for (t0, f0), (t1, f1) in zip(g14, g14[1:]):
            if not (0.0 < t1 - t0 <= 2.5 and warm_idle(t0 + off)
                    and warm_idle(t1 + off)):
                continue
            if not (len(f0) > 3 and len(f1) > 3 and f0[3].startswith("aktiv")
                    and f1[3].startswith("aktiv")):
                continue
            m0, m1 = _f(f0, 2), _f(f1, 2)
            if m0 is None or m1 is None:
                continue
            idle += t1 - t0
            if m1 > m0:
                mis += (m1 - m0) / MISF_WEIGHT
        if g14:
            for t, cyl, _, rise in cylscan.misfires_014(p, wcap.data, wcap.runs,
                                                         offset=off):
                if (wcap.oil.at(t) or 0.0) >= IDLE_OIL_C:
                    rises.append((cyl, rise))
    for key, v in vals.items():
        if len(v) >= 10:
            out[key] = _mean(v)
    if len(vals["lambda"]) >= 10:
        out["lambda_sd"] = statistics.pstdev(vals["lambda"])
    if idle >= 60.0:
        out["misf014"] = 60.0 * mis / idle
    total = sum(r for _, r in rises)
    if total >= 3:
        out["misf014_3"] = 100.0 * sum(r for c, r in rises if c == 3) / total
    a032 = []
    for p in logs:
        try:
            h = weakcontext.header_clock(p)
        except SystemExit:
            continue
        for t, f in vcs[p].get("032", ()):
            a, b = _f(f, 0), _f(f, 1)
            if a is not None and b is not None:
                a032.append((h + t, a, b))
    if a032:
        a032.sort()
        out["a032_idle_before"], out["a032_part_before"] = a032[0][1:]
        out["a032_idle_after"], out["a032_part_after"] = a032[-1][1:]
    wot = []
    for p in logs:
        g3 = vcs.get(p, {}).get("003", ())
        for (_, f0), (_, f1) in zip(g3, g3[1:]):
            r0, r1, th0, th1, air = (_f(f0, 0), _f(f1, 0), _f(f0, 2),
                                     _f(f1, 2), _f(f1, 1))
            if None in (r0, r1, th0, th1, air):
                continue
            if (th0 >= WOT_DEG and th1 >= WOT_DEG
                    and WOT_RPM[0] <= r1 <= WOT_RPM[1]):
                wot.append(air * 1000.0 * 30.0 / r1)
    if len(wot) >= 3:
        out["wot_mg"] = statistics.median(wot)
    return out


def cold_part(wcap, frames):
    out = {}
    crank, _, _ = idledips.start_fields(frames)
    if crank != idledips.START_INVALID:
        out["crank_ms"] = crank << idledips.START_CRANK_SHIFT
    d3, d4, w = 0.0, 0.0, 0.0
    for run in wcap.runs:
        mid = run.T[len(run) // 2]
        oil = wcap.oil.at(mid)
        if oil is None or oil >= COLD_OIL_C or run.T[-1] - run.T[0] < COLD_RUN_S:
            continue
        dev = cylscan.deviation(run)
        if dev is None:
            continue
        n = run.T[-1] - run.T[0]
        d3 += dev[3] * n
        d4 += dev[4] * n
        w += n
    if w:
        out["cold_d3"], out["cold_d4"] = d3 / w, d4 / w
    e = wcap.data["e"]
    start = next((t for t, r, _, _ in e if r >= 400.0), None)
    warm = next((t for t, v in wcap.data["oil"] if v >= WARMUP_OIL_C), None)
    first_oil = wcap.data["oil"][0][1] if wcap.data["oil"] else None
    if (start is not None and warm is not None and first_oil is not None
            and first_oil < COLD_OIL_C and warm > start):
        out["warmup_min"] = (warm - start) / 60.0
    return out


def drive_part(path, frames):
    out = {}
    data = drivescan.read(path, frames)
    try:
        d = drivescan.Drive(data)
        ws = drivescan.windows(d)
        got = drivescan.report_cylinders([(d, ws)], out=io.StringIO())
    except (ValueError, ZeroDivisionError, IndexError, TypeError):
        got = {}
    for band, lv_key, sc_key in ((LIGHT_BAND, "light_32", "light_scatter"),
                                 (LOAD_BAND, "load_32", "load_scatter")):
        if band in got:
            _, _, level, scat, _ = got[band]
            if level[3] is not None and level[2] is not None:
                out[lv_key] = level[3] - level[2]
            out[sc_key] = _mean([scat[c] for c in (1, 2, 3, 4)])
    rows = drivescan.pulls(data)
    out["pulls"] = len({r[0] for r in rows})
    if rows:
        ratio = drivescan.report_pulls([("x", rows)], out=io.StringIO())
        if ratio is not None:
            out["pull_ratio"] = ratio
    return out


def measure(path, vcds_dir=VCDS_DIR, logs=None, until=None):
    """One capture's row, without its events. `logs`: its VCDS logs, by
    default `LOGS`'s. `until`: seconds of capture time after which nothing
    is read -- what was done to the car after the reading (8ah's meter
    unplugged at the end of 8e's stop)."""
    name = os.path.basename(path).split("_")[0]
    frames = canlog.parse_file(path)
    if not frames or frames[0].ts_ms is None:
        raise SystemExit(f"{path}: no adapter timestamps (_z1 logs only)")
    if until is not None:
        t0 = frames[0].ts_ms
        frames = [f for f in frames if f.ts_ms - t0 <= until * 1000.0]
    row = {"cap": name}
    scap = swellscan.Capture(path, frames)
    row.update(idle_part(scap))
    s = idledips.drive_summary(frames)
    if s[1] != 255:
        row["health606"] = s[1]
    if s[2] != 255:
        row["misf606"] = s[2] / 10.0
    wcap = weakcontext.Capture(path, frames)
    row.update(governor_part(wcap))
    row.update(vcds_part(wcap, logs_of(name, vcds_dir) if logs is None else logs))
    row.update(cold_part(wcap, frames))
    row.update(drive_part(path, frames))
    return {k: (_num(v) if k != "cap" else v) for k, v in row.items()}


# --- the data file ----------------------------------------------------------------

def load(path=DATA):
    if not os.path.exists(path):
        return []
    with open(path, newline="", encoding="utf-8") as fh:
        return list(csv.DictReader(fh))


def save(rows, path=DATA):
    rows = sorted(rows, key=lambda r: int(r["cap"]))
    with open(path, "w", newline="", encoding="utf-8") as fh:
        w = csv.DictWriter(fh, FIELDS, lineterminator="\n", extrasaction="ignore")
        w.writeheader()
        for r in rows:
            w.writerow({k: _fmt(k, r.get(k)) for k in FIELDS})


def _fmt(key, v):
    if v is None or v == "":
        return ""
    if key in SPEC and not isinstance(v, str):
        return f"{v:.{SPEC[key][5] + 1}f}"
    return v


def upsert(rows, rec):
    """rows with rec in place of the row of its capture; the events kept
    when rec brings none."""
    old = next((r for r in rows if r["cap"] == rec["cap"]), None)
    if old is not None:
        for k in ("event_en", "event_cs"):
            if not rec.get(k):
                rec[k] = old.get(k, "")
    return [r for r in rows if r["cap"] != rec["cap"]] + [rec]


def value(row, key):
    v = row.get(key)
    if v is None or v == "":
        return None
    try:
        return float(v)
    except ValueError:
        return None


# --- the check ------------------------------------------------------------------

def compare(rows, cap, key):
    """(new, median, lowest, highest, n, rank from the lowest, verdict) of
    one figure: the capture against every earlier capture that has it.
    Verdict: "below", "above", "inside", or None where it cannot be read."""
    new_row = next((r for r in rows if r["cap"] == cap), None)
    if new_row is None:
        raise SystemExit(f"capture {cap} is not in {DATA}; add it first")
    new = value(new_row, key)
    ref = [value(r, key) for r in rows if int(r["cap"]) < int(cap)]
    ref = [v for v in ref if v is not None]
    if new is None or len(ref) < 3:
        return new, None, None, None, len(ref), None, None
    lo, hi = min(ref), max(ref)
    verdict = "below" if new < lo else "above" if new > hi else "inside"
    rank = 1 + sum(1 for v in ref if v < new)
    return new, statistics.median(ref), lo, hi, len(ref), rank, verdict


WORDS = {
    "en": {"below": "below the range", "above": "above the range",
           "inside": "inside", None: "not read", "better": "better",
           "worse": "worse", "expected": "expected", "against": "AGAINST the prediction",
           "watch": "to watch", "not_yet": "not shown by this drive", "head": ("figure", "new", "median", "range", "n", "rank", "verdict"),
           "pred": "Predicted", "rest": "Everything else", "of": "of"},
    "cs": {"below": "pod rozsahem", "above": "nad rozsahem",
           "inside": "v rozsahu", None: "nelze", "better": "lepší",
           "worse": "horší", "expected": "podle předpovědi", "against": "PROTI předpovědi",
           "watch": "sledovat", "not_yet": "tato jízda neukázala", "head": ("ukazatel", "nová", "medián", "rozsah", "n", "pořadí", "verdikt"),
           "pred": "Předpovězené", "rest": "Ostatní", "of": "z"},
}


#: Units in Czech; an empty one is said in the label already.
UNITS_CS = {"rpm rms": "ot/min rms", "rpm": "ot/min", "deg/rpm": "",
            "deg": "°", "C": "°C", "x": "×"}


def unit(spec, lang):
    u = spec[3]
    return UNITS_CS.get(u, u) if lang == "cs" else u


def _fmtv(v, digits, lang):
    if v is None:
        return "-"
    s = f"{v:.{digits}f}"
    return s.replace(".", ",") if lang == "cs" else s


def check(rows, cap, expect=(), lang="en", out=sys.stdout):
    """Print the capture against the ones before it. `expect`: ["key+",
    "key-", ...]. Returns {key: verdict word}."""
    tx = WORDS[lang]
    li = 1 if lang == "en" else 2
    pred = {}
    for e in expect:
        key, sign = e[:-1], e[-1]
        if key not in SPEC or sign not in "+-=":
            raise SystemExit(f"--expect {e}: KEY+, KEY- or KEY= (not to move), "
                             f"KEY one of {', '.join(KEYS)}")
        pred[key] = {"+": 1, "-": -1, "=": 0}[sign]
    got = {}

    def line(key):
        spec = SPEC[key]
        new, med, lo, hi, n, rank, verdict = compare(rows, cap, key)
        d = spec[5]
        word = tx[verdict]
        if verdict in ("below", "above") and spec[4]:
            moved = -1 if verdict == "below" else 1
            word += f", {tx['better'] if moved == spec[4] else tx['worse']}"
        if key in pred:
            if verdict in ("below", "above"):
                moved = -1 if verdict == "below" else 1
                word += f" -- {tx['expected'] if moved == pred[key] else tx['against']}"
            elif verdict == "inside":
                word += (f" -- {tx['expected']}" if pred[key] == 0
                         else f" -- {tx['not_yet']}")
        elif verdict in ("below", "above"):
            word += f" -- {tx['watch']}"
        rng = ("-" if lo is None else f"{_fmtv(lo, d, lang)}..{_fmtv(hi, d, lang)}")
        rk = "-" if rank is None else f"{rank} {tx['of']} {n + 1}"
        label = f"{spec[li]}" + (f" ({unit(spec, lang)})" if unit(spec, lang) else "")
        print(f"  {label[:52]:52} {_fmtv(new, d, lang):>8} {_fmtv(med, d, lang):>8} "
              f"{rng:>16} {n:3d} {rk:>9}  {word}", file=out)
        got[key] = verdict

    h = tx["head"]
    print(f"capture {cap} against every earlier capture since {FIRST}:", file=out)
    print(f"  {h[0]:52} {h[1]:>8} {h[2]:>8} {h[3]:>16} {h[4]:>3} {h[5]:>9}  {h[6]}",
          file=out)
    if pred:
        print(f"{tx['pred']}:", file=out)
        for key in pred:
            line(key)
        print(f"{tx['rest']}:", file=out)
    for m in METRICS:
        if m[0] == "--":
            print(f"-- {m[li]}", file=out)
        elif m[0] not in pred:
            line(m[0])
    return got


# --- the figure ---------------------------------------------------------------------

#: The panels of the figure: the figures that read a change best.
FIGURE = ("grade", "common", "floor_d3", "swell_share", "weak3", "misf014",
          "hunt_rpm", "b7", "spark_gain", "a032_idle_after", "wot_mg",
          "light_scatter")


def render(rows, lang="en"):
    """Small multiples, capture by capture, the events under the axis; a
    light card, no script."""
    li = 1 if lang == "en" else 2
    rows = sorted(rows, key=lambda r: int(r["cap"]))
    caps = [r["cap"] for r in rows]
    cols, pw, ph, gx, gy, left, top = 2, 340, 92, 84, 58, 46, 92
    w = left + cols * pw + (cols - 1) * gx + 48
    nrow = (len(FIGURE) + cols - 1) // cols
    events = [(i, r.get(f"event_{lang}") or "") for i, r in enumerate(rows)
              if r.get(f"event_{lang}")]
    h = top + nrow * (ph + gy) + 40 + 14 * len(events)
    title = {"en": "Every capture since 24/9, figure by figure",
             "cs": "Každá nahrávka od 24/9, ukazatel po ukazateli"}[lang]
    sub = {"en": "Warm standing idle unless the panel says otherwise; a grey line where something was changed (numbered below).",
           "cs": "Teplé stání, pokud panel neříká jinak; šedá čára tam, kde se něco změnilo (očíslováno dole)."}[lang]
    out = [f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {w} {h}" width="100%" '
           f'style="max-width:{w}px" font-family="system-ui,-apple-system,Segoe UI,'
           f'Helvetica,Arial,sans-serif" role="img" aria-label="{title}">',
           f'<rect width="{w}" height="{h}" fill="#fcfcfb"/>',
           f'<text x="20" y="30" font-size="17" font-weight="600" fill="#111">{title}</text>',
           f'<text x="20" y="50" font-size="12" fill="#555">{sub}</text>']

    def fmt(v, d):
        s = f"{v:.{d}f}".replace("-", "−")
        return s.replace(".", ",") if lang == "cs" else s

    for n, key in enumerate(FIGURE):
        spec = SPEC[key]
        cx = left + (n % cols) * (pw + gx)
        cy = top + (n // cols) * (ph + gy)
        pts = [(i, value(r, key)) for i, r in enumerate(rows)]
        pts = [(i, v) for i, v in pts if v is not None]
        label = spec[li] + (f" ({unit(spec, lang)})" if unit(spec, lang) else "")
        out.append(f'<text x="{cx}" y="{cy - 10}" font-size="11.5" fill="#111">'
                   f'{label}</text>')
        if not pts:
            continue
        vs = [v for _, v in pts]
        lo, hi = min(vs), max(vs)
        if hi - lo < 1e-9:
            lo, hi = lo - 1, hi + 1
        pad = 0.08 * (hi - lo)
        lo, hi = lo - pad, hi + pad

        def x(i, cx=cx):
            return cx + (i + 0.5) / len(rows) * pw

        def y(v, cy=cy, lo=lo, hi=hi):
            return cy + ph - (v - lo) / (hi - lo) * ph

        for frac in (0.0, 0.5, 1.0):
            tv = lo + pad + frac * (hi - lo - 2 * pad)
            out.append(f'<line x1="{cx}" x2="{cx + pw}" y1="{y(tv):.1f}" '
                       f'y2="{y(tv):.1f}" stroke="#e7e7e7"/>')
            out.append(f'<text x="{cx - 5}" y="{y(tv) + 3.5:.1f}" font-size="9.5" '
                       f'fill="#555" text-anchor="end">{fmt(tv, spec[5])}</text>')
        prev = None
        for k, (i, _) in enumerate(events):
            ex = x(i) - 0.5 * pw / len(rows)
            ey = cy + (19 if prev is not None and i - prev <= 1 else 9)
            prev = i
            out.append(f'<line x1="{ex:.1f}" x2="{ex:.1f}" y1="{cy}" '
                       f'y2="{cy + ph}" stroke="#c9c9c9"/>')
            out.append(f'<text x="{ex + 2:.1f}" y="{ey}" font-size="8.5" '
                       f'fill="#777">{k + 1}</text>')
        # a line joins two captures only where none between them was read
        # without this figure; a gap is drawn as one
        segs, seg = [], [pts[0]]
        for (i0, v0), (i1, v1) in zip(pts, pts[1:]):
            if any(value(rows[j], "grade") is not None for j in range(i0 + 1, i1)):
                segs.append(seg)
                seg = []
            seg.append((i1, v1))
        segs.append(seg)
        for seg in segs:
            if len(seg) > 1:
                line = " ".join(f"{x(i):.1f},{y(v):.1f}" for i, v in seg)
                out.append(f'<polyline points="{line}" fill="none" '
                           'stroke="#257de0" stroke-width="2" '
                           'stroke-linejoin="round"/>')
        for i, v in pts:
            out.append(f'<circle cx="{x(i):.1f}" cy="{y(v):.1f}" r="3" fill="#257de0" '
                       'stroke="#fcfcfb" stroke-width="1.5"/>')
        last_i, last_v = pts[-1]
        out.append(f'<text x="{x(last_i) + 6:.1f}" y="{y(last_v) + 3.5:.1f}" '
                   f'font-size="9.5" fill="#111">{fmt(last_v, spec[5])}</text>')
        for i in range(0, len(rows), max(1, len(rows) // 9)):
            out.append(f'<text x="{x(i):.1f}" y="{cy + ph + 12}" font-size="8.5" '
                       f'fill="#777" text-anchor="middle">{caps[i]}</text>')
    ey = top + nrow * (ph + gy) + 8
    for k, (i, text) in enumerate(events):
        out.append(f'<text x="20" y="{ey + 14 * k}" font-size="10.5" fill="#444">'
                   f'{k + 1} · {caps[i]} · {_esc(text)}</text>')
    out.append("</svg>")
    return "\n".join(out) + "\n"


def _esc(s):
    return s.replace("&", "&amp;").replace("<", "&lt;").replace(">", "&gt;")


# --- main -------------------------------------------------------------------------

def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__.split("\n\n")[0])
    sub = ap.add_subparsers(dest="cmd", required=True)
    a = sub.add_parser("add", help="measure a capture into the data file")
    a.add_argument("captures", nargs="+")
    a.add_argument("--event-en", default="")
    a.add_argument("--event-cs", default="")
    a.add_argument("--until", type=float, metavar="S",
                   help="read the capture only to this many seconds")
    c = sub.add_parser("check", help="a capture against every one before it")
    c.add_argument("cap")
    c.add_argument("--expect", nargs="*", default=[])
    c.add_argument("--lang", choices=sorted(WORDS), default="en")
    r = sub.add_parser("render", help="the figure")
    r.add_argument("--lang", choices=("en", "cs"), default="en")
    r.add_argument("--out", default=os.path.join(HERE, "..", "docs",
                                                  "engine-health", "captures.svg"))
    args = ap.parse_args(argv)
    if args.cmd == "add":
        rows = load()
        for p in args.captures:
            rec = measure(p, until=args.until)
            if len(args.captures) == 1:
                rec["event_en"], rec["event_cs"] = args.event_en, args.event_cs
            rows = upsert(rows, rec)
            save(rows)
            print(f"{rec['cap']}: {sum(1 for k in KEYS if rec.get(k) is not None)} "
                  f"of {len(KEYS)} figures")
        return 0
    if args.cmd == "check":
        check(load(), args.cap.split("_")[0], args.expect, args.lang)
        return 0
    with open(args.out, "w", encoding="utf-8", newline="\n") as fh:
        fh.write(render(load(), args.lang))
    return 0


if __name__ == "__main__":
    sys.exit(main())
