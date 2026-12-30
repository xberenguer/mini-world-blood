"""Synthetic fixtures with original node identity and directional ports."""

import unittest

from . import home_graph as graph


def road(net, w, nodes, dirs=3, *, private=False, gate=False, seq=0):
    for n in nodes:
        net.xy.setdefault(n, complex(n * 25, 0))
    length = sum(abs(net.xy[a] - net.xy[b]) for a, b in zip(nodes, nodes[1:]))
    net.add(
        graph.Block(
            w,
            seq,
            tuple(nodes),
            dirs,
            1.5 if dirs == 3 else 0.0,
            (8.0, 8.0),
            length,
            True,
            private or gate,
            gate,
            "",
            67,
        )
    )


def tours(net):
    return {i: (a, b) for i, a, b in net.tours()}


class Pairing(unittest.TestCase):
    def test_directional_ports_on_two_way_block(self):
        net = graph.Network()
        road(net, 10, [1, 2])
        net.port[1].append((90, 1))
        net.port[2].append((91, 2))
        self.assertEqual(tours(net)[1], ((1,), (1,)))

    def test_prefer_existing_reverse_pair(self):
        net = graph.Network()
        road(net, 10, [1, 2])
        net.port[1].append((90, 3))
        net.port[2].append((91, 3))
        self.assertEqual(tours(net)[1], ((-1,), (1,)))

    def test_never_reverse_one_way(self):
        for direction, sign in ((1, 1), (2, -1)):
            net = graph.Network()
            road(net, 10, [1, 2], direction)
            net.port[1].append((90, 3))
            self.assertNotIn(1, tours(net))
            net.port[2].append((91, 3))
            self.assertEqual(tours(net)[1], ((sign,), (sign,)))

    def test_gate_cannot_shortcut(self):
        net = graph.Network()
        road(net, 10, [1, 2])
        road(net, 11, [2, 3], private=True)
        road(net, 12, [3, 4])
        net.port[1].append((90, 3))
        self.assertIn(2, tours(net))
        self.assertNotIn(3, tours(net))

    def test_no_prohibited_outlet(self):
        net = graph.Network()
        road(net, 10, [1, 2])
        net.port[1].append((90, 1))
        net.port[2].append((91, 2))
        net.controls = ({(10, 2): {91}}, {}, set())
        self.assertNotIn(1, tours(net))


class Handoffs(unittest.TestCase):
    def graph(self, *relations):
        import json
        import sqlite3

        db = sqlite3.connect(":memory:")
        self.addCleanup(db.close)
        db.execute("create table turns(tags,members)")
        for tags, via in relations:
            db.execute(
                "insert into turns values(?,?)",
                (
                    json.dumps(tags),
                    json.dumps([["from", "w", 90], ["via", via[0], via[1]], ["to", "w", via[2]]]),
                ),
            )
        net = graph.Network()
        net.controls = graph.controls(db, net.port_ends)
        road(net, 10, [1, 2])
        net.port[1].append((90, 3))
        return net

    def test_via_way_does_not_block_unrelated_movement(self):
        net = self.graph(({"restriction": "no_u_turn"}, ("w", 91, 92)))
        self.assertEqual(net.controls[2], {90, 91, 92})
        self.assertEqual(net.port_ends, {90, 92})
        self.assertIn(1, tours(net))
        self.assertFalse(graph.allowed(net.controls, 90, 1, 91))
        net.port[1] = [(91, 3)]
        self.assertNotIn(1, tours(net))

    def test_via_node_ban_still_applies(self):
        net = self.graph(
            ({"restriction": "no_u_turn"}, ("w", 91, 92)),
            ({"restriction": "no_right_turn"}, ("n", 1, 10)),
        )
        self.assertNotIn(1, tours(net))

    def test_strict_chains_dominate_regardless_of_order(self):
        ordinary = ({"restriction": "no_u_turn"}, ("w", 91, 92))
        for t in (
            {"restriction": "only_straight_on"},
            {"restriction": "no_u_turn", "except": "emergency"},
            {"restriction:conditional": "no_left_turn @ (Mo-Fr)"},
            {"restriction": "unknown"},
        ):
            strict = (t, ("w", 93, 94))
            for order in ((strict, ordinary), (ordinary, strict)):
                with self.subTest(t=t):
                    self.assertNotIn(1, tours(self.graph(*order)))


