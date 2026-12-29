"""Offline district pack checks. No external map data needed."""
import unittest
from pack_la_roads import (BRIDGE, ECHO, HEADER, LIGHT, ONE, ORIGIN, ROAD, SOUTH, TUNNEL, clip,
                           earlier, geometry, lights, local, pack, pieces, section)


class TestLARoads(unittest.TestCase):
    def test_anchor_and_boundary(self):
        self.assertEqual(local({'lon': -118.242921, 'lat': 34.053762}), (-21, -45))
        self.assertEqual(clip((-600000, 512), (600000, 512)), (-32000, 32, 32000, 32))
        self.assertEqual(clip((0, -600000), (0, 0)), (0, -32000, 0, 0))
        self.assertIsNone(clip((-600000, 0), (-600000, 999)))
        self.assertIsNone(clip((-520000, 504000), (-504000, 520000)))
        self.assertEqual(clip((-17, 49), (128, -31)), (-1, 3, 8, -2))

    def test_downtown_owns_the_overlap_and_clips_both_sides_of_the_corner(self):
        def fragments(a, b):
            start, stop = (tuple(256*x for x in q) for q in (a, b))
            return [tuple(v/16+shift for v, shift in zip(line, (-1500, 2250)*2))
                    for line, _ in pieces(start, stop, ECHO)]
        self.assertEqual(fragments((-1000, 1000), (0, 700)), [])
        self.assertEqual(fragments((-2000, 500), (-2000, 2000)), [])
        self.assertEqual(fragments((-4000, 500), (0, 500)), [(-3500, 500, -2000, 500)])
        self.assertEqual(fragments((-1500, 1000), (-1500, 5000)), [(-1500, 2000, -1500, 4250)])
        self.assertEqual(fragments((-3000, 500), (0, 3500)),
                         [(-3000, 500, -2000, 1500), (-1500, 2000, 0, 3500)])
        self.assertEqual(section({'highway': 'residential', 'width': "19'6\""})[0], 48)
        self.assertTrue(section({'highway': 'residential', 'oneway': '-1'})[3] & ONE)

    def test_south_and_subsequent_district_ownership(self):
        def fragments(center, a, b):
            shift = tuple(x-y for x, y in zip(center, ORIGIN))
            start, stop = (tuple(256*x for x in q) for q in (a, b))
            return [tuple(v/16+s for v, s in zip(line, shift*2))
                    for line, _ in pieces(start, stop, center)]

        self.assertEqual(earlier(ORIGIN), ())
        self.assertEqual(earlier(SOUTH), (ORIGIN,))
        self.assertEqual(fragments(SOUTH, (-5000, -1000), (0, -1000)), [(-4750, -1000, -2000, -1000)])
        self.assertEqual(fragments(SOUTH, (-1000, 0), (-1000, -5000)), [(-1000, -2000, -1000, -4750)])
        self.assertEqual(fragments(SOUTH, (-2000, -1800), (-2000, -1000)), [])
        self.assertEqual(fragments(SOUTH, (-3000, -1500), (-1500, -3000)), [(-3000, -1500, -1500, -3000)])
        west = (ORIGIN[0]-3000, ORIGIN[1])
        self.assertEqual(earlier(west), (ORIGIN, ECHO, SOUTH))
        self.assertEqual(fragments(west, (-3000, -2200), (-3000, 2200)), [(-3000, -750, -3000, 250)])
        self.assertEqual(fragments(west, (-1500, -2200), (-1500, 2200)), [])

    def test_vehicle_classes_and_access(self):
        for tags in ({'highway': 'service'}, {'highway': 'service', 'service': 'parking_aisle'},
                     {'highway': 'residential', 'access': 'private'}, {'highway': 'footway'},
                     {'highway': 'construction'}, {'highway': 'motorway', 'area': 'yes'}):
            self.assertIsNone(section(tags))
        self.assertEqual(section({'highway': 'service', 'service': 'alley'})[0], 36)
        ramp = section({'highway': 'motorway_link', 'bridge': 'yes', 'oneway': 'yes'})
        self.assertEqual(ramp[1:], (7, 1, BRIDGE | ONE, 1))
        self.assertEqual(section({'highway': 'primary', 'tunnel': 'yes'})[2:4], (-1, TUNNEL))

    def test_order_and_light_selection(self):
        axis = [{'lon': -118.244, 'lat': 34.05376}, {'lon': -118.241, 'lat': 34.05376}]
        ways = [{'id': i, 'tags': {'highway': 'secondary', **tags}, 'geometry': axis}
                for i, tags in enumerate(({'bridge': 'yes'}, {}, {'tunnel': 'yes'}))]
        roads = geometry(ways)
        self.assertEqual(roads, geometry(ways[::-1]))
        self.assertEqual([r[6] for r in roads], [-1, 0, 1])

        def fixture(x, y, post='CD929C'):
            return {'geometry': {'x': 385288+x, 'y': 3768814+y},
                    'attributes': {'STATUS': 'AsBuilt', 'POSTDESC': post, 'LAMPA': '70W HPS'}}

        points = [fixture(0, 2), fixture(0, 2), fixture(0, 3, 'Soffit'), fixture(0, 28)]
        lamps = lights(points, roads)
        self.assertEqual(lamps, [(0, 32, 2, 70)])
        self.assertEqual(lights(points, [roads[0]]), [])
        # A pole astride the west boundary belongs only to downtown, even
        # where both road ends are within the permitted placement radius.
        edge = [(-8320, -20000, -8000, -20000, *roads[1][4:])]
        nearby = [fixture(x, 1000) for x in (-2001, -2000, -1999)]
        self.assertEqual(lights(nearby, edge, ECHO), [(-8016, -20000, 2, 70)])
        edge = [(12000, 11680, 12000, 12000, *roads[1][4:])]
        nearby = [fixture(-2000, y) for y in (-2001, -2000, -1999)]
        self.assertEqual(lights(nearby, edge, SOUTH), [(12000, 11984, 2, 70)])
        data = pack(roads, lamps)
        self.assertEqual(len(data), HEADER.size + 3*ROAD.size + LIGHT.size)
        self.assertEqual(HEADER.unpack_from(data)[16:], (0, 0, 0, 1, 2, 3, 3, 3))
        self.assertRaises(ValueError, pack, [], [])


if __name__ == '__main__':
    unittest.main()
