"""Read-only checks on the owner's original M5.9.2 image. No image output.
python3 -I docs/audit/engine-health/A006_rom.py ORIGINAL [REMAP]

Tiny interpreter for selected paths, not a general CPU emulator. Intel
MCS-96 instruction set, byte operands and little-endian word registers.
Bounds, special states, analogue conversion and scheduling are not modelled.
Table calls are stubbed at the bottom left grid point and warm endpoints.
"""
import hashlib
from pathlib import Path
import sys

sys.path.insert(0, str(Path("ecu").resolve()))
import m59img


def require(condition):
    if not condition:
        raise ValueError("unexpected image or path")


class Trace:
    def __init__(self, rom, ii=None, pp=None):
        self.rom = rom
        self.r = bytearray(65536)
        self.r[0x6d00:0xc000] = rom[0x6d00:0xc000]
        self.put(0x24, 0x6d00)
        self.put(0x2a, 0x855a)
        self.put(0xCF70, 0x8000)
        self.put(0xC802, 0x8000)
        self.put(0xCEC0, 0x6000)
        self.r[0xC874] = self.r[0xC88C] = self.r[0xD339] = 128
        self.r[0xD337] = 53
        self.alt = {0xa57f: ii, 0xa5d3: pp}
        self.run(0x13bf3)
        self.put(0xfc, 0x11)  # synthetic C804 flags, as loaded at 0x4BED
        self.r[0xf4] = 0

    def word(self, p):
        return self.r[p] + 256*self.r[p+1]

    def put(self, p, x):
        self.r[p:p+2] = (x & 65535).to_bytes(2, "little")

    def lookup(self, target):
        p = self.word(self.word(0x2a)+self.word(0x1a))
        if target == 0x3cc9:
            require(p in self.alt)
            raw = self.alt[p] if self.alt[p] is not None else m59img.table(self.rom, p)[3][0][0]
        else:
            require(target == 0x3c47 and p in (0xa821, 0xa82f))
            _, n, _, end = m59img.axis(self.rom, p)
            raw = self.rom[end+n-1]
        self.put(0x1c, raw << 8)

    def run(self, pc):
        a, r = self.rom, self.r
        z = carry = False
        for _ in range(250):
            pos = pc
            op, x, y, h, k, l = a[pc:pc+6]
            pc += 1
            if op == 0xf0:
                return
            if op == 0xef:
                pc += 2
                self.lookup(((0xc000 | (pc & 0x3fff))+x+256*y) & 0xffff)
            elif op in (0x20, 0x27):
                pc += 1+x-(256 if op == 0x27 else 0)
            elif 0x30 <= op <= 0x3f:
                pc += 2
                if bool(r[x] & (1 << (op & 7))) == bool(op & 8):
                    pc += y-(256 if y >= 128 else 0)
            elif op in (0xd1, 0xd3, 0xd7, 0xdb, 0xdf):
                pc += 1
                if {0xd1: not carry or z, 0xd3: not carry, 0xd7: not z,
                    0xdb: carry, 0xdf: z}[op]:
                    pc += x-(256 if x >= 128 else 0)
            elif op == 0xa1:
                self.put(h, x+256*y)
                pc += 3
            elif op in (0xb0, 0xb1):
                r[y] = r[x] if op == 0xb0 else x
                pc += 2
            elif op in (0x11, 0x13, 0x15):
                r[x] = {0x11: 0, 0x13: -r[x], 0x15: r[x]-1}[op] & 255
                z = r[x] == 0
                pc += 1
            elif op in (0xa3, 0xb3, 0xc3, 0xc7, 0x8b, 0x9b, 0x57):
                require(x & 1)
                addr = self.word(x-1)+y+256*h
                pc += 4
                if op == 0xa3:
                    self.put(k, self.word(addr))
                elif op == 0xb3:
                    r[k] = r[addr]
                elif op == 0xc3:
                    self.put(addr, self.word(k))
                elif op == 0xc7:
                    r[addr] = r[k]
                elif op == 0x57:
                    v = r[addr]+r[k]
                    r[l] = v & 255
                    carry, z = v > 255, r[l] == 0
                    pc += 1
                else:
                    read = self.word if op == 0x8b else r.__getitem__
                    u,v = read(k),read(addr)
                    carry, z = u >= v, u == v
            elif op in (0x71, 0x91, 0x74, 0x75, 0x79, 0x99, 0x98):
                arg = r[x] if op in (0x74, 0x98) else x
                v = {0x71:r[y]&arg, 0x91:r[y]|arg, 0x74:r[y]+arg,
                     0x75:r[y]+arg}.get(op, r[y]-arg)
                carry = v >= 0 if op in (0x79, 0x99, 0x98) else v > 255
                z = v & 255 == 0
                if op not in (0x98, 0x99):
                    r[y] = v & 255
                pc += 2
            elif op in (0x64, 0x68, 0x88):
                u, v = self.word(y), self.word(x)
                w = u+v if op == 0x64 else u-v
                carry, z = (w > 65535 if op == 0x64 else u >= v), w & 65535 == 0
                if op != 0x88:
                    self.put(y, w)
                pc += 2
            elif op in (0x5c, 0x7c):
                self.put(h if op == 0x5c else y, r[x]*r[y])
                pc += 3 if op == 0x5c else 2
            elif op in (0x09, 0x19):
                if op == 0x09:
                    self.put(y, self.word(y) << x)
                else:
                    r[y] = (r[y] << x) & 255
                pc += 2
            else:
                raise ValueError(f"unhandled instruction at {pos:X}")
            if pc == 0x4dc6:  # stop just after C802 was stored
                return
        raise RuntimeError("step limit")

    def tick(self, raw):
        old = self.word(0xc802)
        self.r[0xc816] = raw
        self.run(0x4c49)
        self.run(0x4d38)
        return self.word(0xc802)-old


