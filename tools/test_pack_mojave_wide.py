"""Offline MJF2 checks. Only tiny synthetic surfaces and the text pins are used."""
from contextlib import redirect_stdout
from datetime import datetime
from hashlib import sha256
from io import BytesIO, StringIO
from pathlib import Path
import struct
from tempfile import TemporaryDirectory
import unittest
from unittest.mock import patch
from zipfile import ZipFile

import numpy as np
from numpy.testing import assert_array_equal

import mojave_wide_sheets as sheets
import pack_mojave_wide as pack


def reference_block(values):
    """Scalar layout independent of the NumPy bit packing and the decoder."""
    items = list(map(int, values.flat))
    base = min(items)
    width = (max(items) - base).bit_length()
    bits = sum((v - base) << (i * width) for i, v in enumerate(items))
    return struct.pack("<h", base) + bits.to_bytes(8 * width, "little")


class WideBlocks(unittest.TestCase):
    def test_every_width_and_signed_extreme(self):
        # First row covers widths 0..16. The second starts with all voids.
        row = []
        for width in range(17):
            limit = (1 << width) - 1
            base = -32768 if width == 16 else -341
            values = [(i * 3173 + i*i) & limit for i in range(64)]
            values[0], values[-1] = 0, limit
            row.append((np.array(values) + base).reshape(8, 8))
        row[-1][0, 1:5] = [-32767, -1, 0, 1]
        grid = np.block([row, [np.full((8, 8), -32768)] + row[:0:-1]]).astype("<i2")
        offsets, buf = pack.encode(grid)
        self.assertEqual(offsets.dtype, np.dtype("<u4"))
        self.assertEqual(offsets.tolist()[:2], [0, 2])
        self.assertEqual(np.diff(offsets[:18]).tolist(), [2+8*w for w in range(17)])
        expected = bytearray()
        for y in range(0, 16, 8):
            for x in range(0, 136, 8):
                expected.extend(reference_block(grid[y:y+8, x:x+8]))
        self.assertEqual(buf.tobytes(), expected)
        assert_array_equal(pack.decode(offsets, buf, grid.shape), grid)

    def test_bad_geometry_and_out_of_range(self):
        for bad in (np.empty(8), np.empty((0, 8)), np.zeros((8, 9)),
                    np.full((8, 8), -32769), np.full((8, 8), 32768)):
            with self.subTest(shape=bad.shape), self.assertRaises(ValueError):
                pack.encode(bad)

    def test_invalid_pointers_and_residual_overflow(self):
        for index, size in (([0], 0), ([1, 3], 3), ([0, 2], 3), ([0, 0], 0),
                            ([0, 1], 1), ([0, 3], 3), ([0, 138], 138), ([0, 10, 2], 2)):
            shape = (8, 16 if len(index) == 3 else 8)
            with self.subTest(index=index, size=size), self.assertRaises(ValueError):
                pack.decode(np.array(index, "<u4"), np.zeros(size, "u1"), shape)
        buf = np.array([255, 127] + [0]*7 + [128], "u1")
        with self.assertRaisesRegex(ValueError, "overflow"):
            pack.decode(np.array([0, 10], "<u4"), buf, (8, 8))

    def test_absolute_offsets_cross_stripe_and_end_padding(self):
        # Seventeen block rows cover a complete 16-row stripe and a short tail.
        with TemporaryDirectory() as d, patch.multiple(pack, W=24, H=136, BORDER=0, NX=3, NY=17):
            target = Path(d) / "tiny"
            grid = np.arange(136*24, dtype="<i2").reshape(136, 24) - 1700
            grid[127:129, 7:9] = -32768
            grid[-1, -1] = 32767
            with self.assertRaises(ValueError):
                pack.compress(grid[:-1], target)
            pack.compress(grid, target)
            raw = target.read_bytes()
            self.assertEqual(struct.unpack_from("<4s15I", raw),
                             (b"MJF2", len(raw), 32611, 320000, 4032000, 24, 136, 25, 0,
                              4, 5703, 20261230, 8, 0xa52ceee4, 0xb49e037c, 1))
            offsets = struct.unpack_from("<52I", raw, 64)
            self.assertEqual(offsets[0], 64+52*4)
            for i, (a, b) in enumerate(zip(offsets, offsets[1:])):
                y, x = divmod(i, 3)
                block = grid[8*y:8*y+8, 8*x:8*x+8]
                self.assertEqual(raw[a:b], reference_block(block))
            self.assertEqual(raw[offsets[-1]:], bytes(4))
            with self.assertRaises(FileExistsError):
                pack.compress(grid, target)

    def test_header_payload_checksum_and_archive(self):
        raw = pack.header(78) + struct.pack("<IIh", 72, 74, -32768) + bytes(4)
        crc = pack.crc32c(raw)
        with patch.multiple(pack, SIZE=len(raw), DIGEST=sha256(raw).hexdigest(), CRC=crc):
            pack.verify(raw)
            for damaged in (raw[1:], b"MJF1"+raw[4:], raw[:-1]+b"x"):
                with patch.multiple(pack, DIGEST=sha256(damaged).hexdigest(),
                                    CRC=pack.crc32c(damaged)), self.assertRaises(ValueError):
                    pack.verify(damaged)
            with patch.object(pack, "CRC", crc ^ 1), self.assertRaises(ValueError):
                pack.verify(raw)
            with patch.object(pack, "DIGEST", "0"*64), self.assertRaises(ValueError):
                pack.verify(raw)
        with TemporaryDirectory() as d:
            a, b = Path(d) / "a.zip", Path(d) / "b.zip"
            pack.archive(a, raw)
            pack.archive(b, raw)
            self.assertEqual(a.read_bytes(), b.read_bytes())
            with ZipFile(a) as z:
                self.assertEqual(z.namelist(), ["mojave-25m.bin"])
                self.assertEqual(z.read("mojave-25m.bin"), raw)
            with self.assertRaises(FileExistsError):
                pack.archive(a, b"other")


