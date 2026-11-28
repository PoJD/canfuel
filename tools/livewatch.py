#!/usr/bin/env python3
"""Read a capture while it is being written and print the car's state every minute.

**The MFD and the CAN capture are one or the other** (`CLAUDE.md`, *Sessions
at the car*): on a captured drive the display is out, so the driver has no oil
or coolant temperature, no `IdleHealth` and no `Misfires`. All of them are in
the capture already. This prints one line per interval -- the wall clock, oil,
coolant, engine speed, road speed, and at a standstill the stop's own figures
-- for Claude to relay to the driver by chat. Run it from the capture's start
to its end, every captured session (*the owner*, 12/11/2026).

At a standstill the line carries, from the moment the road speed last fell to
zero:

* **IdleHealth over the last window** -- `idledips.roughness()`'s mean step
  x 50, the scale `CLAUDE.md` fixes (*lower is calmer*). This is the figure
  to quote; the display's own value is an EWMA and lags it.
* **The EWMA index since the stop** -- `idledips.idle_index()`, the byte the
  converter would put on the bus for the same stretch.
* **Misfires** -- `idledips.misfires()`, the converter's estimate line for
  line: the events in the last minute of settled idle, the stop's total, and
  MisfAvg (events per minute of settled idle).
* **Each cylinder's share** -- `idledips.cylinder_blocks()`, the converter's
  0x605 line for line: the last finished block of the stop (512 strokes,
  about 19 s at a warm idle), each cylinder's share of a stroke against the
  four's mean in per cent, the weakest, and whether the strongest slot named
  them. Once a line, not once a block (*the owner*, 26/11/2026: so the driver
  knows whether cylinder 3's swell is on as the MFD would have shown it).

⚠ **These are the oracle's numbers over one stop, not the converter's over a
trip.** The converter clears its grade at a start, not at a stop, so a
display in the car would show something else over the same minute. Within a
stop the two are the same arithmetic.

⚠ **A standstill is the road speed at rest (`STANDSTILL_MMH`) by 0x1A0's validity rule**
(`idledips.series()`), so a car held on the brake in traffic starts a new
stop each time it creeps. That is what is wanted: a creep is not idle.

It only reads the file, never the serial port; closing it costs the
recording nothing. The whole file is re-read every interval (a few seconds
for an hour's capture), so its state is never remembered between polls.

Usage
-----

    python livewatch.py capture_z1.txt               # a line every 60 s
    python livewatch.py capture_z1.txt --every 30
    python livewatch.py capture_z1.txt --once        # one line and exit
    python livewatch.py capture_z1.txt --maf         # 8ah: time the meter unplugged
    python livewatch.py capture_z1.txt --maf --start-now   # the same, counting from now

``--maf`` -- not the default -- is for `docs/engine-health/plan.md` 8ah: the
air mass meter's plug pulled at a warm idle for two minutes. It follows the
file as it grows (it does not re-read it) and watches for the pull: **the
engine lamp** (0x480 b1 bit 3, the MIL of `canlog.STATES`) coming on, or **a
step that holds** in the injection time (0x288 b6) or the torque byte (0x280
b7) against their own median of the twenty seconds before. Whether the lamp
lights at once for an unplugged meter is not known for this ECU, and the
substitute air it uses may give a small step, so either sign starts the
clock; ``--start-now`` starts it at once (when the owner says "teď" and the
bus showed nothing). It then prints the time left every thirty seconds and
**PLUG BACK NOW** at two minutes, and afterwards notes the engine stopping
and starting again (the restart 8ah asks for). Times are this computer's
wall clock, read as the lines arrive: the adapter's own clock wraps every
minute (`canlog.TIMESTAMP_WRAP_MS`).
"""

from __future__ import annotations

import argparse
import collections
import datetime
import os
import sys
import time

import canlog
import idledips

WINDOW_S = 60.0   # the IdleHealth window; one minute, as the line is read
STANDSTILL_MMH = 100   # oilwatch.py's and src/config.h's: 0x1A0 reads 5 at rest


def stop_start(gated):
    """Seconds into the capture at which the current standstill began, or None
    if the car is moving (or the engine is off) at the end of the capture."""
    if not gated:
        return None
    start = None
    for t, rpm_q4, _thr, speed_mmh in gated:
        if speed_mmh <= STANDSTILL_MMH and rpm_q4 > 0:
            if start is None:
                start = t
        else:
            start = None
    return start


