"""Synthetic collapsed courtyards and malformed sparse directories."""
from dataclasses import replace
import struct
import unittest

import shapely as sh

from tools.terrain import check_la_basin as wire
from tools.terrain import check_la_basin_color as reader
from tools.terrain import check_la_repairs as review
from tools.terrain import la_basin_repairs as repairs


def fixture():
    # Two non-consecutive tiles. Both buildings have multiple observations.
    body = wire.BUILDING.pack(8, 4, 55, 2, 2, 0x6321) + bytes([0, 0, 0, 16, 16, 16, 16, 0])
    first = 64+2*repairs.ENTRY.size
    raw = bytearray()
    for i, tile in enumerate((0, 256*512+240)):
        raw.extend(repairs.ENTRY.pack(tile, first+i*len(body), 1, 55, 2, 2, 18, 18))
    raw.extend(body*2)
    sample = replace(wire.REPAIRS, size=64+len(raw), buildings=2, populated=2,
                     observed=2, flat=0)
    return wire.HEADER.pack(*sample.header())+raw, sample


class SparseDirectory(unittest.TestCase):
    def test_inside_and_outside_the_old_core(self):
        raw, edition = fixture()
        result = wire.audit(raw, edition)
        self.assertEqual((result["buildings"], result["observed"]), (2, 2))
        shapes = list(reader.records(raw, 68, 320000, 3712000))
        self.assertEqual(len(shapes), 1)
        self.assertEqual(shapes[0][0].bounds, (640002, 7424002, 640018, 7424018))
        self.assertEqual(shapes[0][1:], (55, False, 0x6321))

    def test_sparse_corruption(self):
        raw, edition = fixture()
        # duplicated tile, out-of-grid tile, bad offset, zero count, bad peak,
        # empty color, spurious low-confidence bit and region substitution.
        for pos, kind, value in ((84, "I", 0), (84, "I", 512*384), (68, "I", 106),
                                 (72, "H", 0), (74, "H", 54), (112, "H", 0),
                                 (106, "H", 55 | 16384), (60, "I", 0)):
            altered = bytearray(raw)
            struct.pack_into("<"+kind, altered, pos, value)
            with self.assertRaises(ValueError):
                wire.audit(altered, edition)
        with self.assertRaises(ValueError):
            wire.audit(raw, replace(edition, sparse=False))

    def test_bad_extent_or_truncated(self):
        raw, edition = fixture()
        for cut in (0, 64, 83, 86, 103, 117, len(raw)-1):
            with self.assertRaises(ValueError):
                wire.audit(raw[:cut], edition)

    def test_review_inventory(self):
        numbers = repairs.keys()
        self.assertEqual(len(numbers), 204)
        self.assertNotIn(repairs.TERMINAL, numbers)
        self.assertTrue(wire.REPAIRS.sparse)
        self.assertTrue(all(not e.sparse for e in (wire.CORE, wire.RING, wire.ORANGE)))


class Geometry(unittest.TestCase):
    def test_recover_narrow_gap_without_filling_court(self):
        x, y = 360000, 3750000
        ring = [(x, y), (x, y+20), (x+20, y+20), (x+20, y), (x, y)]
        void = [(x+.2, y+5), (x+6, y+5), (x+6, y+10), (x+.2, y+10), (x+.2, y+5)]
        record = dict(attributes=dict(OBJECTID=123, AREA=371/.3048**2, HEIGHT=5/.3048, DATE_="2017"),
                      geometry=dict(rings=[ring, void]))
        alternatives = list(repairs.choices(record))
        self.assertTrue(alternatives)
        for option in alternatives:
            self.assertEqual(len(option.shape.interiors), 1)
            self.assertFalse(option.shape.contains(sh.Point(x+1, y+6)))
            self.assertLessEqual(option.loss, .03)
        # The undamaged base survey never enters the patch a second time.
        record["geometry"]["rings"] = [ring]
        record["attributes"]["AREA"] = 400/.3048**2
        with self.assertRaises(ValueError):
            list(repairs.choices(record))

    def test_added_lost_displaced_courtyard(self):
        outer = sh.box(0, 0, 100, 100)
        original = outer.difference(sh.box(40, 25, 50, 35))
        self.assertEqual(repairs.difference(original, original), 0)
        for wrong in (outer, original.difference(sh.box(26, 26, 27, 27)),
                      outer.difference(sh.box(40, 25, 43, 35)),
                      outer.difference(sh.box(50, 25, 60, 35))):
            self.assertIsNone(repairs.difference(original, wrong))
            with self.assertRaises(ValueError):
                review.distances(original, wrong)

    def test_reject_boundary_change_even_if_area_is_small(self):
        source = sh.box(0, 0, 300, 300)
        altered = source.union(sh.box(150, 290, 151, 302))
        self.assertIsNone(repairs.difference(source, altered))
        with self.assertRaises(ValueError):
            review.distances(source, altered)


if __name__ == "__main__":
    unittest.main()
