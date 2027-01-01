"""Offline tests for the inference sidecar. No private source files needed."""

import itertools
import unittest
from collections import defaultdict

import shapely as sh

from . import forecourts as fc


def add_way(g, wid, nodes, internal=True, **tags):
    tags["highway"] = "service" if internal else "secondary"
    g.edges(
        wid,
        3,
        tags,
        [(i, a, b) for i, (a, b) in enumerate(itertools.pairwise(nodes))],
        len(nodes),
        internal,
    )


def site(uid="w90", **tags):
    return {
        "object_id": uid,
        "station_id": uid,
        "status": "registered",
        "registered": 1,
        "tags": tags,
        "kind": "fuel",
        "access_class": fc.evidence.access(tags),
        "holds": [],
    }


def fixture(obstacles=(), streets=None, reverse=False, closed=False, **tags):
    g = fc.ForecourtGraph(fc.Obstacles(obstacles, streets))
    g.xy = {1: (-10, 0), 2: (0, 0), 3: (0, -20), 4: (-10, -20)}
    if closed:
        g.closed.add(3)
    add_way(g, 11, [1, 2], False, oneway="yes")
    seq = [3, 2] if reverse else [2, 3]
    add_way(g, 12, seq, **tags)
    add_way(g, 13, [3, 4], False, oneway="yes")
    t = fc.locate(
        {"way_id": "w12", "node_ids": seq},
        sh.LineString([g.xy[n] for n in seq]),
        10,
        "canopy",
        "w90",
        "tagged_roof",
        10,
    )
    g.begin("w90")
    return g, t


def lot_loop(oneway="no"):
    g = fc.ForecourtGraph(fc.Obstacles([]))
    g.xy = {
        1: (-12, 0),
        2: (0, 0),
        3: (0, -10),
        4: (-20, -10),
        5: (-20, -30),
        6: (0, -30),
        7: (12, 0),
    }
    add_way(g, 91, [1, 2, 7], False, oneway="yes")
    add_way(g, 92, [2, 3], oneway=oneway)
    add_way(g, 93, [3, 4, 5, 6, 3], oneway="yes")
    g.begin("w90")
    return g, {"way": 93, "segment": 1, "a": 4, "b": 5, "stop": [-20, -20]}


def drives(*pairs):
    w = fc.SurveyWays.__new__(fc.SurveyWays)
    w.ids = list(range(1, len(pairs) + 1))
    w.rows = {i: {"way_id": f"w{i}", "node_ids": [i * 10, i * 10 + 1]} for i in w.ids}
    w.lines = {i: sh.LineString(pts) for i, (pts, _) in enumerate(pairs, 1)}
    w.tree = sh.STRtree(list(w.lines.values()))
    w.tags = {
        i: dict(highway="service", **tags) for i, (_, tags) in enumerate(pairs, 1)
    }
    return w


