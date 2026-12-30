"""Offline publication checks using synthetic survey files."""
import gzip
import hashlib
import struct
import io
from pathlib import Path
import tempfile
import unittest
from unittest.mock import patch
from zipfile import ZipFile

import assemble
from region_transport import REGION_CONNECT, noaa_worker
import stage
import transport


class LayerCompressionTest(unittest.TestCase):
    def test_small_and_default_do_not_require_external_tools(self):
        with patch.object(transport.subprocess, "run") as run:
            for compact in (False, True):
                self.assertEqual(transport.layer_gzip(b"test", compact=compact),
                                 gzip.compress(b"test", compresslevel=6, mtime=0))
            with patch.object(transport.gzip, "compress", return_value=b"z" * 262144):
                self.assertEqual(len(transport.layer_gzip(b"test", compact=False)), 262144)
            run.assert_not_called()

    def test_candidate_must_be_smaller_and_identical(self):
        original = b"x" * 262144
        packed = b"public survey" * 200
        smaller = gzip.compress(packed, mtime=0)
        different = gzip.compress(packed[:-1] + b"!", mtime=0)
        with patch.object(transport.gzip, "compress", return_value=original), \
                patch.object(transport.subprocess, "run") as run:
            run.return_value.stdout = original + b"more"
            self.assertIs(transport.layer_gzip(packed, compact=True), original)
            run.return_value.stdout = different
            with self.assertRaisesRegex(ValueError, "Changed LA layer"):
                transport.layer_gzip(packed, compact=True)
            run.return_value.stdout = smaller
            self.assertEqual(transport.layer_gzip(packed, compact=True), smaller)
            self.assertEqual(run.call_args.kwargs["input"], packed)
            self.assertTrue(run.call_args.kwargs["check"])


