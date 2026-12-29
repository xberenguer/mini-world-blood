import gzip
import hashlib
from io import BytesIO
from pathlib import Path
from tempfile import TemporaryDirectory
import unittest
from unittest.mock import patch

import repack_ridge as ridge


class DeltaRelief(unittest.TestCase):
    def test_fixed_packet_and_final_tail(self):
        small = bytes([4, 255, 9, 1, 255, 0, 9, 0])
        self.assertEqual(ridge.encode(small), bytes([4, 251, 255, 1, 9, 0, 1, 255]))
        for data in (small[:4], small, bytes(range(256)) * 1024):
            self.assertEqual(data, ridge.decode(ridge.encode(data)))
        for bad in (b"", b"ab", bytes(ridge.BLOCK + 4)):
            for fn in (ridge.encode, ridge.decode):
                with self.assertRaises(ValueError):
                    fn(bad)

    def test_north_predictor_and_negative_slope(self):
        w = ridge.WIDTH
        row = bytes((250, 99, 16, 2))*w
        next_row = bytes((3, 5, 220, 3)) + bytes((4, 99, 16, 1))*(w-1)
        packed = ridge.encode(row + next_row)
        self.assertEqual(packed[w:w+4], bytes((15, 1, 0, 0)))
        self.assertEqual(packed[3*w:3*w+2], bytes((162, 0)))
        self.assertEqual(packed[5*w:5*w+2], bytes((204, 0)))
        self.assertEqual(packed[7*w:7*w+2], bytes((1, 255)))
        self.assertEqual(ridge.decode(packed), row + next_row)
        data = (row + next_row)*13 + bytes((77, 0, 44, 7))
        digest = hashlib.sha256(data).hexdigest()
        out = BytesIO()
        ridge.transcode(BytesIO(data), out, ridge.encode, len(data), digest)
        ridge.transcode(BytesIO(out.getvalue()), None, ridge.decode, len(data), digest)

    def test_overlap_wraparound_and_actual_byte_count(self):
        data = bytes(range(251)) * 1048
        digest = hashlib.sha256(data).hexdigest()
        dst = BytesIO()
        ridge.transcode(BytesIO(data), dst, ridge.encode, len(data), digest)
        ridge.transcode(BytesIO(dst.getvalue()), None, ridge.decode, len(data), digest)
        for bad in (data[:-1], data + b"x", data[:-1] + b"x"):
            with self.assertRaises(ValueError):
                ridge.transcode(BytesIO(bad), BytesIO(), ridge.encode, len(data), digest)

    def test_publish_after_gzip_eof_and_independent_check(self):
        with TemporaryDirectory() as d:
            root = Path(d)
            data = (bytes([1, 2, 3, 4]) * 10000 +
                    bytes((i % 255 for i in range(200000))))
            src = root / (ridge.NAME + ".gz")
            good = gzip.compress(data, compresslevel=0)
            (root / "view.js").write_text("dataset.relief")
            (root / "worker.js").write_text("ridge-d2.bin.gz")
            (root / "vegas.wasm").write_bytes(b"\x00asm")
            doc = ('<html data-region="20261228c"><p id="region-size">add about '
                   '<strong>443 MB</strong></p>' + f'build={ridge.site_revision(root)}')
            index = root / "index.html"
            index.write_text(doc)
            with patch.object(ridge, "SIZE", len(data)), patch.object(
                    ridge, "DIGEST", hashlib.sha256(data).hexdigest()):
                for bad in (good[:-2], good + gzip.compress(b"x"), gzip.compress(data[::-1])):
                    src.write_bytes(bad)
                    with self.assertRaises((ValueError, OSError, EOFError)):
                        ridge.repack(root)
                    self.assertEqual(src.read_bytes(), bad)
                    self.assertEqual(index.read_text(), doc)
                    self.assertFalse((root / ridge.ARCHIVE).exists())
                src.write_bytes(good)
                ridge.repack(root)
                self.assertFalse(src.exists())
                self.assertIn(ridge.FLAG, index.read_text())
                self.assertTrue((root / ridge.ARCHIVE).is_file())

    def test_accurate_consent_and_version_gate(self):
        doc = ('<html data-region="20261228c"><p id="region-size">add about '
               '<strong>443 MB</strong></p>')
        page = ridge.rewrite(doc, 238701002, 147988809)
        self.assertIn("<strong>353 MB</strong>", page)
        for bad in (page, "", doc + doc, doc.replace("28c", "28b"), doc.replace("MB", "MiB")):
            with self.assertRaises(ValueError):
                ridge.rewrite(bad, 238701002, 147988809)


if __name__ == "__main__":
    unittest.main()
