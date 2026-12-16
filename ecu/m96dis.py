#!/usr/bin/env python3
"""A small Intel MCS-96 (80C196) disassembler for the M5.9.2 image.

Read-only: it never writes an image. It exists to check, instruction by
instruction, what the engine ECU's code does with a byte (the lambda
controller, the per-cylinder fuel factor, the measuring blocks), so that a
claim about the code - ours or an independent reviewer's - rests on a
listing anybody can reproduce rather than on a hand trace.

    python3 ecu/m96dis.py IMAGE START [END]        # file offsets, hex
    python3 ecu/m96dis.py IMAGE --xref ADDR [ADDR..]  # who names a 16-bit address

The instruction set is the MCS-96 family's (opcode map, addressing modes,
operand order as the family's manual gives them): direct, immediate,
indirect (bit 0 of the register byte: auto-increment) and indexed (bit 0:
long, a 16-bit displacement, else a signed 8-bit one); three-operand forms
store the result in the last register named. Opcodes the family leaves
undefined, and the 80C196's extended-addressing ones this image is not
known to use, are printed as `??` and stop nothing.

**The memory map is a decision, not a datasheet fact**: file offsets
below 0xC000 are the same logical address; code at a file offset at or
above 0xC000 runs in a 16 KB window, logical 0xC000 + (offset mod 0x4000),
so a relative jump or call is resolved on the 16-bit logical address and
mapped back to the same bank, or to the fixed area below 0xC000. Every
routine read so far by hand (`0x1F0B1`, `0x21042`, `0x4C49`) and the
measuring-block handlers resolve consistently under it; it is a
hypothesis about the hardware's bank switch that nothing here proves.
"""
import sys

FIXED_END = 0xC000
WINDOW = 0x4000

# Mnemonics of the regular block 0x40-0xBF: four addressing modes each.
_ALU = {
    0x40: ("AND", 3, 2), 0x44: ("ADD", 3, 2), 0x48: ("SUB", 3, 2),
    0x4C: ("MULU", 3, 2), 0x50: ("ANDB", 3, 1), 0x54: ("ADDB", 3, 1),
    0x58: ("SUBB", 3, 1), 0x5C: ("MULUB", 3, 1),
    0x60: ("AND", 2, 2), 0x64: ("ADD", 2, 2), 0x68: ("SUB", 2, 2),
    0x6C: ("MULU", 2, 2), 0x70: ("ANDB", 2, 1), 0x74: ("ADDB", 2, 1),
    0x78: ("SUBB", 2, 1), 0x7C: ("MULUB", 2, 1),
    0x80: ("OR", 2, 2), 0x84: ("XOR", 2, 2), 0x88: ("CMP", 2, 2),
    0x8C: ("DIVU", 2, 2), 0x90: ("ORB", 2, 1), 0x94: ("XORB", 2, 1),
    0x98: ("CMPB", 2, 1), 0x9C: ("DIVUB", 2, 1),
    0xA0: ("LD", 2, 2), 0xA4: ("ADDC", 2, 2), 0xA8: ("SUBC", 2, 2),
    0xAC: ("LDBZE", 2, 1), 0xB0: ("LDB", 2, 1), 0xB4: ("ADDCB", 2, 1),
    0xB8: ("SUBCB", 2, 1), 0xBC: ("LDBSE", 2, 1),
}
_SIGNED = {0x4C: "MUL", 0x5C: "MULB", 0x6C: "MUL", 0x7C: "MULB",
           0x8C: "DIV", 0x9C: "DIVB"}
_ONE = {0x01: "CLR", 0x02: "NOT", 0x03: "NEG", 0x05: "DEC", 0x06: "EXT",
        0x07: "INC", 0x11: "CLRB", 0x12: "NOTB", 0x13: "NEGB",
        0x15: "DECB", 0x16: "EXTB", 0x17: "INCB"}
_SHIFT = {0x08: "SHR", 0x09: "SHL", 0x0A: "SHRA", 0x0C: "SHRL",
          0x0D: "SHLL", 0x0E: "SHRAL", 0x0F: "NORML", 0x18: "SHRB",
          0x19: "SHLB", 0x1A: "SHRAB"}
