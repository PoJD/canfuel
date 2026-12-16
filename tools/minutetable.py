"""The minute table of a captured drive, ready to send to the owner.

Once a minute it reads the capture usbtin_capture.py is writing and the
newest part of the VCDS log vcds_log.py is writing, and prints one
markdown table, transposed (one row per quantity, so it fits a phone):

- the stop's length first, with what is left of the warm stop
  (--stop-min, the protocol's 25), only while the car stands;
- oil, coolant, engine speed, speed (livewatch.py --once);
- at a standstill IdleHealth, its EWMA, Misfires, MisfAvg and every
  slot's share of the last 0x605 block with the weakest; while driving
  these rows are left out and the table says so;
- the fuel flow over the last minute from the bus (replay.walk);
- the air mass meter's state now: the last full-throttle pull's, read as
  changecheck.py reads each pull, and the last ten pulls' letters, at the
  end of the idle rows at a standstill and after the driving rows;
- VCDS's last row: load, air mass, throttle, spark advance, the lambda
  loop and probe, and block 014's total, which flips between its count
  and zero, so the minute's non-zero rows, their maximum and the first
  non-zero reading of the log are given too.

The slots are named as livewatch.py names them; on an image that moves the
fuel factor between cylinders the names are not settled (CLAUDE.md), and
--pairs prints only the sums 1+4 and 2+3. A block whose strongest slot did
not name the cylinders is printed as pairs whatever the flag says. The
pairs survive a mistake of 360 degrees in the naming (two slots), not one
of 180 degrees, which swaps them.

    python tools/minutetable.py CAPTURE "C:/.../name 14-33-3 YY-MM-DD.CSV" --lang cs

Run it under a monitor from the capture's start, never plain livewatch.py.
"""
import argparse
import bisect
import glob
import os
import re
import statistics
import subprocess
import sys
import time

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import canlog  # noqa: E402
import changecheck  # noqa: E402
import drivescan  # noqa: E402
import replay  # noqa: E402

LIVEWATCH = os.path.join(HERE, "livewatch.py")
FRAMES_PER_MINUTE = 1212   # 0x480 every 49.5 ms

LABELS = {
    "en": {
        "stop": "**stop**", "left": "{m} min (of {t} min, {l} min left)",
        "done": "{m} min ({t} min reached)", "oil": "oil", "coolant": "coolant",
        "rpm": "engine speed", "speed": "speed", "mode": "mode",
        "driving": "driving (idle rows left out)", "ih": "IdleHealth / EWMA",
        "ih_v": "{v} / {e} (last {s} s of idle)",
        "misf": "Misfires minute / stop / MisfAvg", "misf_v": "{m} / {s} / {a}",
        "time": "time", "temps": "coolant / oil", "t014d": "014 total, detection",
        "slot": "slot {k}", "weakest": "weakest",
        "weakest_v": "slot {k}{n}, block {b} {s} s ago", "unnamed": " (not named)",
        "noblock": "no block yet", "slots": "slots",
        "pairs": "pairs (sum of shares)", "block": "block",
        "block_v": "{b}, {s} s ago", "fuel": "fuel",
        "fuel_v": "{lh} l/h over the minute (now {now} l/h), mean {v} km/h",
        "per100": ", {c} l/100 km", "load": "load", "maf": "air mass",
        "throttle": "throttle", "spark": "spark advance",
        "lambda": "lambda loop", "probe": "lambda probe",
        "t014": "014 total (last row)", "d014": "014 detection",
        "s014": "014 in the minute",
        "s014_v": "active in {a}/{n} rows; total non-zero in {z} rows, max {mx}",
        "first014": "014 first non-zero", "first014_v": "{v} at {clock}",
        "never": "not yet", "vcds": "VCDS", "norow": "no row yet",
        "mafst": "air mass meter", "maf_none": "no full-throttle pull yet",
        "maf_v": "{state} (last pull b7 {b7}); last {n} of {total} pulls: {seq}",
        "maf_low": "LOW", "maf_high": "HIGH", "maf_between": "between",
    },
    "cs": {
        "stop": "**stání**", "left": "{m} min (do {t} min zbývá {l} min)",
        "done": "{m} min ({t} min uplynulo)", "oil": "olej",
        "coolant": "chladicí kapalina", "rpm": "otáčky", "speed": "rychlost",
        "mode": "režim", "driving": "jízda (řádky volnoběhu vynechány)",
        "ih": "IdleHealth / EWMA", "ih_v": "{v} / {e} (posledních {s} s volnoběhu)",
        "misf": "Misfires minuta / stání / MisfAvg", "misf_v": "{m} / {s} / {a}",
        "time": "čas", "temps": "voda / olej", "t014d": "014 celkem, detekce", "slot": "slot {k}", "weakest": "nejslabší",
        "weakest_v": "slot {k}{n}, blok {b} před {s} s",
        "unnamed": " (nepojmenovaný)", "noblock": "zatím žádný blok",
        "slots": "sloty", "fuel": "spotřeba",
        "pairs": "páry (součet podílů)", "block": "blok",
        "block_v": "{b}, před {s} s",
        "fuel_v": "{lh} l/h za minutu (teď {now} l/h), průměr {v} km/h",
        "per100": ", {c} l/100 km", "load": "zátěž", "maf": "MAF",
        "throttle": "škrticí klapka", "spark": "předstih",
        "lambda": "lambda regulace", "probe": "lambda sonda",
        "t014": "014 celkem (poslední řádek)", "d014": "014 detekce",
        "s014": "014 za minutu",
        "s014_v": "aktivováno v {a}/{n} řádcích; celkový nenulový v {z} řádcích, max {mx}",
        "first014": "014 poprvé", "first014_v": "{v} v {clock}",
        "never": "zatím ne", "vcds": "VCDS", "norow": "zatím žádný řádek",
        "mafst": "stav MAF", "maf_none": "zatím žádný tah na plný plyn",
        "maf_v": "{state} (poslední tah b7 {b7}); posledních {n} z {total} tahů: {seq}",
        "maf_low": "NÍZKÝ", "maf_high": "VYSOKÝ", "maf_between": "mezi",
    },
}

