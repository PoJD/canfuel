#!/usr/bin/env python3
"""Tests for canlog.py -- both log formats plus anchors against real fixtures.

Running them:
    python -m unittest discover -s tools -p 'test_*.py' -v
    python tools/test_canlog.py

There are two goals here. One is checking the parser itself. The other is
pinning down a handful of values read out of the real logs. If the fixtures
were ever re-encoded or swapped, these tests catch it before anyone tunes
firmware against them.

Every number below was measured from these specific files, not copied from
the specification. Where measurement and specification disagree it is noted
at the test and in docs/firmware/can-decoding.md.
"""

from __future__ import annotations

import fixturecache  # noqa: F401 -- before any canlog import; see its docstring
import fixturesummary
import statistics
import unittest
from pathlib import Path

import canlog
from canlog import Frame, LogFormatError, parse_file, parse_line, undouble

FIXTURES = Path(__file__).resolve().parent.parent / "test" / "fixtures"

# Period of frame 0x480. For logs without timestamps this is the only way to
# turn the counter into a rate, so every absolute value below hangs off it.
PERIOD_0X480_S = 0.0495


def u16le(data: bytes, i: int) -> int:
    return data[i] | data[i + 1] << 8


class TestParseLineSlcan(unittest.TestCase):
    """Format A -- raw slcan stream."""

    def test_standard_frame(self):
        f = parse_line("t1a0800400100fefe001d")
        self.assertEqual(f.can_id, 0x1A0)
        self.assertEqual(f.dlc, 8)
        self.assertEqual(f.data, bytes.fromhex("00400100fefe001d"))
        self.assertIsNone(f.ts_ms)

    def test_adapter_timestamp(self):
        """Opened with Z1 the USBtin appends four hex digits of milliseconds.

        The five oldest fixtures have none -- they were recorded with
        timestamping off -- but the `_z1` recordings that resolved questions 1
        and 9 do, and it is the adapter's own clock rather than the host's.
        """
        f = parse_line("t1a0800400100fefe001d2a3f")
        self.assertEqual(f.can_id, 0x1A0)
        self.assertEqual(f.data, bytes.fromhex("00400100fefe001d"))
        self.assertEqual(f.ts_ms, 0x2A3F)

    def test_adapter_timestamp_on_a_short_frame(self):
        f = parse_line("t5d060003490900321234")
        self.assertEqual(f.can_id, 0x5D0)
        self.assertEqual(f.dlc, 6)
        self.assertEqual(f.ts_ms, 0x1234)

    def test_a_truncated_timestamp_is_an_error(self):
        # Silently ignoring a partial tail would hand the caller a frame with
        # no time on a recording made specifically to have one.
        with self.assertRaises(LogFormatError):
            parse_line("t1a0800400100fefe001d2a3")

    def test_short_dlc(self):
        # 0x5D0 arrives with DLC 6, not 8 -- the classic trap for a parser
        # that assumes a fixed length.
        f = parse_line("t5d06000349090032")
        self.assertEqual(f.can_id, 0x5D0)
        self.assertEqual(f.dlc, 6)
        self.assertEqual(f.data, bytes.fromhex("000349090032"))

    def test_dlc_four(self):
        f = parse_line("t050400507020")
        self.assertEqual(f.can_id, 0x050)
        self.assertEqual(f.dlc, 4)
        self.assertEqual(f.data, bytes.fromhex("00507020"))

    def test_extended_id(self):
        f = parse_line("T1234567881122334455667788")
        self.assertEqual(f.can_id, 0x12345678)
        self.assertEqual(f.dlc, 8)

    def test_whitespace_and_blank(self):
        self.assertIsNone(parse_line(""))
        self.assertIsNone(parse_line("   \n"))
        self.assertEqual(parse_line("  t050400507020  \n").can_id, 0x050)

    def test_truncated_payload_raises(self):
        with self.assertRaises(LogFormatError):
            parse_line("t1a08004001")

    def test_dlc_over_eight_raises(self):
        with self.assertRaises(LogFormatError):
            parse_line("t1a09004001000000000000")

    def test_non_hex_raises(self):
        with self.assertRaises(LogFormatError):
            parse_line("t1a080040zz00fefe001d")


class TestParseLineViewer(unittest.TestCase):
    """Format B -- TSV export from USBtinViewer."""

    ICON = "jar:file:/C:/x/USBtinViewer_v1.3.1.jar!/res/icons/receive.png"

    def line(self, ts, can_id, dlc, data):
        return f"{ts}\t{self.ICON}\t{can_id}\t{dlc}\t{data}"

    def test_receive_row(self):
        f = parse_line(self.line("2078", "320h", "8", "05 00 86 00 00 00 00 00"))
        self.assertEqual(f.ts_ms, 2078)
        self.assertEqual(f.can_id, 0x320)
        self.assertEqual(f.data, bytes.fromhex("0500860000000000"))

    def test_short_dlc_row(self):
        f = parse_line(self.line("2124", "5d0h", "6", "00 03 49 09 00 32"))
        self.assertEqual(f.can_id, 0x5D0)
        self.assertEqual(f.dlc, 6)

    def test_info_row_is_skipped(self):
        info = "jar:file:/C:/x/USBtinViewer_v1.3.1.jar!/res/icons/info.png"
        self.assertIsNone(parse_line(f"\t{info}\t\t\tConnected to USBtin (FW0105/HW0100, SN: FFFF)"))
        self.assertIsNone(parse_line(f"\t{info}\t\t\tDisconnected"))

    def test_dlc_mismatch_raises(self):
        with self.assertRaises(LogFormatError):
            parse_line(self.line("2078", "320h", "8", "05 00 86"))


