#!/usr/bin/env python3
"""The engine ECU's flash image: read it, check it, and make Stage Z.

Not the canfuel firmware: this is the car's own engine ECU (Bosch Motronic
M5.9.2, VW 06A 906 018 EJ, software 1037352075, AM29F200, 256 KB). See
ecu/README.md for what everything means and why.

    python m59img.py info FILE            ident, sizes, SHA-256, checksums
    python m59img.py tables FILE          every table and curve the walk finds
    python m59img.py table FILE ADDR      one 2-D table with its axes
    python m59img.py compare A B          the bytes that differ
    python m59img.py calcheck CAL FULL    a calibration read (0x0000-0xBFFF)
                                          against a whole image
    python m59img.py stagez ORIG OUT [--steps N] [--advance] [--idle-only]
    python m59img.py verify ORIG FILE [--steps N] [--advance] [--idle-only]
    python m59img.py unpack B64 OUT --sha SHA256   an artifact's base64 file
                                          to an image, its SHA-256 checked

Images never go into the repository (VW/Bosch software, the repository is
public): keep them in the scratchpad or outside the checkout.

Standard library only.
"""

import argparse
import hashlib
import sys

SIZE = 0x40000                     # AM29F200, 256 KB
CAL_END = 0xC000                   # what `ecuflash kwp read cal` returns
# Where the held read does not return flash (calcheck, measured 11/12)
HELD_READ_WINDOWS = ((0x1B00, 0x1BE0, "code, read as 0xFF"),
                     (0x1F60, 0x2000, "erased, read as other data"))
SUM_ADDR = 0xBF00                  # the 16-bit byte sum, big-endian
IDENT = (0xBF06, 0xBF7A)
EXPECTED_SW = b"1037352075"
EXPECTED_PART = b"06A906018EJ"

# The original image (the tuner's file of 3/11/2026, in the ECU since then).
ORIGINAL_SHA256 = (
    "4b7b4682e54b42b218525de32c5785ceea13eb08f4ed27d0e72572b7d330ca8f")

# The idle's ignition (ecu/README.md, *The tables*): data address, row
# count, column count, and the highest row in rpm that Stage Z lowers.
# The rows' rpm are the axes as axis() reads them since 14/12/2026 (README,
# *How an axis is stored*): 0x0B850 600/760/960/1280/1800/3000/4000 and
# 0x0B87B 600/720/960/1280/1360/1520/1600. Until then the same rows were
# labelled 160..9640 and 120..9640 and the limits read 1200 and 1000:
# the rows changed are the same, and so is every image.
RPM_PER_UNIT = 40                  # axis type 164, fitted to VCDS 003
DEG_PER_STEP = 0.75                # ignition, fitted to VCDS 003
DEG_OFFSET = -25.0
IGN_TABLES = (
    # (axis start, data start, rows, cols, highest rpm lowered)
    (0x0B87B, 0x0B88A, 7, 4, 1520),
    (0x0B850, 0x0B85F, 7, 4, 1280),
)
#: `--idle-only` keeps the rows below this as the original's: 600 and 720
#: in 0x0B87B, 600 and 760 in 0x0B850. A decision of 12/12 (`67` cranked
#: 1,120 ms against 672 on `66`) took them for cranking rows, on the axes
#: as they were read then (120/160 and 360, the limit 400). **They are the
#: warm idle's own rows**: `stagez-8-idle.bin` left 003's advance at the
#: warm stop at the original's (`70`; ecu/README.md, *Which rows the idle
#: runs on*). So `--idle-only` changes the spark above the idle, not at it.
IDLE_ONLY_BELOW_RPM = 800
IDLE_TARGET = 0x0A283              # the first of four idle-speed curves

# Where the sum is rebalanced: the block the 2018 remap used for the same
# purpose (0xFF erased flash after the calibration, inside every summed
# range). 257 bytes, 0x0BD00 to 0x0BE00 inclusive.
BALANCE = (0x0BD00, 0x0BE01)


# --------------------------------------------------------------- the sums

def byte_sum(img, lo=0, hi=None):
    return sum(img[lo:len(img) if hi is None else hi])