class Inventory(unittest.TestCase):
    def load(self, roads, tags, owners):
        import json
        import sqlite3

        db = sqlite3.connect(":memory:")
        self.addCleanup(db.close)
        db.executescript("""
        CREATE TABLE meta(key,value);
        CREATE TABLE ways(id,highway,access,dirs,valley_m,node_count,tags);
        CREATE TABLE nodes(id PRIMARY KEY,x64,y64,tags);
        CREATE TABLE way_nodes(way_id,seq,node_id);
        CREATE TABLE passage(node_id,kind);
        CREATE TABLE turns(tags,members);
        CREATE VIEW vertices AS SELECT w.*,n.x64,n.y64 FROM way_nodes w JOIN nodes n ON n.id=w.node_id;
        """)
        db.executemany("INSERT INTO meta VALUES(?,?)", [("verified", "1"), ("sha256", graph.SHA)])
        for w, nodes, scope, d, other in roads:
            t = {"highway": "residential", "access": scope, **other}
            db.execute(
                "INSERT INTO ways VALUES(?,?,?,?,?,?,?)",
                (w, t["highway"], scope, d, 1, len(nodes), json.dumps(t)),
            )
            for i, n in enumerate(nodes):
                raw, flag = tags.get(n, ({}, None))
                db.execute(
                    "INSERT OR IGNORE INTO nodes VALUES(?,?,?,?)",
                    (n, 64 * n * 10, 0, json.dumps(raw)),
                )
                db.execute("INSERT INTO way_nodes VALUES(?,?,?)", (w, i, n))
        db.executemany(
            "INSERT INTO passage VALUES(?,?)", [(n, t[1]) for n, t in tags.items() if t[1]]
        )
        return graph.load(db, owners, True)

    def test_destination_handoff_respects_mask_holds_and_single_branch(self):
        roads = [(10, [1, 2], "destination", 3, {}), (20, [2, 3], "private", 3, {})]
        net = self.load(roads, {}, {(10, 0): (3, 0)})
        self.assertEqual(len(net.blocks), 2)
        self.assertTrue(net.blocks[1].gated)
        self.assertIn(1, tours(net))
        for mask, held in [(1, 0), (2, 0), (3, 1), (0, 1)]:
            self.assertFalse(tours(self.load(roads, {}, {(10, 0): (mask, held)})))
        also = roads + [(30, [2, 4], "open", 3, {})]
        self.assertNotIn(2, self.load(also, {}, {(10, 0): (3, 0)}).port)
        gate = {2: ({"barrier": "gate"}, "gate")}
        self.assertNotIn(2, self.load(roads, gate, {(10, 0): (3, 0)}).port)
        public = [roads[0], (20, [2, 3], "open", 3, {})]
        self.assertFalse(tours(self.load(public, {}, {(10, 0): (3, 0)})))

    def test_private_marker_applies_even_when_access_column_is_open(self):
        net = self.load([(10, [1, 2], "open", 3, {"private": "residents"})], {}, {})
        self.assertTrue(net.blocks[1].gated)

    def test_private_end_does_not_open_a_barrier(self):
        road = [(10, [1, 2], "private", 3, {})]
        terminal = {"access": "private", "highway": "turning_circle"}
        net = self.load(road, {2: (terminal, "restricted")}, {})
        self.assertEqual(len(net.blocks), 2)
        self.assertTrue(net.blocks[1].gated)
        self.assertTrue(graph.blocked(net, 2, "private", False))
        self.assertTrue(graph.blocked(net, 2, "open", True))
        net.port[2].append((30, 3))
        self.assertNotIn(1, tours(net))
        for key, val in [
            ("locked", "yes"),
            ("barrier", "gate"),
            ("ford", "yes"),
            ("motor_vehicle", "no"),
            ("opening_hours", "Mo-Fr"),
        ]:
            net = self.load(road, {2: ({**terminal, key: val}, "restricted")}, {})
            self.assertEqual(len(net.blocks), 1)

    def test_locked_gate_never_becomes_an_access_point(self):
        rows = [(10, [1, 2, 3], "private", 3, {})]
        for flag, raw in [
            ("gate", {"locked": "yes"}),
            ("blocked", {"motor_vehicle": "no"}),
            ("barrier", {"barrier": "bollard"}),
        ]:
            net = self.load(rows, {2: (raw, flag)}, {})
            self.assertEqual(len(net.blocks), 1)
            self.assertFalse(net.port)
