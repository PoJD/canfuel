#!/usr/bin/env python3
"""Run a log through the decoder and print what the converter would transmit.

This is the reference implementation, written in Python. It follows the same
table as src/decode.c and src/compute.c on purpose, so the two can be compared
directly:

    python tools/replay.py --host-build test/fixtures/02_idle_60s.txt

builds nothing itself but runs test/build/replay_host over the same log and
diffs the numbers. Any drift between the reference and the code that will
actually be flashed then shows up here rather than on the display.

Usage:
    python tools/replay.py test/fixtures/03_drive.txt
    python tools/replay.py --csv test/fixtures/07_accel.txt > out.csv
    python tools/replay.py --every 20 test/fixtures/06_trip_reset.txt
    python tools/replay.py --host-build test/fixtures/*.txt
"""

from __future__ import annotations

import argparse
import os
import subprocess
import sys
from dataclasses import dataclass, field
from pathlib import Path
from typing import Iterator, Optional

from canlog import Frame, oil_c, parse_file

# --- constants, mirroring src/config.h ------------------------------------

# THIS PERIOD IS FICTIONAL AND IS KNOWN TO BE. The ECU sends
# 0x480 every 10 ms and the adapter catches 18 to 26 in a hundred, unevenly
# (docs/firmware/can-decoding.md question 1). It survives here
# only to give the five oldest fixtures -- the ones recorded with no timestamps
# -- *a* clock, so the Python and C implementations can be diffed over them.
# Every duration, flow and distance derived from those five is invalid as a
# fact about the car; the fuel totals are not, because the counter is absolute.
# There is deliberately no counterpart in config.h.
PERIOD_0X480_MS = 49.5
FUELNOW_LH_BELOW_KMH = 4.0  # below this we send l/h, above it l/100 km
FUELNOW_CLAMP = 999         # 99.9 on the display
RANGE_DEFAULT_L100 = 9.0    # where the firmware's range basis opens
AVG_MIN_M = 100             # below this the average divides by nearly zero
# The flow window, four quarter-second buckets. See src/config.h: a gap longer
# than FLOW_WINDOW_MS throws the window away rather than averaging across it.
FLOW_WINDOW_MS = 1000.0
FLOW_BUCKET_MS = 250.0
FLOW_BUCKETS = 4
COUNTER_MODULO = 32768
# DIST_MIN_MMH in src/config.h. A standing car sends 0.005 km/h, not zero, and
# an integration exact enough to notice turns that into 83 mm a minute.
DIST_MIN_KMH = 0.1

# Speed validity gate in 0x1A0 byte 1. It is not an equality, it is a bit
# mask -- the reasoning is spelled out in docs/firmware/can-decoding.md.
SPEED_GATE_REQUIRED = 0x40   # this bit must be set
SPEED_GATE_FORBIDDEN = 0x03  # these mark the post-ignition init ramp


# --- decoding -------------------------------------------------------------

@dataclass
class Decoded:
    """Last known bus state. Mirrors the output of decode.c."""

    rpm: float = 0.0
    speed_kmh: float = 0.0
    speed_valid: bool = False
    clt_c: Optional[float] = None
    oil_c: Optional[float] = None
    tank_l: int = 0
    torque_ind_nm: float = 0.0
    throttle: int = 0
    fuel_counter: Optional[int] = None


def u16le(d: bytes, i: int) -> int:
    return d[i] | d[i + 1] << 8


def decode(frame: Frame, st: Decoded) -> None:
    """Fold one frame into the state. Extraction only, no fuel maths."""
    d = frame.data
    cid = frame.can_id

    if cid == 0x280 and len(d) >= 8:
        st.rpm = u16le(d, 2) * 0.25
        st.throttle = d[5]
        # 1.06 Nm/bit, measured off the full-throttle plateau against both
        # factory ratings -- src/config.h has the pulls. The drag line is held
        # in bytes and scaled by this, so the two must move together.
        st.torque_ind_nm = d[7] * 1.06

    elif cid == 0x1A0 and len(d) >= 4:
        # Byte 1 is a bit field, not a single value. Bit 0x40 means "speed is
        # valid", the low two bits mark the init ramp that runs for ~0.4 s
        # after ignition on and must be thrown away. Bits 0x08 and 0x10 do not
        # affect validity -- in 07_accel 0x48 is in fact the majority state.
        st.speed_valid = bool(d[1] & SPEED_GATE_REQUIRED) and not (d[1] & SPEED_GATE_FORBIDDEN)
        if st.speed_valid:
            st.speed_kmh = u16le(d, 2) * 0.005

    elif cid == 0x288 and len(d) >= 2:
        st.clt_c = None if d[1] == 0xFF else d[1] * 0.75 - 48.0

    elif cid == 0x420 and len(d) >= 4:
        st.oil_c = oil_c(d[3])   # raw - 60, src/decode.c's oil_c100()

    elif cid == 0x320 and len(d) >= 3:
        # Bit 7 is the reserve lamp and is deliberately not decoded, here or
        # in decode.c -- nothing consumes it.
        st.tank_l = d[2] & 0x7F

    elif cid == 0x480 and len(d) >= 4:
        # Bit 15 is a wrap flag, not data. The mask drops it; trap 3 in
        # docs/firmware/can-decoding.md is where that behaviour is recorded.
        st.fuel_counter = u16le(d, 2) & 0x7FFF


