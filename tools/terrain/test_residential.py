"""Synthetic OSM and numeric fixtures. No downloaded surveys required."""
from contextlib import redirect_stdout
import hashlib
import io
from pathlib import Path
import struct
from tempfile import TemporaryDirectory
from types import SimpleNamespace
import unittest
from unittest.mock import patch

import numpy as np
import shapely as sh

from tools.terrain import audit_lots, lots, residential as edition
from tools.terrain.export import HOMES, STREETS, SURVEY

streets, base = edition.streets, edition.base


def way(**tags):
    return SimpleNamespace(id=42, tags={"highway": "residential", **tags})


def edge(x, y, u, v, width=67, flags=8):
    return [x * base.Q, y * base.Q, u * base.Q, v * base.Q, width, flags]


def packed(rows, buildings=()):
    with redirect_stdout(io.StringIO()):
        bins = edition.additions(np.asarray(rows), np.asarray(buildings, dtype=object))
        return base.pack(bins)


class Selection(unittest.TestCase):
    def test_old_selection_is_independent(self):
        for value in ("permissive", "destination", "yes", None):
            road = way(access=value)
            self.assertTrue(streets.selected(road))
            self.assertFalse(streets.selected(road, subdivisions=True))
        for mode in ("access", "motorcar", "vehicle", "motor_vehicle"):
            for kind in ("residential", "unclassified", "living_street"):
                road = way(highway=kind, **{mode: "private"})
                self.assertFalse(streets.selected(road))
                self.assertTrue(streets.selected(road, subdivisions=True))

    def test_no_service_parking_restrictions_or_covered_segments(self):
        for tags in ({"highway": "service", "name": "Example"}, {"area": "yes"},
                     {"tunnel": "building_passage"}, {"covered": "yes"}, {"indoor": "yes"},
                     {"location": "underground"}, {"surface": "gravel"}, {"access": "no"},
                     {"service": "driveway"}, {"service": "parking_aisle"}, {"service": "alley"},
                     {"motor_vehicle": "permit"}, {"motorcar": "no"}, {"vehicle": "military"}):
            with self.subTest(tags=tags):
                road = way(**{"access": "private", **tags})
                self.assertFalse(streets.selected(road, subdivisions=True))

    def test_mapped_width_and_grade(self):
        self.assertEqual(streets.stroke(way(width="4.5 m", bridge="yes").tags),
                         (45, "tagged width", 25))
        self.assertEqual(streets.stroke(way(lanes="1", layer="-1").tags),
                         (36, "tagged lanes", 7))
        self.assertEqual(streets.stroke(way(highway="living_street").tags),
                         (50, "class width", 8))

    def test_missing_nodes_break_the_chain(self):
        def node(x):
            return SimpleNamespace(point=x, location=SimpleNamespace(valid=lambda: x is not None))

        road = SimpleNamespace(nodes=[node(a) for a in (1, 2, None, 3, 4)])
        with patch.object(base, "xy", lambda p: (p.point, 400000)):
            self.assertEqual(list(streets.edges(road)), [
                ((1, 400000), (2, 400000)), ((3, 400000), (4, 400000))])


class Survey(unittest.TestCase):
    def test_multiple_cuts_keep_clear_ends_and_do_not_move_the_road(self):
        for a, b in ((-7110, -6890), (-6890, -7110)):
            row = edge(a, 204, b, 211, width=480)
            line, = edition.geometry(np.array([row]))
            obstacles = sh.buffer(sh.line_interpolate_point(line, [.3, .7], normalized=True), 10)
            parts = list(edition.clear_parts(row, line, obstacles))
            self.assertEqual(len(parts), 3)
            self.assertEqual(parts[0][0], tuple(row[:2]))
            self.assertEqual(parts[-1][1], tuple(row[2:4]))
            rows = edition.pieces(packed([row], obstacles))
            lines = edition.geometry(rows)
            self.assertTrue(np.all(sh.distance(lines[:, None], obstacles) > 24.25))
            self.assertTrue(np.all(sh.distance(sh.points(sh.get_coordinates(lines)), line) < .075))
            self.assertLess(sh.length(lines).sum(), sh.length(line))

    def test_fully_covered_or_crossing_the_registered_city(self):
        row = edge(5100, 10, 5104, 10)
        line, = edition.geometry(np.array([row]))
        self.assertEqual(list(edition.clear_parts(row, line, [sh.buffer(line, 2)])), [])
        crossing = edge(streets.LEFT - 10, 0, streets.LEFT + 10, 0)
        self.assertAlmostEqual(edition.kilometres(np.array([crossing])),
                               sh.length(edition.geometry(np.array([crossing]))[0]) / 2000)
        self.assertEqual(edition.kilometres(np.array([edge(10, 20, 20, 20)])), 0)

    def test_shared_sections_and_stable_original(self):
        row = edge(5118, 10, 5122, 10)
        payload = packed([row])
        self.assertEqual(struct.unpack_from("<I", payload, 28)[0], 2)
        self.assertEqual(edition.pieces(payload)[0, :5].tolist(), row[:5])
        original = b"VST1road" + payload[-4:] + struct.pack("<I", len(payload)) + payload
        with self.assertRaisesRegex(ValueError, "original VST1"):
            edition.combine(original, [])
        with patch.object(streets, "OUTPUT_SHA", hashlib.sha256(original).hexdigest()):
            with redirect_stdout(io.StringIO()):
                extra = edition.additions(np.array([edge(5118, 12, 5122, 12, flags=7)]), [])
                data = edition.combine(original, extra)
        self.assertEqual(data[:8], original[:8])
        self.assertEqual(data[8:12], data[-4:])
        self.assertEqual(struct.unpack_from("<I", data, 12)[0], len(data)-16)
        self.assertEqual(base.crc32c(data[16:-4]), struct.unpack_from("<I", data, len(data)-4)[0])
        rows = edition.pieces(data, 16)
        self.assertEqual(len(rows), 2)
        self.assertIn(edition.pieces(payload).tolist()[0], rows.tolist())

    def test_nearest_pavement_can_belong_to_a_wider_road(self):
        rows = np.array([edge(6000, 100, 6060, 100, width=25),
                         edge(6000, 102, 6060, 102, width=480)])
        lines = edition.geometry(rows)
        start, end = sh.get_coordinates(lines[0])
        normal = np.array([1, -1]) * (end-start)[::-1] / sh.length(lines[0])
        if np.dot(normal, sh.get_coordinates(lines[1])[0]-start) > 0:
            normal = -normal
        points = sh.points((start+end)/2 + np.array([[20], [103], [200]]) * normal)
        self.assertEqual(edition.distant(points, rows), (2, 1))
        self.assertEqual(edition.distant(points, rows[:1]), (2, 2))

    def test_only_verified_editions_are_combined(self):
        with TemporaryDirectory() as tmp:
            folder = Path(tmp)
            for homes in (SURVEY[-1], HOMES):
                for local in (SURVEY[2], audit_lots.SUBDIVISIONS, STREETS):
                    for name, size, _ in (homes, local):
                        with (folder/name).open("wb") as f:
                            f.truncate(size)
                    entries = list(audit_lots.editions(folder))
                    self.assertEqual(entries[-1], homes)
                    self.assertEqual(entries[2], local)
                    with self.assertRaisesRegex(ValueError, "Unexpected edition"):
                        lots.checked(folder/local[0], *entries[2][1:])
            with self.assertRaises(FileExistsError):
                edition.build(None, None, None, None, folder/STREETS[0])


if __name__ == "__main__":
    unittest.main()
