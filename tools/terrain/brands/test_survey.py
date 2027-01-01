"""Small deterministic fixtures, with no PBF or network requirement."""

import gzip
import json
import tempfile
import unittest
from pathlib import Path

import shapely as sh

from . import catalog as c
from . import join as j
from . import source, survey


def feature(uid, geometry, **tags):
    f = j.Feature(uid, 4, tags, geometry)
    f.classify({})
    return f


class Identities(unittest.TestCase):
    def test_aliases_and_departments(self):
        for text, expected in [
            ("McDonald’s", "mcdonalds"),
            ("Starbucks Coffee", "starbucks"),
            ("Best Buy Express", "best_buy"),
            ("The Home Depot", "home_depot"),
            ("SuperTarget", "target"),
            ("Wal-Mart Neighborhood Market", "walmart"),
            ("FedEx Center", "fedex"),
            ("The UPS Store", "ups"),
        ]:
            self.assertEqual(c.alias(text), expected)
        for text in (
            "McDonald Avenue",
            "MacDonald Ranch",
            "Target Shooting",
            "Target Practice",
        ):
            self.assertFalse(c.alias(text))
        self.assertEqual(
            c.role({"shop": "garden_centre"}, "home_depot", "retail"), "department"
        )
        self.assertEqual(
            c.role({"amenity": "vending_machine"}, "best_buy", "vending_machine"),
            "device",
        )
        self.assertEqual(
            c.identity({"brand": "Sam's Club", "operator": "Walmart"}, {})[0],
            "sams_club",
        )
        self.assertEqual(c.identity({"brand:wikidata": "Q483551"}, {})[0], "walmart")
        self.assertFalse(c.category({"amenity": "parking", "name": "McDonald's"}))

    def test_facility_evidence(self):
        self.assertEqual(c.category({"building": "warehouse"}), "warehouse")
        self.assertEqual(c.category({"building": "yes"}), "")
        self.assertEqual(
            c.category({"name": "FedEx Center", "indoor": "room"}), "shipping"
        )
        self.assertEqual(
            c.category({"shop": "hardware", "name": "Harbor Freight Tools"}), "retail"
        )
        self.assertIn(
            "warehouse", c.categories({"building": "warehouse"}, "distribution")
        )
        self.assertEqual(c.historical({"disused:amenity": "cafe"}), "disused")
        self.assertFalse(
            c.historical({"shop": "electronics", "disused:name": "Old store"})
        )
        self.assertEqual(c.historical({"opening_hours": "off"}), "closed")

    def test_coordinates_and_pin(self):
        self.assertEqual(source.world(-115.1728, 36.1142), (830.8245, 513.8031))
        self.assertEqual(source.camera(13824, -10752), (25088, -21504))
        self.assertFalse(source.inside(13824, 0))
        with tempfile.TemporaryDirectory() as d:
            f = Path(d) / "bad.pbf"
            f.write_bytes(b"wrong")
            with self.assertRaises(ValueError):
                source.verify(f)


class Ownership(unittest.TestCase):
    def test_shared_roof_and_conflicting_labels(self):
        g = sh.box(0, 0, 20, 20)
        store = feature(
            "w1", g, building="retail", shop="department_store", brand="Target"
        )
        coffee = feature("n2", sh.Point(1, 1), name="Starbucks Coffee", amenity="cafe")
        host = feature("w1", g, building="retail")
        sites = {"w1": store, "n2": coffee}
        j.associate(sites, {"w1": host}, {})
        self.assertEqual(
            (store.scope, coffee.scope), ("shared_tenant", "shared_tenant")
        )
        self.assertEqual(coffee.association, "point_inside")
        label = feature("w1", g, name="Best Buy", building="yes")
        j.associate({"w1": label}, {"w1": host}, {})
        self.assertEqual(label.scope, "label_only")

    def test_direct_requires_occupancy_and_no_unit_qualifier(self):
        g = sh.box(0, 0, 20, 20)
        for tags, expected in [
            ({}, "direct_business"),
            ({"addr:unit": "3"}, "tenant"),
            ({"access": "private"}, "review"),
            ({"disused": "yes"}, "inactive"),
        ]:
            f = feature(
                "w9", g, shop="electronics", brand="Best Buy", building="retail", **tags
            )
            j.associate({"w9": f}, {"w9": f}, {})
            self.assertEqual(f.scope, expected)

    def test_holes_overlaps_and_boundary(self):
        g = sh.Polygon(sh.box(0, 0, 20, 20).exterior, [sh.box(8, 8, 10, 10).exterior])
        h = feature("r1", g, building="yes")
        other = feature("w3", sh.box(12, 12, 22, 22), building="retail")
        for xy, expected in [
            ((9, 9), "candidates_only"),
            ((0, 0), "on_boundary"),
            ((14, 14), "ambiguous"),
            ((2, 2), "point_inside"),
        ]:
            f = feature("n5", sh.Point(*xy), name="Starbucks Coffee", amenity="cafe")
            j.associate({"n5": f}, {"r1": h, "w3": other}, {})
            self.assertEqual(f.association, expected)
            self.assertEqual(f.building_id, "r1" if expected == "point_inside" else "")
            self.assertNotEqual(f.scope, "direct_business")

    def test_common_lot_and_equal_address_never_prove_an_occupant(self):
        parcel = feature("r1", sh.box(0, 0, 100, 100), landuse="retail")
        address = {"addr:street": "Example", "addr:housenumber": "1"}
        pad = feature(
            "w2", sh.box(10, 10, 20, 20), building="yes", name="Starbucks", **address
        )
        s = feature(
            "n3", sh.Point(89, 90), brand="Starbucks", amenity="cafe", **address
        )
        s.lot_ids = pad.lot_ids = ("r1",)
        _, choices = j.associate({"n3": s}, {"w2": pad}, {"r1": parcel})
        self.assertEqual(choices["n3"], [("w2", "same_lot")])
        self.assertEqual(s.building_id, "")
        self.assertIn("matching_address_candidate", s.issues)
        self.assertIn("matching_label_candidate", s.issues)

    def test_multipolygon_export(self):
        g = sh.Polygon(
            sh.box(0, 0, 100, 100).exterior, [sh.box(10, 10, 20, 20).exterior]
        )
        multi = sh.MultiPolygon([g, sh.box(101, 0, 110, 10)])
        with tempfile.TemporaryDirectory() as d:
            row = {"osm_id": 123, "wkt": sh.to_wkt(multi)}
            survey.output(Path(d), "test", [row])
            with gzip.open(Path(d) / "test.json.gz", "rt") as stream:
                parts = json.load(stream)[0]["polygons_utm"]
            self.assertEqual([len(p) for p in parts], [2, 1])
            self.assertTrue(
                multi.equals(sh.MultiPolygon([sh.Polygon(p[0], p[1:]) for p in parts]))
            )


if __name__ == "__main__":
    unittest.main()
