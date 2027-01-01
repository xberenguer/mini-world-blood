"""Offline checks for the optional Vegas demand layer. No map files needed."""

from types import SimpleNamespace
import struct
import unittest

from tools.neighborhood import valley_flow as flow


def road(wid, kind, points, **tags):
    return wid, 1, dict(highway=kind, **tags), [(n, n*10, n*20) for n in points]


class ValleyFlow(unittest.TestCase):
    def test_exit_and_entrance_must_both_be_public(self):
        rows = [road(1, 'residential', [10, 11]),
                road(2, 'service', [10, 20], oneway='yes'),
                road(3, 'service', [20, 11], oneway='yes'),
                road(4, 'service', [10, 30], oneway='yes'),
                road(5, 'service', [40, 11], oneway='yes'),
                road(6, 'service', [11, 50, 10]),
                road(7, 'service', [60, 61])]
        held = {}
        keep = flow.connectors(rows, {50}, held)
        self.assertEqual([r[0] for r in keep], [1, 2, 3])
        self.assertEqual(set(held), {4, 5, 6, 7})

    def test_dated_exits_leave_through_travel_open(self):
        self.assertEqual(flow.approach_flags(SimpleNamespace(way=1427207957)), 16)
        self.assertEqual(flow.approach_flags(SimpleNamespace(way=396508081)), 8)
        ramp = SimpleNamespace(way=1452953901, d=1, offsets=(-18, 18),
                               road=SimpleNamespace(rank=2, points=(0,0,100,200),
                                                    key=(0,''), tags={}),
                               source=1+1j)
        self.assertEqual(flow.approach_flags(ramp, 1), 8)
        self.assertEqual(flow.approach_flags(ramp, 0), 0)
        ramp.d = -1
        self.assertEqual(flow.approach_flags(ramp, 1), 0)

    def test_main_northbound_only_diverts_the_east_lane(self):
        main = SimpleNamespace(way=999044602, d=1, entry=13468648023,
                               road=SimpleNamespace(rank=3, points=(0,0,100,200),
                                                    key=(0,'main street'), tags={}),
                               source=1j)
        def flags():
            return [flow.approach_flags(main, lane) for lane in (0,1)]
        self.assertEqual(flags(), [32,16])
        main.way = 1026378986  # final through lanes past a left-only pocket
        self.assertEqual(flags(), [32,16])
        main.d = -1
        self.assertEqual(flags(), [0,0])
        main.d, main.way = 1, 999044603
        self.assertEqual(flags(), [0,0])
        main.entry = 13468648021
        self.assertEqual(flags(), [32,0])

    def test_queue_capacity_and_repeating_green(self):
        for n in range(1, 27):
            times = flow.headways(173+n, n)
            for offset in (0, 1, 59300, 119999):
                exits, stops = flow.discharge(times, 9200, (flow.SIGNAL, offset), 155.)
                self.assertTrue(all(0 <= (t-offset) % flow.PERIOD < 54000 for t in exits))
                self.assertTrue(all(e >= t+9200 for t, e in zip(times, exits)))
                self.assertTrue(all(b-a >= 1950 for a,b in
                                    zip(exits, exits[1:]+[exits[0]+flow.PERIOD])))
                self.assertTrue(all(0 <= d < 9200 for d in stops))
                repeat = [v+flow.PERIOD for v in times]
                following, _ = flow.discharge(repeat, 9200, (flow.SIGNAL, offset), 155.)
                self.assertEqual(following, [e+flow.PERIOD for e in exits])

    def test_slot_and_sample_keys_are_stable_across_tiles(self):
        packet = flow.Packet()
        for lane in (1, 2, 1):
            packet.lanes = lane
            packet.append([(0,0,0),(1,1,150)], [101], [251], [0],
                          3, 2, (0,0,2,2), [0, 1], [42])
        raw = packet.bytes()
        pos = struct.unpack_from('<I', raw, 20)[0]
        values = struct.unpack_from('<6I', raw, pos)
        self.assertEqual(values[:3], tuple(sorted(values[3:])))
        self.assertEqual(set(v & 262143 for v in values), {0,1,2})
        self.assertEqual(len({v >> 18 for v in values if v & 262143 != 1}), 1)
        self.assertEqual(raw, packet.bytes())

    def test_neighborhood_density_is_bounded_and_not_constant(self):
        for local in (0,1,2,3,4):
            counts = [flow.density(1, 120, key, local) for key in range(100)]
            self.assertGreater(len(set(counts)), 1)
            self.assertGreaterEqual(min(counts), 1)
            self.assertLessEqual(max(counts), 26)


if __name__ == '__main__':
    unittest.main()
