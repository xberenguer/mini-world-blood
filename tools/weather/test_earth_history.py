"""Offline tests. Pass --generated DIR to check all records and the eight original replays."""
import argparse
from dataclasses import replace
from hashlib import sha256
from pathlib import Path
import struct
import sys
from tempfile import TemporaryDirectory
import unittest
from unittest.mock import patch

if __package__:
    from . import check_earth_clouds as check, earth_history as history, noaa_sources as noaa
else:
    import check_earth_clouds as check
    import earth_history as history
    import noaa_sources as noaa


GENERATED = None
HEADER = struct.Struct("<4s15I")
ORIGINAL = ("8a67844a4ee195639974b2031df46d1b5544ecb1e76fbd813e801ae882e9cf6a",
            "6db798187241c44750e7db188b100ad5d897eab1b649ec9dae97b64130cbe860")


class History(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.scenes = list(history.scenes())

    def test_pinned_sources(self):
        stamps = [s.request for s in self.scenes]
        self.assertEqual(len(stamps), 96)
        self.assertEqual(stamps, sorted(set(noaa.replay_times())))
        self.assertEqual(len({t//3600 for t in stamps}), 57)
        self.assertEqual(len({s.source.sha for s in self.scenes}), 95)
        late = [s for s in self.scenes if s.receipt]
        self.assertEqual(len(late), 36)
        for s in self.scenes:
            self.assertTrue(s.source.available(s.request, False))
            self.assertEqual(s.source.available(s.request, True), not s.receipt)
        for s in late:
            self.assertLessEqual(s.source.arrival, s.receipt)
            self.assertLessEqual(s.source.arrival-s.request, 83)
        old = {t for t, mode in check.PINS if not mode}
        self.assertEqual(len(old), 8)
        self.assertTrue(old <= {s.request for s in self.scenes if not s.receipt})

    def test_publication_boundary_and_camera_clocks(self):
        a, b = self.scenes[43:45]
        self.assertEqual((a.request, b.request), (1707099600, 1707099660))
        self.assertEqual(a.source, b.source)
        self.assertEqual((a.source.observed, a.source.arrival), (1707099536, 1707099607))
        self.assertEqual((a.receipt, b.receipt), (1798574988, 0))
        for s, receipt in ((a, 0), (a, a.source.arrival-1), (a, 4102444800), (b, a.receipt)):
            self.assertRaises(ValueError, replace, s, receipt=receipt)
        self.assertRaises(ValueError, replace, a, request=a.source.observed-1)
        self.assertRaises(ValueError, replace, b, request=b.source.observed+1201)
        by_time = {s.request: s.source for s in self.scenes}
        for t, lag in ((1707069600, 1), (1709488800, 0), (1773698400, 49), (1774044000, 27)):
            self.assertEqual(by_time[t].arrival-t, lag)
            self.assertEqual(by_time[t].available(t+16, True), lag <= 16)

    def test_corrupt_inventory_and_short_archive(self):
        with TemporaryDirectory() as folder:
            path = Path(folder)/"bad"
            path.write_bytes(history.INPUTS.read_bytes()[:-1])
            with patch.object(history, "INPUTS", path):
                self.assertRaises(ValueError, history.inventory)
            with patch.object(noaa, "read", side_effect=AssertionError("unexpected network")):
                self.assertRaises(ValueError, next, history.observations(path))
                self.assertRaises(ValueError, history.verify, Path(folder), path)

    def test_hindsight_validation_even_with_recomputed_crc(self):
        scene, following = self.scenes[43:45]
        h = [b"ECW1", 61508, 4326, 384, 160, 4, 1, 18, 1707099600, 1707099536, 1707100737,
             scene.start, 1707099607, 2, 1798574988, 0]

        def sample(header, code=0):
            # One synthetic valid cell amid unknowns. No source payload is embedded.
            msg = HEADER.pack(*header)+bytes([code])+b"\xff"*61439
            return msg+struct.pack("<I", check.checksum(msg))

        record = sample(h)
        history.verify_west(record, scene)
        self.assertRaises(ValueError, check.verify, record)
        self.assertRaises(ValueError, history.verify_west, record, following)
        self.assertRaises(ValueError, history.verify_west, record[:-1], scene)
        self.assertRaises(ValueError, history.verify_west, record[:-4]+bytes(4), scene)
        for code in (101, 254, 255):
            self.assertRaises(ValueError, history.verify_west, sample(h, code), scene)
        for i, value in ((0, b"ECM1"), (2, 32611), (8, following.request), (9, h[9]+1),
                         (10, h[10]+1), (11, h[11]-1), (12, scene.request), (13, 0),
                         (14, scene.receipt+1), (15, 1)):
            bad = h.copy()
            bad[i] = value
            self.assertRaises(ValueError, history.verify_west, sample(bad), scene)

    def test_generated_history(self):
        if GENERATED is None:
            self.skipTest("Use --generated DIR to inspect the external history streams")
        paths = [GENERATED/history.MODEL, GENERATED/history.WEST]
        self.assertEqual([p.stat().st_size for p in paths], [99677568, 5904768])
        all_rows = [sha256(), sha256()]
        original = [sha256(), sha256()]
        extra, _ = history.inventory()
        distinct, scans = {}, {}
        with paths[0].open("rb") as models, paths[1].open("rb") as masks:
            for scene in self.scenes:
                t, s = scene.request, scene.source
                model, west = models.read(1038308), masks.read(61508)
                m, w = HEADER.unpack_from(model), HEADER.unpack_from(west)
                self.assertEqual((m[0], m[8], m[13]), (b"ECL1", t, 0))
                self.assertEqual((m[9], m[10]), (t//3600*3600, t//3600*3600+3600))
                self.assertLessEqual(m[12], t)
                key = m[11], (m[9]-m[11])//3600
                if key in extra:
                    arrivals, _, _ = extra[key]
                    self.assertEqual(arrivals[1], m[12])
                    self.assertLessEqual(max(arrivals), t)
                body = sha256(model[64:-4]).digest()
                self.assertEqual(distinct.setdefault(key, body), body)
                self.assertEqual(w[8:13], (t, s.observed, s.observed+1201, scene.start, s.arrival))
                if s.arrival <= t:
                    self.assertEqual((w[0], *w[13:]), (b"ECM1", 0, 1420, 144))
                else:
                    self.assertEqual((w[0], *w[13:]), (b"ECW1", 2, scene.receipt, 0))
                mask = sha256(west[64:-4]).digest()
                self.assertEqual(scans.setdefault(s.sha, mask), mask)
                for i, data in enumerate((model, west)):
                    all_rows[i].update(data)
                    if (t, 0) in check.PINS:
                        self.assertEqual(sha256(data).hexdigest(), check.PINS[t, 0][i])
                        original[i].update(data)
            self.assertEqual((models.read(1), masks.read(1)), (b"", b""))
        self.assertEqual((len(distinct), len(scans)), (57, 95))
        self.assertTrue(extra.keys() <= distinct.keys())
        self.assertEqual(tuple(d.hexdigest() for d in original), ORIGINAL)
        self.assertEqual([d.hexdigest() for d in all_rows], [digest for _, _, digest in history.PINS])


if __name__ == "__main__":
    parser = argparse.ArgumentParser(add_help=False)
    parser.add_argument("--generated", type=Path)
    args, remaining = parser.parse_known_args()
    GENERATED = args.generated
    unittest.main(argv=[sys.argv[0], *remaining])
