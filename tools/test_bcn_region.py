"""BCR1 point registration, coverage, light and boundary checks."""
import hashlib
import os
from pathlib import Path
import struct
import unittest
from urllib.parse import parse_qs, urlsplit

import numpy as np
from numpy.testing import assert_allclose, assert_array_equal

import bcn_region as r


class Region(unittest.TestCase):
    def test_contract(self):
        self.assertEqual(len(r.HEADER), 64)
        self.assertEqual(struct.unpack("<4s4I2i4I20s", r.HEADER),
                         (b"BCR1", 6303814, 1025, 1025, 128, -65536, 65536,
                          6, 8, 96, 1, bytes(20)))
        self.assertEqual(np.array([(513, 2, 201, -3, 6)], dtype=r.RECORD).tobytes(),
                         bytes((1, 2, 2, 201, 253, 6)))

    def test_cover_tiles_touch_at_pixel_edges(self):
        tiles = {}
        for j in range(2):
            for i in range(2):
                q = parse_qs(urlsplit(r._cover_url(i, j)).query)
                south, west, north, east = map(float, q["BBOX"][0].split(","))
                width, height = int(q["WIDTH"][0]), int(q["HEIGHT"][0])
                self.assertAlmostEqual((east-west)*83641/width, 25.6)
                self.assertAlmostEqual((north-south)*111061/height, 25.6)
                tiles[i, j] = (south, west, north, east)
        for a in range(2):
            self.assertEqual(tiles[0, a][3], tiles[1, a][1])
            self.assertEqual(tiles[a, 0][0], tiles[a, 1][2])
        self.assertAlmostEqual((2.170-tiles[0, 0][1])*83641, 65600, places=5)
        self.assertAlmostEqual((tiles[0, 0][2]-41.387)*111061, 65600, places=5)

    def test_height_sheet_join(self):
        # A fractional longitude halfway between adjacent one-degree sheets
        # must interpolate across the boundary, with no duplicated edge column.
        grid = np.array([[0, 2, 4, 6], [8, 10, 12, 14], [16, 18, 20, 22]])
        result = r._sample(grid, np.array([1.0, 1.5, 2.0]), np.array([0.0, 1.5]))
        assert_allclose(result, [[2, 3, 4], [14, 15, 16]])
        with self.assertRaises(ValueError):
            r._sample(grid, np.array([-0.25]), np.array([0.0]))

    def test_signed_complete_delta_stream(self):
        assert_array_equal(r._steps([135, 2, 154, 2, 212, 1, 225, 1], 2),
                           [[-132, 141], [106, -113]])
        for bad in ([128], [0, 1, 2], [129, 129, 129, 0, 0]):
            with self.assertRaises(ValueError):
                r._steps(bad, 1)

    def test_horizontal_water_normals(self):
        y, x = np.indices((5, 6))
        z = 1000 + x*512 - y*256
        water = x == 3
        z[water] = 0
        assert_allclose(r._slopes(z, water, 1), np.where(water, 0.0, 48.0))
        assert_allclose(-r._slopes(z, water, 0), np.where(water, 0.0, 24.0))


@unittest.skipUnless(os.environ.get("BCN_DATA") and os.environ.get("BCN_REGION_CACHE"),
                     "set BCN_DATA and BCN_REGION_CACHE for the pinned measurements")
class Survey(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        folder = Path(os.environ["BCN_DATA"])
        cls.local = r.city.terrain(folder)
        raw = r.region(folder, os.environ["BCN_REGION_CACHE"], local=cls.local)
        cls.digest = hashlib.sha256(raw).hexdigest()
        cls.sites = np.frombuffer(raw, r.RECORD, offset=64).reshape(1025, 1025)

    def test_registration(self):
        self.assertEqual(self.digest, r.REGION_SHA)
        coarse = self.sites[438:577, 432:555]
        fine = self.local[::16, ::16]
        self.assertEqual(coarse.size, 17097)
        assert_array_equal(coarse["kind"], fine["kind"])
        assert_allclose(coarse["z"][12:-12, 12:-12]/8,
                        fine["z"][12:-12, 12:-12]/64, atol=1/16, rtol=0)

    def test_places_and_coverage(self):
        a = self.sites
        self.assertEqual(a[512, 512].tolist(), (156, 2, 201, -2, 2))
        self.assertEqual(a[174, 685].tolist(), (13481, 3, 0, 9, 4))
        self.assertEqual(np.count_nonzero(a["cues"] >> 4), 297983)
        self.assertEqual(np.count_nonzero(a["cues"] & 15), 54675)
        self.assertGreaterEqual(a["kind"].min(), 1)
        self.assertLessEqual(a["kind"].max(), 10)
        self.assertTrue(np.all(a["kind"][850:] == 6))
        water = np.isin(a["kind"], (6, 7))
        for key in ("cues", "east", "north"):
            self.assertFalse(np.any(a[key][water]))
        self.assertFalse(np.any(a["z"][a["kind"] == 6]))

    def test_no_sheet_step(self):
        # 2 E crosses the interval immediately before column 401. The WMS
        # quadrants meet immediately before row 512 and column 512.
        for axis, cut in ((1, 401), (0, 512), (1, 512)):
            z = self.sites["z"].astype(np.int32)
            jumps = np.abs(np.diff(z, axis=axis)).mean(axis=1-axis)
            self.assertLess(jumps[cut-1], 1.1*jumps[cut-5:cut+4].mean())


if __name__ == "__main__":
    unittest.main()
