"""Metropolitan input and tile checks. Supply public/data for the full spatial audit."""
from collections import defaultdict
import io
from pathlib import Path
import struct
import sys
import unittest

import numpy as np
import shapely as sg

from bcn_pack import Tile
import bcn_metro as metro
import bcn_metro_geometry as area
import bcn_west_geometry as geo

DATA = None


def tile_loader():
    tiles = {}

    def span(points):
        (a, b), (c, d) = points
        key = (a+c)//5120*2560, (b+d)//5120*2560
        if key not in tiles:
            tiles[key] = Tile(*key)
        tile = tiles[key]
        l, s, r, m = tile.bounds
        tile.bounds = min(a, l), min(b, s), max(c, r), max(d, m)
        return tile, a, b, c, d

    return span, tiles


class Geometry(unittest.TestCase):
    def test_owner_crossings(self):
        boxes = np.array([
            [*geo.LOW, *geo.HIGH],
            [-102401, 0, -102391, 10],
            [0, -81921, 10, -81911],
            [53759, 0, 53761, 10],
            [0, 94719, 10, 94721],
            [-204820, 0, -204780, 20],
            [327670, 0, 327690, 20],
            [0, 307190, 10, 307210],
        ])
        np.testing.assert_array_equal(area.ownership(boxes[:, :2], boxes[:, 2:]),
                                      [False, True, True, True, True, True, False, False])

    def test_preserves_whole_ring_at_inner_border(self):
        p = sg.box(-102489, 30, -102296, 225).difference(sg.box(-102410, 120, -102360, 148))
        info = np.array([[45, 1998, 0, 8100]])
        q, attrs = area.reconcile(np.array([p]), info, sg.STRtree([]), np.array([], dtype=object))
        raw, _ = geo.encode_parts(q, attrs)
        area.reindex(raw, metro.FIRST)
        owner, box, nr, nv, body = next(metro.decode(raw, metro.FIRST))
        self.assertEqual(box, p.bounds)
        self.assertEqual((nr, nv), (2, 8))
        self.assertTrue(sg.equals(p, area.body_shape(owner, nr, nv, body)))

    def test_older_and_adjacent_surveys_win(self):
        prior = np.array([sg.box(61000, 0, 61100, 120)])
        wall = sg.box(53720, 0, 53760, 120)
        a = np.array([sg.box(53750, 0, 53870, 120), prior[0], sg.box(61100, 0, 61200, 120)])
        info = np.array([[45, 2001, 0, 8015]]*3)
        p, _ = area.reconcile(a, info, sg.STRtree([wall]), prior)
        self.assertEqual(len(p), 1)
        self.assertTrue(sg.equals(a[2], p[0]))

    def test_fragmented_records(self):
        p = np.array([sg.box(53850, 100, 54380, 490)])
        raw, _ = geo.encode_parts(p, np.array([[115, 1984, 1, 8015]]))
        area.reindex(raw, metro.FIRST)

        class Short(io.BytesIO):
            def read(self, n):
                return super().read(min(7, n))

        self.assertEqual(list(metro.stream_rows(Short(raw))), list(metro.decode(raw, metro.FIRST)))
        for change in [raw[:-1], raw+b'u', raw[:15], bytes(30)]:
            with self.assertRaises(ValueError):
                list(metro.stream_rows(Short(change)))
        for offset, value in [(0, 1), (16, 0), (24, 0), (28, 0), (29, 3), (30, 2)]:
            copy = bytearray(raw)
            copy[offset] = value
            with self.assertRaises(ValueError):
                list(metro.stream_rows(Short(copy)))

    def test_invalid_digest(self):
        with self.assertRaises(ValueError):
            metro.inspect(io.BytesIO(b'wrong file'))


def tile_row(entries):
    """Reconstruct the runtime polygons using only the compact bodies."""
    sizes = bytearray()
    counts = []
    bounds, points, ids = [], [], []
    for (e, n), tile in entries:
        data = tile.homes
        pos = 0
        while pos < len(data):
            a, b, c, d, h, _, y, _, gid, nr, nv = struct.unpack_from('<8HIBB', data, pos)
            box = (a+e-32768, b+n-32768, c+e-32768, d+n-32768)
            l, s, r, m = tile.bounds
            if not (l <= box[0] < box[2] <= r and s <= box[1] < box[3] <= m):
                raise ValueError('polygon outside tile envelope')
            bounds.append(box)
            ids.append((gid, h, y))
            counts.append(nr)
            pos += 22
            sizes.extend(data[pos:pos+nr])
            pos += nr
            xy = np.frombuffer(data, '<u2', nv*2, offset=pos).reshape(-1, 2)
            points.append(xy.astype(np.int32)+(e-32768, n-32768))
            pos += 4*nv
        if pos != len(data):
            raise ValueError('unread bytes in tile')
    edges = np.frombuffer(sizes, dtype='u1')
    rings = sg.linearrings(np.concatenate(points), indices=np.repeat(np.arange(len(edges)), edges))
    p = sg.polygons(rings, indices=np.repeat(np.arange(len(counts)), counts))
    return p, np.array(bounds), np.array(ids)


