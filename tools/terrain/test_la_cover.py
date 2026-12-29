"""Offline checks for the land-cover survey. No LA cache or network required."""
import hashlib
import json
from pathlib import Path
import struct
import tempfile
import unittest
from unittest.mock import patch
from urllib.parse import parse_qs, urlsplit

import numpy as np

from tools.terrain import check_la_cover as check
from tools.terrain import la_cover as cover
from tools.terrain import la_cover_sources as source


class InventoryTests(unittest.TestCase):
    def test_south_needs_only_two_new_windows_and_no_new_elevation(self):
        rows = list(source.windows(source.SOUTH))
        self.assertEqual(len(rows), 2)
        self.assertEqual(sum(a[0] + b[0] for _, a, b in rows), 10434565)
        self.assertEqual(len(list(source.observations(source.SOUTH))), 3)
        tiles = list(source.lidar(source.SOUTH))
        self.assertEqual(len(tiles), 116)
        self.assertEqual(sum(n for _, n, *_ in tiles), 3531184)
        self.assertEqual(sum(size for _, _, size, _ in tiles), 35800618)
        y, x = np.ogrid[:2000, :2000]
        earlier = source.inside(x - 625, y - 1375)
        later = source.inside(x, y, source.SOUTH)
        np.testing.assert_array_equal(earlier, ~later)

    def test_windows_and_elevation_have_fixed_coverage(self):
        rows = list(source.windows())
        self.assertEqual(len(rows), 7)
        self.assertEqual({k[0] for k, _, _ in rows}, {16243, 16245, 16246, 16248})
        self.assertEqual(sum(a[0] + b[0] for _, a, b in rows), 20326967)
        seen = np.zeros((3125, 2750), np.uint8)
        for spec, _, _ in rows:
            _, e, n, w, h = spec
            self.assertEqual((e % 2, n % 2), (0, 0))
            x, y = (e - 381788)//2, (n - 3766814)//2
            seen[y:y+h, x:x+w] += 1
        y, x = np.ogrid[:3125, :2750]
        np.testing.assert_array_equal(seen, source.inside(x, y))
        self.assertEqual(int(seen.sum()), 6906250)
        tiles = list(source.lidar())
        self.assertEqual(len(tiles), 192)
        self.assertEqual(len({k for k, *_ in tiles}), 192)
        self.assertEqual(sum(n for _, n, *_ in tiles), 6676007)
        self.assertEqual(sum(n for _, _, n, _ in tiles), 65219586)

    def test_locked_resolution_and_band_order(self):
        spec = (16246, 381788, 3769814, 425, 1625)
        for rgb, bands in ((True, "0,1,2"), (False, "3")):
            query = parse_qs(urlsplit(source.query(spec, rgb)).query)
            self.assertEqual(query["bbox"], ["381788.00,3769814.00,382638.00,3773064.00"])
            self.assertEqual(query["size"], ["425,1625"])
            self.assertEqual(query["imageSR"], ["32611"])
            self.assertEqual(query["bandIds"], [bands])
            self.assertEqual(json.loads(query["mosaicRule"][0]),
                             {"mosaicMethod": "esriMosaicLockRaster", "lockRasterIds": [16246]})

    def test_no_implicit_network_or_changed_inputs(self):
        with tempfile.TemporaryDirectory() as temp, patch("urllib.request.urlopen") as network:
            root = Path(temp)
            (root / "naip").mkdir()
            key = (16246, 381788, 3769814, 425, 1625)
            path = root / "naip/2-16246-381788-3769814-425-1625-rgb.png"
            pin = 4, hashlib.sha256(b"test").hexdigest()
            with self.assertRaises(ValueError):
                source.window(root, key, True, pin)
            path.write_bytes(b"test")
            self.assertEqual(source.window(root, key, True, pin), b"test")
            path.write_bytes(b"Test")
            with self.assertRaises(ValueError):
                source.window(root, key, True, pin, True)
            path.unlink()
            path.symlink_to(root / "missing")
            with self.assertRaises(ValueError):
                source.window(root, key, True, pin, True)
            network.assert_not_called()


