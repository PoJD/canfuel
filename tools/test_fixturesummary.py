#!/usr/bin/env python3
"""Tests for fixturesummary.py -- and the check that its stored summary is
the corpus's.

The corpus-wide tests (test_canlog, test_coastscan, test_bench_test) read
test/fixtures/summary.json instead of parsing every fixture. That is only
as good as the summary, so this file holds it to the corpus:

* every fixture on disk has an entry, by size and SHA-256, and no entry
  names a file that is not there;
* the entries were written by the code as it stands (the fingerprint);
* with CANFUEL_FULL_CORPUS=1, as CI runs it, every fixture is read again
  and each entry must equal what the file gives now.

A new capture fails the first until `python tools/fixturesummary.py
--write` has stored it; the other corpus tests read it afresh meanwhile,
so they still say whether it holds what they assert.
"""

from __future__ import annotations

import fixturecache  # noqa: F401 -- before any canlog import; see its docstring
import fixturesummary as fs
import unittest

from canlog import Frame

HINT = "run: python tools/fixturesummary.py --write, and commit summary.json"


def f480(word):
    return Frame(None, 0x480, bytes([0, 0, word & 0xFF, word >> 8, 0, 0, 0, 0]))


class TheStoredSummary(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.corpus = fs.load()

    def test_it_names_exactly_the_fixtures_on_disk(self):
        self.assertEqual(sorted(self.corpus.stored["fixtures"]),
                         fs.fixture_names(), HINT)

    def test_it_was_written_by_the_code_as_it_stands(self):
        self.assertEqual(self.corpus.stored["fingerprint"], fs.fingerprint(),
                         HINT)

    def test_no_fixture_had_to_be_read_afresh(self):
        if self.corpus.full:
            self.skipTest("every fixture read: compared entry by entry below")
        self.assertEqual(sorted(self.corpus.recomputed), [], HINT)

    def test_every_entry_is_what_its_file_gives_now(self):
        if not self.corpus.full:
            self.skipTest(f"only with {fs.FULL_ENV}=1 (CI)")
        for name, fresh in self.corpus.recomputed.items():
            self.assertEqual(self.corpus.stored["fixtures"].get(name), fresh,
                             f"{name}: {HINT}")


class Summarise(unittest.TestCase):
    def test_a_small_fixture_reads_as_stored(self):
        """The same function on a file, here and in the stored summary --
        when the fingerprint matches, which the test above insists on."""
        stored = fs.read_stored()
        if stored.get("fingerprint") != fs.fingerprint():
            self.skipTest("summary stale; reported above")
        self.assertEqual(fs.summarise("06_trip_reset.txt"),
                         stored["fixtures"]["06_trip_reset.txt"]["facts"])

    def test_the_one_shot_identifier_is_kept_whole(self):
        facts = fs.summarise("06_trip_reset.txt")
        self.assertEqual(facts["rare"], [[2000, 0x767, "3cfe"]])

    def test_engine_runs_split_only_where_the_word_drops_to_zero(self):
        runs = fs.engine_runs([f480(w) for w in (0, 5, 9, 0, 0, 3, 2)])
        self.assertEqual(runs, [[0, 5, 9], [0, 0, 3, 2]])

    def test_other_identifiers_do_not_enter_a_run(self):
        frames = [f480(4), Frame(None, 0x280, bytes(8)), f480(6)]
        self.assertEqual(fs.engine_runs(frames), [[4, 6]])


if __name__ == "__main__":
    unittest.main()
