"""Read-only reproduction of A008 at 2770549.

From the repository root, run
    python3 -I docs/audit/engine-health/A008.py [path-to-original-V04]
The optional original provides the cap and throttle tables and selectors.
"""
import argparse
from collections import Counter
import csv
import hashlib
import math
from pathlib import Path
from statistics import median, pstdev
import sys

sys.path[:0] = [str(Path(d).resolve()) for d in ("tools", "ecu")]
import altfactor as af
import changecheck as cc
import cutscan
import loadaxis as la
import m59img
import weakcontext as wc

VCDS = Path("test/fixtures/vcds")
DRIVE81 = "fuel134-adv8-014-033-003-2"


def log(label):
    return str(VCDS / ("vcds-" + label + ".csv"))


def lambda_windows():
    """A007 stop starts on the bus and offsets from VCDS to the bus."""
    for label, start, offset in (("fuel134-014-033-003", 2590.510, 50.55),
                                 (DRIVE81, 1770.316, 144.55)):
        data = cutscan.read_vcds(log(label))["033"]
        stop = start - offset
        pts = [(t - stop, float(f[0])) for t, f in data if 0 <= t - stop < 1500]
        # Detrend once over the 25 minutes, keeping the same edges for all summaries.
        det = wc.detrended(pts, span=5.0)
        print(label, "start_s end_s n raw_sd detrended_sd low_count")
        for lo, hi in [(0, 1500)] + [(t, t + 300) for t in range(0, 1500, 300)]:
            x = [v for t, v in pts if lo <= t < hi]
            y = [v for t, v in det if lo <= t < hi]
            print(lo, hi, len(x), pstdev(x), pstdev(y), sum(v <= -1 for v in y))


def scoring():
    with open("docs/engine-health/captures.csv", encoding="utf-8") as fh:
        rows = [r for r in csv.DictReader(fh) if int(r["cap"]) <= 81]
    for key, new in (("lambda_sd", "1.8"), ("weak3", "0"), ("weak23", "0")):
        # The event boundary keeps the hypothetical row out of the noise estimate.
        trial = rows + [{"cap": "83", "event_en": "hypothetical change", key: new}]
        got = cc.compare(trial, "83", key, base=["81"])
        cutoff = got["before"] - cc.Z_MOVED * math.sqrt(2) * cc.noise(rows, key)
        print(key, "threshold", cutoff, "trial", new, got["z"], cc.outcome(-1, got["z"]))


def stored_codes():
    for when in ("before", "after"):
        path = VCDS / f"vcds-loop1-006-003-faults-{when}.txt"
        lines = path.read_text(encoding="cp1250", errors="replace").splitlines()
        print(when, [line.split()[0] for line in lines if line.strip().startswith("P0")])


def load_checks(maps):
    for label in ("postfix-drive-003-014", DRIVE81):
        data = af.read(log(label))
        wot = [s for s in data if s.throttle >= 80 and 2500 <= s.rpm <= 5300]
        print(label, "wide", sum(af.clipped(s.load) for s in wot), len(wot))
        if maps is not None:
            window = [s for s in af.steady(data) if 1800 <= s.rpm <= 4500
                      and maps.in_window(s.rpm, s.throttle / af.THROTTLE_DEG)]
            print(label, "window", sum(af.clipped(s.load) for s in window), len(window))
    if maps is None:
        return
    # Use only group 003 for this comparison. September 25 lacks a load field.
    for label in ("knock-020-026-003", "sessionA-003-014-055", DRIVE81):
        data = [af.Sample(t, *map(float, f[:3]), None)
                for t, f in cutscan.read_vcds(log(label))["003"]]
        for title, seq in (("all", data), ("steady", af.steady(data))):
            sub = [s for s in seq if 1800 <= s.rpm <= 4500 and 20 <= s.throttle < 35]
            ratios = [af.a6_of(s.air, s.rpm) / maps.model(s.rpm, s.throttle / af.THROTTLE_DEG)
                      for s in sub]
            inside = sum(maps.in_window(s.rpm, s.throttle / af.THROTTLE_DEG) for s in sub)
            print(label, title, len(sub), median(ratios), "inside window", inside)


def loop1(maps):
    path = log("loop1-006-003")
    samples, other = la.read(path), af.read(path)
    counts, errors = Counter(), []
    for q, s in zip(samples, other, strict=True):
        if (q.rpm3, q.air, q.throttle, q.load) != (s.rpm, s.air, s.throttle, s.load):
            raise ValueError(f"Readers disagree on row at {q.t} seconds")
        vals, _ = la.solve(q)
        if len(vals) > 1:
            raise ValueError(f"Ambiguous inversion at {q.t} seconds")
        counts.update(vals)
        if maps is not None:
            estimates = [af.factor(s, maps) - la.c00d_of(q.alt) * la.d0d5(t) / 128**2
                         for t in la.t9a_of(q.iat)]
            errors.append((q.t, estimates, bool(vals)))
    print("006.4", set(q.alt for q in samples), "A6", sorted(counts.items()))
    print("A6 > 30", sum(v for k, v in counts.items() if k > 30),
          "kept", sum(counts.values()), "total", len(samples))
    print("median group delay", median(s.t - q.t for q, s in zip(samples, other)))
    if maps is None:
        return
    for kept in (False, True):
        selected = [e for t, e, ok in errors if ok or not kept]
        misses = sum(min(map(abs, e)) > 0.02 for e in selected)
        print("both candidates outside 0.02", misses, len(selected))
    for lo in range(0, 1500, 300):
        window = [e for t, e, ok in errors if lo <= t < lo + 300]
        print("median signed residual range", lo, *(median(f(e) for e in window) for f in (min, max)))


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("original", nargs="?", type=Path)
    path = parser.parse_args().original
    maps = None
    if path is not None:
        rom = path.read_bytes()
        if hashlib.sha256(rom).hexdigest() != m59img.ORIGINAL_SHA256:
            parser.error("Expected the original V04 image")
        maps = af.Maps.from_image(str(path))
        for group, field in ((3, 2), (2, 4), (14, 2), (6, 2), (2, 3)):
            sel = rom[0x81B6 + 4 * (group - 1) + field - 1]
            p = 0x087E + 2 * (sel - 1)
            addr = 0x20000 + int.from_bytes(rom[p:p + 2], "little")
            print(f"{group:03}.{field} selector {sel:02X} handler {addr:#x}")
    lambda_windows()
    scoring()
    stored_codes()
    load_checks(maps)
    loop1(maps)


if __name__ == "__main__":
    main()
