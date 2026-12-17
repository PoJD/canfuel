"""Tests for m59img.py on a synthetic image (no VW software in the repository).

The synthetic image carries the two idle-ignition tables at the real
addresses with the real axes, an erased balance block and an ident; the
SHA-256 guard is pointed at it for the duration of each test.
"""

import hashlib
import os
import sys
import tempfile
import unittest
from unittest import mock

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import m59img  # noqa: E402


def axis_bytes(t, sums):
    """An axis as the image stores it, from the running sums of its steps
    (the image's own bytes for the two tables, written that way here)."""
    inc = [sums[0]] + [b - a for a, b in zip(sums, sums[1:])]
    return bytes([t, len(sums)] + inc)


def axis_points(t, pts):
    """An axis as the image stores it, from its points: the steps between
    them, and a last byte that fills the sum up to 256 less the first."""
    return bytes([t, len(pts)] + [b - a for a, b in zip(pts, pts[1:])]
                 + [256 - pts[-1]])


# A made-up throttle model, 16 x 16: no figure of the ECU's own but the
# five columns the fit names. Rows rise with the throttle, as the map does.
THR_ROWS = [19, 25, 40, 50, 60, 70, 80, 90, 100, 110, 125, 140, 160, 180, 200, 220]
THR_COLS = [5, 15, 25, 35, 46, 58, 69, 81, 92, 105, 120, 135, 150, 165, 180, 195]
THR_DATA = [[min(250, 20 + i + c * (30 + 2 * i) // 40) for c in THR_COLS]
            for i in range(16)]


def synthetic():
    img = bytearray(b"\x5a" * m59img.SIZE)
    img[0:0x200] = b"\xff" * 0x200          # as NefMoto fills them
    img[0x400:0x500] = b"\xff" * 0x100
    lo, hi = m59img.BALANCE
    img[lo:hi] = b"\xff" * (hi - lo)
    # 0x0B850: rows 600..4000 rpm, columns load; data 7 x 4
    t1 = (axis_bytes(164, [4, 9, 17, 30, 60, 85, 241])
          + axis_bytes(166, [8, 14, 22, 234]))
    d1 = [40] * 4 + [39] * 12 + [43, 45, 46, 47, 46, 51, 53, 54,
                                 46, 53, 57, 58]
    img[0x0B850:0x0B850 + len(t1)] = t1
    img[0x0B85F:0x0B85F + 28] = bytes(d1)
    t2 = (axis_bytes(164, [3, 9, 17, 19, 23, 25, 241])
          + axis_bytes(166, [18, 34, 50, 216]))
    d2 = ([40] * 4 + [39] * 12 + [38, 37, 36, 35, 24, 36, 35, 34,
                                  21, 35, 34, 33])
    img[0x0B87B:0x0B87B + len(t2)] = t2
    img[0x0B88A:0x0B88A + 28] = bytes(d2)
    # the four idle-speed curves: coolant axis -30/0/20/85 degC, 1170..780
    curve = bytes([155, 4, 40, 27, 86, 79, 117, 95, 82, 78])
    for o in m59img.IDLE_CURVES:
        img[o:o + 10] = curve
    # the per-cylinder fuel factor: its mask and its map's two lowest rows
    img[m59img.CYL_MASK] = 0x05
    img[m59img.FUEL_MAP_DATA:m59img.FUEL_MAP_DATA + 16] = bytes(
        [130, 129, 128, 128, 128, 128, 128, 128,
         130, 130, 130, 129, 129, 129, 128, 128])
    # the lambda controller's gain maps: the first rows of their data
    img[m59img.LAMBDA_RAMP_DATA:m59img.LAMBDA_RAMP_DATA + 8] = bytes(
        [11, 11, 18, 18, 18, 18, 18, 18])
    img[m59img.LAMBDA_JUMP_DATA:m59img.LAMBDA_JUMP_DATA + 8] = bytes(
        [35, 35, 51, 51, 51, 51, 51, 51])
    # misfire detection's load gate: the two cells of the idle
    img[m59img.MISFIRE_GATE_DATA:m59img.MISFIRE_GATE_DATA + 8] = bytes(
        [30, 32, 31, 31, 32, 38, 47, 58])
    # the main spark map's full-throttle corner: the cells a recipe moves
    for a, (old, _) in m59img.WOT_CELLS.items():
        img[a] = old
    # the throttle model's twins
    for o, data in m59img.THROTTLE_MODELS.items():
        ax = axis_points(164, THR_ROWS) + axis_points(170, THR_COLS)
        img[o:o + len(ax)] = ax
        assert o + len(ax) == data
        img[data:data + 256] = bytes(v for row in THR_DATA for v in row)
    # the altitude factor: the window's lower limit, the overrun's steps
    # and the reset value's high byte
    for a, (old, _) in m59img.ALTITUDE_HOLD.items():
        img[a] = old
    ident = (b"06A906018EJ 2.0l R4/2V  MOTR HS V040261206327"
             b"1037352075/M5.92/")
    img[m59img.IDENT[0]:m59img.IDENT[0] + len(ident)] = ident
    s = m59img.m59_sum(img)
    img[0xBF00:0xBF02] = s.to_bytes(2, "big")
    return bytes(img)


class StageZ(unittest.TestCase):
    def setUp(self):
        self.orig = synthetic()
        p = mock.patch.object(m59img, "ORIGINAL_SHA256",
                              hashlib.sha256(self.orig).hexdigest())
        p.start()
        self.addCleanup(p.stop)

    def test_keeps_every_sum(self):
        for steps in (1, 4, 8, 10):
            img, changes = m59img.stagez(self.orig, steps)
            self.assertEqual(m59img.byte_sum(img) & 0xFFFF,
                             m59img.byte_sum(self.orig) & 0xFFFF)
            self.assertEqual(m59img.m59_sum(img), m59img.stored_sum(img))
            self.assertEqual(m59img.stored_sum(img),
                             m59img.stored_sum(self.orig))
            self.assertEqual(m59img.verify(self.orig, img, steps), [])

    def test_lowers_only_the_idle_rows(self):
        img, changes = m59img.stagez(self.orig, 4)
        # 0x0B87B: rows up to 1520 rpm (6 rows), 0x0B850: up to 1280 (4)
        self.assertEqual(len(changes), 6 * 4 + 4 * 4)
        self.assertTrue(all(old - new == 4 for _, old, new in changes))
        _, _, _, rows = m59img.table(img, 0x0B87B)
        self.assertEqual(rows[3], [35] * 4)        # 1280 rpm: 39 -> 35
        self.assertEqual(rows[6], [21, 35, 34, 33])  # 1600 rpm untouched
        _, _, _, rows = m59img.table(img, 0x0B850)
        self.assertEqual(rows[4], [43, 45, 46, 47])  # 1800 rpm untouched

    def test_keeps_the_shape_above_the_target(self):
        # the spark above the target never exceeds the spark at it
        img, _ = m59img.stagez(self.orig, 8)
        _, _, _, rows = m59img.table(img, 0x0B87B)
        for j in range(4):
            self.assertLessEqual(rows[4][j], rows[3][j])
            self.assertLessEqual(rows[5][j], rows[4][j])

    def test_advance_raises_the_same_cells_and_keeps_every_sum(self):
        img, changes = m59img.stagez(self.orig, -4)
        self.assertEqual(len(changes), 6 * 4 + 4 * 4)
        self.assertTrue(all(new - old == 4 for _, old, new in changes))
        _, _, _, rows = m59img.table(img, 0x0B87B)
        self.assertEqual(rows[3], [43] * 4)        # 1280 rpm: 39 -> 43
        self.assertEqual(rows[6], [21, 35, 34, 33])  # 1600 rpm untouched
        _, _, _, rows = m59img.table(img, 0x0B850)
        self.assertEqual(rows[3], [43] * 4)        # 1280 rpm: 39 -> 43
        self.assertEqual(rows[4], [43, 45, 46, 47])  # 1800 rpm untouched
        lo, hi = m59img.BALANCE
        # the raise is taken out of the 0xFF block exactly, not 65536 less it
        self.assertEqual(sum(0xFF - b for b in img[lo:hi]), 40 * 4)
        self.assertEqual(m59img.byte_sum(img) & 0xFFFF,
                         m59img.byte_sum(self.orig) & 0xFFFF)
        self.assertEqual(m59img.verify(self.orig, img, -4), [])
        self.assertTrue(m59img.verify(self.orig, img, 4))

    def test_advance_keeps_less_spark_above_the_target(self):
        # an overshoot still meets less spark than the target row
        img, _ = m59img.stagez(self.orig, -4)
        _, _, _, rows = m59img.table(img, 0x0B87B)
        for j in range(4):
            self.assertLessEqual(rows[4][j], rows[3][j])

    def test_cli_writes_a_verified_advance_file(self):
        with tempfile.TemporaryDirectory() as d:
            src = os.path.join(d, "orig.bin")
            out = os.path.join(d, "a.bin")
            with open(src, "wb") as f:
                f.write(self.orig)
            with mock.patch("sys.stdout"):
                self.assertEqual(
                    m59img.main(["stagez", src, out, "--advance"]), 0)
                self.assertEqual(
                    m59img.main(["verify", src, out, "--advance"]), 0)
                self.assertEqual(m59img.main(["verify", src, out]), 1)

    def test_idle_only_keeps_the_rows_under_800_rpm(self):
        for steps in (8, -4, -8):
            img, changes = m59img.stagez(self.orig, steps, idle_only=True)
            # 0x0B87B: 960/1280/1360/1520 (4 rows), 0x0B850: 960/1280 (2)
            self.assertEqual(len(changes), 4 * 4 + 2 * 4)
            for ax in (0x0B87B, 0x0B850):
                _, _, _, o = m59img.table(self.orig, ax)
                _, _, _, n = m59img.table(img, ax)
                self.assertEqual(n[0], o[0])
                self.assertEqual(n[1], o[1])
            self.assertEqual(m59img.byte_sum(img) & 0xFFFF,
                             m59img.byte_sum(self.orig) & 0xFFFF)
            self.assertEqual(
                m59img.verify(self.orig, img, steps, idle_only=True), [])
            self.assertTrue(m59img.verify(self.orig, img, steps))

    def test_cli_idle_only(self):
        with tempfile.TemporaryDirectory() as d:
            src = os.path.join(d, "orig.bin")
            out = os.path.join(d, "i.bin")
            with open(src, "wb") as f:
                f.write(self.orig)
            with mock.patch("sys.stdout"):
                self.assertEqual(m59img.main(
                    ["stagez", src, out, "--steps", "8", "--idle-only"]), 0)
                self.assertEqual(m59img.main(
                    ["verify", src, out, "--steps", "8", "--idle-only"]), 0)
                self.assertEqual(m59img.main(
                    ["verify", src, out, "--steps", "8"]), 1)

    def test_refuses_anything_but_the_original(self):
        other = bytearray(self.orig)
        other[0x100] ^= 1
        with self.assertRaises(ValueError):
            m59img.stagez(bytes(other), 4)
        with self.assertRaises(ValueError):
            m59img.stagez(self.orig, 0)
        with self.assertRaises(ValueError):
            m59img.stagez(self.orig, -11)

    def test_verify_catches_a_stray_byte_and_a_wrong_step(self):
        img, _ = m59img.stagez(self.orig, 4)
        bad = bytearray(img)
        bad[0x9C10] ^= 0x10
        self.assertTrue(m59img.verify(self.orig, bytes(bad), 4))
        self.assertTrue(m59img.verify(self.orig, img, 5))
        self.assertTrue(m59img.verify(self.orig, self.orig, 4))

    def test_cli_writes_a_verified_file(self):
        with tempfile.TemporaryDirectory() as d:
            src = os.path.join(d, "orig.bin")
            out = os.path.join(d, "z.bin")
            with open(src, "wb") as f:
                f.write(self.orig)
            with mock.patch("sys.stdout"):
                self.assertEqual(m59img.main(["stagez", src, out]), 0)
                self.assertEqual(m59img.main(["verify", src, out]), 0)


class Shaped(unittest.TestCase):
    """The shaped images of plan.md, *`ecu7` and `ecu8`*."""

    def setUp(self):
        self.orig = synthetic()
        p = mock.patch.object(m59img, "ORIGINAL_SHA256",
                              hashlib.sha256(self.orig).hexdigest())
        p.start()
        self.addCleanup(p.stop)

    def sums_kept(self, img):
        self.assertEqual(m59img.byte_sum(img) & 0xFFFF,
                         m59img.byte_sum(self.orig) & 0xFFFF)
        self.assertEqual(m59img.m59_sum(img), m59img.stored_sum(self.orig))
        self.assertEqual(m59img.nefmoto_prepare(img), img)

    def rows(self, img):
        return m59img.table(img, 0x0B850)[3]

    def test_steep_tilts_0x0B850_alone(self):
        img, changes = m59img.shaped(self.orig, "steep")
        rows = self.rows(img)
        self.assertEqual([r[0] for r in rows[:4]], [48, 39, 27, 27])
        self.assertEqual(rows[4:], self.rows(self.orig)[4:])
        self.assertEqual(m59img.table(img, 0x0B87B)[3],
                         m59img.table(self.orig, 0x0B87B)[3])
        self.assertEqual(len(changes), 12)
        self.sums_kept(img)
        self.assertEqual(m59img.verify(self.orig, img, 0, recipe="steep"),
                         [])

    def test_idle860_moves_the_curve_and_the_tilt(self):
        img, _ = m59img.shaped(self.orig, "idle860-steep")
        self.assertEqual([r[0] for r in self.rows(img)[:4]], [53, 44, 32, 27])
        for o in m59img.IDLE_CURVES:
            self.assertEqual(list(img[o + 6:o + 10]), [117, 95, 86, 86])
        self.sums_kept(img)
        # steep.bin's spark at 780 rpm is idle860-steep's at 860 (+-0.5)
        st, _ = m59img.shaped(self.orig, "steep")
        def at(rows, rpm):
            return rows[1][0] + (rows[2][0] - rows[1][0]) * (rpm - 760) / 200
        self.assertAlmostEqual(at(self.rows(st), 780),
                               at(self.rows(img), 860), delta=0.5)

    def test_idle860_on_stage_z_10(self):
        img, changes = m59img.shaped(self.orig, "idle860-z10")
        z10, _ = m59img.stagez(self.orig, 10)
        for ax, data, nr, nc, top in m59img.IGN_TABLES:
            self.assertEqual(img[data:data + nr * nc],
                             z10[data:data + nr * nc])
        self.assertEqual(len(changes), 48)
        self.sums_kept(img)
        self.assertEqual(
            m59img.verify(self.orig, img, 0, recipe="idle860-z10"), [])

    def test_fuel3_gives_cylinder_3_alone_the_factor(self):
        img, changes = m59img.shaped(self.orig, "fuel3")
        self.assertEqual(len(changes), 17)
        self.assertEqual(img[m59img.CYL_MASK], 0x02)
        d = m59img.FUEL_MAP_DATA
        self.assertEqual(set(img[d:d + 16]), {148})
        self.assertEqual(img[d + 16:d + 48], self.orig[d + 16:d + 48])
        self.assertEqual(m59img.verify(self.orig, img, 0, recipe="fuel3"), [])
        self.assertTrue(m59img.verify(self.orig, img, 0, recipe="steep"))

    def test_fuel13_and_fuel34_move_the_factor_and_keep_its_sum(self):
        # plan.md Part 2, *`fuel13`*, *`fuel34`*, *`fuel134`*: the masks
        # 03 (1 and 3), 06 (3 and 4) and 07 (1, 3 and 4), 138 at 800 and
        # 1,000 rpm; the two-cylinder ones sum to 532 as fuel3 (148 + 3 x
        # 128), fuel134 to 542
        d = m59img.FUEL_MAP_DATA
        for recipe, mask in (("fuel13", 0x03), ("fuel34", 0x06),
                             ("fuel134", 0x07)):
            img, changes = m59img.shaped(self.orig, recipe)
            self.assertEqual(len(changes), 17, recipe)
            self.assertEqual(img[m59img.CYL_MASK], mask)
            self.assertEqual(set(img[d:d + 16]), {138})
            self.assertEqual(img[d + 16:d + 48], self.orig[d + 16:d + 48])
            self.sums_kept(img)
            fed = bin(mask).count("1")
            self.assertEqual(fed * 138 + (4 - fed) * 128,
                             {2: 148 + 3 * 128, 3: 542}[fed])
            self.assertEqual(m59img.verify(self.orig, img, 0, recipe=recipe),
                             [])
            # an even value: the code keeps 2 x floor(m / 2)
            self.assertEqual(138 % 2, 0)
        a, _ = m59img.shaped(self.orig, "fuel13")
        b, _ = m59img.shaped(self.orig, "fuel34")
        diff = [i for i in range(len(a)) if a[i] != b[i]]
        # the mask and the byte the sum is balanced in, nothing else
        self.assertIn(m59img.CYL_MASK, diff)
        self.assertLessEqual(len(diff), 2)
        self.assertTrue(m59img.verify(self.orig, a, 0, recipe="fuel34"))

    def test_fuel134b_is_fuel134_at_134(self):
        # plan.md Part 2, *The choice after `fuel134`*: the same mask 07,
        # the 800 and 1,000 rpm rows at 134 (even, so it runs as written);
        # the sum 3 x 134 + 128 = 530
        d = m59img.FUEL_MAP_DATA
        img, changes = m59img.shaped(self.orig, "fuel134b")
        self.assertEqual(len(changes), 17)
        self.assertEqual(img[m59img.CYL_MASK], 0x07)
        self.assertEqual(set(img[d:d + 16]), {134})
        self.assertEqual(img[d + 16:d + 48], self.orig[d + 16:d + 48])
        self.sums_kept(img)
        self.assertEqual(3 * 134 + 128, 530)
        self.assertEqual(m59img.verify(self.orig, img, 0, recipe="fuel134b"),
                         [])
        self.assertTrue(m59img.verify(self.orig, img, 0, recipe="fuel134"))

    def test_fuel134_adv4_is_fuel134_and_advance_4_together(self):
        # plan.md Part 1, *Next*: fuel134's 17 cells and the 40 spark
        # cells `stagez --steps 4 --advance` raises, nothing else
        img, changes = m59img.shaped(self.orig, "fuel134-adv4")
        self.assertEqual(len(changes), 17 + 40)
        fuel, _ = m59img.shaped(self.orig, "fuel134")
        adv, _ = m59img.stagez(self.orig, -4)
        for ax, data, nr, nc, top in m59img.IGN_TABLES:
            self.assertEqual(img[data:data + nr * nc],
                             adv[data:data + nr * nc])
        d = m59img.FUEL_MAP_DATA
        self.assertEqual(img[d:d + 48], fuel[d:d + 48])
        self.assertEqual(img[m59img.CYL_MASK], 0x07)
        self.sums_kept(img)
        self.assertEqual(
            m59img.verify(self.orig, img, 0, recipe="fuel134-adv4"), [])
        self.assertTrue(m59img.verify(self.orig, img, 0, recipe="fuel134"))
        self.assertTrue(m59img.verify(self.orig, fuel, 0,
                                      recipe="fuel134-adv4"))

    def test_fuel134_adv8_is_fuel134_and_advance_8_together(self):
        # plan.md Part 1, *Next*: fuel134's 17 cells and the 40 spark
        # cells `stagez --steps 8 --advance` raises (`72`'s), nothing else
        img, changes = m59img.shaped(self.orig, "fuel134-adv8")
        self.assertEqual(len(changes), 17 + 40)
        adv, _ = m59img.stagez(self.orig, -8)
        for ax, data, nr, nc, top in m59img.IGN_TABLES:
            self.assertEqual(img[data:data + nr * nc],
                             adv[data:data + nr * nc])
        fuel, _ = m59img.shaped(self.orig, "fuel134")
        d = m59img.FUEL_MAP_DATA
        self.assertEqual(img[d:d + 48], fuel[d:d + 48])
        self.sums_kept(img)
        self.assertEqual(
            m59img.verify(self.orig, img, 0, recipe="fuel134-adv8"), [])
        self.assertTrue(
            m59img.verify(self.orig, img, 0, recipe="fuel134-adv4"))

    def test_the_swing_image_is_adv8_and_four_gain_cells(self):
        # plan.md Part 1, *Next*: fuel134-adv8's 57 cells and the two
        # cells of each gain map the warm idle runs between, nothing else
        img, changes = m59img.shaped(self.orig, "fuel134-adv8-swing")
        self.assertEqual(len(changes), 17 + 40 + 4)
        adv8, _ = m59img.shaped(self.orig, "fuel134-adv8")
        r, j = m59img.LAMBDA_RAMP_DATA, m59img.LAMBDA_JUMP_DATA
        self.assertEqual(list(img[r:r + 8]), [8, 8, 18, 18, 18, 18, 18, 18])
        self.assertEqual(list(img[j:j + 8]), [28, 28, 51, 51, 51, 51, 51, 51])
        differ = [a for a in range(len(img)) if img[a] != adv8[a]
                  and not m59img.BALANCE[0] <= a < m59img.BALANCE[1]]
        self.assertEqual(differ, [r, r + 1, j, j + 1])
        # what acts is 2 x floor(raw / 2): 8 and 28 where 10 and 34 did
        self.assertEqual([2 * (v // 2) for v in (11, 8, 35, 28)],
                         [10, 8, 34, 28])
        self.sums_kept(img)
        self.assertEqual(
            m59img.verify(self.orig, img, 0, recipe="fuel134-adv8-swing"), [])
        self.assertTrue(
            m59img.verify(self.orig, img, 0, recipe="fuel134-adv8"))
        self.assertTrue(
            m59img.verify(self.orig, adv8, 0, recipe="fuel134-adv8-swing"))

    def test_the_larger_swing_step_is_the_same_four_cells(self):
        # plan.md Part 2, *A larger step, asked*: 6 / 20 where the first
        # recipe has 8 / 28, the jump over the ramp kept near the hold
        img, changes = m59img.shaped(self.orig, "fuel134-adv8-swing6")
        self.assertEqual(len(changes), 17 + 40 + 4)
        swing, _ = m59img.shaped(self.orig, "fuel134-adv8-swing")
        r, j = m59img.LAMBDA_RAMP_DATA, m59img.LAMBDA_JUMP_DATA
        self.assertEqual(list(img[r:r + 3]), [6, 6, 18])
        self.assertEqual(list(img[j:j + 3]), [20, 20, 51])
        differ = [a for a in range(len(img)) if img[a] != swing[a]
                  and not m59img.BALANCE[0] <= a < m59img.BALANCE[1]]
        self.assertEqual(differ, [r, r + 1, j, j + 1])
        # updates of ramp that one jump equals: the factory's, each recipe's
        self.assertEqual([16 * p // i for i, p in ((10, 34), (8, 28), (6, 20))],
                         [54, 56, 53])
        self.sums_kept(img)
        self.assertEqual(
            m59img.verify(self.orig, img, 0, recipe="fuel134-adv8-swing6"), [])
        self.assertTrue(
            m59img.verify(self.orig, img, 0, recipe="fuel134-adv8-swing"))

    def test_the_swing_image_refuses_other_gain_cells(self):
        other = bytearray(self.orig)
        other[m59img.LAMBDA_RAMP_DATA] = 12
        with mock.patch.object(m59img, "ORIGINAL_SHA256",
                               hashlib.sha256(bytes(other)).hexdigest()):
            with self.assertRaises(ValueError):
                m59img.shaped(bytes(other), "fuel134-adv8-swing")

    def test_remap_rows_reads_a_column_off_its_own_row(self):
        cols, rows = [0, 10, 20, 40], [[0, 100, 200, 240], [5, 5, 5, 5]]
        out = m59img.remap_rows(cols, rows, {20: 15, 10: 4})
        self.assertEqual(out[0], [0, 40, 150, 240])     # from the old row,
        self.assertEqual(out[1], [5, 5, 5, 5])          # not from each other
        self.assertEqual(m59img.remap_rows(cols, rows, {20: 99})[0][2], 240)
        self.assertEqual(m59img.remap_rows([0, 3], [[0, 10]], {3: 1})[0][1], 3)
        self.assertEqual(m59img.remap_rows([0, 2], [[0, 1]], {2: 1})[0][1], 1)  # half up
        with self.assertRaises(ValueError):
            m59img.remap_rows(cols, rows, {30: 15})
        self.assertEqual(rows[0], [0, 100, 200, 240])   # the input is kept

    def test_the_throttle_fit_moves_five_columns_of_both_twins(self):
        # plan.md Part 2, *The throttle model's fit*: on each image the
        # swing's cells may go with, the model's remapped columns and
        # nothing else; both twins alike
        n = m59img.THROTTLE_SIZE
        js = [THR_COLS.index(c) for c in m59img.THROTTLE_REMAP]
        for kept in ("fuel134-adv8", "fuel134-adv8-swing", "fuel134-adv8-swing6"):
            base, _ = m59img.shaped(self.orig, kept)
            img, _ = m59img.shaped(self.orig, kept + "-throttle")
            differ = {a for a in range(len(img)) if img[a] != base[a]
                      and not m59img.BALANCE[0] <= a < m59img.BALANCE[1]}
            want = m59img.remap_rows(THR_COLS, THR_DATA, m59img.THROTTLE_REMAP)
            for data in m59img.THROTTLE_MODELS.values():
                got = [list(img[data + i * n:data + (i + 1) * n]) for i in range(n)]
                self.assertEqual(got, want)
            self.assertTrue(differ)
            self.assertTrue(differ <= {data + i * n + j for i in range(n) for j in js
                                       for data in m59img.THROTTLE_MODELS.values()})
            # the body lets in less air at each of the five: no cell rises
            self.assertTrue(all(w <= o for wr, orow in zip(want, THR_DATA)
                                for w, o in zip(wr, orow)))
            self.sums_kept(img)
            self.assertEqual(
                m59img.verify(self.orig, img, 0, recipe=kept + "-throttle"), [])
            self.assertTrue(m59img.verify(self.orig, img, 0, recipe=kept))
            self.assertTrue(
                m59img.verify(self.orig, base, 0, recipe=kept + "-throttle"))

    def test_the_gate_is_two_cells_on_the_image_the_car_runs(self):
        # plan.md Part 1, *Next*: 30 and 32 -> 26 at 800
        # and 1,000 rpm, the curve's other six speeds as they were
        base, _ = m59img.shaped(self.orig, "fuel134-adv8-swing6-throttle")
        name = "fuel134-adv8-swing6-throttle-gate"
        img, _ = m59img.shaped(self.orig, name)
        g = m59img.MISFIRE_GATE_DATA
        self.assertEqual(list(img[g:g + 8]), [26, 26, 31, 31, 32, 38, 47, 58])
        differ = [a for a in range(len(img)) if img[a] != base[a]
                  and not m59img.BALANCE[0] <= a < m59img.BALANCE[1]]
        self.assertEqual(differ, [g, g + 1])
        self.sums_kept(img)
        self.assertEqual(m59img.verify(self.orig, img, 0, recipe=name), [])
        self.assertTrue(m59img.verify(self.orig, base, 0, recipe=name))

    def test_fuel34b_moves_the_factor_to_3_and_4_at_134(self):
        # plan.md Part 2, *`fuel34b`*: against the image with the gate,
        # the mask 07 -> 06 and the two idle rows 138 -> 134, nothing
        # else; after the loop 3 and 4 +2.3 %, 1 and 2 -2.3 %
        base, _ = m59img.shaped(self.orig, "fuel134-adv8-swing6-throttle-gate")
        name = "fuel34b-adv8-swing6-throttle-gate"
        img, _ = m59img.shaped(self.orig, name)
        d = m59img.FUEL_MAP_DATA
        self.assertEqual(img[m59img.CYL_MASK], 0x06)
        self.assertEqual(set(img[d:d + 16]), {134})
        self.assertEqual(img[d + 16:d + 48], self.orig[d + 16:d + 48])
        differ = [a for a in range(len(img)) if img[a] != base[a]
                  and not m59img.BALANCE[0] <= a < m59img.BALANCE[1]]
        self.assertEqual(differ, [m59img.CYL_MASK] + list(range(d, d + 16)))
        # an even value, so it runs as written; the split after the loop
        self.assertEqual(134 % 2, 0)
        mean = (2 * 134 + 2 * 128) / 4
        self.assertAlmostEqual(100 * (134 / mean - 1), 2.29, places=2)
        self.assertAlmostEqual(100 * (128 / mean - 1), -2.29, places=2)
        self.sums_kept(img)
        self.assertEqual(m59img.verify(self.orig, img, 0, recipe=name), [])
        self.assertTrue(m59img.verify(self.orig, base, 0, recipe=name))

    def test_wot_moves_nineteen_cells_of_the_spark_map_and_nothing_else(self):
        # plan.md Part 2, *The spark at the top*: rows 4,600-6,520 rpm,
        # each on the columns its pulls read (120-150 to 5,600 rpm,
        # 110-140 above), at most four steps (3 deg), on either fuel
        d = m59img.SPARK_MAP_DATA
        self.assertEqual(len(m59img.WOT_CELLS), 19)
        for kept in ("fuel34b-adv8-swing6-throttle-gate",
                     "fuel134-adv8-swing6-throttle-gate"):
            base, _ = m59img.shaped(self.orig, kept)
            img, _ = m59img.shaped(self.orig, kept + "-wot")
            differ = [a for a in range(len(img)) if img[a] != base[a]
                      and not m59img.BALANCE[0] <= a < m59img.BALANCE[1]]
            self.assertEqual(differ, sorted(m59img.WOT_CELLS))
            cols = {}
            for a in differ:
                cols.setdefault((a - d) // 16, []).append((a - d) % 16)
            # rows 11-15 are 4,600-6,520 rpm; columns 9-13 load 110-150
            self.assertEqual(cols, {11: [10, 11, 12], 12: [10, 11, 12, 13],
                                    13: [10, 11, 12, 13], 14: [9, 10, 11, 12],
                                    15: [9, 10, 11, 12]})
            steps = [img[a] - base[a] for a in differ]
            self.assertEqual((min(steps), max(steps)), (1, 4))
            self.sums_kept(img)
            self.assertEqual(
                m59img.verify(self.orig, img, 0, recipe=kept + "-wot"), [])
            self.assertTrue(
                m59img.verify(self.orig, base, 0, recipe=kept + "-wot"))

    def test_wot_keeps_each_row_falling_with_load(self):
        # more load never asks for more spark: each row's new cells
        # between the original's cells either side of them (read off the
        # original, 17/12: the column before the row's first and the one
        # after its last)
        beside = {4600: (65, 56), 5000: (66, 55), 5600: (69, 56),
                  6200: (78, 65), 6520: (81, 68)}
        for rpm, (loads, olds, steps) in m59img.WOT_STEPS.items():
            left, right = beside[rpm]
            new = [left] + [o + s for o, s in zip(olds, steps)] + [right]
            self.assertEqual(new, sorted(new, reverse=True), rpm)
            at = [m59img.SPARK_MAP_LOAD.index(x) for x in loads]
            self.assertEqual(at, list(range(at[0], at[0] + len(at))), rpm)

    def test_wot_stands_where_the_pulls_read_the_map(self):
        # `85`'s pulls by 003's air (plan.md, *The spark at the top*):
        # the load `A6` at the middle of each band, and what the corner
        # adds there in steps -- four (3 deg) at 5,000-5,600 rpm on
        # 130-140, about two at 6,200 rpm on 121
        d = m59img.SPARK_MAP_DATA
        img, _ = m59img.shaped(self.orig,
                               "fuel34b-adv8-swing6-throttle-gate-wot")

        def added(rpm, load):
            r = d + 16 * m59img.SPARK_MAP_RPM.index(rpm)
            i = max(k for k, v in enumerate(m59img.SPARK_MAP_LOAD)
                    if v <= load)
            lo, hi = m59img.SPARK_MAP_LOAD[i], m59img.SPARK_MAP_LOAD[i + 1]
            f = (load - lo) / (hi - lo)
            return ((1 - f) * (img[r + i] - self.orig[r + i])
                    + f * (img[r + i + 1] - self.orig[r + i + 1]))

        self.assertEqual(added(5000, 137), 4.0)
        self.assertEqual(added(5600, 132), 4.0)
        self.assertEqual(added(4600, 140), 2.0)
        self.assertAlmostEqual(added(6200, 121), 2.0, places=6)
        self.assertEqual(added(4600, 150), 0.0)
        self.assertEqual(added(4000, 145), 0.0)

    def test_the_throttle_fit_refuses_a_table_that_is_not_the_model(self):
        other = bytearray(self.orig)
        other[0x08E08 + 1] = 15                 # a 15-point row axis
        with mock.patch.object(m59img, "ORIGINAL_SHA256",
                               hashlib.sha256(bytes(other)).hexdigest()):
            with self.assertRaises(ValueError):
                m59img.shaped(bytes(other), "fuel134-adv8-throttle")

    def test_the_held_altitude_factor_is_nine_cells_on_either_image(self):
        # plan.md Part 2, *The throttle model's fit*: no other cell moves
        for kept in ("fuel134-adv8", "fuel134-adv8-swing"):
            base, _ = m59img.shaped(self.orig, kept)
            img, _ = m59img.shaped(self.orig, kept + "-alt")
            differ = [a for a in range(len(img)) if img[a] != base[a]
                      and not m59img.BALANCE[0] <= a < m59img.BALANCE[1]]
            self.assertEqual(differ, sorted(m59img.ALTITUDE_HOLD))
            # the lower limit above any throttle: the window never opens
            self.assertEqual(list(img[0x08C9F:0x08CA4]), [255] * 5)
            self.assertEqual(int.from_bytes(img[0x06D7E:0x06D80], "little")
                             & 0xFF00, 0x7B00)
            self.sums_kept(img)
            self.assertEqual(
                m59img.verify(self.orig, img, 0, recipe=kept + "-alt"), [])
            self.assertTrue(m59img.verify(self.orig, img, 0, recipe=kept))

    def test_fuel3_refuses_a_mask_it_does_not_know(self):
        other = bytearray(self.orig)
        other[m59img.CYL_MASK] = 0x07
        with mock.patch.object(m59img, "ORIGINAL_SHA256",
                               hashlib.sha256(bytes(other)).hexdigest()):
            with self.assertRaises(ValueError):
                m59img.shaped(bytes(other), "fuel3")

    def test_verify_tells_the_recipes_apart(self):
        img, _ = m59img.shaped(self.orig, "steep")
        self.assertTrue(m59img.verify(self.orig, img, 0,
                                      recipe="idle860-steep"))
        self.assertTrue(m59img.verify(self.orig, img, 4))
        bad = bytearray(img)
        bad[m59img.IDLE_CURVES[0] + 9] += 1
        self.assertTrue(m59img.verify(self.orig, bytes(bad), 0,
                                      recipe="steep"))

    def test_refuses_another_source(self):
        other = bytearray(self.orig)
        other[0x100] ^= 1
        with self.assertRaises(ValueError):
            m59img.shaped(bytes(other), "steep")
        with self.assertRaises(ValueError):
            m59img.shaped(self.orig, "nothing")

    def test_cli(self):
        with tempfile.TemporaryDirectory() as d:
            src = os.path.join(d, "orig.bin")
            out = os.path.join(d, "s.bin")
            with open(src, "wb") as f:
                f.write(self.orig)
            with mock.patch("sys.stdout"):
                self.assertEqual(m59img.main(
                    ["shaped", src, out, "--recipe", "steep"]), 0)
                self.assertEqual(m59img.main(
                    ["verify", src, out, "--recipe", "steep"]), 0)
                self.assertEqual(m59img.main(["verify", src, out]), 1)


class Sums(unittest.TestCase):
    def test_hole_end_matters(self):
        img = bytearray(m59img.SIZE)
        img[0x2010] = 7                    # inside 0x1F00..0x201F only
        self.assertEqual(m59img.m59_sum(img), 0)
        self.assertEqual(m59img.m59_sum(img, hole_end=0x2000), 7)

    def test_skipped_ranges(self):
        img = bytearray(m59img.SIZE)
        for a in (0x100, 0x450, 0x1B80, 0xBF00, 0x3C000):
            img[a] = 9
        self.assertEqual(m59img.m59_sum(img), 0)
        img[0xC000] = 5
        img[0x300] = 1
        self.assertEqual(m59img.m59_sum(img), 6)


class NefMoto(unittest.TestCase):
    def test_hole_end_scan(self):
        img = bytearray(b"\x5a" * 0x100)
        self.assertEqual(m59img.hole_end(img)[0], 0x2020)      # fallback
        img[0x10:0x12] = b"\x00\x1f"                          # CMP #0x1F00
        img[0x14:0x18] = b"\x65\x00\x01\xf4"                  # ADD #0x100
        self.assertEqual(m59img.hole_end(img), (0x2000, 0x10, 0x14))
        img[0x14:0x18] = b"\x65\x20\x01\xf4"                  # ADD #0x120
        self.assertEqual(m59img.hole_end(img)[0], 0x2020)
        img[0x14:0x18] = b"\x65\x30\x01\xf4"                  # other imm
        self.assertEqual(m59img.hole_end(img), (0x2020, None, None))
        img[0x14:0x18] = b"\x5a\x5a\x5a\x5a"
        img[0x1C:0x20] = b"\x65\x00\x01\xf4"                  # 12 bytes on
        self.assertEqual(m59img.hole_end(img)[1], None)

    def test_prepare_leaves_a_good_image_alone(self):
        img = synthetic()
        self.assertEqual(m59img.nefmoto_prepare(img), img)

    def test_prepare_rewrites_a_wrong_word_and_fills(self):
        img = bytearray(synthetic())
        img[0xBF00] ^= 0x55
        p = m59img.nefmoto_prepare(bytes(img))
        self.assertEqual(m59img.stored_sum(p), m59img.m59_sum(p))
        img[0xBF00] ^= 0x55
        img[0x10] = 0x00
        self.assertNotEqual(m59img.nefmoto_prepare(bytes(img)), bytes(img))

    def test_verify_refuses_what_nefmoto_would_change(self):
        orig = synthetic()
        with mock.patch.object(m59img, "ORIGINAL_SHA256",
                               hashlib.sha256(orig).hexdigest()):
            img, _ = m59img.stagez(orig, 4)
            bad = bytearray(img)
            bad[0x7400:0x7402] = b"\x00t"                      # a marker
            self.assertTrue(any("marker" in b for b in
                                m59img.verify(orig, bytes(bad), 4)))


class Unpack(unittest.TestCase):
    def test_checks_the_sha(self):
        import base64
        img = synthetic()
        with tempfile.TemporaryDirectory() as d:
            b = os.path.join(d, "x.b64.txt")
            out = os.path.join(d, "x.bin")
            open(b, "wb").write(base64.encodebytes(img))
            sha = hashlib.sha256(img).hexdigest()
            with mock.patch("sys.stdout"):
                self.assertEqual(m59img.main(["unpack", b, out, "--sha",
                                              "0" * 64]), 1)
                self.assertFalse(os.path.exists(out))
                self.assertEqual(m59img.main(["unpack", b, out, "--sha",
                                              sha]), 0)
            self.assertEqual(open(out, "rb").read(), img)


class CalCheck(unittest.TestCase):
    def test_ignores_what_the_flasher_fills(self):
        full = synthetic()
        cal = bytearray(full[:m59img.CAL_END])
        cal[0x10] = 0xFF
        cal[0x420] ^= 0xFF
        with tempfile.TemporaryDirectory() as d:
            a, b = os.path.join(d, "cal.bin"), os.path.join(d, "full.bin")
            open(a, "wb").write(cal)
            open(b, "wb").write(full)
            with mock.patch("sys.stdout"):
                self.assertEqual(m59img.main(["calcheck", a, b]), 0)
                cal[0xB88A] ^= 1
                open(a, "wb").write(cal)
                self.assertEqual(m59img.main(["calcheck", a, b]), 1)


class Axis(unittest.TestCase):
    def test_the_last_step_fills_the_sum_and_is_no_point(self):
        # ecu/README.md, *How an axis is stored*: the first point is 256
        # less the sum of the steps, the last step names nothing
        img = synthetic()
        r, c, _, _ = m59img.table(img, 0x0B850)
        self.assertEqual([p * m59img.RPM_PER_UNIT for p in r[2]],
                         [600, 760, 960, 1280, 1800, 3000, 4000])
        self.assertEqual(c[2], [22, 30, 36, 44])
        r, c, _, _ = m59img.table(img, 0x0B87B)
        self.assertEqual([p * m59img.RPM_PER_UNIT for p in r[2]],
                         [600, 720, 960, 1280, 1360, 1520, 1600])
        self.assertEqual(c[2], [40, 58, 74, 90])

    def test_an_axis_summing_past_255_is_none(self):
        img = bytearray(64)
        img[0:6] = bytes([164, 4, 100, 100, 50, 10])
        self.assertIsNone(m59img.axis(img, 0))
        img[5] = 5
        self.assertEqual(m59img.axis(img, 0)[2], [1, 101, 201, 251])


class Walk(unittest.TestCase):
    def test_finds_a_table_that_ends_on_another(self):
        # the walk keeps a table only when its data end on the next axis:
        # 0x0B850 does (0x0B87B follows), 0x0B87B here does not
        found = {t[1] for t in m59img.walk(synthetic()) if t[0] == "2d"}
        self.assertEqual(found, {0x0B850})
        r, c, start, rows = m59img.table(synthetic(), 0x0B87B)
        self.assertEqual((start, len(rows), len(rows[0])), (0x0B88A, 7, 4))


if __name__ == "__main__":
    unittest.main()
