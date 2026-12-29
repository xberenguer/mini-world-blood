"""Synthetic appearance, ordering and independent release checks."""
from contextlib import redirect_stdout
import gzip
import hashlib
import io
from pathlib import Path
import tempfile
import unittest
from unittest.mock import patch
from urllib.parse import parse_qs, urlsplit

import numpy as np
import shapely as sh

from tools.terrain import check_roof_colors as check, east_naip, lots
from tools.terrain import roof_colors as colors, roof_source, roof_tones as tones


def patch_image():
    image = np.empty((72, 72, 4), dtype="u1")
    image[:] = (110, 117, 120, 123)
    image[23:47, 23:47] = (*tones.RGB[10], 178)
    return image


def classify(image, shift=(0, 0)):
    site = sh.box(22.5, 22.5, 46.5, 46.5)
    shapes = np.array([site, sh.reverse(site)])
    offsets = np.tile(shift, (2, 1))
    return tones.classify(image, tones.unobstructed(image), shapes, 1.8, offsets)


class Observation(unittest.TestCase):
    def test_nonzero_codes_and_nearest_distance(self):
        ids, distance = tones.closest(tones.RGB[1:])
        np.testing.assert_array_equal(ids, np.arange(1, 16))
        self.assertFalse(distance.any())
        self.assertTrue(tones.closest(np.array([[0, 0, 0]]))[1][0] > 27)

    def test_stable_interior_with_either_vertex_order(self):
        reason, rgb, code = classify(patch_image())
        np.testing.assert_array_equal(reason, [7, 7])
        np.testing.assert_array_equal(rgb, np.tile(tones.RGB[10], (2, 1)))
        np.testing.assert_array_equal(code, [10, 10])

    def test_homogeneous_lot_and_displaced_footprint(self):
        image = patch_image()
        self.assertFalse(classify(image, shift=(8, 5))[2].any())
        image[:] = (*tones.RGB[10], 188)
        reason, _, code = classify(image)
        self.assertTrue(np.all(reason == 5))
        self.assertFalse(code.any())

    def test_unstable_and_unrepresentable_color(self):
        image = patch_image()
        image[23:47, 23:35] = (125, 125, 123, 132)
        self.assertTrue(np.all(classify(image)[0] == 4))
        image[23:47, 23:47] = (250, 72, 51, 100)
        self.assertTrue(np.all(classify(image)[0] == 6))

    def test_foliage_water_shadow_clipping_and_unavailable(self):
        for color in ((82, 125, 65, 198), (66, 167, 192, 18), (52, 47, 48, 32),
                      (255, 232, 212, 240), (0, 0, 0, 0)):
            image = patch_image()
            image[23:47, 23:47] = color
            self.assertTrue(np.all(classify(image)[0] == 3))
            self.assertFalse(classify(image)[2].any())

    def test_no_wraparound_near_image_edges(self):
        for translation in ((-23, 0), (0, -23), (25, 0), (0, 25)):
            with self.assertRaises(ValueError):
                classify(patch_image(), translation)

    def test_independent_controls_and_agreement(self):
        sites = np.array([sh.box(x, 20, x + 10, 31) for x in range(4)])
        with patch.object(tones.east_edges, "registration", side_effect=[(1, 0), (0, 0)]) as registration:
            result = tones.alignment(None, sites, .9)
            np.testing.assert_array_equal(result[:, 0], [1, 0, 1, 0])
            np.testing.assert_array_equal(registration.call_args_list[0].args[1], sites[1::2])
            np.testing.assert_array_equal(registration.call_args_list[1].args[1], sites[::2])
        for shifts in ((None, (0, 0)), ((-1, 1), (1, 1)), ((4, 0), (4, 0))):
            with patch.object(tones.east_edges, "registration", side_effect=shifts):
                self.assertIsNone(tones.alignment(None, sites, 1.8))

    def test_scale_specific_offset_and_url(self):
        key = (126218, 668739, 3989784, 810, 810)
        for dm, width in ((9, 729), (18, 1458)):
            raw = east_naip.url(key, False, step=dm / 10)
            q = parse_qs(urlsplit(raw).query)
            self.assertEqual(q["bbox"], [f"668739.00,3989784.00,{668739+width}.00,{3989784+width}.00"])
            self.assertEqual(q["bandIds"], ["3"])
            xy = sh.Point(key[1] + dm / 20, key[2] + width - dm / 20)
            self.assertTrue(tones.position(xy, key, dm / 10).equals(sh.Point(0, 0)))

    def test_conflict_fallback_and_fine_scale_priority(self):
        state = colors.Review(3)
        state.observe(9, np.array([0, 1]), np.array([7, 5]),
                      np.array([[168, 168, 150], [150, 150, 150]]), np.array([3, 0]))
        state.observe(18, np.array([0, 1, 2]), np.array([7, 7, 7]),
                      np.array([[135, 145, 133], [150, 150, 150], [218, 195, 181]]), np.array([2, 3, 10]))
        state.finish()
        np.testing.assert_array_equal(state.code, [0, 0, 10])
        np.testing.assert_array_equal(state.status, [8, 5, 7])
        with self.assertRaises(ValueError):
            state.observe(9, np.array([2]), np.array([7]), np.array([[218, 195, 181]]), np.array([10]))


