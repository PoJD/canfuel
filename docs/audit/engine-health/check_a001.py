"""Audit A001. Replay the planned single-drive comparison without recording it."""

import csv
from pathlib import Path
from statistics import median

DATA = Path(__file__).resolve().parents[2] / "engine-health"


def history(name):
    with (DATA / name).open(encoding="utf-8-sig", newline="") as stream:
        return sorted((r for r in csv.DictReader(stream)
                       if r["cap"].isdigit() and int(r["cap"]) <= 79),
                      key=lambda r: int(r["cap"]))


def differences(rows, key):
    """Match changecheck.noise at 541c4ee6, skipping gaps within a series."""
    previous = None
    for row in rows:
        if row["event_en"]:
            previous = None
        if not row[key]:
            continue
        value = float(row[key])
        if previous is not None:
            yield abs(value - previous)
        previous = value


def main():
    rows = history("captures.csv")
    base = next(r for r in rows if r["cap"] == "79")
    share = next(r for r in history("cylinders-share.csv") if r["cap"] == "79")
    print(f"79: captures.d2={base['d2']}  cylinders-share.a2={share['a2']}")
    print("Synthetic examples only. One new event vs 79, no extra noise pair.")
    print("key      pairs    base    trial   |delta| at |z|=2     z    verdict")
    for key, direction, trial in (("weak23", -1, 0.0), ("weak23", -1, 3.5),
                                  ("weak14", 0, 3.5), ("d2", 1, -5.0)):
        diffs = list(differences(rows, key))
        if len(diffs) < 5 or not median(diffs):
            raise ValueError(f"No usable noise estimate for {key}")
        # With one baseline, sqrt(1 + 1/n) cancels the sqrt(2) in noise.
        scale = 1.4826 * median(diffs)
        ref = float(base[key])
        z = (trial - ref) / scale
        movement = 0 if abs(z) < 2 else (1 if z > 0 else -1)
        verdict = ("hit" if direction == movement else
                   "not shown" if movement == 0 else "miss")
        print(f"{key:7} {len(diffs):6} {ref:7.2f} {trial:8.2f}"
              f" {2 * scale:16.3f} {z:7.3f}    {verdict}")


if __name__ == "__main__":
    main()
