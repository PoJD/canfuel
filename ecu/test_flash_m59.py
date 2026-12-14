"""Tests for flash_m59.py against a fake ecuflash (no cable, no ECU).

The fake prints the words the real tool prints (ecuflash/Program.cs) and,
for a calibration read, writes the first 48 KB of the image named in
FAKE_ECU_IMAGE: what an ECU holding that image would return.
"""

import hashlib
import os
import stat
import sys
import tempfile
import unittest
from unittest import mock

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import flash_m59  # noqa: E402
import m59img  # noqa: E402
from test_m59img import synthetic  # noqa: E402

FAKE = r'''#!{python}
import os, sys
args = sys.argv[1:]
log = os.environ["FAKE_LOG"]
open(log, "a").write(" ".join(args) + "\n")
mode = os.environ.get("FAKE_MODE", "ok")
if args[:3] == ["kwp", "read", "cal"]:
    out = args[-1]
    data = open(os.environ["FAKE_ECU_IMAGE"], "rb").read()[:0xC000]
    open(out, "wb").write(data)
    sys.stderr.write("Calibration read succeeded. 49152 bytes, 0x0000-0xBFFF.\n")
elif args[:3] == ["kwp", "write", "full"]:
    if mode == "ok":
        sys.stderr.write("Writing ECU flash memory succeeded.\n")
    elif mode == "fail":
        sys.stderr.write("FAILURE at erase. no answer\n")
        sys.exit(1)
    elif mode == "both":
        sys.stderr.write("Writing ECU flash memory succeeded.\n")
        sys.stderr.write("FAILURE at verify. no answer\n")
    elif mode == "silent":
        sys.stderr.write("connecting...\n")
    else:
        sys.stderr.write("Cancelled. Nothing was erased.\n")
        sys.exit(1)
else:
    sys.stderr.write("fake ecuflash\n")
'''


class Flash(unittest.TestCase):
    def setUp(self):
        self.d = tempfile.mkdtemp()
        self.orig = synthetic()
        p = mock.patch.object(m59img, "ORIGINAL_SHA256",
                              hashlib.sha256(self.orig).hexdigest())
        p.start()
        self.addCleanup(p.stop)
        self.origf = self.path("orig.bin", self.orig)
        self.z4, _ = m59img.stagez(self.orig, 4)
        self.z4f = self.path("z4.bin", self.z4)
        self.exe = os.path.join(self.d, "ecuflash")
        with open(self.exe, "w") as f:
            f.write(FAKE.format(python=sys.executable))
        os.chmod(self.exe, os.stat(self.exe).st_mode | stat.S_IEXEC)
        self.calls = os.path.join(self.d, "calls.txt")
        os.environ["FAKE_LOG"] = self.calls
        os.environ["FAKE_ECU_IMAGE"] = self.origf
        os.environ["FAKE_MODE"] = "ok"

    def path(self, name, data):
        p = os.path.join(self.d, name)
        with open(p, "wb") as f:
            f.write(data)
        return p

    def flash(self, *args):
        with mock.patch("sys.stdout"):
            return flash_m59.main(["--exe", self.exe] + list(args))

    def called(self):
        return open(self.calls).read().splitlines() if os.path.exists(
            self.calls) else []

    def test_read_finds_the_original(self):
        out = os.path.join(self.d, "o")
        self.assertEqual(self.flash("read", "--orig", self.origf,
                                    "--out", out), 0)
        self.assertEqual(self.called()[0].split()[:6],
                         ["kwp", "read", "cal", "--slow", "-f", "-vv"])

    def test_read_tells_stagez_from_the_original(self):
        out = os.path.join(self.d, "o")
        os.environ["FAKE_ECU_IMAGE"] = self.z4f
        self.assertEqual(self.flash("read", "--orig", self.origf,
                                    "--out", out), 1)
        self.assertEqual(self.flash("read", "--orig", self.origf, "--out",
                                    out, "--expect", self.z4f), 0)

    def test_write_sends_the_verified_image(self):
        out = os.path.join(self.d, "o")
        self.assertEqual(self.flash("write", self.z4f, "--orig", self.origf,
                                    "--out", out, "--yes"), 0)
        call = self.called()[0].split()
        self.assertEqual(call[:5], ["kwp", "write", "full", "--layout",
                                    "29F200"])
        self.assertIn("-f", call)
        self.assertEqual(call[-1], self.z4f)

    def test_write_sends_a_shaped_image_only_with_its_recipe(self):
        steep, _ = m59img.shaped(self.orig, "steep")
        f = self.path("steep.bin", steep)
        out = os.path.join(self.d, "o")
        with self.assertRaises(SystemExit):
            self.flash("write", f, "--orig", self.origf, "--out", out,
                       "--yes")
        with self.assertRaises(SystemExit):
            self.flash("write", f, "--orig", self.origf, "--out", out,
                       "--recipe", "idle860-steep", "--yes")
        self.assertEqual(self.called(), [])
        self.assertEqual(self.flash("write", f, "--orig", self.origf,
                                    "--out", out, "--recipe", "steep",
                                    "--yes"), 0)
        self.assertEqual(self.called()[0].split()[-1], f)

    def test_write_reports_a_failure(self):
        os.environ["FAKE_MODE"] = "fail"
        out = os.path.join(self.d, "o")
        self.assertEqual(self.flash("write", self.origf, "--orig",
                                    self.origf, "--out", out, "--yes"), 1)

    def test_write_is_a_success_only_on_a_success_line_alone(self):
        out = os.path.join(self.d, "o")
        for mode, rc in (("both", 1), ("cancel", 3), ("silent", 4)):
            os.environ["FAKE_MODE"] = mode
            self.assertEqual(self.flash("write", self.origf, "--orig",
                                        self.origf, "--out", out, "--yes"),
                             rc, mode)

    def test_write_refuses_a_wrong_image_before_the_cable(self):
        bad = bytearray(self.z4)
        bad[0x9000] ^= 1
        badf = self.path("bad.bin", bytes(bad))
        out = os.path.join(self.d, "o")
        with self.assertRaises(SystemExit):
            self.flash("write", badf, "--orig", self.origf, "--out", out,
                       "--yes")
        with self.assertRaises(SystemExit):   # 4 steps is not 8 steps
            self.flash("write", self.z4f, "--orig", self.origf, "--out",
                       out, "--steps", "8", "--yes")
        with self.assertRaises(SystemExit):   # lowered is not raised
            self.flash("write", self.z4f, "--orig", self.origf, "--out",
                       out, "--advance", "--yes")
        self.assertEqual(self.called(), [])

    def test_write_asks_first(self):
        out = os.path.join(self.d, "o")
        with mock.patch("builtins.input", return_value="no"):
            self.assertEqual(self.flash("write", self.z4f, "--orig",
                                        self.origf, "--out", out), 1)
        self.assertEqual(self.called(), [])


if __name__ == "__main__":
    unittest.main()