class WideSources(unittest.TestCase):
    def test_release_inventory(self):
        catalog = sheets.sources()
        self.assertEqual(len(catalog), 22)
        ranges = [r for item in catalog.values() for r in item["ranges"]]
        self.assertEqual(len(ranges), 565)
        self.assertEqual(sum(n for _, n, _ in ranges), 3967943379)
        for item in catalog.values():
            datetime.strptime(item["date"], "%Y%m%d")
            for field in ("header", "xml", "digest"):
                self.assertRegex(item[field], "^[0-9a-f]{64}$")
            for _, _, digest in item["ranges"]:
                self.assertRegex(digest, "^[0-9a-f]{64}$")

    def test_reject_bad_catalog_without_fetch(self):
        rows = sheets.MANIFEST.read_text().splitlines()
        start = next(i for i, line in enumerate(rows) if line.startswith("sheet "))
        head, first = rows[start:start+2]
        digest = first.split()[-1]
        with TemporaryDirectory() as d, patch.object(sheets, "MANIFEST", Path(d) / "pins"):
            for line in (head, first, "bad", f"range 32767 1 {digest}",
                         f"range 32768 0 {digest}", f"range 32768 8388609 {digest}",
                         f"range {head.split()[3]} 1 {digest}", f"range 32768 1 {digest}"):
                data = rows[:start+1] + [line] + rows[start+1:]
                if line == f"range 32768 1 {digest}":
                    data = data[:start+2]  # one valid range but only one sheet
                sheets.MANIFEST.write_text("\n".join(data))
                with self.subTest(line=line), self.assertRaises(ValueError):
                    sheets.sources()

    def test_responding_server_must_supply_exact_pinned_range(self):
        url = "https://example.invalid/sheet"
        digest = sha256(b"abcd").hexdigest()

        def request(data, status=206, span="bytes 5-8/13"):
            response = BytesIO(data)
            response.status = status
            response.headers = {"Content-Range": span}
            with patch.object(sheets, "urlopen", return_value=response) as mock:
                result = sheets.fetch(url, digest, 5, 4, 13)
                self.assertEqual(mock.call_args.args[0].get_header("Range"), "bytes=5-8")
                return result

        self.assertEqual(request(b"abcd"), b"abcd")
        for bad in ((b"abc",), (b"abcde",), (b"abce",), (b"abcd", 200),
                    (b"abcd", 206, "bytes 4-7/13"), (b"abcd", 206, "bytes 5-8/14")):
            with self.subTest(bad=bad), self.assertRaises(ValueError):
                request(*bad)

    def test_cached_sheet_requires_exact_hash_and_offline_is_default(self):
        with TemporaryDirectory() as d, patch.object(sheets, "urlopen") as fetch:
            name = "n35w118"
            path = Path(d)/name/"aligned"
            entry = dict(name=name, digest=sha256(b"verified").hexdigest(), date="20260610")
            with patch.object(sheets, "sources", return_value={name: entry}), \
                    patch("sys.argv", ["sheets", d, "--sheet", name]), redirect_stdout(StringIO()):
                with self.assertRaises(FileNotFoundError):
                    sheets.main()
                path.parent.mkdir()
                path.write_bytes(b"verified")
                sheets.main()
                path.write_bytes(b"changed")
                with self.assertRaises(ValueError):
                    sheets.main()
                with self.assertRaises(ValueError):
                    sheets.checked(Path(d), entry)
                self.assertEqual(path.read_bytes(), b"changed")
            fetch.assert_not_called()


