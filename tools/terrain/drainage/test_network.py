"""Run python -B -m tools.terrain.drainage.test_network WATER_DIRECTORY."""

import math
import sqlite3
import sys
import unittest
from pathlib import Path

from . import network as net

ROOT = None


class Topology(unittest.TestCase):
    def setUp(self):
        self.db = sqlite3.connect(":memory:")
        self.db.executescript(net.SCHEMA)
        self.addCleanup(self.db.close)

    def line(self, pid, points, source="P", kind="underground"):
        from shapely import LineString

        g = LineString(points)
        k = f"{source}:{pid}"
        self.db.execute(
            "INSERT INTO parts VALUES (?,?,?,?,?,?,?)",
            (pid, k, 0, len(points), g.length, "graph", g.wkt),
        )
        return net.Trace(pid, k, source, 1, kind, g, "graph")

    def test_status_is_explicit(self):
        self.assertTrue(net.complete("Pipes", {"STATUS_BLT": 1}))
        for k in (0, 2, 99, None):
            self.assertFalse(net.complete("Pipes", {"STATUS_BLT": k}))
        self.assertTrue(net.complete("Channels", {"STATUS": "COM", "STATUS_MPU": "E"}))
        for st, m in (("COM", "P"), ("PRO", "P"), ("CON", "E"), ("TN1", "P")):
            self.assertFalse(net.complete("Basins", {"STATUS": st, "STATUS_MPU": m}))

    def test_surface_exceptions(self):
        for code in (1, 2, 3, 4):
            self.assertEqual(net.classify("P", code)[1], "underground")
        for code in (6, 7, 8):
            self.assertEqual(net.classify("P", code)[1], "open")
        for code in (0, 99):
            self.assertFalse(net.classify("P", code)[2])
        self.assertFalse(net.classify("C", 45, "WEIR AND BANK PROTECTION")[2])
        self.assertFalse(net.classify("C", 9, "FLOODWAY")[2])
        self.assertEqual(net.classify("C", 3, "GRATE INLET")[1], "structure")
        self.assertEqual(
            net.classify("C", 19, "RCBC @ HAFEN LN BRIDGE")[1], "underground"
        )
        self.assertEqual(net.classify("C", 43, "2 SPAN BRIDGE")[1], "structure")

    def test_T_original_vertex_only(self):
        a = self.line(1, [(0, 0), (5, 0), (10, 0)])
        b = self.line(2, [(5, 1), (5, 0)])
        c = self.line(3, [(2, 2), (2, 0)])
        index, degree = net.graph(self.db, [a, b, c])
        self.assertEqual(degree[index["P", 500, 0]], 3)
        self.assertEqual(degree[index["P", 200, 0]], 1)
        self.assertEqual(
            list(
                self.db.execute(
                    "SELECT first_vertex,last_vertex FROM edges WHERE pid=1"
                )
            ),
            [(0, 1), (1, 2)],
        )
        self.assertEqual(net.count(self.db, "components"), 2)
        net.contacts(self.db, [a, b, c], index, degree, set())
        self.assertEqual(
            self.db.execute(
                "SELECT geometry FROM contacts WHERE pid=3 AND distance_m=0"
            ).fetchone(),
            ("on_trace",),
        )

    def test_crossing_is_not_a_connection(self):
        a = self.line(1, [(0, 0), (2, 0), (4, 0)])
        b = self.line(2, [(2, -1), (2, 0), (2, 1)])
        net.overlaps(self.db, [a, b])
        index, _ = net.graph(self.db, [a, b])
        self.assertNotIn(("P", 200, 0), index)
        self.assertEqual(net.count(self.db, "components"), 2)
        self.assertEqual(net.count(self.db, "crossings"), 1)

    def test_no_gap_snap_or_inventory_merge(self):
        a = self.line(1, [(0, 0), (1, 0)])
        b = self.line(2, [(1.01, 0), (2, 0)])
        other = self.line(3, [(1, 0), (1, 4)], "C", "open")
        index, degree = net.graph(self.db, [a, b, other])
        net.contacts(self.db, [a, b, other], index, degree, set())
        self.assertNotEqual(index["C", 100, 0], index["P", 100, 0])
        self.assertEqual(net.count(self.db, "components"), 3)
        self.assertTrue(net.count(self.db, "contacts WHERE state='rounding_review'"))

    def test_overlap_and_common_run(self):
        a = self.line(1, [(0, 0), (5, 0)])
        b = self.line(2, [(5, 0), (0, 0)])
        c = self.line(3, [(0, 0), (2, 0), (2, 4)], "C")
        matches = net.overlaps(self.db, [a, b, c])
        self.assertEqual(b.status, "duplicate")
        self.assertIn((1, 3), matches)
        self.assertEqual(net.common_run(a.geom, c.geom, (0, 0)), 2)
        self.assertEqual(net.common_run(a.geom, c.geom, (5, 0)), 0)

    def test_basin_hole_and_control(self):
        from shapely import Point

        polygon = net.polygon(
            [
                [(0, 0), (12, 0), (12, 12), (0, 12), (0, 0)],
                [(2, 2), (2, 8), (8, 8), (8, 2), (2, 2)],
            ]
        )
        self.assertFalse(polygon.covers(Point(4, 5)))
        pipe = self.line(1, [(4, 5), (18, 5)])
        out = self.line(2, [(10, 6), (20, 6)], "C")
        out.system, out.watershed, out.code, out.desc = "S", "W", 29, "RCP OUTLET"
        lines = [pipe, out]
        idx, degree = net.graph(self.db, lines)
        net.basin_contacts(self.db, lines, {1: (polygon, "S", "W")}, idx, degree, set())
        self.assertEqual(
            net.count(self.db, "basin_links WHERE state='named_control' AND pid=2"), 1
        )
        self.assertEqual(
            net.count(self.db, "basin_links WHERE state='terminal_contact' AND pid=1"),
            0,
        )
        self.assertEqual(
            net.count(self.db, "basin_links WHERE state='crossing_review' AND pid=1"), 1
        )


