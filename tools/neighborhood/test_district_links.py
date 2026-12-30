"""Offline tests. Set DISTRICT_RUN to the generated folder for the pack check."""
from array import array
from dataclasses import replace
from hashlib import sha256
from os import environ
from pathlib import Path
from types import SimpleNamespace
from unittest import TestCase, skipUnless
from unittest.mock import patch

from . import district_links as link


def street(a=10, b=20, **changes):
    tags = {'name': 'Example', 'highway': 'secondary', 'oneway': 'no', 'lanes': '3',
            'lanes:forward': '2', 'lanes:backward': '1', 'turn:lanes:forward': 'left|through'}
    tags.update(changes)
    return link.net.Strip(a, 4, tags, a, b, array('i', [a, 0, b, 0]), 1+0j, 1+0j,
                          link.net.keys(tags), {}, {}, False, False)


class Links(TestCase):
    def test_signed_lane(self):
        self.assertEqual(link.approach(street(), 1)[0].offsets, (35,))
        for change in ({'covered':'yes'}, {'access':'private'}, {'turn:lanes:forward':'left|'},
                       {'turn:lanes:forward':'left|through|right'}, {'lanes:forward':'3'}):
            if change == {'turn:lanes:forward':'left|'}:
                self.assertEqual(link.approach(street(**change), 1)[0].offsets, (35,))
            else:
                self.assertIsNone(link.approach(street(**change), 1))

    def test_school_keeps_source(self):
        p = street(**{'lanes':'2', 'lanes:forward':'1', 'turn:lanes:forward':'through',
                      'maxspeed:conditional':'15 mph @ children_present'})
        leg, _ = link.approach(p, 1)
        self.assertIs(leg.road, p)
        self.assertEqual(leg.speed, 67)

    def test_pocket_not_through(self):
        p = street(**{'turn:lanes:forward':'left|right'})
        self.assertIsNone(link.approach(p, 1))
        last, turns = link.approach(p, 1, terminal=True)
        self.assertEqual(turns, {'right'})
        nxt, _ = link.approach(street(20, 30), 1)
        self.assertFalse(link.joinable(last, nxt, SimpleNamespace(rules={}, unclear=set())))

    def test_direction_and_reservation(self):
        a, _ = link.approach(street(), 1)
        b, _ = link.approach(street(20, 30), 1)
        c, _ = link.approach(street(30, 40), 1)
        self.assertEqual(link.before_rim([a,b], link.edges(b)), [a])
        self.assertEqual(link.before_rim([a,b], {((30,0),(20,0))}), [a,b])
        with self.assertRaises(ValueError):
            link.before_rim([a,b,c], link.edges(b))
        net = SimpleNamespace(rules={}, unclear=set(), exits=lambda *_: {'right'})
        choices = {(20,False): [(b, frozenset())]}
        self.assertEqual(link.extend(net, choices, [a], False, set()), [b])
        self.assertEqual(link.extend(net, choices, [a], False, link.edges(b)), [])
        net.rules[10,20] = link.net.Restriction(set(), {20})
        self.assertFalse(link.joinable(a,b,net))
        self.assertEqual(link.extend(net, choices, [a], False, set()), [])

    def test_local_street_splits_at_node(self):
        road = replace(street(), points=array('i', [10,0,15,0,20,0]))
        leg, _ = link.approach(road, 1)
        network = object.__new__(link.Network)
        network.db, network.via, network.unclear, network.rules = None, set(), set(), {}
        arm = (22, 1, 1j, 1, 3, 'other')
        network.arms = lambda n: ({}, [arm, (10,1,1,4,3,'example'), (10,-1,-1,4,3,'example')])
        with patch.object(link, 'track', return_value=[(10,10,0),(15,15,0),(20,20,0)]):
            with patch.object(link.city, 'free', return_value=False):
                self.assertIsNone(network.inside(leg, True))
            with patch.object(link.city, 'free', return_value=True):
                self.assertEqual(network.inside(leg, True).entry, 15)
                self.assertEqual(network.inside(leg, False).exit, 15)

    def test_booking_epoch(self):
        old = [None]*8
        old[3] = 600
        old[7] = link.city.POINT.pack(1,2,300,0,0)
        self.assertEqual(link.shift_anchor(old, [(1,2)], [0], False), 300)
        self.assertEqual(link.shift_anchor(old, [(1,2)], [450], False), 750)
        with self.assertRaises(ValueError):
            link.shift_anchor(old, [(2,3)], [0], False)

    @skipUnless(environ.get('DISTRICT_RUN'), 'requires regenerated private pack')
    def test_registered_edition(self):
        import csv
        run = Path(environ['DISTRICT_RUN'])
        buf = (run/'district.bin').read_bytes()
        head = link.city.HEADER.unpack_from(buf)
        self.assertEqual(head[:5], (b'VUD1', link.city.STAMP, 1059, 1333684, 0x3a9b64d2))
        self.assertEqual((head[-1], len(buf), link.city.crc32c(buf[96:])), (8116, head[3], head[4]))
        self.assertEqual(sha256(buf).hexdigest(),
                         '3909626a204ccb634daabd8177196a49866df28e97902e09915ceea244d430f2')
        routes = {r[7]: r for r in link.city.RECORD.iter_unpack(buf[96:96+48*head[2]])}
        self.assertEqual(len(routes), head[2])
        with (run/'district.tsv').open() as file:
            ends = {int(r[0]): tuple(map(int, r[13:15])) for r in csv.reader(file, delimiter='\t')}
        self.assertEqual(ends.keys(), routes.keys())
        self.assertEqual(ends[705106308][1], 5870530672)  # Alexander, before the RIM leg
        self.assertEqual(routes[705106308][8:11], (82538,112380,38))
        self.assertEqual(ends[165507789][1], 137439855)    # Emerald, both directions
        self.assertEqual(ends[1030418179][0], 137439855)
        self.assertEqual(routes[1700273273][8], 23770)   # Channel 8, no clamping
        self.assertIn(1857397063, routes)                 # Michael through
        self.assertNotIn(839390215, routes)
        self.assertEqual(ends[1395337787][1], ends[678504591][0])  # Alta, different budgets
        with (run/'changes.tsv').open() as file:
            changes = list(csv.DictReader(file, delimiter='\t'))
        self.assertEqual(sum('carry-' in r['reasons'] for r in changes), 12)
        for r in changes:
            self.assertEqual(r['anchor'], r['desired_anchor'])
            self.assertEqual(int(r['key']) in routes, r['status']=='keep')
