"""Synthetic coverage, frontage and service-network checks."""
from contextlib import redirect_stdout
import io
from types import SimpleNamespace
import unittest
from unittest.mock import patch

import numpy as np
import shapely as sh

from tools.terrain import circuits as c, residential as r


class Connected(unittest.TestCase):
    def test_source_restrictions_and_exposed_service(self):
        tags = {"highway": "service"}
        self.assertTrue(c.service(tags))
        self.assertTrue(c.service(dict(tags, access="private", surface="asphalt")))
        for key, value in (("name", "Example"), ("service", "parking_aisle"),
                           ("service", "driveway"), ("service", "alley"), ("layer", "-1"),
                           ("access", "permit"), ("motorcar", "no"), ("access:conditional", "no"),
                           ("surface", "dirt"), ("bridge", "yes"), ("building", "carport"),
                           ("indoor", "yes"), ("tunnel", "yes"), ("amenity", "parking")):
            with self.subTest(key=key, value=value):
                self.assertFalse(c.service({**tags, key: value}))

    def test_anchor_needs_registered_surface_and_same_source_node(self):
        def way(kind, ids):
            return SimpleNamespace(tags={"highway": kind}, id=0, nodes=[
                SimpleNamespace(ref=i, location=SimpleNamespace(valid=lambda: True))
                for i in ids])

        source = [way("residential", [1, 3]), way("service", [2, 3, 4])]
        vertex = {1: (0, 300000), 2: (0, 300000), 3: (1, 300000), 4: (2, 300000)}
        registered = np.array([[0, 300000, 1, 300000, 67, 0x0801]])
        with patch.object(c.streets, "ways", return_value=source), \
                patch.object(c.base, "xy", lambda n: vertex[n.ref]):
            links, rows, anchors, _, _ = c.survey(None, registered)
            self.assertEqual(anchors, {1, 3})
            self.assertEqual(list(c.networks(links, anchors)), [])
            self.assertEqual(rows.shape, (2, 6))
            registered[:, 5] = 0x1901
            self.assertFalse(c.survey(None, registered)[2])

    def test_prune_spurs_and_disconnected_loops(self):
        # A chain between two streets and a loop with a single entrance.
        # A two-edge spur and an isolated triangle have no support.
        links = [(1, 2), (2, 3), (2, 4), (4, 5), (6, 7), (7, 8),
                 (8, 9), (9, 7), (10, 11), (11, 12), (12, 10)]
        self.assertEqual(list(c.networks(links, {1, 3, 6})), [[0, 1], [4, 5, 6, 7]])
        self.assertEqual(list(c.networks(links, set())), [])

    def test_measure_real_residential_length_without_double_counting(self):
        lines = sh.linestrings([[(0, 0), (100, 0)], [(5, 0), (10, 0)]])
        homes = np.array([sh.box(0, -1, 60, 1), sh.box(40, -1, 80, 1)])
        self.assertEqual(c.residential_length(lines, homes).tolist(), [80, 5])

    def test_require_four_new_side_frontages_and_eighty_percent_land(self):
        links, anchors = [(1, 2)], {1, 2}
        lines = sh.linestrings([[(0, 0), (100, 0)]])
        old = sh.linestrings([[(0, -80), (100, -80)]])
        points = sh.points([[12, 10], [27, 10], [50, 10], [72, 10]])
        homes = np.array([sh.box(0, -15, 80, 15)])

        def keep(sites, areas=homes, roads=old):
            return c.supported(links, anchors, lines, areas, sites, roads)[0]

        self.assertTrue(keep(points))
        self.assertFalse(keep(points, np.array([sh.box(0, -15, 79.99, 15)])))
        self.assertFalse(keep(points[:3]))
        self.assertFalse(keep(points, roads=lines))
        points[3] = sh.Point(101, 10)
        self.assertFalse(keep(points))
        # The same three centres near both sides of a bend count once.
        bend = sh.linestrings([[(0, 0), (50, 0)], [(50, 0), (0, 15)]])
        self.assertFalse(c.supported([(1, 2), (2, 3)], {1, 3}, bend, homes, points[:3], old).any())

    def test_conflict_breaks_chain_instead_of_adding_disconnected_pieces(self):
        rows = np.array([[5020*64, 0, 5060*64, 0, 50, 8],
                         [5060*64, 0, 5100*64, 0, 50, 8]])
        links = np.array([(1, 2), (2, 3)])
        lines = r.geometry(rows)
        sites = sh.line_interpolate_point(lines[:, None], [.25, .75], normalized=True).ravel()
        coords = sh.get_coordinates(sites)
        buildings = sh.buffer(sh.points(coords + [10, 0]), 1)
        area = np.array([sh.buffer(sh.union_all(lines), 20)])
        existing = sh.linestrings([[(0, 0), (5, 0)]])

        def check(shapes, blocked=()):
            inputs = links, rows, {1, 3}, area, np.array(blocked, dtype=object)
            with redirect_stdout(io.StringIO()):
                return c.select(inputs, shapes, existing, r.geometry, r.CLEARANCE)

        self.assertEqual(len(check(buildings)), 2)
        obstacle = sh.buffer(sites[0], 2)
        self.assertEqual(len(check(buildings, [obstacle])), 0)
        self.assertEqual(len(check(np.append(buildings, obstacle))), 0)


if __name__ == "__main__":
    unittest.main()
