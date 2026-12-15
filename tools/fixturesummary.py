#!/usr/bin/env python3
"""What the corpus-wide tests need to know about each fixture, kept on disk.

Several tests assert a property of every fixture: the identifiers on the bus,
one DLC per identifier, the speed gate's states, the fuel counter never
stepping back, no file holding its recording twice, the overrun fuel cuts
coastscan finds, the replay offsets. They used to parse the whole corpus for
it on every run -- 67 million frames, an hour of it in the Python suite and
past 15 GB of memory by December 2026 -- although the fixtures are never
edited, so all but a new capture gave the same answer as the run before.

This module reads one fixture, keeps the facts those tests check, and
stores them in test/fixtures/summary.json under the file's size and SHA-256.
A test asks `load()` for the facts: a fixture whose size and hash match its
entry is not parsed again; one that does not (a new capture, an edited file)
is read here, one file at a time, so the memory is one fixture's and never
the corpus's.

Three rules keep the stored facts honest:

* the summary carries a fingerprint of the code that produced it (this
  file, canlog.py, coastscan.py). When that code changes, every entry is
  stale and `load()` reads the whole corpus again -- slowly, but right;
* tests/test_fixturesummary.py fails while the stored summary does not
  cover exactly the fixtures on disk, by hash, under the current
  fingerprint: a new capture is registered with `--write`, and committed;
* with CANFUEL_FULL_CORPUS=1 (CI sets it) every fixture is read again and
  the stored facts must equal the fresh ones, so a hand-edited or stale
  summary cannot pass where it matters.

The facts are deliberately raw -- sets, counts, extremes, the rare frames
themselves -- so the judgement stays in the tests that assert them.

    python tools/fixturesummary.py --write     # new or changed fixtures only
    python tools/fixturesummary.py --write --all
    python tools/fixturesummary.py --check     # read everything, compare
"""

from __future__ import annotations

import argparse
import hashlib
import json
import os
import sys
from concurrent.futures import ProcessPoolExecutor

import canlog
import coastscan

HERE = os.path.dirname(os.path.abspath(__file__))
FIXTURES = os.path.normpath(os.path.join(HERE, "..", "test", "fixtures"))
SUMMARY = os.path.join(FIXTURES, "summary.json")
SOURCES = ("fixturesummary.py", "canlog.py", "coastscan.py")

#: An identifier seen at most this many times in a file has every frame kept,
#: whole: the one-shots (0x200, 0x767) and the switch-off burst of 20.
RARE_MAX = 10

FULL_ENV = "CANFUEL_FULL_CORPUS"


def fingerprint() -> str:
    h = hashlib.sha256()
    for name in SOURCES:
        with open(os.path.join(HERE, name), "rb") as fh:
            h.update(name.encode() + b"\0" + fh.read() + b"\0")
    return h.hexdigest()


def file_sha256(path: str) -> str:
    h = hashlib.sha256()
    with open(path, "rb") as fh:
        for block in iter(lambda: fh.read(1 << 20), b""):
            h.update(block)
    return h.hexdigest()


def fixture_names() -> list[str]:
    return sorted(n for n in os.listdir(FIXTURES) if n.endswith(".txt"))


def _u16le(data: bytes, i: int) -> int:
    return data[i] | data[i + 1] << 8


def engine_runs(frames):
    """0x480's raw word, split where it drops to exactly zero.

    That is the reset of docs/firmware/can-decoding.md trap 2 -- the engine
    stopping, with or without the ignition -- and the one place a backward
    step is the car rather than a missed wrap. Only a drop to zero splits;
    any other backward jump stays inside a run and is reported below.
    """
    runs, cur = [], []
    for f in frames:
        if f.can_id != 0x480:
            continue
        w = _u16le(f.data, 2)
        if w == 0 and cur and cur[-1] != 0:
            runs.append(cur)
            cur = []
        cur.append(w)
    if cur:
        runs.append(cur)
    return runs


