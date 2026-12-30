"""Synthetic checks for the in-city mainline compiler. No external data."""
import sqlite3
import unittest

from . import freeway_interior as c


def way(i, start, end, x, y):
    return (i,7,{},((start,x,0),(end,y,0)))


def contact(route=42,age=20):
    return c.Contact(0,0,0,c.Port(route,0),123,2,7,age,((0,0,0,0,0),))


def deck(r):
    return 0,((0,0,64,0,90),)


class FreewayInterior(unittest.TestCase):
    def test_shared_node_required(self):
        rows = {1:way(1,3,4,10,20),2:way(2,5,6,20,30)}
        self.assertEqual(len(list(c.chains(rows))),2)
        rows[2] = way(2,4,6,20,30)
        self.assertEqual(len(next(c.chains(rows))),2)
        rows[2] = way(2,4,6,21,30)
        with self.assertRaises(ValueError):
            list(c.chains(rows))

    def test_fork_and_cycle_rejected(self):
        for other in (way(2,3,6,10,30),way(2,6,4,30,20),way(2,4,3,20,10)):
            with self.assertRaises(ValueError):
                list(c.chains({1:way(1,3,4,10,20),2:other}))

    def test_half_open_seam_and_exterior(self):
        x = c.CITY[2]
        line = [[c.Edge(1,0,(x+20,0),(x-20,0)),c.Edge(1,1,(x-20,0),(x-50,0))]]
        p = c.Contact(0,0,.5,None)
        q = c.Contact(0,1,1.,None)
        edge = c.trim(line,p,q)[0]
        self.assertEqual(edge.at(edge.lo),(x,0))
        for bad in (c.Contact(0,0,.49,None),c.Contact(1,0,.5,None),q):
            with self.assertRaises(ValueError):
                c.trim(line,bad,q)

    def test_port_rejects_held_reverse_or_controlled(self):
        x = c.CITY[2]
        line = [[c.Edge(1,0,(x+20,0),(x-20,0))]]
        raw = bytearray(2311772+32)
        for flag,stops,head in ((0,0,True),(1,0,True),(0,1,True),(0,0,False)):
            c.op.REGION.pack_into(raw,978556,0,0,0,0,123,2,stops,0,2,7,4)
            c.KNOT.pack_into(raw,2311772,x+20,0,100,0,flag)
            c.KNOT.pack_into(raw,2311788,x-20,0,1100,0,0)
            if not flag and not stops and head:
                p = c.contact(raw,line,c.Port(0,0),head)
                self.assertEqual((p.age,p.key,p.count),(600,123,2))
            else:
                with self.assertRaises(ValueError):
                    c.contact(raw,line,c.Port(0,0),head)

    def test_no_duplicate_lane_or_designated_or_right_only(self):
        slots = c.layout({'lanes':'4','hov:lanes':'designated|||',
                          'turn:lanes':'|||slight_right'},3)
        self.assertEqual(slots[:2],(-18,18))
        self.assertEqual(slots[7],2)
        self.assertEqual(c.layout({'lanes':'4','placement':'right_of:2'},4)[:4],(-54,-18,18,54))
        for bad in ({},{'lanes':'2','placement':'left_of:9'},
                    {'lanes':'2','turn:lanes':'right|right'},
                    {'lanes':'4','turn:lanes':'right|right'},
                    {'lanes':'4','hov:lanes':'designated|designated'}):
            with self.assertRaises(ValueError):
                c.layout(bad,2)

    def test_review_masks_are_not_extra_positions(self):
        t = {'lanes':'6','turn:lanes':'none|through;slight_right|slight_right',
             'construction':'minor','placement':'transition'}
        self.assertEqual(c.layout(t,4)[6:],(7,2))
        t = {'lanes':'4','hov:lanes':'designated||||'}
        self.assertEqual(c.layout(t,4)[6:],(8,3))

    def test_signed_early_clock_and_same_route_reentry(self):
        e = c.Edge(1,0,(64,64),(128,64))
        r = c.Chord(e,e.a,e.b,80,(-18,18,0,0,0,0,0,0))
        limit = c.Contact(0,0,0,None)
        for p,q,age,peer,flags in ((limit,contact(),-60,65535,2),
                         (contact(),limit,20,65535,1),
                         (contact(),contact(42,100),20,42,3),
                         (contact(),contact(43,300),20,43,3)):
            data = c.encode([('trial',p,q,[e],[r])],deck)
            h = c.HEADER.unpack_from(data)
            d = c.DIRECTORY.unpack_from(data,96)
            self.assertEqual(h[:5],(b'VFC1',c.STAMP,1,len(data),c.crc32c(data[96:])))
            self.assertEqual((d[4],d[6],d[8],d[9],d[11],d[14]),(144,42,age,80,peer,flags))
            self.assertEqual(c.KNOT.unpack_from(data,d[4]+16)[2],80)
            self.assertEqual(c.LAYOUT.unpack_from(data,h[6])[:2],(-18,18))
        with self.assertRaises(ValueError):
            c.encode([('drift',contact(),contact(42,99),[e],[r])],deck)

    def test_duplicate_owner_and_unreviewed_turn_rejected(self):
        row = ('trial',None,None,[c.Edge(1,0,(0,0),(64,64))],[])
        with sqlite3.connect(':memory:') as db:
            db.executescript('CREATE TABLE passage(node_id,kind);'
                             'CREATE TABLE way_nodes(way_id,seq,node_id);'
                             'CREATE TABLE turns(members);')
            c.validate_joins(db,[row])
            with self.assertRaises(ValueError):
                c.validate_joins(db,[row,row])
            db.execute('INSERT INTO turns VALUES(?)',('[["from","w",1]]',))
            with self.assertRaises(ValueError):
                c.validate_joins(db,[row])


if __name__=='__main__':
    unittest.main()
