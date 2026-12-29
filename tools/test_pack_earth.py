import unittest
import numpy as np

from pack_earth import four, overlap, table


class GlobalGrid(unittest.TestCase):
    def test_averages_children_without_wrapping_or_swapping_axes(self):
        values = np.arange(24, dtype=np.int32).reshape(4, 6)
        np.testing.assert_array_equal(four(values), [[4, 6, 8], [16, 18, 20]])
        np.testing.assert_array_equal(four(-values), [[-3, -5, -7], [-15, -17, -19]])

    def test_light_area_weights_conserve_both_axes(self):
        grid = np.arange(32, dtype=np.int32).reshape(4, 8)
        small = overlap(overlap(grid, 0), 1)
        self.assertEqual(small.shape, (3, 6))
        self.assertEqual(small.sum(), grid.sum() * 9)
        self.assertEqual(small[0, 0], 9 * grid[0, 0] + grid[1, 1] +
                         3 * (grid[0, 1] + grid[1, 0]))
        np.testing.assert_array_equal(overlap(overlap(grid.T, 0), 1), small.T)

    def test_palette_is_deterministic_and_handles_dominant_ocean(self):
        counts = np.arange(32768, dtype=np.int64) % 14
        counts[2] += 30000000
        lut, rgb = table(counts)
        self.assertEqual(len(np.unique(lut[counts != 0])), 256)
        self.assertEqual(rgb.dtype, np.dtype("<u4"))
        self.assertLess(int(rgb.max()), 1 << 24)
        a, b = table(counts)
        np.testing.assert_array_equal(a, lut)
        np.testing.assert_array_equal(b, rgb)
        with self.assertRaises(ValueError):
            table(np.zeros_like(counts))


if __name__ == "__main__":
    unittest.main()