def _coasts(frames):
    out = {"cuts": 0}
    delays, backs = [], []
    for w in coastscan.windows(coastscan.samples_from_frames(frames)):
        c = coastscan.cut(w)
        if c is not None:
            out["cuts"] += 1
            delays.append(c[0][0] - w[0][0])
            backs.append(c[-1][1])
    if delays:
        out["delay_s"] = [min(delays), max(delays)]
        out["back_rpm"] = [min(backs), max(backs)]
    return out


def summarise(name: str) -> dict:
    """Every fact the corpus-wide tests assert, for one fixture."""
    path = os.path.join(FIXTURES, name)
    with open(path, "r", encoding="utf-8", errors="replace") as fh:
        lines = fh.read().splitlines()
    doubled = canlog.undouble(lines) != lines
    del lines

    parse = getattr(canlog.parse_file, "__wrapped__", canlog.parse_file)
    frames = parse(path)

    counts: dict[int, int] = {}
    dlc: dict[int, set] = {}
    b1_1a0: set = set()
    c0_speed = None
    valid_speed = None
    p488: set = set()
    b0_5d0 = []
    masked_max = None
    for f in frames:
        i = f.can_id
        counts[i] = counts.get(i, 0) + 1
        dlc.setdefault(i, set()).add(len(f.data))
        if i == 0x1A0:
            b1 = f.data[1]
            b1_1a0.add(b1)
            if b1 == 0xC0:
                s = _u16le(f.data, 2) >> 1
                c0_speed = s if c0_speed is None else max(c0_speed, s)
            if (b1 & 0x40) and not (b1 & 0x03):
                s = _u16le(f.data, 2)
                valid_speed = s if valid_speed is None else max(valid_speed, s)
        elif i == 0x488:
            p488.add(f.data.hex())
        elif i == 0x5D0 and f.data[0] != 0:
            b0_5d0.append([f.ts_ms, f.data[0]])
        elif i == 0x480:
            m = _u16le(f.data, 2) & 0x7FFF
            masked_max = m if masked_max is None else max(masked_max, m)

    rare_ids = {i for i, n in counts.items() if n <= RARE_MAX}
    rare = [[f.ts_ms, f.can_id, f.data.hex()]
            for f in frames if f.can_id in rare_ids]

    sticky = True
    big = []
    for run in engine_runs(frames):
        b15 = [(w >> 15) & 1 for w in run]
        if 1 in b15 and not all(b15[b15.index(1):]):
            sticky = False
        vals = [w & 0x7FFF for w in run]
        big += [d for d in ((b - a) % 32768 for a, b in zip(vals, vals[1:]))
                if d > 16384]

    stamped = [f.ts_ms for f in frames if f.ts_ms is not None]
    last_ts = frames[-1].ts_ms if frames else None
    if name.startswith("02"):
        # coastscan reads 02 with fix_doubled, as samples() does.
        frames = parse(path, fix_doubled=True)
    return {
        "frames": sum(counts.values()),
        "ids": {f"{i:X}": [n, sorted(dlc[i])] for i, n in sorted(counts.items())},
        "rare": rare,
        "last_ts": last_ts,
        "stamped": len(stamped),
        "ts_sorted": all(a <= b for a, b in zip(stamped, stamped[1:])),
        "doubled": doubled,
        "b1_1a0": sorted(b1_1a0),
        "c0_speed_max": c0_speed,
        "valid_speed_max_raw": valid_speed,
        "p488": sorted(p488),
        "b0_5d0": b0_5d0,
        "counter_masked_max": masked_max,
        "counter_bit15_sticky": sticky,
        "counter_big_deltas": big[:5],
        "coast": _coasts(frames),
    }


def _entry(name: str) -> dict:
    path = os.path.join(FIXTURES, name)
    return {"size": os.path.getsize(path), "sha256": file_sha256(path),
            "facts": summarise(name)}


def compute(names, workers=None) -> dict:
    """Fresh entries for `names`, a few files at a time in parallel.

    Each worker holds one fixture's frames, a few hundred MB at most.
    """
    names = list(names)
    if not names:
        return {}
    workers = workers or min(4, os.cpu_count() or 1, len(names))
    if workers <= 1:
        return {n: _entry(n) for n in names}
    with ProcessPoolExecutor(max_workers=workers) as pool:
        return dict(zip(names, pool.map(_entry, names)))


