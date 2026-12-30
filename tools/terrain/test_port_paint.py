"""Synthetic validation for the yard summary. No photos are needed here."""
import unittest

import numpy as np

if __package__:
    from .port_paint import classes, recipe
else:
    from port_paint import classes, recipe


class Paint(unittest.TestCase):
    def test_dark_and_unclassified(self):
        self.assertEqual(classes(np.array([[49,30,26],[96,98,100],[115,130,126]])).tolist(), [-1]*3)

    def test_families(self):
        colors = np.array([[158,68,63],[213,119,48],[193,169,55],[42,135,90],
                           [51,105,158],[198,46,101],[223,221,216],[157,162,165]])
        self.assertEqual(classes(colors).tolist(), list(range(8)))

    def test_sparse_third_uses_same_band(self):
        with self.assertRaises(ValueError):
            recipe(np.zeros(8), np.zeros(8))
        for i in range(8):
            band = np.eye(8)[i]*150
            packed = recipe(np.zeros(8), band)
            self.assertEqual(packed, sum(255 << (8*j) for j in range(i, 7)))

    def test_cumulative_mass(self):
        for k in range(8):
            word = recipe(np.eye(8)[k]*10000, np.ones(8))
            stops = [0]+[(word >> (i*8)) & 255 for i in range(7)]+[255]
            weights = np.diff(stops)
            self.assertTrue(np.all(weights >= 0))
            self.assertEqual(sum(weights), 255)
            self.assertGreater(weights[k], 250)


if __name__ == '__main__':
    unittest.main()
