"""Numerical checks for regional roads. No survey files or network needed."""
from pathlib import Path
from tempfile import TemporaryDirectory
import unittest

from pack_la_regional_roads import (BUCKET, CALTRANS, COLUMNS, COUNTIES, HEADER, NCLASS,
                                    ROWS, SIZE, TIGER, U32, X0, Y0, pack, pinned,
                                    select, simplified, tile_parts)


def fragments(a, b):
    for tile, data in tile_parts(*a, *b):
        e = X0 + tile % COLUMNS*SIZE
        n = Y0 + tile // COLUMNS*SIZE
        x, y, u, v = (2*((data >> (11*k)) & 2047) for k in range(4))
        yield (x+e, y+n), (u+e, v+n), data >> 44


class RegionalRoads(unittest.TestCase):
    def test_outer_bounds_and_four_tile_corner(self):
        a = (319980, 3713000)
        b = (328000, 3713000)
        self.assertEqual(list(fragments(a, b)), [
            ((320000, 3713000), (324000, 3713000), 0),
            ((324000, 3713000), (328000, 3713000), 0)])
        self.assertEqual(list(fragments(a, b)), list(reversed(list(fragments(b, a)))))
        diagonal = list(fragments((323998, 3715998), (324002, 3716002)))
        self.assertEqual(len(diagonal), 2)
        self.assertEqual(diagonal[0][1], diagonal[1][0])
        self.assertEqual(list(fragments((448000, 3712000), (448000, 3808000))), [])
        self.assertEqual(list(fragments((320000, 3808000), (448000, 3808000))), [])
        self.assertEqual(list(fragments((447990, 3807990), (448010, 3808010))),
                         [((447990, 3807990), (448000, 3808000), 0)])

    def test_actual_civic_boundaries_not_grid_boundaries(self):
        for north, left, right in ((3769500, 2, 3), (3767600, 4, 5), (3768500, 0, 1)):
            cut = (383288, north)
            a, b = (383100, north), (383700, north)
            self.assertEqual(list(fragments(a, b)), [(a, cut, left), (cut, b, right)])

    def test_deduplicate_aliases_and_keep_stronger_tier(self):
        a, b = (320100, 3712500), (320104, 3712502)
        tile, record = next(tile_parts(*a, *b))
        self.assertEqual((tile, record), next(tile_parts(*b, *a)))
        layers = [{tile: {record}} for _ in range(NCLASS)]
        raw = pack(layers)
        start = HEADER.size + U32.size*(COLUMNS*ROWS*NCLASS+1)
        self.assertEqual(len(raw), start+6)
        self.assertEqual(HEADER.unpack_from(raw)[13:15], (1, start))
        self.assertEqual(int.from_bytes(raw[start:], 'little'), record)
        self.assertEqual(U32.unpack_from(raw, HEADER.size), (0,))
        self.assertEqual(U32.unpack_from(raw, HEADER.size+4), (1,))
        self.assertEqual(U32.unpack_from(raw, start-4), (1,))

    def test_parallel_class_matching_and_crossings(self):
        # A 100 m east-west test reference measured in decimetres.
        cell = (500//BUCKET, 0)
        road = (0, 0, 1000, 0, 1000000)
        cells = {cell: [(*road, 4), (*road, 2), (*road, 1)]}
        self.assertEqual(select(cells, 0, 12, 100, 12), 1)
        self.assertEqual(select(cells, 100, 12, 0, 12), 1)
        self.assertEqual(select(cells, 0, 13, 100, 13), 5)
        self.assertEqual(select(cells, 50, -10, 50, 10), 5)
        self.assertEqual(select(cells, 0, 25, 100, -25), 5)
        self.assertEqual(select(cells, 112, 0, 120, 0), 5)
        self.assertEqual(TIGER['S1100'], 0)
        self.assertTrue({'S1500', 'S1710', 'S1730', 'S1740'}.isdisjoint(TIGER))

    def test_simplification_preserves_turns_and_loops(self):
        points = [(0, 0), (1, 0), (2, 0), (3, 1), (4, 0)]
        self.assertEqual(simplified(points, 1), [(0, 0), (4, 0)])
        loop = [(0, 0), (30, 0), (30, 10), (0, 10), (0, 0)]
        self.assertEqual(simplified(loop, 1), loop)
        self.assertEqual(simplified([(0, 0), (0, 0)], 1), [(0, 0), (0, 0)])
        self.assertEqual(list(tile_parts(350000, 3751000, 350000, 3751000)), [])

    def test_source_ranges_and_corruption(self):
        self.assertEqual(len(COUNTIES), 5)
        self.assertEqual(len(CALTRANS), 11)
        for earlier, later in zip(CALTRANS, CALTRANS[1:]):
            self.assertLess(earlier[1], later[0])
        with TemporaryDirectory() as work:
            path = Path(work)/'damaged.zip'
            path.write_bytes(b'truncated')
            self.assertRaises(ValueError, pinned, path, COUNTIES['06037'], 20 << 20)


if __name__ == '__main__':
    unittest.main()
