"""No display media or network access required."""
import hashlib
import json
from pathlib import Path
import struct
import tempfile
import unittest

import pack_sphere as led


def directory(data):
    """Independent test reader for directory layout, byte extent and CRC."""
    if not 12 <= len(data) <= 64 * 1024 * 1024:
        raise ValueError("size")
    magic, count = struct.unpack_from("<4sI", data)
    width = {b"LED2": 8, b"LED3": 12, b"LED4": 12}.get(magic)
    if not width or not 1 <= count <= 512 or len(data) < 12 + width * count:
        raise ValueError("header")
    end = 8 + count * width
    rows = []
    seen = set()
    for i in range(count):
        pos = 8 + width * i
        key, frames = struct.unpack_from("<II", data, pos)
        ticks = 15000 if width == 8 else struct.unpack_from("<I", data, pos + 8)[0]
        if not key or key in seen or (magic != b"LED4" and rows and key <= rows[-1][0]):
            raise ValueError("ID")
        if not 2000 <= ticks <= 15000 or frames*ticks < 120000 or (width == 8 and frames > 480):
            raise ValueError("duration")
        seen.add(key)
        rows.append((key, frames, ticks))
        end += 11139 * frames
    if len(data) != end + 4:
        raise ValueError("extent")
    if led.crc32c(memoryview(data)[:end]) != struct.unpack_from("<I", data, end)[0]:
        raise ValueError("CRC")
    return rows


def sample(rows, ms):
    remaining = (ms * 120) % sum(n * ticks for _, n, ticks in rows)
    for key, n, ticks in rows:
        if remaining < n * ticks:
            return key, remaining // ticks
        remaining -= n * ticks
    raise AssertionError("outside cycle")


