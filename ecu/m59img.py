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
    python m59img.py shaped ORIG OUT --recipe NAME   a shaped image (RECIPES)
    python m59img.py verify ORIG FILE --recipe NAME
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
#: The four idle-speed curves (ecu/README.md, *The tables*): axis type 155
#: (the coolant, -30 / 0 / 20 / 85 degC), data 10 rpm a unit.
IDLE_CURVES = (0x0A283, 0x0A28D, 0x0A297, 0x0A2A1)
IDLE_CURVE_ORIG = (117, 95, 82, 78)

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


# --------------------------------------------------------------- shaped

#: The shaped images (docs/engine-health/plan.md Part 2, *`ecu7` and
#: `ecu8`*: why each cell). A recipe is a base -- None for the original,
#: or Stage Z's `steps` -- then rows of 0x0B850 set to absolute values
#: (rpm -> value, all four load columns alike) and, optionally, the four
#: idle-speed curves set to absolute values. The builder refuses a cell
#: whose original value is not the one listed in `ORIG_ROWS`.
ORIG_ROWS = {600: 40, 760: 39, 960: 39, 1280: 39}
#: The per-cylinder fuel factor (README, *The per-cylinder fuel factor*):
#: the mask of the cylinders that take it, bit i the i-th in firing order
#: (1, 3, 4, 2), and the data of its map 0x092CC, 6 rpm rows (800, 1000,
#: 1480, 2000, 3000, 4000) x 8 load columns, 128 = 1.0. A recipe's
#: `cells` sets single bytes, each checked against the original first.
CYL_MASK = 0x06D8C
FUEL_MAP_DATA = 0x092DE
#: The lambda controller's gain maps (README, *The lambda controller*):
#: the ramp, map 0x0A57F (first row 800 rpm), and the jump, map 0x0A5D3
#: (first row 840 rpm), load columns `A6` 30 / 35 / 46 ...; their data.
LAMBDA_RAMP_DATA = 0x0A593
LAMBDA_JUMP_DATA = 0x0A5E7
#: Misfire detection's load gate (README, *Misfire detection*): the curve
#: of slot 0x0098 at 0x09376, eight engine speeds (800, 1,000, 1,520 ...
#: 6,000 rpm), `A6` below which no misfire is counted; its data, and the
#: two cells the warm idle runs between, 30 and 32 -> 26 (plan.md Part 2,
#: *Misfire detection's load gate*: the idle's `A6` with the spark 8
#: steps earlier sits on 30, so detection drops out for a quarter of it).
MISFIRE_GATE_DATA = 0x09380
MISFIRE_GATE = {MISFIRE_GATE_DATA: (30, 26), MISFIRE_GATE_DATA + 1: (32, 26)}
#: The altitude factor held still (README, *The altitude factor, the
#: throttle model and the cap*): the learning window's lower throttle limit
#: above any throttle, so nothing is learnt; the overrun's upward steps at
#: zero; the reset value 0x7300 (0.898) -> 0x7B00 (0.961).
ALTITUDE_HOLD = {
    **{0x08C9F + a: (o, 255) for a, o in enumerate((185, 58, 58, 58, 58))},
    **{0x08C7D + a: (o, 0) for a, o in enumerate((16, 32, 47))},
    0x06D7F: (0x73, 0x7B),
}
#: The throttle model's twin maps (README, *The throttle model*; rows the
#: engine speed, columns the throttle `B9`, 16 x 16) and where their data
#: start; and **the fit to the throttle body of 2/10** (plan.md Part 2,
#: *The throttle model's fit*; `tools/altfactor.py --fit`, 16/12): the
#: `B9` a column stands at -> the `B9` at which the original model holds
#: the air this body lets in there. One curve for every engine speed: the
#: logs' air against the model reads as an angle misread, the same at
#: every speed they cover. A cell of a remapped column becomes its own
#: row of the image read at that `B9` -- no byte of the image is kept
#: here. Columns not listed stay (3 and 5 degrees: the idle air's and
#: the overrun's; 10 degrees and from 45: the fit moves them by under a
#: count of `B9` or has no samples).
THROTTLE_MODELS = {0x08E08: 0x08E2C, 0x09050: 0x09074}
THROTTLE_SIZE = 16
THROTTLE_REMAP = {35: 33, 46: 39, 69: 48, 81: 63, 92: 88}