def m59_sum(img, hole_end=0x2020):
    """The checksum stored at 0xBF00, as NefMoto's ECUFlasher computes it.

    FirstWakeFlash.cs, M38M59ByteSum: bytes 0x200..0xBEFF less 0x400-0x4FF,
    0x1B00-0x1BFF and 0x1F00..hole_end-1, plus 0xC000..0x3BFFF on a 256 KB
    image, low 16 bits. hole_end 0x2020 reproduces this ECU's stored word
    (checked on the original, 11/12/2026); 0x2000 does not.
    """
    s = (byte_sum(img, 0x200, SUM_ADDR) - byte_sum(img, 0x400, 0x500)
         - byte_sum(img, 0x1B00, 0x1C00) - byte_sum(img, 0x1F00, hole_end))
    s += byte_sum(img, 0xC000, 0x3C000 if len(img) == SIZE else 0x20000)
    return s & 0xFFFF


def stored_sum(img):
    return int.from_bytes(img[SUM_ADDR:SUM_ADDR + 2], "big")


def hole_end(img):
    """Where NefMoto ends the hole after 0x1F00 (FirstWakeFlash.cs,
    M38M59HoleEnd): the first `00 1F` (a compare with #0x1F00) followed
    within 2..11 bytes by `65 lo hi F4` (ADD RWF4,#imm16) with imm 0x100 or
    0x120 gives 0x1F00 + imm; nothing found gives 0x2020.

    Returns (end, address of the compare, address of the ADD) — the last
    two None on the fallback. In this ECU's original the scan finds the
    ECU's own code at 0x2F261 / 0x2F269 with 0x120 (11/12/2026).
    """
    n = len(img)
    for i in range(0, n - 8):
        if img[i] != 0x00 or img[i + 1] != 0x1F:
            continue
        for j in range(i + 2, min(i + 12, n - 3)):
            if img[j] != 0x65 or img[j + 3] != 0xF4:
                continue
            imm = img[j + 1] | (img[j + 2] << 8)
            if imm in (0x100, 0x120):
                return 0x1F00 + imm, i, j
    return 0x2020, None, None


def marked(img):
    """NefMoto's calibration marker (HasCalibrationMarker)."""
    return ((img[0x6900] == 0x00 and img[0x6901] == ord("i"))
            or (img[0x7400] == 0x00 and img[0x7401] == ord("t"))
            or (img[0x6C00] == 0x00 and img[0x6C01] == ord("l")))


def nefmoto_prepare(img):
    """The image as NefMoto's full write sends it (PrepareImage): 0x000-0x1FF
    and 0x400-0x4FF filled with 0xFF, then — for an unmarked image whose
    ident names M3.8 or M5.9 — the 0xBF00 word rewritten from the sum with
    the hole hole_end() finds. Equal to the file means the ECU receives
    exactly the file.
    """
    out = bytearray(img)
    out[0:0x200] = b"\xff" * 0x200
    out[0x400:0x500] = b"\xff" * 0x100
    idt = bytes(out[IDENT[0]:IDENT[1]])
    if not marked(out) and len(out) in (0x20000, 0x40000) and (
            b"M3.8" in idt or b"M5.9" in idt):
        v = m59_sum(out, hole_end(out)[0])
        out[SUM_ADDR:SUM_ADDR + 2] = v.to_bytes(2, "big")
    return bytes(out)


# --------------------------------------------------------------- structure

def axis(img, o):
    """An axis at o: (type, count, points, end) or None.

    The bytes after the count are steps, and **the last one only fills the
    sum up towards 256**: the first point is 256 less the sum of them all,
    each next point one step on, and the last step is used for nothing
    else (ecu/README.md, *How an axis is stored*: measured on `70`, on the
    idle speed against the coolant, and seen in the round figures every
    axis then gives). Until 14/12/2026 this returned the running sum of
    the steps, which names every row one place and a constant off.
    """
    if o + 2 > len(img):
        return None
    t, n = img[o], img[o + 1]
    if t < 128 or not 2 <= n <= 16 or o + 2 + n > len(img):
        return None
    inc = img[o + 2:o + 2 + n]
    if any(x == 0 for x in inc[1:]):
        return None
    total = sum(inc)
    if total > 255:
        return None
    pts, c = [], 256 - total
    for x in inc:
        pts.append(c)
        c += x
    return t, n, pts, o + 2 + n


