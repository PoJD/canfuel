#!/usr/bin/env python3
"""Torque and Power on the display, today's and a proposed one, side by side.

Written 2/12/2026 at the owner's request, for tuning 0x601's Torque and
Power in simulation before anything goes into `src/`; the rule it settled
went into the firmware the same day (`config.h`, *The driving gate*):

1. the gate of 15/10/2026 (`frames.md`, *The gate of 15/10/2026, replaced*) dropped to a hard
   zero the instant the pedal reaches rest, so in a queue the figure jumps
   between zero and a real value;
2. tenths, ten times a second, read as raw: whole numbers at four a second;
3. engine braking could show as a negative torque, the standing idle a hard
   zero as now.

``today`` is the rule of 15/10/2026 that the firmware carried until 2/12
(the old `compute_torque_d()` / `compute_power_d()`, every 100 ms);
``proposed`` is the tuning model, floating point, every knob a command-line
option. With the defaults it is what the firmware now does, up to integer
rounding; `Firmware` below is the exact integer twin of `compute.c`, held to
the C core bit for bit by `replay.py --host-build`.

    python tools/torquesim.py test/fixtures/50_queue_drive_z1.txt \
        --start 690 --seconds 300 --out sim.html
    python tools/torquesim.py FILE --auto        # the window with most gate flips
    python tools/torquesim.py FILE --summary     # numbers only

The page is self-contained (no network): an MFD-like readout of the moment
under the cursor, play/pause, and the traces -- speed and the brake, engine
speed, the pedal, b7 against the drag line, Torque and Power today against
proposed.

**The proposed rule** (the owner's three points; every number a knob):

- standing (speed at or below STANDSTILL_MMH) or cranking (below
  TORQUE_MIN_RPM): a **hard zero**, the filter cleared -- as today;
- the pedal counts as at rest only once it has stayed there ``--rest-ms``
  (a light foot on the edge flips 0x280 b5 every 220 ms at the median in
  `50`'s queue);
- moving, the pedal pressed: net = b7 x 1.06 - drag(rpm), **signed** (a very
  light pedal downhill may read slightly negative, which is true);
- moving, the pedal at rest: **min(net, 0)**, faded to zero between
  ``--idle-lo`` and ``--idle-hi`` rpm -- the engine braking shows, the idle
  governor's lift (`frames.md`, the roll to a stop) does not, and nothing
  jumps where the fade is;
- a first-order filter, ``--tau-up`` rising and ``--tau-down`` falling;
- published every ``--publish-ms``, rounded to whole Nm and kW, and moved
  only when the filtered value leaves the shown one by ``--hyst``;
- Power from the filtered torque and engine speed, signed the same way.

What the engine braking reads is the ECU's own figure: on the overrun with
the fuel cut b7 sits at 11-17 (`50`, 2,000-3,000 rpm), under the drag line
by 8-12 counts, so -8 to -13 Nm. The real braking torque of a closed
throttle is likely larger (the drag line comes from free-revving holds on a
part-open throttle, `frames.md`, *The drag line*); not measured, so the
figure is the ECU's and the page says so.
"""
from __future__ import annotations

import argparse
import bisect
import json
import math
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
from canlog import parse_file  # noqa: E402

# --- today's constants, mirroring src/config.h ---------------------------
TORQUE_NM_PER_BIT = 1.06            # TORQUE_CNM_PER_BIT
DRAG_BASE_NM = 9.66                 # DRAG_TORQUE_BASE_CNM
DRAG_SLOPE_NM = 45252 / 65536 / 100  # DRAG_TORQUE_SLOPE_Q16, Nm per rpm
STANDSTILL_KMH = 0.1                # STANDSTILL_MMH
THROTTLE_REST = 38                  # THROTTLE_REST
TORQUE_MIN_RPM = 500                # TORQUE_MIN_RPM
TX_FAST_MS = 100                    # 0x601's period
POWER_DIVISOR = 9550.0
# 0x280 b5 as a percentage of the pedal's travel, for the page: rest and the
# full-throttle plateau measured on the throttle body fitted 2/10/2026 (35 at
# rest, 217,610 frames of `62`; 218 floored, 4,651 frames of `62` and 8,896
# of `40`; the old one 38 and 211, `17`). The first value off rest is 45-46.
PEDAL_REST = 35
PEDAL_FULL = 218


def pedal_pct(b5: int) -> float:
    return min(max((b5 - PEDAL_REST) * 100.0 / (PEDAL_FULL - PEDAL_REST), 0.0), 100.0)

DEFAULTS = dict(tau_up=0.4, tau_down=0.6, publish_ms=250, idle_lo=1000.0,
                idle_hi=1400.0, hyst=0.7, negative=True, rest_ms=300,
                pedal_band=6.0, pedal_band_s=0.6, pedal_fast=400.0, pedal_ms=100)