LW_RE = re.compile(r"(\d\d:\d\d:\d\d)\s+oil (\S+) C, coolant (\S+) C, (\d+) rpm, "
                   r"(\d+) km/h\s*\|\s*(.*)")
STOP_RE = re.compile(r"standing ([\d.]+) min: IdleHealth (\d+) \(last (\d+) s idle\), "
                     r"EWMA (\d+), Misfires (\d+) \(stop (\d+), MisfAvg ([\d.-]+)\)")
CYL_RE = re.compile(r"cylinders (1:\S+ 2:\S+ 3:\S+ 4:\S+), weakest (\d)( \(not named\))?, "
                    r"block (\d+) (\d+) s ago")

# VCDS column labels (the label file's, Czech) -> the table's row
#: "hmotn" (003.2, hmotn.nasav.vzduchu), not "vzduchu": with 006 in the
#: log its third field, the intake air's temperature (teplota nasav.
#: vzduchu), comes first and took the row (`alt1`, 16/12/2026).
VCDS_KEYS = [("load", "zatizeni"), ("maf", "hmotn"), ("throttle", "klapka"),
             ("spark", "predstihu"), ("lambda", "lambda rizeni"),
             ("probe", "Oxygen"), ("t014", "celkovy"), ("d014", "Rozpoznani")]
UNITS = {"load": " %", "maf": " g/s", "throttle": "°", "spark": "°",
         "lambda": " %", "probe": " V"}


def num(lang, x):
    return x.replace(".", ",") if lang == "cs" else x


def read_frames(capture):
    frames = []
    with open(capture, encoding="ascii", errors="replace") as fh:
        for ln in fh:
            f = canlog.parse_line(ln.strip())
            if f is not None:
                frames.append(f)
    return frames


def maf_line(frames, L, lang, last=10):
    """The air mass meter's state now: the last full-throttle pull's, read
    as changecheck.py reads each pull (`wot_pulls`), and the last `last`
    pulls' letters (the owner, 15/12/2026: current, not the drive's
    median)."""
    rows = drivescan.pulls(drivescan.read(None, frames))
    by = {}
    for number, rpm, kph, _, _, byte in rows:
        gear = 1 + bisect.bisect_right(drivescan.GEAR_EDGES, kph)
        if gear in (3, 4) and changecheck.WOT_B7_RPM[0] <= rpm < changecheck.WOT_B7_RPM[1]:
            by.setdefault(number, []).append(
                byte - changecheck.WOT_B7_SLOPE * (rpm - changecheck.WOT_B7_AT) / 1000.0)
    pulls = [statistics.median(v) for _, v in sorted(by.items())
             if len(v) >= changecheck.WOT_B7_PULL_S]
    if not pulls:
        return L["maf_none"]
    seq = "".join(changecheck.PULL_LETTERS[changecheck.maf_state(b)] for b in pulls)
    return L["maf_v"].format(state=L["maf_" + changecheck.maf_state(pulls[-1])],
                             b7=f"{pulls[-1]:.0f}", seq=seq[-last:],
                             n=min(last, len(seq)), total=len(seq))


