"""Offline checks for the material classifier, independent of survey downloads."""
import math
import unittest

import numpy as np
import shapely as sh
from shapely.affinity import rotate

from . import harbor_buildings as hb


class HarborBuildings(unittest.TestCase):
    def test_tangent_handles_rotation(self):
        for degrees in (-90, -63, -45, -14, 0, 25, 52, 90):
            rectangle = rotate(sh.box(10, 10, 110, 25), degrees)
            code, a, b = hb.bearing(rectangle)
            self.assertIn(code, range(1024))
            self.assertAlmostEqual(a*a+b*b, 1)
            theta = math.radians(degrees)
            self.assertGreater(abs(a*math.cos(theta)+b*math.sin(theta)), .99999)

    def test_solid_sections_and_ignored_isolated_marks(self):
        y, x = np.mgrid[0:40, 0:80]+.5
        value = np.full(x.shape, 155)
        value[4:20, 8:40] = 103
        value[28:32, 52:56] = 206
        code, = hb.sections(420, x.ravel(), y.ravel(), value.ravel(), 155, 1., 0.)
        self.assertEqual(code >> 42, 210)
        self.assertEqual(((code >> 33) & 511)*2, 24)
        self.assertEqual(((code >> 24) & 511)*2, 12)
        self.assertEqual(((code >> 16) & 255)*2, 32)
        self.assertEqual(((code >> 8) & 255)*2, 16)
        self.assertEqual(((code & 255)-128)*4, -52)

    def test_interior_only_and_no_color_on_uncertain_roofs(self):
        pixels = np.zeros((32, 32, 3), dtype=np.uint8)
        pixels[2:-2, 2:-2] = [200, 180, 166]
        shape = sh.box(-5100, -39000, -5068, -38968)
        result = hb.sample(shape, 125, pixels)
        self.assertIsNotNone(result)
        rgb, x, y, values = result
        self.assertGreater(rgb, 0)
        self.assertGreaterEqual(min(x.min(), y.min()), 2.5)
        self.assertLessEqual(max(x.max(), y.max()), 29.5)
        self.assertTrue(np.all(values == 182))
        pixels[:, :] = [180, 15, 62]
        self.assertIsNone(hb.sample(shape, 125, pixels))
        for bad in [(-1, 10), (2, 0), (3, 11), (1 << 23, 120), (20, 1024)]:
            with self.assertRaises(ValueError):
                hb.finish((*bad, shape, 0), pixels)


if __name__ == "__main__":
    unittest.main()
