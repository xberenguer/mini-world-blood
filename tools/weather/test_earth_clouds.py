"""Offline tests for public GFS cloud extraction and the optional GOES layer."""
from datetime import datetime, timezone
import struct
import unittest
from unittest.mock import patch

import numpy as np
from rasterio import Affine

if __package__:
    from . import check_earth_clouds as check, cloud_model as gfs, earth_clouds as earth
else:
    import check_earth_clouds as check
    import cloud_model as gfs
    import earth_clouds as earth


STORM = 1707170160


class Sources(unittest.TestCase):
    def test_interval_rollover(self):
        when = int(datetime(2025, 1, 1, 0, 1, tzinfo=timezone.utc).timestamp())
        a, b = gfs.runs(when)
        self.assertEqual((a.date, a.lead), ("2025010100", 0))
        self.assertEqual((b.date, b.lead), ("2024123118", 6))
        self.assertEqual(a.valid, b.valid)
        self.assertEqual(when-a.valid, 60)
        self.assertEqual(gfs.runs(when+5*3600)[1].lead, 11)
        self.assertRaises(ValueError, gfs.runs, -1)

    def test_instantaneous_whole_column_only(self):
        run = gfs.runs(STORM)[0]
        pressure = b"635:200:d=2024020518:TCDC:600 mb:3 hour fcst:\n"
        target = b"636:400:d=2024020518:TCDC:entire atmosphere:3 hour fcst:\n"
        mean = b"637:600:d=2024020518:TCDC:entire atmosphere:0-3 hour ave fcst:\n"
        self.assertEqual(gfs.locate(pressure+target+mean, run), (400, 200))
        for bad in (pressure+mean, target, target+target+mean,
                    target+mean.replace(b":600:", b":3000000:"), target+mean.replace(b"637", b"638")):
            self.assertRaises(ValueError, gfs.locate, bad, run)

    def test_no_future_input(self):
        recent, prior = gfs.runs(STORM)
        pin = gfs.pins()[recent]
        self.assertLess(max(pin[0]), STORM)
        with patch.object(gfs, "fetch") as fetch:
            self.assertIsNone(gfs.read_field(recent, max(pin[0])-1, None, False, pin))
            fetch.assert_not_called()
        with patch.object(gfs, "read_field", side_effect=[None, (b"", STORM-500)]) as read, \
                patch.object(gfs, "decode", return_value=None):
            self.assertEqual(gfs.prepare(STORM)[0], prior)
            self.assertEqual(read.call_count, 2)
        self.assertRaises(ValueError, gfs.prepare, STORM, None, True)
        self.assertRaises(ValueError, gfs.decode, b"GRIBwrong", prior)

    def test_bounded_request(self):
        class BadResponse:
            headers = {}
            status = 200

            def __enter__(self):
                return self

            def __exit__(self, *args):
                pass

        with patch.object(gfs, "urlopen", return_value=BadResponse()) as request:
            self.assertRaises(ValueError, gfs.fetch, "example", (100, 400))
            self.assertEqual(request.call_args.args[0].get_header("Range"), "bytes=100-499")
            BadResponse.status = 206
            self.assertRaises(ValueError, gfs.fetch, "example", (100, 400))


class Coverage(unittest.TestCase):
    def test_accepted_centres_and_partial_edges(self):
        mask = np.full((160, 384), 3, np.uint8)
        q = np.zeros_like(mask)
        mask[5, 3] = 1
        q[4, 2] = 6
        mask[12, 30] = 255
        transform = Affine(.25, 0, -185.125, 0, -.25, 54.125)
        covered = earth.sample_mask(mask, q, transform, 4326)
        self.assertEqual(covered[5, 3], 0)
        self.assertEqual(covered[4, 2], 255)
        self.assertEqual(covered[12, 30], 255)
        self.assertEqual(covered[30, 10], 100)
        self.assertEqual(covered[-1, -1], 255)

    def test_coverage_registration(self):
        target = STORM+1
        run = gfs.runs(target)[0]
        grid = np.zeros((721, 1440), dtype="u1")
        local = np.full((160, 384), 255, dtype="u1")
        local[60, 19:21] = [12, 13]
        model = earth.packet(b"ECL1", grid, target, 0, run.valid, run.valid+3600, run.cycle, target-50)
        mask = earth.packet(b"ECM1", local, target, 0, target-120, target+1081, target-270, target-25)
        self.assertEqual(check.check_pair(model, mask)[1][3], 2)
        for lon, expected in ((179.75, 12), (-180, 13), (180, 13)):
            col = (int((lon+180)*4)-1420) % 1440
            self.assertEqual(mask[64+60*384+col], expected)
        changed = bytearray(mask)
        changed[64] = 140
        self.assertRaises(ValueError, check.verify, changed)
        struct.pack_into("<I", changed, len(changed)-4, check.checksum(changed[:-4]))
        self.assertRaises(ValueError, check.verify, changed)
        self.assertRaises(ValueError, check.verify, model[:-1])
        self.assertRaises(ValueError, earth.packet, b"ECM1", local, target, 1,
                          target-1201, target, target-1300, target-100)


if __name__ == "__main__":
    unittest.main()
