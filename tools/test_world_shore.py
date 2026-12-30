"""Run without downloads. Set WORLD_SHORE_SOURCE for the pinned world lattice."""
import hashlib
import os
from pathlib import Path
import struct
import tempfile
import unittest

import numpy as np
from numpy.testing import assert_array_equal

import world_shore as s


def ring(points):
    xy = np.rint(np.array(points, np.float64)*s.UNIT).astype(np.int64)
    rows = []
    for a, b in zip(xy, np.roll(xy, -1, axis=0)):
        if a[1] < b[1]:
            rows.append((*a, *b, -1))
        elif b[1] < a[1]:
            rows.append((*b, *a, 1))
    return np.array(rows, dtype=np.int64)


class Fraction(unittest.TestCase):
    def test_partial_boundary_and_narrow_island(self):
        strip = ring([(.25, 0), (1.5, 0), (1.5, 2), (.25, 2)])
        isle = ring([(2, .25), (2.125, .25), (2.125, .75), (2, .75)])
        assert_array_equal(s.coverage(np.vstack((strip, isle)), 3, 2),
                           [[191, 128, 16], [191, 128, 0]])

    def test_diagonal_and_band_independence(self):
        tri = ring([(0, 0), (3, 3), (0, 3)])
        expect = [[128, 0, 0], [255, 128, 0], [255, 255, 128]]
        for size in (1, 2, 3, 19):
            assert_array_equal(s.coverage(tri, 3, 3, rows=size), expect)

    def test_enclosed_lake_and_island(self):
        outer = ring([(0, 0), (4, 0), (4, 4), (0, 4)])
        lake = ring([(1, 1), (1, 3), (3, 3), (3, 1)])
        island = ring([(1.5, 1.5), (2.5, 1.5), (2.5, 2.5), (1.5, 2.5)])
        out = np.full((4, 4), 255)
        out[1:3, 1:3] = 64
        assert_array_equal(s.coverage(np.vstack((outer, lake, island)), 4, 4, 1), out)

    def test_horizontal_wrap_is_split_at_source(self):
        a = ring([(0, 1), (.5, 1), (.5, 2), (0, 2)])
        b = ring([(3.5, 1), (4, 1), (4, 2), (3.5, 2)])
        assert_array_equal(s.coverage(np.vstack((a, b)), 4, 2), [[0]*4, [128, 0, 0, 128]])

    def test_refuses_broken_input(self):
        with self.assertRaises(ValueError):
            s.coverage(ring([(0, 0), (1, 0), (1, 1), (0, 1)])[:1], 1, 1)
        with self.assertRaises(ValueError):
            list(s._rings(b"bad"))
        header = bytearray(152)
        struct.pack_into(">i", header, 0, 9994)
        struct.pack_into(">i", header, 24, 76)
        struct.pack_into("<ii", header, 28, 1000, 5)
        with self.assertRaises(ValueError):
            list(s._rings(header))
        with tempfile.TemporaryDirectory() as folder:
            with self.assertRaises(FileNotFoundError):
                s._source(folder, "land", False)
            (Path(folder) / "land.zip").write_bytes(b"unrecognized")
            with self.assertRaises(ValueError):
                s._source(folder, "land", False)

    @unittest.skipUnless(os.environ.get("WORLD_SHORE_SOURCE"), "set WORLD_SHORE_SOURCE for full offline audit")
    def test_pinned_earth(self):
        grid = s.coverage(s.edges(os.environ["WORLD_SHORE_SOURCE"]), s.WIDTH, s.HEIGHT, 73)
        self.assertEqual(grid.nbytes, 58320000)
        self.assertTrue(grid.flags.c_contiguous)
        self.assertEqual(hashlib.sha256(grid).hexdigest(), s.SHORE_SHA)
        self.assertEqual(np.count_nonzero((grid > 0) & (grid < 255)), 530262)
        self.assertTrue((grid[0] == 0).all() and (grid[-1] == 255).all())
        self.assertFalse(grid[2699:2701, 5399:5401].any())  # fictitious Null Island
        self.assertEqual(int(grid[5100, 0]) + int(grid[5100, -1]), 510)  # Ross shelf
        for x, y in [(5465, 1458), (1946, 1616), (1852, 1678), (664, 2060)]:
            self.assertEqual(grid[y, x], 255)  # Barcelona, Vegas, LA, Honolulu
        for x, y in [(5467, 1460), (2760, 1266), (6900, 1440), (6386, 2736)]:
            self.assertEqual(grid[y, x], 0)  # Mediterranean, Superior, Caspian, Victoria
        for x, y in [(3456, 1731), (7605, 2574), (1845, 1679), (1957, 1616)]:
            self.assertTrue(0 < grid[y, x] < 255)  # Bermuda, Maldives, Santa Monica, Lake Mead


if __name__ == "__main__":
    unittest.main()