_COND = ["JNST", "JNH", "JGT", "JNC", "JNVT", "JNV", "JGE", "JNE",
         "JST", "JH", "JLE", "JC", "JVT", "JV", "JLT", "JE"]
_NONE = {0xF0: "RET", 0xF2: "PUSHF", 0xF3: "POPF", 0xF4: "PUSHA",
         0xF5: "POPA", 0xF7: "TRAP", 0xF8: "CLRC", 0xF9: "SETC",
         0xFA: "DI", 0xFB: "EI", 0xFC: "CLRVT", 0xFD: "NOP", 0xFF: "RST"}


def logical(off):
    """The logical address code at file offset `off` runs at."""
    return off if off < FIXED_END else FIXED_END + off % WINDOW


def to_file(addr, origin):
    """A logical code address reached from code at file offset `origin`."""
    addr &= 0xFFFF
    if addr < FIXED_END:
        return addr
    base = origin - origin % WINDOW if origin >= FIXED_END else FIXED_END
    return base + addr - FIXED_END


def _s8(b):
    return b - 256 if b >= 128 else b


class Insn:
    __slots__ = ("off", "size", "op", "text", "target", "refs", "fields")

    def __init__(self, off, size, op, text, target=None, refs=(), fields=()):
        self.off, self.size, self.op, self.text = off, size, op, text
        self.target, self.refs, self.fields = target, tuple(refs), tuple(fields)

    def __repr__(self):
        return f"{self.off:05X}: {self.text}"


def _aop(img, p, aa, width):
    """One general operand at p: (text, length, memory address or None)."""
    b = img[p]
    if aa == 0:
        return f"{b:02X}", 1, b
    if aa == 1:
        if width == 1:
            return f"#{b:02X}", 1, None
        v = b | img[p + 1] << 8
        return f"#{v:04X}", 2, None
    if aa == 2:
        return f"[{b & 0xFE:02X}]{'+' if b & 1 else ''}", 1, None
    reg = b & 0xFE
    if b & 1:
        d = img[p + 1] | img[p + 2] << 8
        return f"{d:04X}[{reg:02X}]", 3, d if reg == 0 else None
    d = _s8(img[p + 1])
    return f"{d:+X}[{reg:02X}]", 2, (d & 0xFF) if reg == 0 else None


