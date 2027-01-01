"""Regression checks for the material-only update at Spring Mountain."""

import unittest
from types import SimpleNamespace

import numpy as np

from tools.terrain.premises import districts, homejunction, layers


class JunctionTest(unittest.TestCase):
    def test_only_the_last_sand_sample_is_eligible(self):
        x = np.array([242, 243, 244, 245, 246, 247])
        y = np.full_like(x, 355)
        part = np.zeros(6, dtype=layers.RECORD)
        part["key"] = layers.tile(x, y) * 65536 + y % 256 * 256 + x % 256
        part["day"] = 0xDEC9B193 + districts.grain(x, y).astype("i8") * 65793
        part["night"][1] = 1
        part["night"][2] = 3 << 24
        part["day"][3] -= 1 << 24
        newer = part[4:5].copy()
        newer["day"] = 0
        survey = SimpleNamespace(parts=[[part[:5], newer[::-1]], []])
        self.assertEqual(
            homejunction._sand(survey, x, y).tolist(),
            [True, False, False, False, False, False],
        )

    def test_exposure_does_not_change_the_material(self):
        x = np.arange(10)
        y = np.zeros_like(x)
        rgb = np.tile(np.array([[102], [94], [82]]), (1, len(x)))
        rgb[:, 5:] = [[106], [94], [81]]
        finish = homejunction._finish(x, y, rgb)
        np.testing.assert_array_equal(finish, homejunction._finish(x, y, rgb * 2))
        self.assertGreater(np.unique(finish).size, 1)
