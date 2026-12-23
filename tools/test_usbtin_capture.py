#!/usr/bin/env python3
"""Tests for the part of usbtin_capture.py that does not need an adapter.

pyserial is this project's only third-party dependency and CI installs
nothing, which is why the module is written to stay importable without it.
record() is the piece worth testing: it is where the frames become the file,
and where Ctrl-C is turned from a traceback into a supported ending.
"""

from __future__ import annotations

import datetime
import io
import os
import tempfile
import time
import unittest

import canlog
import usbtin_capture as uc
from usbtin_capture import CR, record

#: The laptop's clock in these tests: a fixed moment, an hour east of UTC.
WHEN = datetime.datetime(2026, 12, 20, 7, 41, 12, 345000,
                         tzinfo=datetime.timezone(datetime.timedelta(hours=1)))
HEAD = "# host clock at the first frame: 2026-12-20T07:41:12.345+01:00\n"


def clock():
    return WHEN


class FakeSerial:
    """Hands out canned chunks, then does whatever `then` says."""

    def __init__(self, chunks, then=None):
        self.chunks = list(chunks)
        self.then = then

    def read(self, _n):
        if self.chunks:
            return self.chunks.pop(0)
        if self.then is not None:
            raise self.then
        return b""


def frames(*lines):
    return CR.join(l.encode("ascii") for l in lines) + CR


class Record(unittest.TestCase):
    def test_whole_lines_become_file_lines(self):
        ser = FakeSerial([frames("t1A08004001", "t4208010000")])
        fh = io.StringIO()
        n, stopped = record(ser, fh, time.monotonic() + 0.2, clock=clock)
        self.assertEqual(n, 2)
        self.assertFalse(stopped)
        self.assertEqual(fh.getvalue(), HEAD + "t1A08004001\nt4208010000\n")

    def test_a_line_split_across_two_reads_is_rejoined(self):
        ser = FakeSerial([b"t1A080", b"04001" + CR])
        fh = io.StringIO()
        n, _ = record(ser, fh, time.monotonic() + 0.2, clock=clock)
        self.assertEqual(fh.getvalue(), HEAD + "t1A08004001\n")
        self.assertEqual(n, 1)

    def test_a_partial_line_at_the_deadline_is_not_written(self):
        """Half a frame is not a frame; canlog would reject it."""
        ser = FakeSerial([b"t1A080"])
        fh = io.StringIO()
        n, _ = record(ser, fh, time.monotonic() + 0.1)
        self.assertEqual(n, 0)
        self.assertEqual(fh.getvalue(), "")

    def test_bel_and_blank_lines_are_dropped(self):
        ser = FakeSerial([frames("\x07", "", "t1A08004001")])
        fh = io.StringIO()
        n, _ = record(ser, fh, time.monotonic() + 0.2)
        self.assertEqual(n, 1)

    def test_ctrl_c_ends_the_capture_and_keeps_what_was_read(self):
        """A capture beside a drive ends by hand; that is not an abort."""
        ser = FakeSerial([frames("t1A08004001", "t4208010000")],
                         then=KeyboardInterrupt)
        fh = io.StringIO()
        n, stopped = record(ser, fh, time.monotonic() + 30.0, clock=clock)
        self.assertTrue(stopped)
        self.assertEqual(n, 2, "frames read before Ctrl-C must survive it")
        self.assertEqual(fh.getvalue(), HEAD + "t1A08004001\nt4208010000\n")

    def test_progress_is_called_and_is_optional(self):
        seen = []
        ser = FakeSerial([frames("t1A08004001")])
        record(ser, io.StringIO(), time.monotonic() + 0.2,
               lambda lines, left: seen.append(lines))
        self.assertTrue(seen)
        record(ser, io.StringIO(), time.monotonic() + 0.05)   # no progress: fine


class HostClock(unittest.TestCase):
    """The laptop's date and time at the first frame: written once, before
    it, read back by canlog.host_clock(), skipped by every parser."""

    def test_no_frame_no_line(self):
        fh = io.StringIO()
        record(FakeSerial([frames("\x07", "")]), fh, time.monotonic() + 0.1,
               clock=clock)
        self.assertEqual(fh.getvalue(), "")

    def test_the_line_reads_back_and_the_frames_read_as_before(self):
        with tempfile.TemporaryDirectory() as d:
            path = os.path.join(d, "drive_z1.txt")
            with open(path, "w", newline="\n") as fh:
                record(FakeSerial([frames("t1A080040010000000000" "3A2F", "t4208010000000000000A" "3A30")]),
                       fh, time.monotonic() + 0.2, clock=clock)
            self.assertEqual(canlog.host_clock(path), WHEN)
            got = canlog.parse_file(path, strict=True)
        self.assertEqual([(f.can_id, f.ts_ms) for f in got],
                         [(0x1A0, 0x3A2F), (0x420, 0x3A30)])

    def test_a_capture_without_the_line_has_no_clock(self):
        with tempfile.TemporaryDirectory() as d:
            path = os.path.join(d, "old_z1.txt")
            with open(path, "w") as fh:
                fh.write("t1A0800400100000000003A2F\n")
            self.assertIsNone(canlog.host_clock(path))


