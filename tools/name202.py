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
"""
import argparse
import bisect
import statistics
import sys

import cutscan
import cylscan

#: Named when the best naming's mean correlation is at or under NAMED_R
#: and every other naming stays above CLEAR_R (a decision, one minute).
NAMED_R = -0.30
CLEAR_R = -0.25
SCAN_S = 4.0
STEP_S = 0.01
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


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__.split("\n\n")[0])
    ap.add_argument("capture")
    ap.add_argument("log")
    ap.add_argument("--base", type=float, required=True,
                    help="the capture's second at the log's zero, to a few seconds")
    a = ap.parse_args(argv)
    g = cutscan.read_vcds(a.log)["202"]
    samples = [(t, [float(x) for x in v[:4]]) for t, v in g]
    mid = a.base + samples[len(samples) // 2][0]
    runs = [r for r in cylscan.idle_runs(cylscan.read(a.capture))
            if r.T[0] <= mid <= r.T[-1]]
    if not runs:
        sys.exit("no standing idle of the capture holds the log")
    run = runs[0]
    found = best_naming(run.T, run.S, samples, a.base)
    for slot2, (r, off) in sorted(found.items()):
        print(f"  cylinder 2 on stroke {slot2} of four: r {r:+.2f} at {off:+.2f} s")
    slot2, text = verdict(found)
    print(f"{len(samples)} samples of 202: {text}")
    if slot2 is not None:
        run.slot2 = slot2
        dev = cylscan.deviation(run)
        if dev:
            print("the run by 202's names: " + "  ".join(
                f"{c} {dev[c]:+.1f} %" for c in cylscan.FIRING_ORDER))
    return 0


if __name__ == "__main__":
    sys.exit(main())
