#!/usr/bin/env python3
"""Tests for displaylog.py -- the display's drive summaries.

What is held: the album page's items are read with their local time; the
data file round-trips; drives are compared before and after a moment, the
short ones left out, the shift in drive-to-drive noise.
"""

from __future__ import annotations

import json
import os
import tempfile
import unittest

import displaylog as dl


class AlbumTest(unittest.TestCase):

    def test_items(self):
        data = [None, [["id1", ["https://x/a", 1, 1], 1795669503915, "h", 3600000],
                       ["id2", ["https://x/b", 1, 1], 1795669512145, "h", 3600000]]]
        html = ("<script>AF_initDataCallback({key: 'ds:1', hash: '2', data:"
                + json.dumps(data) + ", sideChannel: {}});</script>")
        got = dl.album_items(html)
        self.assertEqual(got[0], ("2026-11-26 06:05:03", "https://x/a"))
        self.assertEqual(len(got), 2)


class DataTest(unittest.TestCase):

    def test_round_trip_and_compare(self):
        rows = []
        for i, h in enumerate([60, 62, 58, 61, 59, 60, 63]):
            rows.append({"time": f"2026-11-0{i + 1} 10:00", "drv_min": "12",
                         "drv_health": str(h)})
        for i, h in enumerate([45, 47, 44]):
            rows.append({"time": f"2026-11-2{i} 10:00", "drv_min": "12",
                         "drv_health": str(h)})
        rows.append({"time": "2026-11-25 10:00", "drv_min": "2",
                     "drv_health": "99"})                 # too short: left out
        with tempfile.TemporaryDirectory() as d:
            path = os.path.join(d, "x.csv")
            dl.save(rows, path)
            back = dl.load(path)
        self.assertEqual(len(back), len(rows))
        bm, bn, am, an, z = dl.compare(back, "2026-11-15")["drv_health"]
        self.assertEqual((bm, bn, am, an), (60.0, 7, 45.0, 3))
        self.assertLess(z, -dl.Z_MOVED)


if __name__ == "__main__":
    unittest.main()
