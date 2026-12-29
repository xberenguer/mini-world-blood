"""Offline registration checks without private source files."""
import unittest
from itertools import pairwise

from pack_la_regional_traffic import HEADER, LINK, PATH, RUNS, check_side, directed, pin, tile_parts


class RegionalTraffic(unittest.TestCase):
    def test_registered_edition(self):
        self.assertEqual(len({row for row, *_ in RUNS}), 15)
        links = [record for _, _, *pair in RUNS for record in pair]
        self.assertEqual(len({abs(key) for key, _, _ in links}), 30)
        self.assertNotIn(101, {n for _, n, *_ in RUNS})
        self.assertEqual(sum(stop-start for _, start, stop in links), 4954)
        self.assertEqual(HEADER.size+PATH.size*30+LINK.size*4954, 40656)

    def test_directed_crossing_and_reverse(self):
        points = [(323800, 3712400), (324200, 3712400), (324200, 3712200)]
        keys = [part for p, q in pairwise(points) for part in tile_parts(*p, *q)]
        index = {key: i for i, key in enumerate(keys)}
        east = directed(points, False, index)
        west = directed(points, True, index)
        self.assertEqual([key for _, _, key in east], [0, 1 | 1 << 20, 2 | 1 << 20 | 1 << 30])
        self.assertEqual(west, [(b, a, key ^ (1 << 30)) for a, b, key in reversed(east)])
        self.assertEqual(pin(east, [200, 400, 600], 200), (324000, 3712400))
        self.assertEqual(pin(west, [200, 400, 600], 75), (324200, 3712275))
        with self.assertRaises(KeyError):
            directed(points, False, {})

    def test_opposing_pair_on_bends_and_wrong_sides(self):
        east = [((0, 0), (500, 0), 1)]
        west = [((500, 20), (250, 10), 2), ((250, 10), (0, 20), 3)]
        self.assertEqual(check_side(east, west), 16)
        self.assertEqual(check_side(west, east), 17)
        for y in (-10, 0, 3, 125, 300):
            with self.subTest(y=y), self.assertRaises(ValueError):
                check_side(east, [((500, y), (0, y), 2)])
        with self.assertRaises(ValueError):
            check_side(east, [((500, 20), (250, 3), 2), ((250, 3), (0, 20), 3)])


if __name__ == '__main__':
    unittest.main()