def read_stored() -> dict:
    try:
        with open(SUMMARY, encoding="utf-8") as fh:
            return json.load(fh)
    except FileNotFoundError:
        return {"fingerprint": None, "fixtures": {}}


def write_stored(entries: dict) -> None:
    data = {"fingerprint": fingerprint(),
            "fixtures": {n: entries[n] for n in sorted(entries)}}
    # One fixture a line: a new capture is a one-line diff.
    body = ",\n".join(f"  {json.dumps(n)}: {json.dumps(e, sort_keys=True)}"
                      for n, e in data["fixtures"].items())
    with open(SUMMARY, "w", encoding="utf-8", newline="\n") as fh:
        fh.write("{\n" f'"fingerprint": {json.dumps(data["fingerprint"])},\n'
                 '"fixtures": {\n' + body + "\n}\n}\n")


def stale(stored: dict) -> list[str]:
    """Fixtures on disk whose stored entry cannot be used as it stands."""
    if stored.get("fingerprint") != fingerprint():
        return fixture_names()
    out = []
    for n in fixture_names():
        e = stored["fixtures"].get(n)
        path = os.path.join(FIXTURES, n)
        if (e is None or e["size"] != os.path.getsize(path)
                or e["sha256"] != file_sha256(path)):
            out.append(n)
    return out


class Corpus:
    """What load() returns: the facts of every fixture on disk, and how
    they were obtained, for the test that checks the summary itself."""

    def __init__(self, facts, stored, recomputed, full):
        self.facts = facts              # name -> facts
        self.stored = stored            # the summary.json as read
        self.recomputed = recomputed    # names read afresh in this run
        self.full = full                # True when every file was read


_loaded: Corpus | None = None


def load() -> Corpus:
    """The facts of every fixture, read afresh only where they must be.

    Memoised for the process, so several test modules in one run share it.
    """
    global _loaded
    if _loaded is None:
        stored = read_stored()
        full = os.environ.get(FULL_ENV) == "1"
        todo = fixture_names() if full else stale(stored)
        if todo:
            print(f"fixturesummary: reading {len(todo)} fixture(s) afresh",
                  file=sys.stderr)
        fresh = compute(todo)
        facts = {}
        for n in fixture_names():
            facts[n] = fresh[n]["facts"] if n in fresh \
                else stored["fixtures"][n]["facts"]
        _loaded = Corpus(facts, stored, fresh, full)
    return _loaded


def main(argv=None) -> int:
    ap = argparse.ArgumentParser(description=__doc__.split("\n\n")[0])
    g = ap.add_mutually_exclusive_group(required=True)
    g.add_argument("--write", action="store_true",
                   help="read new or changed fixtures and store the summary")
    g.add_argument("--check", action="store_true",
                   help="read every fixture and compare with the stored summary")
    ap.add_argument("--all", action="store_true",
                    help="with --write: read every fixture, not only stale ones")
    args = ap.parse_args(argv)

    stored = read_stored()
    if args.check:
        fresh = compute(fixture_names())
        bad = [n for n in fixture_names()
               if stored["fixtures"].get(n) != fresh[n]]
        extra = sorted(set(stored["fixtures"]) - set(fixture_names()))
        if stored.get("fingerprint") != fingerprint():
            print("fingerprint differs: the code changed since --write")
        for n in bad:
            print(f"{n}: stored entry differs from the file")
        for n in extra:
            print(f"{n}: stored, but no such fixture")
        ok = not bad and not extra and stored.get("fingerprint") == fingerprint()
        print("ok" if ok else "run: python tools/fixturesummary.py --write")
        return 0 if ok else 1

    todo = fixture_names() if args.all else stale(stored)
    fresh = compute(todo)
    entries = {n: fresh[n] if n in fresh else stored["fixtures"][n]
               for n in fixture_names()}
    write_stored(entries)
    print(f"read {len(todo)} fixture(s); {len(entries)} stored in {SUMMARY}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
