"""Small deterministic CNP1 layout, ground-mask and file-boundary tests."""
import hashlib
import os
from pathlib import Path
import struct
import sys
import tempfile
import unittest

import numpy as np

if __package__:
    from . import canopy as c
else:
    import canopy as c


class CanopyTests(unittest.TestCase):
    def test_all_five_sheets_tile_one_signed_projection(self):
        owner = np.zeros((c.HEIGHT // 8, c.WIDTH // 16), "u1")
        for band, name in enumerate(c.NAMES[:5], 1):
            for left, top, w, h in c.BANDS[name]:
                x, y = left - c.LEFT, top - c.TOP
                self.assertEqual((x % 16, y % 8, w % 16, h % 8), (0, 0, 0, 0))
                region = owner[y//8:(y+h)//8, x//16:(x+w)//16]
                self.assertEqual(region.size, w * h // 128)
                self.assertFalse(region.any())
                region[:] = band
        self.assertTrue(owner.all())
        for x, y, band in [(-6243, -1664, 5), (-3556, 3199, 5), (-3555, 0, 4),
                           (-868, 0, 4), (-867, 0, 2), (-100, 1535, 2), (-99, 0, 1),
                           (3356, -1, 2), (3356, 1535, 1), (3357, -1, 3), (-867, 1536, 3),
                           (4892, 3199, 3)]:
            self.assertEqual(owner[(y-c.TOP)//8, (x-c.LEFT)//16], band)

    def test_overwritten_ink_and_ground_visibility(self):
        rgb = np.tile(np.array([0x21, 0x43, 0xdc, 0xff], "u1"), (2, 6, 1))
        rgb[0, 0, 2] = 0xdd
        rgb[1, 0, 0] = 0x51
        dst = np.zeros((2, 6), "u2")
        self.assertEqual(c.unpack(dst, rgb, np.array([[0xff, 5, 10]], "u1")), (1, 1))
        self.assertEqual(dst.tolist(), [[0, 0x4321, 0x4321, 0, 0, 0x4321]] * 2)

    def test_every_half_sample_and_class_in_adjacent_blocks(self):
        flags = np.zeros((16, 32), "u2")
        flags[0, 0] = 0x4321
        flags[0, 3] = 0x0010
        flags[7, 15] = 0x4000
        flags[0, 16] = 0x0002
        flags[8, 0] = 0x0100
        counts, pairs = c.encode(flags)
        self.assertEqual(counts.tolist(), [5, 1, 1, 0])
        self.assertEqual(pairs.tolist(), [0x0081, 0x0102, 0x1201, 0x1302, 0xff80, 0x0101, 0x1001])

    def test_registration_directory_and_overlaps(self):
        raw = bytearray(c.header(4)) + bytes(4) + struct.pack("<I", 4) * c.BLOCKS
        raw += bytes([1, 0, 2, 1, 4, 2, 8, 3])
        raw += struct.pack("<I", c.crc32c(raw))
        self.assertEqual(c.validate(raw), 4)
        for bad in (raw[:-1], raw + b"x", raw[:64]):
            with self.assertRaises(ValueError):
                c.validate(bad)
        for pos, value, error in [(8, 0, "registration"), (36, 1, "registration"),
                                  (64, 1, "offsets"), (68, 5, "offsets"),
                                  (c.INDEX_END, 0, "empty"),
                                  (c.INDEX_END + 3, 0, "order"),
                                  (c.INDEX_END + 6, 1, "overlap"), (-1, raw[-1] ^ 1, "CRC32C")]:
            with self.subTest(pos=pos), self.assertRaisesRegex(ValueError, error):
                broken = raw.copy()
                broken[pos] = value
                if pos >= 0:  # A recomputed footer cannot hide corrupt ranges or class masks.
                    struct.pack_into("<I", broken, len(broken)-4, c.crc32c(memoryview(broken)[:-4]))
                c.validate(broken)

    def test_reject_replaced_input_and_preserve_output(self):
        with tempfile.TemporaryDirectory() as folder:
            path = Path(folder) / "pack"
            other = Path(folder) / "redirect"
            data = b"123456789"
            self.assertEqual(c.crc32c(data), 0xe3069283)
            digest = hashlib.sha256(data).hexdigest()
            c.publish(path, data)
            self.assertEqual(c.pinned(path, len(data), digest), data)
            other.symlink_to(path)
            with self.assertRaises(OSError):
                c.pinned(other, len(data), digest)
            for target in (path, other):
                with self.assertRaises(FileExistsError):
                    c.publish(target, b"replacement")
            self.assertEqual(path.read_bytes(), data)
            path.write_bytes(data[::-1])
            with self.assertRaisesRegex(ValueError, "SHA-256"):
                c.pinned(path, len(data), digest)
            with self.assertRaisesRegex(ValueError, "size/type"):
                c.pinned(path, len(data)+1, digest)
            fifo = Path(folder) / "fifo"
            os.mkfifo(fifo)
            with self.assertRaises((ValueError, OSError)):
                c.pinned(fifo, len(data), digest)


if __name__ == "__main__" and sys.argv[1:2] == ["--real"]:
    pack = Path(sys.argv[2])
    del sys.argv[1:3]

    class RealCanopy(unittest.TestCase):
        def test_sealed_payload_and_signed_brush_probes(self):
            raw = c.pinned(pack, c.PACK_SIZE, c.PACK_SHA256)
            self.assertEqual(c.validate(raw), 3875177)
            offsets = np.frombuffer(raw, "<u4", c.BLOCKS + 1, 64)
            pairs = np.frombuffer(raw, "<u2", 3875177, c.INDEX_END)
            hits = np.zeros(4, np.uint64)
            pop = np.array([i.bit_count() for i in range(256)], "u1")
            for kind in range(4):
                hits[kind] = pop[pairs[((pairs >> 8) & 3) == kind] & 255].sum()
            self.assertEqual(hits.tolist(), [94109, 5728818, 2703247, 1944006])
            for x, y, expected in [(-3559, -651, 0x0022), (-3552, -654, 0x2022),
                                   (-868, -300, 0x2222), (-100, 1081, 0x0022),
                                   (49, 84, 0x2020), (3355, 1143, 0x0002),
                                   (4025, 2578, 0), (4026, 2578, 0x3330),
                                   (4063, 2577, 0x0010), (4892, 3177, 0x0044)]:
                u, v = x + 6243, y + 1664
                b = (v // 8) * 696 + u // 16
                flags = 0
                for pair in pairs[offsets[b]:offsets[b+1]].tolist():
                    if pair >> 13 != v % 8 or (pair >> 10) & 3 != (u // 4) % 4:
                        continue
                    for half in (0, 1):
                        if pair & (1 << (2 * (u % 4) + half)):
                            flags |= (1 + ((pair >> 8) & 3)) << (8 * ((pair >> 12) & 1) + 4 * half)
                self.assertEqual(flags, expected, (x, y))


if __name__ == "__main__":
    unittest.main()