class TestFormatDetection(unittest.TestCase):
    def test_tab_decides(self):
        """The tab tells the formats apart; slcan never contains one."""
        self.assertIsNone(parse_line("t1a0800400100fefe001d").ts_ms)
        self.assertIsNotNone(parse_line("2078\ticon\t1a0h\t8\t00 40 01 00 fe fe 00 1d").ts_ms)

    def test_frame_is_hashable_and_comparable(self):
        a = Frame(None, 0x480, b"\x01\x02")
        b = Frame(None, 0x480, b"\x01\x02")
        self.assertEqual(a, b)
        self.assertEqual(len({a, b}), 1)


class TestFixturesExist(unittest.TestCase):
    EXPECTED = [
        "01_ign_only.txt", "02_idle_60s.txt", "03_drive.txt", "05_rev3000.txt",
        "06_trip_reset.txt", "07_accel.txt", "idle.txt",
    ]

    def test_all_present(self):
        for name in self.EXPECTED:
            self.assertTrue((FIXTURES / name).is_file(), f"missing fixture {name}")


class TestFixtureContent(unittest.TestCase):
    """Anchors against the real logs. Every value measured from these files.

    A test about every fixture reads fixturesummary.py's facts, not the
    frames: parsing the whole corpus on every run had grown to most of an
    hour and past the memory of a cloud container. The facts are the same
    ones, read from each file by fixturesummary.summarise() and checked
    afresh wherever a file or that code changed. A test about one named
    fixture parses it, as before.
    """

    @classmethod
    def setUpClass(cls):
        cls.facts = fixturesummary.load().facts

    def frames(self, name):
        return parse_file(FIXTURES / name)

    def ids(self, name, without_switch_off=False):
        seen = {int(k, 16) for k in self.facts[name]["ids"]}
        if without_switch_off and name == self.SWITCH_OFF_LOG:
            seen -= self.SWITCH_OFF_IDS
        return seen

    def count(self, name, can_id):
        return self.facts[name]["ids"].get(f"{can_id:X}", [0])[0]

    def rare(self, can_id):
        """(log, Frame) for every frame of a rare identifier in the corpus.

        fixturesummary keeps every frame of an identifier that appears at
        most RARE_MAX times in its file; the assertion makes sure none of the
        identifiers asked about has outgrown that anywhere.
        """
        out = []
        for name, facts in self.facts.items():
            n = self.count(name, can_id)
            self.assertLessEqual(n, fixturesummary.RARE_MAX,
                                 f"{name}: 0x{can_id:X} is no longer rare")
            out += [(name, Frame(t, i, bytes.fromhex(d)))
                    for t, i, d in facts["rare"] if i == can_id]
        return out

    # -- IDs on the bus -----------------------------------------------------

    REGULAR_IDS = {0x050, 0x0C2, 0x1A0, 0x280, 0x288, 0x320,
                   0x420, 0x480, 0x488, 0x4A0, 0x520, 0x5A0, 0x5D0, 0x5D8}

    #: Seen, not periodic, and excluded from the set above rather than added
    #: to it. Each has its own test below saying exactly where it appears.
    ONE_SHOT_IDS = {0x767, 0x200}

    #: Recorded through the adapter's filter rather than off the whole bus, to
    #: keep an hour of driving to a size a repository can hold. They carry
    #: exactly the six identifiers the firmware accepts (and 0x520 in those
    #: cut from 10/11/2026 on) and nothing else, so
    #: they say nothing about what else is on the bus -- and must not be read
    #: as evidence that the other eight have gone quiet.
    FILTERED = {"19_postfix_drive_z1.txt", "24_mafswap_drive_z1.txt",
                "25_sessionA_cold_z1.txt", "26_sessionA_warm_z1.txt",
                "27_sessionA2_cold_z1.txt", "28_sessionA2_warm_z1.txt",
                "29_sessionB_z1.txt", "30_step2b_z1.txt",
                "31_step4_drive_z1.txt", "32_step3_item1_z1.txt",
                "33_step3_gauge_cold_z1.txt", "34_step3_gauge_2500_z1.txt",
                "35_item5_drive_z1.txt", "36_item5_drive2_z1.txt",
                "37_item5_drive3_z1.txt", "38_item5_gauge_z1.txt",
                "39_drive_home_z1.txt", "40_refit_drive_z1.txt",
                "41_item6d_cold_cut_z1.txt", "42_stockmap_drive_z1.txt",
                "43_stockmap_drive2_z1.txt", "44_decarb_before_z1.txt",
                "45_decarb_clean_z1.txt", "46_decarb_after_z1.txt",
                "47_relearn_drive_z1.txt", "48_cattests_z1.txt",
                "49_warm_drive_z1.txt", "50_queue_drive_z1.txt",
                "51_n80_drive_z1.txt", "52_n80_gentle_drive_z1.txt",
                "53_8h_loads_z1.txt", "54_8z_first_drive_z1.txt",
                "55_8ad_harness_drive_z1.txt",
                "56_8e_rear_probe_drive_z1.txt",
                "57_8f_football_drive_z1.txt", "58_8f_home_drive_z1.txt",
                "59_8f_home_drive_end_z1.txt",
                "60_8ae_drive_z1.txt", "61_8ae_drive2_z1.txt",
                "62_8ae_work_z1.txt", "63_belt_drive_z1.txt",
                "64_belt_home_z1.txt", "65_first1_z1.txt",
                "66_step2_z1.txt", "67_stagez4_z1.txt",
                "68_garage_idle_z1.txt", "69_stagez4_drive2_z1.txt",
                "70_stagez8idle_z1.txt", "71_stagez8_z1.txt",
                "72_advance8_z1.txt", "73_stagez10_z1.txt",
                "74_steep_z1.txt", "75_idle860_z1.txt",
                "76_fuel3_z1.txt", "77_fuel13_z1.txt",
                "78_fuel34_z1.txt", "79_fuel134_z1.txt",
                "80_fuel134b_z1.txt", "81_fuel134-adv8_z1.txt",
                "82_alt1_z1.txt", "83_alt2_z1.txt",
                "84_alt3_z1.txt", "85_image_z1.txt"}
    ACCEPTED_IDS = {0x1A0, 0x280, 0x288, 0x320, 0x420, 0x480}
    #: From 10/11/2026 the filter keeps 0x520 as well, for the odometer
    #: (the maintainer's request; docs/firmware/can-decoding.md, *The bus
    #: byte by byte*). Fixtures cut before it carry the six alone.
    KEPT_FROM_10_11 = {0x520}

    #: The last few milliseconds of 20, as the ignition goes off and the bus
    #: dies under the capture: 0x000, 0x058, 0x078 and a 29-bit 0x143B7BA, all
    #: DLC 4 and all `00 50 c0 90`, inside 8 ms of the final frame. Those are
    #: not frames anybody sent -- they are the adapter decoding a bus that is
    #: collapsing -- so they are excluded by name, and the test below pins
    #: exactly that shape. Widening REGULAR_IDS to admit them would teach this
    #: test to accept a corrupted identifier anywhere.
    SWITCH_OFF_LOG = "20_postfix_final_z1.txt"
    SWITCH_OFF_IDS = {0x000, 0x058, 0x078, 0x143B7BA}

    def test_regular_id_set(self):
        """Exactly 14 IDs are broadcast periodically -- see docs/firmware/can-decoding.md.

        Exceptions: 0x520 is slow enough that it misses short logs, the
        one-shot IDs are not periodic frames at all, the filtered logs carry
        only what the filter let through (the six, and 0x520 from 10/11), and the switch-off burst in 20 is
        excluded for the reason given beside SWITCH_OFF_IDS.
        """
        for name in self.facts:
            seen = self.ids(name, without_switch_off=True)
            if name in self.FILTERED:
                self.assertIn(seen, (self.ACCEPTED_IDS,
                                     self.ACCEPTED_IDS | self.KEPT_FROM_10_11), name)
                continue
            unexpected = seen - self.REGULAR_IDS - self.ONE_SHOT_IDS
            self.assertEqual(unexpected, set(), f"{name}: unknown IDs")
            self.assertTrue(seen >= self.REGULAR_IDS - {0x520},
                            f"{name}: missing IDs {self.REGULAR_IDS - seen}")

    def test_the_switch_off_burst_is_the_bus_dying(self):
        """The excluded identifiers are one burst at the very end of 20.

        Pinned so that the exclusion above cannot quietly swallow a real frame:
        if any of these identifiers ever turns up anywhere else, or away from
        the end of the log, or with another payload, this fails.
        """
        odd = [(n, f) for i in self.SWITCH_OFF_IDS for n, f in self.rare(i)]
        self.assertEqual({n for n, _ in odd}, {self.SWITCH_OFF_LOG})
        last = self.facts[self.SWITCH_OFF_LOG]["last_ts"]
        self.assertEqual({f.can_id for _, f in odd}, self.SWITCH_OFF_IDS)
        for _, f in odd:
            self.assertLessEqual(last - f.ts_ms, 10)
            self.assertEqual(f.data, bytes.fromhex("0050c090"))

    def test_0x200_is_a_one_off_too(self):
        """0x200 is VCDS opening a session, and appears only where one was.

        Five frames in the corpus, all DLC 3 and all `01 c0 80`: three in 18,
        inside the 42.4-129.3 s window where VCDS had dropped the ECU and was
        being reconnected by hand, and two in 20, 56 ms apart, when VCDS was
        disconnected and reconnected on purpose to test exactly this. Every
        other log with VCDS attached -- 11 to 17, 21 to 23 -- has none, so it
        is the reconnection and not the attachment. docs/firmware/can-decoding.md has
        the test and the reasoning.
        """
        hits = self.rare(0x200)
        by_log = {}
        for n, f in hits:
            by_log.setdefault(n, []).append(f)
        self.assertEqual({n: len(v) for n, v in by_log.items()},
                         {"18_coldstart_z1.txt": 3, "20_postfix_final_z1.txt": 2})
        for _, frame in hits:
            self.assertEqual(frame.data, bytes.fromhex("01c080"))
        for f in by_log["18_coldstart_z1.txt"]:
            self.assertTrue(42400 <= f.ts_ms <= 129300, f.ts_ms)
        a, b = by_log["20_postfix_final_z1.txt"]
        self.assertEqual(b.ts_ms - a.ts_ms, 56)

    def test_0x5D0_byte0_moves_only_beside_0x200(self):
        """0x5D0 b0 is zero everywhere in the corpus except twice, and both

        exceptions sit within 90 ms of a 0x200 frame. That pairing is the only
        claim docs/firmware/can-decoding.md makes about either identifier, and it is
        worth pinning because it rests on a byte being constant across every
        recording -- which is exactly the kind of statement a new fixture can
        quietly falsify.
        """
        odd = [(n, t, b0) for n, facts in self.facts.items()
               for t, b0 in facts["b0_5d0"]]
        self.assertEqual(len(odd), 2)
        self.assertEqual({n for n, _, _ in odd}, {"18_coldstart_z1.txt"})
        self.assertEqual({b0 for _, _, b0 in odd}, {0x02})

        cold = self.frames("18_coldstart_z1.txt")
        marks = [f.ts_ms for f in cold if f.can_id == 0x200]
        for _, ts, _ in odd:
            self.assertTrue(
                any(0 < ts - m <= 90 for m in marks),
                f"0x5D0 b0=02 at {ts} ms has no 0x200 before it")

    def test_0x767_is_a_one_off(self):
        """0x767 appears exactly once, in 06, on the first timestamp, DLC 2.

        It is not a periodic bus frame but a one-shot diagnostic response
        captured as the USBtin connected. Firmware should ignore it, but the
        0x7xx range can no longer be called completely quiet because of it.
        """
        hits = self.rare(0x767)
        self.assertEqual(len(hits), 1)
        name, frame = hits[0]
        self.assertEqual(name, "06_trip_reset.txt")
        self.assertEqual(frame.ts_ms, 2000)
        self.assertEqual(frame.data, bytes.fromhex("3cfe"))

    def test_target_ids_are_free(self):
        """0x600-0x607 must not be on the bus -- the converter wants them.

        0x603 joined the range with the diagnostic frame, 0x604 with the
        health frame, 0x605 with the cylinder frame and 0x606/0x607 with the drive
        frames, and each has to be checked for the same reason as the
        first three: transmitting on an identifier the car already uses does
        not fail, it corrupts. Only the whole-bus logs can say so; the
        filtered ones pass trivially.
        """
        for name in self.facts:
            collisions = {i for i in self.ids(name) if 0x600 <= i <= 0x607}
            self.assertEqual(collisions, set(), f"{name}: IDs already taken")

    def test_dlc_is_stable_per_id(self):
        """Each ID keeps one length throughout; 0x050 has 4, 0x5D0 has 6.

        The filtered logs carry neither 0x050 nor 0x5D0, so only 0x480 is
        pinned there; the switch-off burst in 20 is excluded as above.
        """
        for name, facts in self.facts.items():
            per_id = {int(k, 16): set(v[1]) for k, v in facts["ids"].items()}
            if name == self.SWITCH_OFF_LOG:
                for can_id in self.SWITCH_OFF_IDS:
                    per_id.pop(can_id)
            for can_id, dlcs in per_id.items():
                self.assertEqual(len(dlcs), 1, f"{name}: 0x{can_id:03X} has DLC {dlcs}")
            self.assertEqual(per_id[0x480], {8})
            if name in self.FILTERED:
                continue
            self.assertEqual(per_id[0x050], {4})
            self.assertEqual(per_id[0x5D0], {6})

    # -- format A vs B ------------------------------------------------------

    def test_slcan_fixtures_have_no_timestamps(self):
        for name in ("01_ign_only.txt", "02_idle_60s.txt", "03_drive.txt",
                     "05_rev3000.txt", "idle.txt"):
            self.assertEqual(self.facts[name]["stamped"], 0, name)

    def test_viewer_fixtures_have_monotonic_timestamps(self):
        for name in ("06_trip_reset.txt", "07_accel.txt"):
            facts = self.facts[name]
            self.assertEqual(facts["stamped"], facts["frames"], name)
            self.assertTrue(facts["ts_sorted"], f"{name}: timestamps are not monotonic")

    def test_frame_counts(self):
        counts = {name: facts["frames"] for name, facts in self.facts.items()}
        self.assertEqual(counts["01_ign_only.txt"], 3402)
        self.assertEqual(counts["02_idle_60s.txt"], 89882)
        self.assertEqual(counts["03_drive.txt"], 18018)
        self.assertEqual(counts["05_rev3000.txt"], 1522)
        self.assertEqual(counts["06_trip_reset.txt"], 99101)
        self.assertEqual(counts["07_accel.txt"], 11188)
        self.assertEqual(counts["idle.txt"], 1136)

    # -- decoded signals ----------------------------------------------------

    def rpm(self, name):
        return [u16le(f.data, 2) * 0.25 for f in self.frames(name) if f.can_id == 0x280]

    def counter(self, name):
        return [u16le(f.data, 2) & 0x7FFF for f in self.frames(name) if f.can_id == 0x480]

    def test_ign_only_engine_is_off(self):
        """01_ign_only: the engine is not running, so rpm and counter are hard zeros."""
        self.assertTrue(all(r == 0 for r in self.rpm("01_ign_only.txt")))
        self.assertEqual(set(self.counter("01_ign_only.txt")), {0})

    def test_idle_rpm(self):
        """02 is a warm idle at 797 rpm, exactly as the specification says."""
        self.assertAlmostEqual(statistics.median(self.rpm("02_idle_60s.txt")), 797, delta=1)

    def test_rev3000_rpm(self):
        """05 is 2940 rpm in neutral -- the second calibration point for drag torque."""
        self.assertAlmostEqual(statistics.median(self.rpm("05_rev3000.txt")), 2940, delta=2)

    def test_clt_warmup_curve(self):
        """Coolant temperature rises across the session: idle 68 -> 05 90 -> 03 99 -> 01 100.5."""
        def clt(name):
            vals = [f.data[1] * 0.75 - 48 for f in self.frames(name) if f.can_id == 0x288]
            return statistics.median(vals)
        self.assertAlmostEqual(clt("idle.txt"), 68.25, places=2)
        self.assertAlmostEqual(clt("05_rev3000.txt"), 90.00, places=2)
        self.assertAlmostEqual(clt("03_drive.txt"), 99.00, places=2)
        self.assertAlmostEqual(clt("01_ign_only.txt"), 100.50, places=2)

    def test_counter_bit15_is_a_sticky_wrap_flag(self):
        """Bit 15 is NOT constantly 1, contrary to what docs/sensors.md claims.

        Measured across every log: bit 15 stays zero from ignition on until the
        15-bit counter first wraps, and is then permanently one.
        - 01_ign_only: engine off, counter zero -> bit 15 is zero.
        - 06_trip_reset: starts at zero, flips when 32767 -> 15 wraps.
        - all other logs: engine has run a while, already wrapped -> one.

        It makes no difference to the arithmetic, the 0x7FFF mask drops it.
        It is usable as a "this ignition cycle is still young" flag.

        02_idle_60s is excluded because it is doubled (see below) and the
        second copy appears to reset the flag back to zero.

        Sticky within one engine run: when the engine stops with the ignition
        still on, the whole word drops to zero (docs/firmware/can-decoding.md
        trap 2) and the flag starts again. 26_sessionA_warm_z1 is the one log
        that holds that, its last 35 s, so each run is checked on its own.
        """
        for name, facts in self.facts.items():
            if name == "02_idle_60s.txt":
                continue
            self.assertTrue(facts["counter_bit15_sticky"], f"{name}: bit 15 is not sticky")

    def test_counter_masked_to_15_bits(self):
        for name, facts in self.facts.items():
            self.assertLess(facts["counter_masked_max"] or 0, 32768, name)

    def test_counter_only_moves_forward(self):
        """The delta is (new - old) mod 32768 and must never come out negative."""
        # A jump past half the range would mean we missed a wrap, or a reset
        # that is not the engine stopping. Each engine run -- 0x480's raw word
        # split where it drops to exactly zero, the reset of trap 2 -- is
        # checked on its own (fixturesummary.engine_runs).
        for name, facts in self.facts.items():
            big = facts["counter_big_deltas"]
            self.assertEqual(big, [], f"{name}: suspicious deltas {big[:5]}")

    def test_accel_counter_span(self):
        """07_accel is timestamped, so it is the only fixture from which an
        absolute flow rate follows without assuming a frame period.

        The specification (BOOTSTRAP section 3) quotes 13247 -> 22622 over
        15.9 s. The end matches, the start does not -- the first sample in the
        file is 12870. The difference of 377 ul is a handful of early frames.
        See docs/firmware/can-decoding.md, question 2 -- resolved, and confirmed exactly.
        """
        vals = self.counter("07_accel.txt")
        self.assertEqual(vals[0], 12870)
        self.assertEqual(vals[-1], 22622)

        stamped = [f.ts_ms for f in self.frames("07_accel.txt") if f.can_id == 0x480]
        span_s = (stamped[-1] - stamped[0]) / 1000.0
        self.assertAlmostEqual(span_s, 15.915, places=3)

        total = sum((b - a) % 32768 for a, b in zip(vals, vals[1:]))
        self.assertEqual(total, 9752)

    def test_speed_gate_is_a_bitmask_not_an_equality(self):
        """Byte 1 of frame 0x1A0 is a bit field, not a single value.

        The specification (BOOTSTRAP section 3) says "valid only when
        b1 == 0x40". That is too strict. States measured across the logs:

            0x40  base valid state
            0x48  also valid -- in 07_accel it is the majority (1301/1991)
                  and carries the full speed range including the 24.78 km/h peak
            0x50  also valid, 11-15 km/h
            0x43  post-ignition init ramp -> discard
            0x42  same thing, only 2 frames

        Testing for equality with 0x40 would throw away two thirds of the speed
        samples in 07_accel and distance would come out as 14 m instead of 27 m.
        That would directly corrupt FuelAvg and Range. The correct rule is
        (b1 & 0x40) && !(b1 & 0x03).
        """
        frames = [f for f in self.frames("07_accel.txt") if f.can_id == 0x1A0]
        gates = {f.data[1] for f in frames}
        self.assertEqual(gates, {0x40, 0x48, 0x50})

        def speeds(gate):
            return [u16le(f.data, 2) * 0.005 for f in frames if f.data[1] == gate]

        # 0x48 is not a fringe state and carries the same speeds as 0x40
        self.assertGreater(len(speeds(0x48)), len(speeds(0x40)))
        self.assertAlmostEqual(max(speeds(0x48)), 24.70, places=2)
        self.assertAlmostEqual(max(speeds(0x40)), 24.78, places=2)

    def test_init_ramp_only_after_ignition_on(self):
        """0x43 appears only after ignition on. 0x42 also happens while driving.

        The original claim covered both values and 17_drive_property_z1.txt
        disproved half of it: 0x42 turns up 134 times mid-drive, at 26 km/h,
        with nothing resembling an ignition event anywhere near it. What it
        marks there is the speed value freezing -- the raw word stops updating
        and repeats the last one -- which the low-bit gate rejects exactly as
        it rejects the ramp. So the decoder was always right and only this
        test's story about *when* the state can occur was too narrow.

        0x43 does still look specific to the ignition ramp: it appears in the
        two logs that start with the key being turned and in no other recording
        in the corpus. 18 and 19 were both started with the ignition already
        on, and read 0x40 from their first frame. 25_sessionA_cold_z1 was
        started before the ignition, and has the ramp.

        **Not only at ignition on: also when the engine stops.**
        26_sessionA_warm_z1 is the one log in which the engine stops with the
        ignition left on, and 0x43 is there for 1.5 s from the same frame as
        0x480's reset to zero (trap 2), and nowhere else in its 17 minutes. So
        0x43 marks the engine-run boundary, either way, not the key alone.
        33_step3_gauge_cold_z1 runs through two ignition cycles, the cold
        start and the key turned again for 34, and has it too, as does
        35_item5_drive_z1, which stops at a petrol station and starts again,
        and 37_item5_drive3_z1, whose engine stops with the key left on for
        VCDS to read 055, and 39_drive_home_z1, in its last second as the
        engine stops, and 50_queue_drive_z1, whose engine stops with the key
        left on for VCDS to read 032 and 055: 1.6 s of it from the frame the
        engine speed reads zero, and 51_n80_drive_z1, started before the
        ignition and keyed off and on twice at its stops, and
        54_8z_first_drive_z1, started before the ignition, whose first crank
        caught and died: 0x43 for 1.5 s between the stall and the second
        crank, and again at the restart after its 30 s key-off, and
        56_8e_rear_probe_drive_z1, started with the ignition already on: 0x43
        only for 1.6 s at 8ah's restart. Its 0x42 is the brake unit's ASR
        lamp (b1 bit 1) from 2.4 s after the air mass meter's plug came off
        until that restart -- lit, not frozen, and the gate rejects it all the
        same. 60_8ae_drive_z1, started before the ignition and keyed off for
        about a minute and a half at a petrol station, has it at the key-on
        after that silence, and 66_step2_z1, keyed off for 11 s after its warm
        stop: 0x43 for 1.6 s at the key-on of the restart. 67_stagez4_z1 has
        it with the engine never started: VCDS read the brake unit's (03)
        fault memory with the ignition on, b1 alternating 0xC0 / 0xC5 for
        7.6 s while it did, then 0x43 for 1.8 s and 0x42 as the unit
        restarted -- the ramp marks the brake unit's own start, whatever
        starts it. 82_alt1_z1 opens on it: the adapter's cable went in a
        moment after the capture was started (the laptop's note: the
        ignition already on), and its first 1.6 s read 0x43, then 0x42
        for 13 ms -- the unit had only just started, 112 s before the
        engine did.
        """
        boundary = ("01_ign_only.txt", "06_trip_reset.txt",
                    "25_sessionA_cold_z1.txt", "26_sessionA_warm_z1.txt",
                    "33_step3_gauge_cold_z1.txt", "35_item5_drive_z1.txt",
                    "37_item5_drive3_z1.txt", "39_drive_home_z1.txt",
                    "50_queue_drive_z1.txt", "51_n80_drive_z1.txt",
                    "54_8z_first_drive_z1.txt",
                    "56_8e_rear_probe_drive_z1.txt",
                    "60_8ae_drive_z1.txt", "66_step2_z1.txt",
                    "67_stagez4_z1.txt", "82_alt1_z1.txt")
        for name, facts in self.facts.items():
            gates = set(facts["b1_1a0"])
            if name in boundary:
                self.assertEqual(gates & {0x42, 0x43}, {0x42, 0x43}, name)
            else:
                self.assertNotIn(0x43, gates, f"{name}: unexpected ramp 0x43")

    def test_the_gate_rejects_every_state_that_freezes_the_value(self):
        """Every b1 state with a low bit set is one the gate must throw away.

        This is trap 1 from the other side: rather than listing the states seen
        so far, it asserts the property they share, so a new one arriving in a
        future recording is caught rather than silently accepted.

        0xC0 (bit 7 over the base state) is the one state the gate accepts
        that is not driving: 67_stagez4_z1 holds it, alternating with 0xC5,
        for the 7.6 s VCDS read the brake unit's (03) fault memory with the
        engine off. Accepting it is a decision, not a finding: its speed word
        reads a standstill, which the car was, and a diagnostic session at
        the brake unit is a standstill's (docs/firmware/can-decoding.md,
        trap 1). Pinned here: should 0xC0 ever carry a speed, it is caught.
        """
        for name, facts in self.facts.items():
            for b1 in facts["b1_1a0"]:
                valid = (b1 & 0x40) != 0 and (b1 & 0x03) == 0
                self.assertEqual(valid, b1 in (0x40, 0x48, 0x50, 0xC0),
                                 f"{name}: unhandled 0x1A0 state {b1:#04x}")
            if facts["c0_speed_max"] is not None:
                self.assertLessEqual(facts["c0_speed_max"], 0,
                                     f"{name}: 0xC0 with a speed")

    def test_valid_speed_is_in_range(self):
        for name, facts in self.facts.items():
            top = facts["valid_speed_max_raw"]
            self.assertIsNotNone(top, name)
            self.assertLess(top * 0.005, 200.0, name)

    def test_tank_reserve_bit(self):
        """The tank reads 0 l with the reserve lamp on -- byte 2 of 0x320 is exactly 0x80."""
        for name in ("01_ign_only.txt", "03_drive.txt", "05_rev3000.txt"):
            vals = {f.data[2] for f in self.frames(name) if f.can_id == 0x320}
            self.assertEqual(vals, {0x80}, name)

    def test_no_lambda_on_0x488(self):
        """0x488 is constant, there is no lambda on the bus.

        Still true after the repair and after the MAF swap: 20, recorded off
        the whole bus at a hot idle, carries the same payload in all 16,595 of
        its 0x488 frames. The filtered logs do not carry 0x488 at all, which
        is the filter and not the car, so they are skipped rather than read as
        a 0x488 that went away.
        """
        for name, facts in self.facts.items():
            if name in self.FILTERED:
                continue
            self.assertEqual(facts["p488"], ["ffffff8dffffffff"], name)


