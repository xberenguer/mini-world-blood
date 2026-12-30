"""Standalone source-ID fixtures for incremental local reachability."""

import json
import sqlite3
import unittest

from .home_graph import SHA, load
from .home_reach import releases, supplemental, windows


class Reach(unittest.TestCase):
    def setUp(self):
        db = self.db = sqlite3.connect(":memory:")
        self.addCleanup(db.close)
        db.executescript("""
        CREATE TABLE meta(key,value);
        CREATE TABLE ways(id PRIMARY KEY,highway,access,dirs,valley_m,node_count,tags);
        CREATE TABLE nodes(id PRIMARY KEY,x64,y64,tags);
        CREATE TABLE way_nodes(way_id,seq,node_id);
        CREATE TABLE passage(node_id,kind);
        CREATE TABLE turns(tags,members);
        CREATE VIEW vertices AS SELECT w.*,n.x64,n.y64 FROM way_nodes w JOIN nodes n ON n.id=w.node_id;
        """)
        db.executemany("INSERT INTO meta VALUES(?,?)", [("sha256", SHA), ("verified", "1")])
        for i, (x, y) in enumerate(
            [
                (0, 0),
                (100, 0),
                (115, 0),
                (200, 0),
                (300, 0),
                (200, 100),
                (100, -100),
                (115, -100),
                (400, 0),
                (400, 100),
                (20, 0),
                (115, 100),
            ]
        ):
            db.execute(
                "INSERT INTO nodes VALUES(?,?,?,?)", (i, 64 * (3000 + x), 64 * (1500 + y), "{}")
            )
        self.add(1, "residential", [0, 1, 2, 3, 4], 3, "Local")
        self.add(2, "secondary", [6, 1], 1, "Main")
        self.add(3, "secondary", [2, 7], 1, "Main")
        self.add(4, "residential", [3, 5], 3, "Side")
        self.add(5, "residential", [8, 9], 3, "Existing")
        self.add(6, "primary", [10, 8], 3, "Other")
        self.add(7, "secondary", [11, 2], 1, "Main")
        self.rule = {"restriction": "no_u_turn", "type": "restriction"}
        self.parts = [["from", "w", 2], ["via", "w", 1], ["to", "w", 3]]
        self.relation()
        # A nonempty inventory with an unrelated record.
        self.owners = {(999, 0): (3, 0)}

    def add(self, w, h, ns, d, name):
        t = json.dumps({"highway": h, "name": name})
        self.db.execute("INSERT INTO ways VALUES(?,?,?,?,?,?,?)", (w, h, "open", d, 1, len(ns), t))
        self.db.executemany(
            "INSERT INTO way_nodes VALUES(?,?,?)", [(w, i, n) for i, n in enumerate(ns)]
        )

    def relation(self):
        self.db.execute(
            "INSERT INTO turns VALUES(?,?)", (json.dumps(self.rule), json.dumps(self.parts))
        )

    def ready(self):
        return load(self.db, self.owners, True, reach=True)

    def test_no_ledger_no_extension(self):
        self.assertFalse(load(self.db, {}, True, reach=True).windows)

    def test_only_adjacent_unowned_middle_chord_held(self):
        base = load(self.db, self.owners, True)
        self.db.execute("DROP TABLE temp.link")
        n = self.ready()
        self.assertEqual(n.windows, {1: (1, 1, 2, "residential")})
        self.assertIn(1, n.controls[2])
        self.assertIn((1, 1), n.reasons)
        self.assertEqual(
            [b.way for b in n.blocks[1 : len(base.blocks)]], [b.way for b in base.blocks[1:]]
        )
        before = list(base.tours())
        after = [(i, a, b) for g, i, a, b in releases(n)]
        self.assertEqual(before, after[: len(before)])
        self.assertIn(4, [n.blocks[i].way for i, _, _ in after[len(before) :]])
        for i, a, b in after:
            for k in a + b:
                part = n.blocks[abs(k)]
                if part.way == 1:
                    self.assertNotIn(1, range(part.seq, part.seq + len(part.nodes) - 1))
        self.assertEqual(len(after), len({i for i, a, b in after}))
        self.assertEqual([(i, a, b) for g, i, a, b in releases(n)], after)

    def test_reversed_arm_order(self):
        self.db.execute("UPDATE ways SET dirs=2 WHERE id IN (2,3)")
        self.assertFalse(windows(self.db, self.owners))
        self.db.execute("UPDATE way_nodes SET seq=1-seq WHERE way_id IN (2,3)")
        self.assertTrue(windows(self.db, self.owners))

    def test_nonadjacent_or_ambiguous_hold(self):
        self.db.execute("UPDATE way_nodes SET node_id=3 WHERE way_id=3 AND seq=0")
        self.assertFalse(windows(self.db, self.owners))
        self.db.execute("INSERT INTO way_nodes VALUES(3,2,2)")
        self.assertFalse(windows(self.db, self.owners))

    def test_owner_or_held_never_split(self):
        for record in ((1, 0), (0, 1), (3, 1)):
            self.assertFalse(windows(self.db, {(1, 0): record}))

    def test_other_relation_or_exception_holds_entire_way(self):
        for key in ("except", "restriction:conditional"):
            self.db.execute("DELETE FROM turns")
            self.rule[key] = "bus"
            self.relation()
            self.assertFalse(windows(self.db, self.owners))
            del self.rule[key]
        self.db.execute("DELETE FROM turns")
        self.relation()
        self.relation()
        self.assertFalse(windows(self.db, self.owners))

    def test_gate_signal_private_and_paired_excluded(self):
        n = self.ready()
        live = next(i for i, b in enumerate(n.blocks) if b and b.way == 5)
        for field in ("gate", "gated"):
            n.blocks[1].gate = n.blocks[1].gated = False
            setattr(n.blocks[1], field, True)
            x = supplemental(n, {live})
            self.assertNotIn(1, x.outgoing.get(3, ()))
            self.assertNotIn(live, x.outgoing.get(8, ()))
        n.blocks[1].gate = n.blocks[1].gated = False
        n.tags[5] = {"crossing:signals": "yes"}
        self.assertNotIn(1, supplemental(n, set()).outgoing.get(3, ()))
        n.tags.clear()
        n.restricted.add(4)
        self.assertNotIn(1, supplemental(n, set()).outgoing.get(3, ()))

    def test_remote_arterial_excludes_both_ends_and_other_services(self):
        self.db.execute("UPDATE ways SET highway='tertiary' WHERE id=1")
        n = self.ready()
        self.assertFalse(n.potential(-1, False))
        n.port[3].append((888, 3))
        x = supplemental(n, set())
        self.assertEqual(x.port[3], [(1, 3)])
        self.assertTrue(x.potential(-1, False))
        self.assertIn((888, 3), n.port[3])
        n.port[5] = [(888, 3)]
        self.assertEqual(supplemental(n, set()).port[5], [])
        n.windows[1] = (3, 3, 4, "tertiary")
        self.assertEqual(supplemental(n, set()).port[3], [])


if __name__ == "__main__":
    unittest.main()
