"""Tests for m96dis.py on hand-built bytes (no VW software in the
repository): every addressing mode, the operand order of the two- and
three-operand forms, the relative jumps and the bank window."""

import os
import sys
import unittest

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import m96dis as d  # noqa: E402


def at(off, raw, size=0x40000):
    img = bytearray(size)
    img[off:off + len(raw)] = raw
    return img


def text(off, raw):
    return d.decode(at(off, raw), off).text


class Map(unittest.TestCase):
    def test_fixed_area_is_its_own_address(self):
        self.assertEqual(d.logical(0x4C49), 0x4C49)
        self.assertEqual(d.to_file(0x4BE4, 0x29617), 0x4BE4)

    def test_banked_code_runs_in_the_window(self):
        self.assertEqual(d.logical(0x29617), 0xD617)
        self.assertEqual(d.logical(0x13BF3), 0xFBF3)
        self.assertEqual(d.to_file(0xD656, 0x29617), 0x29656)


class Decode(unittest.TestCase):
    def test_the_known_jump_on_a_bit(self):
        # ecu/README.md: 0x21042 reads 32 FF 11, JBC on bit 2 of 0xFF
        i = d.decode(at(0x21042, b"\x32\xff\x11"), 0x21042)
        self.assertEqual(i.size, 3)
        self.assertEqual(i.text, "JBC FF,2,21056")
        self.assertEqual(i.target, 0x21056)

    def test_long_indexed_byte_load(self):
        # ecu/README.md: LDB FC, 008C[R24] at 0x1F0B4
        self.assertEqual(text(0x1F0B4, b"\xb3\x25\x8c\x00\xfc"),
                         "LDB FC,008C[24]")

    def test_short_indexed_and_indirect(self):
        self.assertEqual(text(0x3000, b"\xa3\x24\xfe\x30"), "LD 30,-2[24]")
        self.assertEqual(text(0x3000, b"\xa2\x25\x30"), "LD 30,[24]+")

    def test_immediate_width_follows_the_operation(self):
        i = d.decode(at(0x3000, b"\xa1\x42\x04\x1a"), 0x3000)
        self.assertEqual((i.text, i.size), ("LD 1A,#0442", 4))
        i = d.decode(at(0x3000, b"\xb1\x80\xf1"), 0x3000)
        self.assertEqual((i.text, i.size), ("LDB F1,#80", 3))
        i = d.decode(at(0x3000, b"\x5d\x64\xf1\xf0"), 0x3000)
        self.assertEqual((i.text, i.size), ("MULUB F0,F1,#64", 4))

    def test_three_operand_destination_is_last(self):
        # ADDB dst, src1, src: the bytes give src, src1, dst
        i = d.decode(at(0x4C4C, b"\x57\xfb\x1b\xc8\x00\xf0"), 0x4C4C)
        self.assertEqual(i.text, "ADDB F0,00,C81B[FA]")
        self.assertEqual(i.size, 6)

    def test_store_puts_the_register_first(self):
        self.assertEqual(text(0x4DC1, b"\xc3\xfb\x02\xc8\xf6"),
                         "ST F6,C802[FA]")
        self.assertEqual(text(0x3000, b"\xc4\xa6\xfa"), "STB FA,A6")

    def test_relative_jumps(self):
        self.assertEqual(text(0x4C67, b"\x20\xc0"), "SJMP 04D29")
        self.assertEqual(text(0x3000, b"\x27\xfe"), "SJMP 03000")
        self.assertEqual(text(0x4C76, b"\xdb\x03"), "JC 04C7B")
        self.assertEqual(text(0x3000, b"\xd7\xfe"), "JNE 03000")

    def test_a_long_call_from_a_bank_into_the_fixed_area(self):
        # 0x2961C: EF C5 75, logical D61F + 75C5 wraps to 4BE4
        i = d.decode(at(0x2961C, b"\xef\xc5\x75"), 0x2961C)
        self.assertEqual(i.text, "LCALL 04BE4")

    def test_shifts_and_single_operands(self):
        self.assertEqual(text(0x3000, b"\x19\x04\xfc"), "SHLB FC,#4")
        self.assertEqual(text(0x3000, b"\x0c\x07\xf0"), "SHRL F0,#7")
        self.assertEqual(text(0x3000, b"\x13\xf2"), "NEGB F2")

    def test_signed_prefix(self):
        self.assertEqual(text(0x3000, b"\xfe\x6c\xf2\xf0"), "MUL F0,F2")

    def test_undefined_opcode_is_marked_not_fatal(self):
        i = d.decode(at(0x3000, b"\x10"), 0x3000)
        self.assertEqual((i.text, i.size), ("?? 10", 1))

    def test_disasm_walks_instruction_by_instruction(self):
        img = at(0x4C49, b"\x71\xfb\xfd\x20\xc0\xf0")
        got = [(i.off, i.text) for i in d.disasm(img, 0x4C49, 0x4C4F)]
        self.assertEqual(got, [(0x4C49, "ANDB FD,#FB"),
                               (0x4C4C, "SJMP 04D0E"),
                               (0x4C4E, "RET")])


if __name__ == "__main__":
    unittest.main()
