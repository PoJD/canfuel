#!/usr/bin/env python3
"""The display's drive summaries, drive by drive -- the many drives between captures.

docs/engine-health/plan.md, *After a change*. Written 29/11/2026 at the
owner's request: one captured drive after a change shows only a move
larger than the spread between drives; the MFD shows every drive's summary
(0x606: `DrvHealth`, `DrvMisf`, `DrvWeak`, `DrvIdleMin`; 0x607 the drive
before), and the owner photographs it after each drive into a shared album
of its own. Ten drives on each side of a change read a move about three
times smaller than one capture can.

The display's pages (the owner's photographs of 26/11): **summary** --
DrvHealth, PrvHealth, DrvMisf, PrvMisf, DrvWeak, PrvWeak; **live** --
IdleHealth, Misfires, Cyl3, CylWeak, OilTemp, DrvIdleMin; **cylinders** --
Cyl1-4, IdleHealth, CylNamed. The small figures in a tile's corner are the
display's own minimum and maximum, not read.

``fetch URL --out DIR``
    The album's photos not yet in `DATA`, downloaded into DIR (the
    scratchpad, never the repository: the album is the owner's), each
    named by the local time it was taken. **The album's link is not kept in
    the repository**: it is the owner's, like the repairs' album.
``add --time T --drv-health H --drv-misf M --drv-weak W --drv-min N [...]``
    One drive's row into `DATA`, read off the photographs by the session;
    a figure that does not read is left out, never guessed. Replaces a row
    of the same time.
``compare [--at YYYY-MM-DD[THH:MM]]``
    Drives before the moment against drives after it (by default the last
    change of docs/engine-health/captures.csv): the median of each figure,
    how many drives, and the shift in the figure's own drive-to-drive
    noise, as changecheck.py reads a capture. Drives with fewer than
    `MIN_IDLE_MIN` minutes of warm idle are left out: their figures rest on
    too little.

    python displaylog.py fetch "$ALBUM" --out SCRATCH
    python displaylog.py add --time "2026-11-26 06:05" --drv-health 53 --drv-misf 3.1 --drv-weak -7.0 --drv-min 25.5 --weak-cyl 3
    python displaylog.py compare
"""
from __future__ import annotations

import argparse
import csv
import datetime
import json
import math
import os
import re
import statistics
import sys
import urllib.request

HERE = os.path.dirname(os.path.abspath(__file__))
DATA = os.path.join(HERE, "..", "docs", "engine-health", "display.csv")
CAPTURES = os.path.join(HERE, "..", "docs", "engine-health", "captures.csv")
FIELDS = ("time", "drv_min", "drv_health", "drv_misf", "drv_weak", "weak_cyl",
          "prv_health", "prv_misf", "prv_weak", "note")
#: The figures compared: (key, label, better: -1 lower, +1 higher).
FIGURES = (("drv_health", "DrvHealth", -1), ("drv_misf", "DrvMisf", -1),
           ("drv_weak", "DrvWeak, the weakest cylinder %", 1))
#: A drive is compared only with this much warm idle in it.
MIN_IDLE_MIN = 5.0
#: A shift of this many of the noise is a move (as changecheck.Z_MOVED).
Z_MOVED = 2.0
NOISE_PAIRS = 5
#: The album's local time: the photographs carry their own offset.
DS1 = re.compile(r"AF_initDataCallback\(\{key: 'ds:1'.*?data:(.*?), sideChannel", re.S)


# --- the album ------------------------------------------------------------------

def album_items(html):
    """[(local time 'YYYY-MM-DD HH:MM:SS', image url)] from the share page's
    first block (the first 300 items; the display's album is short)."""
    m = DS1.search(html)
    if not m:
        raise SystemExit("the album page holds no item block")
    out = []
    for it in json.loads(m.group(1))[1] or []:
        try:
            url, taken, tz = it[1][0], int(it[2]), int(it[4] or 0)
        except (IndexError, TypeError, ValueError):
            continue
        t = datetime.datetime.fromtimestamp((taken + tz) / 1000.0,
                                            datetime.timezone.utc)
        out.append((t.strftime("%Y-%m-%d %H:%M:%S"), url))
    return sorted(out)


def fetch(url, out_dir, rows):
    """Download the photos taken after the last drive in `rows`; returns
    [(time, path)]."""
    with urllib.request.urlopen(url, timeout=60) as r:
        html = r.read().decode("utf-8", "replace")
    last = max((r["time"] for r in rows), default="")
    os.makedirs(out_dir, exist_ok=True)
    got = []
    for t, img in album_items(html):
        if t[:16] <= last:
            continue
        path = os.path.join(out_dir, t.replace(":", "").replace(" ", "_") + ".jpg")
        with urllib.request.urlopen(img + "=w1600-h1600", timeout=60) as r, \
                open(path, "wb") as fh:
            fh.write(r.read())
        got.append((t, path))
    return got