class MotionPack(unittest.TestCase):
    def setUp(self):
        folder = tempfile.TemporaryDirectory(dir=Path(__file__).resolve().parent)
        self.addCleanup(folder.cleanup)
        self.root = Path(folder.name)
        self.manifest = self.root / "manifest.json"

    def clip(self, key=7, fps=8, count=8, offset=3*(30*64+32)):
        raw = bytearray(led.FRAME * count)
        for i in range(count):
            raw[led.FRAME*i + offset] = (key + i*31) % 251
        video = self.root / f"{key}.rgb"
        video.write_bytes(raw)
        return dict(id=key, file=video.name, title="Test", source="https://example.org/test",
                    fps=fps, verified=True, motion_reviewed=True, sha256=hashlib.sha256(raw).hexdigest())

    def encode(self, *items, order=None):
        doc = items if order is None else {"recordings": items, "playlist": order}
        self.manifest.write_text(json.dumps(doc))
        return led.pack(self.manifest)

    def test_explicit_physical_order_and_fractional_loop(self):
        # Same header, payload and CRC as led_playlist_fixture in Blood.
        items = [self.clip(7), self.clip(2, 30, 30), self.clip(9, "24000/1001", 25)]
        data = self.encode(*items, order=[9, 2, 7])
        self.assertEqual(data, self.encode(items[1], items[2], items[0], order=[9, 2, 7]))
        self.assertEqual(data[:4], b"LED4")
        self.assertEqual(data[-4:], struct.pack("<I", 0x4433D264))
        rows = directory(data)
        self.assertEqual(rows, [(9, 25, 5005), (2, 30, 4000), (7, 8, 15000)])
        p = 44
        for item in reversed(items):
            raw = (self.root / item["file"]).read_bytes()
            for start in range(0, len(raw), led.FRAME):
                self.assertEqual(data[p:p+11139], bytes(3) + raw[start:start+led.FRAME])
                p += 11139
        self.assertEqual(p, len(data)-4)
        elapsed = 0
        for _ in range(24):
            for key, frames, ticks in rows:
                for i in range(frames):
                    first = (elapsed + 119) // 120
                    elapsed += ticks
                    last = (elapsed - 1) // 120
                    for ms in (first, last, first-73025, last-73025):
                        self.assertEqual(sample(rows, ms), (key, i))
        self.assertEqual(elapsed, 73025 * 120)
        self.assertEqual(sample(rows, 73025), (9, 0))

    def test_old_formats_and_corruption(self):
        data = self.encode(self.clip(0xFFFFFFFF), self.clip(1))
        self.assertEqual(data[:4], b"LED3")
        body = data[32:-4]
        old = bytearray(struct.pack("<4s5I", b"LED2", 2, 1, 8, 0xFFFFFFFF, 8)) + body
        old.extend(struct.pack("<I", led.crc32c(old)))
        explicit = self.encode(self.clip(1), self.clip(0xFFFFFFFF), order=[0xFFFFFFFF, 1])
        for pack, width in ((old, 8), (data, 12), (explicit, 12)):
            first, last = (0xFFFFFFFF, 1) if pack is explicit else (1, 0xFFFFFFFF)
            rows = directory(pack)
            self.assertEqual(rows, [(first, 8, 15000), (last, 8, 15000)])
            self.assertEqual(sample(rows, -1), (last, 7))
            self.assertEqual(sample(rows, 1999), (last, 7))
            self.assertEqual(sample(rows, 2000), (first, 0))
            for at in (8+2*width, -1):
                corrupt = pack.copy()
                corrupt[at] ^= 1
                with self.assertRaisesRegex(ValueError, "CRC"):
                    directory(corrupt)
            for bad in (pack[:10], pack[:-1], pack + b"x"):
                with self.assertRaises(ValueError):
                    directory(bad)
            for a, b in [(0, last), (first, first)] + ([(2, 1)] if pack is not explicit else []):
                bad = pack.copy()
                struct.pack_into("<I", bad, 8, a)
                struct.pack_into("<I", bad, 8+width, b)
                struct.pack_into("<I", bad, len(bad)-4, led.crc32c(bad[:-4]))
                with self.assertRaisesRegex(ValueError, "ID"):
                    directory(bad)

    def test_playlist_requires_every_integer_id_once(self):
        a, b = self.clip(1), self.clip(2)
        for order in ([], [1], [1, 1], [1, 3], [2, 1, 1], [True, 2], [1.0, 2],
                      [0, 2], ["1", 2], [[1], 2], "12", {"1": 2}):
            with self.subTest(order=order), self.assertRaises(ValueError):
                self.encode(a, b, order=order)
        for k in (0, -1, 2**32, True, 2):
            with self.subTest(key=k), self.assertRaises(ValueError):
                self.encode({**a, "id": k}, b, order=[k, 2])
        for doc in ({"recordings": [a]}, {"playlist": [1]}, {"recordings": [a], "playlist": None},
                    {"recordings": [a], "playlist": [1], "playlst": [1]}):
            with self.assertRaises(ValueError):
                led.playlist(doc)
        items = [{"id": i+1} for i in range(512)]
        self.assertEqual(led.playlist(items[::-1]), (b"LED3", items))
        self.assertEqual(led.playlist({"recordings": items, "playlist": list(range(512, 0, -1))}),
                         (b"LED4", items[::-1]))
        for invalid in ([], items + [{"id": 513}]):
            with self.assertRaises(ValueError):
                led.playlist(invalid)

    def test_explicit_preserves_review_and_repeated_exposures(self):
        a = self.clip()
        path = self.root / a["file"]
        raw = bytearray(path.read_bytes())
        raw[led.FRAME:2*led.FRAME] = raw[:led.FRAME]
        path.write_bytes(raw)
        with self.assertRaisesRegex(ValueError, "Unreviewed"):
            self.encode(a, order=[7])
        a["sha256"] = hashlib.sha256(raw).hexdigest()
        data = self.encode(a, order=[7])
        self.assertEqual(directory(data), [(7, 8, 15000)])
        self.assertEqual(data[20:20+11139], data[20+11139:20+2*11139])
        with self.assertRaises(ValueError):
            self.encode({**a, "motion_reviewed": False}, order=[7])
        with self.assertRaisesRegex(ValueError, "Frozen"):
            self.encode(self.clip(offset=0), order=[7])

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
