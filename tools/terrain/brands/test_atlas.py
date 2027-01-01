"""Offline structural tests. Use python -B -m tools.terrain.brands.test_atlas FILE."""

import json
import sqlite3
import sys
import unittest
from pathlib import Path

from . import atlas

FILE = None


class ModelTests(unittest.TestCase):
    def test_keys_do_not_merge_objects(self):
        key = atlas.key
        self.assertEqual(key("vegas", "site", "n42"), "vegas/site/n42")
        self.assertIsNone(key("vegas", "building", ""))
        self.assertEqual(
            len(
                {
                    key(c, t, k)
                    for c in ("la", "vegas")
                    for t in ("building", "site")
                    for k in ("n1", "w1", "r1")
                }
            ),
            12,
        )

    def test_footprint_with_hole(self):
        import shapely as sh

        db = atlas.writer(":memory:")
        db.executescript(atlas.SCHEMA)
        shape = sh.Polygon(
            [
                (660000, 3990000),
                (660010, 3990000),
                (660010, 3990010),
                (660000, 3990010),
            ],
            [
                [
                    (660001, 3990001),
                    (660001, 3990003),
                    (660003, 3990003),
                    (660003, 3990001),
                ]
            ],
        )
        atlas.Atlas(db).building(
            "vegas",
            "r1",
            2,
            "",
            {"building": "yes"},
            shape,
            "candidate",
            "",
            "",
            "test",
        )
        r = db.execute("SELECT wkt,world_wkt FROM features").fetchone()
        for g in r:
            self.assertEqual(len(sh.from_wkt(g).interiors), 1)
        self.assertFalse(sh.from_wkt(r[0]).contains(sh.Point(660002, 3990002)))
        db.close()


class SnapshotTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        if FILE is None:
            raise unittest.SkipTest("pass private atlas path to run snapshot tests")
        cls.db = atlas.reader(FILE)

    @classmethod
    def tearDownClass(cls):
        cls.db.close()

    def test_integrity(self):
        self.assertEqual(self.db.execute("PRAGMA user_version").fetchone(), (1,))
        self.assertEqual(
            atlas.verify(self.db),
            json.loads(
                self.db.execute(
                    "SELECT value FROM metadata WHERE name='counts'"
                ).fetchone()[0]
            ),
        )
        with self.assertRaises(sqlite3.OperationalError):
            self.db.execute("DELETE FROM metadata WHERE 0")

    def test_six_chains(self):
        expected = {
            "best_buy": 6,
            "home_depot": 12,
            "target": 15,
            "walmart": 28,
            "mcdonalds": 91,
            "starbucks": 132,
        }
        for brand, count in expected.items():
            found = self.db.execute(
                """SELECT count(*) FROM sites JOIN features USING(key)
                WHERE city='vegas' AND role='business' AND lifecycle='' AND brand_key=?""",
                (brand,),
            )
            self.assertEqual(found.fetchone()[0], count)
        for uid in ("n6513351985", "n4668688398", "n13062628138"):
            self.assertEqual(
                self.db.execute(
                    "SELECT building_key FROM sites WHERE key=?", ("vegas/site/" + uid,)
                ).fetchone(),
                (None,),
            )
        self.assertFalse(
            self.db.execute("""SELECT 1 FROM linked_stores
            WHERE status!='linked' OR building_key IS NULL OR reasons LIKE '%possible_duplicate%'""").fetchone()
        )

    def test_boundaries(self):
        self.assertEqual(
            self.db.execute(
                "SELECT count(DISTINCT door_key) FROM entrances"
            ).fetchone()[0],
            673,
        )
        self.assertFalse(
            self.db.execute("""SELECT 1 FROM entrances WHERE eligibility!='hold'
          AND (access NOT IN ('yes','customers') OR kind IN ('service','exit','garage','emergency'))""").fetchone()
        )
        self.assertFalse(
            self.db.execute("""SELECT 1 FROM door_edges WHERE eligibility!='hold'
            AND side!='exterior'""").fetchone()
        )
        self.assertFalse(
            self.db.execute(
                "SELECT 1 FROM features WHERE key='vegas/door/n13205142102'"
            ).fetchone()
        )

    def test_fuel_scope_and_routes(self):
        self.assertEqual(
            self.db.execute("""SELECT count(*) FROM station_approaches
            WHERE station_key='vegas/station/w1117031382'""").fetchone()[0],
            7,
        )
        self.assertEqual(
            self.db.execute("""SELECT count(*) FROM routes WHERE
            station_key='vegas/station/w817915718' AND eligibility='review' AND equipment_key IS NOT NULL""").fetchone()[
                0
            ],
            10,
        )
        self.assertEqual(
            self.db.execute("""SELECT power_kw,output_raw FROM products WHERE
            object_key='vegas/station/w1540977214' AND product='nacs'""").fetchone(),
            (None, "250"),
        )
        for stop, vs, entry, end in self.db.execute(
            "SELECT stop_index,vertices_json,entry_node,exit_node FROM station_approaches"
        ):
            pts = json.loads(vs)
            self.assertTrue(1 < stop < len(pts) - 2)
            self.assertEqual(
                (entry, end), ("n" + str(pts[1][2]), "n" + str(pts[-2][2]))
            )

    def test_spatial_registration(self):
        self.assertFalse(
            self.db.execute("""SELECT 1 FROM spatial JOIN features USING(fid)
             WHERE layer IN ('station','site','door','building') AND
              (utm_e<min_e OR utm_e>max_e OR utm_n<min_n OR utm_n>max_n) LIMIT 1""").fetchone()
        )
        self.assertGreater(
            self.db.execute("""SELECT count(*) FROM features
             WHERE city='la' AND layer='building'""").fetchone()[0],
            0,
        )
        self.assertFalse(
            self.db.execute("""SELECT 1 FROM features WHERE city='la'
             AND (layer='door' OR world_x IS NOT NULL OR world_y IS NOT NULL)""").fetchone()
        )


if __name__ == "__main__":
    atlas.entrances.limits()
    if len(sys.argv) > 1 and not sys.argv[1].startswith("-"):
        FILE = Path(sys.argv.pop(1))
    unittest.main()