# --- computation ----------------------------------------------------------

@dataclass
class Compute:
    """Accumulators. Mirrors compute.c."""

    prev_counter: Optional[int] = None
    total_ul: int = 0
    total_mm: int = 0
    # The exact distance behind total_mm. compute.c gets the same effect by
    # carrying the remainder of its division by 3600 from one step to the next.
    _dist_mm: float = 0.0
    last_ms: Optional[float] = None
    flow_ul_s: float = 0.0
    restarts: int = 0
    _flow: list = field(
        default_factory=lambda: [[0.0, 0.0] for _ in range(FLOW_BUCKETS)])
    _flow_open: int = 0

    def on_counter(self, st: Decoded, now_ms: float) -> None:
        """A new counter reading. The result lands in self.total_ul.

        The trap this code exists for: the counter resets to zero when the
        ignition is switched off. Without restart detection the delta would
        jump by tens of thousands of microlitres out of nowhere.
        """
        c = st.fuel_counter
        if c is None:
            return

        restart = c == 0 or st.rpm == 0
        if restart or self.prev_counter is None:
            if restart and self.prev_counter is not None:
                self.restarts += 1
            self.prev_counter = c
            self.last_ms = now_ms
            if restart:
                # As compute.c does: the flow reads zero with the engine
                # stopped instead of freezing at whatever was burning when it
                # was switched off. 26_sessionA_warm_z1 is the first log to
                # end with the engine stopped and the ignition on, and the
                # twins disagreed there until this matched.
                self._flow = [[0.0, 0.0] for _ in range(FLOW_BUCKETS)]
                self._flow_open = 0
                self.flow_ul_s = 0.0
            return

        delta_ul = (c - self.prev_counter) % COUNTER_MODULO
        self.prev_counter = c

        dt_s = None
        if self.last_ms is not None and now_ms > self.last_ms:
            dt_s = (now_ms - self.last_ms) / 1000.0
        self.last_ms = now_ms

        self.total_ul += delta_ul
        if dt_s is None:
            return
        if dt_s * 1000.0 > FLOW_WINDOW_MS:
            # A gap longer than the whole window: what the buckets hold
            # describes a different situation entirely.
            self._flow = [[0.0, 0.0] for _ in range(FLOW_BUCKETS)]
            self._flow_open = 0
            self.flow_ul_s = 0.0
            return

        # Four quarter-second buckets, exactly as compute.c does it: the frame
        # goes into the open bucket, and when that bucket holds FLOW_BUCKET_MS
        # the four are averaged and the oldest is emptied to take its place.
        # This mirrors the firmware rather than the other way round -- the ring
        # of one slot per frame would divide twenty-six times a
        # second on a part where that costs 1,026 cycles a time.
        open_bucket = self._flow[self._flow_open]
        open_bucket[0] += delta_ul
        open_bucket[1] += dt_s * 1000.0
        if open_bucket[1] < FLOW_BUCKET_MS:
            return

        win_ul = sum(b[0] for b in self._flow)
        win_ms = sum(b[1] for b in self._flow)
        self.flow_ul_s = win_ul * 1000.0 / win_ms if win_ms else 0.0
        self._flow_open = (self._flow_open + 1) % FLOW_BUCKETS
        self._flow[self._flow_open] = [0.0, 0.0]

    def on_distance(self, st: Decoded, dt_s: float) -> None:
        """Accumulate first, truncate once.

        `total_mm += int(...)` is WRONG here: it throws away up to a
        millimetre on every interval -- the same fault the firmware had, where
        it was far worse: compute_tick() is called every millisecond in the
        car, so v * 1 ms / 3600 lost 6.4 % of the distance at 50 km/h and
        everything below 3.6 km/h. compute.c carries the remainder of its
        integer division into the next step; accumulating in floating point
        and truncating on read is the same thing done the easy way, and it is
        what keeps this reference comparable with the C.

        The speed gate is DIST_MIN_MMH: a stationary car sends 0.005 km/h.
        """
        if st.speed_valid and st.speed_kmh > DIST_MIN_KMH and dt_s > 0:
            self._dist_mm += st.speed_kmh / 3.6 * dt_s * 1000.0
            self.total_mm = int(self._dist_mm)

    # -- derived quantities ------------------------------------------------

    @property
    def flow_lh(self) -> float:
        return self.flow_ul_s * 3.6 / 1000.0

    @property
    def avg_l100(self) -> float:
        """A ratio of accumulators, not an average of instantaneous values --
        that way idling at a red light does not ruin the average.

        Below AVG_MIN_M it returns zero. Without that guard we divide by an
        almost-zero distance right after starting; on 06_trip_reset that gave
        21,395 l/100 km before the car had moved. The display would show a
        clamped 99.9.
        """
        if self.total_mm < AVG_MIN_M * 1000:
            return 0.0
        return (self.total_ul / 1000.0) / (self.total_mm / 1000.0) * 100.0

    def fuel_now(self, st: Decoded) -> tuple[float, str]:
        """Dual unit. A single threshold, no hysteresis."""
        if not st.speed_valid or st.speed_kmh < FUELNOW_LH_BELOW_KMH:
            return min(self.flow_lh, FUELNOW_CLAMP / 10.0), "l/h"
        l100 = self.flow_lh / st.speed_kmh * 100.0
        return min(l100, FUELNOW_CLAMP / 10.0), "l/100km"

    def range_km(self, st: Decoded) -> float:
        """A reference, and deliberately not a twin of compute_range_km().

        The firmware divides the DAMPED tank level by a first-order filter
        over completed kilometres; this divides the raw level by the trip
        average.  Neither difference has ever been modelled here and neither
        is in the --host-build diff, which compares the fuel counter, the
        restart count and the distance.  What is modelled is the rule the two
        do share: there is one basis, it is never zero, and the conservative
        default stands until the trip is long enough to have produced a
        consumption figure of its own -- which is also the rule
        compute_restore() seeds the filter by.
        """
        driven_mm = self.total_mm
        basis = self.avg_l100 if driven_mm >= 5_000_000 and self.avg_l100 > 0 \
            else RANGE_DEFAULT_L100
        return st.tank_l / basis * 100.0