def remap_rows(cols, rows, remap):
    """`rows` with each column listed in `remap` read off its own row at
    the remapped axis value: linear between the row's cells, the ends
    held, rounded half up -- in whole numbers, as on any machine."""
    out = [list(r) for r in rows]
    for col, at in remap.items():
        if col not in cols:
            raise ValueError(f"the axis has no column at {col}")
        j = cols.index(col)
        k = max(i for i, c in enumerate(cols) if c <= at) if at >= cols[0] else 0
        k = min(k, len(cols) - 2)
        num, den = min(max(at, cols[0]), cols[-1]) - cols[k], cols[k + 1] - cols[k]
        for row, new in zip(rows, out):
            new[j] = (2 * (row[k] * den + (row[k + 1] - row[k]) * num) + den) // (2 * den)
    return out


RECIPES = {
    # ecu7: the idle's spark tilted about 760-780 rpm, its level kept.
    "steep": dict(base=None,
                  rows={600: 48, 760: 39, 960: 27, 1280: 27}, idle=None),
    # ecu8 if steep.bin stays: the same tilt moved 80 rpm up with the
    # idle (every row of it +5 steps but 1,280's, which steep.bin already
    # holds at 27), so 860 rpm gets steep.bin's spark at 780.
    "idle860-steep": dict(base=None,
                          rows={600: 53, 760: 44, 960: 32, 1280: 27},
                          idle=(117, 95, 86, 86)),
    # ecu8 if stagez-10.bin stays: its spark, flat through 860 rpm.
    "idle860-z10": dict(base=10, rows={}, idle=(117, 95, 86, 86)),
    # fuel3: on the original, cylinder 3 alone takes the per-cylinder fuel
    # factor, raised to 148 (+15.6 %) at 800 and 1,000 rpm (README, *The
    # per-cylinder fuel factor*; plan.md Part 2, *`fuel3`*).
    "fuel3": dict(base=None, rows={}, idle=None, cells=dict(
        [(CYL_MASK, (0x05, 0x02))]
        + [(FUEL_MAP_DATA + a, (o, 148)) for a, o in enumerate(
            (130, 129, 128, 128, 128, 128, 128, 128,
             130, 130, 130, 129, 129, 129, 128, 128))])),
    # fuel13: on the original, cylinders 1 and 3 take the factor (mask
    # 03: bit 0 is 1, bit 1 is 3), 138 (+7.8 %) at 800 and 1,000 rpm:
    # the four factors sum to 532 as on `76` (fuel3: 148 + 3 x 128), so
    # the loop takes the same back and 2 and 4 run as on `76`; even, as
    # the code keeps 2 x floor(m / 2) (MULUB, then ADDB F1,F1 at 0x1F0A6,
    # the coolant curve 128). `76` mended 3 and took 1 down once 1 lost
    # the factory's share and the loop's (plan.md Part 2, *`fuel13`*).
    "fuel13": dict(base=None, rows={}, idle=None, cells=dict(
        [(CYL_MASK, (0x05, 0x03))]
        + [(FUEL_MAP_DATA + a, (o, 138)) for a, o in enumerate(
            (130, 129, 128, 128, 128, 128, 128, 128,
             130, 130, 130, 129, 129, 129, 128, 128))])),
    # fuel34: on the original, cylinders 3 and 4 take the factor (mask
    # 06: bit 1 is 3, bit 2 is 4), 138 at 800 and 1,000 rpm, the sum 532
    # as on `76` and `77`. `77` (fuel13) gave the real 1 its share and the
    # weak half of pair 1/4 stayed weak (pairscan 9.6 per 1000 against
    # 11.8 on `76`): the weak one of the pair is 4, which no recipe had
    # fed yet (plan.md Part 2, *`fuel34`*).
    "fuel34": dict(base=None, rows={}, idle=None, cells=dict(
        [(CYL_MASK, (0x05, 0x06))]
        + [(FUEL_MAP_DATA + a, (o, 138)) for a, o in enumerate(
            (130, 129, 128, 128, 128, 128, 128, 128,
             130, 130, 130, 129, 129, 129, 128, 128))])),
    # fuel134 (chosen 15/12, the value 138 decided): cylinders 1, 3 and 4 take the
    # factor (mask 07), 138 at 800 and 1,000 rpm -- 3 kept fed and both
    # of pair 1/4 given their share back, 2 alone without; the sum 542
    # (plan.md Part 2, *`fuel134`*).
    "fuel134": dict(base=None, rows={}, idle=None, cells=dict(
        [(CYL_MASK, (0x05, 0x07))]
        + [(FUEL_MAP_DATA + a, (o, 138)) for a, o in enumerate(
            (130, 129, 128, 128, 128, 128, 128, 128,
             130, 130, 130, 129, 129, 129, 128, 128))])),
    # fuel134b (one of the owner's options after `79`, plan.md Part 1):
    # the mask of fuel134, the rows at 134 -- 2 about -3.4 % after the
    # loop, what it held on `77` and `78`, and 1, 3, 4 +1.1 %; the sum 530
    # (plan.md Part 2, *The choice after `fuel134`*).
    "fuel134b": dict(base=None, rows={}, idle=None, cells=dict(
        [(CYL_MASK, (0x05, 0x07))]
        + [(FUEL_MAP_DATA + a, (o, 134)) for a, o in enumerate(
            (130, 129, 128, 128, 128, 128, 128, 128,
             130, 130, 130, 129, 129, 129, 128, 128))])),
    # fuel134-adv4 (the owner, 15/12 night: the repeat of fuel134 left
    # out, the spark on top at once; plan.md Part 2, *The spark on top*):
    # fuel134's factor and, on the same image, both idle spark tables 4
    # steps earlier (3 degrees in the tables) on every row `stagez
    # --steps 4 --advance` raises -- the series' `advance-4` cells.
    "fuel134-adv4": dict(base=-4, rows={}, idle=None, cells=dict(
        [(CYL_MASK, (0x05, 0x07))]
        + [(FUEL_MAP_DATA + a, (o, 138)) for a, o in enumerate(
            (130, 129, 128, 128, 128, 128, 128, 128,
             130, 130, 130, 129, 129, 129, 128, 128))])),
    # fuel134-adv8 (the owner, 15/12 night: 8 at once in place of 4, the
    # spark for finer steps, dropped if the seat dislikes it): fuel134's
    # factor and the series' `advance-8` cells (6 degrees in the tables),
    # as `72` ran them on the original (plan.md Part 2, *`fuel134-adv8`*).
    "fuel134-adv8": dict(base=-8, rows={}, idle=None, cells=dict(
        [(CYL_MASK, (0x05, 0x07))]
        + [(FUEL_MAP_DATA + a, (o, 138)) for a, o in enumerate(
            (130, 129, 128, 128, 128, 128, 128, 128,
             130, 130, 130, 129, 129, 129, 128, 128))])),
    # fuel134-adv8-swing (the owner, 16/12: the smaller swing at once;
    # plan.md Part 2, *The lambda loop in the code*): fuel134-adv8 and,
    # on the same image, the lambda controller's two gain maps lower in
    # the two cells the warm idle runs between (`A6` 30 and 35 on each
    # map's first row; README, *The lambda controller*) -- the ramp
    # 11 -> 8, the jump 35 -> 28, so 8 / 28 act where 10 / 34 did (the
    # code keeps 2 x floor(raw / 2)).
    "fuel134-adv8-swing": dict(base=-8, rows={}, idle=None, cells=dict(
        [(CYL_MASK, (0x05, 0x07))]
        + [(FUEL_MAP_DATA + a, (o, 138)) for a, o in enumerate(
            (130, 129, 128, 128, 128, 128, 128, 128,
             130, 130, 130, 129, 129, 129, 128, 128))]
        + [(LAMBDA_RAMP_DATA + a, (11, 8)) for a in range(2)]
        + [(LAMBDA_JUMP_DATA + a, (35, 28)) for a in range(2)])),
}
# fuel134-adv8-swing6 (the owner's question, 16/12 night: a larger step;
# plan.md Part 2, *A larger step, asked*): the same four cells, the ramp
# 11 -> 6 and the jump 35 -> 20 -- 6 / 20 act where 10 / 34 did, their
# ratio kept (34 x 16 / 10 = 54 updates, 20 x 16 / 6 = 53), since the
# ramp sets the swing's height and the ratio its period (README, *The
# lambda controller*, *The cycle at the idle*). Not on the car without
# the owner's word.
RECIPES["fuel134-adv8-swing6"] = dict(
    RECIPES["fuel134-adv8-swing"],
    cells={**RECIPES["fuel134-adv8-swing"]["cells"],
           **{LAMBDA_RAMP_DATA + a: (11, 6) for a in range(2)},
           **{LAMBDA_JUMP_DATA + a: (35, 20) for a in range(2)}})
