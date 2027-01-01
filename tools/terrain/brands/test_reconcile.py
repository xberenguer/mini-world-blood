"""Offline tests. Optionally pass ATLAS BRAND_FOLDER REPORT to check a real TSV."""

import csv
import sys
import unittest
from pathlib import Path

import numpy as np
import shapely as sh

from . import reconcile as r

INPUTS = None


def feature(uid="n1", geom=None, **tags):
    if geom is None:
        geom = sh.Point(20, 15)
    return r.Feature(uid, 1, tags, geom)


def roof(uid="w2", geom=None, **tags):
    if geom is None:
        geom = sh.box(0, 0, 70, 50)
    tags.setdefault("building", "retail")
    return feature(uid, geom, **tags)


def business(site, *hosts, issues=(), existing="", retained=None):
    family, *_ = r.catalog.identity(site.tags, {})
    return r.decide(
        site, family, "retail", set(issues), r.Index(hosts), existing, retained
    )


ADDRESS = {"addr:housenumber": "101", "addr:street": "South Main Street"}


class Hosts(unittest.TestCase):
    def test_direct_mixed_occupancy(self):
        shop = roof(
            name="Walmart Supercenter",
            shop="supermarket",
            **{"brand:wikidata": "Q483551"},
        )
        self.assertEqual(
            business(shop, shop, issues={"internal_department"}).confidence, "verified"
        )
        self.assertIsNone(business(shop, shop, issues={"possible_duplicate"}).host)
        self.assertIsNone(business(shop, shop, issues={"brand_conflict"}).host)
        self.assertIsNone(business(shop, shop, existing="la/building/w99").host)
        self.assertIsNone(business(shop, roof(geom=sh.box(0, 0, 90, 50))).host)

    def test_name_only_is_physical(self):
        shop = roof(name="Corner Shop", shop="convenience")
        self.assertEqual(
            business(shop, shop, issues={"name_only"}).reason, "same_osm_object"
        )
        self.assertIsNone(business(shop, shop, issues={"multiple_brands"}).host)

    def test_inside_not_nearby(self):
        point = feature()
        self.assertEqual(business(point, roof()).confidence, "inferred")
        for x in (0, -0.001, 0.01, 75):
            self.assertIsNone(business(feature(geom=sh.Point(x, 15)), roof()).host)
        self.assertIsNone(business(point, roof(), roof("w3")).host)
        self.assertIsNone(business(point, roof(), issues={"ambiguous"}).host)
        self.assertIsNone(business(point, roof(), issues={"address_conflict"}).host)

    def test_hole_and_pads(self):
        courtyard = sh.box(0, 0, 50, 50).difference(sh.box(10, 10, 30, 30))
        self.assertIsNone(business(feature(), roof(geom=courtyard)).host)
        self.assertIsNone(business(feature("w5", sh.box(-1, -1, 80, 60)), roof()).host)
        self.assertIsNone(business(feature("w5", sh.box(-2, 1, 60, 30)), roof()).host)

    def test_house_number_and_direction(self):
        shop = feature(**ADDRESS)
        h = roof(**{"addr:housenumber": "101", "addr:street": "S. Main St."})
        self.assertEqual(
            business(shop, h, issues={"address_conflict"}).confidence, "verified"
        )
        for key, value in (
            ("addr:street", "North Main St."),
            ("addr:housenumber", "101A"),
        ):
            self.assertIsNone(business(shop, roof(**(ADDRESS | {key: value}))).host)
        for k in ("addr:unit", "addr:postcode", "addr:city"):
            self.assertEqual(
                r.compare_address(ADDRESS | {k: "1"}, ADDRESS | {k: "2"}), "conflict"
            )
        self.assertEqual(
            r.compare_address({"addr:street": "South Main St"}, ADDRESS), "unknown"
        )

    def test_boundary_needs_explicit_retained_address(self):
        shop = feature(geom=sh.Point(0, 5), **ADDRESS)
        h = roof(**ADDRESS)
        self.assertIsNone(business(shop, h).host)
        self.assertEqual(
            business(shop, h, retained={"w2": "point_on_edge+address"}).confidence,
            "inferred",
        )

    def test_part_geometry_tolerance_is_bounded(self):
        tags = {"building:part": "yes", **ADDRESS}
        g = sh.box(-0.01, 5, 20, 18)
        self.assertIsNone(business(feature("w1", g), roof()).host)
        m = business(
            feature("w1", g, **tags),
            roof(**ADDRESS),
            issues={"partial_overlap", "building_part"},
        )
        self.assertEqual(m.reason, "mapped_unit+address")
        self.assertIsNone(
            business(feature("w1", sh.box(-0.04, 5, 60, 18), **tags), roof()).host
        )
        self.assertIsNone(
            business(feature("w1", sh.box(-0.02, 5, 6, 18), **tags), roof()).host
        )
        self.assertIsNone(business(feature("w1", g, **tags), roof(), roof("w3")).host)

    def test_restricted_inactive_private_and_pump_roofs(self):
        for kind in ("roof", "garage", "house", "construction", "carport", "fuel"):
            self.assertIsNone(business(feature(), roof(building=kind)).host)
        for tags in ({"access": "private"}, {"disused": "yes"}, {"amenity": "fuel"}):
            self.assertIsNone(business(feature(), roof(**tags)).host)
        self.assertIsNone(business(feature(access="no"), roof()).host)

    def test_family_and_department(self):
        walmart = feature(brand="Walmart", shop="supermarket")
        self.assertIsNone(business(walmart, roof(brand="Target", **ADDRESS)).host)
        self.assertIsNone(business(walmart, roof(geom=sh.box(10, 5, 30, 25))).host)
        self.assertIsNone(
            business(feature(name="Walmart Pharmacy", shop="chemist"), roof()).host
        )
        conflict = feature(
            brand="Target", shop="supermarket", **{"brand:wikidata": "Q483551"}
        )
        self.assertIsNone(business(conflict, roof()).host)
        self.assertIsNone(
            business(feature(brand="7-Eleven", amenity="car_wash"), roof()).host
        )

    def test_class_mismatch_requires_direct_corroboration(self):
        shop = roof(
            name="The Home Depot",
            brand="The Home Depot",
            building="warehouse",
            shop="doityourself",
            opening_hours="Mo-Fr 08:00-18:00",
            **{"brand:wikidata": "Q864407", **ADDRESS},
        )
        shop.key = "la/building/w2"
        hosts = r.Index([shop])

        def review():
            return r.class_review(
                shop, "warehouse", "home_depot", shop.key, hosts, set()
            )

        self.assertEqual(review().confidence, "verified")
        shop.tags["shop"] = "garden_centre"
        self.assertIsNone(review().host)
        shop.tags["shop"] = "doityourself"
        del shop.tags["addr:housenumber"]
        self.assertIsNone(review().host)

    def test_same_trade_different_brand(self):
        store = feature(brand="A", shop="convenience", **ADDRESS)
        h = roof(brand="B", shop="convenience", **ADDRESS)
        self.assertIsNone(business(store, h).host)

    def test_no_fabricated_atlas_keys(self):
        h = roof()
        result = r.building_columns(business(feature(), h))
        self.assertEqual(
            (result["building_source"], result["building_id"], result["building_key"]),
            ("la_pbf", "w2", ""),
        )
        h.key = "la/building/w2"
        self.assertEqual(
            r.building_columns(business(feature(), h))["building_key"], h.key
        )
        self.assertFalse(r.building_columns(r.hold("ambiguous")))


