"""Offline source, quantisation and wire regression tests for MWX1."""
import contextlib
from dataclasses import replace
from datetime import datetime, timezone
import io
from pathlib import Path
import struct
import tempfile
import unittest
from unittest.mock import patch
from urllib.parse import parse_qs, urlsplit

import numpy as np

if __package__:
    from . import check_mojave_observation as check, mojave_observation as wx, noaa_sources as noaa
else:
    import check_mojave_observation as check
    import mojave_observation as wx
    import noaa_sources as noaa


STORM = 1707170160


class Selection(unittest.TestCase):
    def test_public_replay_includes_only_pinned_measurements(self):
        times = noaa.replay_times()
        self.assertEqual(len(times), 96)
        for first in (1707068640, 1709487840):
            self.assertTrue({first+480*i for i in range(14)}.issubset(times))
        self.assertTrue({1706997360, 1707083760, 1707694080, 1707694560}.issubset(times))
        self.assertTrue({1693696200, 1693696560, 1707094800, 1707166560, 1707173760}.issubset(times))
        self.assertTrue(all(a < b for a, b in zip(times, times[1:])))
        self.assertIn(1693696920, times)
        self.assertNotIn(1798543282, times)
        early = {1676451600, 1677044760, 1677056400, 1677070800, 1678266000}
        self.assertTrue(early.issubset(times))
        for when in times:
            expected = list(range(4 if when in early else 5))
            self.assertEqual(list(noaa.select(noaa.pinned(when), when, False)), expected)

    def test_early_missing_top_never_excuses_a_missing_radar_or_cloud_mask(self):
        items = noaa.pinned(1676451600)
        self.assertEqual(len(items), 4)
        for slot in range(4):
            broken = [s for s in items if s.slot != slot] + [items[(slot+1) % 4]]
            with patch.object(noaa, "pinned", return_value=broken):
                with self.assertRaisesRegex(ValueError, "Missing source"):
                    wx.replay(None, True)

    @patch.object(noaa, "read", side_effect=AssertionError("network during offline replay"))
    def test_replay_rejects_missing_or_corrupt_sources(self, _):
        with tempfile.TemporaryDirectory() as tmp:
            with self.assertRaises(ValueError):
                wx.replay(Path(tmp), True)
        with patch.object(wx, "prepare", return_value=b"corrupt"):
            with self.assertRaisesRegex(ValueError, "checked edition"):
                wx.replay(None, True)

    def test_observed_and_published(self):
        for stamp, mode in check.PIN:
            items = noaa.pinned(stamp, bool(mode))
            self.assertEqual(len(items), 5)
            self.assertEqual(list(noaa.select(items, stamp, bool(mode))), list(range(5)))
            self.assertEqual(noaa.pinned(stamp, not mode), [])
        sources = noaa.pinned(STORM)
        self.assertEqual(list(noaa.select(sources, STORM, True)), [1, 2])
        self.assertEqual(noaa.select(sources, STORM+1201, False), {})
        for i, source in noaa.select(sources, STORM, False).items():
            t = source.observed
            self.assertFalse(source.available(t-1, False))
            self.assertEqual(source.available(t, False), i < 2)
            self.assertTrue(source.available(t+1, False))
            limit = 600 if i < 2 else 1200
            self.assertTrue(source.available(t+limit, False))
            self.assertFalse(source.available(t+limit+1, False))

    def test_require_matching_mask(self):
        data = noaa.select(noaa.pinned(STORM), STORM, False)
        other = replace(data[3], scan="another-interval-0")
        self.assertEqual(list(noaa.select([data[2], other], STORM, False)), [2])
        self.assertFalse(noaa.select([data[3], data[4]], STORM, False))
        fresh = replace(data[2], scan="another-interval-0", observed=STORM-100)
        self.assertEqual(noaa.select([*data.values(), fresh, other], STORM, False), data)

    def test_year_rollover(self):
        when = int(datetime(2025, 1, 1, 0, 1, tzinfo=timezone.utc).timestamp())
        with patch.object(noaa, "read", return_value=(b"<ListBucketResult/>", None)) as reader:
            self.assertEqual(list(noaa.catalogue(when)), [])
        self.assertEqual(reader.call_count, 10)
        queries = [parse_qs(urlsplit(call.args[0]).query) for call in reader.call_args_list]
        self.assertTrue(queries[0]["start-after"][0].endswith("20241231-235100"))
        self.assertTrue(queries[4]["prefix"][0].endswith("2024/366/23/"))
        self.assertTrue(queries[5]["prefix"][0].endswith("2025/001/00/"))

    def test_mixed_hour(self):
        item = noaa.pinned(STORM)[2]
        key = item.key.replace("-M6_G18_", "-M4_G18_")
        with self.assertRaises(ValueError):
            noaa.parse(key, item.size, item.arrival)
        def mixed(url, _):
            prefix = parse_qs(urlsplit(url).query)["prefix"][0]
            if not item.key.startswith(prefix):
                return b"<ListBucketResult/>", None
            date = datetime.fromtimestamp(item.arrival, timezone.utc).isoformat()
            rows = "".join(f"<Contents><Key>{k}</Key><Size>{item.size}</Size>"
                           f"<LastModified>{date}</LastModified></Contents>" for k in (key, item.key))
            return f"<ListBucketResult>{rows}</ListBucketResult>".encode(), None
        with patch.object(noaa, "read", side_effect=mixed):
            self.assertEqual(list(noaa.catalogue(STORM)), [replace(item, sha="")])

    def test_object_guards(self):
        item = noaa.pinned(STORM)[0]
        for key in (item.key+"x", item.key.replace("_G18_", "_G16_"), "../"+item.name):
            with self.assertRaises(ValueError):
                noaa.parse(key, item.size, STORM)
        with self.assertRaises(ValueError):
            noaa.parse(item.key, item.size, 1)
        with self.assertRaises(ValueError):
            noaa.outside(noaa.ROOT/"observation.bin")
        with tempfile.TemporaryDirectory() as td, patch.object(noaa, "read") as reader:
            self.assertRaises(ValueError, noaa.obtain, item, Path(td), True)
            (Path(td)/item.name).write_bytes(b"wrong")
            self.assertRaises(ValueError, noaa.obtain, replace(item, size=5), Path(td), True)
            self.assertRaises(ValueError, wx.prepare, STORM+1, False, Path(td), True)
            reader.assert_not_called()


