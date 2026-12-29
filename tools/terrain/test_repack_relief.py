"""Staging safety and real d2-to-d3 round trips on synthetic survey words."""

import gzip
import hashlib
from pathlib import Path
import struct
from tempfile import TemporaryDirectory
import unittest
from unittest.mock import patch

import repack_basin as basin
import repack_relief as relief
import repack_ridge as ridge
from stage import site_revision


DOC = ('<html data-region="20261228c" data-relief="d2b1"><p id="region-size">'
       'About <strong>293 MB</strong> and <strong>1.4 GiB</strong> of memory</p>')


def synthetic():
    # Force signed wraps in both directions, all four surface fields, the
    # first row of a second block and a final partial row.
    raw = bytearray(ridge.BLOCK + 4 * (ridge.WIDTH + 19))
    for i in range(len(raw) // 4):
        height = (0, 65535, 0, 32768, 1, 16640, 8191, 4096)[i % 8]
        surface = (i * 179 + (i // 16) * 83 + (i // ridge.WIDTH) * 7) & 65535
        struct.pack_into('<HH', raw, i * 4, height, surface)
    packed = b''.join(ridge.encode(bytes(raw[i:i + ridge.BLOCK]))
                      for i in range(0, len(raw), ridge.BLOCK))
    return raw, packed


class ReliefTransport(unittest.TestCase):
    def test_paired_edition_and_disclosure(self):
        updated = relief.rewrite(DOC, 121307013, 94198657)
        self.assertEqual(updated, DOC.replace("d2b1", "d3b1").replace("293 MB", "266 MB"))
        for bad in ("", DOC + DOC, updated, DOC.replace('d2b1', 'd2'),
                    DOC.replace('28c', '28b'), DOC.replace(" MB", " MiB"),
                    DOC + ' data-relief="d1"'):
            with self.assertRaises(ValueError):
                relief.rewrite(bad, 100, 50)
        with self.assertRaises(ValueError):
            relief.rewrite(DOC, 100, 100)

    def test_bad_or_missing_inputs_never_replace_staged_pair(self):
        with TemporaryDirectory() as folder:
            root = Path(folder)
            source = root / ridge.ARCHIVE
            target = root / relief.ARCHIVE
            sibling = root / basin.ARCHIVE
            for name in ("worker.js", "view.js"):
                (root / name).write_bytes((basin.WEB / name).read_bytes())
            wasm = root / "vegas.wasm"
            wasm.write_bytes(b"\0asm")
            revision = site_revision(root)
            doc = DOC + f'data-build="{revision}" &amp;build={revision}"'
            page = root / "index.html"
            page.write_text(doc)
            source.write_bytes(b"test")
            with self.assertRaises(ValueError):
                relief.repack(root)
            sibling.write_bytes(b"unchanged")
            target.symlink_to(source)
            with self.assertRaises(FileExistsError):
                relief.repack(root)
            target.unlink()
            wasm.write_bytes(b"\0asmx")
            with self.assertRaisesRegex(ValueError, "Rebuild"):
                relief.repack(root)
            wasm.write_bytes(b"\0asm")

            raw, packed = synthetic()
            archive = gzip.compress(packed, compresslevel=0)
            digest = hashlib.sha256(raw).hexdigest()
            with patch.object(ridge, "SIZE", len(raw)), patch.object(ridge, "DIGEST", digest):
                for bad in (archive[:-2], archive + gzip.compress(b"x"),
                            gzip.compress(packed[:-1]), gzip.compress(bytes(len(packed)))):
                    source.write_bytes(bad)
                    with self.assertRaisesRegex(ValueError, "Relief packing failed"):
                        relief.repack(root)
                    self.assertEqual(source.read_bytes(), bad)
                    self.assertEqual(page.read_text(), doc)
                    self.assertFalse(target.exists())
                source.write_bytes(archive)
                with patch("os.replace", side_effect=OSError), self.assertRaises(OSError):
                    relief.repack(root)
                self.assertFalse(target.exists())
                self.assertEqual(page.read_text(), doc)
                self.assertEqual(source.read_bytes(), archive)
                relief.repack(root)
                self.assertFalse(source.exists())
                self.assertEqual(page.read_text(), relief.rewrite(doc, len(archive), target.stat().st_size))
                self.assertEqual(sibling.read_bytes(), b"unchanged")
                self.assertEqual(gzip.decompress(target.read_bytes())[:8],
                                 b"RD3\0" + len(raw).to_bytes(4, "little"))


if __name__ == "__main__":
    unittest.main()
