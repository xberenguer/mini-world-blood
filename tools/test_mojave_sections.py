"""Offline tests for the USGS transport, survey joins and source sweep."""
from hashlib import sha256
from pathlib import Path
from tempfile import TemporaryDirectory
import unittest
from unittest.mock import patch
import zlib

import numpy as np
from numpy.testing import assert_array_equal

import check_mojave_sections as check
import mojave_sections as stage
import stage_mojave_sections as sweep


class Plane:
    """A signed plane with a repeating, deterministic void line."""
    def surface(self, i, j):
        q = np.arange(stage.DIM)
        x = stage.CELLS*i+q
        y = stage.CELLS*j+q
        z = (x[None, :]-2*y[:, None]).astype('<i2')
        z[:, x % 303 == 0] = -32768
        return z


class Coverage(unittest.TestCase):
    def test_whole_area_without_road_selection(self):
        keys = [key for rect in stage.grid() for key in stage.members(rect)]
        self.assertEqual(len(keys), 1920)
        self.assertEqual(len(set(keys)), 1920)
        self.assertEqual(stage.name(stage.grid()[-1]), 'mojave-44-38-4x2.mjz')
        self.assertEqual(stage.shape(stage.grid()[0]), (1696, 3296))
        for rect in ((0, 0, 0, 0), (0, 0, 5, 2), (0, 0, 4, 3), (45, 39, 4, 1), (0, -1, 1, 1)):
            with self.assertRaises(ValueError):
                stage.members(rect)

    def test_missing_height_centres_sample_water_unknown_and_nonwater_separately(self):
        def read(e, n):
            assert_array_equal(e, [496005, 496025, 496015])
            assert_array_equal(n, [4023995, 4023995, 4023985])
            return np.array([80, 0, 60], dtype='u1')
        data = np.array([[-32768, -1, -32768], [104, -32768, 0]], dtype='<i2')
        self.assertEqual(check.voids((22, 1), data, read), (1, 1, 1))
        self.assertEqual(check.voids((22, 1), np.zeros_like(data), None), (0, 0, 0))

    def test_partial_cache_uses_only_registered_bytes(self):
        key = stage.name(stage.grid()[0])
        peer = stage.name(stage.grid()[1])
        row = (230, 'a'*64, 137, 184, 'f'*64, 100, -78, 576)
        known = {key: row, peer: row}
        text, pins = check.release(known)
        check.compare(known, text, pins, False)
        check.compare({key: row}, text, pins, True)
        with self.assertRaises(ValueError):
            check.compare({key: row}, text, pins, False)
        with self.assertRaises(ValueError):
            check.compare({key: (231, *row[1:])}, text, pins, True)

    def test_edition_stays_bound_to_the_pinned_manifest(self):
        manifest = sweep.source.sheets.MANIFEST.read_bytes()
        self.assertEqual(sha256(manifest).hexdigest(), stage.VERSION)

    def test_merge_and_recover_shared_borders(self):
        rect = 20, 4, 2, 2
        terrain = Plane()
        z = stage.mosaic(terrain, rect)
        restored = stage.unpack(stage.section(z, rect), rect)
        for key, page in stage.pages(restored, rect):
            assert_array_equal(page, terrain.surface(*key))

    def test_distinct_interior_borders_rejected_before_compression(self):
        class Fault:
            def surface(self, i, j):
                return np.full((stage.DIM, stage.DIM), i+j, '<i2')
        for w, h in [(2, 1), (1, 2)]:
            with self.assertRaisesRegex(ValueError, 'halo mismatch'):
                stage.mosaic(Fault(), (1, 1, w, h))

    def test_mismatched_exterior_borders_rejected_during_audit(self):
        with TemporaryDirectory() as tmp:
            folder = Path(tmp)
            a, b = (0, 0, 1, 1), (1, 0, 1, 1)
            for rect in [a, b]:
                z = np.full(stage.shape(rect), rect[0], '<i2')
                (folder/stage.name(rect)).write_bytes(stage.section(z, rect))
            with patch.object(check, 'grid', return_value=[a, b]):
                with self.assertRaisesRegex(ValueError, 'height mismatch'):
                    check.inventory(folder)

    def test_sampling_schedule_reads_once_and_retires_after_the_last_use(self):
        a, b, c = [('n36w116', i, i, str(i)) for i in range(1, 4)]
        jobs = [('one', [a, b]), ('two', [b, c]), ('three', [a])]
        self.assertEqual(list(stage.schedule(jobs)),
                         [('one', [a, b], [], 3), ('two', [c], [b, c], 6), ('three', [], [a], 1)])

    def test_missing_or_broken_source_never_replaces_a_user_cache(self):
        with TemporaryDirectory() as cache, TemporaryDirectory() as tmp:
            root = Path(cache)
            session = sweep.Sweep(root, root, None, False, Path(tmp))
            key = ('n37w117', 0, 4, sha256(b'good').hexdigest())
            with self.assertRaisesRegex(ValueError, 'missing range'):
                session.fetch(key)
            f = sweep.filename(root, key)
            f.write_bytes(b'bad!')
            with self.assertRaisesRegex(ValueError, 'revision'):
                session.fetch(key)
            self.assertEqual(f.read_bytes(), b'bad!')
            self.assertFalse(any(Path(tmp).iterdir()))


class Codec(unittest.TestCase):
    def setUp(self):
        self.rect = (2, 0, 1, 1)
        self.z = np.arange(stage.DIM**2, dtype='<i2').reshape(stage.shape(self.rect))
        self.raw = stage.section(self.z, self.rect)

    def test_exact_wrap_signed_and_void_all_65536_patterns(self):
        assert_array_equal(stage.unpack(self.raw, self.rect), self.z)

    def test_corrupt_address_data_and_trailing_bytes_fail(self):
        for offset in [0, 4, 20, 24, 28, 32, 68, -1]:
            raw = bytearray(self.raw)
            raw[offset] ^= 1
            with self.assertRaises(ValueError):
                stage.unpack(raw, self.rect)
        for raw in [self.raw[:63], self.raw[:-1], self.raw+b'x', self.raw+self.raw]:
            with self.assertRaises(ValueError):
                stage.unpack(raw, self.rect)
        with self.assertRaises(ValueError):
            stage.unpack(self.raw, (0, 0, 1, 1))

    def test_inflated_size_is_bounded_even_for_valid_zlib(self):
        for off in [-1, 1, 1024]:
            stream = self.raw[:64]+zlib.compress(bytes(self.z.nbytes+off))
            with self.assertRaisesRegex(ValueError, 'unexpected section extent'):
                stage.unpack(stream, self.rect)

    def test_same_stage_needs_stable_source_hash_and_correct_grid(self):
        header = stage.HEADER.unpack_from(self.raw)
        self.assertEqual(header[-1], sha256(self.z.tobytes()).digest())
        self.assertEqual(header[-2], stage.wide.CRC)
        with self.assertRaises(ValueError):
            stage.section(self.z[1:], self.rect)
        with self.assertRaises(ValueError):
            stage.section(self.z.view('<u2'), self.rect)


if __name__ == '__main__':
    unittest.main()
