"""Offline tests. Run with the pinned osmium interpreter."""
import json
from pathlib import Path
import sqlite3
from tempfile import TemporaryDirectory
import unittest

import osmium

from . import census
from .verify import fingerprint
from .census import clip, metrics, CITY, VALLEY, Q
from .rules import classify, node_passage, resident_evidence


class Geometry(unittest.TestCase):
    def test_point_contact_does_not_add_length(self):
        self.assertEqual(clip(-1, 1, 1, -1, (0, 0, 20, 10)), 0.)
        self.assertIsNone(clip(-1, 1, 0, -1, (0, 0, 20, 10)))
        self.assertEqual(clip(5, 5, 5, 5, (0, 0, 20, 10)), 1.)

    def test_no_vertex_inside_and_two_boundaries(self):
        path = [(1, VALLEY[0]-100, 0), (2, VALLEY[2]+100, 0)]
        mask, length, valley, city = metrics(path)
        self.assertEqual(mask, 3)
        self.assertGreater(length, valley)
        self.assertAlmostEqual(city/valley, (CITY[2]-CITY[0])/(VALLEY[2]-VALLEY[0]))
        self.assertEqual(metrics(path[::-1])[0], 3)
        self.assertEqual(metrics([(1, 0, 0), (2, 10*Q, 0)])[0], 1)
        self.assertEqual(metrics([(1, CITY[2]+2, 0), (2, CITY[2]+3, 0)])[0], 2)


class Rules(unittest.TestCase):
    def test_access_is_not_permission(self):
        for tags, expected in [
                ({}, ("open", 3)), ({"oneway": "-1"}, ("open", 2)),
                ({"vehicle:backward": "no"}, ("open", 1)),
                ({"access": "private"}, ("private", 3)),
                ({"access": "residents", "oneway": "yes"}, ("residents", 1)),
                ({"access": "destination"}, ("destination", 3)),
                ({"access": "private", "motor_vehicle": "no"}, ("blocked", 0)),
                ({"access": "private", "motor_vehicle": "yes"}, ("review", 0)),
                ({"access:conditional": "yes @ (Mo-Fr)"}, ("review", 0)),
                ({"motorcar": "no"}, ("blocked", 0)),
                ({"motor_vehicle": "customers"}, ("limited", 3))]:
            with self.subTest(tags=tags):
                self.assertEqual(classify({"highway": "residential", **tags})[:2], expected)

    def test_paths_tracks_and_closures(self):
        for h in ("track", "path", "footway", "steps", "construction", "proposed", "road", "busway"):
            self.assertEqual(classify(dict(highway=h, motor_vehicle="yes"))[1], 0)
        self.assertEqual(classify({"abandoned:highway": "residential"})[0], "closed")
        self.assertEqual(classify(dict(highway="service", service="emergency_access"))[1], 0)

    def test_node_rules(self):
        self.assertEqual(node_passage(dict(barrier="gate")), "gate")
        self.assertEqual(node_passage(dict(barrier="gate", motor_vehicle="no")), "blocked")
        self.assertEqual(node_passage(dict(barrier="bollard")), "barrier")
        self.assertEqual(node_passage(dict(access="private")), "restricted")
        self.assertEqual(node_passage(dict(highway="stop")), "")


class Survey(unittest.TestCase):
    XML = b"""<osm version="0.6">
      <node id="1" lon="-115.120" lat="36.1142"/>
      <node id="2" lon="-115.119" lat="36.1142">
        <tag k="highway" v="stop"/><tag k="direction" v="backward"/>
      </node>
      <node id="3" lon="-115.118" lat="36.1142">
        <tag k="barrier" v="gate"/><tag k="private" v="residents"/>
        <tag k="locked" v="yes"/>
      </node>
      <node id="4" lon="-115.117" lat="36.1142"/>
      <node id="5" lon="-115.116" lat="36.1142"/>
      <way id="10"><nd ref="1"/><nd ref="2"/><nd ref="3"/>
        <tag k="highway" v="residential"/><tag k="oneway" v="-1"/>
      </way>
      <way id="11"><nd ref="3"/><nd ref="4"/>
        <tag k="highway" v="service"/><tag k="access" v="private"/>
      </way>
      <way id="12"><nd ref="4"/><nd ref="5"/><tag k="highway" v="path"/></way>
      <relation id="25">
        <member type="way" ref="11" role="from"/>
        <member type="node" ref="3" role="via"/>
        <member type="way" ref="10" role="to"/>
        <tag k="type" v="restriction"/><tag k="restriction" v="no_right_turn"/>
      </relation></osm>"""

    def load(self, xml):
        db = sqlite3.connect(":memory:")
        self.addCleanup(db.close)
        fp = osmium.FileProcessor(osmium.io.FileBuffer(xml, "osm"),
                                  thread_pool=osmium.io.ThreadPool(1))
        indexes = census.schema(db)
        counts = census.ingest(db, fp)
        census.finish(db, indexes, counts)
        return db

    def test_source_order_gate_and_turn(self):
        db = self.load(self.XML)
        self.assertEqual(db.execute("SELECT id,mask,rank,access,dirs FROM ways ORDER BY id").fetchall(),
                         [(10, 1, 1, "open", 2), (11, 1, 1, "private", 3), (12, 1, 0, "path", 0)])
        self.assertEqual(db.execute("SELECT way_id,seq FROM way_nodes WHERE node_id=3 ORDER BY 1").fetchall(),
                         [(10, 2), (11, 0)])
        self.assertEqual(db.execute("SELECT * FROM passage").fetchall(), [(3, "gate")])
        tags = {n: json.loads(t) for n, t in db.execute("SELECT id,tags FROM tagged_nodes")}
        self.assertEqual(tags[2], {"highway": "stop", "direction": "backward"})
        self.assertTrue(resident_evidence(tags[3]))
        self.assertEqual(tags[3]["locked"], "yes")
        self.assertFalse(resident_evidence({"access": "private", "barrier:keypad": "yes"}))
        self.assertEqual(json.loads(db.execute("SELECT members FROM turns").fetchone()[0]),
                         [["from", "w", 11], ["via", "n", 3], ["to", "w", 10]])

    def test_noncontiguous_vertices_rejected(self):
        db = self.load(self.XML)
        db.execute("UPDATE way_nodes SET seq=5 WHERE way_id=10 AND seq=1")
        with self.assertRaises(ValueError):
            census.validate(db)

    def test_missing_reference_rejected(self):
        with self.assertRaisesRegex(ValueError, "unlocated way"):
            self.load(self.XML.replace(b'<nd ref="2"/>', b'<nd ref="99"/>'))

    def test_digest_ignores_engine_version_but_detects_source_changes(self):
        db = self.load(self.XML)
        expected = fingerprint(db)
        db.execute("UPDATE meta SET value='other' WHERE key='sqlite'")
        self.assertEqual(fingerprint(db), expected)
        db.execute("UPDATE nodes SET x64=x64+1 WHERE id=1")
        self.assertNotEqual(fingerprint(db), expected)

    def test_reject_unpinned_input_and_preserve_destination(self):
        with TemporaryDirectory() as folder:
            source = Path(folder)/"sample.osm"
            output = Path(folder)/"out.db"
            source.write_bytes(self.XML)
            with self.assertRaisesRegex(ValueError, "pinned"):
                census.build(source, output)
            self.assertFalse(output.exists())
            output.write_bytes(b"keep")
            with self.assertRaises(FileExistsError):
                census.build(source, output)
            self.assertEqual(output.read_bytes(), b"keep")


if __name__ == "__main__":
    unittest.main()
