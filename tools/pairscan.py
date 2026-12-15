#!/usr/bin/env python3
"""Which pair of cylinders, 1/4 or 2/3, every phase of a standing idle is,
read off the crank wheel's halves on the overrun before it -- without
`cylscan.py`'s rule that the strongest slot is 2.

The two halves of the G28 wheel are not equal: on a fuel cut one half reads
systematically fast and the other slow, and the halves fall on the pairs 1/4
and 2/3 (checked on the owner's physical injector cuts in `31` and `43`, all
five agree; `--cal`). The pair is settled; which cylinder of the pair is not
-- a turn of 360 degrees stays indistinguishable.

Written by an independent review (15/12/2026, after `76`, fuel3), which found
the weak cylinder of `76` in 1/4 (not 3) and the change against `58` to be
1/4 getting worse rather than 3 getting better; translated and committed at
the owner's request. It only reads a `_z1` capture.

    python tools/pairscan.py test/fixtures/76_fuel3_z1.txt
    python tools/pairscan.py test/fixtures/58_*_z1.txt --skip 360 --seconds 1470
    python tools/pairscan.py test/fixtures/31_*_z1.txt --cal

By default the longest unbroken stop, in whole half minutes. Choose a warm
interval with no load, preceded by an overrun with the fuel counter still.
`--run` counts from 1 as `cylscan.idle_runs`; `--skip` and `--seconds` from
the first engine-speed step of that stop. The phase comes from
`cylscan.track` in one pass; the sign is calibrated for this engine. The
spread over the tracker's settings is a sensitivity check, not a
probability, and does not wholly rule out a lost phase.
"""
import argparse
import bisect
from collections import Counter
from pathlib import Path
import statistics
import sys

sys.path.insert(0, str(Path(__file__).resolve().parent))
import cylscan as cy  # noqa: E402

#: The owner's physical injector cuts: (start s, end s, cylinder).
CAL = {"31": [(1968, 2045, 1), (2096, 2148, 4), (2225, 2279, 4),
              (2323, 2379, 1)],
       "43": [(2265, 2330, 4)]}


class Unreadable(Exception):
    """The pairs cannot be read here; the message says why."""


def require(ok, msg):
    if not ok:
        raise Unreadable(msg)


def previous_coast(data, et, before):
    """The last overrun before `before` with the fuel counter standing."""
    f = data["fuel"]
    j = bisect.bisect_left(f, (before,)) - 1
    while j > 0:
        i = j
        while i and f[i - 1][1] == f[j][1]:
            i -= 1
        a, b = f[i][0] + 0.3, f[j][0]
        if b - a >= 1.1 and max(f[k][0] - f[k - 1][0]
                                for k in range(i + 1, j + 1)) < .4:
            seg = data["e"][bisect.bisect_left(et, a):bisect.bisect_right(et, b)]
            if seg and all(1300 <= row[1] <= 2500 for row in seg):
                return a, b
        j = i - 1
    raise Unreadable("no overrun with the fuel counter standing found")


def wheel(events, stop):
    steps = cy._steps([ev for ev in events if ev[0] <= stop])
    p = [[] for _ in range(4)]
    for win in cy._detrended(steps):
        for k, s, r in win:
            p[k % 4].append(100 * s / r)
    require(min(map(len, p)) >= 8, "too few steps without fuel")
    avg = [statistics.mean(x) for x in p]
    require(all(.12 < abs(x) < .32 for x in avg)
            and all(avg[q] * avg[(q + 1) % 4] < 0 for q in range(4)),
          "the half-turn alternation is not clear enough")
    return avg, sum(map(len, p))


#: `rates(before_cut=True)`: how far before a cut's first stroke the
#: interval ends.
CUT_CLEAR_S = 10.0
SETTINGS = [(lead, gain) for lead in [.75, .3, .5, 1., 1.25]
            for gain in [.05, .02, .1]]


def longest_stop(data):
    """The longest standing idle run (`cylscan.idle_runs`), or None."""
    runs = cy.idle_runs(data)
    return max(runs, key=lambda u: u.T[-1] - u.T[0]) if runs else None


