"""Synthetic VLB1 extension checks. No city data or network required."""
from contextlib import redirect_stdout
import io
from pathlib import Path
import tempfile
import unittest
from unittest.mock import patch

import numpy as np
import shapely as sh

from tools.terrain import east_clearance as clear
from tools.terrain import lots, rim_audit, rim_blocks, rim_clearance as rim, rim_mask, rim_source


def encode(shapes, h):
    with redirect_stdout(io.StringIO()):
        return clear.encode(np.asarray(shapes), np.asarray(h, dtype=int))


class Survey(unittest.TestCase):
    def test_identity_and_order_survive_interleaved_rows(self):
        a = sh.box(20, 25, 24, 29)
        b = sh.box(27, 24, 32, 30)
        prior = encode([a], [7])[1]
        data = encode([a, b], [7, 3])[1]
        rim_blocks.extension(prior, data)
        with self.assertRaises(ValueError):
            rim_blocks.extension(prior, encode([a, b], [6, 3])[1])

    def test_same_local_record_in_another_tile_fails(self):
        prior = encode([sh.box(10, 32, 14, 36)], [5])[1]
        shifted = bytearray(prior)
        index = np.frombuffer(shifted, "<u4", 10753, 32)
        index[1] = 0
        with self.assertRaises(ValueError):
            rim_blocks.extension(prior, shifted)

    def test_budget_and_magic(self):
        with self.assertRaises(ValueError):
            rim_blocks.extension(b"", b"VLB1" + bytes(1 << 20))
        with self.assertRaises(ValueError):
            rim_blocks.extension(b"", b"VLT1")

    def test_exact_roof_height_avoids_both_false_clear_and_false_veto(self):
        for h, lift in ((3, 1), (11, 4), (40, 13)):
            # A span starts in the lower-left tile, but its roof reaches
            # across both axes into the upper-right tile.
            raw = encode([sh.box(254, 256, 259, 261)], [h])[1]
            keys = np.array([257 + lots.WIDTH * y for y in (256 - lift - 1, 256 - lift, 256, 261)])
            np.testing.assert_array_equal(rim.prior_body(keys, raw), [False, True, True, False])
            self.assertTrue(rim.prior_body(keys[1:2], raw).all())

    def test_regional_route_extent(self):
        xy = np.array([[[10, 26], [11, 29]], [[clear.Z + 4, clear.Y], [clear.Z + 5, clear.Y]]])
        radius = np.array([1., 3.])
        self.assertEqual(len(clear.lines(xy, radius)[0]), 1)
        shapes, widths = clear.lines(xy, radius, region=True)
        self.assertEqual(len(shapes), 2)
        np.testing.assert_array_equal(widths, radius)

    def test_require_residential_center_and_no_commercial_corner(self):
        shapes = np.array([sh.box(x, 5, x + 6, 10) for x in (4, 14, 28)])
        homes = sh.transform(np.array([sh.box(0, 0, 25, 20)]), lots.ground)
        veto = sh.transform(np.array([sh.box(19, 3, 26, 30)]), lots.ground)
        np.testing.assert_array_equal(rim.residential(shapes, homes, veto), [True, False, False])


