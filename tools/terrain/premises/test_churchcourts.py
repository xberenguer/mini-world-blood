"""Small synthetic registration checks. No private data or output files."""

import unittest
from types import SimpleNamespace
from unittest.mock import patch

import numpy as np
import shapely as sh
from shapely.affinity import translate

from . import churchcourts as cc
from .blocksun import NX, X0, Y0, Footprints
from .layers import Layer, project
from .siteplate import Plate
from .southwest import ORIGIN


class ChurchCourtsTests(unittest.TestCase):
    def test_only_seeded_low_infrared_water(self):
        rgb = np.zeros((25, 25, 3), "u1")
        nir = np.full((25, 25), 35, "u1")
        rgb[6:18, 9:15] = (62, 149, 167)
        rgb[2:8, 2:5] = (56, 153, 174)  # second, disconnected return
        rgb[6:18, 15:20] = (64, 138, 163)
        nir[6:18, 15:20] = 111
        ring = cc._water(rgb, nir, 72)
        self.assertTrue(sh.Polygon(ring).equals(sh.box(9, 6, 15, 18)))
        with self.assertRaises(ValueError):
            cc._water(rgb, nir, 73)
        nir.fill(128)
        with self.assertRaises(ValueError):
            cc._water(rgb, nir, 72)

    def test_stepped_roof_keeps_both_returns_and_the_open_recess(self):
        body = sh.box(9464, 6218, 9525, 6229)
        plan = sh.union_all(
            [body, sh.box(9472, 6213, 9480, 6218), sh.box(9500, 6213, 9516, 6218)]
        )
        plans = {cc.ALTURA: (plan, 3)}
        for i, row in enumerate(cc.SHELTERS):
            north = 5596 - i * 17
            plans[row] = (sh.box(8326, north, 8380, north + 6), 1)
        roof, _ = cc._tops(plans)
        expected = project(translate(plan, *ORIGIN))
        self.assertTrue(roof.casters[0][0].equals(expected))
        y, x = np.indices(roof.z.shape)
        u = roof.window[0] - 0.5 + (x + 0.5) / roof.scale
        v = roof.window[1] - 0.5 + (y + 0.5) / roof.scale + 1.5
        np.testing.assert_array_equal(roof.z == 3, sh.contains_xy(expected, u, v))
        self.assertTrue(np.any((roof.z > 0) & (roof.z < 3)))
        self.assertFalse(roof.rgb[:, :, 3:].any())

    def test_open_shelter_has_only_the_lifted_top(self):
        p = Plate(ORIGIN, (-231, 2126, 42, 32), scale=10)
        plan = sh.box(8325, 5595, 8383, 5604)
        cc._shelter(p, plan, 1)
        self.assertEqual(set(np.unique(p.z)), {-1, 1})
        # Projected material sits half a cell above the caster. Any wall
        # or grade paint would put extra subsamples outside this outline.
        expected = project(translate(plan, *ORIGIN))
        self.assertTrue(p.casters[0][0].equals(expected))
        y, x = np.indices(p.z.shape)
        u = p.window[0] - 0.5 + (x + 0.5) / p.scale
        v = p.window[1] + (y + 0.5) / p.scale
        np.testing.assert_array_equal(p.z >= 0, sh.contains_xy(expected, u, v))
        clear = np.ones((390, 460), bool)
        drawn, _ = cc._emit([p], clear, sh.Polygon())
        self.assertTrue(drawn.relief.raised)
        self.assertLessEqual(drawn.relief.raised.keys(), drawn.relief.cover.keys())
        self.assertTrue(np.all(drawn.parts[0][0]["night"] == (1 << 24)))
        hidden, _ = cc._emit([p], clear, expected.buffer(2))
        self.assertFalse(hidden.parts[0] or hidden.relief.raised or hidden.relief.cover)

    def test_one_reserved_corner_prevents_a_caster(self):
        clear = np.ones((390, 460), bool)
        x, y = -211, 2138
        k = (y - Y0) // 2 * NX + (x - X0) // 2
        relief = Footprints()
        relief.raised[k] = 1
        relief.cover[k] = 1
        clear[y + 1 - cc.TOP, x + 1 - cc.LEFT] = False
        cc._clip(relief, clear, sh.Polygon())
        self.assertEqual(relief.raised, {})
        self.assertEqual(relief.cover, {k: 1})

    def test_visible_occupied_or_earlier_taps_stay_untouched(self):
        layer = Layer()
        layer.relief = Footprints()
        x, y = -225, 2134
        # Earlier day coat, lamp and signed roof finish.
        layer.add(np.arange(x, x + 3), y, 0x55, [0, 0x123456, 0], 200, [0, 0, 132])
        layer.relief.receivers(np.array([x + 8]), np.array([y]))
        p = Plate(ORIGIN, (x, y, 12, 3))
        survey = SimpleNamespace(sun=SimpleNamespace(filename="sun.bin"))

        def lots(_, q, footprint):
            roof = np.zeros(q.shape, "u1")
            grade = np.zeros(q.shape, bool)
            roof[y - cc.TOP, x + 3 - cc.LEFT] = 255
            grade[y - cc.TOP, x + 4 - cc.LEFT] = True
            return roof, grade

        with (
            patch.object(cc, "_lots", lots),
            patch.object(cc, "_canopy", lambda _, u, v: u == x + 5),
            patch.object(cc, "_pavement", lambda _, u, v: u == x + 6),
            patch.object(cc, "_free", lambda _, u, v: u != x + 7),
        ):
            free = cc._clearance(layer, survey, [p])
        # The reserved solar tile holds both its native columns.
        strip = free[y - cc.TOP, x - cc.LEFT : x - cc.LEFT + 12]
        np.testing.assert_array_equal(strip, [False] * 10 + [True, True])

    def test_courts_are_repeatable_grade_only_and_preserve_night(self):
        p = Plate(ORIGIN, (-379, 2020, 48, 34), ("tennis", "aprons"), scale=12)
        cc._courts(p)
        clear = np.ones((390, 460), bool)
        a, report = cc._emit([p], clear, sh.Polygon())
        b, _ = cc._emit([p], clear, sh.Polygon())
        self.assertFalse(a.relief.raised or a.relief.cover)
        self.assertGreater(report["tennis"], 120)
        rows = a.parts[0][0]
        self.assertTrue(np.all(rows["night"] == 0))
        np.testing.assert_array_equal(rows, b.parts[0][0])

    def test_reject_missing_or_west_relief_before_opening_sources(self):
        layer = Layer()
        with self.assertRaises(ValueError):
            cc.add(layer, None, None)
        layer.relief = Footprints(west=True)
        with self.assertRaises(ValueError):
            cc.add(layer, None, None)
        self.assertEqual(layer.parts, [[], []])
