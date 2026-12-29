"""Small, network-free checks for TRB1 data selection and registration."""
from collections import Counter
import json
from pathlib import Path
import tempfile
import unittest
from urllib.parse import parse_qs, urlsplit

import numpy as np
import shapely as sh
from scipy.spatial import cKDTree

from . import (check_la_basin as basin, check_trip_buildings as verify,
               trip_building_lidar as survey, trip_building_sources as source,
               trip_buildings as trip)


class AlignmentTests(unittest.TestCase):
    def test_registration(self):
        with tempfile.TemporaryDirectory() as folder:
            trial = Path(folder)/"route.bin"
            trial.write_bytes(b"I15A"+bytes(44220))
            with self.assertRaises(ValueError):
                source.alignment(trial)

    def test_fields_and_window(self):
        route = sh.LineString([(390000, 3780000), (670000, 3999000)])
        args = parse_qs(urlsplit(source.query(route, 220, 1)).query)
        self.assertEqual(args["outFields"], ["FID,Height,Elevation,Area"])
        self.assertEqual(args["outSR"], ["32611"])
        self.assertEqual(args["resultOffset"], ["2000"])
        with self.assertRaises(ValueError):
            source.query(route, 105, 0)

    def test_unexpected_fields_or_pages(self):
        row = {"attributes": dict(FID=5, Height=30, Elevation=20, Area=2080),
               "geometry": {"rings": [[[0, 0], [0, 2], [1, 0], [0, 0]]]}}
        page = {"spatialReference": {"wkid": 32611}, "features": [row]}
        self.assertEqual(json.loads(source.canonical(json.dumps(page))), [row])
        for change in (dict(exceededTransferLimit=True), dict(features=[row, row]),
                       dict(spatialReference={"wkid": 4326})):
            with self.assertRaises(ValueError):
                source.canonical(json.dumps({**page, **change}))
        row["attributes"]["extra"] = None
        with self.assertRaises(ValueError):
            source.canonical(json.dumps(page))

    def test_source_inventory(self):
        inputs = source.index()
        self.assertEqual(len(inputs), 792)
        self.assertEqual(len([k for k in inputs if k.startswith("sb-")]), 37)
        self.assertTrue(all(len(s) == 64 for _, s in inputs.values()))

    def test_full_footprints_and_transitions(self):
        route = trip.Corridor(np.array([[0, 0], [150, 0], [300, 0], [450, 0]]),
                              np.array([0, 1, 2, 2]))
        shapes = [sh.box(4, 4, 14, 14), sh.box(3, -1, 22, 40), sh.box(198, 5, 220, 15),
                  sh.box(352, 9, 373, 30), sh.box(365, 10, 401, 36), sh.box(299, 6, 300, 10)]
        self.assertEqual(route.clear(shapes).tolist(), [True, False, False, False, True, False])

    def test_six_lane_approach_excludes_wider_footprint(self):
        x = np.array([0, 1000, 1300, 1600, 3300, 3600])
        road = trip.Corridor(np.column_stack([x, x*0]), np.full(len(x), 2))
        sites = [sh.box(250, 12.0, 270, 40), sh.box(1370, 14, 1380, 40),
                 sh.box(1780, 15.5, 1810, 40), sh.box(3460, 11, 3490, 40)]
        self.assertEqual(road.clear(sites, shoulders=True).tolist(), [True, False, True, False])


class FootprintTests(unittest.TestCase):
    def check_shape(self, g, dm, wide=False):
        plan, key, body = trip.outline(g, dm, trip.SB)
        self.assertEqual(key % 4, trip.SB)
        cell = key//4
        x, y = trip.WEST+250*(cell % trip.NX), trip.SOUTH+250*(cell//trip.NX)
        stats = Counter()
        end, _, h, *_ = basin.record(body, 0, 255, stats)
        self.assertEqual((end, h, stats["wide"]), (len(body), dm, int(wide)))
        after, again, value = trip.decode(body, 0, x, y)
        self.assertTrue(again.equals(plan))
        self.assertTrue(g.equals(plan))
        self.assertEqual((after, value), (end, dm))

    def test_wide_and_courtyard(self):
        g = sh.box(456970, 3790440, 457220, 3790560)
        court = sh.box(457015, 3790450, 457048, 3790480)
        self.check_shape(g.difference(court), 108, True)

    def test_tiny_overhang_huge_height(self):
        self.check_shape(sh.box(436996.5, 3810005, 437003.5, 3810014), 830)

    def test_invalid_unknown_outside(self):
        site = sh.box(437040, 3800160, 437064, 3800180)
        for dm in (0, 19, 4001):
            self.assertIsNone(trip.outline(site, dm, trip.NV))
        self.assertIsNone(trip.outline(sh.box(0, 0, 2, 2), 95, trip.LA))
        with self.assertRaises(ValueError):
            trip.key(0, 0, 0)

    def test_missing_or_corrupt_pack(self):
        with self.assertRaises(ValueError):
            verify.audit(b"TRB1")
        with tempfile.TemporaryDirectory() as folder:
            file = Path(folder)/"wrong.bin"
            file.write_bytes(b"TRB1"+bytes(verify.SIZE-4))
            with self.assertRaises(ValueError):
                verify.verified(file)


class HeightTests(unittest.TestCase):
    def test_ground_support(self):
        xy = np.array([[u, v] for u in range(-3, 4) for v in range(-3, 4)])
        self.assertAlmostEqual(survey.plane(xy, 110+xy[:, 0]*.05), 110)
        self.assertIsNone(survey.plane(xy, 810+xy[:, 0]*.3))
        self.assertIsNone(survey.plane(xy+400, np.full(len(xy), 850)))

    def test_controlled_roof_and_absence(self):
        shape = sh.box(-12, -12, 12, 12)
        outside = [[x, y, 500, 2] for x in range(-19, 20, 3) for y in (-15, 15)]
        inside = [[x, y, 506.5, 1] for x in range(-9, 10, 3) for y in range(-9, 10, 3)]
        cloud = np.asarray(outside+inside, dtype=float)
        tree = cKDTree(cloud[:, :2])
        self.assertEqual(survey.estimate(shape, cloud, tree)[0], 65)
        cloud[:, 3] = 2
        self.assertIsInstance(survey.estimate(shape, cloud, tree), str)
        cloud[:, 3] = 1
        self.assertIsInstance(survey.estimate(shape, cloud, tree), str)

    def test_sparse_outliers_cannot_set_terraces(self):
        cells = np.array([[x, y] for x in range(8) for y in range(8)])
        z = np.full(len(cells), 7.3)
        z[:2] = 23.
        self.assertEqual(survey.dominant(z, cells), 73)
        z[:16] = 22.
        self.assertIsNone(survey.dominant(z, cells))

    def test_terrace_requires_supported_levels(self):
        plan = sh.box(-20, -20, 20, 20)
        grade = [[x, y, 500, 2] for x in range(-25, 26, 2) for y in (-25, 25)]
        cells = [[x, y, 537 if max(abs(x), abs(y)) < 10 else 511, 1]
                 for x in range(-19, 20) for y in range(-19, 20)]
        q = np.array(grade+cells)
        levels = survey.profile(plan, q, np.zeros(2), q[:, 3] == 2, q[:, 3] == 1)
        self.assertEqual([h for h, _ in levels], [110, 370])
        self.assertTrue(levels[0][1].contains(levels[1][1]))
        self.assertLess(levels[1][1].area, 400)
        self.assertIsNone(survey.profile(plan, q, np.zeros(2), q[:, 3] < 0, q[:, 3] == 1))


if __name__ == "__main__":
    unittest.main()
