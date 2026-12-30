"""Synthetic MJM1 checks. No network, photographs or survey files needed."""
import unittest
from unittest.mock import patch

import numpy as np

import pack_mojave_material as m


class Materials(unittest.TestCase):
    def test_class_ties_and_unknown(self):
        samples = np.array([[10, 20, 20, 0, 0, 10],
                            [10, 20, 10, 0, 0, 10],
                            [10, 20, 0, 0, 20, 10]], "u1")
        self.assertEqual(m.cover_votes(samples).tolist(), [[0, 15]])

    def test_flat_dry_bed_and_abrupt_slope(self):
        cover = np.full((15, 15), 5, "u1")
        elevation = np.zeros(cover.shape, "f4")
        spectral = np.full((4, *cover.shape), 1400, "f4")
        valid = np.ones(cover.shape, bool)
        spectral[:, 7, 7] = 2100
        spectral[3, 7, 7] = 4100
        valid[1, 1] = False
        flat = m.measurements(cover, elevation, spectral, valid)
        self.assertEqual(flat[1, 1], m.NODATA)
        self.assertGreater(flat[7, 7] >> 11, 16)
        self.assertGreater((flat[7, 7] >> 7) & 15, 8)
        elevation[:, 8:] = 100
        steep = m.measurements(cover, elevation, spectral, valid)
        self.assertEqual(steep[7, 7] >> 11, 16)
        self.assertEqual(steep[7, 7] & 2047, flat[7, 7] & 2047)

    def test_cross_strip_reference_is_seamless(self):
        rng = np.random.default_rng(2021)
        shape = 210, 52
        cover = rng.integers(0, 9, shape, "u1")
        heights = rng.integers(0, 6, shape).astype("f4")
        fields = rng.integers(100, 3000, (4, *shape)).astype("f4")
        valid = rng.random(shape) > .05
        full = m.measurements(cover, heights, fields, valid)

        def optics(rows):
            return fields[:, rows], valid[rows]

        with patch.object(m, "HEIGHT", shape[0]):
            split = np.vstack(list(m.material_rows(cover, lambda rows: heights[rows], optics)))
        np.testing.assert_array_equal(full, split)

    def test_header_and_revision(self):
        raw = bytearray(m.HEADER + bytes.fromhex("2584658cffff"))
        digest = m.sha256(raw).hexdigest()
        with patch.object(m, "SIZE", len(raw)):
            self.assertEqual(m.verify(raw, digest), (digest, 1))
            raw[-1] = 0
            with self.assertRaisesRegex(ValueError, "revision"):
                m.verify(raw, digest)
            raw[0] = 0
            with self.assertRaisesRegex(ValueError, "header"):
                m.verify(raw, m.sha256(raw).hexdigest())


if __name__ == "__main__":
    unittest.main()