# The altitude factor held (16/12, at the desk; plan.md Part 2, *The
# throttle model's fit*): the same nine cells on either image the swing's
# drive may keep. Not on the car without the owner's word.
for _kept in ("fuel134-adv8", "fuel134-adv8-swing"):
    RECIPES[_kept + "-alt"] = dict(
        RECIPES[_kept], cells={**RECIPES[_kept]["cells"], **ALTITUDE_HOLD})
# The throttle model fitted to the body of 2/10 (the owner, 16/12: the
# map brought to the body, the adaptation left working), alone and on
# each image the swing's cells may go with: `remap` is applied to both
# twins. Not on the car before plan.md's step names the image.
for _kept in ("fuel134-adv8", "fuel134-adv8-swing", "fuel134-adv8-swing6"):
    RECIPES[_kept + "-throttle"] = dict(RECIPES[_kept], remap=THROTTLE_REMAP)
# The image the car runs, with misfire detection's load gate at the idle
# (17/12; plan.md Part 1, *Next*): written whichever fuel
# the next image carries, never alone.
RECIPES["fuel134-adv8-swing6-throttle-gate"] = dict(
    RECIPES["fuel134-adv8-swing6-throttle"],
    cells={**RECIPES["fuel134-adv8-swing6-throttle"]["cells"],
           **MISFIRE_GATE})
