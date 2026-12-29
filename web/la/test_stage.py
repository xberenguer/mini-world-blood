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
import stage
import transport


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
        self.assertIn("connect-src 'self'", text)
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