def status(rpm, oil, clt, gated, window_s=WINDOW_S):
    """The state at the end of the capture, as a dict. Times in capture seconds."""
    if not gated:
        return {}
    t_end = gated[-1][0]
    tail = rpm[-200:]
    out = {
        "t_end": t_end,
        "oil_c": oil[-1][1] if oil else None,
        "clt_c": clt[-1][1] if clt else None,
        "rpm": sum(v for _, v in tail) / len(tail) if tail else None,
        "speed_kmh": gated[-1][3] / 1000.0,
        "stop_s": None,
    }
    t0 = stop_start(gated)
    if t0 is None:
        return out
    mean, _, _, idle_s = idledips.roughness(gated, t_from=max(t0, t_end - window_s))
    _, counts_all, _, _ = idledips.roughness(gated, t_from=t0)
    wsum, total, idle_ms = idledips.misfires(gated, t_from=t0)
    avg = idledips.misf_avg(total, idle_ms)
    out.update({
        "stop_s": t_end - t0,
        "idle_health": mean * 50.0,
        "idle_window_s": idle_s,
        "ewma_index": idledips.idle_index(counts_all),
        "misf_window": wsum,
        "misf_total": total,
        "misf_avg": None if avg is None else avg / 10.0,
        "cyl": None,
    })
    blocks = idledips.cylinder_blocks(gated, t_from=t0)
    if blocks:
        t_blk, dev, weak, named = blocks[-1]
        out["cyl"] = {
            # 0x605's bytes are 0.5 % of a stroke, 128 the four's mean
            "share_pct": [(d - 128) * 0.5 for d in dev],
            "weak": weak,
            "named": named,
            "blocks": len(blocks),
            "age_s": t_end - t_blk,
        }
    return out


def fmt(s, clock):
    """One line for the chat."""
    if not s:
        return f"{clock}  no frames yet"
    def c(v):
        return "--" if v is None else f"{v:.0f} C"
    line = (f"{clock}  oil {c(s['oil_c'])}, coolant {c(s['clt_c'])}, "
            f"{s['rpm']:.0f} rpm, {s['speed_kmh']:.0f} km/h")
    if s["stop_s"] is None:
        return line + "  | driving"
    avg = "--" if s["misf_avg"] is None else f"{s['misf_avg']:.1f}"
    return (line + f"  | standing {s['stop_s'] / 60:.1f} min: "
            f"IdleHealth {s['idle_health']:.0f} (last {s['idle_window_s']:.0f} s idle), "
            f"EWMA {s['ewma_index']}, Misfires {s['misf_window']} "
            f"(stop {s['misf_total']}, MisfAvg {avg})" + fmt_cyl(s["cyl"]))


def fmt_cyl(cyl):
    """The cylinder part of the line: 0x605 as the display would show it."""
    if cyl is None:
        return "  | cylinders: no block yet"
    shares = " ".join(f"{i + 1}:{v:+.1f}%" for i, v in enumerate(cyl["share_pct"]))
    return (f"  | cylinders {shares}, weakest {cyl['weak']}"
            f"{'' if cyl['named'] else ' (not named)'}"
            f", block {cyl['blocks']} {cyl['age_s']:.0f} s ago")


def once(path, window_s=WINDOW_S):
    rpm, oil, clt, gated = idledips.series(path)
    s = status(rpm, oil, clt, gated, window_s)
    # The file is still being written, so its mtime is the last frame's wall
    # clock (to the half second the buffering costs; oilwatch.py measures it).
    clock = datetime.datetime.fromtimestamp(os.path.getmtime(path)).strftime("%H:%M:%S")
    return fmt(s, clock)


# --- --maf: the meter unplugged (plan.md 8ah) ---------------------------------

MAF_SECONDS = 120.0      # how long the plug stays off
BASE_S = 20.0            # the median the step is read against ...
BASE_GAP_S = 3.0         # ... ending this long before now, so the step is not in it
NOW_S = 2.0              # the median that is compared
STEP_B6 = 8              # bits of 0x288 b6, about 0.24 ms: a warm idle's b6
                         # scatters by one to two (refuted.md C2, 28/11)