# fuel34b-adv8-swing6-throttle-gate (proposed 17/12 after `85`; plan.md
# Part 2, *`fuel34b` -- the four cylinders by pair*): the same spark,
# swing, throttle model and gate, the factor on 3 and 4 alone (mask 06)
# at 134 -- after the loop 3 and 4 +2.3 %, 1 and 2 -2.3 %, where the
# image before has 1, 3, 4 +1.8 % and 2 -5.5 %. 134 and not 133: the
# code keeps 2 x floor(m / 2). Not on the car without the owner's word.
RECIPES["fuel34b-adv8-swing6-throttle-gate"] = dict(
    RECIPES["fuel134-adv8-swing6-throttle-gate"],
    cells={**RECIPES["fuel134-adv8-swing6-throttle-gate"]["cells"],
           CYL_MASK: (0x05, 0x06),
           **{FUEL_MAP_DATA + a: (o, 134) for a, o in enumerate(
               (130, 129, 128, 128, 128, 128, 128, 128,
                130, 130, 130, 129, 129, 129, 128, 128))}})
IDLE_TABLE = 0x0B850


def _balance(img, delta):
    """Write the 0xFF block lower so the 16-bit byte sum is kept; `delta`
    is what the changed cells added (negative: removed)."""
    take = delta & 0xFFFF
    lo, hi = BALANCE
    if any(b != 0xFF for b in img[lo:hi]):
        raise ValueError("the balance block is not erased flash")
    for a in range(lo, hi):
        if take == 0:
            break
        t = min(0xFF, take)
        img[a] = 0xFF - t
        take -= t
    if take:
        raise ValueError("the balance block cannot hold the difference")


# The main spark map's full-throttle corner (the owner, 17/12 evening;
# plan.md Part 2, *The spark at the top*). 0x0B72C: 16 rows of engine
# speed (720..6,520 rpm) by 16 columns of load (20..180), 0.75 deg a
# step. With the throttle model fitted the pulls read it at the load
# the engine has, where until 16/12 the capped load read
# it two columns to the left: 003's advance at full throttle
# fell 2.2 / 3.4 / 5.2 / 1.5 deg at 4,500-5,000 / -5,500 / -6,000 rpm
# and over (`81` against `85`). The corner gives back 2.2 / 3.0 / 3.0 /
# 1.5 of that: the capped days' spark to 5,500 rpm and 2 deg under it
# above, where cylinders 4 and 2 were retarding in half of their
# samples (open.md S4).
#
# Each row's steps stand on the columns its own pulls read (the owner,
# 17/12 night, before the write: "move the corner to 130-150"). `85`'s
# pulls stand at A6 138-143 at 4,500-5,000 rpm, 135-139 at 5,000-5,500,
# 127-135 at 5,500-6,000 and 117-125 above 6,000 (the tenth to the
# ninetieth of each band's samples; the audit's A011.2). So the rows at
# 4,600, 5,000 and 5,600 rpm carry their steps on 120-150 and the rows
# at 6,200 and 6,520 on 110-140, as all five did when first built for a
# load of 120-128 the pulls do not have (that corner gave 1.1 / 2.0 /
# 2.4 / 1.6 deg; never written to the car). By `85`'s samples this one
# gives 2.25 / 3.00 / 2.88 / 1.51 deg in the four bands. The cell at
# 4,600 rpm and load 150 is left: nothing above 4,700 rpm needs it, and
# under 4,700 it would add spark where 4 retards on every drive; as it
# is the pulls gain 0.25 deg at 4,000-4,500 rpm (0.75 at most), which
# the row at 4,000, untouched, fades to nothing. Columns to 110 below
# 6,000 rpm and from 160 are left. A decision on eight 020 logs, none
# of them on the fitted model, to be read on 020 again.
SPARK_MAP = 0x0B72C
SPARK_MAP_DATA = 0x0B750
SPARK_MAP_RPM = (720, 1000, 1400, 1800, 2000, 2600, 3000, 3200, 3600,
                 3800, 4000, 4600, 5000, 5600, 6200, 6520)
