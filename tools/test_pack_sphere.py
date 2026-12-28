"""No display media or network access required."""
import hashlib
import json
from pathlib import Path
import struct
import tempfile
import unittest

import pack_sphere as led


class MotionPack(unittest.TestCase):
    def setUp(self):
        folder = tempfile.TemporaryDirectory()
        self.addCleanup(folder.cleanup)
        self.root = Path(folder.name)
        self.manifest = self.root / "manifest.json"

    def clip(self, key=7, fps=8, count=8, offset=3*(30*64+32)):
        raw = bytearray(led.FRAME * count)
        for i in range(count):
            raw[led.FRAME*i + offset] = (i*31) % 251
        video = self.root / f"{key}.rgb"
        video.write_bytes(raw)
        return dict(id=key, file=video.name, title="Test", source="https://example.org/test",
                    fps=fps, verified=True, motion_reviewed=True, sha256=hashlib.sha256(raw).hexdigest())

    def encode(self, *items):
        self.manifest.write_text(json.dumps(items))
        return led.pack(self.manifest)

    def test_rates_and_directory(self):
        data = self.encode(self.clip(9, 30, 30), self.clip(2, "24000/1001", 24))
        self.assertEqual(struct.unpack_from("<4s7I", data),
                         (b"LED3", 2, 2, 24, 5005, 9, 30, 4000))
        self.assertEqual(len(data), 32 + 54*(led.FRAME+3) + 4)
        self.assertEqual(struct.unpack_from("<I", data, len(data)-4)[0], led.crc32c(data[:-4]))
        self.assertEqual(led.crc32c(b"123456789"), 0xE3069283)
        self.assertEqual(led.period("60000/1001"), 2002)
        for value in (0, 61, "29.97", "1/0", True, 23.976, None):
            with self.subTest(value=value), self.assertRaises(ValueError):
                led.period(value)

    def test_only_visible_motion(self):
        for count, offset in ((1, 6000), (7, 6000), (8, 0), (8, led.FRAME-1)):
            with self.subTest(count=count, offset=offset), self.assertRaises(ValueError):
                self.encode(self.clip(count=count, offset=offset))

    def test_frozen_tail(self):
        item = self.clip(count=16)
        video = self.root / item["file"]
        raw = video.read_bytes()[:8*led.FRAME] + bytes(8*led.FRAME)
        item["sha256"] = hashlib.sha256(raw).hexdigest()
        video.write_bytes(raw)
        with self.assertRaisesRegex(ValueError, "Frozen"):
            self.encode(item)

    def test_missing_review_changed_frame_wrong_id_and_outside_files(self):
        row = self.clip()
        for k, v in (("verified", 1), ("motion_reviewed", False), ("source", ""),
                     ("sha256", "0"*64), ("id", 0), ("id", True), ("id", 2**32),
                     ("file", "../outside.rgb")):
            with self.subTest(k=k, v=v), self.assertRaises(ValueError):
                self.encode({**row, k:v})
        with self.assertRaises(ValueError):
            self.encode(row, row)
        (self.root / row["file"]).write_bytes(b"truncated")
        with self.assertRaises(ValueError):
            self.encode(row)


if __name__ == "__main__":
    unittest.main()
