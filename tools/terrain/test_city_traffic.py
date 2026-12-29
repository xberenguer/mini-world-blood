"""Offline VUC1 checks. The optional packet and audit stay private."""
import csv
from collections import Counter
import hashlib
from pathlib import Path
from types import SimpleNamespace
import sys
import unittest

import city_traffic as city

PACKET = 'ef65531bd7ab5f3e82076a0c96ebc55434e39dc20eafebf6581b79c519eef6af'


def lane(**tags):
    leg = SimpleNamespace(d=1, road=SimpleNamespace(rank=5, tags=tags), speed=200)
    return leg if city.through(leg) else None


class Admission(unittest.TestCase):
    def test_hold(self):
        self.assertIsNone(lane(oneway='yes', lanes='2', **{'turn:lanes': 'left|none|none'}))
        self.assertIsNone(lane(oneway='yes', **{'turn:lanes': 'left||'}))
        self.assertIsNone(lane(oneway='yes', lanes='2', **{'bus:lanes': '||designated'}))
        self.assertIsNone(lane(oneway='yes', lanes='2', **{'turn:lanes': 'left|right'}))
        self.assertIsNone(lane(oneway='yes', lanes='1', **{'psv:lanes': 'designated'}))
        self.assertIsNone(lane(lanes='1'))
        self.assertIsNone(lane(**{'lanes:backward': '2', 'lanes:forward': '3',
                                  'turn:lanes:forward': 'left||'}))

    def test_slot(self):
        a = lane(oneway='yes', lanes='3', **{'turn:lanes': 'left|through|right'})
        self.assertEqual(a.offsets, (0,))
        b = lane(lanes='4', **{'maxspeed:conditional': '15 mph @ flashing'})
        self.assertGreater(b.offsets[0], 0)
        self.assertEqual(b.speed, 67)

    def test_boundaries(self):
        self.assertFalse(city.free([64*400, 64*300, 64*405, 64*302]))
        self.assertFalse(city.free([64*4878, 0, 64*4890, 0]))
        self.assertTrue(city.free([64*1880, -64*505, 64*1900, -64*530]))
        self.assertIn('paradise road', city.OWNED)
        self.assertIn(1424820666, city.TURN_EXIT)

    def test_markers(self):
        line = [(0, 0), (640, 0), (1280, 128)]
        dist = [0., abs(city.pack.delta(*line[:2]))]
        dist.append(dist[-1]+abs(city.pack.delta(*line[1:])))
        marks = [(1, 1, 8, 1)]
        new, arc, v, flags, stop, hits = city.track(
            line, dist, [10]*3, [((18,), 0), ((35,), 4)], marks,
            {'cut': (dist[1], 7, 1)}, [(1, 4), (1, 4)])
        self.assertEqual(hits['cut'][0], arc[stop[0][0]])
        self.assertEqual(flags[stop[0][0]], 4)
        self.assertTrue(all(a < b for a, b in zip(arc, arc[1:])))
        self.assertEqual(len(v), len(new))


def inspect(packet, audit):
    raw = Path(packet).read_bytes()
    assert hashlib.sha256(raw).hexdigest() == PACKET
    magic, stamp, count, size, crc, *rest = city.HEADER.unpack_from(raw)
    assert (magic, stamp, count, size) == (b'VUC1', city.STAMP, 110, len(raw))
    assert city.crc32c(raw[96:]) == crc and not any(rest[:-1])
    with Path(audit).open(encoding='utf8') as f:
        rows = list(csv.DictReader(f, delimiter='\t'))
    assert len(rows) == count
    seen, sites, names, types = set(), Counter(), set(), Counter()
    cursor = 96+count*48
    for i, row in enumerate(rows):
        x, y, a, b, first, signals, week, key, anchor, end, n, stops, lanes, rank, _ = (
            city.RECORD.unpack_from(raw, 96+48*i))
        assert key == int(row['key']) and key not in seen
        seen.add(key)
        assert row['road'] not in city.OWNED
        names.add(row['road'])
        assert city.TURN_EXIT.isdisjoint(abs(int(w)) for w in row['signed_ways'].split(','))
        sites.update(row['stations'].split(','))
        assert 0 <= anchor <= end and lanes == 1 and rank in (3, 4, 5)
        assert first == cursor and n >= 2 and stops <= 48
        assert signals == first+16*n and week == signals+12*stops
        pts = list(city.POINT.iter_unpack(raw[first:signals]))
        assert pts[0][2] == 0 and pts[-1][2] == end
        for p, q in zip(pts, pts[1:]):
            assert x <= p[0]/64 < a and y <= p[1]/64 < b
            assert p[:2] != q[:2] and p[2] < q[2] and p[3] == 0
            speed = abs(city.pack.delta(p, q))*1000/(q[2]-p[2])
            assert 2.9 < speed < 34
        for t, code, v, kind, axis in city.pack.MARK.iter_unpack(raw[signals:week]):
            assert 0 < t <= end and kind in (1, 2, 3) and axis in (0, 1)
            types[kind] += 1
        values = city.pack.ROW.unpack_from(raw, week)
        assert 0 < max(values) <= 950 and sum(values) == int(row['week'])
        assert values[47] == int(row['mon23'])
        cursor = week+336
    assert cursor+rest[-1] == size and len(sites) == 85 and set(sites.values()) == {2}
    print('Verified', count, 'directions on', len(names), 'roads with', len(sites), 'counter pairs', types)


if __name__ == '__main__':
    if len(sys.argv) == 3:
        inspect(*sys.argv[1:])
        del sys.argv[1:]
    unittest.main()
