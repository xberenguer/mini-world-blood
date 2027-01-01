"""Offline regression fixtures for site status, connectors and paths."""
import unittest

from . import source, evidence as ev, extract, join, survey


def row(uid, kind, wkt, **tags):
    return dict(object_id=uid, tags=tags, kind=kind, wkt=wkt, version=1,
                timestamp="2026-12-26T21:21:21Z", geometry="point" if uid[0] == "n" else "closed_way")


class Tags(unittest.TestCase):
    def test_public_requires_access_tag(self):
        self.assertEqual(ev.access({"fee": "no", "motorcar": "designated"}), "unspecified")
        self.assertEqual(ev.access({"access": "yes", "motorcar": "designated"}), "explicit_yes")
        self.assertEqual(ev.access({"access": "customers"}), "customers")
        self.assertEqual(ev.access({"access": "yes", "motor_vehicle": "no"}), "restricted")
        self.assertEqual(ev.access({"membership": "yes"}), "members")
        self.assertEqual(ev.access({"access": "yes", "access:conditional": "no @ 22:00-07:00"}), "conditional")

    def test_evidence_separation(self):
        self.assertEqual(source.kind({"amenity": "charging_station"}), "charging_station")
        self.assertEqual(source.kind({"man_made": "charge_point"}), "charge_point")
        self.assertEqual(source.kind({"amenity": "parking_space", "parking_space": "charging"}), "charging_space")
        self.assertEqual(source.kind({"man_made": "gas_pump"}), "fuel_pump")
        self.assertEqual(source.kind({"shop": "convenience", "fuel:lpg": "yes"}), "fuel_evidence")
        self.assertIn("lifecycle_disused", ev.limits({"disused:amenity": "fuel"}))
        self.assertNotEqual(source.kind({"socket:nacs": "2"}), "charging_station")

    def test_explicit_units_and_no_summing(self):
        t = {"socket:nacs": "10", "socket:nacs:output": "250", "socket:type1": "yes",
             "socket:type1:output": "7200 W", "socket:type1_combo": "2",
             "socket:type1_combo:output": "125 kW", "charging_station:output": "0.4 MW"}
        plugs = {p["socket"]: p for p in ev.connectors(t)}
        self.assertEqual(plugs["nacs"]["count"], 10)
        self.assertIsNone(plugs["nacs"]["power_kw"])
        self.assertIn("no_output_unit", plugs["nacs"]["flags"])
        self.assertEqual(plugs["type1"]["power_kw"], 7.2)
        self.assertIsNone(plugs["type1"]["count"])
        self.assertEqual(ev.ratings(t)["max_socket_kw"], 125)
        self.assertEqual(ev.ratings(t)["power_kw"], 400)
        self.assertIsNone(ev.quantity("12 kVA"))
        self.assertIsNone(ev.quantity("12;45"))
        self.assertIsNone(ev.ratings({"socket:x": "no", "socket:x:output": "25 kW"})["max_socket_kw"])

    def test_parallel_banks_need_matching_written_units(self):
        t = {"socket:nacs": "48;16", "socket:nacs:output": "250;325"}
        self.assertIsNone(ev.ratings(t)["max_socket_kw"])
        t["description"] = "Original 48 posts are 250 kW. 16 expansion posts are 325 kW."
        plug = next(ev.connectors(t))
        self.assertEqual((plug["count"], plug["power_kw"]), (64, 325))
        t["socket:nacs"] = "16;48"
        self.assertIsNone(ev.ratings(t)["max_socket_kw"])

    def test_explicit_range_and_tag_value_connector(self):
        r = next(ev.connectors({"socket:type2_combo": "12", "socket:type2_combo:output": "184-350 kW"}))
        self.assertEqual((r["range_min_kw"], r["power_kw"]), (184, 350))
        self.assertEqual(r["power_basis"], "explicit_range_max")
        r = next(ev.connectors({"socket:type": "type1", "socket:type:output": "7 kW"}))
        self.assertEqual(r["socket"], "type1")
        self.assertIsNone(r["count"])
        self.assertEqual(r["tag"], "socket:type")
        self.assertIsNone(ev.quantity("19.2 kV"))

    def test_negatives_unknown_and_def(self):
        data = {"fuel:octane_87": "yes", "fuel:octane_91": "unknown", "fuel:diesel": "no",
                "fuel:adblue": "yes", "fuel:discount": "yes"}
        rows = {r["tag"]: r for r in ev.fuels(data)}
        self.assertEqual(rows["fuel:octane_87"]["octane_literal"], "87")
        self.assertEqual(rows["fuel:octane_91"]["availability"], "other")
        self.assertEqual(rows["fuel:diesel"]["availability"], "no")
        self.assertEqual(rows["fuel:adblue"]["group"], "def")
        self.assertEqual(rows["fuel:discount"]["group"], "other_tag")
        self.assertFalse(any(r["group"] == "def" for r in ev.fuels({"fuel:diesel": "yes"})))