class DirectedPathTests(unittest.TestCase):
    def test_reverse_original_arc_and_split(self):
        g, t = fixture(reverse=True, oneway="-1", access="customers")
        g.controls[2] = {"highway": "stop"}
        paths, why = fc.trace(
            g, "vegas", "w90", {"w90": site()}, [t], {"w90": [sh.box(-5, -15, 5, -5)]}
        )
        self.assertEqual(len(paths), 1, why)
        path = paths[0]
        self.assertEqual(path["arcs"][1], [12, 3, 0, -1, 2, 3])
        self.assertEqual(path["length_m"], 20)
        self.assertEqual(path["vertices"][path["stop_index"]], [0, -1000, 0, 0])
        self.assertEqual(path["vertices"][1][3], 1)
        self.assertTrue(path["inferred"])
        self.assertEqual(path["confidence"], "high")
        self.assertEqual(path["reasons"], ["access_unspecified"])
        self.assertIn("customers_on_path", path["flags"])
        for field in ("eligibility", "products", "ways"):
            self.assertNotIn(field, path)

    def test_known_holds_and_weak_crossing(self):
        g, t = fixture()
        obj = site(access="yes")
        for altered in (
            site(access="private"),
            dict(obj, status="hold"),
            dict(obj, holds=["possible_site_alias"]),
            site(opening_hours="Mo 12:00-14:00"),
        ):
            paths, why = fc.trace(g, "vegas", "w90", {"w90": altered}, [t], {})
            self.assertFalse(paths)
            self.assertTrue(why)
        paths, why = fc.trace(g, "la", "w90", {"w90": obj}, [dict(t, inside_m=4)], {})
        self.assertEqual(paths[0]["confidence"], "candidate")
        self.assertIn("terminal_review", paths[0]["reasons"])
        self.assertRaises(
            ValueError,
            fc.trace,
            g,
            "la",
            "w90",
            {"w90": obj},
            [dict(t, terminal="forecourt")],
            {},
        )

    def test_directions_barriers_and_prohibitions(self):
        for tags in (
            {"oneway": "-1"},
            {"motor_vehicle": "private"},
            {"access": "no"},
            {"barrier": "gate"},
            {"closed": True},
            {"bridge": "yes"},
            {"service": "drive-through"},
            {"width": "1.8"},
            {"oneway:conditional": "yes @ (Mo)"},
            {"access:forward": "no"},
        ):
            with self.subTest(tags=tags):
                g, t = fixture(**tags)
                self.assertIsNone(fc.solve(g, t, {12})[0])
        for restriction in ("no_right_turn", "only_straight_on"):
            g, t = fixture()
            target = 12 if restriction.startswith("no_") else 88
            g.restriction(
                55,
                {"restriction": restriction},
                [("w", 11, "from"), ("n", 2, "via"), ("w", target, "to")],
            )
            self.assertIsNone(fc.solve(g, t, set())[0])

    def test_unconnected_drive_and_dead_end(self):
        g, t = fixture()
        # Nearby coordinates have no bearing on graph incidence.
        g.xy[8] = g.xy[3]
        g.after[3].clear()
        add_way(g, 14, [8, 4], False, oneway="yes")
        result, why = fc.solve(g, t, set())
        self.assertIsNone(result)
        self.assertIn("no_legal_exit", why)

    def test_unshared_street_and_collision_vetoes(self):
        street = fc.Streets([(91, 92)], {91: (-3, -12), 92: (3, -12)})
        g, t = fixture(streets=street)
        self.assertIsNone(fc.solve(g, t, set())[0])
        self.assertIn("unshared_street", g.veto)
        for owner, reason in (
            (None, "building"),
            ("other", "other_site"),
            (None, "equipment_collision"),
            (None, "restricted_lot"),
        ):
            g, t = fixture([(owner, reason, sh.box(0.9, -9, 2, -7))])
            self.assertIsNone(fc.solve(g, t, set())[0])
            self.assertIn(reason, g.veto)
        g, t = fixture([("w90", "other_site", sh.box(-3, -12, 3, -7))])
        self.assertIsNotNone(fc.solve(g, t, set())[0])

    def test_bidirectional_stem_and_simple_circulation(self):
        g, t = lot_loop()
        result, why = fc.solve(g, t, set())
        self.assertIsNotNone(result, why)
        distance, chain, _ = result
        self.assertEqual(distance, 100.0)
        self.assertEqual(
            [(e.way, e.d) for e in (chain[1], chain[-2])], [(92, 1), (92, -1)]
        )
        g, t = lot_loop("yes")
        self.assertIsNone(fc.solve(g, t, set())[0])

    def test_bow_tie_and_nonidentical_return(self):
        g, t = lot_loop()
        _, chain, at = fc.solve(g, t, set())[0]
        g.xy[4], g.xy[5] = g.xy[5], g.xy[4]
        self.assertIsNone(fc.circuit(g, chain, at))
        g.xy[4], g.xy[5] = g.xy[5], g.xy[4]
        chain[-2].way = 100
        self.assertIsNone(fc.circuit(g, chain, at))

    def test_malformed_target_refused(self):
        g, t = fixture()
        self.assertRaises(ValueError, fc.solve, g, dict(t, a=12345), set())
        self.assertRaises(
            ValueError,
            fc.trace,
            g,
            "vegas",
            "w90",
            {"w90": site()},
            [dict(t, stop=[0.5, -10])],
            {},
        )


