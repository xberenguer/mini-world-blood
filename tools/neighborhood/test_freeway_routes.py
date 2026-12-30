"""Synthetic VFR1 tests. Supply the original pair for the optional packet test."""
from hashlib import sha256
import os
from pathlib import Path
import unittest

from . import freeway_routes as c


class FreewayRoutes(unittest.TestCase):
    def test_packet_identity(self):
        self.assertEqual(c.crc32c(b"123456789"), 0xe3069283)
        self.assertEqual((c.ROW.size, c.SIZE), (48, 1216))
        with self.assertRaises(ValueError):
            c.build(b"VFO1", b"VFC1")

    def test_edges(self):
        for n in (1, 36, 487, 488, 1410):
            for edge in (c.H-2318462, 2321530):
                a, b = c.cut_range(n, edge)
                self.assertTrue(0 <= a <= b <= n and b-a <= 4)
        for n in (0, 3100):
            with self.assertRaises(ValueError):
                c.cut_range(n, 1700000)

    def test_no_borrowing_from_another_day(self):
        source = [240]*168
        target = [60]*168
        target[23] = 260
        result = c.distribute(source, 3, 2318462, target)
        self.assertLess(result[23], target[23])
        self.assertEqual(sum(result[:24]), sum(target[:24]))
        self.assertEqual(result[24:], target[24:])
        self.assertEqual(target[23], 260)
        with self.assertRaises(ValueError):
            c.distribute(source, 3, 2318462, [200]*168)

    def test_civil_clock_neighbours(self):
        source = [1200]*168
        source[1] = 180
        for delta in (2318462, -2321530):
            self.assertLessEqual(c.capacity(source, 3, delta, 1), 120)
            result = c.distribute(source, 3, delta, [80]*168)
            self.assertEqual(result, [80]*168)

    @unittest.skipUnless(os.getenv("VFR_INPUTS"), "set VFR_INPUTS to the original pack directory")
    def test_original_packets(self):
        root = Path(os.environ["VFR_INPUTS"])
        vfo = c.packet(root/"mountain-traffic.bin", c.VFO)
        vfc = c.packet(root/"freeway-interior.bin", c.VFC)
        result = c.build(vfo, vfc)
        self.assertEqual(sha256(result).hexdigest(),
                         "90000d6871fb3ded73aa44e45a373f0d1608c98c6544362643b6c95b385df5a7")
        self.assertEqual(c.crc32c(result[64:]), 935250561)
        rows = list(c.ROW.iter_unpack(result[64:c.TABLE]))
        for direction, chain in enumerate(c.CHAINS):
            parts = rows[5*direction:5*direction+5]
            self.assertEqual(tuple(row[0] for row in parts), chain)
            for a, b in zip(parts, parts[1:]):
                self.assertEqual(a[1], b[1])
                self.assertEqual(a[8]+a[2], b[8]+b[2])
                self.assertEqual(a[2]+a[5]-b[2]-b[4], 1800)
            target = c.WEEK.unpack_from(vfo, 10497716+336*177)
            week = c.WEEK.unpack_from(result, c.TABLE+336*direction)
            self.assertEqual(sum(week), 45150)
            self.assertEqual(sum(max(0, n-t) for n, t in zip(week, target)), (182, 0)[direction])
            for day in range(0, 168, 24):
                self.assertEqual(sum(week[day:day+24]), sum(target[day:day+24]))
        with self.assertRaises(ValueError):
            c.build(vfo, vfc[:-1])
        with self.assertRaises(ValueError):
            c.build(vfo, vfc+b"0")
        with self.assertRaises(ValueError):
            c.build(vfo, vfc[:96]+bytes([vfc[96] ^ 1])+vfc[97:])


if __name__ == "__main__":
    unittest.main()