class Codes(unittest.TestCase):
    def test_radar(self):
        rates = np.array([-3, -1, -.00002, 0, 3.8, 200, 655.35, 900, np.nan])
        self.assertEqual(wx.radar_codes(0, rates).tolist(),
                         [65535, 65535, 0, 0, 380, 20000, 65534, 65534, 65535])
        echo = np.array([-999, -99, -32, -5, 0, 31.5, 95, 96, np.inf])
        self.assertEqual(wx.radar_codes(1, echo).tolist(), [255, 0, 1, 54, 64, 127, 254, 254, 255])

    def test_clear_cloud_and_invalid(self):
        mask = np.full((3, 3), 3, dtype="u1")
        q = np.zeros_like(mask)
        mask[1, 1] = 0
        mask[0, 0] = 255
        fraction, center = wx.mask_codes(mask, q)
        self.assertEqual((fraction.item(), center.item()), (88, 0))
        mask[:] = 0
        mask[1, 1] = 2
        fraction, center = wx.mask_codes(mask, q)
        self.assertEqual((fraction.item(), center.item()), (11, 2))
        q[1, 1] = 1
        fraction, center = wx.mask_codes(mask, q)
        self.assertEqual((fraction.item(), center.item()), (255, 0))
        q[:] = mask[:] = 0
        self.assertEqual(wx.mask_codes(mask, q)[0].item(), 0)

    def test_optical_limits(self):
        for dtype, day in (("u1", 0), ("<u2", 2)):
            q = np.array([day]*6+[1]*4+[6, 1, 1], dtype=dtype)
            z = np.array([49, 50, 5000, 5001, 15849, 65535, 99, 100, 800, 1600, 250, 250, 250])
            sun = np.array([34]*6+[-7]*6+[1])
            center = np.array([2]*11+[1, 3])
            with contextlib.redirect_stdout(io.StringIO()):
                values = wx.cod_codes(z, q, .01, center, sun)
            self.assertEqual(values.tolist(), [65535, 50, 5000, 65535, 65535, 65535, 65535,
                                               100, 800, 65535, 65535, 65535, 65535])
        self.assertRaises(ValueError, wx.quality_layout, "COD", "uint16", 65535, {})
        self.assertTrue((wx.solar_altitude(STORM) > 26).all())
        self.assertTrue((wx.solar_altitude(1798543282) < -1).all())

    def test_cloud_height(self):
        raw = np.array([8200, 65535, 8200, 8200, 20000, 20500])
        quality = np.array([0, 0, 1, 0, 0, 0])
        center = np.array([3, 3, 3, 0, 2, 3])
        self.assertEqual(wx.height_codes(raw, quality, 1, center).tolist(), [82, 255, 255, 255, 200, 255])


class Format(unittest.TestCase):
    def test_partial_coverage_and_corruption(self):
        self.assertEqual(check.checksum(b"123456789"), 0xe3069283)
        cells = np.empty((320, 384), dtype=wx.SITE)
        cells[:] = (65535, 255, 255, 65535, 255, 0)
        with self.assertRaises(ValueError):
            wx.encode(STORM, False, {}, cells)
        cells[0, 0]["rain"] = 0
        data = noaa.select(noaa.pinned(STORM), STORM, False)
        with contextlib.redirect_stdout(io.StringIO()):
            packet = wx.encode(STORM+1, False, data, cells)
        self.assertEqual(check.verify(packet)[1], [1, 0, 0, 0, 0])
        self.assertEqual(struct.unpack_from("<HBBHBB", packet, 128), (0, 255, 255, 65535, 255, 1))
        self.assertRaises(ValueError, check.verify, packet[:-1])
        broken = bytearray(packet)
        broken[135] = 0
        self.assertRaises(ValueError, check.verify, broken)
        struct.pack_into("<I", broken, len(packet)-4, check.checksum(broken[:-4]))
        self.assertRaises(ValueError, check.verify, broken)


if __name__ == "__main__":
    unittest.main()