class Joins(unittest.TestCase):
    def test_roof_geometry_is_not_a_parcel_and_repeated_controls_keep_node_ids(self):
        canopy = row("w8", "fuel", "POLYGON ((0 0, 1 0, 1 1, 0 0))", building="roof")
        self.assertEqual(survey.footprint(canopy), "canopy")
        controls = source.Controls()
        for node in (15, 14000000001):
            controls.add(node, {"barrier": "gate"})
        self.assertEqual(len(controls.tags), 1)
        self.assertEqual(controls.get(15), controls.get(14000000001))
        self.assertIsNone(controls.get(16))

    def test_registered_alias_and_restricted_hold(self):
        rows = {k: row(k, "fuel", "POINT (1 1)") for k in ("n1", "n2", "n3")}
        raw = {k: {"primary": "n1" if k == "n2" else k, "status": "closed"} for k in rows}
        sites = join.register(rows, {"n1": {}}, raw)
        join.link(rows, sites)
        self.assertEqual(set(sites), {"n1"})
        self.assertEqual(rows["n2"]["status"], "registered_alias")
        self.assertEqual(rows["n2"]["related"], ["n1"])
        self.assertFalse(rows["n2"]["station_id"])
        self.assertEqual(rows["n3"]["status"], "excluded")

    def test_individual_pump_outside_geometry_is_unassigned(self):
        items = [row("w1", "fuel", "POLYGON ((0 0, 10 0, 10 10, 0 10, 0 0))"),
                 row("n2", "fuel_pump", "POINT (5 5)"), row("n3", "fuel_pump", "POINT (10.1 5)"),
                 row("n4", "charge_point", "POINT (3 4)")]
        rows = {r["object_id"]: r for r in items}
        join.link(rows, join.register(rows, {}, {}))
        self.assertEqual(rows["n2"]["station_id"], "w1")
        self.assertFalse(rows["n3"]["station_id"])
        self.assertFalse(rows["n4"]["station_id"])

    def test_shared_source_is_preserved_for_review(self):
        rows = {"n1": row("n1", "charging_station", "POINT (2 3)", name="Example"),
                "n2": row("n2", "charging_station", "POINT (2 4)", name="Example")}
        sites = join.register(rows, {}, {})
        join.link(rows, sites)
        self.assertEqual(len(sites), 2)
        self.assertEqual(rows["n2"]["status"], "hold")
        self.assertIn("possible_site_alias", rows["n1"]["holds"])

    def test_bounds_and_vertical_conflict(self):
        self.assertTrue(extract.inside("la", 0, 0, 320000, 3808000))
        self.assertFalse(extract.inside("la", 0, 0, 320000, 3712000))
        self.assertFalse(extract.inside("la", 0, 0, 448000, 3808000))
        self.assertEqual(extract.camera(13824, -10752), (25088, -21504))
        station = row("n1", "charging_station", "POINT (2 3)", level="3")
        self.assertEqual(join.road_basis({"tags": {"level": "1"}}, station, "station_node"), "level_conflict")
        self.assertEqual(join.road_basis({"tags": {}}, station, "proximity"), "near_only")
        self.assertEqual(join.road_basis({"tags": {}}, station, "touch"), "vertical_review")


if __name__ == "__main__":
    unittest.main()
