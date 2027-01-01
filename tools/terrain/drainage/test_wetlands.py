"""Offline tests for the Wetlands mask. WETLANDS_VECTOR opts into real geometry."""

import gzip
import io
import os
import struct
import unittest
from pathlib import Path
from unittest.mock import patch

import numpy as np
import shapely as sh

from ..premises.layers import LEFT, TOP, Survey
from ..south_district.grid import utm
from . import wetlands as w
from .discharge import Discharge
from .scene import Map, screen
from .surfaces import PBF, TAG, Cover


class Flat:
    def rise(self, x, y):
        return np.zeros_like(x)

    def faces(self, x, y):
        return np.zeros((len(x), 4), dtype="u1")

    def kind(self, x, y):
        return np.where(x % 11 == 0, 2, np.where(y % 13 == 0, 3, 0))


def example():
    scene = Map.__new__(Map)
    scene.survey = Flat()
    scene.zones, scene.cells, scene.meta, scene.records = [], [], [], []
    scene.rivers = Discharge(None)
    cover = scene.cover = Cover.__new__(Cover)
    cover.ids = np.array([*w.BRIDGES, 4])
    cover.kind = np.array([3, 3, 3, 4])
    cover.width = np.array([4.5, 4.5, 4.5, 0])
    cover.shape = np.array(
        [sh.LineString([(x, 3995800), (x, 3996100)]) for x in (680030, 680090, 680135)]
        + [sh.box(680050, 3995940, 680065, 3995990)]
    )
    cover.idx = sh.STRtree(cover.shape)
    return scene


def decode(block):
    k = block["key"].astype("i8")
    x = LEFT + (k >> 16) % 128 * 256 + k % 256
    y = TOP + (k >> 16) // 128 * 256 + (k >> 8) % 256
    return x, y, *utm(x, y)


class Wetlands(unittest.TestCase):
    def test_unreviewed_vector(self):
        with (
            patch.object(gzip, "open", return_value=io.BytesIO(b"other")),
            self.assertRaisesRegex(ValueError, "edition"),
        ):
            w.read("unused")

    def test_cover_required(self):
        scene = example()
        scene.cover = None
        with self.assertRaisesRegex(ValueError, "cover"):
            w.add(scene, "unused", screen)
        scene = example()
        scene.cover.kind[1] = 1
        with self.assertRaisesRegex(ValueError, "bridge"):
            w.add(scene, "unused", screen)

    def test_local_only(self):
        east, north = np.array([(e, n) for _, e, n in w.PINS]).T
        np.testing.assert_array_equal(w._section(east, north, "wash"), np.arange(2, 7))
        self.assertTrue(np.all(w._section(east, north, "duck") == 1))
        # The first point is upstream of the merge, the next at the overflow.
        e, n = np.array([679990, 685936]), np.array([3995952, 3997290])
        self.assertFalse(w._section(e, n, "wash").any())
        self.assertNotIn("09419756", [site for site, _, _ in w.PINS])

    def test_zero_gap_and_registration(self):
        rivers = Discharge(None)
        self.assertEqual(w._record(rivers, 2), (0, 0, []))
        short, e, n = w.PINS[0]
        key = "USGS-" + short
        rows = [(1796200200, 0, None), (1796202900, 1234, None)]
        rivers.stations[key] = sh.Point(e, n)
        rivers.periods[key], rivers.rows[key] = 900, rows
        self.assertEqual(w._record(rivers, 2), (int(short), 900, rows))
        rivers.stations[key] = sh.Point(e + 20, n)
        with self.assertRaisesRegex(ValueError, "gauge"):
            w._record(rivers, 2)

    def test_receivers_and_existing_priority(self):
        scene = example()
        island = sh.box(680105, 3995920, 680120, 3995970)
        water = sh.box(680010, 3995900, 680150, 3996000).difference(island)
        guide = sh.LineString([(680010, 3995950), (680150, 3995950)])
        data = {"wash": (guide, [water])}
        with patch.object(w, "read", return_value=data):
            count = w.add(scene, "unused", screen)
            self.assertGreater(count, 100)
            cells = np.concatenate(scene.cells)
            x, y, e, n = decode(cells)
            self.assertTrue(sh.contains_xy(water, e, n).all())
            self.assertTrue(screen(scene.survey, x, y).all())
            self.assertFalse(scene.cover.protected(water, e, n).any())
            for road in scene.cover.shape[:3]:
                distance = sh.distance(road, sh.points(e, n)).min()
                self.assertGreater(distance, 4.5 + w.CORNER)
            self.assertTrue(np.all(cells["mat"] == 8))
            np.testing.assert_allclose(cells["along"] / 4, e - 680010, atol=0.126)
            self.assertEqual(len(np.unique(cells["key"])), count)
            self.assertEqual(w.add(scene, "unused", screen), 0)
            self.assertEqual(len(scene.zones), len(scene.meta))
            scene = example()
            occupied = cells[::5].copy()
            scene.cells.append(occupied)
            self.assertEqual(w.add(scene, "unused", screen), count - len(occupied))
            self.assertEqual(count, len(np.unique(np.concatenate(scene.cells)["key"])))

    def test_bounds_are_cuts_not_connectors(self):
        scene = example()
        for name, x, y, limit in [
            ("wash", 685930, 3997290, lambda e, n: (e < 685936) & (n <= 3997290)),
            ("duck", 678040, 3995945, lambda e, n: e > 678040),
            ("duck", 678848, 3995901, lambda e, n: e < 678848),
        ]:
            poly = sh.box(x - 30, y - 17, x + 30, y + 17)
            guide = sh.LineString([(x - 30, y), (x + 30, y)])
            u, v, *_ = w._candidate(scene, screen, name, guide, poly)
            self.assertTrue(limit(*utm(u, v)).all())

    @unittest.skipUnless(os.getenv("WETLANDS_VECTOR"), "private vector not supplied")
    def test_vector(self):
        source = w.read(os.environ["WETLANDS_VECTOR"])
        self.assertEqual([len(source[k][1]) for k in ("wash", "duck")], [49, 6])
        wash, duck = [sh.union_all(source[k][1]) for k in ("wash", "duck")]
        self.assertGreater(wash.distance(duck), 100)
        for _, e, n in w.PINS:
            self.assertLess(wash.distance(sh.Point(e, n)), 40)
        self.assertFalse(duck.intersects(sh.box(678848, 3995750, 679900, 3996100)))
        self.assertFalse(wash.intersects(sh.box(685936, 3997000, 686500, 3997800)))
        self.assertTrue(sh.contains_xy(wash, 678310, 3997380))
        self.assertTrue(sh.contains_xy(duck, 678700, 3995923))


