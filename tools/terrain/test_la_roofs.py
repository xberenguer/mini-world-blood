"""Test dated per-tier observations and fallbacks without downloading inputs."""
from pathlib import Path
import tempfile
import unittest

import numpy as np
import shapely as sh

from tools.terrain import check_la_roofs as check
from tools.terrain import la_roofs as roofs


def taps(rgb=(160, 128, 110), near=130):
    return np.array([[x, y, *rgb, near] for y in range(8) for x in range(10)], np.int16)


class RoofTests(unittest.TestCase):
    def test_adjacent_samples_share_holdout_blocks(self):
        points = taps()
        _, fit = roofs.training(points)
        self.assertGreater(int(fit.sum()), 0)
        self.assertLess(int(fit.sum()), len(points))
        for row in fit.reshape(8, 10).reshape(4, 2, 5, 2).transpose(0, 2, 1, 3).reshape(-1, 4):
            self.assertEqual(len(set(row)), 1)
        layer = roofs.Layer("county", 1, 0, 1, 90, 0, 0, 0)
        first, reason = roofs.material(points, layer)
        self.assertEqual(reason, "observed")
        self.assertEqual(first & 0xffffff, 0xa0806e)
        points[~fit, 2:] = 240
        self.assertEqual(roofs.material(points, layer)[0], first)

    def test_too_few_shaded_green_blue_or_unregistered_roofs_abstain(self):
        low = roofs.Layer("park", 1, 0, 1, 50, 0, 0, 0)
        for samples in (taps()[:3], taps((40, 40, 42)), taps((118, 151, 113), 230),
                        taps((110, 122, 167)), taps((250, 252, 250)), taps(near=32)):
            self.assertEqual(roofs.material(samples, low)[0], 0)
        weak = roofs.Layer("south", 7, 2, 3, 410, 0, 1, 179)
        self.assertEqual(roofs.material(taps(), weak), (0, "weak edge"))

    def test_displacement_is_bounded_and_missing_edges_fall_back(self):
        self.assertEqual(roofs.prior(-490, 100), 0)
        self.assertEqual(roofs.prior(-3897, 100), 0)
        self.assertEqual(roofs.prior(1450, 100), 0)
        shape = sh.box(-4750, -4750, -4710, -4710)
        grid = np.zeros((64, 64, 4), np.uint8)
        self.assertIsNone(roofs.scores(shape, grid, 0, 0, 2))
        self.assertEqual(roofs.place(shape, 55, grid), (round(roofs.prior(-4730, 55)/2), 0, 0))

    def test_sobel_matches_translation_on_an_isolated_roof(self):
        grid = np.full((64, 64, 4), 25, np.uint8)
        grid[18:32, 23:35, :3] = 202
        shape = sh.box(-4710, -4710, -4686, -4682)
        scores = roofs.scores(shape, grid, 0, 0, 5)
        self.assertEqual(np.unravel_index(np.argmax(scores), scores.shape), (3, 8))

    def test_wrong_date_count_confidence_or_signature_fails(self):
        words = [0]*38046
        for first, n in [(0, 5732), (9229, 7743), (23809, 9203)]:
            words[first:first+n] = [0x99a57f6b]*n
        raw = roofs.pack(words)
        self.assertEqual(check.decode(raw), tuple(words))
        for at in (0, 20, 40, 52, 56):
            changed = bytearray(raw)
            changed[at] ^= 1
            with self.assertRaises(ValueError):
                check.decode(changed)
        with tempfile.TemporaryDirectory() as name:
            path = Path(name) / "trial.bin"
            path.write_bytes(raw)
            with self.assertRaises(ValueError):
                check.verified(path)
        words[0] = 0x11a57f6b
        with self.assertRaises(ValueError):
            check.decode(roofs.pack(words))
        words[0] = 0
        with self.assertRaises(ValueError):
            check.decode(roofs.pack(words))
        with self.assertRaises(ValueError):
            roofs.pack(words[:-1])


if __name__ == "__main__":
    unittest.main()
