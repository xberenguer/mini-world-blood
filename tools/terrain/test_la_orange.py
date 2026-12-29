"""Synthetic Orange County tests, independent of any local maps or network."""
from pathlib import Path
from urllib.parse import parse_qs, urlsplit
import gzip
import hashlib
import json
import tempfile
import unittest

import numpy as np
import shapely as sh

from tools.terrain import check_la_basin as wire
from tools.terrain import check_la_basin_color as colors
from tools.terrain import check_la_orange as check
from tools.terrain import la_basin_buildings as model
from tools.terrain import la_basin_stage as stage
from tools.terrain import la_orange_buildings as orange
from tools.terrain import la_orange_sources as sources


def example(key=101):
    x, y = 420000, 3720000
    ring = [[x, y], [x, y+20], [x+15, y+20], [x+15, y], [x, y]]
    feet = 3937/1200
    return {"attributes": {"OBJECTID": key, "Height": 12*feet, "Shape__Area": 300*feet**2},
            "geometry": {"rings": [ring]}}


def response(data, **extra):
    return json.dumps(dict(features=data, spatialReference={"wkid": 32611}, **extra)).encode()


class NumericSources(unittest.TestCase):
    def test_pinned_inventory(self):
        pages = list(sources.survey())
        self.assertEqual((len(pages), sum(row[1] for row in pages)), (756, 754811))
        files, sites = sources.peaks()
        self.assertEqual((len(files), len(sites)), (270, 317))
        self.assertTrue(all(node in files for nodes in sites.values() for node in nodes))

    def test_numeric_fields_and_projection(self):
        for start in (1, 755001):
            query = parse_qs(urlsplit(sources.query(start)).query)
            self.assertEqual(query["where"], [f"OBJECTID BETWEEN {start} AND {start+999}"])
            self.assertEqual(query["outFields"], ["OBJECTID,Height,Shape__Area"])
            self.assertEqual(query["outSR"], ["32611"])
        for bad in (0, 2, 756001):
            with self.assertRaises(ValueError):
                sources.query(bad)
        self.assertEqual(parse_qs(urlsplit(sources.query(None)).query)["where"], ["GEOID='06059'"])

    def test_reject_partial_reordered_extra(self):
        first = example()
        extra = example()
        extra["attributes"]["extra"] = 22
        raw = sources.canonical(response([first]), 1, 1)
        self.assertEqual(json.loads(raw), [first])
        for page in (response([first], exceededTransferLimit=True), response([extra]),
                     response([example(1001)]), response([first]).replace(b"32611", b"4326")):
            with self.assertRaises(ValueError):
                sources.canonical(page, 1, 1)
        for page in (response([first]), response([first, first]), response([first, example(3)])):
            with self.assertRaises(ValueError):
                sources.canonical(page, 1, 2)
        border = example()
        border["attributes"] = {"GEOID": "06059"}
        self.assertEqual(json.loads(sources.canonical(response([border]), None, 1)), [border])
        with self.assertRaises(ValueError):
            sources.canonical(response([border]).replace(b"06059", b"06037"), None, 1)

    def test_bad_cache_no_fetch(self):
        raw = sources.canonical(response([example()]), 1, 1)
        digest = hashlib.sha256(raw).hexdigest()
        with tempfile.TemporaryDirectory() as temp:
            path = Path(temp) / "page.gz"
            with self.assertRaises(ValueError):
                sources.source(path, len(raw), digest, (1, 1))
            path.write_bytes(gzip.compress(raw, mtime=0))
            self.assertEqual(sources.source(path, len(raw), digest, (1, 1)), raw)
            with self.assertRaises(ValueError):
                sources.source(path, len(raw), "0"*64, (1, 1), download=True)

    def test_survey_feet(self):
        item = orange.convert(example())
        sector, raw = stage.feature(item, set())
        rows, shapes = model.parse(raw)
        self.assertEqual((sector, rows[0, 0], rows[0, 8]), (89, 101, 120))
        self.assertEqual(shapes[0].area, 4*300)