def decode(img, off):
    """Decode the instruction at file offset `off`."""
    op = img[off]
    pc = logical(off)

    def rel(size, disp):
        return to_file(pc + size + disp, off)

    if op == 0xFE and (img[off + 1] & 0xFC) in _SIGNED:
        inner = decode(img, off + 1)
        name = _SIGNED[img[off + 1] & 0xFC]
        text = name + inner.text[inner.text.index(" "):]
        return Insn(off, inner.size + 1, op, text, refs=inner.refs,
                    fields=inner.fields)
    if 0x40 <= op <= 0xBF:
        name, nops, width = _ALU[op & 0xFC]
        a, n, mem = _aop(img, off + 1, op & 3, width)
        regs = list(img[off + 1 + n: off + 1 + n + nops - 1])
        ops = [f"{r:02X}" for r in reversed(regs)] + [a]
        refs = ([mem] if mem is not None else []) + regs
        return Insn(off, 1 + n + nops - 1, op, f"{name} " + ",".join(ops),
                    refs=refs, fields=(a,) + tuple(regs))
    if op in (0xC0, 0xC2, 0xC3, 0xC4, 0xC6, 0xC7):
        name = "ST" if op < 0xC4 else "STB"
        a, n, mem = _aop(img, off + 1, op & 3, 2)
        src = img[off + 1 + n]
        return Insn(off, 2 + n, op, f"{name} {src:02X},{a}",
                    refs=([mem] if mem is not None else []) + [src])
    if 0xC8 <= op <= 0xCB or op in (0xCC, 0xCE, 0xCF):
        name = "PUSH" if op < 0xCC else "POP"
        a, n, mem = _aop(img, off + 1, op & 3, 2)
        return Insn(off, 1 + n, op, f"{name} {a}",
                    refs=[mem] if mem is not None else [])
    if op in _ONE:
        return Insn(off, 2, op, f"{_ONE[op]} {img[off + 1]:02X}",
                    refs=[img[off + 1]])
    if op in _SHIFT:
        c, r = img[off + 1], img[off + 2]
        cnt = f"#{c:X}" if c < 16 else f"{c:02X}"
        return Insn(off, 3, op, f"{_SHIFT[op]} {r:02X},{cnt}", refs=[r])
    if op == 0x00:
        return Insn(off, 2, op, "SKIP")
    if 0x20 <= op <= 0x2F:
        d = (op & 7) << 8 | img[off + 1]
        d -= 0x800 if d & 0x400 else 0
        t = rel(2, d)
        return Insn(off, 2, op, f"{'SJMP' if op < 0x28 else 'SCALL'} {t:05X}", t)
    if 0x30 <= op <= 0x3F:
        r, d = img[off + 1], _s8(img[off + 2])
        t = rel(3, d)
        name = "JBS" if op & 8 else "JBC"
        return Insn(off, 3, op, f"{name} {r:02X},{op & 7},{t:05X}", t, [r])
    if 0xD0 <= op <= 0xDF:
        t = rel(2, _s8(img[off + 1]))
        return Insn(off, 2, op, f"{_COND[op - 0xD0]} {t:05X}", t)
    if op in (0xE0, 0xE1):
        r = img[off + 1]
        t = rel(3, _s8(img[off + 2]))
        return Insn(off, 3, op, f"{'DJNZ' if op == 0xE0 else 'DJNZW'} {r:02X},{t:05X}", t, [r])
    if op in (0xE7, 0xEF):
        d = img[off + 1] | img[off + 2] << 8
        t = rel(3, d)
        return Insn(off, 3, op, f"{'LJMP' if op == 0xE7 else 'LCALL'} {t:05X}", t)
    if op == 0xE3:
        return Insn(off, 2, op, f"BR [{img[off + 1]:02X}]")
    if op in _NONE:
        return Insn(off, 1, op, _NONE[op])
    if op == 0xF6:
        return Insn(off, 2, op, f"IDLPD #{img[off + 1]:02X}")
    if op in (0x04, 0x14):
        return Insn(off, 3, op, f"{'XCH' if op == 0x04 else 'XCHB'} {img[off + 2]:02X},{img[off + 1]:02X}")
    if op in (0x0B, 0x1B):
        a, n, mem = _aop(img, off + 1, 3, 2)
        return Insn(off, 2 + n, op, f"{'XCH' if op == 0x0B else 'XCHB'} {img[off + 1 + n]:02X},{a}")
    if op == 0xC1:
        return Insn(off, 3, op, f"BMOV {img[off + 2]:02X},{img[off + 1]:02X}")
    if op == 0xCD:
        return Insn(off, 3, op, f"BMOVI {img[off + 2]:02X},{img[off + 1]:02X}")
    if op == 0xC5:
        return Insn(off, 3, op, f"CMPL {img[off + 2]:02X},{img[off + 1]:02X}")
    if op == 0xE2:
        return Insn(off, 4, op, "TIJMP")
    return Insn(off, 1, op, f"?? {op:02X}")


def disasm(img, start, end):
    out, p = [], start
    while p < end:
        i = decode(img, p)
        out.append(i)
        p += i.size
    return out


def listing(img, start, end):
    lines = []
    for i in disasm(img, start, end):
        raw = " ".join(f"{b:02X}" for b in img[i.off:i.off + i.size])
        lines.append(f"{i.off:05X} {logical(i.off):04X}  {raw:<18} {i.text}")
    return "\n".join(lines)


def main(argv):
    img = open(argv[0], "rb").read()
    if argv[1] == "--xref":
        want = [int(a, 16) for a in argv[2:]]
        for code in (range(0x2000, 0x6D00), range(0xC000, len(img))):
            p = code.start
            while p < code.stop:
                i = decode(img, p)
                for w in want:
                    if w in i.refs or f"{w:04X}[" in i.text or f"#{w:04X}" in i.text:
                        print(f"{i.off:05X} {logical(i.off):04X}  {i.text}")
                p += i.size
        return
    start = int(argv[1], 16)
    end = int(argv[2], 16) if len(argv) > 2 else start + 0x40
    print(listing(img, start, end))


if __name__ == "__main__":
    main(sys.argv[1:])