class TestDoubledFixture(unittest.TestCase):
    """02_idle_60s.txt contains the recording exactly twice.

    This is not a theory -- the two halves of the file match line for line.
    We keep it in the repo the way it came out of the USBtin and correct it at
    read time, so the original measurement is never rewritten. If the file were
    ever replaced with a cleaned version, this test would fail and say so.
    """

    def lines(self, name):
        return (FIXTURES / name).read_text(encoding="utf-8", errors="replace").splitlines()

    def test_02_is_doubled(self):
        lines = self.lines("02_idle_60s.txt")
        self.assertEqual(len(lines), 89882)
        half = len(lines) // 2
        self.assertEqual(lines[:half], lines[half:])

    def test_no_other_fixture_is_doubled(self):
        """undouble() over every fixture's lines, by fixturesummary.summarise()."""
        for name, facts in fixturesummary.load().facts.items():
            self.assertEqual(facts["doubled"], name == "02_idle_60s.txt", name)

    def test_undouble_is_idempotent(self):
        once = undouble(self.lines("02_idle_60s.txt"))
        self.assertEqual(len(once), 44941)
        self.assertEqual(undouble(once), once)

    def test_undouble_leaves_normal_input_alone(self):
        self.assertEqual(undouble(["a", "b", "c"]), ["a", "b", "c"])
        self.assertEqual(undouble([]), [])
        # Two identical lines in a row do not yet make a doubled file, but the
        # two cases cannot be told apart -- which is why undouble is only ever
        # applied to a whole log.
        self.assertEqual(undouble(["a", "a"]), ["a"])

    def test_parse_file_fix_doubled(self):
        raw = parse_file(FIXTURES / "02_idle_60s.txt")
        fixed = parse_file(FIXTURES / "02_idle_60s.txt", fix_doubled=True)
        self.assertEqual(len(fixed) * 2, len(raw))


