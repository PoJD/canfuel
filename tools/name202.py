#!/usr/bin/env python3
"""Name the cylinders of a standing idle from VCDS block 202, with no
injector unplugged.

Block 202 shows the ECU's last roughness of each cylinder, fields 1 to 4
= cylinders 1 to 4, and the ECU knows which is which from the camshaft
(ecu/README.md, *Misfire detection*; docs/engine-health/vcds.md). The
bus gives every stroke but not its cylinder. A slow stroke on the bus is
a positive roughness in its cylinder's field, so each field is set
against the last stroke of each candidate cylinder before the sample:
of the four ways to name the bus' strokes only the right one correlates
(negatively), and only inside the tenth of a second in which the two
clocks agree.

    python tools/name202.py CAPTURE LOG --base S

LOG is a VCDS log of 202 (alone, or with other groups) taken at a
standing idle inside CAPTURE; S the capture's second at the log's zero,
to a few seconds (the header's clock less the capture's start).

Found 17/12/2026 on `85`, one minute of 202 at 0.9 s a sample: the names
of the cut of injector 4, mean r -0.48 against at most -0.21 for the
other three. `NAMED_R` and `CLEAR_R` are decisions on that one minute.

**The naming is checked three ways before it is taken, and then bound
to the run** (the audit's A011.1): the whole log by `NAMED_R` and
`CLEAR_R`; each half of it on its own picking the same naming on the
same clock (`HALF_CLOCK_S`) -- a half need not pass the two limits, a
minute's halves do not on `85`; and the crank wheel's pair on the
overrun before the stop (`pairscan.py`), where it can be read, putting
1 and 4 on the strokes 202 puts them on. None of the three looks at
which cylinder is strong or weak: an image that feeds the cylinders
differently must not be able to veto its own names. `--bind` prints the
entry for `cylscan.NAMED_202` -- one stroke of the run and its cylinder --
and with it in place `cylscan.idle_runs()` names that run for every
tool that reads it (the minutes, the weak strokes, the shares, 014 by
cylinder, `changecheck.py`). Not named: nothing is bound, the stop
keeps the pairs' figures only, and a cut is asked for on the next
drive.
"""
import argparse
import bisect
import os
import statistics
import sys

import cutscan
import cylscan
import pairscan

#: Named when the best naming's mean correlation is at or under NAMED_R
#: and every other naming stays above CLEAR_R (a decision, one minute).
NAMED_R = -0.30
CLEAR_R = -0.25
SCAN_S = 4.0
STEP_S = 0.01
#: Each half of the log has to pick the whole's naming with its clock
#: within this of the whole's (a decision; `85`'s halves stand 0.04 and
#: 0.01 s off, and a wrong naming's best clock is seconds away).
HALF_CLOCK_S = 0.10
ORDER = (2, 1, 3, 4)        # cylscan.Run.cyl: slot2 is 2, then 1, 3, 4


def corr(a, b):
    ma, mb = statistics.mean(a), statistics.mean(b)
    sa = sum((x - ma) ** 2 for x in a) ** 0.5
    sb = sum((y - mb) ** 2 for y in b) ** 0.5
    return sum((x - ma) * (y - mb) for x, y in zip(a, b)) / (sa * sb) if sa and sb else 0.0


def best_naming(T, S, samples, base, scan=SCAN_S, step=STEP_S):
    """For each of the four namings (the stroke index of cylinder 2, mod
    4) the most negative mean correlation of 202's four fields with their
    cylinders' last strokes, and the clock offset it has there.
    `samples` is [(log seconds, [202.1 .. 202.4])]; returns
    {slot2: (r, offset)}."""
    out = {}
    n = int(round(2 * scan / step)) + 1
    for slot2 in range(4):
        best = (1.0, 0.0)
        for j in range(n):
            off = -scan + j * step
            cols = {c: [] for c in (1, 2, 3, 4)}
            ok = True
            for t, _ in samples:
                i = bisect.bisect_right(T, base + t + off) - 1
                seen = {}
                while i > 0 and len(seen) < 4:
                    c = ORDER[(i - slot2) % 4]
                    if c not in seen and S[i] is not None:
                        seen[c] = S[i]
                    i -= 1
                if len(seen) < 4:
                    ok = False
                    break
                for c in cols:
                    cols[c].append(seen[c])
            if not ok:
                continue
            r = statistics.mean(corr([v[c - 1] for _, v in samples], cols[c])
                                for c in (1, 2, 3, 4))
            if r < best[0]:
                best = (r, off)
        out[slot2] = best
    return out


def verdict(found):
    """(slot2 or None, text) by NAMED_R and CLEAR_R."""
    ranked = sorted(found.items(), key=lambda kv: kv[1][0])
    (slot2, (r, off)), (_, (r2, _)) = ranked[0], ranked[1]
    if r <= NAMED_R and r2 > CLEAR_R:
        return slot2, f"named: r {r:+.2f} at {off:+.2f} s, the next naming {r2:+.2f}"
    return None, f"not named: best r {r:+.2f}, the next naming {r2:+.2f}"


