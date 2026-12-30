"""Offline numerical checks. Set BCN_DATA to public/data to test the full survey."""
import hashlib
import json
import os
from pathlib import Path
from tempfile import TemporaryDirectory
import unittest

import numpy as np
from numpy.testing import assert_array_equal

import bcn_terrain as t


class Ground(unittest.TestCase):
    def test_record(self):
        self.assertEqual(t.SHAPE, (2209, 1953))
        self.assertEqual(t.NODE.itemsize, 6)
        self.assertEqual(np.array([(513, 7, 41, -3, 2)], dtype=t.NODE).tobytes(),
                         bytes((1, 2, 7, 41, 253, 2)))
        self.assertEqual(len(t.PALETTE), len(t.TERRAIN))

    def test_row_predictor_and_signed_steps(self):
        encoded = np.array([[1280, 4, -2], [5, -2, 4], [-3, 3, -4]], dtype="<i2")
        assert_array_equal(t._heights(encoded), [[0, 4, 2], [5, 3, 7], [2, 5, 1]])
        self.assertEqual(encoded[1, 0], 5)
        for invalid in ([[1279]], [[32767, 32767, 32767]]):
            with self.assertRaises(ValueError):
                t._heights(np.array(invalid))

    def test_physical_gradient(self):
        y, x = np.indices((5, 9))
        height = 2048 + x*256 - y*64
        wet = np.zeros_like(height, dtype=bool)
        wet[:, 3:6] = True
        height[wet] = 0
        east, north = t._normals(height, wet)
        assert_array_equal(east, np.where(wet, 0, 48))
        assert_array_equal(north, np.where(wet, 0, 12))
        east, north = t._normals(16000 - x*2000 + y*2500, wet)
        assert_array_equal(east, np.where(wet, 0, -127))
        assert_array_equal(north, np.where(wet, 0, -127))

    def test_polygon_edges_and_crossing_priority(self):
        layer = np.zeros((5, 5), np.uint8)
        triangles = np.array([[[-1, -1], [3, -1], [3, 3]],
                              [[-1, -1], [-1, 3], [3, 3]]], dtype=float)
        t._draw(layer, triangles, 3)
        expected = np.zeros_like(layer)
        expected[:4, :4] = 3
        assert_array_equal(layer, expected)
        crossing = np.array([[[2, 0], [2.5, 6], [1.5, 6]]])
        t._draw(layer, crossing, 9)
        t._draw(layer, triangles[::-1], 7)
        expected[:4, :4] = 7
        expected[:, 2] = 9
        assert_array_equal(layer, expected)
        t._draw(layer, np.array([[[1, 1], [2, 2], [3, 3]]]), 10)
        assert_array_equal(layer, expected)

    def test_malformed_or_incomplete_geometry(self):
        v = np.zeros((3, 2))
        for invalid in ([0, 1, 3], [-1, 0, 1], [0, 1]):
            with self.assertRaises(ValueError):
                t._triangles(v, np.array(invalid))
        with self.assertRaises(ValueError):
            t._draw(np.zeros((2, 3)), np.full((1, 3, 2), np.nan), 1)
        with TemporaryDirectory() as directory:
            with self.assertRaisesRegex(ValueError, "593"):
                t._ground(Path(directory), np.zeros((1, 1)))

    def test_woods_area_and_mask(self):
        # 5 m source squares at 0..5, 5..10, ... . Column one covers 4..12.
        field = np.array([[1, 0, 1, 1, 1]], np.uint8)
        assert_array_equal(t._area(field, 5, 1), [[4, 3, 8, 5, 0]])
        woods = np.zeros((4, 5, 5), np.uint8)
        woods[0, :, :] = 32
        woods[2, :, :] = 1
        kinds = np.full((4, 5), t.WOOD, np.uint8)
        kinds[1] = [t.PAVED, t.POND, t.SEA, t.QUAY, t.GREEN]
        expected = np.full_like(kinds, 255)
        expected[1] = 0
        assert_array_equal(t._cover(woods, np.full_like(kinds, 7), kinds), expected)
        woods[0, :, :] = 0
        assert_array_equal(t._cover(woods, np.full_like(kinds, 7), kinds), 0)


@unittest.skipUnless(os.environ.get("BCN_DATA"), "optional public survey")
class PublicSurvey(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.folder = Path(os.environ["BCN_DATA"])
        cls.nodes = t.terrain(cls.folder)

    def test_survey_digest_and_places(self):
        self.assertTrue(self.nodes.flags.c_contiguous)
        self.assertEqual(hashlib.sha256(self.nodes).hexdigest(),
                         "a57257a39ec2649b45190d24605588c954f98b92222e3bb8cc75c62d49dbd121")
        for e, n, kind, z in [(0, 0, t.PAVED, 1245), (-4264, 3944, t.WOOD, 32705),
                              (-1352, -4704, t.QUAY, 0), (3184, 920, t.SAND, 0),
                              (-6416, -5208, t.POND, 106), (1944, -4432, t.SEA, 0)]:
            node = self.nodes[(-n-t.Z0)//8, (e-t.X0)//8]
            self.assertEqual((int(node["kind"]), int(node["z"])), (kind, z))
        wet = np.isin(self.nodes["kind"], (t.SEA, t.POND))
        for key in ("cover", "east", "north"):
            self.assertFalse(np.any(self.nodes[key][wet]))

    def test_no_cell_strips(self):
        # Compare crossing frequency and absolute changes at the 512 m cuts
        # against the whole grid in both directions. No source tiles at runtime.
        for axis, origin in ((0, t.Z0), (1, t.X0)):
            for field in ("kind", "z", "east", "north", "cover"):
                steps = np.abs(np.diff(self.nodes[field].astype(np.int32), axis=axis))
                if field == "kind":
                    steps = steps != 0
                change = steps.mean(axis=1-axis)
                seam = ((np.arange(len(change))+1) * 8 + origin) % 512 == 0
                self.assertLess(float(change[seam].mean()), 1.12 * float(change.mean()))

    def test_beach_towers(self):
        towers = json.loads((self.folder / "beach.json").read_bytes())["known"]["towers"]
        self.assertEqual(len(towers), 25)
        for x, south in towers:
            row, col = round((south-t.Z0)/8), round((x-t.X0)/8)
            y, x = np.where(self.nodes["kind"][row-3:row+4, col-3:col+4] == t.SAND)
            self.assertTrue(np.any((x-3)**2 + (y-3)**2 <= 5))


if __name__ == "__main__":
    unittest.main()