def table(img, o):
    """A 2-D table at o: (row axis, column axis, data start, rows of data)."""
    r = axis(img, o)
    if not r:
        raise ValueError(f"no axis at 0x{o:05X}")
    c = axis(img, r[3])
    if not c:
        raise ValueError(f"no second axis at 0x{r[3]:05X}")
    start = c[3]
    rows = [list(img[start + i * c[1]:start + (i + 1) * c[1]])
            for i in range(r[1])]
    return r, c, start, rows


def walk(img, lo=0x8000, hi=0x10000):
    """Every 2-D table and curve whose end lands on another axis."""
    cands = {o: a for o in range(lo, hi) for a in [axis(img, o)] if a}
    seconds = {a[3] for a in cands.values() if a[3] in cands}
    found = []
    for o, (t, n, pts, e) in sorted(cands.items()):
        if o in seconds:
            continue
        if e in cands:
            t2, n2, pts2, e2 = cands[e]
            end = e2 + n * n2
            if end in cands:
                found.append(("2d", o, t, pts, t2, pts2, e2))
        elif e + n in cands:
            found.append(("1d", o, t, pts, list(img[e:e + n])))
    return found


# --------------------------------------------------------------- Stage Z

def stagez(orig, steps, idle_only=False):
    """The idle's ignition lowered by `steps`, the byte sum kept.

    `idle_only` leaves the rows below `IDLE_ONLY_BELOW_RPM` as they are.
    A negative `steps` raises it instead (the advance image, ecu/README.md,
    *The opposite direction*). Returns (image, list of (addr, old, new)).
    Refuses anything but the original image.
    """
    if hashlib.sha256(orig).hexdigest() != ORIGINAL_SHA256:
        raise ValueError("not the original image (SHA-256 differs)")
    if not 1 <= abs(steps) <= 10:
        raise ValueError("steps must be 1..10 either way (0.75 degrees each)")
    img = bytearray(orig)
    changes = []
    for ax, data, nr, nc, top in IGN_TABLES:
        r, c, start, rows = table(img, ax)
        if start != data or r[1] != nr or c[1] != nc:
            raise ValueError(f"table at 0x{ax:05X} is not where expected")
        for i, rpm_units in enumerate(r[2]):
            if rpm_units * RPM_PER_UNIT > top:
                continue
            if idle_only and rpm_units * RPM_PER_UNIT < IDLE_ONLY_BELOW_RPM:
                continue
            for j in range(nc):
                a = start + i * nc + j
                new = min(0xFF, max(0, img[a] - steps))
                if new != img[a]:
                    changes.append((a, img[a], new))
                    img[a] = new
    removed = sum(old - new for _, old, new in changes)
    # Keep the 16-bit sum by writing the 0xFF block lower, as the 2018
    # remap did (it took 65536 + its own change out of it): lowered cells
    # take 65536 - removed out of it, raised cells exactly what they added.
    take = (-removed) & 0xFFFF
    lo, hi = BALANCE
    if any(b != 0xFF for b in img[lo:hi]):
        raise ValueError("the balance block is not erased flash")
    for a in range(lo, hi):
        t = min(0xFF, take)
        img[a] = 0xFF - t
        take -= t
        if take == 0:
            break
    if take:
        raise ValueError("the balance block cannot hold the difference")
    return bytes(img), changes


# --------------------------------------------------------------- checks

def ident(img):
    return bytes(img[IDENT[0]:IDENT[1]]).decode("latin-1")


def verify(orig, img, steps, idle_only=False):
    """Every check a Stage Z image must pass. Returns a list of failures."""
    bad = []
    if len(img) != SIZE:
        bad.append(f"size {len(img)}, not {SIZE}")
        return bad
    if ident(img) != ident(orig):
        bad.append("ident differs")
    if EXPECTED_SW not in img[IDENT[0]:IDENT[1]]:
        bad.append("software number missing")
    if (byte_sum(img) & 0xFFFF) != (byte_sum(orig) & 0xFFFF):
        bad.append("16-bit byte sum of the whole image differs")
    if (byte_sum(img, 0, CAL_END) & 0xFFFF) != (
            byte_sum(orig, 0, CAL_END) & 0xFFFF):
        bad.append("16-bit byte sum of 0x0000-0xBFFF differs")
    if m59_sum(img) != stored_sum(img):
        bad.append("0xBF00 word does not match the sum")
    if stored_sum(img) != stored_sum(orig):
        bad.append("0xBF00 word changed")
    if marked(img):
        bad.append("a NefMoto calibration marker is set")
    if nefmoto_prepare(img) != img:
        bad.append("NefMoto's write would change the image")
    ref, _ = stagez(orig, steps, idle_only)
    if img != ref:
        diff = [a for a in range(SIZE) if img[a] != ref[a]]
        bad.append(f"{len(diff)} bytes differ from Stage Z at {steps} steps"
                   f" (negative: raised)"
                   + (", idle rows only" if idle_only else ""))
    allowed = set()
    for ax, data, nr, nc, top in IGN_TABLES:
        allowed.update(range(data, data + nr * nc))
    allowed.update(range(*BALANCE))
    stray = [a for a in range(SIZE) if img[a] != orig[a] and a not in allowed]
    if stray:
        bad.append(f"{len(stray)} bytes changed outside the two tables and "
                   f"the balance block, first 0x{stray[0]:05X}")
    return bad


