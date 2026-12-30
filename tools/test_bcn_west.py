"""Barcelona ring, tile, height and protected-core checks. No network."""
from pathlib import Path
import struct
import sys
import unittest

import numpy as np
import shapely as sg

from bcn_pack import Tile
import bcn_west as pack
import bcn_west_geometry as geo
import bcn_west_source as source

DATA = None


class Units(unittest.TestCase):
    def test_origin_grid_and_sides(self):
        p = np.array([[2.170, 41.387], [2.171, 41.387], [2.170, 41.388]])
        np.testing.assert_array_equal(geo.projection(p), [[0, 0], [836, 0], [0, 1111]])
        self.assertTrue(geo.in_sheet(np.array([sg.box(*geo.LOW, *geo.HIGH)]))[0])
        for pos, extra in enumerate((-1, -1, 1, 1)):
            extent = [*geo.LOW, *geo.HIGH]
            extent[pos] += extra
            self.assertFalse(geo.in_sheet(np.array([sg.box(*extent)]))[0])

    def test_height_conversion(self):
        self.assertEqual(geo.height_dm(1, 1995), 45)
        self.assertEqual(geo.height_dm(3, 1920), 123)
        self.assertEqual(geo.height_dm(3, 1945), 119)
        self.assertEqual(geo.height_dm(3, 1995), 115)
        self.assertEqual(geo.height_dm(6, 2010), 204)
        self.assertEqual(geo.height_dm(6, 0), geo.height_dm(6, 1930))
        for levels in (0, 47, 100):
            with self.assertRaises(ValueError):
                geo.height_dm(levels, 1965)

    def test_owner_veto_courts_and_common_wall(self):
        site = sg.box(0, 0, 600, 600)
        hollow = site.difference(sg.box(200, 200, 400, 400))
        tree = sg.STRtree([hollow])
        q = np.array([site, sg.box(230, 230, 300, 300), sg.box(600, 0, 700, 100),
                      sg.box(599, 0, 750, 100), sg.box(-50, -50, 650, 650)])
        np.testing.assert_array_equal(geo.outside_core(q, tree), [False, True, True, False, False])

    def test_rounding_difference_at_wall(self):
        p = np.array([sg.Polygon([(0, 0), (101, 0), (100, 100), (0, 100)]),
                      sg.Polygon([(101, 0), (240, 0), (240, 100), (100, 100), (100, 50)])])
        self.assertEqual(len(geo.collisions(p)[0]), 1)
        geo.agree_walls(p)
        self.assertEqual(len(geo.collisions(p)[0]), 0)
        self.assertTrue(sg.touches(*p))

    def test_roof_priority_and_duplication(self):
        p = np.array([sg.box(0, 0, 200, 200), sg.box(40, 40, 150, 150), sg.box(40, 40, 150, 150)])
        info = np.array([[45, 1980, 0, 1], [98, 1981, 0, 1], [115, 1991, 0, 1]])
        roofs, data = geo.reconcile(p, info, sg.STRtree([]))
        self.assertEqual(sorted(data[:, 0].tolist()), [45, 115])
        self.assertEqual(len(geo.collisions(roofs)[0]), 0)
        self.assertEqual(sg.get_num_interior_rings(roofs).sum(), 1)

    def test_owner_and_hole_codec(self):
        p = np.array([sg.box(-2650, -111, -2310, 60).difference(sg.box(-2630, -100, -2350, 10))])
        out, _ = geo.encode_parts(p, np.array([[107, 1957, 0, 10]]))
        owner, bounds, nr, nv, body = next(pack.rows(out))
        self.assertEqual(owner, (-2560, -2560))
        self.assertEqual(bounds, (-2650, -111, -2310, 60))
        self.assertEqual((nr, nv), (2, 8))
        self.assertEqual(body[22:24], bytes([4, 4]))
        for offset, size, value in ((0, 4, 1), (16, 2, 0), (24, 4, 42), (28, 1, 0), (30, 1, 1)):
            damaged = bytearray(out)
            damaged[offset:offset+size] = value.to_bytes(size, 'little')
            with self.assertRaises(ValueError):
                list(pack.rows(damaged))
        with self.assertRaises(ValueError):
            list(pack.rows(out[:-1]))

    def test_unregistered_source_and_derived_bytes(self):
        with self.assertRaises(ValueError):
            source.checked(b'abc', (3, '0'*64))
        with self.assertRaises(ValueError):
            pack.checked(b'partial')