class MaterialTests(unittest.TestCase):
    def setUp(self):
        shape = (13, 13)
        self.bands = np.zeros((*shape, 4), np.uint8)
        self.roof = np.zeros(shape, bool)
        self.top = np.full(shape, -32768, np.int16)
        self.water = np.zeros(shape, bool)
        self.floor = np.zeros(shape, bool)

    def classify(self):
        return cover.classify(self.bands, self.roof, self.top, self.water, self.floor)

    def test_paving_soil_dormant_shade_and_void(self):
        for data, expected in (((110, 110, 110, 112), 2), ((133, 133, 128, 131), 3),
                               ((163, 164, 154, 158), 4), ((205, 207, 199, 200), 5),
                               ((155, 147, 132, 159), 6), ((161, 132, 113, 169), 7),
                               ((120, 116, 107, 159), 8), ((78, 81, 89, 88), 15),
                               ((0, 0, 0, 0), 0)):
            self.bands[:] = data
            self.assertTrue(np.all(self.classify() == expected))

    def test_canopy_and_low_with_ambiguous_height_and_roof_override(self):
        self.bands[:] = (80, 87, 80, 180)
        self.assertEqual(self.classify()[6, 6], 11)
        self.floor[:] = True
        self.assertEqual(self.classify()[6, 6], 10)
        self.top[:] = 427
        self.assertEqual(self.classify()[6, 6], 13)
        self.roof[6, 6] = True
        self.assertEqual(self.classify()[6, 6], 1)
        self.bands[6, 6] = 0
        self.assertEqual(self.classify()[6, 6], 0)

    def test_only_nonheld_evidence_can_confirm_blue_water(self):
        self.bands[:] = (76, 84, 86, 67)
        self.assertNotEqual(self.classify()[6, 6], 14)
        support = [(i, j) for i in range(4, 9) for j in range(4, 9)
                   if (j*137 ^ i*53) % 5 != 0]
        sites = [(i, j) for i in range(4, 9) for j in range(4, 9)
                 if (j*137 ^ i*53) % 5 == 0]
        for site in sites + support[:2]:
            self.water[site] = True
        self.assertNotEqual(self.classify()[6, 6], 14)
        self.water[support[2]] = True
        self.assertEqual(self.classify()[6, 6], 14)
        self.roof[6, 6] = True
        self.assertEqual(self.classify()[6, 6], 1)


class WireTests(unittest.TestCase):
    def test_south_records_share_bytes_across_odd_width_rows(self):
        square = np.ones((2000, 2000), dtype=np.uint8)
        square[1375:, 1375:] = 0
        square[1375, 1374] = 8
        square[1376, 0] = 13
        square[1999, 1374] = 9
        raw = cover.pack(square, source.SOUTH)
        self.assertEqual(struct.unpack_from("<4s15I", raw), check.SOUTH_HEADER)
        self.assertEqual(raw[64 + 2751374//2], 0xd8)
        self.assertEqual(raw[-1], 9)
        np.testing.assert_array_equal(check.grid(raw, True), square)
        square[1375, 1375] = 4
        with self.assertRaises(ValueError):
            cover.pack(square, source.SOUTH)

    def setUp(self):
        self.grid = np.zeros((3125, 2750), np.uint8)
        self.grid[:1125, 750:] = 1
        self.grid[1125:2000] = 2
        self.grid[2000:, :2000] = 3

    def test_seams_low_nibble_and_standalone_checker(self):
        self.grid[0, 751] = 15
        raw = cover.pack(self.grid)
        self.assertEqual(struct.unpack_from("<4s15I", raw), check.HEADER)
        self.assertEqual(raw[64], 0xf1)
        np.testing.assert_array_equal(check.grid(raw), self.grid)
        for invalid in (raw, raw[:-1], b"NONE" + raw[4:]):
            with self.assertRaises(ValueError):
                check.check(invalid)

    def test_invalid_code_cutouts_and_interior_holes(self):
        for y, x, invalid in ((0, 749, 1), (2000, 2000, 2), (1125, 17, 0), (3124, 1999, 16)):
            previous = self.grid[y, x]
            self.grid[y, x] = invalid
            with self.assertRaises(ValueError):
                cover.pack(self.grid)
            self.grid[y, x] = previous

    def test_changed_raw_or_gzip_fails_before_use(self):
        with tempfile.TemporaryDirectory() as temp:
            path = Path(temp) / "probe.bin"
            for length in (check.SIZE, check.GZIP_SIZE, check.SIZE - 1):
                path.write_bytes(bytes(length))
                with self.assertRaises(ValueError):
                    check.read(path)


if __name__ == "__main__":
    unittest.main()
