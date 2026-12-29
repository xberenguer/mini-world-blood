"""VGM1 checks on synthetic geometry, observations, acceptance and bytes."""
import struct
import unittest
from types import SimpleNamespace
from unittest.mock import patch

import numpy as np
import shapely as sh

from tools.terrain import check_ground as check, ground_land as land, ground_materials as pack
from tools.terrain import ground_tones as tones, lots


def surface(kind=5, red=15, leaf=2, light=5):
    return kind | (red << 4) | (leaf << 9) | (light << 13)


def observation(color):
    image = np.full((9, 9, 4), color, "u1")
    return tones.observations(image, np.array([4]), np.array([4]))


class Occupancy(unittest.TestCase):
    def test_no_integer_center_still_protects_the_square(self):
        x, y = lots.OLD[:2]
        polygon = sh.box(x + 3.46, y + 2.41, x + 3.57, y + 2.57)
        grid = np.zeros((12, 12), "u1")
        self.assertFalse(len(land.centers(sh.get_exterior_ring([polygon]))[0]))
        land.add(grid, [polygon], land.PROTECTED)
        self.assertEqual(int(grid[2:4, 3:5].sum()), 4)
        self.assertEqual(int(grid.sum()), 4)

    def test_protects_long_slivers_between_vertices(self):
        x, y = lots.OLD[:2]
        points = np.array([(1., 1.25), (11., 10.25), (11., 10.29), (1., 1.29)])
        polygon = sh.Polygon(points + [x, y])
        grid = np.zeros((13, 13), "u1")
        land.add(grid, [polygon], land.PROTECTED)
        v, u = np.mgrid[:13, :13]
        boxes = sh.box(x + u - .5, y + v - .5, x + u + .5, y + v + .5)
        touch = sh.intersects(boxes, polygon)
        self.assertGreater(int(touch.sum()), 10)
        self.assertTrue(np.all(grid[touch] & land.PROTECTED))
        self.assertFalse(grid[10, 1])

    def test_only_the_exterior_is_available_to_paint(self):
        x, y = lots.OLD[:2]
        outer = sh.box(x + 1, y + 1, x + 10, y + 10)
        inner = sh.box(x + 3, y + 3, x + 8, y + 8)
        grid = np.zeros((12, 12), "u1")
        land.add(grid, [outer.difference(inner)], land.PROTECTED)
        self.assertEqual(grid[6, 6], land.PROTECTED)
        self.assertFalse(grid[0, 0])

    def test_parking_and_plants_are_protected(self):
        for pair in (("amenity", "parking"), ("natural", "water"), ("landuse", "cemetery"),
                     ("leisure", "golf_course"), ("aeroway", "runway"), ("surface", "asphalt")):
            self.assertIn(pair, land.pairs(land.HARD))
        self.assertIn(("landuse", "residential"), land.pairs(land.BUILT))


