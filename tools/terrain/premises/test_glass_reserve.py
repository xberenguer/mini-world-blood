"""Protect the active Resorts World mesh across aligned and odd camera pans."""

import re
import unittest
from pathlib import Path

import numpy as np

from tools.terrain.premises import layers


class GlassReserve(unittest.TestCase):
    def test_silhouette_tracks_renderer(self):
        code = (Path(__file__).resolve().parents[3] / "src/rwglass.blood").read_text()
        crown = code.split("fn rwglass_crown")[1].split("}")[0]
        self.assertEqual(tuple(map(int, re.findall(r"-\d+", crown))), layers.RW_CROWN)

    def test_only_wall_and_bilinear_guard_removed(self):
        wall = {
            (x, y)
            for x, start in enumerate(layers.RW_CROWN, 343)
            for y in range(start, start + 50)
        }
        guard = {
            (x + dx, y + dy) for x, y in wall for dx in (-1, 0, 1) for dy in (-1, 0, 1)
        }
        points = [(x, y) for x in range(340, 434) for y in range(-109, -26)]

        def address(x, y):
            return layers.tile(x, y) * 65536 + y % 256 * 256 + x % 256

        records = np.zeros(len(points), dtype=layers.RECORD)
        records["key"] = sorted(address(*q) for q in points)
        records["day"] = np.arange(len(records), dtype="u4")
        records["night"] = 0x101
        expected = sorted(address(*q) for q in points if q not in guard)
        clean = layers.reserve_resorts_world(records)
        self.assertEqual(clean["key"].tolist(), expected)
        np.testing.assert_array_equal(clean, records[clean["day"]])
        np.testing.assert_array_equal(layers.reserve_resorts_world(clean), clean)
