"""Fast in-memory Mojave campus checks. Optional inputs are read-only."""

import os
import unittest
from pathlib import Path
from unittest.mock import patch

import numpy as np
import shapely as sh

from tools.terrain.premises import layers

if __package__:
    from . import mojavecampus as m
else:
    import mojavecampus as m


def _prior(proof):
    # Only read the two relevant VPR1 sections, without unpacking either plate.
    layer = layers.Layer()
    path = proof / "premises-rim.bin"
    table = np.memmap(path, "<u4", "r", offset=32, shape=layers.NC + 1)
    for tile in (3775, 3776):
        lo, hi = map(int, table[tile : tile + 2])
        if hi > lo:
            q = np.fromfile(
                path, layers.RECORD, hi - lo, offset=32 + table.nbytes + 12 * lo
            )
            q["key"] = (tile << 16) | (q["key"] & 65535)
            layer.parts[1].append(q)
    return layer


class MojaveCampus(unittest.TestCase):
    def test_measured_surfaces(self):
        u = np.array([268, 266, 233, 417, 316, 408, 393, 179, 328, 197])
        v = np.array([410, 432, 247, 275, 362, 302, 229, 217, 395, 432])
        k = m._paving(u, v, np.arange(len(u)) == 1)
        self.assertEqual(k.tolist(), [3, 2, 4, 6, 0, 0, 0, 0, 1, 0])
        colors = m._roof_color(
            m.EAST,
            np.array([315, 315, 335, 315]),
            np.array([314, 295, 315, 344]),
            np.zeros(4, bool),
        )
        self.assertEqual(len(np.unique(colors, axis=0)), 4)

    def test_refuse_unregistered_roofs(self):
        # All are geometrically inside the test campus. No matching BSN1
        # building surface means no coat even on a nominally raised cell.
        shapes = {m.site.SCHOOL: sh.box(-2544, -3150, -2519, -3125)}
        for j, key in enumerate(m.ROOFS):
            shapes[key] = sh.box(-2540 + 6 * j, -3147, -2535 + 6 * j, -3142)
        survey = unittest.mock.Mock()
        survey.rise.side_effect = lambda x, y: np.full_like(x, 3)
        survey.kind.side_effect = lambda x, y: np.zeros_like(x)
        layer = layers.Layer()
        with patch.object(
            m, "_geometry", return_value=(shapes, sh.Polygon(), sh.Polygon())
        ):
            self.assertEqual(m.add(layer, survey, "."), {})
        self.assertEqual(layer.parts, [[], []])

    @unittest.skipUnless(
        os.getenv("MOJAVE_GRID") and os.getenv("MOJAVE_PROOF"), "private inputs"
    )
    def test_runtime03(self):
        root, proof = Path(os.environ["MOJAVE_GRID"]), Path(os.environ["MOJAVE_PROOF"])
        s = layers.Survey.__new__(layers.Survey)
        s.sun = s.rim = np.memmap(proof / "basin.bin", "u1", "r")
        s.west = [None, None]
        layer = _prior(proof)
        offset = len(layer.parts[1])
        old = np.concatenate(layer.parts[1])
        with patch.object(m.gy, "LIMIT", len(old) + 1), self.assertRaises(ValueError):
            m.add(layer, s, root)
        self.assertEqual(len(layer.parts[1]), offset)
        stats = m.add(layer, s, root)[m.site.GRID]
        self.assertEqual(
            [stats[n] for n in ("main", "east", "south", "total")],
            [1348, 526, 265, 4073],
        )
        self.assertEqual(m.add(layer, s, root), {})
        np.testing.assert_array_equal(old, np.concatenate(layer.parts[1][:offset]))
        q = np.concatenate(layer.parts[1][offset:])
        key = q["key"].astype("i8")
        self.assertEqual(len(np.unique(key)), stats["total"])
        self.assertFalse(np.intersect1d(old["key"], key).size)
        self.assertFalse((q["night"] & 0xFFFFFF).any())
        x = layers.LEFT + (key >> 16) % 128 * 256 + key % 256
        y = layers.TOP + (key >> 16) // 128 * 256 + (key >> 8) % 256
        h = (q["night"] >> 24).astype(int)
        np.testing.assert_array_equal(s.rise(x, y + (h + 1) // 2), h)
        self.assertTrue((s.kind(x[h > 0], y[h > 0]) == 3).all())
        self.assertTrue(np.isin(s.kind(x[h == 0], y[h == 0]), [0, 1, 4]).all())
        _, guard, _ = m._geometry(root)
        a, b = x[h == 0], y[h == 0]
        self.assertFalse(
            sh.intersects(guard, sh.box(a - 0.5, b - 0.5, a + 0.5, b + 0.5)).any()
        )
        sports = layers.Layer()
        m.site.add(sports, s, root)
        self.assertFalse(
            np.intersect1d(key, np.concatenate(sports.parts[1])["key"]).size
        )


if __name__ == "__main__":
    unittest.main()
