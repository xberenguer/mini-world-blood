"""Synthetic RGB24 fixtures only."""
import hashlib
import json
from pathlib import Path
import struct
import tempfile
import unittest
from unittest.mock import patch

import pack_wall as wall


class WallPack(unittest.TestCase):
    def setUp(self):
        folder = tempfile.TemporaryDirectory(dir=Path(__file__).resolve().parent)
        self.addCleanup(folder.cleanup)
        self.root = Path(folder.name)
        self.manifest = self.root / "manifest.json"
        self.video = self.root / "frames.rgb"

    def clip(self, face="west", fps=8, samples=range(8), col=0, row=0):
        width = 23 if face == "west" else 2
        pixels = bytearray(width * 25 * 3)
        raw = bytearray()
        for sample in samples:
            pixels[3 * (row * width + col) + 2] = sample
            raw.extend(pixels)
        self.video.write_bytes(raw)
        return dict(face=face, fps=fps, file=self.video.name, title="Test",
                    source="https://example.org/clip", verified=True, complete=True,
                    motion_reviewed=True, sha256=hashlib.sha256(raw).hexdigest())

    def encode(self, item):
        self.manifest.write_text(json.dumps(item))
        return wall.pack(self.manifest)

    def test_format_and_exact_rates(self):
        for face, key, fps, count, ticks in (("west", 1, "24000/1001", 24, 5005),
                                             ("east", 2, 8, 8, 15000)):
            with self.subTest(face=face):
                item = self.clip(face, fps, range(count), col=1, row=24)
                data = self.encode(item)
                self.assertEqual(data[:16], struct.pack("<4sIII", b"RWM1", key, count, ticks))
                self.assertEqual(data[16:-4], self.video.read_bytes())
                self.assertEqual(data[-4:], struct.pack("<I", wall.crc32c(data[:-4])))

    def test_openings_only_on_west(self):
        for col, row in ((0, 1), (1, 1), (4, 4), (21, 22)):
            with self.subTest(col=col, row=row), self.assertRaisesRegex(ValueError, "Frozen"):
                self.encode(self.clip(col=col, row=row))
        self.encode(self.clip("east", col=1, row=1))
        self.encode(self.clip(col=22, row=22))
        self.encode(self.clip(col=0, row=2))

    def test_freeze_even_across_second_boundary(self):
        for samples in ([0]*8, [0, 1, 2] + [3]*8 + [4], list(range(8)) + [9]*8):
            with self.assertRaisesRegex(ValueError, "Frozen"):
                self.encode(self.clip(samples=samples))
        self.encode(self.clip(samples=[0]*7 + [1]*7))
        self.encode(self.clip(fps="30000/1001", samples=[0]*29 + [1]))
        with self.assertRaisesRegex(ValueError, "Frozen"):
            self.encode(self.clip(fps="30000/1001", samples=[0]*30 + [1]))

    def test_size_and_duration(self):
        for count in (0, 1, 7):
            with self.assertRaises(ValueError):
                self.encode(self.clip(samples=range(count)))
        item = self.clip()
        with self.video.open("ab") as stream:
            stream.write(b"x")
        with self.assertRaisesRegex(ValueError, "complete RGB24"):
            self.encode(item)
        item = self.clip()
        total = 16 + self.video.stat().st_size + 4
        self.assertEqual(wall.LIMIT, 32 * 1024 * 1024)
        with patch.object(wall, "LIMIT", total):
            self.assertEqual(len(self.encode(item)), total)
        with patch.object(wall, "LIMIT", total - 1), self.assertRaisesRegex(ValueError, "32 MiB"):
            self.encode(item)

    def test_manifest_and_review(self):
        item = self.clip()
        with self.assertRaises(ValueError):
            self.encode([item])
        for field in item:
            with self.subTest(missing=field), self.assertRaises(ValueError):
                self.encode({k: v for k, v in item.items() if k != field})
        for field, value in (("face", "low"), ("verified", 1), ("motion_reviewed", "true"),
                             ("complete", False), ("title", " "), ("source", "invalid"),
                             ("source", "https://"), ("sha256", "0"*64), ("fps", True),
                             ("fps", 8.0), ("fps", "8.0"), ("fps", "1/0"), ("fps", 61),
                             ("file", str(self.video)), ("file", "../frames.rgb")):
            with self.subTest(field=field, value=value), self.assertRaises(ValueError):
                self.encode({**item, field: value})

    def test_symlink_escape(self):
        item = self.clip()
        nested = self.root / "nested"
        nested.mkdir()
        self.manifest = nested / "manifest.json"
        (nested / self.video.name).symlink_to(self.video)
        with self.assertRaises(ValueError):
            self.encode(item)


if __name__ == "__main__":
    unittest.main()
