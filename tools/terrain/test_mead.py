"""Offline LMD1 checks. Set MEAD_CACHE and MEAD_RIDGE for the measured edition."""
import hashlib
import os
from pathlib import Path
import struct
import unittest

import numpy as np

import mead
from registration import LEFT, TOP, RELIEF


def sample_grid(x, y):
    """Nearest knot for a signed strip_xy sample, matching mead_origin."""
    return ((y - TOP + 1) // 2 + 1 - mead.ROW, (x - LEFT + 2) // 4 + 1 - mead.COL)


class Confidence(unittest.TestCase):
    def setUp(self):
        # Synthetic band values only. All dates initially report SCL 6.
        self.visits = {}
        for day in mead.DATES:
            bands = [6, 2500, 1500, 1800] + ([2000] if day in (15, 22) else [])
            self.visits[day] = np.array(bands, "i2")[:, None]

    def classify(self, height=3296, kind=7, soil=0):
        old = np.array([height | (kind << 16) | (soil << 20)], "<u4")
        return mead.dry_codes(old, self.visits).item()

    def test_repeated_scl_is_insufficient_and_original_material_wins(self):
        self.assertGreater(self.classify(), 0)
        self.assertEqual(self.classify(soil=1160), 1160)
        self.assertEqual(self.classify(kind=5), 0)
        self.assertEqual(self.classify(height=4100), 0)
        self.visits[25][1] = -50
        self.assertEqual(self.classify(), 0)

    def test_late_cloud_is_skipped_and_no_data_is_never_water_evidence(self):
        baseline = self.classify()
        self.visits[25][0] = 9
        self.visits[25][1] = 20
        self.visits[22][1] = -1000
        self.assertEqual(self.classify(), baseline)
        self.visits[15][0] = 3
        self.assertEqual(self.classify(), 0)

    def test_newest_two_valid_material_observations(self):
        self.visits[25][3] = 2400
        self.visits[22][3] = 2200
        expected = self.classify()
        self.visits[15][3] = 800
        self.visits[10][3] = 800
        self.assertEqual(self.classify(), expected)
        self.visits[25][0] = 8
        self.assertNotEqual(self.classify(), expected)
        self.visits[15][3] = self.visits[10][3] = -20
        self.assertEqual(self.classify(), 0)

    def test_dim_land_needs_swir_and_shade_cannot_supply_color(self):
        for band in self.visits.values():
            band[1:4, 0] = 900, 620, 700
        self.assertGreater(self.classify(), 0)
        self.visits[15][4] = 10
        self.assertEqual(self.classify(), 0)
        self.visits[15][4] = 1800
        for band in self.visits.values():
            band[0] = 2
        self.assertEqual(self.classify(height=3550), 0)
        self.assertEqual(self.classify(soil=1160), 0)
        self.assertEqual(self.classify(height=3550, soil=1160), 1160)

    def test_floating_and_isolated_returns(self):
        water = np.ones((13, 13), bool)
        water[0] = False
        dry, keep = np.zeros_like(water), np.zeros_like(water)
        dry[1, 2] = dry[4, 2] = True
        dry[7:10, 2:5] = dry[7:10, 8:11] = True
        keep[8, 11] = True
        chosen = mead.supported(dry, water, keep)
        self.assertTrue(chosen[1, 2] and chosen[8, 2])
        self.assertFalse(chosen[4, 2] or chosen[8, 9])
        self.assertFalse((chosen & ~dry).any())

    def test_dock_windows_and_retired_decks(self):
        keep = mead.protected((mead.STOP - mead.ROW, RELIEF[1] - mead.COL))
        self.assertEqual(keep.sum(), 5239)
        for x, y in [(13341, -4398), (13529, -4417), (13543, -4436),
                     (13545, -4417), (11738, -7771), (11842, -7809)]:
            for dy in range(5):
                self.assertTrue(keep[sample_grid(x, y + dy)])
        for x, y in [(13282, -4533), (13304, -4425), (13312, -4528), (13427, -4440)]:
            self.assertTrue(keep[sample_grid(x, y)])
        self.assertFalse(keep[sample_grid(13244, -4410)])


class Encoding(unittest.TestCase):
    def setUp(self):
        self.cut = np.full((2, 42), 3296 | 7 << 16, "<u4")
        self.cut[0, 10] |= 583 << 20
        self.result = np.zeros_like(self.cut, "<u2")
        self.result[0, 2:] = 1160
        self.result[0, 10] = 583
        self.result[1, 0] = 132
        self.payload = mead.encode(self.cut, self.result)

    def test_guarded_stride_split_runs_and_fill_order(self):
        magic, runs, changed, fills, a, b, c = struct.unpack_from("<4s6I", self.payload)
        self.assertEqual((magic, runs, changed, fills), (b"LMD1", 3, 41, 40))
        start = mead.ROW * 8195 + mead.COL
        self.assertEqual((a, b, c), ((31 << 27) | (start + 2), (7 << 27) | (start + 34), start + 8195))
        np.testing.assert_array_equal(mead.decode(self.cut, self.payload), self.result)

    def test_truncated_bad_run_bad_code_or_unexpected_land_rejected(self):
        data = self.payload
        for broken in (data[:10], data[:-1], data + b"x", b"???!" + data[4:],
                       data[:16] + bytes(4) + data[20:], data[:-2] + bytes(2),
                       data[:20] + data[16:20] + data[24:]):
            with self.assertRaises(ValueError):
                mead.decode(self.cut, broken)
        self.cut[1, 0] = 3296 | (5 << 16)
        with self.assertRaises(ValueError):
            mead.decode(self.cut, data)


@unittest.skipUnless(os.getenv("MEAD_CACHE") and os.getenv("MEAD_RIDGE"), "Local Sentinel and ridge inputs")
class Edition(unittest.TestCase):
    def test_december_harbors_launch_and_offshore_controls(self):
        cut = mead.survey(Path(os.environ["MEAD_RIDGE"]))
        codes = mead.classify(cut, mead.measurements(Path(os.environ["MEAD_CACHE"])))
        payload = mead.encode(cut, codes)
        self.assertEqual(hashlib.sha256(payload).hexdigest(), mead.MASK_SHA)
        np.testing.assert_array_equal(mead.decode(cut, payload), codes)
        self.assertFalse(codes[mead.protected(cut.shape)].any())
        # World controls are rounded to the nearest guarded survey knot.
        for x, y in [(12200, -4250), (13244, -4410), (11800, -7870), (11460, -7680)]:
            self.assertGreater(codes[sample_grid(x, y)], 0)
        for x, y in [(12400, -4486), (13244, -4420), (12916, -4464),
                     (11840, -7760), (11896, -7836), (11736, -7784)]:
            at = sample_grid(x, y)
            self.assertEqual((cut[at] >> 16) & 15, 7)
            self.assertEqual(codes[at], 0)
        i, j = sample_grid(12000, -4480)
        area = np.s_[i:i + 215, j:j + 413]
        high = ((cut[area] >> 16) & 15 == 7) & ((cut[area] & 65535) > 3400)
        self.assertEqual(high.sum(), 13060)
        self.assertTrue(np.all(codes[area][high]))


if __name__ == "__main__":
    unittest.main()
