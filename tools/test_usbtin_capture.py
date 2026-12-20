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


if __name__ == "__main__":
    unittest.main()
