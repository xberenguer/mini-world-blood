import gzip
import hashlib
from pathlib import Path
from tempfile import TemporaryDirectory
import unittest
from unittest.mock import patch

import repack_basin as basin


DOC = ('<html data-region="20261228c" data-relief="d2"><p id="region-size">'
       'About <strong>326 MB</strong> and <strong>1.4 GiB</strong> of memory</p>')


def fixture():
    # All 4153 headers, one with an extra height plane. More than 32384
    # distinct triplets exercise both ranks and literal escapes.
    tile = b"\0\0\1\0" + bytes(3152 - 4 + 192)
    large = b"\x13\0\0\4" + bytes(3152 - 4 + 16384)
    labels = b"".join(i.to_bytes(3, "little") for i in range(65536))
    return bytes(51264) + large + labels + tile * 4152 + b"tail"


class BasinTransport(unittest.TestCase):
    def test_consent_and_previous_edition(self):
        updated = basin.rewrite(DOC, 188548392, 154791995)
        self.assertEqual(updated, DOC.replace("d2", "d2b1").replace("326 MB", "293 MB"))
        for bad in (updated, "", DOC.replace("28c", "28b"), DOC.replace('d2', 'd1'),
                    DOC.replace(" MB", " MiB"), DOC + DOC, DOC + ' data-relief="d2"'):
            with self.assertRaises(ValueError):
                basin.rewrite(bad, 100, 50)
        with self.assertRaises(ValueError):
            basin.rewrite(DOC, 100, 101)

    def test_staged_basin(self):
        with TemporaryDirectory() as folder:
            root = Path(folder)
            for name in ("worker.js", "view.js"):
                (root / name).write_bytes((basin.WEB / name).read_bytes())
            wasm = root / "vegas.wasm"
            wasm.write_bytes(b"\0asm")
            revision = basin.site_revision(root)
            doc = DOC + f'data-build="{revision}" &amp;build={revision}"'
            page = root / "index.html"
            page.write_text(doc)
            source = root / "basin.bin.gz"
            target = root / basin.ARCHIVE
            target.symlink_to(source)
            source.write_bytes(b"test")
            with self.assertRaises(FileExistsError):
                basin.repack(root)
            target.unlink()
            wasm.write_bytes(b"\0asmx")
            with self.assertRaisesRegex(ValueError, "Rebuild"):
                basin.repack(root)
            wasm.write_bytes(b"\0asm")
            data = fixture()
            archive = gzip.compress(data, compresslevel=0)
            with patch.object(basin, "SIZE", len(data)), patch.object(
                    basin, "DIGEST", hashlib.sha256(data).hexdigest()):
                for bad in (archive[:-2], archive + gzip.compress(b"x"), gzip.compress(data[:-1]),
                            gzip.compress(data[:-1] + b"x"), gzip.compress(bytes(len(data)))):
                    source.write_bytes(bad)
                    with self.assertRaisesRegex(ValueError, "Basin packing failed"):
                        basin.repack(root)
                    self.assertEqual(source.read_bytes(), bad)
                    self.assertFalse(target.exists())
                    self.assertEqual(page.read_text(), doc)
                source.write_bytes(archive)
                with patch("os.replace", side_effect=OSError), self.assertRaises(OSError):
                    basin.repack(root)
                self.assertFalse(target.exists())
                self.assertEqual(page.read_text(), doc)
                basin.repack(root)
                self.assertFalse(source.exists())
                self.assertTrue(target.is_file())
                self.assertEqual(page.read_text(), basin.rewrite(doc, len(archive), target.stat().st_size))


if __name__ == "__main__":
    unittest.main()