def main():
    a = Path(sys.argv[1]).read_bytes()
    require(hashlib.sha256(a).hexdigest() == m59img.ORIGINAL_SHA256)
    if len(sys.argv) > 2:
        b = Path(sys.argv[2]).read_bytes()
        require(len(a) == len(b))
        delta = [i for i in range(len(a)) if a[i] != b[i]]
        print("remap", hashlib.sha256(b).hexdigest(), len(delta), "differences")
        print("changes in 0xA57F..0xA83C", sum(0xa57f <= x < 0xa83d for x in delta))
    require(a[0x71a9] == 125 and a[0x8236:0x8238] == bytes((0x16, 0x20)))
    require(m59img.m59_sum(a, m59img.hole_end(a)[0]) == 0xa808)
    for group in (1, 4, 6, 14, 31, 32, 33, 36, 37):
        pos = 0x81b6+4*(group-1)
        vec = [0x87e+2*(v-1) for v in a[pos:pos+4] if v != 125]
        print(group, [hex(0x20000+int.from_bytes(a[p:p+2], "little")) for p in vec])
    for offset in (0, 18):
        for slot in (0x2d8, 0x2da, 0x2dc):
            j = 0x855a+offset+slot
            p = int.from_bytes(a[j:j+2], "little")
            rpm, load, start, data = m59img.table(a, p)
            print(offset, hex(slot), hex(p), 40*rpm[2][0], load[2][:3], hex(start), data[0][:3])
    require(a[0xa627:0xa70b] == a[0xa70b:0xa7ef])
    for ii, pp, expected in ((None,None,(10,34)), (10,34,(10,34)),
                             (9,29,(8,28)), (8,28,(8,28))):
        cpu = Trace(a, ii, pp)
        gains = tuple(cpu.r[0xc81c:0xc81e])
        require(gains == expected)
        cpu.r[0xd336] = 128
        changes = [cpu.tick(x) for x in (124,125,125)]
        print("grid overrides", ii, pp, "I P", gains, "deltas", changes)
        require(changes == [gains[0], -16*gains[1], -gains[0]])
    # For A4=20 only, project the first-row linear interpolation
    # (0x3D62..0x3D9C) and pass its top byte into the gain code.
    for load in range(35, 47):
        results = []
        for overrides in ((None, None), (8, 28)):
            raw = []
            for p, proposed in zip((0xa57f, 0xa5d3), overrides):
                rpm, axis, _, data = m59img.table(a, p)
                require(rpm[2][0] >= 20 and axis[2][1:3] == [35, 46])
                left = data[0][1] if proposed is None else proposed
                right = data[0][2]
                raw.append(left + (right-left)*(load-35)//11)
            cpu = Trace(a, *raw)
            results.append(tuple(cpu.r[0xc81c:0xc81e]))
        print("first-row load, original and proposed I P", load, *results)
        if load in (35, 39, 45, 46):
            require(results == {35: [(10, 34), (8, 28)], 39: [(12, 40), (10, 36)],
                                45: [(16, 48)]*2, 46: [(18, 50)]*2}[load])
    for delay in (-5, -4, -2, 0, 1, 2):
        for raw in (124,125):
            cpu = Trace(a)
            cpu.r[0xd336] = 128+delay
            if raw == 124:
                cpu.r[0xfc] |= 32
            seq = [cpu.tick(raw) for _ in range(7)]
            print("bias", delay, "probe", raw, "deltas", seq)
            sign = 1 if raw == 124 else -1
            hold = max(0, -sign * delay)
            require(seq == [0]*hold + [sign*544] + [sign*10]*(6-hold))


if __name__ == "__main__":
    main()
