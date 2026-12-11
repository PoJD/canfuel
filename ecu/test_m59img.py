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


def axis_bytes(t, pts):
    inc = [pts[0]] + [b - a for a, b in zip(pts, pts[1:])]
    return bytes([t, len(pts)] + inc)


def synthetic():
    img = bytearray(b"\x5a" * m59img.SIZE)
    lo, hi = m59img.BALANCE
    img[lo:hi] = b"\xff" * (hi - lo)
    # 0x0B850: rows 160..9640 rpm, columns load; data 7 x 4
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
        # 0x0B87B: rows up to 1000 rpm (6 rows), 0x0B850: up to 1200 (4)
        self.assertEqual(len(changes), 6 * 4 + 4 * 4)
        self.assertTrue(all(old - new == 4 for _, old, new in changes))
        _, _, _, rows = m59img.table(img, 0x0B87B)
        self.assertEqual(rows[3], [35] * 4)        # 760 rpm: 39 -> 35
        self.assertEqual(rows[6], [21, 35, 34, 33])  # 9640 rpm untouched
        _, _, _, rows = m59img.table(img, 0x0B850)
        self.assertEqual(rows[4], [43, 45, 46, 47])  # 2400 rpm untouched

    def test_keeps_the_shape_above_the_target(self):
        # the spark above the target never exceeds the spark at it
        img, _ = m59img.stagez(self.orig, 8)
        _, _, _, rows = m59img.table(img, 0x0B87B)
        for j in range(4):
            self.assertLessEqual(rows[4][j], rows[3][j])
            self.assertLessEqual(rows[5][j], rows[4][j])

    def test_refuses_anything_but_the_original(self):
        other = bytearray(self.orig)
        other[0x100] ^= 1
        with self.assertRaises(ValueError):
            m59img.stagez(bytes(other), 4)
        with self.assertRaises(ValueError):
            m59img.stagez(self.orig, 0)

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
