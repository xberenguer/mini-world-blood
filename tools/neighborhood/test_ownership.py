"""Synthetic geometry and source-contract tests. No census, traffic data or PBF."""
from contextlib import redirect_stderr
from io import StringIO
import json
import sqlite3
from pathlib import Path
from tempfile import TemporaryDirectory
from unittest import TestCase, mock

from .census import CITY, VALLEY
from .owner_checks import missing_side, valid_spans, verify_bits
from .owner_geometry import overlap, regions, split_owner
from .owner_packs import Index, Pack
from .owner_replay import edge_proof
from .ownership import classify, destination, disposition, parser, write_table


def path(*points):
    return tuple((x, y, i * 100, 0, code) for i, (x, y, code) in enumerate(points))


class FakePack:
    def __init__(self, regional, *paths):
        self.regional = regional
        self.paths = paths
        self.count = len(paths)

    def path(self, rid):
        return self.paths[rid]

    def scheduled(self, rid):
        return True


def screen(index, a, b, proofs, **overrides):
    options = dict(access="open", dirs=3, bridge=False, lane_radius=4, reserved=False)
    options.update(overrides)
    return classify(index, options.pop("inactive", set()), set(), proofs, 0, a, b, **options)


class Geometry(TestCase):
    def test_reverse_fractions_and_touches(self):
        a, b = (-40, 0), (60, 0)
        h = overlap(a, b, (30, 0), (-70, 0), 1.6)
        self.assertEqual((h.sign, h.f, h.u), (-1, (0., .7), (.7, 0.)))
        self.assertIsNone(overlap(a, b, b, (80, 0), 1.6))
        self.assertIsNone(overlap(a, b, (0, -100), (0, 100), 1.6))

    def test_reverse_city_cut(self):
        a, b = (CITY[2]-32, 0), (CITY[2]+96, 0)
        for sign, p, q in ((1, a, b), (-1, b, a)):
            line = path((*p, 0), (*q, 0))
            self.assertEqual(split_owner(line, 0, 1, sign, a, b),
                             ([(.25, 1.)], [], {False}))
        x = VALLEY[2]
        self.assertEqual(list(regions((x, 0), (x+100, 0))), [])

    def test_disjoint_mask_intervals(self):
        x = CITY[2] + 1000
        line = path(*[(x+100*i, 0, 2 + (i == 1)) for i in range(5)])
        a, b = line[0][:2], line[-1][:2]
        self.assertEqual(split_owner(line, 0, 4, 1, a, b),
                         ([(0., .25), (.5, 1.)], [(.25, .5)], {True}))
        with self.assertRaises(ValueError):
            valid_spans("0..0.6,0.5..1")