class Measurements(unittest.TestCase):
    def test_palette_has_independent_brush_ranges(self):
        self.assertEqual(tones.DAY.shape, (98, 3))
        self.assertEqual(len(np.unique(tones.DAY, axis=0)), 98)
        for i, base in ((24, (189, 164, 147)), (64, (210, 181, 158)), (89, (230, 193, 163))):
            expected = (np.array(base) * 6 - [251, 234, 209]) // 5
            np.testing.assert_array_equal(tones.DAY[i], expected)

    def test_vegetation_and_bare_ground_separate(self):
        for color, expected in (((80, 97, 59, 198), 1), ((102, 118, 76, 238), 2),
                                ((121, 123, 119, 113), 3), ((155, 155, 151, 143), 4),
                                ((191, 192, 183, 180), 5), ((208, 183, 149, 189), 13),
                                ((215, 202, 174, 209), 9)):
            self.assertEqual(observation(color)[0, 0], expected)
        green = observation((80, 97, 59, 198))
        self.assertEqual(tones.evidence(green, np.array([surface(2, leaf=7)]))[0][0], 1)
        for kind in (0, 7, 8):
            self.assertFalse(tones.evidence(green, np.array([surface(kind, leaf=7)]))[0][0])
        self.assertFalse(tones.evidence(green, np.array([surface(4, leaf=2)]))[0][0])

    def test_dark_wet_clipped_and_mixed_readings_decline(self):
        for color in ((0, 0, 0, 0), (80, 130, 155, 30), (255, 220, 179, 197),
                      (152, 156, 166, 255), (55, 52, 48, 45)):
            self.assertEqual(observation(color)[0, 0], 0)
        patchy = np.full((7, 7, 4), (205, 188, 163, 155), "u1")
        patchy[::2] = (104, 110, 105, 106)
        self.assertFalse(tones.observations(patchy, np.array([3]), np.array([3]))[0, 0])
        with self.assertRaises(ValueError):
            tones.observations(patchy, np.array([1]), np.array([3]))

    def test_every_brightness_boundary(self):
        for red, edges, start in ((52, (143, 168, 189, 207), 6), (53, (142, 168, 187, 201), 11)):
            for i, threshold in enumerate(edges):
                light = np.array([threshold - 1, threshold])
                np.testing.assert_array_equal(tones.warm(light, red), [start + i, start + i + 1])

    def test_three_of_four_regional_neighbors(self):
        raw = np.full(16400, surface(), "u2")
        with patch.object(tones, "knots", return_value=np.array([8196])):
            self.assertEqual(tones.regional(raw, [0])[0], 46)
            raw[1] = surface(kind=4)
            self.assertEqual(tones.regional(raw, [0])[0], 30)
            raw[8197] = surface(light=3)
            self.assertFalse(tones.regional(raw, [0])[0])
            raw[8197] = surface()
            raw[8196] = surface(leaf=5)
            self.assertFalse(tones.regional(raw, [0])[0])

    def test_undeveloped_patch_must_be_complete(self):
        field = np.full((9, 11), 89, "u1")
        with patch.object(tones.m, "HEIGHT", 9), patch.object(tones.m, "WIDTH", 11), \
                patch.object(tones, "regional", side_effect=lambda _, i: np.full(len(i), 24, "u1")):
            self.assertEqual(np.count_nonzero(tones.broad(field, None)), 25)
            for blocked in (0, 24, 64 | 128):
                field[4, 5] = blocked
                self.assertFalse(tones.broad(field, None).any())

    def test_fade_and_no_row_wrap(self):
        index = np.arange(9, dtype="i4")
        edge = np.array([7, 8, 17, 18, 31, 32, 40, 60, 60])
        tone = np.full(9, 11, "u1")
        weak = np.zeros(9, bool)
        weak[6] = True
        ids, value = tones.direct(index, tone, edge, weak, (1, 9))
        np.testing.assert_array_equal(ids, np.arange(1, 9))
        np.testing.assert_array_equal(value >> 4, [1, 1, 2, 2, 3, 2, 3, 2])
        ids, _ = tones.direct(np.array([3, 4]), tone[:2], edge[6:8], weak[:2], (2, 4))
        self.assertFalse(len(ids))

    def test_consensus_and_withheld_window(self):
        ix = np.arange(3)
        with patch.object(tones, "knots", return_value=ix):
            study = tones.Survey(ix, np.full(3, surface(), "u2"))
        first = np.repeat(observation((208, 183, 149, 189)), 3, axis=0)
        second = first.copy()
        second[0, 0] = 12
        second[1, 5] = 0
        edge = np.full(3, 42)
        study.observe(tones.roads.WITHHELD, ix, edge, second)
        self.assertFalse(study.visits.any())
        self.assertFalse(study.veto.any())
        study.observe(None, ix, edge, first)
        study.observe(None, ix, edge, second)
        self.assertEqual(study.tone.tolist(), [0, 13, 13])
        self.assertEqual(study.visits.tolist(), [2, 2, 2])
        self.assertEqual(study.veto.tolist(), [False, True, False])
        wide = np.array([[0, 40, 42]], "u1")
        np.testing.assert_array_equal(study.combine(wide), [[0, 0, 42]])

    def test_boundary_guard(self):
        sites = np.array([[24, 24]], "u1")
        snapshot = SimpleNamespace(index=np.array([0]), visits=np.array([1]))
        with self.assertRaises(ValueError):
            pack.seams(sites, snapshot, np.zeros_like(sites), np.array([[17, 0]], "u1"))

    def test_natural_blends(self):
        before = np.full((3, 3), 150, "i2")
        codes = np.array([17, 33, 49], "u1")
        result = pack.blend(before, codes, pack.RGB)
        expected = [(pack.RGB[1] * k + 150 * (4 - k) + 2) // 4 for k in (1, 2, 3)]
        np.testing.assert_array_equal(result, expected)


class RunFormat(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        grid = np.zeros(pack.SHAPE, "u1")
        grid[0, 0:4] = 17
        grid[0, 5:8] = 47
        grid[1] = 63
        grid[-1, -1] = 19
        cls.raw = pack.encode(grid)

    def test_random_access_and_split_run(self):
        rows = list(check.runs(self.raw))
        self.assertEqual(rows[0], (0, 0, 4, 17))
        self.assertEqual(rows[2:5], [(1, 0, 4096, 63), (1, 4096, 4096, 63), (1, 8192, 2944, 63)])
        for u, v, expected in ((-1, 0, 0), (0, 0, 17), (3, 0, 17), (4, 0, 0),
                               (5, 0, 47), (8192, 1, 63), (11135, 4863, 19), (11136, 4863, 0)):
            self.assertEqual(check.lookup(self.raw, check.LEFT + u, check.TOP + v), expected)

    def test_reject_bad_offsets_overlaps_tones_and_padding(self):
        for offset, value in ((0, 1), (60, 1), (64, 1), (68, 9), (72, 0),
                              (check.START, 1 << 14), (check.START, 16 << 14),
                              (check.START, (17 << 14) | 11136), (check.START + 4, (22 << 14) | 2),
                              (check.START + 4, (17 << 14) | 4)):
            broken = bytearray(self.raw)
            struct.pack_into("<I", broken, offset, value)
            with self.assertRaises(ValueError):
                list(check.runs(broken))
        for broken in (self.raw[:-1], self.raw + b"x", self.raw[:64]):
            with self.assertRaises(ValueError):
                list(check.runs(broken))

    def test_guards_for_foreground_sites_and_pavement(self):
        with self.assertRaises(ValueError):
            check.inspect(self.raw, sites=b"\x00")
        with self.assertRaises(ValueError):
            check.inspect(self.raw, pavement=b"\x01")
        with self.assertRaises(ValueError):
            check.inspect(self.raw, terrain=(b"\x01", []))
        with patch.object(check, "RESERVED", [(check.LEFT, check.TOP, check.LEFT + 1, check.TOP + 1)]):
            with self.assertRaises(ValueError):
                check.inspect(self.raw)


if __name__ == "__main__":
    unittest.main()
