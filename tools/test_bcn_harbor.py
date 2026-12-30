"""Port Vell registration, topology and pack checks."""
from collections import Counter
import hashlib
import math
import os
from pathlib import Path
import re
import struct
from tempfile import TemporaryDirectory
import unittest

import bcn_harbor as h


class Mooring(unittest.TestCase):
    def setUp(self):
        self.test_pin = dict(id="example", x=725, z=1100, bearing=0,
                             mooring="finger", marina="vela", length=10, beam=3,
                             seen=dict(type="sail", length=8, beam=2.5))

    def test_axis_and_bow(self):
        p = self.test_pin
        self.assertEqual(h._slot(p), (7250, -10958, 0, 32767, 80, 25, 10, 7250, -11000))
        p.update(bowIn=True)
        self.assertEqual(h._slot(p)[0:4], (7250, -10958, 0, -32767))
        p.update(bearing=90, mooring="stern-to", gap=2, seen=None)
        self.assertEqual(h._slot(p), (7322, -11000, -32767, 0, 100, 30, 8, 7250, -11000))

    def test_side(self):
        p = self.test_pin
        p.update(mooring="alongside", side="starboard")
        self.assertEqual(h._slot(p)[:2], (7231, -11000))
        p.update(side="port")
        self.assertEqual(h._slot(p)[:2], (7269, -11000))
        p.update(mooring="floating")
        with self.assertRaises(ValueError):
            h._slot(p)

    def test_unknown_input_is_rejected(self):
        with TemporaryDirectory() as directory:
            path = Path(directory) / "survey"
            path.write_bytes(b"[]" + b" "*64)
            with self.assertRaises(ValueError):
                h._load(path, h.BERTH_SHA)
            digest = hashlib.sha256(path.read_bytes()).hexdigest()
            self.assertEqual(h._load(path, digest), [])
            link = path.with_name("link")
            link.symlink_to(path)
            with self.assertRaises(ValueError):
                h._load(link, digest)


@unittest.skipUnless(os.environ.get("BCN_DATA"), "set BCN_DATA for the pinned survey")
class Port(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.path = Path(os.environ["BCN_DATA"])
        cls.raw = h.harbor(cls.path)
        cls.slots = list(struct.iter_unpack("<hhhhHBBhh", cls.raw[16:9168]))

    def test_inventory(self):
        self.assertEqual(hashlib.sha256(self.raw).hexdigest(), h.PMB_SHA)
        self.assertEqual(struct.unpack_from("<4s4HI", self.raw), (b"PMB1", 572, 476, 88, 218, 11616))
        self.assertEqual(Counter(s[6] & 7 for s in self.slots),
                         {0: 96, 1: 234, 2: 223, 3: 10, 4: 6, 5: 3})
        self.assertEqual(Counter(s[6] >> 3 for s in self.slots if s[6] & 7),
                         {0: 34, 1: 62, 2: 196, 3: 165, 4: 12, 5: 6, 6: 1})
        self.assertTrue(all(abs(math.hypot(s[2], s[3])-32767) < 1 for s in self.slots))
        self.assertEqual(self.slots, sorted(self.slots, key=lambda s: -(s[0]+s[1])))

    def test_water_side_and_hulls(self):
        try:
            import shapely as shape
        except ImportError:
            self.skipTest("install shapely 2 for full hull-to-coast checks")
        if not hasattr(shape, "union_all"):
            self.skipTest("shapely 2 required")
        a = h.read_ldn(self.path / "streets.json")[1]
        faces = a["river.v"].reshape(-1, 2)[a["river.i"].reshape(-1, 3)]
        sea = shape.union_all(shape.polygons(faces * [1., -1.]))
        shape.prepare(sea)
        for e, n, x, y in struct.iter_unpack("<4h", self.raw[9872:]):
            span = math.hypot(x-e, y-n)
            self.assertGreater(span, 0)
            self.assertTrue(shape.contains_xy(sea, 0.05*(e+x)+(y-n)/span, 0.05*(n+y)-(x-e)/span))
        # The shared Marina del Rey renderer uses these seven stations
        # on the inset waterline. Test its actual shape after rounding.
        outline = [(.985*u, .84*v) for u, v in
                   [(-.5, .41), (-.18, .5), (.22, .44), (.5, 0),
                    (.22, -.44), (-.18, -.5), (-.5, -.41)]]
        hulls = []
        for e, n, a, b, length, beam, k, _, _ in self.slots:
            if k & 7:
                hull = shape.Polygon([((e+(a*u*length+b*v*beam)/32767)/10,
                                       (n+(b*u*length-a*v*beam)/32767)/10) for u, v in outline])
                self.assertTrue(sea.contains(hull))
                hulls.append(hull)
        self.assertEqual(len(shape.STRtree(hulls).query(hulls, predicate="intersects")[0]), 476)
        fingers = [shape.LineString([(e/10, n/10), (x/10, y/10)])
                   for e, n, x, y in struct.iter_unpack("<4h", self.raw[9168:9872])]
        self.assertEqual(sorted(set(shape.STRtree(fingers).query(hulls, predicate="intersects")[1])),
                         [6, 12, 18, 19, 25, 34, 65, 66, 74, 82])

        # Verify the actual numeric courses at half-metre intervals, both
        # approach ramps, all bends and both terminal dwell positions.
        import numpy as np
        root = Path(__file__).resolve().parents[1] / "src"

        def swept(name, length, beam):
            text = (root / f"bcnharbor{name}.blood").read_text()
            triples = re.search(r"const BH_[A-Z]+:\[i16;\d+\]=\[([^\]]+)\]", text).group(1)
            points = np.array([int(v) for v in triples.split(",")]).reshape(-1, 3) * 0.1
            self.assertTrue((np.diff(points[:, 2]) > 0).all())
            s = np.linspace(0, points[-1, 2], 1 + math.ceil(points[-1, 2]*2))

            def locate(offset):
                k = np.clip(np.searchsorted(points[:, 2], s + offset) - 1, 0, len(points)-2)
                a, b = points[k], points[k+1]
                u = ((s + offset - a[:, 2]) / (b[:, 2]-a[:, 2]))[:, None]
                return a[:, :2]*(1-u) + u*b[:, :2]

            a, b, c = locate(-10), locate(0), locate(10)
            centers = (a+2*b+c)*.25
            fore = (c-a) / np.linalg.norm(c-a, axis=1)[:, None]
            beam_axis = fore[:, ::-1]*[1, -1]
            corners = [centers + u*length*fore + v*beam*beam_axis
                       for u, v in [(-.5, -.5), (.5, -.5), (.5, .5), (-.5, .5)]]
            footprints = shape.polygons(np.stack(corners, axis=1))
            self.assertTrue(shape.contains(sea, footprints).all())
            obstacles = shape.STRtree(hulls + fingers)
            self.assertEqual(obstacles.query(footprints, predicate="intersects").size, 0)
            return footprints

        bus = swept("bus", 14.7, 6.5)
        tender = swept("tender", 7.2, 2.35)
        self.assertEqual(shape.STRtree(bus).query(tender, predicate="intersects").size, 0)


if __name__ == "__main__":
    unittest.main()
