"""Offline tests using fabricated observations only. Run directly with Python 3."""

import json
import struct
import sys
import tempfile
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import rainbook as rb

T = 1707170160  # 21:56 UTC


class RainbookTest(unittest.TestCase):
    def setUp(self):
        self.directory = tempfile.TemporaryDirectory()
        self.addCleanup(self.directory.cleanup)
        self.path = Path(self.directory.name) / "input"

    def test_hourly(self):
        self.path.write_text(
            "station,valid,p01i,wxcodes,metar\n"
            "LAS,2024-02-05 21:33,0.11,RA,KLAS 052133Z RA RMK P0011\n"
            "LAS,2024-02-05 21:56,0.14,-RA,KLAS 052156Z -RA RMK P0014 60023\n"
            "LAS,2024-02-05 22:56,T,M,KLAS 052256Z RMK P0000\n"
            "LAS,2024-02-05 23:56,0.00,M,KLAS 052356Z RMK P////\n"
        )
        self.assertEqual(
            list(rb.iem(self.path)),
            [(1, T, T, 14, 1, 0), (1, T + 3600, T + 3600, rb.TRACE, 0, 0)],
        )

    def test_malformed(self):
        self.path.write_text(
            "station,valid,p01i,wxcodes,metar\n"
            "LAS,2024-02-05 21:56,0.01,M,KLAS 052156Z RMK P0000\n"
        )
        with self.assertRaises(ValueError):
            list(rb.iem(self.path))
        for rows in [
            [],
            [(1, T, T - 1, 0, 0, 0)],
            [(2, T, T, 0, 0, 0)],
            [(1, T, T, 2, 0, 0), (1, T, T, 1, 0, 0)],
        ]:
            with self.assertRaises(ValueError):
                rb.encode(rows, [])

    def test_live_trace_and_known_time(self):
        row = {
            "icaoId": "KLAS",
            "metarType": "METAR",
            "rawOb": "METAR KLAS 052156Z -RA RMK P0000",
            "receiptTime": "2024-02-05T21:58:00.200Z",
            "obsTime": T,
            "precip": 0.005,
            "wxString": "-RA",
        }
        self.path.write_text(json.dumps([row, dict(row, metarType="SPECI")]))
        a = [(1, T, T, rb.TRACE, 1, 0)]
        b = list(rb.awc(self.path))
        self.assertEqual(b, [(1, T, T + 121, rb.TRACE, 1, 1)])
        data = rb.encode(a + b, [])
        self.assertEqual(rb.encode(b + a, []), data)
        self.assertEqual(len(data), 80)
        self.assertEqual(rb.HEAD.unpack_from(data)[3:8], (0, 0, 1, 0, 0))
        self.assertEqual(rb.ROW.unpack_from(data, 64), (T, T + 121, rb.TRACE, 1, 1))
        self.assertEqual(int.from_bytes(data[-4:], "little"), rb.crc32c(data[:-4]))

    def test_radar(self):
        b = bytearray(b"\xff" * rb.MWX_SIZE)
        struct.pack_into(
            "<4s31I",
            b,
            0,
            b"MWX1",
            rb.MWX_SIZE,
            32611,
            320000,
            4032000,
            384,
            320,
            1000,
            8,
            T,
            1,
            0,
            600,
            1200,
            18,
            0,
            T,
            0,
            0,
            0,
            0,
            T + 180,
            0,
            0,
            0,
            0,
            2,
            0,
            0,
            0,
            0,
            0,
        )
        b[135:-4:8] = bytes(122880)
        p = 128 + 8 * (384 * 38 + 345)
        for offset, code in [(p, 600), (p + 8, 0)]:
            struct.pack_into("<H", b, offset, code)
            b[offset + 7] = 1
        struct.pack_into("<I", b, len(b) - 4, rb.crc32c(bytes(b[:-4])))
        self.path.write_bytes(b)
        scans = list(rb.mwx(self.path))
        self.assertEqual(scans[0][:2], (T, T + 180))
        self.assertEqual(
            struct.unpack_from("<3H", scans[0][2], 2 * (96 * 38 + 57)), (600, 0, 65535)
        )
        packed = rb.encode([], scans + scans)
        self.assertEqual(len(packed), rb.STRIDE + 68)
        b[p] ^= 1
        self.path.write_bytes(b)
        with self.assertRaises(ValueError):
            list(rb.mwx(self.path))


if __name__ == "__main__":
    unittest.main()
