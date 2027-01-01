"""Small route fixtures for the optional valley census replay."""

import csv
from pathlib import Path
from tempfile import TemporaryDirectory
from types import SimpleNamespace
import unittest

from .valley_blocks import BlockCoverage


def block(k=1, lo=0, hi=2, dirs=3, uses=0):
    return dict(block=k, way_id=9, seq=lo, end=hi, directions=dirs, uses=uses)


def edge(way, indices):
    return SimpleNamespace(way=way, path=lambda: ((x, 0) for x in indices))


def sample(*rows, path=(10, 20, 30, 40)):
    return BlockCoverage(rows or [block()], lambda _: [(i, x, 0) for i, x in enumerate(path)])


class ValleyBlocks(unittest.TestCase):
    def test_adjacent_blocks_on_one_way_do_not_share_coverage(self):
        audit = sample(block(), block(2, 2, 3))
        audit.observe([edge(9, [10, 20, 30])], 7, [(0, 2, 22)])
        self.assertEqual(audit.coverage(1), (1, 2, 7, 22))
        self.assertEqual(audit.coverage(2), (0, 0, "", ""))

    def test_missing_pieces_and_other_roads_do_not_claim_a_block(self):
        audit = sample(block(), block(2, 2, 3))
        audit.observe([edge(8, [0, 10]), edge(9, [10, 20, 30, 40])],
                      19, [(0, 2, 40), (3, 4, 41)])
        audit.observe([edge(7, [20, 30])], 20, [(0, 1, 42)])
        self.assertEqual(audit.coverage(1), (0, 1, 19, 40))
        self.assertEqual(audit.coverage(2), (1, 1, 19, 41))

    def test_opposite_halves_do_not_count_as_a_complete_direction(self):
        audit = sample()
        audit.observe([edge(9, [10, 20])], 1, [(0, 1, 1)])
        audit.observe([edge(9, [30, 20])], 2, [(0, 1, 2)])
        self.assertEqual(audit.coverage(1)[:2], (0, 2))
        audit.observe([edge(9, [30, 20, 10])], 3, [(0, 1, 3), (1, 2, 4)])
        self.assertEqual(audit.coverage(1)[:2], (2, 2))

    def test_a_forbidden_direction_and_a_repeated_chord_are_held(self):
        audit = sample(block(dirs=1))
        audit.observe([edge(9, [30, 20, 10])], 1, [(0, 2, 1)])
        self.assertEqual(audit.coverage(1)[:2], (0, 0))
        audit = sample(path=(10, 20, 10))
        audit.observe([edge(9, [10, 20])], 1, [(0, 1, 1)])
        self.assertIn(1, audit.ambiguous)
        self.assertEqual(audit.coverage(1)[:2], (0, 0))

    def test_collapsed_knots_do_not_shift_the_following_section(self):
        audit = sample(path=(10, 10, 20))
        audit.observe([edge(9, [10, 10, 20])], 2, [(0, 1, 8)])
        self.assertEqual(audit.coverage(1), (1, 1, 2, 8))

    def test_invalid_or_overlapping_rows_and_unrelated_prior_are_rejected(self):
        for rows in ((block(), block()), (block(), block(2, 1, 3)), (block(hi=10),)):
            with self.assertRaises(ValueError):
                sample(*rows)
        with self.assertRaises(ValueError):
            sample().export(None, {}, {7})

    def test_multiple_owners_are_counted_once_and_existing_ledgers_survive(self):
        audit = sample(block(uses=1), block(2, 2, 3, 1))
        audit.observe([edge(9, [10, 20, 30, 40])], 1, [(0, 3, 1)])
        with TemporaryDirectory() as tmp:
            report = Path(tmp) / "blocks.tsv"
            counts = audit.export(report, {}, {1})
            self.assertEqual(counts, dict(previous=1, added=1, added_all_directions=1, unmatched=0))
            with report.open() as f:
                rows = list(csv.DictReader(f, delimiter="\t"))
            self.assertEqual([r["matched"] for r in rows], ["2", "1"])
            with self.assertRaises(FileExistsError):
                audit.export(report, {}, set())