class TestFuelRates(unittest.TestCase):
    """Absolute flow rates. Logs without timestamps rest on the 0x480 period."""

    def counter_total(self, name, *, fix_doubled=False):
        frames = parse_file(FIXTURES / name, fix_doubled=fix_doubled)
        vals = [u16le(f.data, 2) & 0x7FFF for f in frames if f.can_id == 0x480]
        total = sum((b - a) % 32768 for a, b in zip(vals, vals[1:]))
        return total, len(vals), frames

    def test_idle_flow_matches_specification(self):
        """Warm idle at 797 rpm -> 310 ul/s = 1.12 l/h.

        It lands on the decimal, but only for the de-duplicated file. Without
        the fix the rate doubles and the whole fuel calculation is off by 100 %.
        """
        total, n, _ = self.counter_total("02_idle_60s.txt", fix_doubled=True)
        self.assertEqual(n, 1216)
        self.assertEqual(total, 18652)
        span_s = (n - 1) * PERIOD_0X480_S
        self.assertAlmostEqual(span_s, 60.1, places=1)
        self.assertAlmostEqual(total / span_s, 310, delta=2)

    def test_rev3000_flow(self):
        """2940 rpm in neutral. The specification says 958 ul/s, the data gives 1005.

        The 5 % gap is not in the data but in the assumed 0x480 period -- at
        51.9 ms it would come out at exactly 958. The log has no timestamps, so
        only a measurement on the live bus can settle it. See docs/firmware/can-decoding.md.
        """
        total, n, _ = self.counter_total("05_rev3000.txt")
        self.assertEqual(total, 1940)
        rate = total / ((n - 1) * PERIOD_0X480_S)
        self.assertAlmostEqual(rate, 1005, delta=5)

    def test_ign_only_burns_nothing(self):
        total, _, _ = self.counter_total("01_ign_only.txt")
        self.assertEqual(total, 0)

    def test_timestamped_logs_need_no_period_assumption(self):
        """06 and 07 are stamped, so they are the only logs with a hard rate."""
        for name, expect_ul, expect_s in (("06_trip_reset.txt", 51992, 134.979),
                                          ("07_accel.txt", 9752, 15.915)):
            total, _, frames = self.counter_total(name)
            ts = [f.ts_ms for f in frames if f.can_id == 0x480]
            self.assertEqual(total, expect_ul, name)
            self.assertAlmostEqual((ts[-1] - ts[0]) / 1000, expect_s, places=3)


