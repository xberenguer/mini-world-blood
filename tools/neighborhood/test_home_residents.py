"""Synthetic closed components with ingress and egress on different streets."""
import io
import json
import sqlite3
import unittest

from . import compile_routes as compiler
from . import home_estates as estates
from . import home_residents as residents
from .home_graph import Network
from .test_home_graph import road


class Interior(unittest.TestCase):
    def fixture(self, one_way=True):
        n = self.n = Network()
        n.access_checked = True
        n.xy = {i: 5000 + complex(z) for i,z in {
            1:0, 2:40, 3:80, 4:-20, 5:120 if one_way else 40+40j,
            6:140 if one_way else 40+60j, 7:40-60j,
        }.items()}
        self.ways = {14,15,16,17,18}
        n.restricted = self.ways.copy()
        road(n, 14, [4,1], 1, private=True, gate=True)
        road(n, 15, [1,2], 1 if one_way else 3, private=True, gate=True)
        road(n, 16, [2,3], 1 if one_way else 3, private=True)
        road(n, 17, [3 if one_way else 2,5], 1 if one_way else 3, private=True, gate=True)
        road(n, 18, [5,6], 1, private=True, gate=True)
        for v in (1,5):
            n.barrier[v] = "gate"
            n.tags[v] = {"barrier":"gate"}
        for b in n.blocks[1:]:
            b.units = 2
            b.population = 5
        return n

    def scope(self):
        return residents.trace(self.n, self.ways, 1, 5, 14, 18)

    def options(self, claimed=(), used=()):
        m = self.scope()
        self.n.checkpoints = (m,) if m else ()
        return list(estates.candidates(self.n, self.n.checkpoints, claimed, used))

    def test_one_way_split_at_the_same_station(self):
        n = self.fixture()
        options = self.options()
        self.assertEqual([i for i,*_ in options], [2,3,4])
        for pair in options:
            i, a, b, m = pair
            self.assertEqual(b[:-1]+a, (2,3,4))
            self.assertEqual((a[0],b[-1]), (i,i))
            out, back = estates.inside_pair(n, *pair, compiler.hazard)
            self.assertEqual(out[0][:2], back[-1][:2])
        data, report, used = compiler.encode(n, io.StringIO())
        self.assertEqual(set(used), {2,3,4})
        self.assertEqual(report["routes"], 3)
        self.assertEqual(compiler.RECORD.unpack_from(data,32)[-1], 5)
        with self.assertRaises(ValueError):
            estates.inside_pair(n, 3, (3,4), (2,-3), m, compiler.hazard)

    def test_resident_tree_uses_interior_only(self):
        n = self.fixture(False)
        (pair,) = self.options()
        self.assertEqual(pair[:3], (3,(-3,4),(2,3)))
        estates.inside_pair(n, *pair, compiler.hazard)
        self.assertFalse(self.options(claimed={2}))
        self.assertFalse(self.options(used={4}))
        n.controls[0][16,2] = {17}
        self.assertFalse(self.options())

    def test_explicit_resident_scope_on_every_street(self):
        n = self.fixture()
        self.ways.remove(16)
        self.assertFalse(self.options())
        self.ways.add(16)
        n.tags[1]["access"] = "private"
        self.assertFalse(self.options())
        n.tags[1].pop("access")
        n.port[2].append((98,3))
        self.assertFalse(self.options())

    def test_unknown_branch_or_control_holds_entire_chain(self):
        n = self.fixture()
        n.controls[1][15,2] = {97}
        self.assertFalse(self.options())
        n.controls[1].clear()
        n.tags[2] = {"crossing:signals":"yes"}
        self.assertFalse(self.options())
        n.tags[2] = {"highway":"crossing", "crossing:signals":"no"}
        self.assertEqual(len(self.options()), 3)
        road(n, 19, [2,7], 1, private=True)
        self.assertFalse(self.options())

    def test_disallow_mixed_flow_and_wrong_outside_direction(self):
        n = self.fixture()
        n.blocks[3].dirs = 3
        self.assertFalse(self.options())
        n.blocks[3].dirs = 1
        n.blocks[1].dirs = 3
        self.assertFalse(self.options())

    def test_reviewed_tags_are_required(self):
        db = sqlite3.connect(":memory:")
        self.addCleanup(db.close)
        db.execute("CREATE TABLE ways(id,highway,access,tags)")
        t = {"access":"private", "private":"residents", "surface":"asphalt"}
        for i, changes in enumerate(({}, {"private":""}, {"motor_vehicle":"no"},
                                     {"locked":"yes"}, {"access:conditional":"no @ (Sa)"})):
            db.execute("INSERT INTO ways VALUES(?,'residential','private',?)",
                       (i+1, json.dumps(t | changes)))
        self.assertEqual(residents.resident_ways(db), {1})
