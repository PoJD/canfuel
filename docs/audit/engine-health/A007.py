"""Reproduce the A006 reply checks from the repository root, read only.

python3 -I docs/audit/engine-health/A007.py [--history] [--rom ORIGINAL]
Uses swingscan's command measure at 22c8cb2. No car connection or writes.
"""
import argparse
from bisect import bisect_left, bisect_right
from collections import Counter
import hashlib
from pathlib import Path
from statistics import median
import sys

sys.path.insert(0, str(Path("tools").resolve()))
import cutscan
import cylscan
import swingscan as sw
import weakcontext as wc

FIXTURES = Path("test/fixtures")
HISTORY = (58, 60, 63, 65, 69, 70, 72, 73, 74, 75)
WINDOW = 25 * 60


def capture(number):
    path, = FIXTURES.glob(f"{number}_*.txt")
    return wc.Capture(str(path))


def observations(cap, run, seconds=None):
    """Match cmd_command's calibration interval even when scoring only 25 min."""
    stop = run.T[run.cut.index(True)] if run.by_cut and any(run.cut) else run.T[-1]
    start = run.T[0]
    strokes = bisect_left(run.T, stop) - 1
    updates = [(t, q) for t, q in zip(cap.fuel.t, cap.fuel.v) if start <= t < stop]
    cmd = sw.Command(sw.events(updates, strokes)[1])
    if seconds is not None:
        if start + seconds > stop:
            raise ValueError("insufficient pre-mask exposure")
        stop = start + seconds
    for t, c, e, r, _ in cap.moments():
        if r is not run or t >= stop:
            continue
        v = cmd.change(t)
        if v is not None:
            yield t, c, sw.command_band(v), e


def add(counts, key, e):
    counts[key, "n"] += 1
    counts[key, "weak"] += e <= -cylscan.WEAK_RPM
    counts[key, "deep"] += e <= -15


def print_bands(counts, c):
    cells = []
    for band in range(3):
        key = c, band
        w, n, deep = (counts[key, k] for k in ("weak", "n", "deep"))
        cells.append(f"{w}/{n} = {1000*w/n:.3f} per 1000 ({deep} deep)")
    print("cylinder", c, *cells, sep=" | ")


def compare(number, coarse):
    cap = capture(number)
    run, = [r for r in cap.runs if r.by_cut]
    start = run.T[0]
    counts, strata, blocks = Counter(), Counter(), Counter()
    for t, c, band, e in observations(cap, run, WINDOW):
        add(counts, (c, band), e)
        if c == 3 and band == 0:
            b7 = cap.ch["b7"].at(t)
            add(strata, (int((t-start)//60), b7 <= 21), e)
            add(blocks, int((t-start)//300), e)
    print("drive", number, "start", start)
    for c in (3, 2):
        print_bands(counts, c)

    path = FIXTURES / "vcds" / sw.EXTRA_SESSIONS[str(number)][0]
    log = cutscan.read_vcds(str(path))
    off, rho = wc.trim(cap, wc._rpm_samples(log), coarse)
    if off is None or rho < wc.TRIM_MIN_R:
        raise ValueError("idle alignment failed")
    print("VCDS offset and rpm correlation", off, rho)
    for i in range(5):
        loads = [float(v[1]) for t, v in log["014"]
                 if 300*i <= t+off-start < 300*(i+1)]
        print("minute", 5*i, "014.2 median", median(loads), "above 26%",
              f"{sum(x > 26 for x in loads)}/{len(loads)}", "3 low",
              f"{blocks[i, 'weak']}/{blocks[i, 'n']}")
    if number == 79:
        # A moving sample in the first two rpm rows' interpolation range.
        t, fields = next((t, v) for t, v in log["014"] if abs(t-1284.20) < .001)
        data = cap.data["e"]
        j = bisect_right(data, t+off, key=lambda x: x[0]) - 1
        if j < 0 or t+off-data[j][0] > .1:
            raise ValueError("no aligned engine frame")
        print("VCDS time, rpm, load, CAN time, km/h",
              t, *fields[:2], data[j][0], data[j][3]/1000)
    return strata


def matched(x, y):
    """81 vs 79 in the low band, stratified by elapsed minute and b7."""
    u = v = 0.0
    for minute in range(25):
        for low_load in (True, False):
            key = minute, low_load
            a, b = x[key, "n"], y[key, "n"]
            if a and b:
                u += x[key, "weak"] * b / (a+b)
                v += y[key, "weak"] * a / (a+b)
    print("3 low, 81/79, Mantel-Haenszel", u/v)


def historical_run(number):
    cap = capture(number)
    run = max(cap.runs, key=lambda r: r.T[-1]-r.T[0])
    duration = run.T[-1]-run.T[0]
    counts = Counter()
    for _, c, band, e in observations(cap, run):
        if c == 3 or c in (1, 4):
            add(counts, ("3" if c == 3 else "1+4", band), e)
    print("longest named run", number, run.T[0], run.T[-1],
          "seconds", round(duration, 3), flush=True)
    return duration, counts


def history():
    # Keep one full run per drive, then test a continuous-duration filter.
    runs = [historical_run(n) for n in HISTORY]
    for minimum in (0, WINDOW):
        kept = [counts for duration, counts in runs if duration >= minimum]
        print("minimum seconds", minimum, "runs", len(kept))
        total = sum(kept, Counter())
        for c in ("3", "1+4"):
            print_bands(total, c)


def check_rom(path):
    sys.path.insert(0, str(Path("ecu").resolve()))
    import m59img
    import m96dis

    image = path.read_bytes()
    if hashlib.sha256(image).hexdigest() != m59img.ORIGINAL_SHA256:
        raise ValueError("expected the original image used by A006")

    def word(p):
        return int.from_bytes(image[p:p+2], "little")

    print(m96dis.decode(image, 0x2CDD6).text)
    for group, field in ((33, 1), (6, 2), (14, 2), (32, 2)):
        s = image[0x81B6 + 4*(group-1) + field-1]
        entry = 0x087E + 2*(s-1)
        target = 0x20000 + word(entry)
        print(f"{group:03}.{field} selector {s:02X} at {entry:04X} -> {target:05X}",
              f"(alternate base gives word {word(0x20000+entry):04X})")
    for addr in (0xA57F, 0xA5D3):
        rpm, load, _, _ = m59img.table(image, addr)
        print(hex(addr), [40*r for r in rpm[2][:2]], load[2])
    for pc in (0x2D90F, 0x13C7E, 0x13C83, 0x13C87):
        print(hex(pc), m96dis.decode(image, pc).text)
    curve = word(0x855A + 0x02E8)
    reg, n, axis, data = m59img.axis(image, curve)
    print("curve, register, axis, values", hex(curve), hex(reg),
          axis, list(image[data:data+n]))


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--history", action="store_true", help="read ten earlier captures")
    parser.add_argument("--rom", type=Path, help="owner's original image outside the checkout")
    args = parser.parse_args()
    if args.rom:
        check_rom(args.rom)
    matched(compare(81, 144.5), compare(79, 50.5))
    if args.history:
        history()