class TestTimestampWrap(unittest.TestCase):
    """The USBtin's Z1 counter restarts; the host's timestamps do not.

    The wrap value was measured off a real capture -- the
    counter reaches 60000 and the next frame reads 0. See TIMESTAMP_WRAP_MS.
    """

    def test_monotonic_input_is_untouched(self):
        values = [10, 20, 30, 59999, 60000]
        self.assertEqual(canlog.unwrap_timestamps(values), values)

    def test_host_timestamps_past_60000_do_not_trigger_a_wrap(self):
        """07_accel runs 48399 -> 64314 without wrapping. Format B counts on.

        This is the case that made unwrapping worth a function rather than a
        modulo: a blind `% 60001` would fold this recording in half.
        """
        values = [48399, 59000, 60000, 61000, 64314]
        self.assertEqual(canlog.unwrap_timestamps(values), values)

    def test_a_wrap_is_carried_forward(self):
        wrapped = [59996, 60000, 0, 1, 2]
        self.assertEqual(canlog.unwrap_timestamps(wrapped),
                         [59996, 60000, 60001, 60002, 60003])

    def test_two_wraps_accumulate(self):
        values = [60000, 0, 60000, 0]
        got = canlog.unwrap_timestamps(values)
        self.assertEqual(got, [60000, 60001, 120001, 120002])

    def test_gap_across_the_wrap_is_one_millisecond(self):
        """60000 -> 0 is one tick, not a 60-second jump backwards."""
        run = canlog.unwrap_timestamps([60000, 0])
        self.assertEqual(run[1] - run[0], 1)

    def test_real_capture_spans_the_right_wall_clock(self):
        """07_accel's own numbers, as an end-to-end check of the helper."""
        frames = canlog.parse_file(str(FIXTURES / "07_accel.txt"))
        stamped = [f.ts_ms for f in frames if f.ts_ms is not None]
        run = canlog.unwrap_timestamps(stamped)
        self.assertAlmostEqual((run[-1] - run[0]) / 1000, 15.915, places=3)