# --- the data ---------------------------------------------------------------------

def load(path=DATA):
    if not os.path.exists(path):
        return []
    with open(path, newline="", encoding="utf-8") as fh:
        return list(csv.DictReader(fh))


def save(rows, path=DATA):
    with open(path, "w", newline="", encoding="utf-8") as fh:
        w = csv.DictWriter(fh, FIELDS, lineterminator="\n", extrasaction="ignore")
        w.writeheader()
        for r in sorted(rows, key=lambda r: r["time"]):
            w.writerow({k: r.get(k, "") for k in FIELDS})


def value(row, key):
    try:
        return float(row.get(key, ""))
    except ValueError:
        return None


def noise(rows, key):
    """One drive's spread: 1.4826 x the median absolute difference of drives
    one after the other, over root two; None with too few."""
    v = [value(r, key) for r in rows if (value(r, "drv_min") or 0) >= MIN_IDLE_MIN]
    v = [x for x in v if x is not None]
    d = [abs(b - a) for a, b in zip(v, v[1:])]
    if len(d) < NOISE_PAIRS:
        return None
    sd = 1.4826 * statistics.median(d) / math.sqrt(2.0)
    return sd or None


def compare(rows, at):
    """{key: (before median, n, after median, n, shift in noise or None)}."""
    rows = sorted(rows, key=lambda r: r["time"])
    use = [r for r in rows if (value(r, "drv_min") or 0) >= MIN_IDLE_MIN]
    out = {}
    for key, _, _ in FIGURES:
        b = [value(r, key) for r in use if r["time"] < at]
        a = [value(r, key) for r in use if r["time"] >= at]
        b = [x for x in b if x is not None]
        a = [x for x in a if x is not None]
        if not b or not a:
            out[key] = (statistics.median(b) if b else None, len(b),
                        statistics.median(a) if a else None, len(a), None)
            continue
        sd = noise(rows, key)
        z = None
        if sd:
            z = ((sum(a) / len(a) - sum(b) / len(b))
                 / (sd * math.sqrt(1.0 / len(a) + 1.0 / len(b))))
        out[key] = (statistics.median(b), len(b), statistics.median(a), len(a), z)
    return out


def last_change(path=CAPTURES):
    """The date of the last capture that comes first after a change."""
    if not os.path.exists(path):
        return None
    with open(path, newline="", encoding="utf-8") as fh:
        rows = [r for r in csv.DictReader(fh) if r.get("event_en") and r.get("date")]
    return max((r["date"] for r in rows), default=None)


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__.split("\n\n")[0])
    sub = ap.add_subparsers(dest="cmd", required=True)
    f = sub.add_parser("fetch")
    f.add_argument("url")
    f.add_argument("--out", required=True)
    a = sub.add_parser("add")
    a.add_argument("--time", required=True, help="YYYY-MM-DD HH:MM, local")
    for k in FIELDS[1:-1]:
        a.add_argument("--" + k.replace("_", "-"), type=float)
    a.add_argument("--note", default="")
    c = sub.add_parser("compare")
    c.add_argument("--at", help="YYYY-MM-DD[THH:MM]; the last change by default")
    args = ap.parse_args(argv)
    rows = load()
    if args.cmd == "fetch":
        for t, p in fetch(args.url, args.out, rows):
            print(f"{t}  {p}")
        return 0
    if args.cmd == "add":
        t = args.time[:16]
        rec = {"time": t, "note": args.note}
        for k in FIELDS[1:-1]:
            v = getattr(args, k)
            rec[k] = "" if v is None else (f"{v:g}")
        rows = [r for r in rows if r["time"] != t] + [rec]
        save(rows)
        return 0
    at = (args.at or last_change() or "").replace("T", " ")
    if not at:
        raise SystemExit("no change to compare at; give --at")
    print(f"drives before {at} against drives after it "
          f"(at least {MIN_IDLE_MIN:g} min of warm idle each):")
    for key, label, better in FIGURES:
        bm, bn, am, an, z = compare(rows, at)[key]
        fmt = lambda x: "-" if x is None else f"{x:g}"  # noqa: E731
        zs = "-" if z is None else f"{z:+.1f}"
        moved = ""
        if z is not None and abs(z) >= Z_MOVED:
            moved = " moved, " + ("better" if (z > 0) == (better > 0) else "worse")
        print(f"  {label:34} before {fmt(bm):>6} ({bn})  after {fmt(am):>6} ({an})"
              f"  shift {zs}{moved}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
