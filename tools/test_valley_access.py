"""Check the distinction between visible private streets and public travel."""
from collections import Counter
from pathlib import Path
from types import SimpleNamespace
from unittest import TestCase, main
import hashlib
import struct
import sys

import outer_survey as survey
import valley_roads as base
import valley_streets as local


class AccessTests(TestCase):
    def test_dragon_peak(self):
        # Visibility is independent of membership in the movement network.
        way = SimpleNamespace(id=203699856, tags={"name": "Dragon Peak Drive", "highway": "residential",
                                                 "access": "private"})
        self.assertFalse(local.selected(way))
        self.assertTrue(local.residential_surface(way.tags))
        self.assertEqual(survey.selected(way), 0)
        self.assertTrue(local.residential_surface(dict(way.tags, surface="asphalt")))
        self.assertFalse(local.residential_surface(dict(way.tags, access="yes")))
        way.tags["access"] = "yes"
        self.assertTrue(local.selected(way))
        self.assertEqual(survey.selected(way), 1)

    def test_explicit_control_and_exclusions(self):
        for h in sorted(local.ACCESS_CLASSES):
            for key in ("access", "vehicle", "motor_vehicle", "motorcar"):
                tag = {"highway": h, key: "private"}
                if key == "motorcar" and h in base.HIGHWAYS:
                    self.assertFalse(local.residential_surface(tag))
                else:
                    self.assertTrue(local.residential_surface(tag))
                self.assertEqual(survey.selected(SimpleNamespace(tags=tag, id=10)), 0)
        tags = {"highway": "residential", "access": "private"}
        for k, v in (
            ("vehicle", "no"), ("surface", "ground"), ("surface", "unpaved"), ("military", "yes"),
            ("construction", "minor"), ("disused", "yes"), ("indoor", "yes"),
            ("smoothness", "impassable"), ("location", "underground"), ("covered", "yes"),
            ("service", "parking_aisle"), ("service", "driveway"), ("area", "yes"), ("tunnel", "yes"),
            ("highway", "proposed"), ("highway", "footway"), ("highway", "cycleway"),
            ("highway", "service"), ("highway", "track"),
        ):
            with self.subTest(k=k, v=v):
                self.assertFalse(local.residential_surface({**tags, k: v}))

    def test_projection_and_missing_point(self):
        bins = [[] for _ in range(base.COLS * base.ROWS)]
        tags = {"highway": "residential", "access": "private"}
        # The existing city is painted by its own registered street layer.
        hits, _ = local.add_street(bins, tags, [(15000, 8000), (15500, 8000)])
        self.assertEqual(hits, 0)
        # Two surveyed edges separated by an unknown. Never bridge the gap.
        points = [(458176, 54861), (458322, 54867), None, (459322, 54867), (459128, 54867)]
        hits, basis = local.add_street(bins, tags, points)
        self.assertGreaterEqual(hits, 2)
        self.assertEqual(basis, "class width")
        for section in bins:
            for row in section:
                x, y, u, v, dm, kind, flags = base.ROW.unpack(row)
                self.assertIn(abs(u-x), (146, 194))
                self.assertEqual((dm, kind, flags), (67, 1, 8))

    def test_duplicate_core_road_excluded(self):
        t = {"highway": "residential", "name": "Sloan Road", "motorcar": "private"}
        self.assertFalse(local.residential_surface(t))


def verify_subset(old, new):
    """Compare actual raw files, keeping repeated pieces as separate records."""
    for file, digest in ((old, local.OUTPUT_SHA), (new, local.ACCESS_SHA)):
        if hashlib.sha256(file).hexdigest() != digest:
            raise ValueError("Not the expected public / extended street survey")
    count = base.ROWS * base.COLS
    start = 48 + (count + 1) * 4
    def section(file, n):
        lo, hi = struct.unpack_from("<II", file, 48 + n * 4)
        return Counter(file[p:p+12] for p in range(start + lo * 12, start + hi * 12, 12))

    affected = added = retained = 0
    for i in range(count):
        previous, current = section(old, i), section(new, i)
        if previous - current:
            raise ValueError(f"Dropped public road stroke in section {i}")
        if current != previous:
            affected += 1
        added += (current - previous).total()
        retained += previous.total()
    print(f"Retained {retained} records. Added {added} records in {affected} sections.")


if __name__ == "__main__":
    if len(sys.argv) == 4 and sys.argv[1] == "--subset":
        verify_subset(*(Path(name).read_bytes() for name in sys.argv[2:]))
    else:
        main()
