"""Synthetic ground, colors and binary lookup checks for VPM1."""
import struct
import unittest
from unittest.mock import patch

import numpy as np

from tools.terrain import check_pavement as check, inner_source, pavement
from tools.terrain import pavement_mask as mask, pavement_tones as tones


def encode(points):
    ordered = sorted(((y - check.TOP) * check.WIDTH + (x - check.LEFT), tone)
                     for x, y, tone in points)
    return pavement.encode(np.array([k for k, _ in ordered], "i4"),
                           np.array([tone for _, tone in ordered], "u1"))


class Daylight(unittest.TestCase):
    def test_every_sheet_including_each_western_cut(self):
        grid = np.zeros((76, 174), "u1")
        self.assertEqual(len(list(mask.cuts())), 13)
        for _, _, x, y, w, h in mask.cuts():
            u, v = x - check.LEFT, y - check.TOP
            self.assertFalse(any(n % 64 for n in (u, v, w, h)))
            grid[v // 64:(v + h) // 64, u // 64:(u + w) // 64] += 1
        self.assertTrue(np.all(grid == 1))

    def test_day_grades_and_grain_are_exact(self):
        tags = np.arange(1, 40, dtype="u1")
        self.assertEqual(len(np.unique(mask.PACKED[1:])), 39)
        self.assertTrue(mask.keep(tags, 1, True, mask.PACKED[tags], 0)[1].all())
        for delta in (-65536, -256, -1, 1, 256, 65536):
            self.assertFalse(mask.keep(tags, 1, True, mask.PACKED[tags] + delta, 0)[1].any())

    def test_reject_bright_pale_and_unrelated_surfaces(self):
        for rgb in (0xffffff, 0xf2cd64, 0xe1be86, 0xcebaad, 0xd3b6a0, 0xd8bda2, 0xb2b2b2, 0x303030):
            self.assertFalse(mask.keep(np.uint8(7), 1, True, rgb, 0)[1])
        # A matching day color alone cannot qualify a tap.
        for flags in (0, 3, 5, 9, 17, 33, 129, 255):
            self.assertFalse(mask.keep(np.uint8(7), flags, True, mask.PACKED[7], 0)[1])

    def test_raised_surface_metadata_and_shade(self):
        for tag, flag, sky, data, passed in (
                (7, 1, True, 0, True), (7, 65, True, 0, True), (135, 1, True, 0, True),
                (0, 1, True, 0, False), (71, 1, True, 0, False), (7, 1, False, 0, False),
                (7, 1, True, 1, False), (135, 33, True, 0, False)):
            self.assertEqual(mask.keep(np.uint8(tag), flag, sky, mask.PACKED[7], data)[1], passed)

    def test_only_matching_prior_inside_cut_can_be_unshaded(self):
        old = np.array([3, 5, 8, 2])
        patch = (np.array([-4, -3, -1, 0, 1, 2]), np.full(6, 7),
                 np.array([3, 3, 9, 5, 8, 2]), np.arange(100, 106))
        fixed = mask.clear_day(np.array([0, 3, 4, 8]), old, patch, -3, 7, 5, 2)
        np.testing.assert_array_equal(fixed, [True, True, True, False])
        np.testing.assert_array_equal(old, [101, 103, 104, 2])

    def test_stale_daylight_survives(self):
        old = np.array([15, 17])
        patch = tuple(np.array(p) for p in ([0, 1], [0, 0], [14, 19], [100, 110]))
        self.assertFalse(mask.clear_day(np.arange(2), old, patch, 0, 0, 2, 1).any())
        np.testing.assert_array_equal(old, [15, 17])


class Evidence(unittest.TestCase):
    def test_pinned_withheld_control(self):
        windows = inner_source.windows()
        self.assertEqual(len(windows), 214)
        self.assertIn(tones.WITHHELD, windows)

    def test_unambiguous_registration(self):
        field = np.zeros((220, 220), bool)
        x, y = (a.ravel() for a in np.mgrid[18:200:17, 18:200:17])
        field[y - 2, x + 1] = True
        self.assertEqual(tones.alignment(field, x, y), (1, -2))
        self.assertIsNone(tones.alignment(field, x[:99], y[:99]))
        self.assertIsNone(tones.alignment(np.ones_like(field), x, y))
        self.assertIsNone(tones.alignment(field, x - 3, y))
        with self.assertRaises(ValueError):
            tones.alignment(field, x - 18, y)

    def test_two_spatial_groups_reject_disagreement(self):
        a = np.arange(4)
        groups = a % 2
        with patch.object(tones, "alignment", side_effect=[(1, 0), (0, 0)]) as fit:
            x, _ = tones.offsets(None, a, a, groups)
            np.testing.assert_array_equal(x, [1, 0, 1, 0])
            np.testing.assert_array_equal(fit.call_args_list[0].args[1], [1, 3])
        for phases in ((None, (0, 1)), ((2, 0), (0, 0))):
            with patch.object(tones, "alignment", side_effect=phases):
                self.assertIsNone(tones.offsets(None, a, a, groups))

    def test_complete_margin_and_half_open_window(self):
        key = (1, 1000, 1000, 60, 60)
        x = np.array([12599, 12600, 41399, 41400, 27000, 27000])
        y = np.array([27000, 12600, 41399, 27000, 41400, 12599])
        pts = np.column_stack((1000000 + x, 1054000 - y))
        order = np.argsort(x)
        ids, u, v = tones.window(pts, key, order, pts[order, 0])
        np.testing.assert_array_equal(ids, [1, 2])
        np.testing.assert_array_equal(u, [14, 45])
        np.testing.assert_array_equal(v, [14, 45])

    def test_clouds_water_vegetation_dark_warm_and_lanes(self):
        for rgb in ((255, 255, 255, 240), (80, 120, 140, 25), (117, 120, 104, 227),
                    (44, 51, 58, 60), (191, 145, 105, 100), (208, 208, 208, 200)):
            image = np.full((12, 12, 4), rgb, dtype="u1")
            self.assertFalse(tones.neutral(image)[0].any())

    def test_consistent_medians_and_displaced_controls(self):
        image = np.full((12, 12, 4), (116, 120, 116, 112), dtype="u1")
        good, light = tones.neutral(image)
        x = np.array([5])
        _, _, stable, values, rgb = tones.stable(good, light, x, x, image)
        self.assertTrue(stable[0])
        self.assertEqual(values[0], 118)
        np.testing.assert_array_equal(rgb[0], [116, 120, 116])
        good[:, 3] = good[:, 7] = False
        _, clean, stable, _, _ = tones.stable(good, light, x, x)
        self.assertTrue(clean[0])
        self.assertFalse(stable[0])
        with self.assertRaises(ValueError):
            tones.sample(good, light, x - 5, x)

    def test_thresholds_and_consensus(self):
        y = np.array([0, 71, 72, 104, 105, 134, 135, 180, 181], "u1")
        np.testing.assert_array_equal(tones.classes(y), [0, 0, 1, 1, 2, 2, 3, 3, 0])
        s = tones.Study(np.arange(5))
        for values in ([104, 111, 120, 155], [105, 118, 133, 143], [104, 119, 132, 149]):
            s.observe(np.arange(4), np.array(values), np.zeros((4, 3), "u1"))
        np.testing.assert_array_equal(s.consensus(), [0, 111, 0, 155, 0])

    def test_no_isolated_or_wrapped_pairs(self):
        for ids, valid in (([2, 3], False), ([0, 4], True), ([2, 5], True)):
            code, _, _ = tones.coherent(np.array(ids), np.array([89, 93]), (3, 3))
            self.assertEqual(code.tolist(), [1, 1] if valid else [0, 0])
        code, sharp, isolated = tones.coherent(np.arange(4), np.array([90, 91, 155, 157]), (1, 4))
        self.assertEqual((sharp, isolated), (2, 2))
        self.assertFalse(code.any())


class Directory(unittest.TestCase):
    def setUp(self):
        self.points = [(-6243, -1664, 1), (-6242, -1664, 2), (-6236, -1657, 3),
                       (-6180, -1601, 1), (-6179, -1600, 3), (4892, 3199, 2)]
        self.raw = encode(self.points)

    def test_corners_all_class_masks_and_cursor(self):
        self.assertEqual(check.HEADER.unpack_from(self.raw)[10:], (3, 6, 6, 2, 2, 2))
        for x, y, code in self.points:
            self.assertEqual(check.lookup(self.raw, x, y), code)
        for x, y in ((-6244, -1664), (-6243, -1665), (4893, 3199), (4892, 3200),
                     (2500, 500), (-6241, -1664), (-6190, -1601)):
            self.assertEqual(check.lookup(self.raw, x, y), 0)
        first = struct.unpack_from("<7Q", self.raw, check.START)
        self.assertEqual(first, (1 | 1 << 63, 1, 1, 1, 1 << 63, 2, 1 << 63))

    def test_seam_coordinates_on_each_plate(self):
        pts = [(x, y, 2) for x in (-6243, -3556, -3555, -868, -867, -100, -99, 3356, 3357, 4892)
               for y in (-1664, -1, 0, 831, 832, 1535, 1536, 3199)]
        raw = encode(pts)
        for x, y, code in pts:
            self.assertEqual(check.lookup(raw, x, y), code)

    def test_directory_gaps_aliases_and_malformed_records(self):
        for at, value, fmt in ((0, 0, "<I"), (36, check.START + 8, "<I"),
                               (40, 99, "<I"), (52, 0, "<I"),
                               (64, 0, "<I"), (64, check.START + 1, "<I"),
                               (68, check.START, "<I"), (check.START + 24, 0, "<Q"),
                               (check.START + 40, 1, "<Q")):
            data = bytearray(self.raw)
            struct.pack_into(fmt, data, at, value)
            with self.assertRaises(ValueError):
                list(check.read_masks(data))
        for data in (b"", self.raw[:-1], self.raw + bytes(8)):
            with self.assertRaises(ValueError):
                list(check.read_masks(data))

    def test_incompatible_sites_and_sensitive_windows(self):
        for x, y in ((0, 0), (1841, 160), (800, -450), (4050, 2581), (-2660, -993), (-6242, 694)):
            with self.assertRaises(ValueError):
                check.inspect(encode([(x, y, 1)]))
        with self.assertRaises(ValueError):
            check.inspect(self.raw, b"\0")

    def test_input_order_codes_and_bounds(self):
        for index, value in (([2, 1], [2, 1]), ([2, 2], [1, 2]), ([-1], [1]),
                             ([check.WIDTH * check.HEIGHT], [1]), ([8], [4])):
            with self.assertRaises(ValueError):
                pavement.encode(np.array(index), np.array(value, "u1"))
        self.assertFalse(list(check.read_masks(encode([]))))

    def test_raised_bodies_remain_protected(self):
        row = bytes((0, 0, 2, 0, 6, 0, 0, 1))
        with patch.object(check.homes, "spans", return_value=[(0, -6241, -1650, row)]):
            grid = bytearray(15 * check.WIDTH)
            check.clear_houses(grid, b"")
            grid[12 * check.WIDTH + 3] = 1
            with self.assertRaises(ValueError):
                check.clear_houses(grid, b"")


if __name__ == "__main__":
    unittest.main()
