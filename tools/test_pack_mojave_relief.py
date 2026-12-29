"""Offline synthetic MJR1 checks. No source grids required."""
from hashlib import sha256
import unittest
from unittest.mock import patch

import numpy as np

import pack_mojave_relief as pack


class ReliefTests(unittest.TestCase):
    def test_survey_windows_cover_existing_stops(self):
        x, y = pack.corridor()
        self.assertEqual(len(x), 7476)
        blocks = set(zip(x.tolist(), y.tolist()))
        for e, n in [(665930, 4004866), (584295, 3902664), (456287, 3796833), (385345, 3769174)]:
            self.assertIn(((e-320000)//1600, (4032000-n)//1600), blocks)

    def test_fine_centres_are_exact_eighths_in_the_200m_grid(self):
        y, x = np.indices((8, 8)).reshape(2, -1)+12
        ground = np.arange(1920)[None, :]*8+np.arange(1600)[:, None]*16
        iy, ix = np.indices((32, 32))
        # Exact planar surface with one local crest, an interior seam
        # and a missing sample in the last corner.
        z = ((x[:, None, None]*8+(ix+.5)/4-.5)*8+
             (y[:, None, None]*8+(iy+.5)/4-.5)*16)
        z[27, 15, 31] += 19
        z[28, 15, 0] -= 31
        z[-1, -1, -1] = np.nan
        residual = pack.residual(z, ground, x, y)
        self.assertEqual(np.count_nonzero(residual), 2)
        self.assertEqual(residual[27, 15, 31], 19)
        self.assertEqual(residual[28, 15, 0], -31)
        z[27, 15, 31] += 200
        with self.assertRaisesRegex(ValueError, "signed metre"):
            pack.residual(z, ground, x, y)

    def test_missing_flat_signed_and_damaged_tiles(self):
        z = np.zeros((3, 32, 32), "i1")
        z[0, 0, 0], z[1, 0, 0], z[2, 31, 31] = -127, 1, 127
        raw = pack.pack(np.arange(3), np.zeros(3, int), z)
        self.assertEqual(len(raw), pack.BASE+2048)
        self.assertEqual(raw[64:70], bytes([1, 0, 0, 0, 2, 0]))
        self.assertEqual(raw[pack.BASE], 129)
        self.assertEqual(raw[-1], 127)
        with patch.object(pack, "RELEASE", sha256(raw).hexdigest()):
            pack.verify(raw)
            for pos in [0, 60, 68, -1]:
                broken = bytearray(raw)
                broken[pos] ^= 1
                with self.assertRaises(ValueError):
                    pack.verify(broken)
            with self.assertRaises(ValueError):
                pack.verify(raw[:-1])


if __name__ == "__main__":
    unittest.main()