class WideSheets(unittest.TestCase):
    def setUp(self):
        folder = TemporaryDirectory()
        self.addCleanup(folder.cleanup)
        self.root = Path(folder.name)
        self.catalog = {}
        self.projection = patch.multiple(sheets, W=10, H=8, WEST=499875, NORTH=3820000)
        self.projection.start()
        self.addCleanup(self.projection.stop)

    def put(self, name, values, mask):
        z = np.broadcast_to(values, (8, 10)).astype("<i2")
        mask = np.broadcast_to(mask, z.shape)
        holes = np.count_nonzero((z == -32768) & mask)
        raw = (struct.pack("<6i", 0, 10, 0, 8, mask.sum(), holes)
               + z.tobytes() + np.packbits(mask).tobytes())
        path = self.root / name / "aligned"
        path.parent.mkdir(exist_ok=True)
        path.write_bytes(raw)
        self.catalog[name] = dict(name=name, digest=sha256(raw).hexdigest())

    def merge(self):
        with patch.object(sheets, "sources", return_value=self.catalog):
            return np.array(sheets.combine(self.root, self.root))

    def test_partial_mask_bounds_holes_and_size(self):
        # Nine MSB-first bits. Only the first void belongs to this sheet.
        body = struct.pack("<9h", -32768, -32768, -1, 0, 42, 1, 2, 3, 32767) + b"\xa0\x80"
        head = (2, 5, 4, 7, 3, 1)
        raw = struct.pack("<6i", *head) + body
        window, z, mask = sheets.sheet(raw)
        self.assertEqual(window, (slice(4, 7), slice(2, 5)))
        self.assertEqual(z[mask].tolist(), [-32768, -1, 32767])
        for i, value in enumerate((-1, 11, 7, 9, 4, 2)):
            bad = list(head)
            bad[i] = value
            with self.subTest(index=i), self.assertRaises(ValueError):
                sheets.sheet(struct.pack("<6i", *bad) + body)
        for bad in (raw[:-1], raw + b"\0"):
            with self.assertRaises(ValueError):
                sheets.sheet(bad)

    def test_alignment_across_real_utm_meridian_and_void_taps(self):
        # Tiny artificial raster straddling 117 W, the zone 11 central meridian.
        inverse = sheets.Transformer.from_crs(32611, 4269, always_xy=True)
        lon, lat = inverse.transform(500000, 3819900)
        z = np.full((96, 96), -23.25, "f4")

        def read(name):
            raw = sheets.align(name, z, lon-.004, lat+.004, 1/10800, 1/10800, 0, 0)
            return sheets.sheet(raw)

        owners = np.zeros((8, 10), "u1")
        for code, name in enumerate(("n35w118", "n35w117"), 1):
            window, heights, mask = read(name)
            self.assertEqual(mask.sum(), 40)
            assert_array_equal(heights[mask], -93)
            owners[window] += code * mask.astype("u1")
        assert_array_equal(owners, np.tile([1]*5 + [2]*5, (8, 1)))
        z[43:45, 43:45] = np.nan
        _, heights, mask = read("n35w117")
        self.assertTrue(np.any(heights[mask] == -32768))
        self.assertTrue(np.any(heights[mask] == -93))
        for value in (-8192., 8192.):
            z.fill(value)
            with self.assertRaisesRegex(ValueError, "elevation"):
                read("n35w117")

    def test_transition_filter_includes_neighbours_across_stripes(self):
        y, x = np.indices((257, 9))
        owners = (1 + (y >= 128) + 2*(x >= 4)).astype("u1")
        rows, cols = sheets.transitions(owners)
        expected = ((126 <= y) & (y <= 129)) | ((2 <= x) & (x <= 5))
        assert_array_equal(rows*9 + cols, np.flatnonzero(expected))

    def test_combine_rejects_unowned_or_multiply_owned_sites(self):
        left = np.arange(10) < 5
        self.put("n35w118", 100, left)
        with self.assertRaisesRegex(ValueError, "Incomplete"):
            self.merge()
        self.put("n35w117", 200, True)
        with self.assertRaisesRegex(ValueError, "Overlapping"):
            self.merge()

    def test_overlapping_heights_soften_step_and_preserve_missing_support(self):
        left = np.arange(10) < 5
        self.put("n35w118", 100, left)
        self.put("n35w117", 200, ~left)
        joined = self.merge()
        assert_array_equal(joined[:, :4], 100)
        assert_array_equal(joined[:, 6:], 200)
        self.assertTrue(np.all((100 < joined[:, 4]) & (joined[:, 4] < 150)))
        self.assertTrue(np.all(joined[:, 4]+joined[:, 5] == 300))
        self.put("n35w117", np.where(left, -32768, 200), ~left)
        assert_array_equal(self.merge()[:, 4], 100)
        self.put("n35w117", -32768, ~left)
        assert_array_equal(self.merge(), np.tile([100]*5 + [-32768]*5, (8, 1)))

    def test_conflicting_collar_does_not_sharpen_flat_ground(self):
        # 35 N is the join between n36 and n35. Opposite disagreement
        # outside each sheet's ownership would introduce a false ridge.
        forward = sheets.Transformer.from_crs(4269, 32611, always_xy=True)
        e, n = forward.transform(-117.5, 35.0)
        top = np.arange(8)[:, None] < 4
        self.put("n36w118", np.where(top, 100, 200), top)
        self.put("n35w118", np.where(top, 0, 100), ~top)
        with patch.multiple(sheets, WEST=e-125, NORTH=n+100):
            joined = self.merge()
            assert_array_equal(joined[:, 1:-2], 100)


if __name__ == "__main__":
    unittest.main()
