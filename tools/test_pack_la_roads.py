"""Offline district pack checks. No external map data needed."""
import unittest
from pack_la_roads import (BRIDGE, HEADER, LIGHT, ONE, ROAD, TUNNEL, clip,
                           geometry, lights, local, pack, section)


class TestLARoads(unittest.TestCase):
    def test_anchor_and_boundary(self):
        self.assertEqual(local({'lon': -118.242921, 'lat': 34.053762}), (-21, -45))
        self.assertEqual(clip((-600000, 512), (600000, 512)), (-32000, 32, 32000, 32))
        self.assertEqual(clip((0, -600000), (0, 0)), (0, -32000, 0, 0))
        self.assertIsNone(clip((-600000, 0), (-600000, 999)))
        self.assertIsNone(clip((-520000, 504000), (-504000, 520000)))
        self.assertEqual(clip((-17, 49), (128, -31)), (-1, 3, 8, -2))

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
        data = pack(roads, lamps)
        self.assertEqual(len(data), HEADER.size + 3*ROAD.size + LIGHT.size)
        self.assertEqual(HEADER.unpack_from(data)[16:], (0, 0, 0, 1, 2, 3, 3, 3))
        self.assertRaises(ValueError, pack, [], [])


if __name__ == '__main__':
    unittest.main()