SPARK_MAP_LOAD = (20, 30, 40, 50, 60, 70, 80, 90, 100, 110, 120, 130,
                  140, 150, 160, 180)
#: rpm row: (its columns of load, the original's cells there, the steps
#: added to each)
WOT_STEPS = {
    4600: ((120, 130, 140), (62, 59, 57), (1, 2, 2)),
    5000: ((120, 130, 140, 150), (63, 60, 58, 57), (2, 4, 4, 2)),
    5600: ((120, 130, 140, 150), (66, 62, 59, 58), (2, 4, 4, 2)),
    6200: ((110, 120, 130, 140), (75, 73, 71, 68), (1, 2, 2, 1)),
    6520: ((110, 120, 130, 140), (79, 76, 74, 71), (1, 2, 2, 1)),
}
WOT_CELLS = {
    SPARK_MAP_DATA + 16 * SPARK_MAP_RPM.index(rpm) + SPARK_MAP_LOAD.index(load):
        (old, old + step)
    for rpm, (loads, olds, steps) in WOT_STEPS.items()
    for load, old, step in zip(loads, olds, steps)}
# The next image (the owner, 17/12 evening: the map is the next step,
# with the top's spark in it): the factor on 3 and 4 at 134, the gate
# and the spark's corner; and the same on the fuel the car runs now,
# the image to fall back on if the fuel on 3 and 4 reads worse.
for _kept in ("fuel34b-adv8-swing6-throttle-gate",
              "fuel134-adv8-swing6-throttle-gate"):
    RECIPES[_kept + "-wot"] = dict(
        RECIPES[_kept], cells={**RECIPES[_kept]["cells"], **WOT_CELLS})


def shaped(orig, name):
    """A shaped image by RECIPES[name]; returns (image, changes).

    Refuses anything but the original. A Stage Z base is built first
    (with its own balance); the shaped cells then add to the balance in
    one pass over the block, from the original's erased state.
    """
    if name not in RECIPES:
        raise ValueError(f"no recipe {name!r} (known: {', '.join(RECIPES)})")
    if hashlib.sha256(orig).hexdigest() != ORIGINAL_SHA256:
        raise ValueError("not the original image (SHA-256 differs)")
    rec = RECIPES[name]
    if rec["base"]:
        img = bytearray(stagez(orig, rec["base"])[0])
        lo, hi = BALANCE
        img[lo:hi] = orig[lo:hi]        # rebalanced below, all in one
    else:
        img = bytearray(orig)
    r, c, start, rows = table(img, IDLE_TABLE)
    rpm = [p * RPM_PER_UNIT for p in r[2]]
    for want, value in rec["rows"].items():
        if want not in rpm:
            raise ValueError(f"0x{IDLE_TABLE:05X} has no {want}-rpm row")
        i = rpm.index(want)
        for j in range(c[1]):
            a = start + i * c[1] + j
            if orig[a] != ORIG_ROWS[want]:
                raise ValueError(f"0x{a:05X} holds {orig[a]}, not the "
                                 f"original's {ORIG_ROWS[want]}")
            img[a] = value
    if rec["idle"]:
        for o in IDLE_CURVES:
            ax = axis(img, o)
            if not ax or ax[0] != 155 or ax[1] != 4:
                raise ValueError(f"no idle-speed curve at 0x{o:05X}")
            d = ax[3]
            if tuple(orig[d:d + 4]) != IDLE_CURVE_ORIG:
                raise ValueError(f"0x{d:05X}: not the original idle curve")
            img[d:d + 4] = bytes(rec["idle"])
    for a, (old, new) in rec.get("cells", {}).items():
        if orig[a] != old:
            raise ValueError(f"0x{a:05X} holds {orig[a]}, not the "
                             f"original's {old}")
        img[a] = new
    if rec.get("remap"):
        n = THROTTLE_SIZE
        for o, data in THROTTLE_MODELS.items():
            r, c, start, rows = table(orig, o)
            if (r[1], c[1], start) != (n, n, data):
                raise ValueError(f"0x{o:05X} is not the throttle model")
            for i, row in enumerate(remap_rows(c[2], rows, rec["remap"])):
                img[data + i * n:data + (i + 1) * n] = bytes(row)
    changes = [(a, orig[a], img[a]) for a in range(len(img))
               if img[a] != orig[a] and not BALANCE[0] <= a < BALANCE[1]]
    _balance(img, sum(new - old for _, old, new in changes))
    return bytes(img), changes


