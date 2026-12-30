"""Synthetic coverage. No pack, home, ticket or location required."""
from collections import Counter, defaultdict
from types import SimpleNamespace
from unittest import TestCase

from .county_home import lookup, rank
from .county_anchor import AnchorAudit, ENROLLED, MICRO, TOTAL, partition


class AnchorTests(TestCase):
    def test_debits_and_held_frontages(self):
        # Two occupied equivalents are already claimed in the complement.
        self.assertEqual(partition(6, 4, {10: MICRO, 20: 2*MICRO}, 2*MICRO),
                         {0: 1, 10: 1, 20: 2})
        self.assertEqual(partition(3, 1, {9: MICRO, 7: MICRO}, 0), {0: 1})
        self.assertRaises(ValueError, partition, 1, 1, {10: MICRO}, 1)
        self.assertRaises(ValueError, partition, 1, 1, {10: 2*MICRO}, 0)

    def test_reservations_and_exclusions(self):
        a = AnchorAudit.__new__(AnchorAudit)
        a.groups = defaultdict(dict)
        a.support = defaultdict(Counter)
        a.chords = {(7, 1): 12}
        self.assertRaises(ValueError, a.front, "first", (7, 1), MICRO, 0)
        a.front("first", (7, 1), 80*MICRO, None)
        a.front("last", (7, 1), 50000*MICRO, None)
        a.capacity(1, "first", SimpleNamespace(units=80, token=9, mm=1), 80, 0)
        a.capacity(3, "last", SimpleNamespace(units=50000, token=9, mm=1), 50000, 0)
        rows = {(3, 9, 1, 0, 0): 50000, (1, 9, 1, 0, 0): 80,
                (2, 9, 3, 0, 0): TOTAL-ENROLLED-50080}
        result = a.resolve(rows)
        ends = [80, TOTAL - ENROLLED - 50000, TOTAL - ENROLLED]
        by_row = defaultdict(list)
        for k in range(ENROLLED + 64, TOTAL - 49152):
            group, offset = lookup(ends, rank(k))
            if group != 2:
                by_row[group].append((offset, k))
        self.assertEqual([r.households for r in result],
                         [tuple(k for _, k in sorted(by_row[j])) for j in (1, 3)])
        self.assertEqual(result, a.resolve(dict(reversed(list(rows.items())))))
        rows[1, 9, 1, 0, 0] -= 1
        self.assertRaises(ValueError, a.resolve, rows)
