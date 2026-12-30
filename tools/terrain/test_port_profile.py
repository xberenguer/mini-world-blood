"""Synthetic profiles only. No stored observations, station log or network."""
import unittest

if __package__:
    from .port_observations import HEADER, RECORD, crc32c
    from .port_traffic import point
    from .port_profile import GATES, crossing, profile
else:
    from port_observations import HEADER, RECORD, crc32c
    from port_traffic import point
    from port_profile import GATES, crossing, profile
import struct


class ProfileTests(unittest.TestCase):
    def test_count_a_shared_endpoint_once_in_both_directions(self):
        for pair in GATES.values():
            x, y = [(a+b) / 2 for a, b in zip(*pair)]
            start, center, end = (x, y-10), (x, y), (x, y+10)
            self.assertEqual(crossing(pair, start, center), 1)
            self.assertEqual(crossing(pair, center, end), 0)
            self.assertEqual(crossing(pair, end, center), 0)
            self.assertEqual(crossing(pair, center, start), -1)
            self.assertEqual(crossing(pair, start, start), 0)
            self.assertEqual(crossing(pair, (x+600, y-500), (x+600, y+500)), 0)

    def test_daily_aggregation_and_checksum(self):
        a = point(5040, -36760)
        b = point(5040, -36680)
        track = RECORD.pack(0, 10, a, b, 0, 0, 300, 100, 4, 0, 80, 80, 0, 0)
        size = 5784 + len(track) + 4
        raw = HEADER.pack(b"PAI1", size, 1790726400, 1440, 1)
        raw += struct.pack("<1441I", 5784, *([size-4]*1440)) + track
        data = raw + struct.pack("<I", crc32c(raw))
        spans, seconds, peak, counts = profile(data)
        self.assertEqual((spans, seconds, peak), (1, 10, 1))
        self.assertEqual(dict(counts), {("Queens", 4): [(1, 300, 100, 80)]})
        for bad in (data[:-1], bytes(len(data)), data[:100]):
            with self.assertRaises(ValueError):
                profile(bad)


if __name__ == "__main__":
    unittest.main()