class Chip:
    """A USBtin with its channel closed: W, G and m act on the registers as
    firmware 1.8 does; `dead` addresses ignore a write and still answer CR."""

    def __init__(self, dead=()):
        self.reg, self.dead, self.out, self.sent = {}, dead, b"", []

    def reset_input_buffer(self):
        self.out = b""

    def flush(self):
        pass

    def write(self, data):
        cmd = data.rstrip(CR)
        self.sent.append(cmd)
        if cmd[:1] == b"W":
            at, value = int(cmd[1:3], 16), int(cmd[3:5], 16)
            if at not in self.dead:
                self.reg[at] = value
            self.out = CR
        elif cmd[:1] == b"G":
            self.out = b"%02X" % self.reg.get(int(cmd[1:3], 16), 0) + CR
        elif cmd == b"mFFFFFFFF":
            for at in range(0x20, 0x28):
                self.reg[at] = 0
            self.out = CR
        else:
            self.out = uc.BEL

    def read(self, n):
        got, self.out = self.out[:n], self.out[n:]
        return got

    def takes(self, can_id):
        """The datasheet's Table 4-2 over the registers, a standard frame."""
        def word(at):
            return self.reg.get(at, 0) << 3 | self.reg.get(at + 1, 0) >> 5
        return any((can_id ^ word(f)) & word(m) == 0
                   for m, fs in ((0x20, (0x00, 0x04)), (0x24, (0x08, 0x10, 0x14, 0x18)))
                   for f in fs)


class Filter(unittest.TestCase):
    OTHERS = (0x050, 0x0C2, 0x488, 0x4A0, 0x5A0, 0x5D0, 0x5D8)

    def test_every_filter_takes_what_a_fixture_keeps_and_nothing_else_of_the_cars(self):
        for name in uc.FILTERS:
            chip = Chip()
            uc.set_filter(chip, name)
            for i in uc.FILTER_KEEPS:
                self.assertTrue(chip.takes(i), f"{name}: {i:03X}")
                self.assertTrue(any(uc.accepts(name, i)))
            for i in self.OTHERS:
                self.assertFalse(chip.takes(i), f"{name}: {i:03X}")
                self.assertFalse(any(uc.accepts(name, i)))

    def test_the_buffers_are_as_the_comments_say(self):
        def rolls(name):
            return {i for i in uc.FILTER_KEEPS if uc.accepts(name, i)[0]}
        self.assertEqual(set(uc.FILTER_KEEPS) - rolls("kept"), {0x420, 0x480, 0x520})
        self.assertEqual(rolls("split"), {0x280, 0x480, 0x6B0, 0x6B1, 0x6B2, 0x6B3})

    def test_no_data_byte_is_filtered_and_no_extended_frame_let_in(self):
        for name in uc.FILTERS:
            reg = dict(uc.filter_registers(name))
            self.assertEqual([reg[a] for a in (0x22, 0x23, 0x26, 0x27)], [0] * 4)
            self.assertTrue(all(reg[a + 1] & 0x1F == 0 for a in uc.RXF_AT))

    def test_a_register_that_did_not_take_ends_it_with_the_filter_cleared(self):
        chip = Chip(dead=(0x10,))
        with self.assertRaises(SystemExit):
            uc.set_filter(chip, "kept")
        self.assertTrue(all(chip.takes(i) for i in range(0x800)))

    def test_clearing_takes_everything_and_a_refusal_is_only_said(self):
        chip = Chip()
        uc.set_filter(chip, "split")
        self.assertTrue(uc.clear_filter(chip))
        self.assertTrue(all(chip.takes(i) for i in range(0x800)))
        self.assertIsNone(uc.try_command(chip, b"v"))

    def test_the_file_says_it_was_filtered(self):
        with tempfile.TemporaryDirectory() as d:
            path = os.path.join(d, "f_z1.txt")
            with open(path, "w", newline="\n") as fh:
                record(FakeSerial([frames("t1A080040010000000000" "3A2F")]), fh,
                       time.monotonic() + 0.2, clock=clock,
                       note="acceptance filter: kept")
            with open(path) as fh:
                self.assertEqual(fh.readlines()[1], "# acceptance filter: kept\n")
            self.assertEqual(canlog.host_clock(path), WHEN)
            self.assertEqual(len(canlog.parse_file(path, strict=True)), 1)


if __name__ == "__main__":
    unittest.main()
