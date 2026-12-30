"""Exercise the optical fit offline without downloading any map data."""
import unittest

import numpy as np

if __package__:
    from .port_sea import COLS, ROWS, levels, response
else:
    from port_sea import COLS, ROWS, levels, response


class SeaTests(unittest.TestCase):
    def test_integrates_complete_ranges_and_ignores_dry_probes(self):
        self.assertEqual(response(-1.4, 0), 0)
        self.assertGreater(response(0, 5.4), response(5.4, 9.1))
        self.assertGreater(response(9.1, 18.2), response(18.2, 36.5))
        self.assertAlmostEqual(response(0, 10), (response(0, 5)+response(5, 10))/2)
        self.assertEqual(response(-1, 5), response(0, 5))
        for pair in [(12, 3), (0, 0), (float("nan"), 6)]:
            with self.assertRaises(ValueError):
                response(*pair)

    def test_harbor_precedence_and_missing_data(self):
        h = np.zeros((8*ROWS, 8*COLS))
        a = np.zeros_like(h)
        a[:8, :16] = 0.5
        h[:8, :8] = 1.0
        a[8, :2] = 1.0
        a[8, 8:11] = 0.75
        grid = levels(h, a)
        self.assertEqual(grid.shape, (ROWS, COLS))
        self.assertEqual(grid[0, 0], 15)
        self.assertEqual(grid[0, 1], 8)
        self.assertEqual(grid[1, 0], 0)
        self.assertEqual(grid[1, 1], 11)
        self.assertEqual(np.count_nonzero(grid), 3)


if __name__ == "__main__":
    unittest.main()