class TestCli(unittest.TestCase):
    def test_summary_runs(self):
        self.assertEqual(canlog.main([str(FIXTURES / "idle.txt")]), 0)

    def test_filtered_dump_runs(self):
        self.assertEqual(canlog.main(["--dump", "--id", "0x480", str(FIXTURES / "idle.txt")]), 0)

    def test_gaps_runs_on_a_timestamped_log(self):
        self.assertEqual(
            canlog.main(["--gaps", "--id", "0x480", str(FIXTURES / "07_accel.txt")]), 0)

    def test_gaps_on_an_unstamped_log_says_so_rather_than_inventing_times(self):
        self.assertEqual(canlog.main(["--gaps", str(FIXTURES / "idle.txt")]), 0)


if __name__ == "__main__":
    unittest.main(verbosity=2)


class TestStates(unittest.TestCase):
    """canlog.states(): the switches the owner no longer reports.

    Pinned against what he did report: the A/C on 17:06-17:09 and
    17:22-17:27 on 10/11 (47 starts 16:15:18.84 local, so 17:06:13 is
    3054 s), the car parked at work before it and on the parking brake
    from the warm stop (17:30:14) to the end; 12 is the A/C hold of
    August, 11 the same hold without it.
    """

    @classmethod
    def setUpClass(cls):
        cls.s47 = canlog.states(parse_file(FIXTURES / "47_relearn_drive_z1.txt"))

    def spans(self, states, name):
        return [(round(a), round(b)) for n, a, b in states if n == name]

    def test_the_ac_is_read_where_the_owner_had_it_on(self):
        self.assertEqual(self.spans(self.s47, "A/C on"), [(3054, 3260), (4044, 4308)])

    def test_the_parking_brake_is_on_parked_and_off_driving(self):
        self.assertEqual(self.spans(self.s47, "parking brake"), [(0, 485), (4496, 5072)])

    def test_the_august_holds_differ_by_the_ac_alone(self):
        on = canlog.states(parse_file(FIXTURES / "12_idle_ac_z1.txt"))
        off = canlog.states(parse_file(FIXTURES / "11_idle_noac_z1.txt"))
        self.assertEqual([n for n, _, _ in on if n == "A/C on"], ["A/C on"])
        self.assertEqual([n for n, _, _ in off if n == "A/C on"], [])

    def test_the_engine_lamp_lights_with_each_injector_cut(self):
        """0x480 b1 bit 3: on with the ignition, off a few seconds after the
        start, and on again within seconds of 44's cut on injector 4
        (09:30:41, about 3,513 s) until the end of the capture."""
        s44 = canlog.states(parse_file(FIXTURES / "44_decarb_before_z1.txt"))
        mil = self.spans(s44, "engine lamp (MIL)")
        self.assertEqual(mil[0][0], 0)
        self.assertLess(mil[0][1], 140)
        self.assertEqual(len(mil), 2)
        self.assertTrue(3505 <= mil[1][0] <= 3520, mil)

    def test_the_lights_come_on_after_the_start(self):
        """0x420 b5, the dash dimmer: 0 parked, on from 16:22:08 (410 s)."""
        lights = self.spans(self.s47, "lights (dash dimmer)")
        self.assertEqual(lights[0][0], 410)

    def test_the_odometer_is_kombi_3s(self):
        """0x520 b5-b7: 153,029 km in August, 153,569 km on 24/9."""
        self.assertEqual(canlog.odometer_km(parse_file(FIXTURES / "09_idle_60s_z1.txt")),
                         (153032, 153032))
        self.assertEqual(canlog.odometer_km(parse_file(FIXTURES / "20_postfix_final_z1.txt")),
                         (153569, 153569))
        self.assertIsNone(canlog.odometer_km(parse_file(FIXTURES / "47_relearn_drive_z1.txt")))

    def test_a_log_without_timestamps_gives_nothing(self):
        self.assertEqual(canlog.states([Frame(None, 0x288, bytes(8))]), [])