def shaped_cells(name):
    """Every address a recipe may change, the balance block included."""
    allowed = set(range(*BALANCE))
    rec = RECIPES[name]
    if rec["base"] or rec["rows"]:
        for ax, data, nr, nc, top in IGN_TABLES:
            allowed.update(range(data, data + nr * nc))
    if rec["idle"]:
        for o in IDLE_CURVES:
            allowed.update(range(o + 6, o + 10))
    allowed.update(rec.get("cells", {}))
    if rec.get("remap"):
        n = THROTTLE_SIZE
        for data in THROTTLE_MODELS.values():
            allowed.update(range(data, data + n * n))
    return allowed


# --------------------------------------------------------------- checks

def ident(img):
    return bytes(img[IDENT[0]:IDENT[1]]).decode("latin-1")


def verify(orig, img, steps, idle_only=False, recipe=None):
    """Every check a Stage Z image -- or, with `recipe`, a shaped image --
    must pass. Returns a list of failures."""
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
    if recipe:
        ref, _ = shaped(orig, recipe)
        what = f"the shaped image {recipe!r}"
        allowed = shaped_cells(recipe)
    else:
        ref, _ = stagez(orig, steps, idle_only)
        what = (f"Stage Z at {steps} steps (negative: raised)"
                + (", idle rows only" if idle_only else ""))
        allowed = set()
        for ax, data, nr, nc, top in IGN_TABLES:
            allowed.update(range(data, data + nr * nc))
        allowed.update(range(*BALANCE))
    if img != ref:
        diff = [a for a in range(SIZE) if img[a] != ref[a]]
        bad.append(f"{len(diff)} bytes differ from {what}")
    stray = [a for a in range(SIZE) if img[a] != orig[a] and a not in allowed]
    if stray:
        bad.append(f"{len(stray)} bytes changed outside the cells it may "
                   f"change, first 0x{stray[0]:05X}")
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
    s = sub.add_parser("shaped"); s.add_argument("orig"); s.add_argument("out")
    s.add_argument("--recipe", required=True, choices=sorted(RECIPES))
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
        if name == "verify":
            s.add_argument("--recipe", choices=sorted(RECIPES),
                           help="a shaped image; --steps and the rest "
                                "are then ignored")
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
    if a.cmd == "shaped":
        orig = load(a.orig)
        img, changes = shaped(orig, a.recipe)
        bad = verify(orig, img, 0, recipe=a.recipe)
        if bad:
            print("REFUSED:", "; ".join(bad))
            return 1
        with open(a.out, "wb") as f:
            f.write(img)
        print(f"{a.recipe}: {len(changes)} cells changed")
        for addr, old, new in changes:
            print(f"  0x{addr:05X}: {old:3d} -> {new:3d}")
        for o, *_ in IGN_TABLES:
            print_table(img, o, show_deg=True)
        for o in IDLE_CURVES:
            d = axis(img, o)[3]
            print(f"0x{o:05X} idle rpm at -30/0/20/85 degC: "
                  + " ".join(str(v * 10) for v in img[d:d + 4]))
        print(f"sha256 {hashlib.sha256(img).hexdigest()}")
        return 0
    if a.cmd == "verify":
        orig, img = load(a.orig), load(a.file)
        bad = verify(orig, img, -a.steps if a.advance else a.steps,
                     a.idle_only, a.recipe)
        print("OK" if not bad else "FAILED: " + "; ".join(bad))
        return 0 if not bad else 1
    return 2


if __name__ == "__main__":
    sys.exit(main())
