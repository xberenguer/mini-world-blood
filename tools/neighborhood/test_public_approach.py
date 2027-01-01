"""The supplemental traffic can reach a public spur, never its gated end."""
from collections import Counter
import json
import sqlite3
import unittest

from . import public_approach as access
from . import valley_flow as flow


class GateApproach(unittest.TestCase):
    def setUp(self):
        self.db = sqlite3.connect(':memory:')
        self.addCleanup(self.db.close)
        self.db.executescript("""
            CREATE TABLE ways(id INTEGER PRIMARY KEY, tags, access, dirs, rank);
            CREATE TABLE nodes(id INTEGER PRIMARY KEY, x64, y64, tags);
            CREATE TABLE vertices(way_id, seq, node_id, x64, y64);
            CREATE VIEW way_nodes AS SELECT way_id, node_id FROM vertices;
            CREATE TABLE passage(node_id);
            CREATE TABLE turns(members);
            INSERT INTO passage VALUES(5);
        """)
        # 1--2--3--4 is through access. The extension from 3 to 5 crosses
        # a barrier. The whole access way, including 2--3, starts withheld.
        for node, x, y in [(1,-640,0), (2,0,0), (3,640,0), (4,1280,0), (5,640,640)]:
            self.db.execute('INSERT INTO nodes VALUES(?,?,?,?)', (node,x-128000,y,'{}'))
        for key, kind, path in [(10,'secondary',[1,2]), (20,'service',[2,3,5]),
                                (30,'tertiary',[3,4])]:
            tags = json.dumps(dict(highway=kind))
            self.db.execute('INSERT INTO ways VALUES(?,?,?,?,?)', (key,tags,'open',3,1))
            for i, n in enumerate(path):
                self.db.execute('INSERT INTO vertices SELECT ?,?,id,x64,y64 FROM nodes WHERE id=?',
                                (key,i,n))

    def candidates(self, kept=(10,30)):
        held = {20:'unverified access or egress'}
        return [item for group in access.runs(self.db, set(kept), held, Counter(), flow)
                for item in group]

    def test_only_public_part_with_proven_entrance_and_exit(self):
        found = self.candidates()
        self.assertEqual({(e.entry,e.exit,i,j) for e,i,j,*_ in found},
                         {(2,3,0,1),(3,2,0,1)})
        for e,_,_,_,arrivals,departures in found:
            self.assertEqual(arrivals[-1][3], e.entry)
            self.assertEqual(departures[0][2], e.exit)
        self.assertFalse(self.candidates((10,)))
        self.assertFalse(self.candidates((30,)))

    def test_through_witness_respects_one_way_and_restrictions(self):
        self.db.execute('UPDATE ways SET tags=?,dirs=1 WHERE id=30',
                        (json.dumps(dict(highway='tertiary', oneway='yes')),))
        self.assertEqual([e.d for e,*_ in self.candidates()], [1])
        self.db.execute('INSERT INTO turns VALUES(?)', (json.dumps([['via','n',3]]),))
        self.assertFalse(self.candidates())

    def test_gate_on_another_way_can_block_the_lane_midpoint(self):
        self.db.execute("INSERT INTO nodes VALUES(6,-127680,1,'{}')")
        self.db.execute('INSERT INTO passage VALUES(6)')
        self.assertFalse(self.candidates())

    def test_no_private_or_uncertain_fragments(self):
        for key, value in [('motor_vehicle','private'), ('access:conditional','yes @ (Mo)'),
                           ('turn:lanes','right'), ('bridge','yes'), ('service','driveway')]:
            with self.subTest(key=key):
                raw = {'highway':'service', key:value}
                self.assertIsNone(access.permitted(raw, 'open', 3, 1))
        self.db.execute("UPDATE ways SET access='private' WHERE id=20")
        self.assertFalse(self.candidates())