class Conflicts(unittest.TestCase):
    def test_extra_lidar_band_continues_beyond_roof(self):
        shape = sh.box(0, 0, 20, 20)
        ground = [[-2, y, 10000, 2] for y in range(4)]
        high = [[5, 5, 30200, 1], [15, 15, 30000, 1]]
        low = [[6, 6, 11000, 1], [15, 16, 10800, 1]]
        outside = [[-4, 7, 10500, 1], [-3, 9, 11000, 1]]
        clean = np.asarray(ground+high+low+outside)
        self.assertTrue(orange.corroborated(clean, shape, 2000))
        stray = np.asarray(ground+high+low+outside+[[-4, 7, 30400, 1], [-3, 9, 30200, 1]])
        self.assertFalse(orange.corroborated(stray, shape, 2000))
        rare = np.asarray(ground+high+low*20+outside)
        self.assertFalse(orange.corroborated(rare, shape, 2000))

    def test_edges_require_corroboration(self):
        kind = np.array([8, 8, 8, 8, 1, 1, 1, 5])
        near = np.array([1, 1, 0, 1, 0, 0, 1, 1], bool)
        multi = np.array([1, 0, 1, 1, 1, 0, 0, 0], bool)
        raised = np.array([1, 1, 1, 0, 1, 1, 1, 0], bool)
        self.assertEqual(orange.supported(kind, near, multi, raised).tolist(),
                         [True, False, False, False, True, False, True, True])

    def test_road_cut_respects_shallow_touch_and_split(self):
        ways = [sh.LineString([(0, 0), (25, 0)]), sh.LineString([(25, 0), (50, 0)])]
        shapes = np.array([sh.box(10, -1, 20, 20), sh.box(20, -10, 30, 20),
                           sh.box(10, -5, 18, 5), sh.box(30, 10, 50, 20)])
        self.assertEqual(orange.road_conflicts(sh.STRtree(ways), shapes).tolist(), [1])

    def test_competing_slivers_keep_supported_then_earlier(self):
        shapes = np.array([sh.box(0, 0, 20, 20), sh.box(19, 0, 40, 20),
                           sh.box(40, 0, 60, 20), sh.box(58, 1, 78, 21)])
        rows = np.zeros((4, 11), int)
        rows[:, 0] = [1, 2, 3, 4]
        rows[:, 8] = [0, 50, 50, 50]
        keep = np.ones(4, bool)
        orange.without_collisions(rows, shapes, keep, np.ones(4, int), np.ones(4, bool))
        self.assertEqual(keep.tolist(), [False, True, True, False])
        check.check_neighbours([], shapes[keep])
        with self.assertRaises(ValueError):
            check.check_neighbours([shapes[:1]], shapes[1:])

    def test_overhang_northeast_and_across_row(self):
        earlier = np.array([sh.box(7930, 7930, 8070, 8070)])
        later = np.array([sh.box(8010, 8010, 8090, 8090), sh.box(8070, 8090, 8200, 8200)])
        guard = orange.Borders()
        guard.reserve(19, sh.bounds(earlier), earlier, np.ones(1, bool))
        keep = np.ones(2, bool)
        guard.reserve(52, sh.bounds(later)-8000, later, keep)
        self.assertEqual(keep.tolist(), [False, True])
        with self.assertRaises(ValueError):
            check.check_neighbours([earlier], later)

    def test_all_roofs_include_unobserved(self):
        body = wire.BUILDING.pack(8, 4, 55, 2, 2, 0) + bytes([0, 0, 0, 16, 16, 16, 16, 0])
        raw = bytes(64) + wire.TILE.pack(80, 1, 55, 2, 2, 18, 18) + body
        self.assertFalse(list(colors.colored(raw, 0, 0, 0)))
        shapes = list(colors.colored(raw, 0, 0, 0, observed_only=False))
        self.assertEqual(len(shapes), 1)
        self.assertEqual(shapes[0][0].area, 256)

    def test_directory_ownership(self):
        self.assertEqual(wire.ORANGE.header()[10:12], (224, 192))
        self.assertEqual([edition.header()[-1] for edition in (wire.RING, wire.CORE, wire.ORANGE)],
                         [0, 1, 2])


if __name__ == "__main__":
    unittest.main()
