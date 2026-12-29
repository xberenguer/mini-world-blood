"""LAH1 synthetic tests. No live service, raster or cloud cache required."""
from collections import Counter
import gzip
import hashlib
import json
from pathlib import Path
import tempfile
import unittest
from urllib.parse import parse_qs, urlsplit

import numpy as np
import shapely as sh

from tools.terrain import check_la_basin as check
from tools.terrain import check_la_basin_color as colors
from tools.terrain import la_basin_buildings as buildings
from tools.terrain import la_basin_county as county
from tools.terrain import la_basin_heights as heights
from tools.terrain import la_basin_stage as stage


def ring(x, y, w, h):
    return [(x, y), (x, y+h), (x+w, y+h), (x+w, y), (x, y)]


def fixture(x=352000, y=3744000, width=16, depth=16, dm=50):
    return {"attributes": {"AREA": width*depth / .3048**2,
                           "HEIGHT": dm/3.048, "DATE_": "2017", "OBJECTID": 15},
            "geometry": {"rings": [ring(x, y, width, depth)]}}


def tiny():
    # Southwest corner, 8 m by 8 m in a synthetic single-tile edition.
    body = check.BUILDING.pack(8, 4, 55, 2, 2, 0) + bytes([0, 0, 0, 16, 16, 16, 16, 0])
    tile = check.TILE.pack(80, 1, 55, 2, 2, 18, 18)
    extent = (320000, 3712000, 320250, 3712250)
    raw = check.HEADER.pack(b"LAH1", 80+len(body), *check.COORDINATES, *extent,
                            250, 1, 1, 2, 1, 1, 0) + tile + body
    archive = gzip.compress(raw, mtime=0)
    edition = check.Edition(len(raw), hashlib.sha256(raw).hexdigest(), len(archive),
                            hashlib.sha256(archive).hexdigest(), check.crc32c(raw),
                            extent, 1, 1, 0, 0, 0)
    return raw, archive, edition


class SourceTests(unittest.TestCase):
    def test_explicit_numeric_paging_and_pins(self):
        rows = list(county.survey())
        self.assertEqual((len(rows), sum(r[1] for r in rows)), (824, 3115967))
        files, sites = county.peak_inventory()
        self.assertEqual((len(files), len(sites)), (225, 397))
        query = parse_qs(urlsplit(county.county_query(rows[-1][0])).query)
        self.assertEqual(query["where"], ["OBJECTID BETWEEN 3292001 AND 3293177 AND CODE='Building'"])
        self.assertEqual(query["outFields"], ["OBJECTID,HEIGHT,AREA,DATE_"])
        self.assertEqual(query["outSR"], ["32611"])
        with self.assertRaises(ValueError):
            county.county_query(2)

    def test_disallow_extra_fields_or_clipped_results(self):
        response = {"features": [fixture()], "spatialReference": {"wkid": 32611}}
        raw = county.canonical(json.dumps(response), 1, 1)
        self.assertEqual(json.loads(raw)[0]["attributes"]["OBJECTID"], 15)
        with self.assertRaises(ValueError):
            county.canonical(json.dumps(response | {"exceededTransferLimit": True}), 1, 1)
        response["features"][0]["attributes"]["OTHER"] = 0
        with self.assertRaises(ValueError):
            county.canonical(json.dumps(response), 1, 1)

    def test_cache_rejects_swapped_or_linked_inputs(self):
        with tempfile.TemporaryDirectory() as temp:
            path = Path(temp) / "page.gz"
            path.write_bytes(gzip.compress(b"[]"))
            digest = hashlib.sha256(b"[]").hexdigest()
            self.assertEqual(county.source(path, 2, digest, (1, 0)), b"[]")
            link = path.with_name("link.gz")
            link.symlink_to(path)
            with self.assertRaises(ValueError):
                county.source(link, 2, digest, (1, 0))
            path.write_bytes(gzip.compress(b"[1]"))
            with self.assertRaises(ValueError):
                county.source(path, 2, digest, (1, 0))


