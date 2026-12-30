"""Offline MJT1 and coverage checks. Fixtures only, no maps or network."""
from hashlib import sha256
from pathlib import Path
import struct
from tempfile import TemporaryDirectory
import unittest
from unittest.mock import patch

import numpy as np
from numpy.testing import assert_array_equal

import check_mojave_pages as audit
import mojave_page_sources as sources
import pack_mojave_pages as pack


def flat(q=0):
    return np.full((pack.DIM, pack.DIM), q, '<i2')


class Plain:
    def surface(self, i, j):
        z = flat(-384)
        z[400, 400] = pack.wide.VOID
        return z


class Geometry(unittest.TestCase):
    def test_grid_addresses_cover_every_site_once(self):
        self.assertEqual(sources.origin(0, 0), (320000, 4032000))
        self.assertEqual(sources.origin(47, 39), (696000, 3720000))
        self.assertEqual(pack.COLS*pack.ROWS*pack.CELLS**2, 1_228_800_000)
        for key in [(-1, 0), (48, 0), (0, 40), (0, -1)]:
            with self.assertRaises(ValueError):
                sources.origin(*key)

    def test_transformed_join_at_degree_boundary(self):
        west, north = sources.grid(22, 1)
        self.assertLess(west[400, 447], -117)
        self.assertGreater(west[400, 448], -117)
        self.assertGreater(north[0, 400], north[1, 400])
        east, other = sources.grid(23, 1)
        assert_array_equal(west[:, -96:], east[:, :96])
        assert_array_equal(north[:, -96:], other[:, :96])

    def test_finer_survey_keeps_missing_owner_beyond_the_sheet_seam(self):
        lon = np.array([[-117.0004, -117.00015, -117., -116.99985, -116.9996]])
        lat = np.full_like(lon, 36.1)

        class TwoSheets:
            def header(self, name):
                return name

            def sample(self, layer, x, y):
                if layer == 'n37w118':
                    return np.full_like(x, -10)
                self_check = x == -117.
                return np.where(self_check, np.nan, 10.)

        with patch.object(sources, 'grid', return_value=(lon, lat)):
            q = sources.Session.surface(TwoSheets(), 22, 1)
            assert_array_equal(q, [[-40, -20, pack.wide.VOID, 20, 40]])

    def test_drive_grid_straddles_pages_without_double_counting(self):
        lookup = np.zeros((480, 576), '<u2')
        # Anchored 512 m sites. Choose one intersected by an 8 km join.
        lookup[0, 5] = 1
        lookup[100, 224] = 2
        measured = audit.drive_areas(lookup)
        self.assertEqual(measured.sum(), 2*512**2)
        self.assertEqual(np.count_nonzero(measured), 3)
        self.assertEqual(measured[33, 7], 512**2)

    def test_source_tile_edge_includes_both_interpolation_taps(self):
        layer = sources.Sheet.__new__(sources.Sheet)
        layer.west, layer.north, layer.dx, layer.dy = 0., 1000., 1., 1.
        layer.blocks = {0, 1, 22, 23}
        self.assertEqual(layer.needed(np.array([511.75]), np.array([488.25]))[-1], [0, 1, 22, 23])
        layer.blocks.remove(23)
        with self.assertRaisesRegex(ValueError, 'missing native'):
            layer.needed(np.array([511.75]), np.array([488.25]))

    def test_corrupt_replay_does_not_fetch_a_replacement(self):
        with TemporaryDirectory() as scratch:
            cache = Path(scratch)
            session = sources.Session(cache)
            name = 'n37w117'
            chunk = (name, 42, 4, sha256(b'good').hexdigest())
            path = cache/f'{name}-42-4.bin'
            with patch.object(sources.sheets, 'fetch') as fetch:
                with self.assertRaises(FileNotFoundError):
                    session.range_data(chunk)
                path.write_bytes(b'changed')
                with self.assertRaises(ValueError):
                    session.range_data(chunk)
                path.write_bytes(b'fail')
                with self.assertRaisesRegex(ValueError, 'revision'):
                    session.range_data(chunk)
                fetch.assert_not_called()


class Packing(unittest.TestCase):
    def test_codec_signed_flat_and_all_widths(self):
        z = flat(pack.wide.VOID)
        for width in range(17):
            z[7, width*8+7] = pack.wide.VOID+(1 << width)-1
        raw = pack.encode(z)
        first = np.frombuffer(raw, '<u4', count=18)
        assert_array_equal(np.diff(first), 2+8*np.arange(17))
        assert_array_equal(pack.decode(raw), z)
        for bad in (z[:-1], z.astype(np.uint16)):
            with self.assertRaises(ValueError):
                pack.encode(bad)

    def test_malformed_offsets_rejected(self):
        raw = bytearray(pack.encode(flat()))
        for k, bad in [(0, pack.START+2), (5, 0), (1, pack.START+3),
                       (1, pack.START+134), (pack.BLOCKS, len(raw)-2)]:
            damaged = raw.copy()
            struct.pack_into('<I', damaged, 4*k, bad)
            with self.assertRaises(ValueError):
                pack.decode(damaged)
        with self.assertRaises(ValueError):
            pack.decode(raw[:-1])

    def test_sparse_directory_and_signed_centre_count(self):
        with TemporaryDirectory() as scratch:
            path = Path(scratch)/'pages.bin'
            keys = [(0, 0), (1, 0), (0, 1), (47, 39)]
            stats = pack.assemble(Plain(), keys, path, pack.DEFAULT_LIMIT)
            self.assertEqual(stats, dict.fromkeys(keys, 639999))
            raw = path.read_bytes()
            self.assertEqual(pack.inventory(raw), stats)
            self.assertEqual(set(pack.directory(raw)), set(keys))
            for pos in (0, 4, 8, 52, 56, 64, 68, 84, pack.FIRST-4, len(raw)-1):
                broken = bytearray(raw)
                broken[pos] ^= 1
                with self.assertRaises(ValueError):
                    pack.inventory(broken)
            with self.assertRaises(ValueError):
                pack.assemble(Plain(), keys, path, pack.DEFAULT_LIMIT)
            self.assertEqual(path.read_bytes(), raw)

    def test_mismatched_halos_cannot_be_published(self):
        class Broken:
            def surface(self, i, j):
                return flat(i+2*j)
        with TemporaryDirectory() as scratch:
            path = Path(scratch)/'pages.bin'
            for key in [(0, 1), (1, 0)]:
                with self.assertRaisesRegex(ValueError, 'neighboring'):
                    pack.assemble(Broken(), [(0, 0), key], path, pack.DEFAULT_LIMIT)
                self.assertFalse(path.exists())

    def test_empty_size_and_hash_fail_before_exposure(self):
        with TemporaryDirectory() as scratch:
            path = Path(scratch)/'pages.bin'
            for keys, cap, pin in [([], 1, None), ([(0, 0)], 65536, None),
                                    ([(0, 0)], pack.DEFAULT_LIMIT, pack.PROOF_SHA)]:
                with self.assertRaises(ValueError):
                    pack.assemble(Plain(), keys, path, cap, pin)
                self.assertEqual(list(path.parent.iterdir()), [])


if __name__ == '__main__':
    unittest.main()