class Foreground(unittest.TestCase):
    def test_filter_every_lifted_row_preserving_only_halo(self):
        raw = np.array([1, 2, 4, 8, 16, 32, 64, 128, 80], dtype="u1")
        n = len(raw)
        body = clear.Body(np.repeat(np.arange(n), 3), np.arange(3*n),
                          np.tile([99, 98, 97], n), np.tile([True, False, False], n))
        flags = np.zeros(3*n, dtype="u1")
        flags[1::3] = raw
        kind = np.where((flags & 96) != 0, 4, 0)
        with patch.object(rim_mask, "sample", return_value=flags), \
                patch.object(lots, "surfaces", return_value=(kind, kind)):
            groups = rim.foreground(body, np.ones(n, bool), None, None, None)
        self.assertEqual(np.flatnonzero(groups.pop("low_glow")).tolist(), [6, 8])
        self.assertEqual(np.flatnonzero(~np.logical_or.reduce(list(groups.values()))).tolist(), [6])

    def test_missing_crown_or_glow_replay(self):
        body = clear.Body(np.array([0]), np.array([42]), np.array([99]), np.array([True]))
        with patch.object(rim_mask, "sample", return_value=np.zeros(1, dtype="u1")), \
                patch.object(lots, "surfaces", return_value=(np.array([4]), None)):
            with self.assertRaises(ValueError):
                rim.foreground(body, np.array([True]), None, None, None)

    def test_mask_addresses_are_checked_before_read(self):
        sector = rim_mask.SECTORS[0]
        x, y = sector % 32 * 1024, sector // 32 * 1024
        data = np.zeros((1, 1024, 1024), dtype="u1")
        data[0, 1, 2] = 19
        self.assertEqual(rim_mask.sample(data, np.array([x+2]), np.array([y+1]))[0], 19)
        for a, b in ((0, 0), (-1, y), (x, -1), (32768, y), (x, 21504)):
            with self.assertRaises(ValueError):
                rim_mask.sample(data, np.array([a]), np.array([b]))
        self.assertEqual(len(set(rim_mask.SECTORS)) * (1 << 20), rim_mask.MASK[0])

    def test_complete_image_registry(self):
        entries = rim_source.windows()
        self.assertEqual(len(entries), 169)
        self.assertEqual(sum(length for pair in entries.values() for length, _ in pair), 308754500)
        self.assertEqual(sum(w*h for _, _, _, w, h in entries), 117527786)
        self.assertEqual(len({k[0] for k in entries}), 38)

    def test_changed_image_directory_fails_before_fetch(self):
        with tempfile.TemporaryDirectory() as folder:
            path = Path(folder) / "invalid.txt"
            path.write_text("# unsigned inventory\n")
            with patch.object(rim_source, "INVENTORY", path):
                with self.assertRaises(ValueError):
                    rim_source.windows()


class Coverage(unittest.TestCase):
    def test_source_coordinates_and_corner_priority(self):
        l, t, r, b = lots.OLD
        centers = np.array([[l-1, t-1], [l, t-1], [r-1, b], [r, b], [l, t], [r-1, b-1]])
        regions, tiles = rim_audit.positions(centers)
        self.assertEqual(regions.tolist(), [0, 1, 2, 3, 4, 4])
        self.assertEqual(tiles[1], (t-1)//256*128 + l//256)
        with self.assertRaises(ValueError):
            rim_audit.positions(np.array([[-1, 0]]))

    def test_first_veto_and_overlapping_notes(self):
        q = rim_audit.Ledger(np.array([sh.box(x, 20, x+2, 25) for x in (12, 22, 500)]))
        q.note("signal", np.array([0, 1, 2]))
        q.reject("roof", np.array([True, False, False]))
        q.reject("water", np.array([True, True]), np.array([0, 2]))
        with redirect_stdout(io.StringIO()):
            q.finish()
        self.assertEqual(q.counts["water"].sum(), 1)
        self.assertEqual(q.grid["added"].sum(), 1)
        self.assertEqual(q.grid["signal"].sum(), 3)
        with self.assertRaises(ValueError):
            q.accept("signal")

    def test_complete_grid_includes_zero_cells(self):
        q = rim_audit.Ledger(np.array([sh.box(4, 30, 10, 40)]))
        with redirect_stdout(io.StringIO()):
            q.finish()
        with tempfile.TemporaryDirectory() as folder:
            out = Path(folder) / "coverage.csv"
            q.write(out)
            rows = out.read_text().splitlines()
            self.assertEqual(len(rows), 10753)
            self.assertEqual(rows[1], "-18944,-10752,1,1")
            self.assertEqual(rows[-1], "13568,10496,0,0")
            with self.assertRaises(FileExistsError):
                q.write(out)


if __name__ == "__main__":
    unittest.main()