STEP_B7 = 8              # counts of 0x280 b7, which sits at 19-27 at a warm idle
WARM_OIL_C = 80.0         # a warm idle: the warm-up's own fall is a step too
IDLE_RPM = (600.0, 1000.0)   # a standing idle, the pedal at rest (0x280 b0 bit 0)
HOLD_S = 3.0             # a step must hold this long, still standing, before it counts:
                         # moving off at idle on the clutch steps b6 and b7 a second or two
                         # before 0x288 shows the speed (47, 49, 54)
REPORT_S = 30.0


class _Windows:
    """One byte's samples in three moving windows -- the last NOW_S, a
    BASE_GAP_S gap, and the BASE_S before it -- with a histogram for the
    first and the last, so a median costs 256 steps whatever the rate."""

    def __init__(self):
        self.now, self.gap, self.base = (collections.deque() for _ in range(3))
        self.h_now, self.h_base = [0] * 256, [0] * 256

    def add(self, t, v):
        self.now.append((t, v)); self.h_now[v] += 1
        while self.now and self.now[0][0] < t - NOW_S:
            tt, vv = self.now.popleft(); self.h_now[vv] -= 1; self.gap.append((tt, vv))
        while self.gap and self.gap[0][0] < t - NOW_S - BASE_GAP_S:
            tt, vv = self.gap.popleft(); self.base.append((tt, vv)); self.h_base[vv] += 1
        while self.base and self.base[0][0] < t - NOW_S - BASE_GAP_S - BASE_S:
            tt, vv = self.base.popleft(); self.h_base[vv] -= 1

    @staticmethod
    def _median(h, n):
        k, acc = n // 2, 0
        for v, c in enumerate(h):
            acc += c
            if acc > k:
                return v
        return None

    def step(self, limit):
        nb, nn = len(self.base), len(self.now)
        if nb < 100 or nn < 20:
            return None
        b, n = self._median(self.h_base, nb), self._median(self.h_now, nn)
        return (b, n) if abs(n - b) >= limit else None


class MafWatch:
    """Fed (wall-clock seconds, Frame) as the frames arrive; returns the lines
    to print. Pure, so that a test can feed it frames with made-up times."""

    CHECK_S = 0.1

    def __init__(self, start_now_at=None):
        self.b6, self.b7 = _Windows(), _Windows()
        self.lamp = None
        self.t_pull = start_now_at
        self.why = "--start-now" if start_now_at is not None else None
        self.step_since = None
        self.done = False
        self.next_report = None if start_now_at is None else start_now_at + REPORT_S
        self.engine_on = None
        self.next_check = None
        self.standing = False
        self.oil = None
        self.ac = False
        self.running_since = None

    def feed(self, t, f):
        out = []
        d = f.data
        if f.can_id == 0x288 and len(d) >= 7:
            self.standing = d[3] == 0           # the ECU's road speed (can-decoding.md)
            self.ac = bool(d[2] & 0x08)         # the A/C's load is a step of its own
            self.b6.add(t, d[6])
        elif f.can_id == 0x280 and len(d) >= 8:
            rpm = (d[2] | d[3] << 8) / 4.0
            idle = (IDLE_RPM[0] <= rpm <= IDLE_RPM[1] and d[0] & 1 and self.standing
                    and self.oil is not None and self.oil >= WARM_OIL_C
                    and not self.ac)
            if not idle and self.t_pull is None:
                # off a standing idle (pedal, speed, revs): the medians start
                # again, or every arrival at a stop would read as a step
                self.b6, self.b7, self.step_since = _Windows(), _Windows(), None
            else:
                self.b7.add(t, d[7])
            on = rpm > 300.0
            if on and self.engine_on is not True:
                self.running_since = t
            elif not on:
                self.running_since = None
            if self.engine_on is not None and on != self.engine_on and self.t_pull is not None:
                out.append(f"{_clock(t)}  engine {'started' if on else 'stopped'}")
            self.engine_on = on
        elif f.can_id == 0x420 and len(d) >= 4:
            self.oil = canlog.oil_c(d[3])
        elif f.can_id == 0x480 and len(d) >= 2:
            lamp = bool(d[1] & 0x08)
            if self.lamp is not None and lamp != self.lamp:
                out.append(f"{_clock(t)}  engine lamp {'ON' if lamp else 'off'}")
                # the lamp's own check at ignition-on, and a stall, are not a pull
                if (lamp and self.t_pull is None and self.running_since is not None
                        and t - self.running_since >= 10.0):
                    self._pull(t, "the engine lamp", out)
            self.lamp = lamp
        if self.t_pull is None:
            if self.next_check is not None and t < self.next_check:
                return out
            self.next_check = t + self.CHECK_S
            s6 = self.b6.step(STEP_B6)
            s7 = self.b7.step(STEP_B7)
            if s6 or s7:
                if self.step_since is None:
                    self.step_since = t
                elif t - self.step_since >= HOLD_S:
                    why = (f"b6 {s6[0]} -> {s6[1]}" if s6 else f"b7 {s7[0]} -> {s7[1]}")
                    self._pull(self.step_since, "a step, " + why, out)
            else:
                self.step_since = None
        elif not self.done:
            left = MAF_SECONDS - (t - self.t_pull)
            if left <= 0:
                out.append(f"{_clock(t)}  >>> PLUG BACK NOW (two minutes since "
                           f"{_clock(self.t_pull)}) <<<")
                self.done = True
            elif t >= self.next_report:
                out.append(f"{_clock(t)}  {left:.0f} s left")
                self.next_report += REPORT_S
        return out

    def _pull(self, t, why, out):
        self.t_pull, self.why = t, why
        self.next_report = t + REPORT_S
        out.append(f"{_clock(t)}  METER OFF seen ({why}); plug back at "
                   f"{_clock(t + MAF_SECONDS)}")