def drag_nm(rpm: float) -> float:
    return DRAG_BASE_NM + DRAG_SLOPE_NM * rpm


# --- the recording --------------------------------------------------------

def load(path: str):
    """One sample per 0x280 (10 ms): t [s from the log's start], speed
    [km/h], brake, rpm, pedal raw, b7, fuel cut (the counter unmoved for
    300 ms with the engine above 1,200 rpm)."""
    frames = parse_file(path, fix_doubled=True)
    if not frames or frames[0].ts_ms is None:
        raise SystemExit(f"{path}: needs adapter timestamps (a _z1 log)")
    t0 = frames[0].ts_ms
    speed, brake = 0.0, False
    counter, counter_t = None, None
    out = []
    for f in frames:
        d = f.data
        if f.can_id == 0x1A0 and len(d) >= 4:
            if (d[1] & 0x40) and not (d[1] & 0x03):
                speed = (d[2] | d[3] << 8) * 0.005
            brake = bool(d[1] & 0x08)
        elif f.can_id == 0x480 and len(d) >= 4:
            c = (d[2] | d[3] << 8) & 0x7FFF
            if c != counter:
                counter, counter_t = c, f.ts_ms
        elif f.can_id == 0x280 and len(d) >= 8:
            rpm = (d[2] | d[3] << 8) // 4
            cut = (counter_t is not None and rpm > 1200
                   and f.ts_ms - counter_t >= 300)
            out.append(((f.ts_ms - t0) / 1000.0, speed, brake, rpm, d[5], d[7], cut))
    return out


def window(samples, start: float, seconds: float):
    ts = [s[0] for s in samples]
    i = bisect.bisect_left(ts, start)
    j = bisect.bisect_left(ts, start + seconds)
    return samples[i:j]


def auto_start(samples, seconds: float) -> float:
    """The window, on a 30 s grid, in which today's gate flips most often
    while moving -- the queue the owner means."""
    ts = [s[0] for s in samples]
    best, best_st = -1, 0.0
    st = 0.0
    while st + seconds <= ts[-1]:
        seg = window(samples, st, seconds)
        flips, prev = 0, None
        for _, v, _, rpm, ped, _, _ in seg:
            g = v > STANDSTILL_KMH and ped > THROTTLE_REST and rpm >= TORQUE_MIN_RPM
            if prev is not None and g != prev:
                flips += 1
            prev = g
        if flips > best:
            best, best_st = flips, st
        st += 30.0
    return best_st


# --- today ----------------------------------------------------------------

def today(seg):
    """[(t, torque Nm, power kW)] every TX_FAST_MS, tenths, as
    the rule of 15/10/2026 gave them."""
    out = []
    next_t = seg[0][0]
    for t, v, _, rpm, ped, b7, _ in seg:
        if t < next_t:
            continue
        next_t += TX_FAST_MS / 1000.0
        tq = 0.0
        if rpm >= TORQUE_MIN_RPM and v > STANDSTILL_KMH and ped > THROTTLE_REST:
            net = b7 * TORQUE_NM_PER_BIT - drag_nm(rpm)
            tq = round(max(net, 0.0), 1)
        out.append((t, tq, round(tq * rpm / POWER_DIVISOR, 1)))
    return out


# --- proposed -------------------------------------------------------------

def target_nm(v, rpm, at_rest, b7, p) -> float:
    """What the filter is driven towards; None for a hard zero. at_rest is
    the debounced pedal."""
    if rpm < TORQUE_MIN_RPM or v <= STANDSTILL_KMH:
        return None
    net = b7 * TORQUE_NM_PER_BIT - drag_nm(rpm)
    if not at_rest:
        return net if p["negative"] else max(net, 0.0)
    if not p["negative"]:
        return 0.0
    w = (rpm - p["idle_lo"]) / max(p["idle_hi"] - p["idle_lo"], 1.0)
    return min(net, 0.0) * min(max(w, 0.0), 1.0)


def proposed(seg, p):
    """[(t, torque Nm, power kW)] every publish_ms, whole numbers, plus the
    filtered torque every sample [(t, Nm)] for the trace."""
    out, filt = [], []
    y = 0.0
    rpm_f = 0.0
    shown_t, shown_p = 0, 0
    prev_t = None
    next_pub = seg[0][0]
    rest_since = None
    for t, v, _, rpm, ped, b7, _ in seg:
        dt = 0.0 if prev_t is None else t - prev_t
        prev_t = t
        # The pedal at rest counts only once it has stayed there rest_ms: a
        # light foot on the edge flips 0x280 b5 (and b0 bit 0 with it) every
        # 220 ms at the median in `50`'s queue.
        if ped > THROTTLE_REST:
            rest_since = None
        elif rest_since is None:
            rest_since = t
        at_rest = rest_since is not None and (t - rest_since) * 1000.0 >= p["rest_ms"]
        x = target_nm(v, rpm, at_rest, b7, p)
        if x is None:
            y = 0.0
            rpm_f = float(rpm)
            hard = True
        else:
            tau = p["tau_up"] if x > y else p["tau_down"]
            a = 1.0 - math.exp(-dt / tau) if tau > 0 else 1.0
            y += a * (x - y)
            rpm_f += a * (rpm - rpm_f)
            hard = False
        filt.append((t, y))
        if t >= next_pub:
            next_pub += p["publish_ms"] / 1000.0
            pw = y * rpm_f / POWER_DIVISOR
            if hard:
                shown_t, shown_p = 0, 0
            else:
                if abs(y - shown_t) >= p["hyst"]:
                    shown_t = int(round(y))
                if abs(pw - shown_p) >= p["hyst"]:
                    shown_p = int(round(pw))
            out.append((t, shown_t, shown_p))
    return out, filt


