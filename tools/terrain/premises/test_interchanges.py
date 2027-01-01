"""Run with python -B test_interchanges.py and the project on PYTHONPATH.

Set INTERCHANGES_ROOT to the pinned gridyards directory for the optional
Sahara-only test. No installed edition, writes or map bake required.
"""

import os
import unittest
from pathlib import Path
from unittest.mock import patch

import numpy as np
import shapely as sh

if __package__:
    from . import interchanges as ic
else:
    import interchanges as ic


class Ground:
    def rise(self, x, y):
        return np.zeros_like(x)

    def kind(self, x, y):
        return np.zeros_like(x)


class Tests(unittest.TestCase):
    def test_enclosed_only(self):
        spine = sh.LineString([(0, 0), (500, 0)])
        ramp = sh.LineString([(80, 0), (130, 76), (205, 0)])
        open_end = sh.LineString([(250, 0), (292, 50), (325, 4)])
        far = sh.LineString([(400, 0), (450, 380), (500, 0)])
        roads = [spine, ramp, open_end, far]
        faces = ic._islands(roads, roads[1:], [spine])
        self.assertEqual(len(faces), 1)
        self.assertTrue(faces[0].equals(sh.Polygon(ramp.coords)))
        self.assertFalse(ic._islands(roads, [], [spine]))
        self.assertFalse(ic._islands(roads, roads[1:], []))

    def test_lane_path_and_parcel(self):
        lane = {"highway": "motorway", "lanes": "6"}
        link = {"highway": "motorway_link", "lanes": "2"}
        self.assertGreater(ic._clearance(lane), ic._clearance(link))
        self.assertGreaterEqual(ic._clearance({"highway": "motorway"}), 16)
        a, b = 664000, 4000000
        island = sh.box(a + 100, b + 100, a + 300, b + 300)
        strip = sh.LineString([(a + 170, b + 100), (a + 170, b + 300)])
        walk = sh.LineString([(a + 250, b + 100), (a + 250, b + 300)])
        bridge = sh.box(a + 190, b + 200, a + 225, b + 270)
        roads = [ic.layers.project(walk)]
        guards = ([strip, walk, bridge], [ic._clearance(lane), 3, 3], [], roads, [2.5])
        x, y, e, n = ic._receivers([island], a, b, guards)
        self.assertTrue(len(e))
        self.assertGreater(np.min(abs(e - a - 170)), 16)
        self.assertGreater(np.min(abs(e - a - 250)), 3)
        self.assertFalse(sh.dwithin(sh.points(x, y), roads[0], 2.5).any())
        self.assertFalse(sh.dwithin(sh.points(e, n), bridge, 3).any())
        guards[2].append(bridge)
        self.assertIsNone(ic._receivers([island], a, b, guards))

    def test_touching_grids_have_disjoint_receivers(self):
        face = sh.box(663930, 4001040, 664070, 4001090)
        empty = ([], [], [], [], [])
        west, east = [
            ic._receivers([face], a, 4000000, empty) for a in (662000, 664000)
        ]
        self.assertTrue(np.all(west[2] < 664000))
        self.assertTrue(np.all(east[2] >= 664000))
        packed = np.concatenate([q[0] + q[1] * 65536 for q in (west, east)])
        self.assertEqual(len(packed), len(np.unique(packed)))
        _, _, taps = ic.layers.cells(ic.layers.project(face))
        self.assertEqual(len(packed), np.sum(taps == 4))

    def test_no_photographic_shading(self):
        values = np.array(
            [
                [160, 126, 96, 150, 0, 0, 0, 9, 9],
                [80, 63, 48, 75, 0, 0, 0, 9, 9],
                [192, 160, 142, 166, 0, 0, 0, 9, 9],
                [80, 84, 58, 174, 8, 0, 0, 1, 9],
                [122, 122, 121, 122, 0, 0, 9, 0, 9],
                [122, 142, 165, 83, 0, 6, 1, 0, 9],
                [160, 126, 96, 150, 0, 0, 0, 6, 6],
                [0] * 9,
            ],
            dtype="i2",
        ).T
        np.testing.assert_array_equal(ic._material(values), [1, 1, 4, 7, 0, 0, 0, 0])

    def test_ownership_and_night(self):
        layer = ic.layers.Layer()
        x, y = (
            np.array([-40, -41, -42, -43, -44, -45]),
            np.array([-100] * 4 + [-2050] * 2),
        )
        layer.add(x[:1], y[:1], 1, 2, 255, 0)
        survey = Ground()
        survey.rise = lambda u, v: (u == -41).astype(int)
        survey.kind = lambda u, v: (u == -44).astype(int)
        with patch.object(ic.fieldnotes, "_city_free", lambda s, u, v: u != -42):
            free = ic._available(survey, ic.yardlinks._index(layer), x, y)
            np.testing.assert_array_equal(free, [0, 0, 0, 1, 0, 1])
            audit = ic._emit(layer, x[free], y[free], np.array([3, 5]))
            self.assertEqual((audit["city"], audit["rim"]), (1, 1))
            self.assertFalse(
                ic._available(survey, ic.yardlinks._index(layer), x, y).any()
            )
        self.assertEqual(int(layer.parts[0][0]["night"][0]), 2)
        for sheet in layer.parts:
            self.assertFalse(sheet[-1]["night"].any())

    def test_late_failure_is_atomic(self):
        layer = ic.layers.Layer()
        response = [(np.array([1]), np.array([1]), np.array([1])), ValueError("pin")]
        with (
            patch.object(ic, "_catalog", return_value=({"a": (), "b": ()}, [], {})),
            patch.object(ic, "_lines", return_value=([], [], [])),
            patch.object(ic, "_islands", return_value=[1]),
            patch.object(ic, "_panel", side_effect=response),
            self.assertRaisesRegex(ValueError, "pin"),
        ):
            ic.add(layer, Ground(), Path("."))
        self.assertEqual(layer.parts, [[], []])

    @unittest.skipUnless(
        os.environ.get("INTERCHANGES_ROOT"), "optional pinned Sahara test"
    )
    def test_sahara(self):
        root = Path(os.environ["INTERCHANGES_ROOT"])
        tiles, imagery, old = ic._catalog(root)
        tile = tiles[ic.SAHARA]
        faces = ic._islands(*ic._lines(root / "gridvectors", {ic.SAHARA: tile}))
        with patch.object(
            ic.fieldnotes, "_city_free", lambda s, u, v: np.ones(len(u), bool)
        ):
            x, y, kind = ic._panel(
                root, tile, ic.SAHARA, faces, imagery, old, Ground(), []
            )
        e, n = ic.ds.utm(x, y)
        loop = (abs(e - 664421) < 26) & (abs(n - 4001447) < 19)
        self.assertGreater(loop.sum(), 110)
        self.assertGreater(np.count_nonzero(loop & (kind >= 5)), 10)
        bank = (abs(e - 664551) < 32) & (abs(n - 4001448) < 24)
        self.assertGreater(np.count_nonzero(bank & np.isin(kind, [3, 4])), 10)
        points = sh.points(e, n)
        for _, _, tags, pts in ic.ds.read(
            root / "gridvectors", ic.SAHARA + "-osm", tile[0]["osm"]
        ):
            if "highway" in tags:
                g = sh.LineString(pts)
                self.assertFalse(sh.dwithin(points, g, ic._clearance(tags)).any())


if __name__ == "__main__":
    unittest.main()
