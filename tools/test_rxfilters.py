"""Every identifier the firmware listens for has a receive filter, written and enabled.

7.1 to 7.3 listed ten identifiers and wrote and enabled nine filters: 0x6B6
never came in, and the display showed "not known" for all of it (24/12/2026).
The host tests feed decode_frame() directly and never pass the filters, so
nothing saw it. This runs hal_can_init() itself, compiled by gcc against the
stub registers of test/xc8stub/xc.h, and reads them back.
"""
import os
import re
import shutil
import subprocess
import tempfile
import unittest

ROOT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..")
SRC = os.path.join(ROOT, "src")
STUB = os.path.join(ROOT, "test", "xc8stub")


def _read(*path):
    with open(os.path.join(*path), encoding="utf-8") as f:
        return f.read()


def listed():
    """The identifiers of k_rx_ids[], in order, by config.h's numbers."""
    table = re.search(r"k_rx_ids\[\] = \{(.*?)\};", _read(SRC, "hal_can.c"), re.S).group(1)
    names = re.findall(r"\bCAN_ID_\w+", table)
    config = _read(SRC, "config.h")
    return [int(re.search(rf"#define {n}\s+0x([0-9A-Fa-f]+)u", config).group(1), 16)
            for n in names]


@unittest.skipUnless(shutil.which("gcc"), "needs gcc")
class Filters(unittest.TestCase):
    def test_every_identifier_has_its_filter_written_and_enabled(self):
        ids = listed()
        self.assertEqual(ids[-1], 0x6B6)
        cells = sorted(set(re.findall(r"SFR8\((\w+)\)", _read(STUB, "xc.h"))) - {"name"})
        bits = sorted(set(re.findall(r"SFRBITS\((\w+),", _read(STUB, "xc.h"))) - {"name"})
        show = "".join(f'printf("%d %02X%02X\\n", {i}, RXF{i}SIDH, RXF{i}SIDL);'
                       for i in range(len(ids)))
        program = f"""#include <stdio.h>
#define CANSTAT CANCON      /* the module takes every mode it is asked for */
#include "{os.path.join(SRC, 'hal_can.c')}"
{"".join(f"__typeof__({c}) {c};" for c in cells)}
{"".join(f"__typeof__({b}bits) {b}bits;" for b in bits)}
int main(void) {{
    (void)hal_can_init(HAL_CAN_MODE_NORMAL);
    printf("en %02X%02X\\n", RXFCON1, RXFCON0);
    {show}
    return 0;
}}
"""
        with tempfile.TemporaryDirectory() as d:
            c, exe = os.path.join(d, "t.c"), os.path.join(d, "t")
            with open(c, "w", encoding="utf-8") as f:
                f.write(program)
            subprocess.run(["gcc", "-std=gnu11", "-I", SRC, "-I", STUB, "-o", exe, c],
                           check=True)
            out = subprocess.run([exe], check=True, stdout=subprocess.PIPE, text=True).stdout
        lines = dict(line.split() for line in out.splitlines())
        self.assertEqual(int(lines.pop("en"), 16), (1 << len(ids)) - 1)
        got = [int(lines[str(i)], 16) >> 5 for i in range(len(ids))]
        self.assertEqual([hex(x) for x in got], [hex(x) for x in ids])


if __name__ == "__main__":
    unittest.main()