# --- replaying ------------------------------------------------------------

def walk(frames: list) -> Iterator[tuple]:
    """Fold a whole log, yielding (now_ms, st, cp) at every 0x480 frame.

    **The rows are not evenly spaced**: the adapter catches 18 to 26 in a
    hundred of the frames, so a mean over rows or a window of N rows is not
    one over time -- use now_ms. A log without timestamps gets the made-up
    PERIOD_0X480_MS.

    The order inside the loop -- decode, then distance, then the counter --
    is the same one test/replay_core.h uses on the C side. Swapping the last
    two would integrate the previous speed over the current interval.
    """
    st = Decoded()
    cp = Compute()
    synthetic = all(f.ts_ms is None for f in frames)
    n480 = 0
    prev_ms = None

    for f in frames:
        if f.can_id == 0x480:
            now_ms = n480 * PERIOD_0X480_MS if synthetic else float(f.ts_ms)
            n480 += 1
        else:
            now_ms = None

        decode(f, st)

        if now_ms is None:
            continue

        if prev_ms is not None:
            cp.on_distance(st, (now_ms - prev_ms) / 1000.0)
        prev_ms = now_ms

        cp.on_counter(st, now_ms)
        yield now_ms, st, cp


def summarise(path: str, *, fix_doubled: bool = True) -> dict:
    """The same numbers test/build/replay_host prints, for comparing against."""
    frames = parse_file(path, fix_doubled=fix_doubled)
    first_ms = last_ms = 0.0
    rows = 0
    st = cp = None

    for now_ms, st, cp in walk(frames):
        if rows == 0:
            first_ms = now_ms
        last_ms = now_ms
        rows += 1

    if cp is None:
        return {"fuel_frames": 0, "total_ul": 0, "total_mm": 0,
                "restarts": 0, "flow_ul_s": 0, "span_ms": 0}

    result = {
        "fuel_frames": rows,
        "total_ul": cp.total_ul,
        "total_mm": cp.total_mm,
        "restarts": cp.restarts,
        "flow_ul_s": round(cp.flow_ul_s),
        "span_ms": round(last_ms - first_ms),
    }
    # Imported here rather than at the top: idledips imports canlog too, and
    # nothing else in this file needs it.
    import idledips
    result.update(idledips.firmware_summary(path))
    # 0x601's Torque, Power and pedal, frame by frame: torquesim's integer
    # twin of compute.c's torque_step(), folded as replay_core.h folds it.
    import torquesim
    result.update(torquesim.torque_summary(path))
    return result