# --- the firmware, to the bit ----------------------------------------------
#
# proposed() and pedal_shown() above are the TUNING model: floating point,
# every knob an option, the page drawn from them. What follows is the twin of
# what src/compute.c actually does with the defaults -- integer arithmetic in
# the same order, the same rounding, the same grid -- so that
# `replay.py --host-build` can hold the C core to it exactly over every
# timestamped fixture (torque_summary()). The constants are src/config.h's,
# verbatim; test_torquesim.py checks they still are.

FW = dict(
    TORQUE_CNM_PER_BIT=106, DRAG_TORQUE_BASE_CNM=966, DRAG_TORQUE_SLOPE_Q16=45252,
    STANDSTILL_MMH=100, THROTTLE_REST=38, TORQUE_MIN_RPM=500, POWER_DIVISOR=95500,
    TORQUE_IDLE_LO_RPM=1000, TORQUE_IDLE_FADE_RPM=400, TORQUE_IDLE_FADE_Q8=164,
    TORQUE_TAU_UP_MS=400, TORQUE_TAU_DOWN_MS=600, TORQUE_DT_MAX_MS=100,
    TORQUE_PUBLISH_MS=250, TORQUE_HYST_CNM=70, POWER_HYST_D=7,
    PEDAL_RAW_REST=35, PEDAL_RAW_FULL=218, PEDAL_FULL_CP=10000, PEDAL_BAND_CP=600,
    PEDAL_SLOW_CP_PER_MS=1, PEDAL_FAST_CP_PER_MS=40, PEDAL_REST_MS=300,
    TORQUE_TRIM_PCT=0,
)
_ALPHA_UP = (65536 + FW["TORQUE_TAU_UP_MS"] // 2) // FW["TORQUE_TAU_UP_MS"]
_ALPHA_DOWN = (65536 + FW["TORQUE_TAU_DOWN_MS"] // 2) // FW["TORQUE_TAU_DOWN_MS"]
_PEDAL_SCALE_Q8 = ((10000 * 256 + (FW["PEDAL_RAW_FULL"] - FW["PEDAL_RAW_REST"]) // 2)
                   // (FW["PEDAL_RAW_FULL"] - FW["PEDAL_RAW_REST"]))


def _sign(v, mag):
    return -mag if v < 0 else mag


def fw_target_cnm(rpm, speed_mmh, ind_cnm, at_rest):
    """compute_torque_target_cnm(): None for the hard zero."""
    if rpm < FW["TORQUE_MIN_RPM"] or speed_mmh <= FW["STANDSTILL_MMH"]:
        return None
    drag = FW["DRAG_TORQUE_BASE_CNM"] + ((rpm * FW["DRAG_TORQUE_SLOPE_Q16"]) >> 16)
    net = ind_cnm - drag
    mag = abs(net)                       # TORQUE_TRIM_PCT is 0
    if not at_rest:
        return net
    lo = FW["TORQUE_IDLE_LO_RPM"]
    if net >= 0 or rpm <= lo:
        return 0
    if rpm >= lo + FW["TORQUE_IDLE_FADE_RPM"]:
        return -mag
    w = ((rpm - lo) * FW["TORQUE_IDLE_FADE_Q8"]) >> 8
    return -((mag * w) >> 8)


def fw_pedal_raw_cp(b5):
    if b5 <= FW["PEDAL_RAW_REST"]:
        return 0
    if b5 >= FW["PEDAL_RAW_FULL"]:
        return FW["PEDAL_FULL_CP"]
    return ((b5 - FW["PEDAL_RAW_REST"]) * _PEDAL_SCALE_Q8) >> 8


class Firmware:
    """torque_step(): one 0x280 at a time; nm, kw and pedal_pct() are what
    0x601 carries."""

    def __init__(self):
        self.y = 0
        self.shown_cnm = self.shown_d = 0
        self.nm = self.kw = 0
        self.pedal_cp = 0
        self.prev_ms = self.rest_ms = self.pub_ms = None
        self.resting = False

    def pedal_pct(self):
        return (self.pedal_cp + 50) // 100

    def _pedal(self, x, dt):
        y, band = self.pedal_cp, FW["PEDAL_BAND_CP"]
        slow, fast = dt * FW["PEDAL_SLOW_CP_PER_MS"], dt * FW["PEDAL_FAST_CP_PER_MS"]
        if x > y:
            lim, step = (min(x, band), slow) if y < band else (x, fast)
            y = y + step if lim - y > step else lim
        elif x < y:
            lim, step = (max(x, band), fast) if y > band else (x, slow)
            y = y - step if y - lim > step else lim
        self.pedal_cp = y

    def step(self, now_ms, rpm, speed_mmh, b5, ind_cnm):
        dt = 0
        if self.prev_ms is not None:
            dt = min((now_ms - self.prev_ms) & 0xFFFFFFFF, FW["TORQUE_DT_MAX_MS"])
        self.prev_ms = now_ms
        self._pedal(fw_pedal_raw_cp(b5), dt)

        if b5 > FW["THROTTLE_REST"]:
            self.resting = False
        elif not self.resting:
            self.resting, self.rest_ms = True, now_ms
        at_rest = self.resting and now_ms - self.rest_ms >= FW["PEDAL_REST_MS"]

        x = fw_target_cnm(rpm, speed_mmh, ind_cnm, at_rest)
        hard = x is None
        if hard:
            self.y = 0
        else:
            d = x - self.y
            f = dt * (_ALPHA_UP if d > 0 else _ALPHA_DOWN)
            self.y += _sign(d, (abs(d) * f + 0xFFFF) >> 16)

        pub = FW["TORQUE_PUBLISH_MS"]
        if self.pub_ms is not None and now_ms - self.pub_ms < pub:
            return
        if self.pub_ms is not None and now_ms - self.pub_ms < 2 * pub:
            self.pub_ms += pub
        else:
            self.pub_ms = now_ms
        if hard:
            self.nm = self.kw = self.shown_cnm = self.shown_d = 0
            return
        if abs(self.y - self.shown_cnm) >= FW["TORQUE_HYST_CNM"]:
            nm = (abs(self.y) + 50) // 100
            self.nm = _sign(self.y, nm)
            self.shown_cnm = _sign(self.y, nm * 100)
        p_d = (abs(self.y) * rpm + FW["POWER_DIVISOR"] // 2) // FW["POWER_DIVISOR"]
        if abs(_sign(self.y, p_d) - self.shown_d) >= FW["POWER_HYST_D"]:
            kw = (p_d + 5) // 10
            self.kw = _sign(self.y, kw)
            self.shown_d = _sign(self.y, kw * 10)


def firmware_stream(frames):
    """(t_ms, nm, kw, pedal %) after every 0x280, decoded as decode.c does."""
    fw = Firmware()
    speed_mmh = 0
    for f in frames:
        d = f.data
        if f.can_id == 0x1A0 and len(d) >= 4:
            if (d[1] & 0x40) and not (d[1] & 0x03):
                speed_mmh = (d[2] | d[3] << 8) * 5
        elif f.can_id == 0x280 and len(d) >= 8:
            fw.step(f.ts_ms, (d[2] | d[3] << 8) >> 2, speed_mmh, d[5],
                    d[7] * FW["TORQUE_CNM_PER_BIT"])
            yield f.ts_ms, fw.nm, fw.kw, fw.pedal_pct()


def torque_summary(path):
    """What test/build/replay_host prints for 0x601's stream (replay_core.h,
    replay_torque()); empty for a log with no timestamps."""
    frames = parse_file(path, fix_doubled=True)
    if not frames or frames[0].ts_ms is None:
        return {}
    h, moves, last = 2166136261, 0, 0
    lo_t = hi_t = lo_k = hi_k = hi_p = 0
    for _, nm, kw, pd in firmware_stream(frames):
        if nm != last:
            moves, last = moves + 1, nm
        for b in ((nm >> 8) & 0xFF, nm & 0xFF, kw & 0xFF, pd):
            h = ((h ^ b) * 16777619) & 0xFFFFFFFF
        lo_t, hi_t = min(lo_t, nm), max(hi_t, nm)
        lo_k, hi_k = min(lo_k, kw), max(hi_k, kw)
        hi_p = max(hi_p, pd)
    return {"tq_hash": h, "tq_moves": moves, "tq_min": lo_t, "tq_max": hi_t,
            "kw_min": lo_k, "kw_max": hi_k, "pedal_max": hi_p}


# --- the pedal ------------------------------------------------------------

def pedal_shown(seg, p):
    """[(t, raw %, shown %)] every pedal_ms. The pedal's first step off rest
    is 6 % (b5 35 -> 45-46), and a light foot on the edge flips it every
    220 ms at the median (`50`); the owner wants no 0 <-> 6 jump (2/12). So
    the shown value moves through the band 0..pedal_band slowly, crossing it
    in pedal_band_s, and above it at pedal_fast %/s, which is all but
    immediate: the band costs at most pedal_band_s of lag, a full-throttle
    tip-in included."""
    slow = p["pedal_band"] / max(p["pedal_band_s"], 1e-3)
    y, prev_t, out = 0.0, None, []
    next_pub = seg[0][0]
    for t, _, _, _, ped, _, _ in seg:
        x = pedal_pct(ped)
        dt = 0.0 if prev_t is None else t - prev_t
        prev_t = t
        # Spend dt moving towards x, slowly inside the band, fast above it.
        while dt > 1e-9 and abs(x - y) > 1e-9:
            up = x > y
            in_band = y < p["pedal_band"] - 1e-9 if up else y <= p["pedal_band"] + 1e-9
            rate = slow if in_band else p["pedal_fast"]
            edge = p["pedal_band"] if (in_band and up) or (not in_band and not up) else x
            goal = min(x, edge) if up else max(x, edge)
            need = abs(goal - y) / rate
            if need <= dt:
                y, dt = goal, dt - need
            else:
                y += (rate * dt) if up else -(rate * dt)
                dt = 0.0
        if t >= next_pub:
            next_pub += p["pedal_ms"] / 1000.0
            out.append((t, int(round(x)), int(round(y))))
    return out


def band_jumps(series, idx, band):
    """Updates that cross the band in one step: from at most 1 % to the
    band's top or more, or back."""
    lo, hi = 1, band - 1
    return sum(1 for a, b in zip(series, series[1:])
               if (a[idx] <= lo and b[idx] >= hi) or (a[idx] >= hi and b[idx] <= lo))


def lag_to(series, level):
    """The longest time the shown value took to reach `level` % after the
    raw value did, over every rise through it."""
    worst, since = 0.0, None
    for t, raw, shown in series:
        if raw >= level and since is None and shown < level:
            since = t
        if since is not None and shown >= level:
            worst = max(worst, t - since)
            since = None
        if raw < level:
            since = None
    return worst


# --- figures --------------------------------------------------------------

def changes_per_s(series, idx):
    n = sum(1 for a, b in zip(series, series[1:]) if a[idx] != b[idx])
    span = series[-1][0] - series[0][0]
    return n / span if span > 0 else 0.0


def zero_flips_moving(series, seg, idx):
    """How often the shown torque goes to or from exactly zero while the
    car moves faster than 2 km/h -- the owner's complaint 1."""
    ts = [s[0] for s in seg]
    n, prev = 0, None
    for row in series:
        v = seg[min(bisect.bisect_left(ts, row[0]), len(seg) - 1)][1]
        z = row[idx] == 0
        if prev is not None and z != prev and v > 2.0:
            n += 1
        prev = z
    return n


def jumps(series, idx, step):
    """Updates that move the shown value by `step` or more at once."""
    return sum(1 for a, b in zip(series, series[1:]) if abs(b[idx] - a[idx]) >= step)


def summary(seg, td, pr, pd, p):
    span = seg[-1][0] - seg[0][0]
    lines = [f"{span:.0f} s, {len(seg)} samples of 0x280",
             f"{'':28}{'today':>10}{'proposed':>10}",
             f"{'updates a second':28}{1000 / TX_FAST_MS:>10.1f}{len(pr) / span:>10.1f}",
             f"{'torque changes a second':28}{changes_per_s(td, 1):>10.2f}{changes_per_s(pr, 1):>10.2f}",
             f"{'power changes a second':28}{changes_per_s(td, 2):>10.2f}{changes_per_s(pr, 2):>10.2f}",
             f"{'jumps of 10 Nm or more':28}{jumps(td, 1, 10):>10}{jumps(pr, 1, 10):>10}",
             f"{'jumps of 5 kW or more':28}{jumps(td, 2, 5):>10}{jumps(pr, 2, 5):>10}",
             f"{'to/from zero, moving':28}{zero_flips_moving(td, seg, 1):>10}{zero_flips_moving(pr, seg, 1):>10}",
             f"{'torque min .. max, Nm':28}{min(r[1] for r in td):>5.0f}..{max(r[1] for r in td):<4.0f}"
             f"{min(r[1] for r in pr):>5}..{max(r[1] for r in pr)}",
             f"{'pedal: 0 <-> band in one step':28}{band_jumps(pd, 1, p['pedal_band']):>10}{band_jumps(pd, 2, p['pedal_band']):>10}",
             f"{'pedal: lag to 90 %, s':28}{'0':>10}{lag_to(pd, 90):>10.2f}"]
    return "\n".join(lines)


# --- the page -------------------------------------------------------------

def decimate(rows, step_s=0.05):
    out, nxt = [], None
    for r in rows:
        if nxt is None or r[0] >= nxt:
            out.append(r)
            nxt = r[0] + step_s
    return out


def page(path, seg, td, pr, filt, pd, p, text) -> str:
    t0 = seg[0][0]
    raw = [[round(t - t0, 2), round(v, 1), int(br), rpm, round(pedal_pct(ped), 1),
            b7, round(drag_nm(rpm) / TORQUE_NM_PER_BIT, 1), int(cut)]
           for t, v, br, rpm, ped, b7, cut in decimate(seg)]
    data = {
        "name": os.path.basename(path), "start": round(t0, 1),
        "raw": raw,
        "today": [[round(t - t0, 2), a, b] for t, a, b in td],
        "prop": [[round(t - t0, 2), a, b] for t, a, b in pr],
        "pedal": [[round(t - t0, 2), a, b] for t, a, b in pd],
        "filt": [[round(t - t0, 2), round(y, 2)] for t, y in decimate(filt)],
        "params": p, "summary": text,
    }
    return PAGE.replace("/*DATA*/", json.dumps(data, separators=(",", ":")))


PAGE = r"""<!DOCTYPE html>
<html lang="en"><head><meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1">
<title>Torque and Power, today against proposed</title>
<style>
:root{--bg:#f5f6f3;--fg:#1c201e;--mut:#5d6460;--line:#d3d7d1;--card:#fff;
--a:#2f6bb0;--b:#c2502d;--c:#3b8a5a;--d:#8a6bb8;--z:#9aa19c}
@media (prefers-color-scheme:dark){:root{--bg:#141716;--fg:#e3e7e4;--mut:#9aa29d;--line:#2c322f;--card:#1c201e;--z:#5b625e}}
body{margin:0;background:var(--bg);color:var(--fg);font:14px system-ui,sans-serif}
main{max-width:1100px;margin:0 auto;padding:16px;display:grid;gap:14px}
h1{font-size:1.25rem;margin:0}.mut{color:var(--mut);font-size:.85rem}
.mfd{display:grid;grid-template-columns:repeat(auto-fit,minmax(120px,1fr));gap:8px}
.tile{background:var(--card);border:1px solid var(--line);border-radius:8px;padding:8px 10px}
.tile .k{font-size:.75rem;color:var(--mut)}.tile .v{font:600 1.9rem ui-monospace,monospace;font-variant-numeric:tabular-nums}
.tile.today .v{color:var(--b)}.tile.prop .v{color:var(--a)}
.ctl{display:flex;flex-wrap:wrap;gap:8px;align-items:center}
button,select{font:inherit;padding:5px 10px;border:1px solid var(--line);background:var(--card);color:var(--fg);border-radius:5px}
input[type=range]{flex:1 1 300px}
canvas{width:100%;display:block;background:var(--card);border:1px solid var(--line);border-radius:8px}
pre{background:var(--card);border:1px solid var(--line);border-radius:8px;padding:10px;overflow-x:auto;font-size:.8rem;margin:0}
.lg span{display:inline-block;margin-right:12px}.lg i{display:inline-block;width:14px;height:3px;vertical-align:middle;margin-right:4px}
</style></head><body><main>
<header><h1>Torque and Power — today against proposed</h1>
<div class="mut" id="sub"></div></header>
<section class="mfd">
 <div class="tile"><div class="k">Speed km/h</div><div class="v" id="vS">–</div></div>
 <div class="tile"><div class="k">RPM</div><div class="v" id="vR">–</div></div>
 <div class="tile today"><div class="k">Pedal % — raw</div><div class="v" id="vP">–</div></div>
 <div class="tile prop"><div class="k">Pedal % — shown</div><div class="v" id="vP1">–</div></div>
 <div class="tile today"><div class="k">Torque Nm — today</div><div class="v" id="vT0">–</div></div>
 <div class="tile prop"><div class="k">Torque Nm — proposed</div><div class="v" id="vT1">–</div></div>
 <div class="tile today"><div class="k">Power kW — today</div><div class="v" id="vW0">–</div></div>
 <div class="tile prop"><div class="k">Power kW — proposed</div><div class="v" id="vW1">–</div></div>
</section>
<div class="ctl"><button id="play">▶ Play</button>
<select id="rate"><option value="1">1×</option><option value="2">2×</option><option value="5">5×</option><option value="10">10×</option></select>
<input type="range" id="pos" min="0" max="1000" value="0"><span id="tm" class="mut"></span></div>
<div class="lg mut"><span><i style="background:var(--b)"></i>today (as sent; the pedal raw)</span><span><i style="background:var(--a)"></i>proposed (as shown)</span><span><i style="background:var(--d)"></i>proposed, filtered</span><span><i style="background:var(--c)"></i>speed / rpm / b7</span><span><i style="background:var(--z)"></i>brake, fuel cut (shaded)</span></div>
<canvas id="cv"></canvas>
<pre id="sum"></pre>
<p class="mut">Click or drag on the traces to move the cursor. The engine-braking figure is the ECU's b7 under the drag line; the real braking torque of a closed throttle is likely larger and has not been measured.</p>
</main>
<script>
const D=/*DATA*/;
const $=id=>document.getElementById(id);
const raw=D.raw, T=raw[raw.length-1][0];
$('sub').textContent=`${D.name}, from ${D.start} s, ${Math.round(T)} s · proposed: tau ${D.params.tau_up}/${D.params.tau_down} s, every ${D.params.publish_ms} ms, idle fade ${D.params.idle_lo}–${D.params.idle_hi} rpm, hysteresis ${D.params.hyst}, pedal rest after ${D.params.rest_ms} ms; pedal band 0–${D.params.pedal_band} % in ${D.params.pedal_band_s} s, then ${D.params.pedal_fast} %/s; negative ${D.params.negative}`;
$('sum').textContent=D.summary;
function at(arr,t){let lo=0,hi=arr.length-1;if(t<arr[0][0])return null;while(lo<hi){const m=(lo+hi+1)>>1;if(arr[m][0]<=t)lo=m;else hi=m-1}return arr[lo]}
const cv=$('cv'),cx=cv.getContext('2d');
const panes=[
 {h:90,lab:'speed km/h',lines:[{a:raw,i:1,c:'--c'}],shade:true},
 {h:80,lab:'rpm',lines:[{a:raw,i:3,c:'--c'}]},
 {h:90,lab:'pedal % (raw · shown)',lines:[{a:D.pedal,i:1,c:'--b',step:true},{a:D.pedal,i:2,c:'--a',step:true}]},
 {h:90,lab:'b7 · drag line',lines:[{a:raw,i:5,c:'--c'},{a:raw,i:6,c:'--z'}]},
 {h:150,lab:'Torque Nm',lines:[{a:D.today,i:1,c:'--b',step:true},{a:D.filt,i:1,c:'--d'},{a:D.prop,i:1,c:'--a',step:true}],zero:true},
 {h:120,lab:'Power kW',lines:[{a:D.today,i:2,c:'--b',step:true},{a:D.prop,i:2,c:'--a',step:true}],zero:true},
];
let cur=0,W=0,H=0;const L=58,R=10,G=10;
function css(v){return getComputedStyle(document.documentElement).getPropertyValue(v).trim()}
function size(){const dpr=window.devicePixelRatio||1;W=cv.clientWidth;H=panes.reduce((s,p)=>s+p.h+G,0);cv.style.height=H+'px';cv.width=W*dpr;cv.height=H*dpr;cx.setTransform(dpr,0,0,dpr,0,0);for(const p of panes){let lo=Infinity,hi=-Infinity;for(const l of p.lines)for(const r of l.a){lo=Math.min(lo,r[l.i]);hi=Math.max(hi,r[l.i])}if(p.zero){lo=Math.min(lo,0);hi=Math.max(hi,0)}if(hi===lo)hi=lo+1;const pad=(hi-lo)*0.06;p.lo=lo-pad;p.hi=hi+pad}draw()}
const X=t=>L+(W-L-R)*t/T;
function draw(){cx.clearRect(0,0,W,H);let y0=0;cx.font='11px system-ui';
 for(const p of panes){const Y=v=>y0+p.h-(v-p.lo)/(p.hi-p.lo)*p.h;
  cx.strokeStyle=css('--line');cx.strokeRect(L,y0,W-L-R,p.h);
  if(p.shade){for(const [k,col] of [[2,'rgba(200,60,40,.18)'],[7,'rgba(60,120,200,.15)']]){cx.fillStyle=col;let s=null;for(const r of raw){if(r[k]&&s===null)s=r[0];if(!r[k]&&s!==null){cx.fillRect(X(s),y0+(k==2?0:p.h/2),X(r[0])-X(s),p.h/2);s=null}}}}
  if(p.zero&&p.lo<0){cx.strokeStyle=css('--z');cx.setLineDash([3,3]);cx.beginPath();cx.moveTo(L,Y(0));cx.lineTo(W-R,Y(0));cx.stroke();cx.setLineDash([])}
  for(const l of p.lines){cx.strokeStyle=css(l.c);cx.lineWidth=l.step?1.6:1.2;cx.beginPath();let first=true,py=0;for(const r of l.a){const x=X(r[0]),y=Y(r[l.i]);if(first){cx.moveTo(x,y);first=false}else{if(l.step)cx.lineTo(x,py);cx.lineTo(x,y)}py=y}cx.stroke()}
  cx.fillStyle=css('--mut');cx.textAlign='right';cx.fillText(Math.round(p.hi),L-4,y0+10);cx.fillText(Math.round(p.lo),L-4,y0+p.h-2);
  cx.textAlign='left';cx.fillText(p.lab,L+4,y0+12);y0+=p.h+G}
 cx.strokeStyle=css('--fg');cx.lineWidth=1;cx.beginPath();cx.moveTo(X(cur),0);cx.lineTo(X(cur),H);cx.stroke();show()}
function show(){const r=at(raw,cur)||raw[0],a=at(D.today,cur),b=at(D.prop,cur);
 $('vS').textContent=r[1].toFixed(0);$('vR').textContent=r[3];const pp=at(D.pedal,cur);$('vP').textContent=pp?pp[1]:'–';$('vP1').textContent=pp?pp[2]:'–';
 $('vT0').textContent=a?a[1].toFixed(1):'–';$('vW0').textContent=a?a[2].toFixed(1):'–';
 $('vT1').textContent=b?b[1]:'–';$('vW1').textContent=b?b[2]:'–';
 $('tm').textContent=cur.toFixed(1)+' s';$('pos').value=Math.round(cur/T*1000)}
let playing=false,last=0;
function tick(ts){if(!playing)return;if(last)cur+=(ts-last)/1000*(+$('rate').value);last=ts;if(cur>=T){cur=T;playing=false;$('play').textContent='▶ Play'}draw();if(playing)requestAnimationFrame(tick)}
$('play').onclick=()=>{playing=!playing;$('play').textContent=playing?'❚❚ Pause':'▶ Play';last=0;if(cur>=T)cur=0;if(playing)requestAnimationFrame(tick)};
$('pos').oninput=e=>{cur=e.target.value/1000*T;draw()};
function seek(e){const b=cv.getBoundingClientRect();cur=Math.min(T,Math.max(0,(e.clientX-b.left-L)/(W-L-R)*T));draw()}
cv.addEventListener('pointerdown',e=>{seek(e);cv.setPointerCapture(e.pointerId)});cv.addEventListener('pointermove',e=>{if(e.buttons)seek(e)});
window.addEventListener('resize',size);size();
</script></body></html>
"""


def main(argv=None) -> int:
    ap = argparse.ArgumentParser(description=__doc__.split("\n\n")[0])
    ap.add_argument("file")
    ap.add_argument("--start", type=float, help="seconds from the log's start")
    ap.add_argument("--seconds", type=float, default=300.0)
    ap.add_argument("--auto", action="store_true", help="the window with most gate flips")
    ap.add_argument("--out", help="the page to write (HTML)")
    ap.add_argument("--summary", action="store_true", help="print the figures")
    ap.add_argument("--tau-up", type=float, default=DEFAULTS["tau_up"], help="s, rising")
    ap.add_argument("--tau-down", type=float, default=DEFAULTS["tau_down"], help="s, falling")
    ap.add_argument("--publish-ms", type=int, default=DEFAULTS["publish_ms"])
    ap.add_argument("--idle-lo", type=float, default=DEFAULTS["idle_lo"], help="rpm, pedal at rest: zero below")
    ap.add_argument("--idle-hi", type=float, default=DEFAULTS["idle_hi"], help="rpm, pedal at rest: full above")
    ap.add_argument("--hyst", type=float, default=DEFAULTS["hyst"], help="Nm / kW the value must leave the shown one by")
    ap.add_argument("--rest-ms", type=float, default=DEFAULTS["rest_ms"], help="ms the pedal must stay at rest to count")
    ap.add_argument("--pedal-band", type=float, default=DEFAULTS["pedal_band"], help="%%, the band crossed slowly")
    ap.add_argument("--pedal-band-s", type=float, default=DEFAULTS["pedal_band_s"], help="s to cross it")
    ap.add_argument("--pedal-fast", type=float, default=DEFAULTS["pedal_fast"], help="%%/s above it")
    ap.add_argument("--pedal-ms", type=int, default=DEFAULTS["pedal_ms"], help="the pedal's publish period")
    ap.add_argument("--no-negative", dest="negative", action="store_false", help="no engine braking: clamp at zero")
    a = ap.parse_args(argv)

    samples = load(a.file)
    start = auto_start(samples, a.seconds) if a.auto or a.start is None else a.start
    seg = window(samples, start, a.seconds)
    if len(seg) < 100:
        raise SystemExit("the window holds too little of 0x280")
    p = dict(tau_up=a.tau_up, tau_down=a.tau_down, publish_ms=a.publish_ms,
             idle_lo=a.idle_lo, idle_hi=a.idle_hi, hyst=a.hyst, negative=a.negative,
             rest_ms=a.rest_ms, pedal_band=a.pedal_band, pedal_band_s=a.pedal_band_s,
             pedal_fast=a.pedal_fast, pedal_ms=a.pedal_ms)
    td = today(seg)
    pr, filt = proposed(seg, p)
    pd = pedal_shown(seg, p)
    text = summary(seg, td, pr, pd, p)
    if a.summary or not a.out:
        print(f"{os.path.basename(a.file)} from {start:.0f} s")
        print(text)
    if a.out:
        with open(a.out, "w", encoding="utf-8") as fh:
            fh.write(page(a.file, seg, td, pr, filt, pd, p, text))
        print(f"wrote {a.out}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