REGISTERED = ("VECTOR", "BASE", "COVER", "USGS", "PRIOR")


def local_cover(path):
    # Stream the pinned file in small groups. Do not retain the valley tree.
    box = sh.box(677940, 3995400, 686010, 3997800)
    rows = []
    with gzip.open(path, "rb") as f:
        if f.read(32) != bytes.fromhex(PBF):
            raise ValueError("wrong cover edition")
        while True:
            batch = []
            for _ in range(1536):
                header = f.read(TAG.size)
                if not header:
                    break
                kind, oid, width, n = TAG.unpack(header)
                batch.append((kind, oid, width, f.read(n)))
            if not batch:
                break
            shapes = sh.from_wkb([row[3] for row in batch])
            for i in np.flatnonzero(sh.intersects(shapes, box)):
                rows.append((*batch[i][:3], shapes[i]))
    c = Cover.__new__(Cover)
    c.kind, c.ids, c.width, c.shape = map(np.asarray, zip(*rows))
    c.idx = sh.STRtree(c.shape)
    return c


@unittest.skipUnless(
    all(os.getenv("WETLANDS_" + k) for k in REGISTERED), "offline survey not supplied"
)
class Registered(unittest.TestCase):
    def test_native_mask(self):
        vector, base, cover, usgs, prior = (
            Path(os.environ["WETLANDS_" + k]) for k in REGISTERED
        )
        scene = example()
        scene.cover, scene.survey = local_cover(cover), Survey(base)
        scene.rivers = Discharge(usgs)
        count = w.add(scene, vector, screen)
        data = np.concatenate(scene.cells)
        self.assertEqual(count, len(np.unique(data["key"])))
        self.assertEqual(len(scene.zones), len(w.PINS) + 2)
        x, y, e, n = decode(data)
        self.assertTrue(screen(scene.survey, x, y).all())
        pts = sh.points(e, n)
        a, b = scene.cover.idx.query(pts, predicate="dwithin", distance=24)
        d = sh.distance(pts[a], scene.cover.shape[b]) - scene.cover.width[b]
        self.assertTrue(np.all(d > 0))
        self.assertTrue(np.all(d[scene.cover.kind[b] == 3] > w.CORNER))
        for name, (_, patches) in w.read(vector).items():
            mask = (data["zone"] == 1) == (name == "duck")
            poly = sh.union_all(patches)
            sh.prepare(poly)
            self.assertTrue(sh.contains_xy(poly, e[mask], n[mask]).all())
        for j, (short, _, _) in enumerate(w.PINS, 2):
            _, _, start, size, site, period, cap, kind, oid = scene.zones[j]
            self.assertEqual((site, cap, kind, oid), (int(short), 0, 0, w.FIRST + j))
            self.assertEqual(period, scene.rivers.periods["USGS-" + short])
            self.assertEqual(
                scene.records[start : start + size], scene.rivers.rows["USGS-" + short]
            )

        # Only inspect prior WDR1 tiles touched by these receivers.
        buf = np.memmap(prior, dtype="u1", mode="r")
        h = struct.unpack_from("<4s15I", buf)
        self.assertEqual(h[0], b"WDR1")
        offsets = buf[64 : h[6]].view("<u4")
        old = buf[h[8] : h[12]].view("<u2").reshape(-1, 4)
        tile = data["key"] >> 16
        for i in np.unique(tile):
            xy = old[offsets[i] : offsets[i + 1], 0]
            self.assertFalse(np.isin(data["key"][tile == i] & 65535, xy).any())
        self.assertEqual(w.add(scene, vector, screen), 0)


if __name__ == "__main__":
    unittest.main()
