"""Synthetic checks only. No map or motion packets."""
from contextlib import redirect_stdout
from io import StringIO
from pathlib import Path
import sqlite3
from unittest import TestCase

from . import rim_local as local
from .census import CITY, Q


class LocalLinks(TestCase):
    def setUp(self):
        db = self.db = sqlite3.connect(':memory:')
        self.addCleanup(db.close)
        db.executescript(Path(__file__).with_name('census.sql').read_text())
        for n in range(1, 6):
            db.execute("INSERT INTO nodes VALUES (?,?,0,'{}')", (n, n*Q))
        for w, kind, ns in ((7, 'residential', [2, 3, 4]), (8, 'secondary', [1, 2]),
                            (9, 'secondary', [4, 5])):
            db.execute("INSERT INTO ways VALUES (?,?,?,1,1,'open',3,'',?,0,0,0)",
                       (w, kind, '{"highway":"'+kind+'"}', len(ns)))
            db.executemany('INSERT INTO way_nodes VALUES (?,?,?)',
                           ((w, j, n) for j, n in enumerate(ns)))
        self.paths = {1: [(n*Q, 0) for n in (2, 3, 4)], 2: [(n*Q, 0) for n in (4, 3, 2)]}
        self.match = {1: {0: (7, 0, 1), 1: (7, 1, 1)}, 2: {0: (7, 1, -1), 1: (7, 0, -1)}}

    def run_proof(self):
        with redirect_stdout(StringIO()):
            return local.way_proof(self.db, self.paths, self.match)

    def test_return_pair_at_single_contact(self):
        self.db.execute("UPDATE ways SET access='private' WHERE id=9")
        self.assertEqual(self.run_proof(), {1: 3, 2: 3})
        del self.paths[2]
        with self.assertRaisesRegex(ValueError, 'return'):
            self.run_proof()

    def test_oneway_requires_both_contacts(self):
        self.db.execute("UPDATE ways SET dirs=1 WHERE id=7")
        with self.assertRaisesRegex(ValueError, 'access'):
            self.run_proof()
        del self.paths[2]
        self.assertEqual(self.run_proof(), {1: 1})
        self.db.execute("INSERT INTO passage VALUES (5,'gate')")
        with self.assertRaisesRegex(ValueError, 'one-way'):
            self.run_proof()

    def test_no_control_bypass(self):
        for tags in ('{"highway":"stop"}', '{"crossing:signals":"yes"}',
                     '{"access":"private"}', '{"highway":"give_way"}'):
            self.db.execute('UPDATE nodes SET tags=? WHERE id=3', (tags,))
            with self.assertRaisesRegex(ValueError, 'control'):
                self.run_proof()
        self.db.execute("UPDATE nodes SET tags='{}' WHERE id=3")
        self.db.execute('INSERT INTO turns VALUES (1,?,?)',
                        ('{"restriction":"no_straight_on"}',
                         '[["from","w",7],["via","n",3],["to","w",7]]'))
        with self.assertRaisesRegex(ValueError, 'interior turn'):
            self.run_proof()

    def test_half_open_mask_clock_and_grade(self):
        p = (CITY[0]+Q, 0, 0, 0, 0)
        q = (CITY[0]+2*Q, 0, 400, 0, 0)
        self.assertGreater(local.check_lane(p, q, 15), 0)
        for bad in ((CITY[0]-1, 0, 0, 0, 0), (*p[:2], 400, 0, 0),
                    (*p[:4], 1), (*p[:4], 2), (*p[:4], 4)):
            with self.assertRaises(ValueError):
                local.check_lane(bad, q, 15)

    def test_lane_can_leave_city_before_centreline(self):
        p = (CITY[0]+1, 0, 0, 0, 0)
        q = (CITY[0]+1, Q, 400, 0, 0)
        self.assertGreater(local.check_lane(p, q, 0), 0)
        with self.assertRaisesRegex(ValueError, 'outside city'):
            local.check_lane(p, q, 15)
