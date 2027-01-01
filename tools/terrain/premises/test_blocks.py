"""Offline regression tests. No city survey or network required."""

import struct
import tempfile
import unittest
from pathlib import Path

import google_crc32c
import numpy as np

from . import blocks, linqdeck
from .blocksun import ENTRY, NX, NY, X0, Y0, Footprints
from .layers import STAMP, Layer
from .southwest import box


class DistrictTests(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.root = Path(tmp.name)
        self.plate = self.root / "premises-city.bin"
        self.patch = self.root / "premises-relief.bin"

    @staticmethod
    def sun():
        data = bytearray(32 + NX * NY * 2)
        struct.pack_into("<4sI", data, 0, b"SUN1", STAMP)
        data[33] = 0x5F
        return data

    def test_round_trip_across_both_sheets(self):
        layer = Layer()
        x = np.array([-6244, -6243, -1, 0, 4892, 4893, 5280, 5280])
        layer.add(x, 2, 0x605A5F, 0, 177, 128)
        layer.add(0, 2, 0xA9B2B3, 0x242634, 201, 6)
        self.assertEqual(layer.finish(self.root), {"city": 4, "rim": 3})
        saved = self.plate.read_bytes()
        rim = (self.root / "premises-rim.bin").read_bytes()
        reread = blocks.prior(self.root)
        reread.finish(self.root)
        self.assertEqual(self.plate.read_bytes(), saved)
        self.assertEqual((self.root / "premises-rim.bin").read_bytes(), rim)
        with self.assertRaises(ValueError):
            blocks.unpack(self.plate, 1)

    def test_reject_signed_night_even_with_new_checksum(self):
        layer = Layer()
        layer.add(12, 13, 0x808080, 0x554433, 199, 3)
        layer.finish(self.root)
        data = bytearray(self.plate.read_bytes())
        data[-13] = 128
        struct.pack_into(
            "<I", data, len(data) - 4, google_crc32c.value(bytes(data[:-4]))
        )
        self.plate.write_bytes(data)
        with self.assertRaisesRegex(ValueError, "color"):
            blocks.unpack(self.plate, 0)

    def test_exact_footprint_and_independent_open_bits(self):
        f = Footprints()
        f.solid(box(X0 - 1, Y0 - 1, X0 + 2, Y0 + 2), 6)
        f.solid(box(X0 - 3, Y0 + 1, X0 - 1, Y0 + 5), 9)
        f.solid(box(X0, Y0, X0 + 1, Y0 + 1), 2)
        f.receivers(np.array([X0 - 1, X0, X0 + 1]), np.array([Y0, Y0, Y0 + 1]))
        self.assertEqual(f.table(self.sun()).tolist(), [(0, 0, 0x5F, 6, 0x56)])
        with self.assertRaises(ValueError):
            f.cleared(np.zeros(201, dtype=ENTRY))

    def test_incremental_keeps_relief_only_with_original_sources(self):
        sun = self.sun()
        layer = Layer()
        layer.add(0, 0, 4, 0, 255, 2)
        layer.finish(self.root)
        f = Footprints()
        f.solid(box(X0, Y0, X0 + 1, Y0 + 1), 3)
        f.write(sun, self.root)
        record = self.patch.read_bytes()
        restored = Footprints()
        restored.restore(self.root, sun)
        restored.write(sun, self.root)
        self.assertEqual(record, self.patch.read_bytes())
        sun[32] = 1
        with self.assertRaises(ValueError):
            Footprints().restore(self.root, sun)
        layer.add(33, 22, 55, 0, 250, 4)
        layer.finish(self.root)
        with self.assertRaises(ValueError):
            Footprints().restore(self.root, self.sun())

    def test_linq_preserves_facing_shop_and_night(self):
        layer = Layer()
        result = linqdeck.add(layer, None, None)
        self.assertGreater(result["garage"], 1100)
        self.assertGreater(result["station"], 150)
        a = np.concatenate(layer.parts[0])
        k = a["key"]
        x = blocks.LEFT + ((k >> 16) % 128 * 256 + k % 256).astype("i4")
        y = blocks.TOP + ((k >> 23) * 256 + k // 256 % 256).astype("i4")
        self.assertFalse(np.any((y >= 366) & (x >= 820 - ((y - 366) * 3 + 1) // 2)))
        self.assertFalse(np.any(a["night"] & 0xFFFFFF))
        self.assertEqual(len(layer.parts[1]), 0)