class SurveyTests(unittest.TestCase):
    def test_detail_precedence_and_shared_edge_midpoints(self):
        self.assertEqual(stage.feature(fixture(), {15}), "district")
        self.assertEqual(stage.feature(fixture(319999), set()), "outside")
        self.assertEqual(stage.feature(fixture(dm=10), set()), "height")
        self.assertEqual(stage.feature(fixture(width=3, depth=3), set()), "small")
        for x, core in [(351991, False), (351992, True), (415991, True), (415992, False)]:
            block, raw = stage.feature(fixture(x), set())
            self.assertEqual(stage.owned(block), core)
            _, shapes = buildings.parse(raw)
            self.assertEqual(shapes[0].area, 1024)

    def test_wide_body_keeps_an_open_courtyard_and_bounds(self):
        item = fixture(width=160, depth=100)
        item["geometry"]["rings"].insert(0, ring(352050, 3744020, 40, 40)[::-1])
        item["attributes"]["AREA"] -= 1600 / .3048**2
        _, raw = stage.feature(item, set())
        rows, shapes = buildings.parse(raw)
        self.assertTrue(rows[0, 8] & 32768)
        self.assertEqual(shapes[0].bounds, (0, 0, 320, 200))
        self.assertEqual(shapes[0].area, 14400*4)
        self.assertFalse(shapes[0].contains(sh.Point(120, 50)))
        item["geometry"]["rings"][0] = ring(351950, 3744020, 40, 40)[::-1]
        _, raw = stage.feature(item, set())
        rows, shapes = buildings.parse(raw)
        self.assertFalse(buildings.clean(rows, shapes, Counter())[0])

    def test_height_requires_ground_and_interior_support(self):
        self.assertTrue(heights.requires_check(2815, 26, 39))
        self.assertTrue(heights.requires_check(770, 10, 10))
        self.assertFalse(heights.requires_check(80, 26, 39))
        shape = sh.box(0, 0, 20, 20).difference(sh.box(6, 6, 15, 15))
        cloud = np.array([[-3, y, 2000, 2] for y in range(4)]
                         + [[10, 10, 9700, 1], [12, 10, 9700, 6]])
        self.assertFalse(heights.supported(cloud, shape, 770))
        cloud[-2:, 0] = 5
        self.assertTrue(heights.supported(cloud, shape, 770))
        self.assertFalse(heights.supported(cloud, shape, 2815))
        self.assertFalse(heights.supported(cloud[1:], shape, 770))

    def test_entire_color_cell_is_covered_and_tall_roofs_inset(self):
        rows = np.zeros((5, 11), np.int32)
        rows[3, 8] = 250
        shapes = np.array([sh.box(0, 0, 16, 16), sh.box(0, 0, 32, 16),
                           sh.box(1, 0, 16, 16), sh.box(0, 0, 16, 16),
                           sh.box(0, 0, 16, 16).difference(sh.box(1, 1, 3, 3))])
        image = np.full((1, 2, 3), 160, np.uint8)
        stats = Counter()
        colors, many = buildings.color(rows, shapes, np.ones(5, bool), 0, image, stats)
        self.assertEqual((colors > 0).tolist(), [True, True, False, False, False])
        self.assertEqual(many.tolist(), [False, True, False, False, False])
        self.assertEqual(stats["spectral taps"], 3)
        for rgb in ((20, 20, 20), (248, 247, 248), (120, 179, 110), (90, 115, 170)):
            image[:] = rgb
            colors, _ = buildings.color(rows, shapes, np.ones(5, bool), 0, image, Counter())
            self.assertFalse(colors.any())

    def test_newer_duplicate_wins_and_adjacency_survives(self):
        rows = np.zeros((3, 11), np.int32)
        rows[:, 1] = [2014, 2017, 2008]
        shapes = np.array([sh.box(0, 0, 50, 80), sh.box(1, 0, 50, 80), sh.box(50, 0, 100, 80)])
        stats = Counter()
        self.assertEqual(buildings.clean(rows, shapes, stats).tolist(), [False, True, True])
        self.assertEqual(stats["duplicate"], 1)

    def test_independent_checker_uses_southwest_utm_and_north_first_pixels(self):
        image = np.zeros((2000, 2, 3), dtype=np.uint8)
        image[-1] = [208, 174, 136]
        shape = sh.box(640000, 7424000, 640032, 7424016)
        taps = colors.evidence(shape, 50, 320000, 3712000, image)
        self.assertEqual(colors.median(taps), (208, 174, 136))
        color = (26 << 11) | (43 << 5) | 17
        totals = Counter()
        colors.check_one(taps, False, color, totals)
        self.assertEqual(totals["samples"], 2)
        with self.assertRaises(ValueError):
            colors.check_one(taps, True, color, totals)
        with self.assertRaises(ValueError):
            colors.check_one(taps, False, color ^ 1, totals)


class WireTests(unittest.TestCase):
    def test_both_transport_forms_and_corruption(self):
        raw, archive, edition = tiny()
        with tempfile.TemporaryDirectory() as name:
            path = Path(name) / "trial"
            for data in (raw, archive):
                path.write_bytes(data)
                self.assertEqual(check.verified(path, edition), raw)
                self.assertEqual(check.audit(raw, edition)["vertices"], 4)
                path.write_bytes(data[:-1]+bytes([data[-1] ^ 1]))
                with self.assertRaises(ValueError):
                    check.verified(path, edition)

    def test_reject_tile_and_geometry_corruption_even_without_digest(self):
        raw, _, edition = tiny()
        for at in (8, 16, 20, 44, 60, 64, 68, 70, 72, 76, 80, 81, 82, 84, 86, 92, 95):
            wrong = bytearray(raw)
            wrong[at] ^= 64
            with self.subTest(at=at), self.assertRaises(ValueError):
                check.audit(wrong, edition)


if __name__ == "__main__":
    unittest.main()
