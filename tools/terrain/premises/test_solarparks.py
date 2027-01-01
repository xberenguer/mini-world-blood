"""Small synthetic registration tests. No private plans, builds or network."""

import unittest
from unittest.mock import patch

import numpy as np
import shapely as sh

from tools.terrain.premises.layers import Layer, color

if __package__:
    from . import solarparks as pv
else:
    import solarparks as pv


class Roof:
    def __init__(self, h=3, faces=None):
        self.h = h
        self.surface = faces if faces is not None else [h] * 4

    def rise(self, x, y):
        return np.full(len(x), self.h, dtype=int)

    def faces(self, x, y):
        return np.tile(self.surface, (len(x), 1))


def open_receivers(survey, x, y):
    return np.ones(len(x), bool)


def rectangle():
    # Interior RFS1, away from the independently illustrated districts.
    return sh.box(45.5, -301.5, 52.5, -295.5)


class Evidence(unittest.TestCase):
    def test_explicit_mount_only(self):
        solar = {
            "power": "generator",
            "generator:source": "solar",
            "generator:type": "solar_photovoltaic_panel",
            "generator:method": "photovoltaic",
        }
        self.assertEqual(pv.category({**solar, "location": "rooftop"}), "roof")
        self.assertEqual(pv.category({**solar, "generator:place": "roof"}), "roof")
        self.assertEqual(pv.category({**solar, "building": "carport"}), "canopy")
        self.assertEqual(pv.category({"shelter_type": "sun_shelter"}), "shade")
        for extra in (
            {},
            {"location": "surface"},
            {"building": "house"},
            {"location": "roof", "construction": "yes"},
            {"building": "roof", "generator:method": "thermal"},
            {"location": "roof", "power": "plant"},
        ):
            self.assertIsNone(pv.category({**solar, **extra}))
        self.assertIsNone(pv.category({"building": "roof"}))

    def test_closed_member_chains_preserve_holes(self):
        sides = [[(0, 0), (8, 0), (8, 8)], [(0, 0), (0, 8), (8, 8)]]
        hole = [list(sh.box(2, 2, 6, 6).exterior.coords)]
        polygon = pv.outline(sides, hole)
        self.assertEqual(polygon.area, 48)
        self.assertFalse(polygon.contains(sh.Point(4, 4)))
        u, v, area, body = pv.taps(polygon)
        self.assertFalse(np.any((u // 2 == 4) & (v // 2 == 4)))
        self.assertTrue(np.all((body <= area) & (area > 0) & (area <= 4)))

    def test_no_reconstruction(self):
        self.assertIsNone(pv.outline([[(0, 0), (1, 1), (0, 1)]], []))
        self.assertIsNone(pv.outline([[(0, 0), (1, 1), (0, 1), (1, 0), (0, 0)]], []))
        self.assertIsNone(
            pv.outline(
                [list(sh.box(0, 0, 5, 5).exterior.coords)],
                [list(sh.box(4, 4, 7, 7).exterior.coords)],
            )
        )

    def test_reserved_plans(self):
        self.assertEqual(
            pv.reserved(
                np.array([-99, 872, 1379, 1380]), np.array([0, 386, 100, 0])
            ).tolist(),
            [True, True, True, False],
        )
        x = np.array([1533, 2200, 3100, -50])
        y = np.array([1153, 2220, -100, -300])
        self.assertEqual(pv.reserved(x, y).tolist(), [True, True, True, False])


class Receivers(unittest.TestCase):
    def test_no_coarse_height_only_and_no_walls(self):
        x = np.array([-3556, -3555, -868, -867, 0])
        y = np.full_like(x, -300)
        h = np.full_like(x, 3)
        allowed, _ = pv.exposed(Roof(), x, y, h)
        self.assertEqual(allowed.tolist(), [False, False, False, True, True])
        for f in ([3, 3, 3, 0], [3, 3, 3, 255], [3, 3, 4, 3]):
            self.assertFalse(pv.exposed(Roof(faces=f), x, y, h)[0].any())

    def test_rim_requires_native_cap(self):
        x = np.array([-7200] * 5)
        k = np.array([3, 1, 4, 3, -1])
        rgb = np.array([[160, 155, 146]] * 5)
        rgb[3, 1] = 88
        with patch("tools.terrain.premises.freight._finish", return_value=(k, rgb)):
            valid, _ = pv.exposed(Roof(), x, x, np.ones_like(x))
        self.assertEqual(valid.tolist(), [True, False, False, False, False])

    @patch.object(pv, "ground_clear", open_receivers)
    def test_odd_step_is_half_a_row(self):
        u = np.full(4, 94)
        v = np.array([-602, -601, -600, -599])
        _, y, _, _, ok = pv.guard(Layer(), Roof(3), u, v)
        self.assertTrue(ok.all())
        self.assertEqual(y.tolist(), [-303, -302, -302, -301])
        for h in (0, 13, 255):
            self.assertFalse(pv.guard(Layer(), Roof(h), u, v)[-1].any())

    @patch.object(pv, "ground_clear", open_receivers)
    def test_earlier_art_at_either_address_wins(self):
        layer = Layer()
        layer.add(
            [54, 48, 49],
            [-302, -300, -302],
            0x332211,
            [0x123456, 0, 0],
            150,
            [0, 128, 5],
        )
        u = np.array([48, 49, 50]) * 2
        v = np.full_like(u, -600)
        valid = pv.guard(layer, Roof(4), u, v)[-1]
        self.assertEqual(valid.tolist(), [False, False, True])
        self.assertEqual(len(layer.parts[0]), 1)

    def test_road_brush_at_either_end_blocks(self):
        for row in (-302, -300):
            with patch.object(pv, "ground_clear", lambda survey, x, y, r=row: y != r):
                self.assertFalse(
                    pv.guard(Layer(), Roof(4), np.array([92]), np.array([-600]))[-1][0]
                )

    @patch.object(pv, "ground_clear", open_receivers)
    def test_unique_soft_day_only_and_repeatable(self):
        items = [("w1v1/0", "roof", rectangle())]
        layer = Layer()
        result = pv.apply(layer, Roof(), items * 2)
        self.assertGreater(result["city"], 0)
        cells = layer.parts[0][0]
        self.assertEqual(len(np.unique(cells["key"])), len(cells))
        self.assertTrue((cells["night"] == (131 << 24)).all())
        self.assertTrue(((cells["day"] >> 24) <= 194).all())
        channels = color(cells["day"] & 0xFFFFFF)
        self.assertTrue((channels <= 128).all())
        self.assertTrue((channels[:, 0] < channels[:, 2]).all())
        single = Layer()
        pv.apply(single, Roof(), items)
        np.testing.assert_array_equal(single.parts[0][0], cells)
        self.assertEqual(pv.apply(layer, Roof(), items)["city"], 0)
        self.assertEqual(len(layer.parts[0]), 1)

    @patch.object(pv, "ground_clear", open_receivers)
    def test_budget_fails_before_mutating(self):
        layer = Layer()
        with patch.object(pv, "LIMITS", (1, 1)), self.assertRaises(ValueError):
            pv.apply(layer, Roof(), [("w2v3/0", "canopy", rectangle())])
        self.assertEqual(layer.parts, [[], []])


if __name__ == "__main__":
    unittest.main()
