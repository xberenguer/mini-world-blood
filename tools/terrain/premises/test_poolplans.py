import unittest
from types import SimpleNamespace
from unittest.mock import patch

import numpy as np
import shapely as sh
from rasterio.transform import Affine

from . import backyards, mesapools, poolplans, streetblocks, westblocks
from .layers import LEFT, RECORD, TOP, WIDTH, Layer


class Plans(unittest.TestCase):
    def test_blue_roof_sports_court_and_two_separate_yards(self):
        rgb = np.zeros((40, 60, 3), "u1")
        nir = np.zeros((40, 60), "u1")
        # Court, solar collector and linear reflection each lack a water signal.
        rgb[5:20, 3:16] = (18, 125, 165)
        nir[5:20, 3:16] = 142
        rgb[21:24, 4:12] = (20, 52, 68)
        rgb[30, 4:30] = (31, 156, 194)
        for i in (22, 27):
            rgb[8:16, i : i + 4] = (31, 139, 184)
            nir[8:16, i : i + 4] = 38
        result = list(poolplans.contours(rgb, nir, 1, Affine(1, 0, 0, 0, -1, 40)))
        self.assertEqual(len(result), 2)
        self.assertEqual({p.area for _, _, p in result}, {32})
        self.assertEqual({tone for _, tone, _ in result}, {"blue"})
        one = list(poolplans.roofs(result, [sh.box(19, 22, 26, 34)]))
        self.assertEqual(len(one), 1)
        self.assertEqual(one[0][2].bounds, (27, 24, 31, 32))

    def test_later_sources_cannot_overwrite_reviewed_water(self):
        a = sh.box(659022, 3995000, 659030, 3995004)
        b = sh.box(659023, 3995000, 659030, 3995004)
        c = sh.box(659231, 3995300, 659239, 3995304)
        r = list(poolplans.unique([(1, "teal", a), (2, "blue", b), (3, "blue", c)]))
        self.assertEqual([k for k, _, _ in r], [1])
        with self.assertRaises(ValueError):
            list(backyards.validated([(3, "blue", c.wkt)]))

    def test_private_outdoor_pools_but_no_covered_or_indoor_feature(self):
        a = {"leisure": "swimming_pool", "access": "private"}
        self.assertTrue(poolplans.outdoor(a))
        for sub in (
            {"location": "roof"},
            {"layer": "1"},
            {"indoor": "yes"},
            {"disused": "yes"},
            {"covered": "yes"},
        ):
            self.assertFalse(poolplans.outdoor(a | sub))

    def test_mask_uses_all_addresses_exactly_once(self):
        x = np.array([LEFT, LEFT + 4096, LEFT, LEFT - 1, LEFT + WIDTH])
        y = np.array([TOP, TOP, TOP, TOP, TOP])
        a = np.array([0.3, 0.55, 0.6, 1, 1])
        x, y, a, which = mesapools.receivers(x, y, a, np.arange(5))
        self.assertEqual(which.tolist(), [2, 1])
        self.assertEqual(a.tolist(), [0.6, 0.55])
        self.assertEqual(len(mesapools.receivers(x[:0], y[:0], a[:0], which[:0])[0]), 0)

    def test_occlusion_and_night_safety_on_both_sheets(self):
        layer = Layer()
        x = np.array([1, 1, 2, 3, 4, 5, 6, 7])
        y = np.array([3199, 3200, 3200, 3200, 3200, 3200, 3199, 3199])
        layer.add(
            x[[0, 1, 7]],
            y[[0, 1, 7]],
            0x453829,
            np.array([0x123456, 0, 0]),
            255,
            np.array([0, 2, 128]),
        )
        scene = SimpleNamespace(
            sun=SimpleNamespace(filename="test/sun.bin"),
            faces=lambda x, y: np.zeros((len(x), 4), dtype="u1"),
            rise=lambda x, y: x == 3,
            kind=lambda a, b: np.array([0, 1, 0, 3, 4]),
        )
        with (
            patch.object(mesapools, "_pavement", lambda base, a, b: a == 6),
            patch.object(mesapools, "_canopy", lambda base, a, b: a == -1),
        ):
            _day, night, vis, mask, canopy = mesapools.exposure(
                layer, scene, x, y, True
            )
        self.assertEqual(int(night[0]), 0x123456)
        self.assertEqual(int(night[1]), 2 << 24)
        self.assertEqual(
            mask.tolist(), [True, True, True, False, True, False, True, True]
        )
        self.assertEqual(vis[3], 0)
        self.assertTrue(canopy[5])

    def test_no_footprint_growth(self):
        p = sh.box(-5.4, 12.7, -1.6, 14.35)
        x, y, w = mesapools.samples(p)
        self.assertTrue(
            np.all(sh.intersects(sh.box(x - 0.5, y - 0.5, x + 0.5, y + 0.5), p))
        )
        self.assertLessEqual(w.sum(), p.area + 1e-10)


class Streets(unittest.TestCase):
    def test_half_open_join_and_edge_fade(self):
        specs, owners = westblocks.sheets()
        self.assertEqual(len(owners), 20)
        first = specs["SpringMiddle"]
        second = specs["SpringEast"]
        east, north = second["region"][:2]
        x = east + westblocks.GUARD + np.array([-0.01, 0, 0.01])
        y = np.full(3, north + 300)
        self.assertEqual(westblocks.ownership(x, y, first, owners).tolist(), [96, 0, 0])
        self.assertEqual(
            westblocks.ownership(x, y, second, owners).tolist(), [0, 96, 96]
        )
        self.assertAlmostEqual(westblocks.ownership(x, y, second, {(0, 0)})[2], 0.01)

    def test_ignore_overpasses_and_clipped_enclosures(self):
        self.assertTrue(streetblocks.street({"highway": "residential"}))
        for k, v in (("bridge", "yes"), ("tunnel", "yes"), ("layer", "-1")):
            self.assertFalse(streetblocks.street({"highway": "residential", k: v}))
        roads = {
            i: p.exterior
            for i, p in enumerate(
                (
                    sh.box(0, 0, 100, 100),
                    sh.box(100, 0, 240, 100),
                    sh.box(0, 100, 12, 399),
                )
            )
        }
        self.assertEqual(
            len(streetblocks.enclosures(roads, sh.box(-1, -1, 200, 405))), 1
        )

    def test_lost_previous_cell_is_an_error(self):
        before = np.array([(7, 0, 0), (15, 1, 0)], dtype=RECORD)
        after = np.array([(7, 0, 0), (8, 1, 0), (15, 2, 0)], dtype=RECORD)
        new, edited = streetblocks.changed(before, after)
        self.assertEqual(np.flatnonzero(new).tolist(), [1])
        self.assertEqual(edited.tolist(), [2])
        with self.assertRaises(ValueError):
            streetblocks.changed(before, after[:2])


if __name__ == "__main__":
    unittest.main()