class FuelSites(unittest.TestCase):
    def test_address_or_site_and_no_brand_transfer(self):
        station = feature(
            "w9", sh.box(0, 0, 50, 50), amenity="fuel", brand="Example", **ADDRESS
        )
        shop = feature(shop="convenience", **ADDRESS)
        self.assertEqual(r.fuel_match(shop, r.Index([station])).confidence, "verified")
        self.assertEqual(
            r.fuel_match(feature(), r.Index([station])).confidence, "inferred"
        )
        self.assertNotIn("brand", shop.tags)
        station.tags["building"] = "roof"
        self.assertIsNone(r.fuel_match(feature(), r.Index([station])).host)
        self.assertEqual(r.fuel_match(shop, r.Index([station])).confidence, "inferred")
        station.holds = "possible_site_alias"
        self.assertIsNone(r.fuel_match(shop, r.Index([station])).host)

    def test_unique_address_and_no_nearest_pump(self):
        shop = feature(**ADDRESS)
        a = feature("n2", sh.Point(21, 16), **ADDRESS)
        b = feature("n3", sh.Point(35, 15), **ADDRESS)
        self.assertIsNone(r.fuel_match(shop, r.Index([a, b])).host)
        self.assertIsNone(r.fuel_match(shop, r.Index([feature("n4")])).host)
        self.assertIsNone(
            r.fuel_match(
                shop, r.Index([feature("n4", sh.Point(90, 15), **ADDRESS)])
            ).host
        )