def halves_agree(T, S, samples, base, slot2, off):
    """(True or False, text): each half of the log on its own picks
    `slot2`, its clock within `HALF_CLOCK_S` of `off`."""
    h = len(samples) // 2
    got = []
    for part in (samples[:h], samples[h:]):
        found = best_naming(T, S, part, base)
        best = min(found, key=lambda q: found[q][0])
        got.append((best, found[best][0], found[best][1]))
    ok = all(b == slot2 and abs(o - off) <= HALF_CLOCK_S for b, _, o in got)
    return ok, "the halves: " + ", ".join(
        f"stroke {b} r {r:+.2f} at {o:+.2f} s" for b, r, o in got)


def wheel_agrees(data, run, slot2):
    """(True, False or None, text): the crank wheel's pair on the overrun
    before the stop against 202's naming -- 1 and 4 are the strokes one
    and three after 2's. None where the wheel cannot be read there."""
    try:
        seconds = None
        if any(run.cut):
            first = run.T[run.cut.index(True)] - pairscan.CUT_CLEAR_S
            seconds = (first - run.T[1]) // 30 * 30
        x, y, lo, hi = pairscan.interval(run, 0.0, seconds)
        _, b, e, _ = pairscan.coast_events(data, x, y)
        lead, gain = pairscan.SETTINGS[0]
        signs = pairscan.phase_signs(run, e, b, x, y, lo, hi, lead, gain)[0]
    except pairscan.Unreadable as why:
        return None, f"the wheel's pair: not read here ({why})"
    want = tuple((q - slot2) % 4 in (1, 3) for q in range(4))
    if signs == want:
        return True, "the wheel's pair: 1 and 4 where 202 puts them"
    return False, "the wheel's pair: 1 and 4 NOT where 202 puts them"


def confirm(data, run, samples, base):
    """(slot2 or None, [text], {slot2: (r, offset)}): the naming by
    `verdict`, kept only where the halves and the wheel do not speak
    against it."""
    found = best_naming(run.T, run.S, samples, base)
    slot2, text = verdict(found)
    lines = [f"{len(samples)} samples of 202: {text}"]
    if slot2 is None:
        return None, lines, found
    ok, said = halves_agree(run.T, run.S, samples, base, slot2, found[slot2][1])
    lines.append(said)
    if not ok:
        lines.append("not named: the halves do not agree with the whole")
        return None, lines, found
    ok, said = wheel_agrees(data, run, slot2)
    lines.append(said)
    if ok is False:
        lines.append("not named: 202 and the wheel disagree on the pair")
        return None, lines, found
    return slot2, lines, found


def binding(run, samples, base, slot2, found, log):
    """`cylscan.NAMED_202`'s entry: one stroke of the run, at the middle
    of the log, and its cylinder; the naming's r and the next one's."""
    off = found[slot2][1]
    i = bisect.bisect_right(run.T, base + off + samples[len(samples) // 2][0]) - 1
    ranked = sorted(r for r, _ in found.values())
    return (round(run.T[i], 3), ORDER[(i - slot2) % 4],
            round(ranked[0], 2), round(ranked[1], 2), log)


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__.split("\n\n")[0])
    ap.add_argument("capture")
    ap.add_argument("log")
    ap.add_argument("--base", type=float, required=True,
                    help="the capture's second at the log's zero, to a few seconds")
    ap.add_argument("--bind", action="store_true",
                    help="print the entry for cylscan.NAMED_202")
    a = ap.parse_args(argv)
    g = cutscan.read_vcds(a.log)["202"]
    samples = [(t, [float(x) for x in v[:4]]) for t, v in g]
    mid = a.base + samples[len(samples) // 2][0]
    data = cylscan.read(a.capture)
    runs = [r for r in cylscan.idle_runs(data) if r.T[0] <= mid <= r.T[-1]]
    if not runs:
        sys.exit("no standing idle of the capture holds the log")
    run = runs[0]
    slot2, lines, found = confirm(data, run, samples, a.base)
    for q, (r, off) in sorted(found.items()):
        print(f"  cylinder 2 on stroke {q} of four: r {r:+.2f} at {off:+.2f} s")
    for line in lines:
        print(line)
    if slot2 is None:
        return 0
    entry = binding(run, samples, a.base, slot2, found, os.path.basename(a.log))
    if run.by_cut and run.slot2 != slot2:
        print("202's names are NOT the cut's on this run: nothing is bound")
        return 1
    if not run.by_cut:
        run.name_by_stroke(entry[0], entry[1])
    dev = cylscan.deviation(run)
    if dev:
        print("the run by 202's names: " + "  ".join(
            f"{c} {dev[c]:+.1f} %" for c in cylscan.FIRING_ORDER))
    if a.bind:
        print(f'cylscan.NAMED_202:    "{os.path.basename(a.capture)}": {entry!r},')
    return 0


if __name__ == "__main__":
    sys.exit(main())