def replay(path: str, *, csv: bool = False, every: int = 1, fix_doubled: bool = True):
    frames = parse_file(path, fix_doubled=fix_doubled)
    synthetic = all(f.ts_ms is None for f in frames)
    n480 = 0
    rows = 0
    cp = None

    header = ["t_s", "rpm", "km/h", "clt", "ul_s", "l/h", "FuelNow", "unit",
              "FuelAvg", "tank_l", "range_km", "total_ul", "total_m"]
    if csv:
        print(",".join(header))
    else:
        print(f"# {path}")
        print(f"# time {'estimated from the 0x480 period' if synthetic else 'from log timestamps'}")
        print("  " + "".join(h.rjust(10) for h in header))

    for now_ms, st, cp in walk(frames):
        n480 += 1
        rows += 1
        if rows % every:
            continue

        fn, unit = cp.fuel_now(st)
        vals = [
            f"{now_ms / 1000:.2f}", f"{st.rpm:.0f}", f"{st.speed_kmh:.1f}",
            "-" if st.clt_c is None else f"{st.clt_c:.1f}",
            f"{cp.flow_ul_s:.0f}", f"{cp.flow_lh:.2f}", f"{fn:.1f}", unit,
            f"{cp.avg_l100:.1f}", f"{st.tank_l}", f"{cp.range_km(st):.0f}",
            f"{cp.total_ul}", f"{cp.total_mm / 1000:.0f}",
        ]
        print(",".join(vals) if csv else "  " + "".join(v.rjust(10) for v in vals))

    if not csv and cp is not None:
        span_s = (n480 - 1) * (PERIOD_0X480_MS / 1000 if synthetic else 0)
        if not synthetic:
            stamped = [f.ts_ms for f in frames if f.can_id == 0x480]
            span_s = (stamped[-1] - stamped[0]) / 1000.0
        print(f"# total {cp.total_ul} ul over {span_s:.2f} s "
              f"-> {cp.total_ul / span_s:.0f} ul/s = {cp.total_ul / span_s * 3.6 / 1000:.2f} l/h")
        print(f"# distance {cp.total_mm / 1000:.0f} m, average {cp.avg_l100:.2f} l/100 km, "
              f"restarts detected: {cp.restarts}")


# --- comparing against the C core -----------------------------------------

