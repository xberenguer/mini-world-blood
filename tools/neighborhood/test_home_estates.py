"""Small original-node examples. No survey, pack or real locations needed."""
import io
import json
import sqlite3
import unittest

from . import compile_routes as compiler
from . import home_estates as estates
from .home_graph import Network
from .home_paths import Unresolved, sample
from .test_home_graph import road


class Checkpoints(unittest.TestCase):
    def fixture(self, *, split=False, separate=False, short=False):
        db = self.db = sqlite3.connect(":memory:")
        self.addCleanup(db.close)
        db.executescript("""
            CREATE TABLE ways(id PRIMARY KEY, highway, tags, rank);
            CREATE TABLE way_nodes(way_id, node_id);
        """)
        n = self.n = Network()
        n.access_checked = True
        n.windows = {80: (0, 888, 889, "residential")}
        n.arterials.add(99)
        n.xy = {i: 5000 + complex(z) for i, z in {
            1: -100, 2: 0, 3: 5 if short else 40, 4: 80, 5: 40 + 16j,
            6: 80 + 16j, 7: 16j, 8: 60j, 9: -200,
        }.items()}
        road(n, 10, [1, 2])
        n.blocks[1].units = 3.25
        n.blocks[1].population = 7
        n.port[4].append((99, 3))
        db.execute("INSERT INTO ways VALUES(99,'tertiary',?,3)", (json.dumps({"name":"Road"}),))

        def arm(w, a, g, b, d):
            road(n, w, [a, g], d, gate=True)
            road(n, w, [g, b], d, gate=True, seq=1)
            n.blocks[-1].name = n.blocks[-2].name = "Drive"
            n.tags[g] = {"barrier":"gate", "barrier:keypad":"yes"}
            n.barrier[g] = "gate"
            t = json.dumps({"name":"Drive", "highway":"residential"})
            db.execute("INSERT INTO ways VALUES(?,'residential',?,1)", (w, t))
            db.execute("INSERT INTO way_nodes VALUES(?,?)", (w,g))

        arm(20, 2, 3, 4, 1 if split else 3)
        if split:
            n.port[6].append((99, 3))
            arm(21, 6, 5, 7 if separate else 2, 1)
        return n

    def options(self, claimed=(), used=()):
        n = self.n
        n.checkpoints = estates.survey(n, self.db)
        return list(estates.candidates(n, n.checkpoints, claimed, used))

    def test_stop_short_of_gate_no_public_transfer(self):
        n = self.fixture()
        self.assertFalse(n.potential(2, False))
        self.assertFalse(n.potential(-2, True))
        (pair,) = self.options()
        self.assertEqual(pair[:3], (1, (1,2), (-2,-1)))
        a, b = estates.inside_pair(n, *pair, compiler.hazard)
        self.assertEqual(a[-1][:2], sample(n.xy[3] - 7 - 1.5j))
        self.assertEqual(b[0][:2], sample(n.xy[3] - 7 + 1.5j))
        self.assertNotIn(3, n.port)
        self.assertEqual(n.tags[3]["barrier:keypad"], "yes")

    def test_opt_in_appends_once_and_keeps_the_real_weights(self):
        n = self.fixture()
        self.assertEqual(compiler.encode(n, io.StringIO())[1]["routes"], 0)
        self.options()
        data, report, used = compiler.encode(n, io.StringIO())
        self.assertEqual(report["routes"], 1)
        self.assertEqual(report["status"]["checkpoint"], 1)
        self.assertEqual(compiler.RECORD.unpack_from(data, 32)[-3:], (3250, 7000, 1))
        self.assertEqual(used, {1:2, 2:2})
        self.assertEqual(data, compiler.encode(n, io.StringIO())[0])

    def test_directed_pair_same_inner_junction(self):
        self.fixture(split=True)
        (pair,) = self.options()
        self.assertEqual(pair[:3], (1, (1,2), (5,-1)))
        estates.inside_pair(self.n, *pair, compiler.hazard)
        self.n.port[6] = [(99,2)]
        self.assertEqual(self.options(), [])

    def test_split_needs_exact_open_cross_block_and_real_turn(self):
        n = self.fixture(split=True, separate=True)
        self.assertFalse(self.options())
        road(n, 30, [7,2])
        (pair,) = self.options()
        self.assertEqual(pair[:3], (1, (1,2), (5,6,-1)))
        estates.inside_pair(n, *pair, compiler.hazard)
        self.assertFalse(self.options(used={6}))
        n.controls[0][21,7] = {30}
        self.assertFalse(self.options())

    def test_checkpoint_is_no_grant(self):
        for key, value in (("access","private"),("locked","yes"),("motor_vehicle","no"),
                           ("private","residents"),("opening_hours","24/7"),("barrier","chain")):
            with self.subTest(key=key):
                n = self.fixture()
                n.tags[3][key] = value
                self.assertFalse(self.options())

    def test_control_on_either_move_or_a_second_mouth_holds(self):
        n = self.fixture()
        n.controls[0][20,2] = {10}
        self.assertFalse(self.options())
        n.controls[0].clear()
        n.controls[1][10,2] = {90}
        self.assertFalse(self.options())
        n.controls[1].clear()
        n.tags[2] = {"crossing:signals":"yes"}
        self.assertFalse(self.options())
        n.tags.pop(2)
        road(n, 88, [2,8], gate=True)
        n.tags[8] = {"barrier":"gate"}
        n.barrier[8] = "gate"
        self.assertFalse(self.options())

    def test_unavailable_private_used_or_unweighted_is_not_a_home(self):
        n = self.fixture()
        self.assertFalse(self.options(claimed={1}))
        self.assertFalse(self.options(used={1}))
        n.restricted.add(10)
        self.assertFalse(self.options())
        n.restricted.clear()
        n.blocks[1].dirs = 1
        self.assertFalse(self.options())
        n.blocks[1].dirs = 3
        n.blocks[1].units = 0
        self.assertFalse(self.options())

    def test_no_interpolation_between_disconnected_pieces(self):
        n = self.fixture()
        n.blocks[3].seq = 2
        self.assertFalse(self.options())
        n.blocks[3].seq = 1
        n.controls[0][99,4] = {20}
        self.assertFalse(self.options())
        n.controls[0].clear()
        self.db.execute("INSERT INTO way_nodes VALUES(99,3)")
        self.assertFalse(self.options())

    def test_short_setback_and_malformed_paths_are_rejected(self):
        n = self.fixture(short=True)
        (pair,) = self.options()
        with self.assertRaisesRegex(Unresolved, "setback"):
            estates.inside_pair(n, *pair, compiler.hazard)
        with self.assertRaises(ValueError):
            estates.inside_pair(n, 1, (1,2,3), (-3,-2,-1), pair[-1], compiler.hazard)

    def test_uncertified_data_and_failed_hazards_stay_held(self):
        n = self.fixture()
        n.access_checked = False
        self.assertFalse(self.options())
        n.access_checked = True
        (pair,) = self.options()
        def reject(points):
            raise Unresolved("dedicated plate")
        with self.assertRaisesRegex(Unresolved, "dedicated plate"):
            estates.inside_pair(n, *pair, reject)

    def test_two_split_arterial_ids_are_one_physical_pair(self):
        n = self.fixture()
        self.db.execute("INSERT INTO ways SELECT 98,highway,tags,rank FROM ways WHERE id=99")
        n.arterials.add(98)
        n.port[4].append((98,3))
        (pair,) = self.options()
        self.assertEqual(pair[-1].roads, (98,99))

    def test_negative_original_direction_is_preserved(self):
        n = self.fixture()
        n.blocks[2].nodes = (3,2)
        n.blocks[2].seq = 1
        n.blocks[3].nodes = (4,3)
        n.blocks[3].seq = 0
        for edges in (n.incoming, n.outgoing):
            for v, arcs in edges.items():
                edges[v] = [-k if abs(k) in (2,3) else k for k in arcs]
        (pair,) = self.options()
        self.assertEqual(pair[:3], (1,(1,-2),(2,-1)))
        estates.inside_pair(n, *pair, compiler.hazard)

    def test_no_legacy_motor_stream_reused_as_interior(self):
        n = self.fixture()
        road(n, 40, [9,1])
        n.blocks[-1].units = n.blocks[-1].population = 1.0
        self.assertTrue(self.options())
        self.assertFalse(self.options(used={1}))
        n.tags[1] = {"highway":"stop"}
        pair = next(r for r in self.options() if r[0] == 4)
        for leg in estates.inside_pair(n, *pair, compiler.hazard):
            self.assertTrue(any(x[:2] == y[:2] for x,y in zip(leg, leg[1:])))