class Evidence(TestCase):
    def setUp(self):
        x = CITY[2] + 300
        self.a, self.b = (x, 0), (x+120, 0)
        self.line = path((*self.a, 0), (*self.b, 0))
        self.index = Index(FakePack(True, self.line), FakePack(False))
        self.proofs = {(0, 1): (0, 0, 1, "")}

    def test_matching_axis_alone_never_books(self):
        self.assertEqual(screen(self.index, self.a, self.b, {})[:2], (0, 1))
        self.assertEqual(screen(self.index, self.a, self.b, self.proofs)[:2], (1, 0))
        self.assertEqual(screen(self.index, self.b, self.a, {(0, -1): (0, 0, 1, "")})[:2], (2, 0))

    def test_inactive_grade_access_and_reservations(self):
        for opts in (dict(inactive={0}), dict(bridge=True), dict(dirs=2), dict(access="private")):
            self.assertEqual(screen(self.index, self.a, self.b, self.proofs, **opts)[:2], (0, 1))
        self.assertEqual(screen(self.index, self.a, self.b, self.proofs, reserved=True)[:2], (1, 1))

    def test_close_city_lane_can_only_hold(self):
        index = Index(FakePack(True), FakePack(False, path((0, 30, 0), (240, 30, 0))))
        m, h, notes = screen(index, (0, 0), (240, 0), {})
        self.assertEqual((m, h), (0, 1))
        self.assertIn("review-VUC", notes)

    def test_short_overlap_does_not_claim(self):
        with mock.patch(__package__ + ".ownership.delta", return_value=complex(.7, 0)):
            self.assertEqual(screen(self.index, self.a, self.b, self.proofs)[:2], (0, 1))

    def test_edge_requires_all_knots_and_unique_path(self):
        tr = [(1, *self.a), (2, *self.b)]
        self.assertEqual(edge_proof(self.index, tr, 1, set()), {0: (0, 0, 1)})
        duplicate = Index(FakePack(True, self.line, self.line), FakePack(False))
        self.assertEqual(edge_proof(duplicate, tr, 1, set()), {})
        bend = path((*self.a, 0), (self.a[0]+60, 100, 0), (*self.b, 0))
        detour = Index(FakePack(True, bend), FakePack(False))
        self.assertEqual(edge_proof(detour, tr, 1, set()), {})

    def test_export_keeps_existing_side_only(self):
        db = sqlite3.connect(":memory:")
        self.addCleanup(db.close)
        db.execute("CREATE TABLE ways(id,highway,rank,tags,access,dirs,node_count)")
        db.execute("CREATE TABLE vertices(way_id,seq,node_id,x64,y64)")
        tags = {"highway": "residential", "lanes": "2", "turn:lanes:backward": "left"}
        db.execute("INSERT INTO ways VALUES (1,'residential',1,?,'open',3,2)",
                   (json.dumps(tags),))
        db.executemany("INSERT INTO vertices VALUES (1,?,?,?,?)",
                       [(0, 1, *self.a), (1, 2, *self.b)])
        with TemporaryDirectory() as folder:
            root = Path(folder)
            table = root / "synthetic.tsv"
            with mock.patch(__package__ + ".ownership.assignments",
                            return_value=({1: self.proofs}, set())):
                result = write_table(db, self.index, set(), set(), root, table)
            self.assertEqual(result[0][:4], ("turn-only", "backward", 1, 1))
            self.assertEqual(table.read_text().splitlines()[1], "1\t0\t1\t0\t+F0:0-1@0..1")

    def test_verify_wrong_direction_and_bad_coverage(self):
        notes = "+F0:0-1@0..1"
        p = self.index.vfo
        verify_bits(p, set(), 1, 0, notes, self.a, self.b, False)
        for m, n, a, b in ((1, notes, self.b, self.a), (2, notes, self.a, self.b),
                            (1, notes+"|"+notes, self.a, self.b),
                            (1, "+F0:0-1@0..0.2", self.a, self.b)):
            with self.assertRaises(ValueError):
                verify_bits(p, set(), m, 0, n, a, b, False)


class Contract(TestCase):
    def test_partial_is_not_permission_for_complement(self):
        self.assertEqual(disposition(3, 1, 0), "partial-review")
        self.assertEqual(disposition(3, 2, 1), "hold")
        self.assertEqual(disposition(2, 2, 0), "existing")
        self.assertEqual(disposition(0, 0, 0), "hold")
        with self.assertRaises(ValueError):
            disposition(1, 2, 0)
        tags = {"highway": "residential", "lanes": "3", "lanes:forward": "2",
                "lanes:backward": "1", "turn:lanes:forward": "left|right"}
        self.assertEqual(missing_side(tags, 3, 2), (1, "turn-only"))
        tags["turn:lanes:forward"] = "left|through"
        self.assertEqual(missing_side(tags, 3, 2), (1, "unresolved"))

    def test_inputs_mandatory_and_wrong_pack_rejected(self):
        with self.assertRaises(SystemExit), redirect_stderr(StringIO()):
            parser().parse_args([])
        with TemporaryDirectory() as folder:
            item = Path(folder)/"synthetic"
            item.write_bytes(b"invalid")
            with self.assertRaises(ValueError):
                Pack(item, True)
            with self.assertRaises(FileExistsError):
                destination(item)
