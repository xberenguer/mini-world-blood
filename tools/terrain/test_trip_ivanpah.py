"""Small, network-free controls for the dated Ivanpah material runs."""
from pathlib import Path
import tempfile
import unittest
from unittest.mock import patch

import numpy as np

if __package__:
    from . import trip_ivanpah as lake
else:
    import trip_ivanpah as lake


class IvanpahTests(unittest.TestCase):
    def setUp(self):
        def sample(*values):
            return [np.full((5, 5), value, dtype="i4") for value in values]
        self.bare = sample(5, 3200, 4400, 4800, 5300)
        self.wet = sample(6, 2350, 3000, 2500, 240)

    def test_class_agreement_and_cloud_guard(self):
        water, soil = lake.spectral(self.bare, self.wet)
        self.assertEqual(water.sum(), 9)
        self.assertFalse(soil.any())
        self.wet[0][:] = 5
        water, soil = lake.spectral(self.bare, self.wet)
        self.assertFalse(water.any())
        self.assertEqual(soil.sum(), 9)
        self.wet[0][1, 1] = 9
        self.assertFalse(lake.spectral(self.bare, self.wet)[1][2, 2])

    def test_one_water_pixel_or_unchanged_infrared_is_insufficient(self):
        self.wet[0][:] = 5
        self.wet[0][2, 2] = 6
        self.assertFalse(lake.spectral(self.bare, self.wet)[0].any())
        self.wet[0][:] = 6
        self.wet[4][:] = 5300
        self.assertFalse(lake.spectral(self.bare, self.wet)[0].any())

    def test_local_height_vegetation_and_urban_conflicts(self):
        grid = lake.grid
        land = np.zeros(grid.BASE+2656, "u1")
        land[64] = 1
        land[grid.BASE:] = 0xee
        heights = np.zeros(64+5120, "u1")
        heights[64:1088].view("<u2")[:] = 3177
        plants = np.zeros(898624+256, "u1")
        plants[64] = 1
        point = np.array([[grid.WEST+28, grid.SOUTH+28]])
        with patch.object(np, "memmap", side_effect=[land, heights, plants]*6):
            def valid():
                return lake.terrain(Path(), point)[0][0]
            self.assertTrue(valid())
            for data, index, value in ((heights, 1088+64*4+4, 3),
                                       (heights, 1088+64*2+2, 253),
                                       (plants, 64, 0),
                                       (plants, 898624+9*16+9, 0x15),
                                       (land, grid.BASE+32*2+1, 0xe8)):
                original = data[index]
                data[index] = value
                self.assertFalse(valid())
                data[index] = original

    def test_different_scene_is_rejected_even_if_dimensions_match(self):
        with tempfile.TemporaryDirectory() as folder:
            cache = Path(folder)
            path = cache / (lake.SCENES[2][1]+"-scl.npy")
            np.save(path, np.full((400, 300), 6, "u1"))
            with self.assertRaisesRegex(ValueError, "Changed Sentinel-2"):
                lake.observation(cache, 2, False)


if __name__ == "__main__":
    unittest.main()
