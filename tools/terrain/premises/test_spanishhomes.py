"""Synthetic checks for the Spanish Trail roof-only exception."""

import unittest
from types import SimpleNamespace
from unittest.mock import patch

import numpy as np
import shapely as sh

from . import districts, districtsurvey
from . import spanishhomes as homes
from .layers import Layer


class SpanishHomesTests(unittest.TestCase):
    def test_block_needs_position_and_area(self):
        e, n, area = homes.BLOCKS[0]
        a, b = e + 650000, n + 3990000
        w = area / 200
        ring = sh.box(a - w, b - 50, a + w, b + 50)
        self.assertIn(homes._pin(ring), homes.BLOCKS)
        self.assertNotIn(homes._pin(ring.buffer(1)), homes.BLOCKS)
        self.assertEqual(len(set(homes.BLOCKS)), 9)

    def test_lakes_three_cut_margin_and_clubhouse(self):
        # Midway from (-641,233,10) to (-724,234,12), then its east cap.
        en = np.array([[-682.5, 251.5], [-624, 233], [-620, 233], [650, 205]])
        x, y = np.linalg.solve(
            [[1.87768864, -2.57400046], [-1.79164220, -2.66357488]], en.T
        )
        keep = homes._course(x - 823.9107853112, y + 2415.6879021932)
        np.testing.assert_array_equal(keep, [False, False, True, False])

    def test_both_addresses_preserve_prior_art(self):
        layer = Layer()
        x = np.array([-1101, -1100, -1099])
        y = np.full_like(x, 2470)
        layer.add(x[:2], y[:2] - [0, 2], 0xADCDEF, 0, 170, [0, 4])
        keys = homes._prior(layer, x, y)
        held = districts.taken(keys, x, y) | districts.taken(keys, x, y - 2)
        np.testing.assert_array_equal(held, [True, True, False])

    def test_grade_and_projection_vetoes(self):
        shape = (12, 20)
        j, i = np.full(20, 8), np.arange(20)
        fields = {
            name: np.zeros(shape, bool)
            for name in ("road", "aisle", "lot", "reserved", "building")
        }
        q = SimpleNamespace(
            shape=shape,
            i=i,
            j=j,
            take=(j, i),
            roof=np.ones(shape, "i4"),
            visible=np.ones(20, bool),
            **fields,
        )
        labels = np.ones(shape, "u1")
        spans, feet = np.zeros(shape, "u1"), np.zeros(shape, bool)
        # Rise 3 moves the receiver up two rows.
        for col, mask in enumerate((q.road, q.aisle, q.lot, q.reserved, spans, feet)):
            mask[8, 2 * col] = 1
            mask[6, 2 * col + 1] = 1
        q.roof[6, 12] = 2
        q.roof[6, 13] = 0
        q.building[6, 13] = True
        labels[6, 14] = 2
        q.visible[15] = False
        rise = np.full(20, 3)
        rise[16] = 0
        with patch.object(homes, "_lots", return_value=(spans, feet)):
            ok = homes._eligible(q, labels, None, rise)
        np.testing.assert_array_equal(np.flatnonzero(ok), [17, 18, 19])

    def test_only_measured_roofs_and_no_new_night_color(self):
        q = districtsurvey.Geometry.__new__(districtsurvey.Geometry)
        q.origin, q.shape, q.spec = (-820, 2470), (12, 20), {}
        plans = np.zeros(q.shape, bool)
        plans[8, 1:19] = True
        q.roof = plans.astype("i4")
        q.size = np.array([0, 180])
        q.building = plans
        q.road = q.aisle = q.lot = q.reserved = np.zeros_like(plans)
        lift = np.full(18, 3)
        lift[:3] = [0, 13, 1]
        faces = np.full((18, 4), 3, "u1")
        faces[3] = [0, 250, 255, 1]
        survey = SimpleNamespace(
            sun=SimpleNamespace(filename="sun.bin"),
            rise=lambda x, y: lift,
            faces=lambda x, y: faces,
            kind=lambda x, y: np.zeros_like(x),
        )
        band = np.repeat(np.array([[161, 130, 101, 120, 0, 0, 0, 8, 9]]).T, 36, 1)
        band[5, [4, 18 + 5]] = 1
        layer = Layer()
        layer.add([-811, -810], [2478, 2476], 0x374250, 0, 255, 0)
        with (
            patch.object(homes, "_plans", return_value=(q, plans, np.ones(q.shape))),
            patch.object(homes.westblocks, "ownership", return_value=np.full(36, 96.0)),
            patch.object(homes, "_lots", return_value=(q.road, q.road)),
            patch.object(homes, "_course", return_value=np.ones(36, bool)),
            patch.object(homes, "_canopy", return_value=np.arange(36) == 6),
            patch.object(homes, "_pavement", return_value=np.arange(36) == 18 + 7),
            patch.object(districtsurvey.Geometry, "spectrum", return_value=band),
        ):
            result = homes.add(layer, survey, None)
        self.assertEqual(result, {"roof": 9, "buildings": 1, "fittings": 0})
        self.assertFalse(layer.parts[1])
        painted = layer.parts[0][-1]
        np.testing.assert_array_equal(painted["night"] >> 24, [1] + [3] * 8)
        self.assertFalse((painted["night"] & 0xFFFFFF).any())
        self.assertTrue(((painted["day"] >> 24) > 0).all())
