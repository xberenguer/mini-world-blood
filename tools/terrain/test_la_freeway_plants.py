"""Network-free LAF1 source registration and extraction controls."""
import hashlib
from pathlib import Path
import struct
import tempfile
import unittest

if __package__:
    from . import la_freeway_plants as laf
else:
    import la_freeway_plants as laf


class FreewayPlants(unittest.TestCase):
    def test_el_monte_registration(self):
        land = bytearray(553024 + 2656)
        plants = bytearray(898624 + 256)
        struct.pack_into("<H", land, 64 + 2 * (14 * 576 + 43), 1)
        struct.pack_into("<H", plants, 64 + 2 * (3 * 8 + 3), 1)
        flags = bytes(range(256))
        kinds = bytes(range(32))
        plants[898624:] = flags
        for row in range(8):
            offset = 553024 + (24 + row) * 32 + 12
            land[offset:offset + 4] = kinds[4 * row:4 * row + 4]
        self.assertEqual(laf.block(land, plants, 403136, 3770560), (flags, kinds))
        self.assertIsNone(laf.block(land, plants, 403200, 3770560))
        self.assertIsNone(laf.block(land, plants, 403136, 3770624))
        self.assertIsNone(laf.block(land, plants, 403648, 3770560))
        with self.assertRaisesRegex(ValueError, "coverage"):
            laf.extract(land, plants)

    def test_layout(self):
        self.assertEqual(len(laf.HEADER), 64)
        self.assertEqual(laf.WEST + laf.COLS * 64, 448000)
        self.assertEqual(laf.SOUTH + laf.ROWS * 64, 3772224)
        self.assertEqual(laf.FLAGS, 67564)
        self.assertEqual(laf.KINDS, 1166060)
        self.assertEqual(laf.SIZE, 1303372)

    def test_rejects_other_editions_and_links(self):
        with tempfile.TemporaryDirectory() as folder:
            path = Path(folder) / "original"
            link = Path(folder) / "alias"
            path.write_bytes(b"LAF1")
            pin = 4, hashlib.sha256(b"LAF1").hexdigest()
            self.assertEqual(laf.verified(path, pin), b"LAF1")
            link.symlink_to(path)
            with self.assertRaises(ValueError):
                laf.verified(link, pin)
            path.write_bytes(b"LAF2")
            with self.assertRaises(ValueError):
                laf.verified(path, pin)
            path.write_bytes(b"LAF")
            with self.assertRaises(ValueError):
                laf.verified(path, pin)


if __name__ == "__main__":
    unittest.main()
