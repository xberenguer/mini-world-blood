"""Offline MJL1 checks. All fields are synthetic and independent of the atlas."""
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

import numpy as np

import pack_mojave_cover as m


class Cover(unittest.TestCase):
    def setUp(self):
        self.shape = 24, 48
        self.dry = np.zeros(self.shape, "f4")
        self.valid = np.ones(self.shape, bool)
        self.bands = np.full((4, *self.shape), 1600, "f4")

    def test_flat_unchanged_and_ramp_removed_at_interior(self):
        codes = m.measurements(self.dry, self.valid, self.bands, self.dry)
        self.assertFalse(codes.any())
        y, x = np.indices(self.shape)
        self.bands[:] = 400+130*x+90*y
        out = m.measurements(self.dry, self.valid, self.bands, self.dry)
        self.assertFalse(out[2:-2, 2:-2].any())
        m.counts(out)

    def test_slope_and_class_restrictions(self):
        # A high near-infrared difference on bare ground cannot imply foliage.
        self.bands[3, :, ::2] = 4300
        self.assertFalse(m.measurements(self.dry, self.valid, self.bands, self.dry).any())
        self.bands[:3, :, ::2] = 2000
        self.bands[:3, :, 1::2] = 900
        out = m.measurements(self.dry, self.valid, self.bands, self.dry)
        self.assertTrue(np.all(out[:, ::2] == 3))
        self.assertTrue(np.all(out[:, 1::2] == 6))
        shade = m.measurements(self.dry, self.valid, self.bands, self.dry+.22)
        self.assertFalse(shade.any())
        self.valid[3, 5] = False
        out = m.measurements(self.dry, self.valid, self.bands, self.dry)
        self.assertEqual(m.counts(out)[15], 4)
        self.assertTrue(np.all(out[2:4, 4:6] == 15))

    def test_greenness_supported_without_fixed_shade(self):
        cover = self.dry.copy()
        cover[:, ::2] = 1.
        self.bands[3, :, ::2] = 3100
        codes = m.measurements(cover, self.valid, self.bands, self.dry+.5)
        self.assertTrue(np.all(codes[:, ::2] == 10))
        self.assertTrue(np.all(codes[:, 1::2] == 14))
        m.counts(codes)

    def test_compare_all_diagonals_and_reject_weak_pair(self):
        light = np.array([[1, 2], [-2, -1]], "f4")
        leaf = np.zeros_like(light)
        valid = np.ones_like(light, bool)
        self.assertEqual(m.balanced(light, leaf, valid).tolist(), [[1, 2], [5, 4]])
        light[1, 0] = -.2
        self.assertEqual((m.balanced(light, leaf, valid) != 0).sum(), 2)
        with self.assertRaises(ValueError):
            m.balanced(light[:1], leaf, valid)

    def test_tiled_and_continuous_processing_identical(self):
        rng = np.random.default_rng(2021)
        field = rng.random(self.shape, dtype="f4")
        valid = rng.random(self.shape) > .05
        bands = rng.integers(600, 4300, size=self.bands.shape).astype("f4")
        words = np.zeros((12, 24), "u2")
        words[0, :5] = [4, 6, 7, 15, 65535]
        elevation = np.cumsum(rng.normal(size=words.shape), 0).astype("f4")*6

        def canopy(_, x, r, y, b):
            return field[y:b, x:r], valid[y:b, x:r], np.full((b-y, r-x), 9, "u1")

        def optics(_, x, r, y, b):
            return bands[:, y:b, x:r], np.ones((b-y, r-x), bool)

        def rows(y, end):
            packed, count = m.strip(None, lambda ix: elevation[ix], words, None, y, end)
            self.assertEqual(count, 9*(end-y)*48)
            return m.unpack(np.frombuffer(packed, "u1").reshape(end-y, 24))

        with patch.multiple(m, WIDTH=48, HEIGHT=24, CHUNK=48, canopy=canopy, optics=optics):
            all_at_once = rows(0, 24)
            with patch.object(m, "CHUNK", 12):
                by_page = np.concatenate([rows(0, 8), rows(8, 16), rows(16, 24)])
            with self.assertRaises(ValueError):
                rows(1, 9)
        self.assertTrue(np.array_equal(all_at_once, by_page))
        self.assertTrue(np.all(by_page[:2, :10] == 15))
        m.counts(by_page)

    def test_packing_and_conservation(self):
        words = np.array([[0x41, 0xff], [0x7b, 0xff]], "u1")
        codes = m.unpack(words)
        self.assertEqual(codes.tolist(), [[1, 4, 15, 15], [11, 7, 15, 15]])
        self.assertEqual(m.counts(codes)[15], 4)
        for bad in (5, 15):
            codes[0, 1] = bad
            with self.assertRaises(ValueError):
                m.counts(codes)
        self.assertEqual(len(m.HEADER), 64)
        self.assertEqual(len(m.FOOTER), 16)
        self.assertEqual(m.SIZE, 98304080)
        self.assertNotEqual(m.SIZE, m.parent.SIZE)
        with self.assertRaises(ValueError):
            m.verify(m.HEADER+m.FOOTER)

    def test_input_pins_and_rolling_window(self):
        headers, pages = m.inventory()
        self.assertEqual(sum(spec[1] for spec in pages.values()), 1848049009)
        self.assertEqual(set(k for k, _ in pages), set(headers))
        spans = {item: m.tile_rows(*item) for item in pages}
        seen = set()
        for y in range(0, m.HEIGHT, m.STRIP):
            current = {key for key, (s, n) in spans.items()
                       if n >= 4032000-(y+m.STRIP)*m.STEP and s <= 4032000-y*m.STEP}
            self.assertLess(sum(pages[key][1] for key in current), 220*1024*1024)
            seen.update(current)
        self.assertEqual(seen, set(pages))

    def test_no_implicit_fetch_or_following_links(self):
        raw = b"survey"
        entry = (0, len(raw), m.sha256(raw).hexdigest())
        with tempfile.TemporaryDirectory() as folder, patch.object(m, "urlopen") as fetch:
            cache = Path(folder)
            source = cache/"N34W116-0-6.bin"
            with self.assertRaises(ValueError):
                m.checked_range("N34W116", entry, cache, cache, False)
            source.write_bytes(raw)
            self.assertEqual(m.checked_range("N34W116", entry, cache, cache, False), source)
            source.write_bytes(b"change")
            with self.assertRaises(ValueError):
                m.checked_range("N34W116", entry, cache, cache, True)
            ref = cache/"valid"
            ref.write_bytes(raw)
            source.unlink()
            source.symlink_to(ref)
            with self.assertRaises(ValueError):
                m.checked_range("N34W116", entry, cache, cache, True)
            fetch.assert_not_called()


if __name__ == "__main__":
    unittest.main()