def _clock(t):
    return datetime.datetime.fromtimestamp(t).strftime("%H:%M:%S")


def follow(path, poll_s=0.2, back_bytes=400_000):
    """(wall-clock seconds, Frame) for every frame written from about
    `back_bytes` before the end on -- so the medians have their past -- and
    then for every new one as it is written. Lines read before the end are
    stamped with the time they were read, which only matters for the medians'
    first twenty seconds."""
    while not os.path.exists(path):              # started before the capture
        time.sleep(poll_s)
    with open(path, "r", errors="replace") as fh:
        size = os.path.getsize(path)
        if size > back_bytes:
            fh.seek(size - back_bytes)
            fh.readline()                          # a partial line
        part = ""
        while True:
            chunk = fh.readline()
            if not chunk:
                time.sleep(poll_s)
                continue
            part += chunk
            if not part.endswith("\n"):
                continue
            line, part = part.strip(), ""
            try:
                f = canlog.parse_line(line) if line else None
            except canlog.LogFormatError:
                f = None
            if f is not None:
                yield time.time(), f


def watch_maf(path, start_now=False):
    w = MafWatch(start_now_at=time.time() if start_now else None)
    print(f"{time.strftime('%H:%M:%S')}  watching {path} for the meter's plug "
          f"(lamp, b6 step >= {STEP_B6}, b7 step >= {STEP_B7})"
          + ("; counting from now" if start_now else ""), flush=True)
    for t, f in follow(path):
        for line in w.feed(t, f):
            print(line, flush=True)


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    ap.add_argument("file", help="the capture usbtin_capture.py is writing")
    ap.add_argument("--every", type=float, default=60.0, help="seconds between lines")
    ap.add_argument("--window", type=float, default=WINDOW_S,
                    help="IdleHealth window in seconds")
    ap.add_argument("--once", action="store_true", help="one line and exit")
    ap.add_argument("--maf", action="store_true",
                    help="plan.md 8ah: time the meter's plug off for two minutes")
    ap.add_argument("--start-now", action="store_true",
                    help="with --maf: start the two minutes now")
    args = ap.parse_args(argv)
    if args.start_now and not args.maf:
        ap.error("--start-now goes with --maf")
    if args.maf:
        try:
            watch_maf(args.file, args.start_now)
        except KeyboardInterrupt:
            return 0
        return 0
    while True:
        try:
            print(once(args.file, args.window), flush=True)
        except (OSError, SystemExit, IndexError) as e:   # file not there yet
            print(f"{time.strftime('%H:%M:%S')}  not readable yet: {e}", flush=True)
        if args.once:
            return 0
        time.sleep(args.every)


if __name__ == "__main__":
    sys.exit(main())
