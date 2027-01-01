"""Synthetic regression tests. No source files, atlas copies or network required."""

import sqlite3
import unittest
from collections import defaultdict
from unittest.mock import patch

if __package__:
    from . import links
else:
    import links


def store(**kwargs):
    return {
        "site_key": "la/site/n1",
        "osm_id": "n1",
        "city": "la",
        "record": "store",
        "atlas_role": "business",
        "action": "associate",
        "confidence": "verified",
        "status": "unlinked",
        "prior_reasons": "",
        "reason": "interior_point+address",
        "building_id": "w5",
        "building_version": "3",
        "building_key": "",
        "scope": "shared_host",
        "existing_building_key": "",
        "building_source": "la_pbf",
        "shop": "convenience",
        "station_confidence": "verified",
        "station_reason": "fuel_site+address",
        "station_key": "la/station/w2",
        **kwargs,
    }


class Links(unittest.TestCase):
    def setUp(self):
        self.db = sqlite3.connect(":memory:")
        self.addCleanup(self.db.close)
        self.db.executescript(links.SCHEMA)
        self.src = sqlite3.connect(":memory:")
        self.addCleanup(self.src.close)
        self.src.executescript("""
            CREATE TABLE features(key TEXT,version INTEGER);
            CREATE TABLE buildings(key TEXT,building_id TEXT);
            CREATE TABLE canopies(station_key TEXT,roof_id TEXT,evidence TEXT);
            INSERT INTO features VALUES('la/building/w4',1);
            INSERT INTO buildings VALUES('la/building/w4','w4');
        """)

    def station(self, uid="w2", state="verified", kind="fuel", dual=0):
        self.db.execute(
            """
            INSERT INTO station_links(station_key,city,station_id,state,kind,dual_shop)
            VALUES(?,'la',?,?,?,?)""",
            ("la/station/" + uid, uid, state, kind, dual),
        )

    def test_only_verified_business_host(self):
        self.assertEqual(links.decision(store()), "verified")
        for change, expected in (
            ({"confidence": "inferred"}, "unverified"),
            ({"status": "restricted"}, "held"),
            ({"action": "hold"}, "held"),
            ({"record": "class", "action": "class_review"}, "class_review"),
            ({"record": "department", "action": "context"}, "context"),
            ({"prior_reasons": "address_conflict|shared_footprint"}, "conflict"),
            ({"reason": "same_family_same_host"}, "conflict"),
        ):
            self.assertEqual(links.decision(store(**change)), expected)
        for change in (
            {"reason": "nearest"},
            {"action": "associate", "status": "linked"},
        ):
            with self.assertRaises(ValueError):
                links.decision(store(**change))

    def test_external_reference_never_guesses_a_building_key(self):
        self.assertEqual(
            links.host(self.src, store()), (None, "w5", 3, "la_pbf", "shared_host")
        )
        row = store(
            building_key="la/building/w4",
            building_id="w4",
            building_source="atlas",
            building_version="1",
        )
        self.assertEqual(links.host(self.src, row)[0], "la/building/w4")
        for bad in (
            row | {"building_version": "2"},
            store(city="vegas"),
            store(building_id="w4"),
            store(existing_building_key="la/building/w4"),
            store(osm_id="w5"),
        ):
            with self.assertRaises(ValueError):
                links.host(self.src, bad)

    def test_hold_and_competing_station_override_geometric_grade(self):
        station = {"holds": "", "status": "registered"}
        site = {"outcome": "high", "reasons": ["access_unspecified"]}
        self.assertEqual(links.site_state(station, site), "verified")
        self.assertEqual(
            links.site_state(station | {"holds": "access_restricted"}, site), "held"
        )
        self.assertEqual(links.site_state(station, site | {"outcome": "hold"}), "held")
        self.assertEqual(
            links.site_state(station | {"holds": "possible_site_alias"}, site),
            "conflict",
        )

    def test_verified_shop_location_is_independent_of_unverified_roof(self):
        self.station()
        self.station("w3", dual=1)
        self.station("w4", state="held")
        self.station("w5", kind="charging_station")
        for i in range(1, 8):
            self.db.execute(
                "INSERT INTO store_review(site_key,state) VALUES(?,'unverified')",
                (f"la/site/n{i}",),
            )
        for i, change in enumerate(
            (
                {},
                {"station_key": "la/station/w3"},
                {"station_key": "la/station/w4"},
                {"station_confidence": "inferred"},
                {"station_reason": "multiple_stations"},
            ),
            1,
        ):
            links.shop(self.db, store(site_key=f"la/site/n{i}", **change), "unverified")
        self.assertEqual(
            list(self.db.execute("SELECT site_key FROM verified_shop_fuel")),
            [("la/site/n1",)],
        )
        with self.assertRaises(sqlite3.IntegrityError):
            links.shop(self.db, store(site_key="la/site/n6"), "verified")
        with self.assertRaises(ValueError):
            links.shop(
                self.db,
                store(site_key="la/site/n7", station_key="la/station/w5"),
                "verified",
            )

    def test_roof_components_claims_and_disputed_hosts(self):
        inventory = {}
        for uid in ("w2", "w3", "w4", "w5", "w6"):
            self.station(uid)
            inventory["la/station/" + uid] = {
                "tags_json": '{"building":"roof"}' if uid != "w6" else "{}",
                "city": "la",
                "station_id": uid,
                "kind": "fuel",
            }
        self.src.executemany(
            "INSERT INTO canopies VALUES(?,?,?)",
            [("la/station/w2", "w2", "fuel_roof_tag")] * 3,
        )
        claims = defaultdict(set)
        claims["la/station/w3", "w4"].add("contained_roof")
        claims["la/station/w6", "w7"].add("contained_roof")
        links.station_roofs(self.src, self.db, inventory, claims)
        self.assertEqual(
            list(
                self.db.execute(
                    "SELECT roof_id,atlas_components FROM verified_station_roofs ORDER BY 1"
                )
            ),
            [("w2", 3), ("w3", 0), ("w5", 0)],
        )
        self.assertEqual(
            self.db.execute("SELECT count(*) FROM added_station_roofs").fetchone()[0], 2
        )
        self.assertEqual(
            list(self.db.execute("SELECT state FROM roof_review WHERE roof_id='w4'")),
            [("conflict",)] * 2,
        )
        self.assertEqual(
            self.db.execute(
                "SELECT state FROM roof_review WHERE roof_id='w7'"
            ).fetchone()[0],
            "geometry_only",
        )

    def test_changed_route_geometry_and_same_stop_are_never_an_approval(self):
        self.station(kind="charging_station")
        p = {
            "index": 0,
            "inferred": True,
            "confidence": "high",
            "station_id": "w2",
            "stop_key": "la/10/15",
            "target": {
                "reference": "w2",
                "terminal": "charging_area",
                "evidence": "site_interior",
                "way": 4,
            },
            "vertices": [[10, 15, 0, 0]],
            "stop_index": 0,
            "arcs": [[4, 2, 1, 1, 7, 8]],
        }
        key = "la/station/w2"
        known = {
            (
                key,
                links.encode(p["target"]),
                links.encode(p["arcs"]),
                links.encode(p["vertices"]),
                p["stop_index"],
            ): "old"
        }
        site = {"station_id": "w2", "path_indices": [0], "outcome": "high"}
        required = {"old"}

        def load(path):
            links.paths(
                self.db,
                "la",
                {"paths": [path]},
                key,
                site,
                known,
                required,
                {},
                {key: [(4, [10, 15])]},
            )

        for bad in (
            {"station_id": "w3"},
            {"inferred": False},
            {"stop_key": "la/15/10"},
            {"stop_index": -1},
        ):
            with self.assertRaises(ValueError):
                load(p | bad)
        load(p | {"arcs": [[4, 3, 1, 1, 7, 8]]})
        self.assertEqual(
            self.db.execute("SELECT overlap,atlas_route_key FROM path_refs").fetchone(),
            ("same_stop", None),
        )
        self.assertEqual(required, {"old"})
        self.db.execute("DELETE FROM path_refs")
        load(p)
        self.assertFalse(required)
        self.assertEqual(
            self.db.execute(
                "SELECT inferred,atlas_route_key FROM matched_routes"
            ).fetchone(),
            (1, "old"),
        )
        with self.assertRaises(sqlite3.IntegrityError):
            load(p)

    def test_proximity_warns_without_linking(self):
        prior = [(1, [0, 0])]
        self.assertEqual(links.overlap(None, 1, [500, 0], prior), "near_stop")
        self.assertEqual(links.overlap(None, 2, [250, 0], prior), "near_stop")
        self.assertEqual(links.overlap(None, 2, [251, 0], prior), "unmatched")

    def test_unregistered_bytes_rejected_before_opening_database(self):
        with (
            patch.object(links, "sha", return_value="x"),
            self.assertRaisesRegex(ValueError, "digest"),
        ):
            links.compile_links(None, None, None, ["x", "x", "changed"])


if __name__ == "__main__":
    unittest.main(verbosity=2)