class FullSurvey(unittest.TestCase):
    def test_registered_pack(self):
        if DATA is None:
            self.skipTest("Supply a verified public/data directory for the full spatial check")
        tiles = {}

        def span(points):
            x, y = zip(*points)
            a, b, c, d = min(x), min(y), max(x), max(y)
            key = (a+c)//5120*2560, (b+d)//5120*2560
            if key not in tiles:
                tiles[key] = Tile(*key)
            tile = tiles[key]
            l, s, r, m = tile.bounds
            tile.bounds = min(a, l), min(b, s), max(c, r), max(d, m)
            return tile, a, b, c, d

        counts = pack.west_buildings(DATA, span)
        self.assertEqual(tuple(counts), (219093, 230206, 1933409))
        self.assertEqual(len(tiles), 1380)
        self.assertEqual(sum(len(t.homes) for t in tiles.values()), 12783888)
        box = np.empty((counts[0], 4), np.int32)
        n = np.empty(counts[0], np.int32)
        size = np.empty(counts[1], np.int32)
        vertices = np.empty((counts[2], 2), np.int32)
        k = r = v = known = high = 0
        owners = set()
        for (e, m), tile in tiles.items():
            raw = tile.homes
            pos = 0
            while pos < len(raw):
                a, b, c, d, h, _, year, _, key, rings, points = struct.unpack_from('<8HIBB', raw, pos)
                owners.add(key)
                high = max(h, high)
                known += int(year != 0)
                box[k] = (a+e-32768, b+m-32768, c+e-32768, d+m-32768)
                l, s, east, north = tile.bounds
                self.assertTrue(l <= box[k, 0] < box[k, 2] <= east)
                self.assertTrue(s <= box[k, 1] < box[k, 3] <= north)
                n[k] = rings
                pos += 22
                size[r:r+rings] = np.frombuffer(raw, 'u1', rings, offset=pos)
                pos += rings
                xy = np.frombuffer(raw, '<u2', points*2, offset=pos).reshape(-1, 2)
                vertices[v:v+points] = xy.astype(np.int32) + (e-32768, m-32768)
                k, r, v = k+1, r+rings, v+points
                pos += 4*points
            self.assertEqual(pos, len(raw))
        self.assertEqual([k, r, v], counts)
        self.assertEqual(owners, set(range(pack.FIRST, pack.FIRST+k)))
        self.assertEqual((known, high), (218677, 882))
        rings = sg.linearrings(vertices, indices=np.repeat(np.arange(r), size))
        polygons = sg.polygons(rings, indices=np.repeat(np.arange(k), n))
        self.assertTrue(np.all(geo.in_sheet(polygons)))
        np.testing.assert_array_equal(box, sg.bounds(polygons))
        protected = geo.core(DATA)
        self.assertTrue(np.all(geo.outside_core(polygons, protected)))
        self.assertEqual(len(geo.collisions(polygons)[0]), 0)
        tree = sg.STRtree(polygons)
        for e, m, old, new in [(-4240, -735, 47, 0), (-4700, -1350, 109, 1120),
                               (-5180, -1550, 0, 1896), (-6030, -270, 1, 711),
                               (-7000, -430, 0, 724), (4700, 5400, 0, 320)]:
            site = sg.box((e-225)*10, (m-175)*10, (e+225)*10, (m+175)*10)
            self.assertEqual(len(protected.query(site, predicate='intersects')), old)
            self.assertEqual(len(tree.query(site, predicate='intersects')), new)


if __name__ == '__main__':
    if len(sys.argv) > 1 and not sys.argv[1].startswith('-'):
        DATA = Path(sys.argv.pop(1))
    unittest.main()
