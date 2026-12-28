"""Geometry, ownership, controls and vehicle eligibility without map files."""
import unittest
from collections import Counter
import json
from pathlib import Path
import tempfile

from outer_network import directions, lanes, speed, pieces, strands, link, successive, restrictions


class Network(unittest.TestCase):
    def test_access_and_lane_position(self):
        a = {'highway':'motorway','lanes':'3','maxspeed':'70 mph'}
        self.assertEqual(directions(a), (1,))
        self.assertEqual(lanes(a,1,True,7)[1], (-36,0,36))
        self.assertEqual(speed(a,1,7),313)
        b = {'highway':'secondary','lanes':'2','access':'yes'}
        self.assertEqual(directions(b),(1,-1))
        self.assertEqual(lanes(b,-1,False,4)[1],(18,))
        self.assertEqual(directions(dict(b,oneway='-1')),(-1,))
        self.assertFalse(directions(dict(a,surface='gravel')))
        self.assertFalse(directions(dict(b,access='private')))
        self.assertFalse(directions(dict(b,**{'motor_vehicle:conditional':'no @ (Tu)'})))
        c = dict(a, lanes='4', **{'turn:lanes':'left|through|through|through',
                                'bus:lanes':'|||designated'})
        self.assertEqual(lanes(c,1,True,7)[1],(-18,18))
        self.assertEqual(lanes(dict(c, **{'turn:lanes':'left|left|right|right'}),1,True,7)[1],())

    def test_directional_access_and_offset_gaps(self):
        t={'highway':'tertiary','lanes':'6','lanes:both_ways':'1',
           'lanes:forward':'2','lanes:backward':'3','access:lanes:backward':'yes|no|yes'}
        self.assertEqual(lanes(t,-1,False,3),((0,2),(32,96)))
        self.assertEqual(lanes(t,1,False,3),((0,1),(32,64)))
        t={'highway':'unclassified','lanes':'2','name':'Local','access':'destination',
           'access:lanes:forward':'no','access:lanes:backward':'private'}
        self.assertEqual(self.routes([[1,1,t,[[1,384000,0],[2,384640,0]]]]),[])

    def test_mixed_ramp_never_reopens_denied_lanes(self):
        t={'highway':'motorway_link','lanes':'3','oneway':'yes',
           'turn:lanes':'left|left;through|none','access:lanes':'yes|yes|no'}
        self.assertEqual(lanes(t,1,True,2),((1,),(0,)))
        t['motorcar:lanes']='|no|'
        self.assertEqual(lanes(t,1,True,2),((),()))
        s={'highway':'motorway_link','lanes':'2','oneway':'yes','turn:lanes':'left|right'}
        self.assertEqual(lanes(s,1,True,2),((0,1),(-18,18)))
        s['vehicle:lanes']='yes|no'
        self.assertEqual(lanes(s,1,True,2),((0,),(-18,)))
        s['vehicle:lanes']='no'
        self.assertEqual(lanes(s,1,True,2),((),()))

    def test_turn_only_carriageway_and_gate_at_loop(self):
        t={'highway':'secondary','lanes':'3','oneway':'yes','turn':'left'}
        self.assertEqual(lanes(t,1,True,4),((),()))
        t={'highway':'residential','oneway':'yes'}
        ways=[[1,1,t,[[1,384000,0],[2,384640,0],[3,384640,640],[4,384000,640],[1,384000,0]]]]
        routes=self.routes(ways,[[1,384000,0,{'barrier':'lift_gate'}]])
        self.assertEqual(len(routes),1)
        self.assertFalse(routes[0][1])

    def routes(self,ways,tags=(),turns=()):
        with tempfile.TemporaryDirectory() as t:
            folder=Path(t)
            for stem,rows in [('ways',ways),('nodes',tags),('turns',turns)]:
                (folder/(stem+'.jsonl')).write_text(''.join(json.dumps(r)+'\n' for r in rows))
            stats=Counter()
            paths=[d for road,ds in pieces(folder,stats) for d in strands(road,ds)]
            link(paths,restrictions(folder),stats)
            return list(successive(paths,stats))

    def test_shared_pin_disconnected_crossing_and_gate(self):
        t={'highway':'secondary','name':'Main'}
        ways=[[11,4,t,[[1,384000,0],[2,384640,0],[3,385280,0]]],
              [12,4,t,[[3,385280,0],[4,386000,0]]],
              [13,1,{'highway':'residential'},[[5,384640,-640],[6,384640,640]]]]
        a=self.routes(ways,[[2,384640,0,{'highway':'traffic_signals','traffic_signals:direction':'forward'}]])
        self.assertEqual(sorted(len(e) for e,_ in a),[1,1,3,3])
        self.assertEqual(sum(d.end=='traffic_signals' for r,_ in a for d in r),1)
        b=self.routes(ways,[[3,385280,0,{'barrier':'gate'}]])
        self.assertEqual(len(b),6)
        self.assertTrue(all(not cycle for _,cycle in b))

    def test_directional_turn_restriction_and_loop(self):
        tags={'highway':'secondary','name':'Main','oneway':'yes'}
        ways=[[1,4,tags,[[4,384000,0],[5,384700,0]]],[2,4,tags,[[5,384700,0],[6,385400,0]]]]
        turns=[[20,{'restriction':'no_straight_on'},[['from','w',1],['to','w',2],['via','n',5]]]]
        self.assertEqual(len(self.routes(ways)),1)
        self.assertEqual(len(self.routes(ways,turns=turns)),2)
        circle = [[1,4,dict(tags,junction='roundabout'),[[4,384000,0],[5,384640,0],[6,384640,640],[7,384000,640],[4,384000,0]]]]
        self.assertTrue(self.routes(circle)[0][1])


if __name__ == '__main__':
    unittest.main()
