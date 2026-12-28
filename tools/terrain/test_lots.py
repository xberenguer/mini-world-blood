"""Offline geometry checks for the supplemental building importer."""
import unittest

import numpy as np
import shapely

if __package__:
    from . import lots
else:
    import lots


class LotGeometry(unittest.TestCase):
    def pixels(self, polygons):
        coords, index = shapely.get_coordinates(polygons, return_index=True)
        k, rows, left, end = lots.spans(coords, index)
        i, x, y = lots.unpack(rows, left, end)
        samples = set(zip(k[i], x, y))
        self.assertEqual(len(samples), len(i))
        return samples

    def test_integer_centres_and_shared_edge(self):
        a = shapely.box(10.25, 9.5, 13, 13)
        b = shapely.box(13, 9.5, 15.75, 13)
        found = self.pixels([a, b])
        self.assertEqual(found, {(int(x >= 13), x, y)
                                 for x in range(11, 16) for y in range(10, 13)})
        self.assertEqual(found, self.pixels(shapely.reverse([a, b])))

    def test_reentrant_shape_and_slopes(self):
        a = shapely.Polygon([(1, 1), (6, 1), (6, 6), (5, 6),
                             (5, 3), (3, 3), (3, 6), (1, 6)])
        b = shapely.Polygon([(10, 2), (13, 5), (10, 8), (7, 5)])
        samples = self.pixels([a, b])
        self.assertEqual({x for k, x, y in samples if k == 0 and y == 5}, {1, 2, 5})
        self.assertEqual({x for k, x, y in samples if k == 1 and y == 5}, set(range(7, 13)))
        self.assertEqual(samples, self.pixels(shapely.reverse([a, b])))

    def test_section_crossing_and_reproducible_bytes(self):
        a, b = shapely.box(253, 255, 260, 258), shapely.box(32500, 20900, 32504, 20910)
        raw = lots.encode([a, b])
        self.assertEqual(raw, lots.encode([b, a]))
        self.assertEqual(raw[:4], b'VLT1')
        self.assertEqual(tuple(np.frombuffer(raw, '<u4', 7, 4)), (128, 84, 2, 13, 61, 256, 8))
        starts = np.frombuffer(raw, '<u4', 10753, 32)
        self.assertEqual(starts[1], 1)
        self.assertEqual(starts[128], 1)
        self.assertEqual(starts[129], 3)
        self.assertEqual(len(raw), 32+4*len(starts)+13*8)

    def test_original_city_and_outer_limits(self):
        a, b, _, _ = lots.OLD
        rects = [shapely.box(5, 9, 12, 20), shapely.box(2, 3, 8, 12),
                 shapely.box(a+1, b+1, a+14, b+13), shapely.box(1, 9, 3, 10)]
        def invert(q):
            v = lots.ground(q+np.array([lots.LEFT-830.8245, lots.TOP-513.8031]))
            return v / np.array([90000, 111000]) + np.array([-115.1728, 36.1142])
        found = lots.outside(shapely.to_geojson(shapely.transform(rects, invert)))
        self.assertEqual(len(found), 1)
        self.assertTrue(shapely.equals(found[0], rects[0]))


if __name__ == '__main__':
    unittest.main()