class Registration(unittest.TestCase):
    def test_exact_order_across_rows_and_sections(self):
        rings = np.array([sh.box(260, 252, 264, 259), sh.box(254, 255, 259, 258)])
        with redirect_stdout(io.StringIO()):
            raw = lots.encode(rings)
        owners = colors.owners(rings, raw)
        np.testing.assert_array_equal(owners, [1, 0, 0, 0, 0, 1, 1, 0, 0, 0])
        self.assertEqual(colors.pack(np.array([12, 4])[owners]), bytes.fromhex("c4 cc 4c c4 cc"))
        broken = bytearray(raw)
        broken[-6] += 1
        with self.assertRaises(ValueError):
            colors.owners(rings, broken)

    def test_low_nibble_first_and_zero_padding(self):
        self.assertEqual(colors.pack(np.array([1, 2, 15])), b"\x21\x0f")
        self.assertEqual(colors.pack(np.array([0, 13])), b"\xd0")
        self.assertEqual(check.classes(b"\x21\x0f", 3)[0], 0)
        for v in ([16], [-1, 0], [1.5], [[5, 6]]):
            with self.assertRaises(ValueError):
                colors.pack(np.asarray(v))
        for raw in (b"\x21", b"\x21\xff", b"\x21\x0f\0"):
            with self.assertRaises(ValueError):
                check.classes(raw, 3)

    def test_standalone_header_and_count_checks(self):
        self.assertEqual(check.HEADER.size, 64)
        self.assertEqual(check.crc32c(b"123456789"), 0xe3069283)
        meta = (*check.PREFIX, 0, 0, *check.SHAPES, 0, 0)
        raw = bytearray(check.VRC[0])
        check.HEADER.pack_into(raw, 0, *meta)
        with redirect_stdout(io.StringIO()):
            check.inspect(raw, (0, 0), (0, 0))
        for loc in (0, 24, 64, 569921, len(raw) - 1):
            bad = raw.copy()
            bad[loc] = 0xff
            with self.assertRaises(ValueError), redirect_stdout(io.StringIO()):
                check.inspect(bad, (0, 0), (0, 0))

    def test_digest_and_bounded_decompression(self):
        data = bytes(range(128))
        pin = len(data), hashlib.sha256(data).hexdigest()
        with tempfile.TemporaryDirectory() as folder:
            path = Path(folder) / "pack"
            for raw in (data, gzip.compress(data)):
                path.write_bytes(raw)
                self.assertEqual(check.read(path, pin), data)
            for raw in (data[::-1], data[:-1], gzip.compress(bytes(20000))):
                path.write_bytes(raw)
                with self.assertRaises(ValueError):
                    check.read(path, pin)

    def test_registered_observation_count(self):
        rows = list(roof_source.windows())
        self.assertEqual([q[0] for q in rows], [9] * 5 + [18] * 47)
        self.assertEqual(sum(k[3] * k[4] for _, k, _ in rows), 94830308)
        self.assertEqual(sum(n for _, _, pins in rows for n, _ in pins), 278670919)

    def test_changed_observation_manifest(self):
        with tempfile.TemporaryDirectory() as folder:
            path = Path(folder) / "manifest"
            path.write_text("# changed\n")
            with patch.object(roof_source, "INVENTORY", path):
                with self.assertRaises(ValueError):
                    list(roof_source.windows())


if __name__ == "__main__":
    unittest.main()
