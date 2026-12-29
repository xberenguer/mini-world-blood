"""Network-free TRV1 registration and classification controls."""
from pathlib import Path
import tempfile
import unittest
from unittest.mock import patch
from urllib.parse import parse_qs, urlsplit

import numpy as np

if __package__:
    from . import trip_plants as plants, check_trip_plants as check
else:
    import trip_plants as plants
    import check_trip_plants as check


class PlantTests(unittest.TestCase):
    def setUp(self):
        self.field = np.empty((24, 24, 3), np.int32)
        self.field[:] = [165, 180, 164]
        self.flat = np.zeros((6, 6), np.int16)

    def test_mask_order(self):
        for q in range(4):
            sample = self.field.copy()
            sample[8+2*(q//2), 8+2*(q % 2)] = [214, 111, 123]
            payload = plants.classify(sample, self.flat, self.flat)
            self.assertEqual(payload[2, 2], (16 << q) | 1)
            self.assertEqual((payload > 15).sum(), 1)
            self.assertEqual(check.support(sample, np.array([8]), np.array([8]))[0], 1 << q)

    def test_dark_or_high_contrast_is_insufficient(self):
        self.field[8:12, 8:12] = [22, 30, 45]
        self.field[12:16, 8:12] = [180, 80, 95]
        self.field[12, 8] = [235, 230, 218]
        self.field[4:8, 8:12] = [130, 135, 133]
        data = plants.classify(self.field, self.flat, self.flat)
        self.assertEqual(data[2, 2], 0)
        self.assertEqual(data[3, 2], 0)
        self.assertEqual(data[1, 2], 0)

    def test_dry_clump_and_local_depression(self):
        self.field[8, 8] = [138, 121, 115]
        self.field[9, 9] = [139, 120, 119]
        self.field[10, 10] = [138, 121, 115]
        self.field[16:20, 16:20] = [192, 201, 182]
        z = plants.classify(self.field, self.flat, self.flat)
        self.assertEqual(z[2, 2], 0x92)
        self.assertEqual(z[4, 4], 10)
        curve = self.flat.copy()
        curve[4, 4] = 5
        z = plants.classify(self.field, self.flat, curve)
        self.assertEqual(z[4, 4], 15)
        self.assertEqual(z[2, 2], 0x92)

    def test_random_reference_including_edges(self):
        a = np.random.default_rng(17).integers(55, 162, size=(64, 64, 3), dtype=np.int32)
        z = np.zeros((16, 16), np.int16)
        out = plants.classify(a, z, z)
        self.assertTrue((out > 15).any())
        y, x = np.indices((16, 16)).reshape(2, -1)*4
        np.testing.assert_array_equal(check.support(a, x, y), out.ravel() >> 4)

    def test_class_quadrant_conflicts(self):
        for value in (1, 7, 0x10, 0x1a, 0x12, 0x36, 0x15, 0xf1):
            with self.assertRaises(ValueError):
                check.structure(np.array([value], dtype=np.uint8))

    def test_taps_across_north_and_east_tile_edges(self):
        ids = np.array([[1, 2], [3, 4]], np.uint16)
        planes = np.arange(128*128, dtype=np.int16).reshape(128, 128)//128
        planes += np.arange(128, dtype=np.int16)
        tiles = planes.reshape(2, 64, 2, 64).transpose(0, 2, 1, 3).reshape(4, 64, 64)
        box = (380928+500, 3763200+500, 24, 24, [])
        slope, curve = plants.relief_fields(ids, tiles, box)
        self.assertTrue((slope == 2).all())
        self.assertFalse(curve.any())
        ids[1, 1] = 0
        with self.assertRaises(ValueError):
            plants.relief_fields(ids, tiles, box)

    def test_registration_and_no_substitution(self):
        box = (647608, 3953272, 784, 1552, [0])
        url = plants.source_url(box, (44, 45))
        p = parse_qs(urlsplit(url).query)
        self.assertEqual(p["bandIds"], ["3,0,1"])
        self.assertEqual(p["size"], ["784,1552"])
        self.assertEqual(p["bbox"], ["647608,3953272,648392,3954824"])
        self.assertIn('"lockRasterIds":[44,45]', p["mosaicRule"][0])
        with tempfile.TemporaryDirectory() as directory, patch.object(plants, "urlopen") as get:
            path = Path(directory)/"bad.png"
            path.write_bytes(b"wrong")
            with self.assertRaises(ValueError):
                plants.load(path, box, (5, "0"*64, (44, 45)), True)
            get.assert_not_called()


if __name__ == "__main__":
    unittest.main()