def interval(r, skip=0.0, seconds=None):
    """(x, y, lo, hi) of a run measured from `skip` s after its first step,
    whole half minutes unless `seconds` is given."""
    x = r.T[1] + skip
    y = x + (seconds if seconds is not None else (r.T[-1] - x) // 30 * 30)
    require(r.T[1] <= x < y <= r.T[-1] and y - x >= 30,
            "the interval is outside the stop")
    lo, hi = r.span(x, y)
    require(not any(r.cut[lo:hi]), "a cut or a heavy misfire in the interval")
    return x, y, lo, hi


def coast_events(data, x, y):
    """(a, b, e): the overrun before x and the engine-speed rows from it to y."""
    et = [v[0] for v in data["e"]]
    a, b = previous_coast(data, et, x)
    e = data["e"][bisect.bisect_left(et, a):bisect.bisect_right(et, y + .05)]
    gap = max(row[0] - prev[0] for prev, row in zip(e, e[1:]))
    require(gap <= .1 and all(500 <= v[1] <= 3000 for v in e),
            "a gap, a stall or too high an engine speed")
    return a, b, e, gap


def phase_signs(r, e, b, x, y, lo, hi, lead, gain):
    """(signs, avg, n, off): which of the run's four phases (stroke index
    mod 4) is in pair 1/4 (True) for one tracker setting."""
    ev = cy.track(e, lead=lead, gain=gain)
    avg, n = wheel(ev, b)
    by_time = {t: k for t, _, k in ev if x <= t < y}
    offsets = Counter((by_time[r.T[i]] - i) % 4 for i in range(lo, hi)
                      if r.S[i] and r.T[i] in by_time)
    require(sum(offsets.values()) > .7 * (hi - lo) and len(offsets) == 1,
            "the phase disagrees across the stop")
    off = next(iter(offsets))
    return tuple(avg[(i + off) % 4] < 0 for i in range(4)), avg, n, off


def pair_counts(r, signs, lo, hi):
    """{"1/4": (weak, strokes), "2/3": (weak, strokes)} over lo..hi."""
    out = {"1/4": [0, 0], "2/3": [0, 0]}
    for j in range(4):
        idx = [i for i in range(lo, hi) if i % 4 == j and r.E[i] is not None]
        pair = "1/4" if signs[j] else "2/3"
        out[pair][0] += sum(r.E[i] <= -cy.WEAK_RPM for i in idx)
        out[pair][1] += len(idx)
    return {k: tuple(v) for k, v in out.items()}


def rates(data, run=None, skip=0.0, seconds=None, before_cut=False):
    """Weak strokes per 1000 of each pair's own over a stop (the longest by
    default), for `changecheck.py`: {"1/4": x, "2/3": y, "settled": bool}.
    `settled` is False where another tracker setting loses the phase or
    gives other pairs -- the figure is the default setting's either way.
    `before_cut`: with no `seconds`, a stop that ends in a cut (the owner's
    injector cut at the end of a warm stop, `79`) is read in whole half
    minutes up to `CUT_CLEAR_S` before it, not refused.
    Raises `Unreadable` where the pairs cannot be read at all."""
    r = run if run is not None else longest_stop(data)
    require(r is not None, "no standing idle")
    if before_cut and seconds is None and any(r.cut):
        first = r.T[r.cut.index(True)] - CUT_CLEAR_S
        seconds = (first - (r.T[1] + skip)) // 30 * 30
    x, y, lo, hi = interval(r, skip, seconds)
    a, b, e, _ = coast_events(data, x, y)
    lead, gain = SETTINGS[0]
    signs, _, _, _ = phase_signs(r, e, b, x, y, lo, hi, lead, gain)
    counts = pair_counts(r, signs, lo, hi)
    settled = True
    for lead, gain in SETTINGS[1:]:
        try:
            other = phase_signs(r, e, b, x, y, lo, hi, lead, gain)[0]
        except Unreadable:
            settled = False
            break
        if other != signs:
            settled = False
            break
    out = {p: 1000.0 * w / n for p, (w, n) in counts.items() if n}
    out["settled"] = settled
    return out


def rates_by_cut(data, run=None, skip=0.0):
    """`rates(before_cut=True)` for a stop the wheel cannot read (no clean
    overrun before it: `80`, whose last one was an hour of queue earlier)
    but that the owner's own injector cut names (`cylscan.KNOWN_CUTS`): the
    pairs taken from the cut's names over the same interval, up to
    `CUT_CLEAR_S` before the cut. On `79`, where both read, the two agree
    to the stroke. {"1/4": x, "2/3": y}; no `settled`, there is no tracker
    to vary. Raises `Unreadable` where the stop holds no named cut."""
    r = run if run is not None else longest_stop(data)
    require(r is not None, "no standing idle")
    require(r.by_cut and any(r.cut), "the stop is not named by a cut")
    first = r.T[r.cut.index(True)] - CUT_CLEAR_S
    seconds = (first - (r.T[1] + skip)) // 30 * 30
    x, y, lo, hi = interval(r, skip, seconds)
    signs = tuple(r.cyl(q) in (1, 4) for q in range(4))
    counts = pair_counts(r, signs, lo, hi)
    return {p: 1000.0 * w / n for p, (w, n) in counts.items() if n}


def run_cal(data, cuts):
    x, y = cuts[0][0], cuts[-1][1]
    a, b, e, gap = coast_events(data, x, y)
    print(f"no fuel {a:.3f}-{b:.3f} s, measured {x:.3f}-{y:.3f} s, "
          f"largest gap {gap * 1000:.0f} ms")
    results = []
    for lead, gain in SETTINGS:
        ev = cy.track(e, lead=lead, gain=gain)
        avg, n = wheel(ev, b)
        slots = []
        for start, end, c in cuts:
            steps = cy._steps([v for v in ev if start <= v[0] <= end])
            raw = [statistics.mean(s for k, s, _ in steps if k % 4 == j)
                   for j in range(4)]
            q = raw.index(min(raw))
            slots.append(q)
            if not results:
                print(f"cut cylinder {c}, phase {q}, step "
                      f"{raw[q]:+.2f} rpm, no fuel {avg[q]:+.4f} %")
        require(all(avg[q] < 0 for q in slots)
                and len({(q - (2 if c == 4 else 0)) % 4
                         for q, (_, _, c) in zip(slots, cuts)}) == 1,
                "the known cuts do not agree")
        results.append(tuple(slots))
    return results


def run_stop(data, r, skip, seconds):
    x, y, lo, hi = interval(r, skip, seconds)
    a, b, e, gap = coast_events(data, x, y)
    print(f"no fuel {a:.3f}-{b:.3f} s, measured {x:.3f}-{y:.3f} s, "
          f"largest gap {gap * 1000:.0f} ms")
    results = []
    for lead, gain in SETTINGS:
        # The continuous pass's real engine-speed changes mapped to the
        # stop's slots; values the run holds are never a time reference.
        signs, avg, n, off = phase_signs(r, e, b, x, y, lo, hi, lead, gain)
        results.append(signs)
        if len(results) > 1:
            continue
        print(f"steps in the no-fuel windows {n}; the names are "
              "cylscan's, a hypothesis")
        for j in range(4):
            idx = [i for i in range(lo, hi)
                   if i % 4 == j and r.E[i] is not None]
            w = sum(r.E[i] <= -cy.WEAK_RPM for i in idx)
            pair = "1/4" if signs[j] else "2/3"
            name = str(r.cyl(j)) if r.named else "?"
            print(f"phase {j}, cylscan {name}, no fuel "
                  f"{avg[(j + off) % 4]:+.4f} %, pair {pair}, "
                  f"weak {w}/{len(idx)}")
        for pair, (w, m) in pair_counts(r, signs, lo, hi).items():
            print(f"{pair}  {w}/{m} = {1000 * w / m:.2f} per 1000")
    return results


def main():
    parser = argparse.ArgumentParser(
        description=__doc__,
        formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("file", type=Path)
    parser.add_argument("--cal", action="store_true",
                        help="check the known cuts in 31 or 43")
    parser.add_argument("--run", type=int)
    parser.add_argument("--skip", type=float, default=0)
    parser.add_argument("--seconds", type=float)
    args = parser.parse_args()
    data = cy.read(str(args.file))
    try:
        if args.cal:
            cuts = CAL.get(args.file.name.split("_")[0])
            require(cuts, "known cuts only for 31 and 43")
            results = run_cal(data, cuts)
        else:
            runs = cy.idle_runs(data)
            require(runs and (args.run is None or 1 <= args.run <= len(runs)),
                    "no such stop")
            r = (runs[args.run - 1] if args.run
                 else max(runs, key=lambda u: u.T[-1] - u.T[0]))
            results = run_stop(data, r, args.skip, args.seconds)
        print(f"agrees with the default setting {results.count(results[0])}"
              f"/{len(results)}")
        require(len(set(results)) == 1, "unstable: do not use the pairs")
    except Unreadable as exc:
        raise SystemExit(str(exc))


if __name__ == "__main__":
    main()