# --------------------------------------------------------------- printing

def deg(v):
    return v * DEG_PER_STEP + DEG_OFFSET


def print_table(img, o, show_deg=False):
    r, c, start, rows = table(img, o)
    print(f"0x{o:05X}: rows type {r[0]}, columns type {c[0]}, "
          f"data at 0x{start:05X}")
    print("  rpm   " + "".join(f"{x:>7d}" for x in c[2]))
    for p, row in zip(r[2], rows):
        cells = "".join(
            (f"{deg(v):7.2f}" if show_deg else f"{v:7d}") for v in row)
        print(f"{p * RPM_PER_UNIT:6d} {cells}")


def load(path):
    with open(path, "rb") as f:
        return f.read()


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    sub = ap.add_subparsers(dest="cmd", required=True)
    s = sub.add_parser("info"); s.add_argument("file")
    s = sub.add_parser("tables"); s.add_argument("file")
    s = sub.add_parser("table"); s.add_argument("file"); s.add_argument("addr")
    s.add_argument("--deg", action="store_true",
                   help="print ignition cells in degrees (fitted scale)")
    s = sub.add_parser("compare"); s.add_argument("a"); s.add_argument("b")
    s = sub.add_parser("calcheck"); s.add_argument("cal"); s.add_argument("full")
    s = sub.add_parser("unpack"); s.add_argument("b64"); s.add_argument("out")
    s.add_argument("--sha", required=True, help="the SHA-256 the artifact lists")
    for name in ("stagez", "verify"):
        s = sub.add_parser(name)
        s.add_argument("orig")
        s.add_argument("out" if name == "stagez" else "file")
        s.add_argument("--steps", type=int, default=4)
        s.add_argument("--advance", action="store_true",
                       help="raise the cells by --steps instead")
        s.add_argument("--idle-only", action="store_true",
                       help="leave the rows under 800 rpm alone -- the warm "
                            "idle's own (read 13/12): the idle's spark "
                            "stays the original's")
    a = ap.parse_args(argv)

    if a.cmd == "unpack":
        import base64
        with open(a.b64, "rb") as f:
            img = base64.b64decode(b"".join(f.read().split()))
        sha = hashlib.sha256(img).hexdigest()
        if sha != a.sha.lower():
            print(f"REFUSED: SHA-256 {sha}, expected {a.sha}")
            return 1
        with open(a.out, "wb") as f:
            f.write(img)
        print(f"{a.out}: {len(img)} bytes, SHA-256 matches")
        return 0
    if a.cmd == "info":
        img = load(a.file)
        print(f"file      {a.file}")
        print(f"size      {len(img)}")
        print(f"sha256    {hashlib.sha256(img).hexdigest()}")
        print(f"original  {hashlib.sha256(img).hexdigest() == ORIGINAL_SHA256}")
        if len(img) >= IDENT[1]:
            print(f"ident     {ident(img)}")
        if len(img) == SIZE:
            end, i, j = hole_end(img)
            where = (f"found at 0x{i:05X}/0x{j:05X}" if i is not None
                     else "not found, the fallback")
            print(f"0xBF00    stored 0x{stored_sum(img):04X}, computed "
                  f"0x{m59_sum(img, end):04X} (hole to 0x{end:04X}, {where})")
            same = nefmoto_prepare(img) == img
            print(f"NefMoto   {'writes the file unchanged' if same else 'WOULD CHANGE THE FILE'}")
        print(f"byte sum  0x{byte_sum(img) & 0xFFFF:04X} (whole), "
              f"0x{byte_sum(img, 0, CAL_END) & 0xFFFF:04X} (0x0000-0xBFFF)")
        return 0
    if a.cmd == "tables":
        for t in walk(load(a.file)):
            if t[0] == "2d":
                _, o, t1, p1, t2, p2, e = t
                print(f"0x{o:05X} 2d {len(p1)}x{len(p2)} rows t{t1} {p1} "
                      f"cols t{t2} {p2} data 0x{e:05X}")
            else:
                _, o, t1, p1, data = t
                print(f"0x{o:05X} 1d t{t1} {p1} -> {data}")
        return 0
    if a.cmd == "table":
        print_table(load(a.file), int(a.addr, 16), a.deg)
        return 0
    if a.cmd == "compare":
        x, y = load(a.a), load(a.b)
        n = min(len(x), len(y))
        diff = [i for i in range(n) if x[i] != y[i]]
        print(f"sizes {len(x)} / {len(y)}, {len(diff)} bytes differ")
        for i in diff[:200]:
            print(f"  0x{i:05X}: {x[i]:3d} -> {y[i]:3d}")
        return 0 if not diff and len(x) == len(y) else 1
    if a.cmd == "calcheck":
        cal, full = load(a.cal), load(a.full)
        n = min(len(cal), CAL_END)
        # ECUFlasher fills 0x000-0x1FF and 0x400-0x4FF with 0xFF when it
        # writes; compare from 0x200 and skip 0x400-0x4FF.
        skip = set(range(0, 0x200)) | set(range(0x400, 0x500))
        # The held KWP1281 read does not return flash in two windows (the
        # blue cable's read of 11/12, every block answered): 0x1B00-0x1BDF
        # comes back as 0xFF over program code, and 0x1F60-0x1FFF, erased
        # in the image, comes back holding data the flash cannot hold
        # unprogrammed. Decision: both skipped, and each reported, so a
        # read that does return them is seen.
        for lo, hi, what in HELD_READ_WINDOWS:
            seg = cal[lo:min(hi, n)]
            state = ("all 0xFF" if seg and all(b == 0xFF for b in seg)
                     else "equal to the image" if seg == full[lo:min(hi, n)]
                     else "other bytes")
            print(f"skipped 0x{lo:04X}-0x{hi-1:04X} ({what}): read {state}")
            skip |= set(range(lo, hi))
        diff = [i for i in range(n) if i not in skip and cal[i] != full[i]]
        print(f"calibration read {len(cal)} bytes; compared 0x0200-0x{n-1:04X}"
              f" less 0x0400-0x04FF and the windows above;"
              f" {len(diff)} bytes differ")
        for i in diff[:50]:
            print(f"  0x{i:05X}: read {cal[i]:3d}, image {full[i]:3d}")
        if len(cal) != CAL_END:
            print(f"WARNING: expected {CAL_END} bytes")
        return 0 if not diff and len(cal) == CAL_END else 1
    if a.cmd == "stagez":
        orig = load(a.orig)
        steps = -a.steps if a.advance else a.steps
        img, changes = stagez(orig, steps, a.idle_only)
        bad = verify(orig, img, steps, a.idle_only)
        if bad:
            print("REFUSED:", "; ".join(bad))
            return 1
        with open(a.out, "wb") as f:
            f.write(img)
        print(f"{len(changes)} cells "
              f"{'raised' if a.advance else 'lowered'} by {a.steps} steps "
              f"({a.steps * DEG_PER_STEP:.2f} degrees)")
        if a.idle_only:
            print("NOTE: --idle-only keeps the rows the warm idle runs on "
                  "(ecu/README.md, *Which rows the idle runs on*): the "
                  "warm idle's spark stays the original's")
        for o, *_ in IGN_TABLES:
            print_table(img, o, show_deg=True)
        print(f"sha256 {hashlib.sha256(img).hexdigest()}")
        return 0
    if a.cmd == "verify":
        orig, img = load(a.orig), load(a.file)
        bad = verify(orig, img, -a.steps if a.advance else a.steps,
                     a.idle_only)
        print("OK" if not bad else "FAILED: " + "; ".join(bad))
        return 0 if not bad else 1
    return 2


if __name__ == "__main__":
    sys.exit(main())