class ReleaseTest(unittest.TestCase):
    def setUp(self):
        root = tempfile.TemporaryDirectory()
        self.addCleanup(root.cleanup)
        self.root = Path(root.name)
        self.wasm = self.root / "view.wasm"
        self.wasm.write_bytes(b"\0asm\1\0\0\0")
        self.archive = self.root / "maps.zip"
        self.site = self.root / "site"
        self.site.mkdir()
        self.sample = {name: name.encode() for name, _, _ in assemble.PINS}
        pins = [(name, len(v), hashlib.sha256(v).hexdigest()) for name, v in self.sample.items()]
        for module in (stage, assemble):
            self.override(module, "PINS", pins)
        self.write_zip()

    def override(self, module, name, value):
        fixture = patch.object(module, name, value)
        fixture.start()
        self.addCleanup(fixture.stop)

    def write_zip(self, extra=None):
        stream = io.BytesIO()
        with ZipFile(stream, "w") as z:
            for name, b in self.sample.items():
                z.writestr(name, b)
            z.writestr("SOURCES.md", b"Synthetic notices")
            if extra:
                z.writestr(extra, b"unlisted")
        wire = stream.getvalue()
        self.archive.write_bytes(wire)
        self.override(stage, "ZIP_BYTES", len(wire))
        self.override(stage, "ZIP_SHA", hashlib.sha256(wire).hexdigest())

    def build(self):
        stage.stage(self.archive, self.wasm, self.site)

    def test_only_listed_layers_no_extra_files_or_overwrite(self):
        (self.root / "unrelated.jpg").write_bytes(b"Unrelated private bytes")
        self.build()
        page = self.site / "la/index.html"
        text = page.read_text()
        self.assertNotIn("Unrelated private bytes", text)
        self.assertNotIn("__LA_", text)
        self.assertEqual(text.count("data-size="), len(assemble.PINS) + 1)
        self.assertIn("connect-src " + REGION_CONNECT, text)
        self.assertEqual(text.count('id="regional-worker"'), 1)
        self.assertEqual(text.count(noaa_worker()), 1)
        self.assertIn("function weatherGrid(", text)
        self.assertIn("globalThis.RegionWire", text)
        self.assertEqual(text.count("data-archive="), len(self.sample))
        self.assertNotIn("http://localhost", text)
        archives = list(page.parent.glob("*.gz"))
        self.assertCountEqual(page.parent.iterdir(), [page, *archives])
        self.assertCountEqual([gzip.decompress(a.read_bytes()) for a in archives],
                              list(self.sample.values()))
        for f in archives:
            data = f.read_bytes()
            self.assertEqual(f.stem, hashlib.sha256(data).hexdigest())
            self.assertIn(f'data-archive="{f.stem}"', text)
            raw = hashlib.sha256(gzip.decompress(data)).hexdigest()
            self.assertIn(f'data-digest="{raw}"', text)
        self.assertEqual(list(self.site.iterdir()), [page.parent])
        with self.assertRaises(ValueError):
            self.build()
        self.assertEqual(page.read_text(), text)

    def test_offline_remains_a_single_file(self):
        with tempfile.TemporaryDirectory() as folder:
            maps = Path(folder)
            stage.read_archive(self.archive, maps)
            target = self.site / "file.html"
            assemble.assemble(self.wasm, maps, target)
            text = target.read_text()
            self.assertIn("connect-src 'none'", text)
            self.assertNotIn('id="regional-worker"', text)
            self.assertNotIn('noaa-mrms-pds.s3.amazonaws.com', text)
            self.assertNotIn('noaa-goes18.s3.amazonaws.com', text)
            self.assertNotIn("function weatherGrid(", text)
            self.assertIn("globalThis.RegionWire", text)
            self.assertNotIn("data-archive=", text)
            self.assertEqual(text.count("data-size="), len(self.sample) + 1)
            self.assertEqual(list(self.site.iterdir()), [target])

    def test_outline_layout_and_bounds(self):
        def layout(record):
            header = bytearray(64)
            struct.pack_into("<4sI", header, 0, b"LAH1", 80 + len(record))
            struct.pack_into("<4I", header, 40, 1, 1, 2, 1)
            return bytes(header) + bytes(16) + record

        head = bytes((13, 3, 42)) + bytes(7)
        triangle = bytes((1, 2, 3, 4, 5, 6))
        sample = layout(head + triangle)
        self.assertEqual(transport.buildings(sample),
                         sample[:90] + bytes((1, 3, 5, 2, 4, 6)))
        rings = struct.pack("<HHH", 2, 3, 3) + triangle*4
        wide = bytes((14, 0, 42, 128)) + bytes(6)
        sample = layout(wide + rings)
        self.assertEqual(transport.buildings(sample),
                         sample[:90] + rings[0::2] + rings[1::2])
        for bad in (sample[:-1], layout(head + triangle + b"xx"),
                    layout(wide + bytes(12)), layout(wide + rings[:-2]),
                    layout(wide + bytes((1, 0, 2, 0)) + triangle*3)):
            with self.assertRaises(ValueError):
                transport.buildings(bad)
        with self.assertRaises(ValueError):
            transport.surface(sample)
        with self.assertRaises(ValueError):
            transport.lanes(b"zzz", 2)

    def test_edges_preserve_nonzero_first_vertices_and_unmodified_rings(self):
        header = bytearray(64)
        tile = bytes(range(16))
        small = bytes((63, 3, 42, 0)) + bytes(6)
        ring = bytes((126, 126, 4, 0, 0, 0))
        wide = bytes((140, 0, 42, 128)) + bytes(6)
        holes = struct.pack("<HHH", 2, 3, 3) + bytes(range(24))
        large = bytes((99, 3, 40, 64)) + bytes(6)
        exact = bytes((99, 0, 0, 198, 180, 178))
        payload = small + ring + wide + holes + large + exact
        struct.pack_into("<4sI", header, 0, b"LAH1", 80 + len(payload))
        struct.pack_into("<4I", header, 40, 1, 1, 2, 3)
        raw = bytes(header) + tile + payload
        tagged = small[:3] + bytes([16]) + small[4:]
        # A negative slope, signed step and a corner outside the origin.
        expected = bytes((226, 0, 130, 4, 252, 252))
        pairs = expected[:2] + holes[:2] + exact[:2] + expected[2:] + holes[2:] + exact[2:]
        packed = (bytes(header) + tile + transport.lanes(tagged + wide + large, 10)
                  + pairs[::2] + pairs[1::2])
        self.assertEqual(transport.buildings(raw, edges=True), packed)
        self.assertEqual(transport.edge_deltas(bytes((0, 0, 126, 126, 0, 122)), 63),
                         bytes((17, 0, 126, 63, 252, 128)))
        self.assertIsNone(transport.edge_deltas(bytes((2, 1, 0, 5, 6, 8)), 8))
        self.assertIsNone(transport.edge_deltas(bytes((0, 0, 9, 1, 4, 4)), 4))
        for bit in (16, 32):
            with self.assertRaisesRegex(ValueError, "Reserved"):
                transport.buildings(raw[:83] + bytes([bit]) + raw[84:], edges=True)

    def test_regional_links_wrap_and_preserve_zone_bits(self):
        start, count = 18500, 883534
        head = bytearray(start)
        head[:4] = b"LRS1"
        struct.pack_into("<2I", head, 52, count, start)
        def segment(x, y, east, north, zone):
            return (x | (y << 11) | (east << 22) | (north << 33) | (zone << 44)).to_bytes(6, "little")
        sample = (bytes(head) + segment(2047, 2046, 1, 1, 14)
                  + segment(1, 1, 1, 1, 0)*(count-1))
        packed = transport.links(sample)
        self.assertEqual(len(packed), len(sample))
        self.assertEqual(packed[:start], head)
        self.assertEqual(packed[start::count], bytes((127, 126, 130, 131, 192, 128)))
        self.assertEqual(packed[start+1::count], bytes((128, 128, 128, 128, 0, 0)))
        for bad in (sample[:-1], b"x" + sample[1:], sample[:52] + bytes(4) + sample[56:]):
            with self.assertRaisesRegex(ValueError, "LRS1"):
                transport.links(bad)

    def test_invalid_surveys_leave_no_output(self):
        self.archive.write_bytes(bytes(self.archive.stat().st_size))
        with self.assertRaisesRegex(ValueError, "Wrong LA survey"):
            self.build()
        for name in ("la-city-1.jpg", "../wallpaper.jpg", "other.bin"):
            self.write_zip(extra=name)
            with self.assertRaisesRegex(ValueError, "Unexpected LA file list"):
                self.build()
        k = next(iter(self.sample))
        self.sample[k] = b"z"*len(self.sample[k])
        self.write_zip()
        with self.assertRaisesRegex(ValueError, "Wrong hash"):
            self.build()
        self.sample[k] = b"z"
        self.write_zip()
        with self.assertRaisesRegex(ValueError, "Wrong length"):
            self.build()
        self.assertEqual(list(self.site.iterdir()), [])

    def test_no_link_or_bad_module(self):
        linked = self.root / "link.zip"
        linked.symlink_to(self.archive)
        with self.assertRaises(ValueError):
            stage.stage(linked, self.wasm, self.site)
        (self.site / "la").symlink_to(self.root)
        with self.assertRaises(ValueError):
            self.build()
        (self.site / "la").unlink()
        self.wasm.write_bytes(b"bad data")
        with self.assertRaisesRegex(ValueError, "Invalid Wasm"):
            self.build()
        self.assertEqual(list(self.site.iterdir()), [])


if __name__ == "__main__":
    unittest.main()
