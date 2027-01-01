"""Offline synthetic controls for the north SRF1 recovery pass."""
import unittest

import numpy as np
import shapely as sh

from tools.terrain import roof_tones, strip_roofs_recovery as recovery


class Recovery(unittest.TestCase):
    def setUp(self):
        self.color = np.array([191, 170, 150], dtype="i4")
        self.ring = sh.box(20, 20, 27, 29)
        self.offset = np.zeros(2, dtype="i4")
        self.image = np.full((48, 48, 4), (85, 90, 95, 95), dtype="u1")
        self.image[20:30, 20:28, :3] = self.color

    def test_small_roof_needs_corroboration(self):
        clear = roof_tones.unobstructed(self.image)
        color, stats = recovery.consensus(self.image, clear, self.ring, self.offset, True)
        stats.update(recovery.anchor(self.image, self.ring, self.offset, color))
        np.testing.assert_array_equal(color, self.color)
        self.assertEqual(stats["n"], 8)
        self.assertTrue(recovery.reliable(color, stats, True))
        for failure in (dict(shell=89), dict(support=99), dict(sectors=3),
                        dict(close_margin=0), dict(margin=9), dict(imbalance=66), dict(shift=9)):
            self.assertFalse(recovery.reliable(color, {**stats, **failure}, True))

    def test_homogeneous_lot_has_no_anchors(self):
        self.image[:, :, :3] = self.color
        stats = recovery.anchor(self.image, self.ring, self.offset, self.color)
        self.assertEqual(stats["edge"], 0)
        self.assertEqual(stats["margin"], 0)
        self.assertEqual(stats["close_margin"], 0)

    def test_dark_majority_cannot_override_sunlit_minority(self):
        rgb = np.vstack([np.tile(self.color - 80, (60, 1)), np.tile(self.color, (40, 1))])
        color, hit = recovery.mode(rgb)
        np.testing.assert_array_equal(color, self.color)
        self.assertEqual(hit.sum(), 40)
        clear = np.zeros(self.image.shape[:2], dtype=bool)
        self.assertIsNone(recovery.consensus(self.image, clear, self.ring, self.offset, True))

    def test_any_disagreeing_window_blocks_recovery(self):
        first = (self.color,)
        self.assertIs(recovery.combine([first, (self.color + 5,)]), first)
        self.assertIsNone(recovery.combine([first, (self.color + 6,)]))
        self.assertIsNone(recovery.combine([first, None]))

    def test_first_pass_rows_are_immutable(self):
        def data(pairs):
            return bytes(16) + np.array(pairs, dtype="<u4").tobytes() + bytes(4)

        original = data([(2, 8), (4, 9)])
        recovery.unchanged(original, data([(1, 5), (2, 8), (3, 6), (4, 9)]))
        for changed in ([(2, 8)], [(2, 9), (4, 9)], [(2, 8), (5, 9)]):
            with self.assertRaises(ValueError):
                recovery.unchanged(original, data(changed))


if __name__ == "__main__":
    unittest.main()