class EvidenceTests(unittest.TestCase):
    def test_charger_only_on_unambiguous_aisle(self):
        poi = dict(site("n1"), kind="charging_station", wkt="POINT (0 6)")
        road = [(-10, 0), (10, 0)]
        tags = {"service": "parking_aisle"}
        for ways in (
            drives((road, {})),
            drives((road, tags), ([(-10, 12), (10, 12)], tags)),
            drives((road, tags), ([(1, 3), (-2, 3)], {"access": "private"})),
        ):
            self.assertFalse(list(fc.point_handoff("n1", poi, ways, fc.Obstacles([]))))
        ways = drives((road, tags))
        rows = list(fc.point_handoff("n1", poi, ways, fc.Obstacles([])))
        self.assertEqual(len(rows), 1)
        self.assertEqual(rows[0]["stop"], [0, 0])
        self.assertEqual(rows[0]["lateral_m"], 6)
        wall = fc.Obstacles([(None, "building", sh.box(-1, 3, 1, 4))])
        self.assertFalse(list(fc.point_handoff("n1", poi, ways, wall)))

    def test_fuel_pin_needs_covered_service(self):
        obj = dict(site("n1"), wkt="POINT (1 3)")
        pts = [(-10, 0), (10, 0)]
        for tags in ({}, {"service": "parking_aisle", "covered": "yes"}):
            self.assertFalse(
                list(fc.point_handoff("n1", obj, drives((pts, tags)), fc.Obstacles([])))
            )
        ways = drives((pts, {"covered": "yes"}))
        (item,) = fc.point_handoff("n1", obj, ways, fc.Obstacles([]))
        self.assertEqual(item["terminal"], "covered_lane")
        self.assertEqual(item["stop"], [1, 0])

    def test_separate_roof_only_matching_covered_way(self):
        roof = sh.box(0, -4, 10, 4)
        obs = fc.Obstacles([(("roof", "w55"), "unassigned_roof", roof)])
        ways = drives(([(0, 0), (10, 0)], {"covered": "yes"}))
        hosts = {"n9": dict(site("n9"), wkt="POINT (5 8)")}
        (match,) = fc.independent_roofs(hosts, {"w55": roof}, ways, obs)
        self.assertEqual(match[1]["reference"], "w55")
        self.assertEqual(match[1]["terminal"], "covered_roof")
        self.assertTrue(obs.check("n9", ways.lines[1], covered="w56"))
        self.assertTrue(obs.check("n9", ways.lines[1], covered="w55", through=False))
        self.assertFalse(obs.check("n9", ways.lines[1], covered="w55"))
        hosts["n10"] = dict(site("n10"), wkt="POINT (6 7)")
        self.assertFalse(list(fc.independent_roofs(hosts, {"w55": roof}, ways, obs)))

    def test_plain_forecourt_is_not_a_pump_lane(self):
        ways = drives(([(-10, 0), (10, 0)], {}), ([(-10, 5), (10, 5)], {}))
        area = sh.box(-11, -10, 11, 10)
        items = [
            fc.locate(ways.rows[i], line, 10, "forecourt", "w7", "site_interior", 20)
            for i, line in ways.lines.items()
        ]
        self.assertFalse(
            list(fc.inside_fuel("w7", items[:1], area, ways, fc.Obstacles([])))
        )
        pairs = list(fc.inside_fuel("w7", items, area, ways, fc.Obstacles([])))
        self.assertEqual([p["companion"] for p in pairs], [2, 1])
        self.assertEqual(items[0]["terminal"], "forecourt")
        wall = fc.Obstacles([(None, "building", sh.box(-1, 2, 1, 3))])
        self.assertFalse(list(fc.inside_fuel("w7", items, area, ways, wall)))

    def test_ring_inside_non_simple_survey_way(self):
        coords = [(0, 10), (0, 0), (0, -20), (15, -20), (15, 0), (0, 0)]
        ways = drives((coords, {}))
        ways.rows[1]["node_ids"] = [1, 2, 3, 4, 5, 2]
        roof = sh.box(-3, -15, 4, -5)
        (result,) = fc.loop_handoff("w55", roof, ways)
        self.assertEqual(result["segment"], 1)
        self.assertEqual(result["stop"], [0, -10])
        self.assertEqual(result["inside_m"], 10)
        ways.rows[1]["node_ids"][-1] = 6
        self.assertFalse(list(fc.loop_handoff("w55", roof, ways)))

    def test_short_side_only(self):
        roof = sh.box(0, 0, 30, 10)
        ways = drives(([(-1, -5), (-1, 15)], {}), ([(6, -1), (27, -1)], {}))
        (contact,) = fc.edge_handoff("n1", "w5", roof, None, ways, fc.Obstacles([]))
        self.assertEqual(contact["stop"], [-1.0, 5.0])
        self.assertEqual(contact["inside_m"], 0)
        self.assertFalse(
            list(
                fc.edge_handoff(
                    "n1", "w5", roof, sh.box(0, 0, 32, 12), ways, fc.Obstacles([])
                )
            )
        )

    def test_stop_aliases_and_foreign_claims(self):
        g, t = fixture()
        paths, _ = fc.trace(g, "vegas", "w90", {"w90": site()}, [t], {})
        p = paths[0]
        duplicate = dict(p, target=dict(t, way=88))
        picked = fc.deduplicate(
            "vegas", {"w90": [p, duplicate]}, {"w90": [t]}, defaultdict(set)
        )
        self.assertEqual(len(picked["w90"]), 1)
        self.assertEqual(picked["w90"][0]["stop_key"], "vegas/0/-1000")
        why = defaultdict(set)
        other = dict(t, way=55, stop=[2.0, -10.0])
        picked = fc.deduplicate(
            "vegas", {"w90": paths}, {"w90": [t], "n2": [other]}, why
        )
        self.assertFalse(picked["w90"])
        self.assertIn("competing_terminal", why["w90"])


if __name__ == "__main__":
    unittest.main()