def no_interior_overlap(shapes, tree):
    a, b = tree.query(shapes, predicate='intersects')
    return not np.any(sg.relate_pattern(shapes[a], tree.geometries[b], 'T********'))


class MetropolitanSurvey(unittest.TestCase):
    def test_all_tiles(self):
        if DATA is None:
            self.skipTest('supply public/data to verify all three public surveys')
        span, tiles = tile_loader()
        result = metro.metro_buildings(DATA, span)
        self.assertEqual(tuple(result), metro.COUNTS)
        self.assertEqual(len(tiles), 11747)
        self.assertEqual(sum(len(t.homes) for t in tiles.values()), 58164227)
        bands = defaultdict(list)
        for owner, tile in tiles.items():
            bands[owner[1]].append((owner, tile))
        del tiles
        assigned = np.zeros(result[0], bool)
        prev = np.array([], dtype=object)
        crossing = []
        high = years = 0
        exterior = np.zeros(4, int)
        interior = np.zeros(4, int)
        centres = [(22671, 17202), (-5437, 17957), (-12956, 19660), (9859, 24416)]
        counts = np.zeros(len(centres), int)
        for row in sorted(bands):
            p, box, ids = tile_row(bands.pop(row))
            keys = ids[:, 0]-metro.FIRST
            self.assertTrue(np.all((keys >= 0) & (keys < len(assigned))))
            assigned[keys] = True
            high = max(high, np.max(ids[:, 1]))
            years += np.count_nonzero(ids[:, 2])
            self.assertTrue(np.all(sg.is_valid(p)))
            self.assertTrue(np.all(sg.area(p) >= geo.MIN_DM2))
            np.testing.assert_array_equal(box, sg.bounds(p))
            self.assertTrue(np.all(area.ownership(box[:, :2], box[:, 2:])))
            self.assertEqual(len(geo.collisions(p)[0]), 0)
            self.assertTrue(no_interior_overlap(p, sg.STRtree(prev)))
            # Keep at least the maximum possible reach to the next owner.
            prev = np.concatenate((prev[sg.bounds(prev)[:, 3] >= row-6000], p))
            a, b, c, d = box.T
            in_core = ((a < geo.HIGH[0]) & (b < geo.HIGH[1]) &
                       (c > geo.LOW[0]) & (d > geo.LOW[1]))
            crossing.extend(p[in_core])
            interior += ((box[in_core]-[*geo.LOW, *geo.HIGH])*[-1, -1, 1, 1] > 0).sum(0)
            exterior += ((box-[*metro.LOW, *metro.HIGH])*[-1, -1, 1, 1] > 0).sum(0)
            for k, (x, y) in enumerate(centres):
                counts[k] += np.sum((a < (x+225)*10) & (b < (y+175)*10) &
                                    (c > (x-225)*10) & (d > (y-175)*10))
        self.assertTrue(np.all(assigned))
        self.assertEqual((high, years), (823, 1081158))
        np.testing.assert_array_equal(interior, [206, 21, 202, 179])
        np.testing.assert_array_equal(exterior, [95, 0, 5, 49])
        np.testing.assert_array_equal(counts, [2120, 2437, 1747, 1895])
        self.assertEqual(len(crossing), 608)
        # The west fixture independently verifies every inner polygon is within
        # the sheet. Only these complete edge-crossing polygons can intersect it.
        self.assertTrue(no_interior_overlap(np.array(crossing), geo.core(DATA)))
        from bcn_west import west_buildings
        span, tiles = tile_loader()
        west_buildings(DATA, span)
        tree = sg.STRtree(crossing)
        for owner, tile in tiles.items():
            if len(tree.query(sg.box(*tile.bounds))):
                original, _, _ = tile_row([(owner, tile)])
                self.assertTrue(no_interior_overlap(original, tree))


if __name__ == '__main__':
    if len(sys.argv) > 1 and not sys.argv[1].startswith('-'):
        DATA = Path(sys.argv.pop(1))
    unittest.main()
