"""Offline checks. Set MOJAVE_GRID and MOJAVE_PROOF to exercise private inputs."""

import os
import unittest
from pathlib import Path
from types import SimpleNamespace
from unittest.mock import patch

import numpy as np
import shapely as sh
from scipy.ndimage import binary_fill_holes

from tools.terrain.premises import layers

if __package__:
    from . import mojave as m
else:
    import mojave as m


def coords(q):
    key = q["key"].astype("i8")
    return (
        layers.LEFT + (key >> 16) % 128 * 256 + key % 256,
        layers.TOP + (key >> 16) // 128 * 256 + (key >> 8) % 256,
    )


class Mojave(unittest.TestCase):
    def test_registered_landmarks(self):
        u = np.array([-296, -268, -16, -21, 12, 0, 0, 42, 0, 0, 0, 0, 0])
        v = np.array([-218, -229, -219, -197, -231, -110, -90, 0, 4, 9, 50, 73, 92])
        i = np.arange(len(u))
        k = m._surface(u, v, i < 2, (i >= 2) & (i < 5))
        self.assertEqual(
            [m.NAMES[n] for n in k],
            [
                "clay",
                "west_grass",
                "clay",
                "worn",
                "east_grass",
                "court",
                "",
                "track",
                "turf",
                "field_line",
                "endzone",
                "track",
                "",
            ],
        )
        self.assertFalse(m._surface(u[:5], v[:5], i[:5] < 0, i[:5] < 0).any())

    def test_guard_raised_buildings_prior_and_budget(self):
        survey = SimpleNamespace(
            kind=lambda x, y: np.where(x == -2436, 3, 0),
            rise=lambda x, y: (x == -2434).astype(int),
        )
        campus = sh.box(667170, 4013767, 667558, 4014143)
        guard = sh.box(-2432.7, -3168, -2432.45, -3160)
        layer = layers.Layer()
        layer.add(-2430, -3164, 123, 12, 222, 1)
        old = layer.parts[1][0].copy()
        empty = (sh.Polygon(), sh.Polygon())
        with patch.object(m, "_geometry", return_value=(campus, empty, guard)):
            with patch.object(m.gy, "LIMIT", 2), self.assertRaises(ValueError):
                m.add(layer, survey, ".")
            self.assertEqual(len(layer.parts[1]), 1)
            m.add(layer, survey, ".")
            x, y = coords(layer.parts[1][-1])
            self.assertFalse(np.isin(x, [-2436, -2434]).any())
            self.assertFalse(
                sh.intersects(guard, sh.box(x - 0.5, y - 0.5, x + 0.5, y + 0.5)).any()
            )
            self.assertFalse(((x == -2430) & (y == -3164)).any())
            self.assertTrue(((x == -2431) & (y == -3164)).any())
            np.testing.assert_array_equal(old, layer.parts[1][0])
            self.assertEqual(m.add(layer, survey, "."), {})

    @unittest.skipUnless(
        os.getenv("MOJAVE_GRID") and os.getenv("MOJAVE_PROOF"), "private data"
    )
    def test_pinned_rim(self):
        root, proof = Path(os.environ["MOJAVE_GRID"]), Path(os.environ["MOJAVE_PROOF"])
        survey = layers.Survey.__new__(layers.Survey)
        survey.sun = survey.rim = np.memmap(proof / "basin.bin", "u1", "r")
        survey.west = [None, None]  # no core receivers
        layer = layers.Layer()
        # Load only the existing two relevant VPR1 sections. Never write plates.
        plate = proof / "premises-rim.bin"
        table = np.memmap(plate, "<u4", "r", offset=32, shape=layers.NC + 1)
        for tile in (3775, 3776):
            lo, hi = map(int, table[tile : tile + 2])
            if hi > lo:
                q = np.fromfile(
                    plate, layers.RECORD, hi - lo, offset=32 + table.nbytes + 12 * lo
                )
                q["key"] = (tile << 16) | (q["key"] & 65535)
                layer.parts[1].append(q)
        report = m.add(layer, survey, root)[m.GRID]
        q = layer.parts[1][-1]
        x, y = coords(q)
        self.assertEqual(
            (report["total"], report["rim"], report["city"]), (3785, 3785, 0)
        )
        self.assertEqual(len(np.unique(q["key"])), len(q))
        self.assertTrue(np.all(q["night"] == 0))
        self.assertFalse(survey.rise(x, y).any())
        self.assertEqual(set(q["key"] >> 16), {3775, 3776})
        self.assertEqual(set(m.NAMES[1:]), set(report) - {"total", "rim", "city"})
        _, _, guard = m._geometry(root / "gridvectors")
        self.assertFalse(
            sh.intersects(guard, sh.box(x - 0.5, y - 0.5, x + 0.5, y + 0.5)).any()
        )
        kind = survey.kind(x, y)
        self.assertTrue(np.isin(kind, [0, 1, 4]).all())
        e, n = m.ds.utm(x[kind == 4], y[kind == 4])
        self.assertEqual(len(n), 56)
        self.assertTrue(
            ((n >= 4013772) & (n <= 4013788) & (e >= 667438) & (e <= 667545)).all()
        )
        # A missing Washburn bend opens the circuit at native resolution.
        rgb = layers.color(q["day"] & 0xFFFFFF)
        red = (rgb[:, 0] > rgb[:, 1] + 30) & (q["day"] >> 24 > 67)
        loop = np.zeros((230, 160), bool)
        loop[x[red] + 2600, y[red] + 3250] = True
        self.assertFalse(loop[168, 86])
        self.assertTrue(binary_fill_holes(loop)[168, 86])  # midfield (-2432, -3164)
        self.assertEqual(m.add(layer, survey, root), {})


if __name__ == "__main__":
    unittest.main()
