"""Run with python -B test_interchanges.py and the project on PYTHONPATH.

Set INTERCHANGES_ROOT to the pinned gridyards directory for the optional
Sahara-only test. No installed edition, writes or map bake required.
"""

import os
import unittest
from pathlib import Path
from types import SimpleNamespace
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

    def test_day_plate_seams(self):
        # Only emulate the addressed cells. No map-sized fixture.
        class Sparse:
            def __init__(self, magic, header, stride, indices):
                self.header = np.frombuffer(
                    magic + np.array(header, "<u4").tobytes(), "u1"
                )
                self.offsets = 32 + stride * np.array(indices)[:, None] + [2, 1, 0]

            def __getitem__(self, index):
                if isinstance(index, slice):
                    return self.header[index]
                np.testing.assert_array_equal(index, self.offsets)
                return np.tile([200, 169, 146], (len(index), 1))

        stamp = ic.layers.STAMP
        data = {
            "north.bin": Sparse(
                b"MWLN",
                [2, 4224, 1664, 768, 1536, stamp],
                4,
                [4224 * 1663 + 867, 4224 * 1664 + 767],
            ),
            "south.bin": Sparse(
                b"MWLV", [1, 3456, 1536, stamp], 4, [0, 3456 * 1536 - 1]
            ),
            "valley.bin": Sparse(
                b"MWLE",
                [2, 1536, 3200, 5760, 1664, stamp],
                3,
                [1536 * 1664, 1536 * 3200],
            ),
        }
        survey = SimpleNamespace(sun=SimpleNamespace(filename="sun.bin"))
        x = np.array([0, -100, -99, 3356, 3357, -867])
        y = np.array([-1, 0, 0, 1535, 0, 1536])
        with patch.object(ic.np, "memmap", side_effect=lambda p, *args: data[p.name]):
            self.assertTrue(ic._base_ground(survey, x, y).all())

    def test_legacy_deck(self):
        rgb = np.array([(92, 76, 79), (210, 199, 191), (200, 169, 146)], dtype="u1")
        np.testing.assert_array_equal(ic._open_palette(rgb), [False, False, True])

    @patch.object(ic, "_base_ground", lambda s, u, v: np.ones(len(u), bool))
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
            free = ic._available(survey, ic._owners(ic._index(layer), x, y), x, y)
            np.testing.assert_array_equal(free, [0, 0, 0, 1, 0, 1])
            audit = ic._emit(layer, x[free], y[free], np.array([3, 5]))
            self.assertEqual((audit["city"], audit["rim"]), (1, 1))
            self.assertFalse(
                ic._available(survey, ic._owners(ic._index(layer), x, y), x, y).any()
            )
        self.assertEqual(int(layer.parts[0][0]["night"][0]), 2)
        for sheet in layer.parts:
            self.assertFalse(sheet[-1]["night"].any())

    def test_exact_prior_only(self):
        x = np.array([-20, -19, -18, -17, -16, -15, -14, -13, -12, -11, -10])
        y = np.full(len(x), -135)
        layer = ic.layers.Layer()
        # Soil, planting, old infield, drive, pool, lit soil, raised soil,
        # wrong grain, wrong coverage, superseded soil, unclaimed.
        rgb = np.array(
            [
                [185, 145, 110],
                [58, 87, 53],
                [201, 164, 141],
                [93, 93, 95],
                [65, 139, 159],
            ]
            + [[185, 145, 110]] * 5
        )
        alpha = np.array([188, 224, 220, 215, 201, 188, 188, 188, 187, 188])
        rgb += ic.districts.grain(x[:-1], y[:-1])[:, None]
        rgb[7, 0] += 1
        layer.add(
            x[:-1][::-1],
            y[:-1],
            ic.layers.paint(rgb[::-1]),
            (x[:-1][::-1] == -15) * 2,
            alpha[::-1],
            (x[:-1][::-1] == -14) * 1,
        )
        layer.add(x[9], y[9], 0x123456, 0, 188, 0)
        original = layer.parts[0][0].copy()
        np.testing.assert_array_equal(
            ic._owners(ic._index(layer), x, y), [1, 2, 1, 3, 3, 3, 3, 3, 3, 3, 0]
        )
        np.testing.assert_array_equal(original, layer.parts[0][0])
        ic._emit(layer, x[:3], y[:3], np.array([1, 7, 4]), 3)
        np.testing.assert_array_equal(ic._owners(ic._index(layer), x, y)[:3], [3, 3, 3])

    def test_parcel_must_face_ramp(self):
        links = [sh.LineString([(0, 0), (0, 110)])]
        sites = [sh.box(35, 0, 55, 30), sh.box(62, 80, 90, 100)]
        points = sh.points([(15, 10), (-3, 10), (36, 18), (20, 90)])
        np.testing.assert_array_equal(
            ic._opposed(points, links, sites), [True, False, False, False]
        )

    def test_plant_fringe_requires_local_evidence(self):
        values = np.array(
            [
                [83, 85, 63, 179, 7, 0, 0, 2, 9],
                [55, 63, 45, 151, 2, 0, 0, 1, 4],
                [55, 63, 45, 151, 2, 0, 0, 1, 4],
                [50, 54, 52, 60, 1, 0, 1, 1, 3],
                [55, 63, 45, 151, 2, 1, 0, 1, 4],
            ],
            dtype="i2",
        ).T
        x, y = np.array([1, 2, 5, 1, 2]), np.array([1, 1, 1, 2, 2])
        np.testing.assert_array_equal(ic._material(values, x, y), [7, 7, 0, 0, 0])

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
    @patch.object(ic, "_base_ground", lambda s, u, v: np.ones(len(u), bool))
    def test_sahara(self):
        root = Path(os.environ["INTERCHANGES_ROOT"])
        tiles, imagery, old = ic._catalog(root)
        tile = tiles[ic.SAHARA]
        faces = ic._islands(*ic._lines(root / "gridvectors", {ic.SAHARA: tile}))
        with patch.object(
            ic.fieldnotes, "_city_free", lambda s, u, v: np.ones(len(u), bool)
        ):
            x, y, kind, previous = ic._panel(
                root, tile, ic.SAHARA, faces, imagery, old, Ground(), []
            )
        self.assertEqual(previous, 0)
        e, n = ic.ds.utm(x, y)
        loop = (abs(e - 664421) < 26) & (abs(n - 4001447) < 19)
        self.assertGreater(loop.sum(), 110)
        self.assertGreater(np.count_nonzero(loop & (kind >= 5)), 10)
        bank = (abs(e - 664551) < 32) & (abs(n - 4001448) < 24)
        self.assertGreater(np.count_nonzero(bank & np.isin(kind, [3, 4])), 10)
        taper = (abs(e - 664399) < 40) & (abs(n - 4001378) < 42)
        self.assertGreater(np.count_nonzero(taper & (kind >= 5)), 30)
        east = (abs(e - 664657) < 30) & (abs(n - 4001540) < 38)
        self.assertGreater(np.count_nonzero(east & (kind >= 5)), 8)
        western = (abs(e - 664805) < 34) & (abs(n - 4001440) < 20)
        self.assertGreater(np.count_nonzero(western & np.isin(kind, [3, 4])), 40)
        points = sh.points(e, n)
        for _, _, tags, pts in ic.ds.read(
            root / "gridvectors", ic.SAHARA + "-osm", tile[0]["osm"]
        ):
            if "highway" in tags:
                g = sh.LineString(pts)
                self.assertFalse(sh.dwithin(points, g, ic._clearance(tags)).any())


if __name__ == "__main__":
    unittest.main()