def fuel_line(frames, L, lang):
    pts = [(cp.flow_lh, st.speed_kmh if st.speed_valid else 0.0)
           for _t, st, cp in replay.walk(frames)]
    if len(pts) < 2:
        return "-"
    win = pts[-FRAMES_PER_MINUTE:]
    lh = sum(p[0] for p in win) / len(win)
    v = sum(p[1] for p in win) / len(win)
    s = L["fuel_v"].format(lh=num(lang, f"{lh:.2f}"), now=num(lang, f"{pts[-1][0]:.2f}"),
                           v=f"{v:.0f}")
    if v > 5:
        s += L["per100"].format(c=num(lang, f"{lh / v * 100:.1f}"))
    return s


def total014(row):
    try:
        return int(float(row[4]))
    except (ValueError, IndexError):
        return 0


def is_time(x):
    return x.strip().replace(".", "", 1).isdigit()


def read_vcds(csv):
    """The newest part's last full row as {key: value}, and the 014 summary."""
    parts = glob.glob(csv[:-4] + "*.CSV") or glob.glob(csv[:-4] + "*.csv")
    if not parts:
        return None, None
    path = max(parts, key=os.path.getmtime)
    try:
        with open(path, encoding="cp1250", errors="replace") as fh:
            rows = [r for r in fh.read().splitlines() if r.strip()]
    except OSError:
        return None, None
    if len(rows) < 7:
        return None, None
    m = re.search(r"(\d\d):(\d\d):(\d\d)", rows[0])
    start = int(m.group(1)) * 3600 + int(m.group(2)) * 60 + int(m.group(3)) if m else None
    full = [r.split(",") for r in rows[5:] if len(r.split(",")) >= 16 and is_time(r.split(",")[1])]
    if not full:
        return None, None
    last = full[-1]
    n1, n2 = rows[3].split(","), rows[4].split(",")
    values = {}
    for i in range(1, len(last)):
        lab = " ".join(x.strip() for x in (n1[i] if i < len(n1) else "",
                                           n2[i] if i < len(n2) else "") if x.strip())
        for key, needle in VCDS_KEYS:
            if key not in values and needle in lab:
                values[key] = last[i].strip()
    tl = float(last[1])
    minute = [r for r in full if tl - float(r[1]) <= 60]
    first = next((r for r in full if total014(r) > 0), None)
    summary = {
        "a": sum(1 for r in minute if r[5].strip().startswith("aktiv")),
        "n": len(minute),
        "z": sum(1 for r in minute if total014(r) > 0),
        "mx": max((total014(r) for r in minute), default=0),
        "first": None,
    }
    if first is not None:
        clock = "t = %s s" % first[1].strip()
        if start is not None:
            s = int(start + float(first[1]))
            clock = "%02d:%02d:%02d" % (s // 3600 % 24, s // 60 % 60, s % 60)
        summary["first"] = (total014(first), clock)
    return values, summary


def table(lw, fuel, vcds, s014, L, lang, stop_min, pairs=False, maf=None):
    """At a standstill the idle's rows first, then temperatures, engine
    speed and fuel; while driving temperatures, engine speed, speed and
    fuel. The rest (VCDS) after, the time always on top."""
    m = LW_RE.match(lw)
    if not m:
        return "| | |\n|---|---|\n| livewatch | %s |" % lw
    hm, oil, cool, rpm, kmh, rest = m.groups()
    st = STOP_RE.search(rest)
    rows = []

    def r014():
        out = []
        if vcds and ("t014" in vcds or "d014" in vcds):
            out.append((L["t014d"], "%s, %s" % (vcds.get("t014", "?"), vcds.get("d014", "?"))))
        if s014:
            out.append((L["s014"], L["s014_v"].format(**{k: s014[k] for k in ("a", "n", "z", "mx")})))
            out.append((L["first014"], L["first014_v"].format(v=s014["first"][0], clock=s014["first"][1])
                        if s014["first"] else L["never"]))
        return out

    temps = (L["temps"], f"{cool} / {oil} °C")
    speed_rpm = (L["rpm"], f"{rpm} rpm" if lang == "en" else f"{rpm} ot/min")
    if st:
        mins = float(st.group(1))
        left = stop_min - mins
        txt = (L["left"].format(m=num(lang, st.group(1)), t=f"{stop_min:g}",
                                l=num(lang, f"{left:.1f}")) if left > 0 else
               L["done"].format(m=num(lang, st.group(1)), t=f"{stop_min:g}"))
        rows.append((L["stop"], "**%s**" % txt))
        cy = CYL_RE.search(rest)
        if cy and (pairs or cy.group(3)):
            sh = {k: float(v.rstrip("%")) for k, v in (p.split(":") for p in cy.group(1).split())}
            txt = "  ".join("%s %s" % (k, num(lang, f"{sh[a] + sh[b]:+.1f}").replace("-", "−"))
                            for k, a, b in (("1+4", "1", "4"), ("2+3", "2", "3")))
            rows.append((L["pairs"], "%s %%" % txt))
            rows.append((L["block"], L["block_v"].format(b=cy.group(4), s=cy.group(5))))
        elif cy:
            shares = "  ".join("%s %s" % (k, num(lang, val).replace("%", "").replace("-", "−"))
                               for k, val in (part.split(":") for part in cy.group(1).split()))
            rows.append((L["slots"], "%s %%" % shares))
            rows.append((L["weakest"], L["weakest_v"].format(
                k=cy.group(2), n="", b=cy.group(4), s=cy.group(5))))
        else:
            rows.append((L["slots"], L["noblock"]))
        rows.append((L["ih"], L["ih_v"].format(v=st.group(2), e=st.group(4), s=st.group(3))))
        rows.append((L["misf"], L["misf_v"].format(m=st.group(5), s=st.group(6), a=num(lang, st.group(7)))))
        rows += r014()
        if maf:
            rows.append((L["mafst"], maf))
        rows += [temps, speed_rpm, (L["fuel"], fuel)]
    else:
        rows += [temps, speed_rpm, (L["speed"], f"{kmh} km/h"), (L["fuel"], fuel),
                 (L["mode"], L["driving"])]
        if maf:
            rows.append((L["mafst"], maf))
    if vcds:
        for key in ("load", "maf", "throttle", "spark"):
            if key in vcds:
                rows.append((L[key], num(lang, vcds[key]).replace("-", "−") + UNITS[key]))
        if "lambda" in vcds or "probe" in vcds:
            rows.append((L["lambda"], "%s %% / %s V" % (num(lang, vcds.get("lambda", "?")).replace("-", "−"),
                                                         num(lang, vcds.get("probe", "?")))))
    else:
        rows.append((L["vcds"], L["norow"]))
    if not st:
        rows += r014()
    return f"| **{L['time']}** | **{hm}** |\n|---|---|\n" + "\n".join(f"| {a} | {b} |" for a, b in rows)


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__.split("\n\n")[0])
    ap.add_argument("capture", help="the capture usbtin_capture.py is writing")
    ap.add_argument("vcds", help="the --out given to vcds_log.py (its parts -2, -3 ... are found)")
    ap.add_argument("--lang", choices=sorted(LABELS), default="en")
    ap.add_argument("--stop-min", type=float, default=25.0,
                    help="the warm stop's length the stop row counts down to")
    ap.add_argument("--every", type=float, default=60.0, help="seconds between tables")
    ap.add_argument("--once", action="store_true", help="one table and exit")
    ap.add_argument("--pairs", action="store_true",
                    help="only the pair sums 1+4 and 2+3, never single slots: for an "
                         "image that moves the fuel factor between cylinders, where the "
                         "strongest slot may not be 2 (unnamed blocks get pairs anyway)")
    a = ap.parse_args(argv)
    try:
        sys.stdout.reconfigure(encoding="utf-8")
    except AttributeError:
        pass
    L = LABELS[a.lang]
    while True:
        lw = subprocess.run([sys.executable, LIVEWATCH, a.capture, "--once"],
                            capture_output=True, text=True).stdout.strip()
        try:
            frames = read_frames(a.capture)
            fuel = fuel_line(frames, L, a.lang)
        except Exception as e:  # a half-written line must not end the watch
            frames, fuel = None, "? (%s)" % e
        try:
            maf = maf_line(frames, L, a.lang) if frames else None
        except Exception as e:
            maf = "? (%s)" % e
        try:
            vcds, s014 = read_vcds(a.vcds)
        except Exception:
            vcds, s014 = None, None
        print(table(lw, fuel, vcds, s014, L, a.lang, a.stop_min, a.pairs, maf), flush=True)
        if a.once:
            return 0
        time.sleep(a.every)


if __name__ == "__main__":
    sys.exit(main())
