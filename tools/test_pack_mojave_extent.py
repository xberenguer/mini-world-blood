"""Check the full Mojave relief format without downloading any data."""
import unittest
from hashlib import sha256
from unittest.mock import patch

import numpy as np
import pack_mojave_extent as pack


class Extent(unittest.TestCase):
    def test_all_blocks_and_far_corner(self):
        self.assertEqual(pack.AREA * pack.SITES, 49_152_000)
        self.assertEqual(pack.base.BASE+46_677*1024+13*8, pack.WIDE_SIZE)
        self.assertLess(pack.base.GEO.transform(320025, 4031975)[0], -119)

    def test_survey_edges_and_bad_samples(self):
        ground = np.full((1600, 1920), 25, dtype='i4')
        z = np.full((2, 32, 32), 195, dtype='f4')
        z[1] = -122
        x, y = np.array([0, 239]), np.array([0, 199])
        result = pack.residual(z, ground, x, y)
        self.assertTrue((result[0] == 170).all())
        self.assertTrue((result[1] == -147).all())
        z[-1, -1, -1] = np.nan
        with self.assertRaises(ValueError):
            pack.residual(z, ground, x, y)

    def test_sparse_and_wide(self):
        with patch.object(pack, 'AREA', 3), patch.object(pack.base, 'BASE', 70):
            grid = np.zeros((3, 32, 32), dtype='<i2')
            grid[0, 0, :6] = [1, -127, 127, -128, -147, 170]
            grid[-1, -1, -1] = -1
            data = pack.pack(grid)
            self.assertEqual(pack.verify(data, sha256(data).hexdigest())[:2], (2, 3))
            self.assertEqual(np.frombuffer(data, '<u2', 3, 64).tolist(), [1, 0, 2])
            self.assertEqual(np.frombuffer(data[-24:], '<i4').tolist(),
                             [3, -128, 4, -147, 5, 170])
            self.assertEqual(data[pack.base.BASE+1024*2-1], 255)
            for pos in (0, 64, pack.base.BASE+3, -24, -1):
                damaged = bytearray(data)
                damaged[pos] ^= 1
                with self.assertRaises(ValueError):
                    pack.verify(damaged, sha256(damaged).hexdigest())
            for damaged in (data[:30], data[:-1], data+b'0'):
                with self.assertRaises(ValueError):
                    pack.verify(damaged, sha256(damaged).hexdigest())
            with self.assertRaises(ValueError):
                pack.verify(data, '0'*64)


if __name__ == '__main__':
    unittest.main()
