"""Small in-memory checks for Los Angeles grade ownership and the LGC1 index."""

from dataclasses import replace
from struct import unpack_from
from types import SimpleNamespace
import unittest

import numpy as np

from tools.terrain import la_grades as g


def route(way, nodes, **tags):
    return way, {"highway": "motorway", "ref": "I 5", "bridge": "yes", **tags}, nodes


def network(links):
    return SimpleNamespace(
        links=links,
        by_key={key: k for k, (_, _, key, _) in links.items()},
        pts=np.empty((0, 5), dtype="u4"),
    )


DECK = g.Span(23, 105, 1, 0, -20 + 0j, 20 + 0j, 7.35)


class GradeTest(unittest.TestCase):
    def test_source_requires_an_active_road_above_ground(self):
        n = [(1, -400, 0), (2, 400, 0)]
        ways = [route(2, n), route(3, n, layer="+2")]
        for change in (
            {"highway": "path"},
            {"bridge": "no"},
            {"tunnel": "yes"},
            {"bridge": "proposed"},
            {"layer": "0"},
            {"layer": "-1"},
            {"layer": "1;2"},
        ):
            ways.append(route(4, n, **change))
        self.assertEqual(
            [(w, p, z) for w, _, _, p, z in g.deck_ways(ways)],
            [(2, [-4 + 0j, 4 + 0j], 1), (3, [-4 + 0j, 4 + 0j], 2)],
        )

    def test_continuation_needs_node_direction_route_and_height(self):
        n = [(2, 0, 0), (3, 100, 0)]
        ways = [
            route(1, [(1, -200, 0), n[0]]),
            route(2, n),
            route(3, n, ref="I 105"),
            route(4, n, layer="2"),
            route(5, [(2, 0, 0), (4, -200, 0)]),
            route(6, [(7, 0, 0), n[1]]),
            route(7, n, ref="I 5 EXPR"),
            route(8, n, name="Harbor Transitway", ref=""),
        ]
        linked, held = g.bridge_links(ways)
        self.assertEqual(dict(linked), {1: {2}, 2: {1}})
        self.assertEqual(held, {7, 8})

    def test_only_the_surveyed_portion_owns_a_composite_road(self):
        self.assertTrue(g.surveyed(replace(DECK, key=433201, way=52120451)))
        self.assertFalse(g.surveyed(replace(DECK, key=433201)))
        self.assertTrue(g.surveyed(replace(DECK, key=433542)))
        self.assertFalse(g.surveyed(DECK))

    def test_no_self_masks_or_expressway_assumptions(self):
        m = network({0: (-30j, 30j, 42, 11), 1: (-1 + 0j, 1 + 0j, 23, 11)})
        d = g.approach(m, 0)
        self.assertTrue(g.invalid_pair(m, 0, d, DECK))
        self.assertTrue(g.invalid_pair(m, 0, d, replace(DECK, key=d.key)))
        self.assertTrue(
            g.invalid_pair(m, g.STREET_KEY, replace(d, owner=DECK.way), DECK)
        )
        self.assertTrue(g.invalid_pair(m, 2872, d, replace(DECK, key=425334)))
        self.assertTrue(g.invalid_pair(m, 1029, d, replace(DECK, key=305103)))
        self.assertFalse(g.invalid_pair(m, 0, d, replace(DECK, key=101)))

    def test_one_road_holds_cover_across_a_split_but_not_a_new_route(self):
        m = network(
            {
                0: (-50j, -2j, 1, 1),
                1: (-2j, 2j, 2, 1),
                2: (2j, 10j, 3, 1),
                3: (10j, 40j, 4, 2),
            }
        )
        links, rows, _ = g.overlap(m, [DECK], {}, set())
        self.assertEqual(dict(links), {0: {0}, 1: {0}, 2: {0}})
        self.assertEqual([(r[0], r[8], r[9]) for r in rows], [(1, 0, 0)])

    def test_equal_height_parallel_and_existing_decks_are_held(self):
        m = network({0: (-30j, 30j, 42, 1)})
        for other in (
            replace(DECK, key=42, way=13, a=-10j, b=10j),
            replace(DECK, key=433542),
            replace(DECK, a=-1 - 19j, b=1 + 19j),
        ):
            parts = [DECK, other] if other.key == 42 else [other]
            links, rows, _ = g.overlap(m, parts, {}, set())
            self.assertFalse(links)
            self.assertFalse(rows)

    def test_index_boundaries_and_reused_geometry(self):
        last = g.STREET_KEY + 2090315
        blob = g.encode(
            [replace(DECK, z=2), DECK], {last: {1}, 255: {1}, 256: {0, 1}}, g.crc32c
        )
        header = unpack_from("<4s15I", blob)
        self.assertEqual(header[:3], (b"LGC1", 1, len(blob)))
        self.assertEqual(header[6:9], (2, 3, 4))
        _, offset, keys, ids, shapes, size, base = header[9:]
        self.assertEqual((shapes % 4, size, base), (0, 20, g.STREET_KEY))
        self.assertEqual(unpack_from("<4H", blob, offset), (0, 1, 2, 2))
        self.assertEqual(unpack_from("<2H", blob, keys - 4), (2, 3))
        self.assertEqual(unpack_from("<BBH", blob, keys + 4), (0, 2, 1))
        self.assertEqual(unpack_from("<4H", blob, ids), (0, 1, 0, 0))
        self.assertEqual(
            unpack_from("<4I", blob, shapes), (699800, 600000, 700200, 600000)
        )
        self.assertEqual(g.crc32c(blob[:-4]), unpack_from("<I", blob, len(blob) - 4)[0])

    def test_invalid_references_fail_before_encoding(self):
        for bad in (
            {-1: {0}},
            {0: set()},
            {g.STREET_KEY + 2090316: {0}},
            {1: {-1}},
            {0: {1}},
            {0: set(range(33))},
        ):
            with self.subTest(bad=bad), self.assertRaises(ValueError):
                g.encode([DECK], bad, g.crc32c)


if __name__ == "__main__":
    unittest.main()