class SourceWindows(unittest.TestCase):
    def test_incomplete_ring_is_never_repaired(self):
        class Transform:
            @staticmethod
            def transform(x, y):
                return x, y

        nodes = (
            np.array([1, 2, 3, 4], dtype="i8"),
            np.array([0, 0, 1, 1]) * 10**7,
            np.array([0, 1, 1, 0]) * 10**7,
        )
        ways = [
            ("w1", 1, {}, [1, 2, 9, 4, 1]),
            ("w2", 2, {}, [1, 2, 3, 4, 1]),
            ("w3", 3, {}, [1, 3, 2, 4, 1]),
        ]
        result = {}
        r._batch(nodes, ways, Transform(), sh.STRtree([sh.Point(0.2, 0.2)]), result)
        self.assertEqual(list(result), ["w2"])
        self.assertEqual(result["w2"][2].area, 1)


class Overlay(unittest.TestCase):
    def test_coverage_and_foreign_keys(self):
        if INPUTS is None:
            self.skipTest(
                "pass ATLAS BRAND_FOLDER REPORT for the optional integration check"
            )
        path, folder, report = INPUTS
        db = r.open_atlas(path, folder)
        self.addCleanup(db.close)
        self.assertEqual(db.execute("PRAGMA query_only").fetchone()[0], 1)
        unmet = {
            row[0]
            for row in db.execute("SELECT key FROM stores WHERE status!='linked'")
        }
        buildings = {
            k: (uid, str(version))
            for k, uid, version in db.execute(
                "SELECT key,building_id,version FROM buildings JOIN features USING(key)"
            )
        }
        sites = dict(db.execute("SELECT key,building_key FROM sites"))
        fuels = {
            k: not holds and status != "hold"
            for k, holds, status in db.execute(
                "SELECT key,holds,status FROM stations s JOIN features USING(key) WHERE s.kind='fuel'"
            )
        }
        seen, stations = set(), set()
        with report.open(encoding="utf-8", newline="") as stream:
            reader = csv.DictReader(stream, delimiter="\t")
            self.assertEqual(tuple(reader.fieldnames), r.FIELDS)
            for row in reader:
                key, sk = row["site_key"], row["station_key"]
                self.assertNotIn(None, row)
                self.assertNotIn(None, row.values())
                if key:
                    self.assertIn(key, sites)
                    self.assertEqual(row["existing_building_key"], sites[key] or "")
                if sk:
                    self.assertIn(sk, fuels)
                    self.assertTrue(sk.startswith(row["city"] + "/station/"))
                if row["record"] in {"fuel", "fuel_shop"}:
                    self.assertNotIn(sk, stations)
                    stations.add(sk)
                    self.assertEqual(row["station_confidence"] == "verified", fuels[sk])
                else:
                    self.assertNotIn(key, seen)
                    seen.add(key)
                    if sk:
                        self.assertTrue(fuels[sk])
                        self.assertEqual(row["shop"], "convenience")
                    if row["record"] == "store" and row["status"] != "linked":
                        unmet.remove(key)
                self.assertIn(row["confidence"], {"verified", "inferred", "uncertain"})
                self.assertTrue(row["reason"])
                bid, bk = row["building_id"], row["building_key"]
                self.assertEqual(bool(bid), row["confidence"] != "uncertain")
                if row["action"] == "associate":
                    self.assertEqual(row["record"], "store")
                    self.assertFalse(sites[key])
                    self.assertEqual(row["status"], "unlinked")
                    self.assertTrue(bid)
                if bk:
                    self.assertTrue(bk.startswith(row["city"] + "/building/"))
                    self.assertEqual(buildings[bk], (bid, row["building_version"]))
                    self.assertEqual(row["building_source"], "atlas")
                elif bid:
                    self.assertEqual(row["city"], "la")
                    self.assertEqual(row["building_source"], "la_pbf")
                    self.assertNotIn("la/building/" + bid, buildings)
                    self.assertTrue(bid.startswith("w") and bid[1:].isdigit())
                    self.assertGreater(int(row["building_version"]), 0)
        self.assertEqual(len(unmet), 0)
        self.assertEqual(stations, set(fuels))


if __name__ == "__main__":
    if len(sys.argv) == 4 and not sys.argv[1].startswith("-"):
        INPUTS = tuple(map(Path, sys.argv[1:]))
        del sys.argv[1:]
    unittest.main()