class CountySnapshot(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        if ROOT is None:
            raise unittest.SkipTest("pass county input directory for snapshot tests")
        cls.db = net.reader(ROOT / "network.sqlite")

    @classmethod
    def tearDownClass(cls):
        cls.db.close()

    def test_source_and_replay(self):
        for layer in net.PINS:
            net.validate(ROOT, layer)
        counts = net.verify(self.db)
        self.assertEqual(counts["facilities"], 35630)
        self.assertEqual(counts["portals"], 8)
        self.assertEqual(counts["portal_common_run"], 5)
        self.assertEqual(counts["drain_open_unambiguous"], 0)
        self.assertEqual(
            self.db.execute(
                "SELECT facility_key FROM gaps WHERE reason='missing_geometry'"
            ).fetchall(),
            [("P:28767",)],
        )

    def test_lower_and_north(self):
        controls = set(
            self.db.execute("""SELECT DISTINCT basin,control,role FROM named_controls
                                        WHERE bid IN (71,126)""")
        )
        self.assertEqual(
            controls,
            {
                ("B:71", "C:1291", "outlet"),
                ("B:71", "C:1292", "spillway"),
                ("B:126", "C:1912", "outlet"),
            },
        )
        self.assertEqual(
            net.count(
                self.db,
                "basin_links WHERE bid=126 AND pid=19130000 AND state='offset_review'",
            ),
            1,
        )
        self.assertEqual(
            net.count(
                self.db, "drain_to_basin WHERE bid=71 AND state='terminal_contact'"
            ),
            4,
        )

    def test_decatur_duplicate(self):
        row = self.db.execute(
            """SELECT regional_pid,open_pid,basis,shared_m FROM portals
                                 WHERE drain_pid=?""",
            (net.part_id("P", 3660, 0),),
        ).fetchone()
        self.assertEqual(row[:3], (45860000, 45840000, "same_trace"))
        self.assertTrue(math.isclose(row[-1], 38.513, abs_tol=0.002))

    def test_all_basin_and_path_geometry(self):
        import shapely as sh

        for wkt, area, rings in self.db.execute(
            "SELECT wkt,area_m2,ring_count FROM basins"
        ):
            shape = sh.from_wkt(wkt)
            self.assertTrue(shape.is_valid)
            self.assertAlmostEqual(shape.area, area, places=5)
            self.assertEqual(
                sum(1 + len(p.interiors) for p in sh.get_parts(shape)), rings
            )
        self.assertFalse(
            self.db.execute("""SELECT 1 FROM parts p LEFT JOIN part_spatial s USING(pid)
                                          WHERE s.pid IS NULL""").fetchone()
        )


if __name__ == "__main__":
    net.limits()
    if len(sys.argv) > 1 and not sys.argv[1].startswith("-"):
        ROOT = Path(sys.argv.pop(1))
    unittest.main()