# How far the C core may differ from this file, per field.
#
# The counter arithmetic is pure integer on both sides, so the fuel total and
# the restart count have to agree exactly -- a difference there is a bug, not
# a rounding artefact.
#
# Distance is the one place the two genuinely do different arithmetic: this
# file integrates in floating point over a 49.5 ms step, while the firmware
# works in whole milliseconds because that is what its timer gives it. Over a
# 54 m log that is worth about 7 mm.
TOLERANCE = {
    "total_ul":  (0, 0.0),      # (absolute, relative)
    "restarts":  (0, 0.0),
    "fuel_frames": (0, 0.0),
    "total_mm":  (100, 0.001),
    "flow_ul_s": (2, 0.01),
    "span_ms":   (100, 0.001),
    # The health frame, 0x604. EXACT: both sides are integer arithmetic over
    # the same samples on the same clock, so there is nothing to round.
    # tools/idledips.py is the oracle here, not this file.
    "idle_rough":  (0, 0.0),
    "idle_steps":  (0, 0.0),
    "idle_ms":     (0, 0.0),
    "idle_health": (0, 0.0),
    # The drive's warm idle, 0x609, the whole log.
    "drv_idle_s":   (0, 0.0),
    "drv_health":   (0, 0.0),
    # The ECU's own frames, 0x6B4 to 0x6B6, into 0x604 to 0x609 (a capture
    # with the older 0x6B0 made into them, idledips.reframed()):
    # idledips.tel_summary(), a hash of every figure after every close of a
    # second and of a tenth -- IdleHealth's byte of every second with them --
    # so one difference anywhere is a mismatch.
    "tel_hash":     (0, 0.0),
    "tel_seconds":  (0, 0.0),
    "tel_lost":     (0, 0.0),
    "tel_knocks":   (0, 0.0),
    "tel_drv_ret":  (0, 0.0),
    "tel_drv_cyl":  (0, 0.0),
    "drv_misf":     (0, 0.0),
    "drv_misf_all": (0, 0.0),
    "drv_weak_cyl": (0, 0.0),
    "drv_weak_by":  (0, 0.0),
    # The idle's air learnt, a digit of Learn (8.0), at the end; every second
    # of it is in tel_hash.
    "air_learnt":   (0, 0.0),
    # 0x601 after every 0x280 (torquesim.torque_summary()): a hash of the
    # whole stream, so one frame's difference anywhere in a log is a mismatch.
    "tq_hash":      (0, 0.0),
    "tq_moves":     (0, 0.0),
    "tq_min":       (0, 0.0),
    "tq_max":       (0, 0.0),
    "kw_min":       (0, 0.0),
    "kw_max":       (0, 0.0),
    "pedal_max":    (0, 0.0),
}


def find_host_build(explicit: Optional[str] = None) -> Optional[Path]:
    """Locate the binary built by 'make -C test replay-host'."""
    if explicit:
        return Path(explicit)
    root = Path(__file__).resolve().parent.parent
    for name in ("replay_host", "replay_host.exe"):
        candidate = root / "test" / "build" / name
        if candidate.exists():
            return candidate
    return None


def run_host_build(exe: Path, path: str) -> dict:
    out = subprocess.run([str(exe), path], capture_output=True, text=True,
                         check=True).stdout
    result = {}
    for line in out.splitlines():
        if "=" not in line:
            continue
        key, _, value = line.partition("=")
        try:
            result[key] = int(value)
        except ValueError:
            result[key] = value
    return result


def compare_with_host(paths, exe: Optional[str] = None) -> int:
    """Diff this decoder against the C core over the same logs.

    Returns a process exit code: zero when every field is inside tolerance.
    """
    binary = find_host_build(exe)
    if binary is None:
        print("no host build found -- run:  make -C test replay-host", file=sys.stderr)
        return 2

    print(f"# host build: {binary}")
    bad = 0

    for path in paths:
        mine = summarise(path)
        theirs = run_host_build(binary, path)

        print(f"\n{path}")
        print(f"  {'field':<14}{'python':>12}{'C':>12}{'diff':>10}")
        for key in TOLERANCE:
            if key not in theirs:
                continue
            a, b = mine[key], theirs[key]
            abs_tol, rel_tol = TOLERANCE[key]
            limit = max(abs_tol, abs(a) * rel_tol)
            ok = abs(a - b) <= limit
            bad += 0 if ok else 1
            print(f"  {key:<14}{a:>12}{b:>12}{b - a:>10}  {'' if ok else '<-- MISMATCH'}")

    print()
    if bad:
        print(f"{bad} field(s) outside tolerance", file=sys.stderr)
        return 1
    print("python and the C core agree on every field")
    return 0


def main(argv=None) -> int:
    ap = argparse.ArgumentParser(description="Replay a log through the reference decoder.")
    ap.add_argument("files", nargs="+")
    ap.add_argument("--csv", action="store_true")
    ap.add_argument("--every", type=int, default=1, help="print only every Nth row")
    ap.add_argument("--no-fix-doubled", action="store_true",
                    help="leave a doubled file as it is (see fixtures/README.md)")
    ap.add_argument("--host-build", action="store_true",
                    help="diff this decoder against the C core in test/build/replay_host")
    ap.add_argument("--host-build-exe", metavar="PATH",
                    help="use this binary instead of looking for it")
    args = ap.parse_args(argv)

    if args.host_build or args.host_build_exe:
        return compare_with_host(args.files, args.host_build_exe)

    for path in args.files:
        replay(path, csv=args.csv, every=max(1, args.every),
               fix_doubled=not args.no_fix_doubled)
    return 0


if __name__ == "__main__":
    sys.exit(main())
