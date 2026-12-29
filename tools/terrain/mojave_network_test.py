"""Network extraction and corrupt-file guards. No download or local source ZIP needed."""
import struct
import unittest

if __package__:
    from . import mojave_network as net, mojave_network_check as check
else:
    import mojave_network as net
    import mojave_network_check as check


def read(rows):
    return check.unpack(net.pack(net.network(rows)))


class Junctions(unittest.TestCase):
    def test_signed_class_change(self):
        start = [(-114.908790, 35.956692), (-114.908245, 35.956118)]
        end = [start[-1], (-114.907466, 35.955250)]
        fork = [*start, (-114.907200, 35.955800)]
        rows = [(1, start), (1, fork), (2, end)]
        _, separate = read(rows)
        self.assertEqual(len(list(check.components(separate))), 2)
        _, joined = read(rows + [(2, net.continuation(start, end))])
        self.assertEqual(sorted(map(len, joined)), [1, 1, 1, 3])
        self.assertEqual(sorted(k for edges in joined for k in edges.values()), [1]*4 + [2]*2)
        self.assertRaises(ValueError, net.continuation, start, end[::-1])
        self.assertRaises(ValueError, net.continuation, start, start[::-1])

    def test_reversal(self):
        points = [(0, 0), (10, 0), (0, 1), (10, 10)]
        self.assertEqual(check.chain_length(points, [0, 1, 3]), 20.)
        self.assertRaises(ValueError, check.chain_length, points, [0, 1, 2])
        self.assertRaises(ValueError, check.chain_length, points, [0, 1, 3, 0])

    def test_two_through_lines(self):
        mid = (-117., 35.)
        freeway = [(-117.01, 35.), mid, (-116.99, 35.)]
        road = [(-117., 34.99), mid, (-117., 35.01)]
        points, graph = read([(1, freeway), (2, road)])
        self.assertEqual(len(points), 4)
        self.assertEqual(sorted(map(len, check.components(graph))), [2, 2])
        self.assertRaises(ValueError, check.path, points, graph, 0, 1)

    def test_ramp_endpoint_and_alias(self):
        freeway = [(-117.01, 35.), (-117., 35.), (-116.99, 35.)]
        ramp = [freeway[1], (-117., 35.01)]
        points, graph = read([(1, freeway), (1, freeway[::-1]), (3, ramp)])
        self.assertEqual(len(points), 4)
        self.assertEqual(sorted(map(len, graph)), [1, 1, 1, 3])
        self.assertEqual(len(list(check.components(graph))), 1)

    def test_nearby_coordinates_do_not_create_turns(self):
        # These two endpoints round to the same metre but are distinct in TIGER.
        points, graph = read([(2, [(-117.01, 35.), (-117., 35.)]),
                              (2, [(-117., 35.0000001), (-116.99, 35.)])])
        self.assertEqual(len(set(points)), 3)
        self.assertEqual(len(list(check.components(graph))), 2)

    def test_crossings_next_to_one_another(self):
        through = [(-117.01, 35.), (-117., 35.), (-116.99, 35.), (-116.98, 35.)]
        rows = [(1, through)]
        for x, y in through[1:3]:
            rows.append((3, [(x, y-.01), (x, y), (x, y+.01)]))
        _, graph = read(rows)
        self.assertEqual(len(list(check.components(graph))), 3)

    def test_loop_and_clipping(self):
        ring = [(-117., 35.), (-117., 35.01), (-116.99, 35.01), (-117., 35.)]
        _, graph = read([(2, ring)])
        self.assertEqual(list(map(len, graph)), [2, 2, 2])
        points, _ = read([(2, [(-120., 35.), (-114., 35.)])])
        self.assertEqual((points[0][0], points[-1][0]), (320000, 703999))
        self.assertIsNone(net.clip((310000, 3800000), (310000, 3810000)))


class Wire(unittest.TestCase):
    def test_header_and_adjacency(self):
        original = net.pack([((320000, 3800000), [(1, 2)]), ((320001, 3800000), [(0, 2)])])
        check.unpack(original)
        self.assertRaises(ValueError, check.unpack, original[:-1])
        for offset, value in ((4, 0), (12, 4326), (56, 37), (64, 319999), (72, 2),
                              (76, 0), (80, 320000), (80, 330000), (96, 0),
                              (96, 2), (100, 4), (108, 1)):
            changed = bytearray(original)
            struct.pack_into("<I", changed, offset, value)
            struct.pack_into("<I", changed, len(changed)-4, net.crc32c(changed[:-4]))
            with self.subTest(offset=offset, value=value):
                self.assertRaises(ValueError, check.unpack, changed)


if __name__ == "__main__":
    unittest.main()
