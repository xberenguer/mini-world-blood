"""Offline unit tests and end-to-end synthetic fixture. No downloads."""
from collections import Counter, defaultdict
from contextlib import closing
from io import BytesIO, StringIO
import json
from pathlib import Path
import sqlite3
from tempfile import TemporaryDirectory
from types import SimpleNamespace
import unittest
import zipfile

import shapefile

from .frontage import Grid, clip, extent, ground, project, samples
from . import housing as h
from .housing_join import attach, join_blocks, read_rows

SCHEMA = Path(__file__).with_name("census.sql")


def rect(x, y, w, height):
    return [complex(x+i, y+j) for i,j in ((0,0),(0,height),(w,height),(w,0),(0,0))]


class Geometry(unittest.TestCase):
    def test_inverse_and_clipping(self):
        p = 4123-7912j
        self.assertLess(abs(ground(*project(p))-p), 1e-8)
        box = (0,0,10,10)
        seg = clip((-64,64),(704,64), box)
        self.assertLess(abs(seg[0]-ground(0,1)), 1e-8)
        self.assertLess(abs(seg[1]-ground(10,1)), 1e-8)
        self.assertIsNone(clip((-64,-64),(0,0),box))
        self.assertIsNone(clip((64,64),(64,64),box))
        self.assertEqual(extent([[ground(*p) for p in ((1,1),(1,2),(3,2),(3,1))]],box),'inside')
        self.assertEqual(extent([[ground(*p) for p in ((-1,5),(5,11),(11,5),(5,-1))]],box),'partial')
        self.assertEqual(extent([[ground(*p) for p in ((-1,5),(-2,9),(-3,1))]],box),'outside')

    def test_holes_multipart_negative_grid_and_ambiguity(self):
        grid = Grid()
        grid.add([rect(-160,-8,200,128),rect(-20,0,40,10),rect(128,0,30,50)],0)
        self.assertEqual(grid.hit(-128+32j),0)
        self.assertIsNone(grid.hit(1+5j))
        self.assertEqual(grid.hit(129+1j),0)
        self.assertIsNone(grid.hit(100+1j))
        grid.add([rect(128,0,30,50)],1)
        self.assertIsNone(grid.hit(129+1j))

    def test_both_sides_no_gap_borrowing_and_subdivision(self):
        grid = Grid()
        grid.add([rect(0,1,16,12)],0)
        grid.add([rect(0,-12,16,11)],1)
        grid.add([rect(32,-12,16,24)],2)
        blocks = [h.Block('U',400,20,55) for _ in range(3)]
        stats = Counter()
        h.add_sides(grid,blocks,0,0j,48+0j,48000,stats)
        self.assertEqual([b.sides[0] for b in blocks],[16000,16000,32000])
        self.assertEqual(stats['no_supported_block_mm'],32000)
        result = list(samples(0j,0+48.007j,48007))
        self.assertEqual(len(result),8)
        self.assertEqual(sum(w for p,w in result if p.real>0),48007)
        self.assertEqual(sum(w for p,w in result if p.real<0),48007)

    def test_original_seq_reverse_duplicate_and_gates(self):
        with closing(sqlite3.connect(':memory:')) as db:
            db.executescript(SCHEMA.read_text(encoding='utf-8'))
            db.executemany('INSERT INTO nodes(id,x64,y64) VALUES(?,?,?)',
                           [(1,64,0),(2,128,0),(3,192,0),(4,256,0)])
            db.executemany('INSERT INTO passage VALUES(?,?)',[(1,'blocked'),(3,'gate')])
            for wid,ids,access,dirs in [(11,[1,2,2,3,4],'private',2),(12,[4,3],'open',3)]:
                length = abs(ground(1,0)-ground(2,0)) * (3 if wid==11 else 1)
                db.execute('INSERT INTO ways VALUES(?,?,?,?,?,?,?,?,?,?,?,?)',
                           (wid,h.ROAD,'{}',3,1,access,dirs,'',len(ids),length,length,0))
                db.executemany('INSERT INTO way_nodes VALUES(?,?,?)',
                               [(wid,i,node) for i,node in enumerate(ids)])
            stats = dict(roads=defaultdict(Counter),sides=Counter())
            rows, gaps = h.roads(db,Grid(),[],stats)
            self.assertEqual([(r[0],r[1],r[4]) for r in rows],[(11,2,True),(11,3,True)])
            self.assertEqual(stats['roads'][h.ROAD]['duplicate_geometry'],1)
            self.assertEqual(len(gaps),2)


class Evidence(unittest.TestCase):
    def test_partition_mixed_access_and_rounding(self):
        # One block, public and gated frontages. No additional direction budget.
        b = h.Block('U',10000,17,53,{0:11000,1:22000,2:66000})
        rows = [(1,0,11000,h.ROAD,False),(2,0,22000,h.ROAD,True),(2,1,66000,h.ROAD,True)]
        reason, kept, rejected = h.evidence(b,rows)
        self.assertEqual((reason,rejected),('',0))
        units,pop = [0]*3,[0]*3
        h.distribute(b,kept,units,pop)
        self.assertEqual(sum(units),17*h.MICRO)
        self.assertEqual(sum(pop),53*h.MICRO)
        for i,k in enumerate((1,2,6)):
            self.assertLess(abs(units[i]-k*17*h.MICRO/9),1)
            self.assertLess(abs(pop[i]-k*53*h.MICRO/9),1)

    def test_access_and_risk_holds(self):
        self.assertTrue(h.way_rule({},'review',0))
        self.assertTrue(h.way_rule({'service':'driveway'},'private',3))
        self.assertTrue(h.way_rule({'name':'Hotel Entrance'},'open',3))
        self.assertTrue(h.way_rule({'amenity':'prison'},'open',3))
        self.assertFalse(h.way_rule({'private':'residents'},'private',1))
        for args in [('U',1000,0,1500),('U',10000,15,0),('U',2000,2,6),
                     ('U',10000,50,550),('U',10000,200,44),('R',510000,90,200),
                     ('U',5000000,3000,6100),('R',200000,10,24)]:
            self.assertTrue(h.block_rule(*args))
        self.assertFalse(h.block_rule('R',100000,15,26))

    def test_weak_needs_local_residential_frontage(self):
        for weak in h.OTHER:
            rows=[(1,0,100000,weak,True),(2,0,24000,h.ROAD,False)]
            b=h.Block('U',50000,11,34,{0:100000})
            self.assertEqual(h.evidence(b,rows)[0],'weak_only')
            b.sides[1]=24000
            self.assertEqual(h.evidence(b,rows),('',b.sides,0))
            b.ur='R'
            self.assertEqual(h.evidence(b,rows)[2],100000)
            b.ur='U'
            b.sides[1]=23999
            self.assertEqual(h.evidence(b,rows)[2],100000)
            b.sides[1]=1
            self.assertEqual(h.evidence(b,rows)[0],'thin_frontage')

    def test_broad_urban_safeguards(self):
        rows=[(i,0,700000,h.ROAD,False) for i in range(3)]+[(7,0,50000,'unclassified',False)]
        b=h.Block('U',2000000,500,1300,{0:700000,1:700000,2:700000,3:50000})
        self.assertFalse(h.block_rule(b.ur,b.area,b.hu,b.pop))
        self.assertEqual(h.evidence(b,rows)[::2],('',50000))
        b.sides[0]=65_000_000
        self.assertEqual(h.evidence(b,rows)[0],'broad_frontage_risk')
        del b.sides[0]
        self.assertEqual(h.evidence(b,rows)[0],'broad_frontage_risk')


class Join(unittest.TestCase):
    def test_span_gaps_and_unused_tail(self):
        # Synthetic sequence numbers, including gaps in road ownership.
        rows = h.HEADER + ''.join(f'1\t{j}\t{u}.000000\t{u}.500000\n'
                                  for j,u in enumerate([2,4,8,16,32]))
        blocks = [SimpleNamespace(way=1, seq=1, nodes=(0,1,2)),
                  SimpleNamespace(way=1, seq=4, nodes=(3,4)),
                  SimpleNamespace(way=2, seq=0, nodes=(0,1))]
        result = list(join_blocks(blocks, StringIO(rows)))
        self.assertEqual([w.matched for w in result], [2,1,0])
        self.assertEqual([w.units_micro for w in result], [12*h.MICRO,32*h.MICRO,0])
        self.assertEqual(result[0].population_micro, 13*h.MICRO)
        self.assertRaises(ValueError, list, join_blocks(blocks[:1]*2, StringIO(rows)))
        self.assertRaises(ValueError, list, join_blocks(blocks[:1], StringIO(rows+'x\n')))

    def test_zero_vs_missing_and_invalid_input(self):
        line = '1\t0\t0.000000\t0.000000\n'
        b = SimpleNamespace(way=1, seq=0, nodes=(0,1,2))
        weight, = join_blocks([b], StringIO(h.HEADER+line))
        self.assertEqual((weight.matched,weight.positive), (1,0))
        for bad in ('', h.HEADER+line*2, h.HEADER+line.replace('0.000000','nan'),
                    h.HEADER+line.replace('0.000000','-1.000000')):
            self.assertRaises(ValueError, list, read_rows(StringIO(bad)))


    def test_malformed_tail_cannot_mutate_graph(self):
        block = SimpleNamespace(way=1, seq=0, nodes=(0,1), units=5, population=9)
        with TemporaryDirectory() as folder:
            tsv = Path(folder)/'bad.tsv'
            tsv.write_text(h.HEADER+'1\t0\t1.000000\t2.000000\n2\t0\t0.000000\t0.000000\nbad\n')
            self.assertRaises(ValueError, attach, [block], tsv)
            self.assertEqual((block.units, block.population), (5,9))


def fixture(directory):
    """Synthesize a pair of adjacent polygons and a three-chord road."""
    database, source = directory/'road.db', directory/'blocks.zip'
    members = {suffix:BytesIO() for suffix in ('shp','shx','dbf')}
    with shapefile.Writer(shapeType=shapefile.POLYGON, **members) as writer:
        writer.field('STATEFP20', 'C', 2)
        for key, length in [('COUNTYFP20',3),('TRACTCE20',6),('BLOCKCE20',4),('GEOID20',15)]:
            writer.field(key, 'C', length)
        writer.field('UR20', 'C', 1)
        for key in ('ALAND20','HOUSING20','POP20'):
            writer.field(key, 'N', 12, 0)
        for i,(x,units,pop) in enumerate([(-20,12,31),(70,0,0)]):
            ring = rect(x,-40,90,80)
            writer.poly([[(p.real/90000-115.1728, p.imag/111000+36.1142) for p in ring]])
            parts = ('32','003','000000',f'{i:04d}')
            writer.record(*parts,''.join(parts),'U',7200,units,pop)
    with zipfile.ZipFile(source, 'x') as z:
        for suffix,data in members.items():
            z.writestr(h.STEM+'.'+suffix, data.getvalue())
    with closing(sqlite3.connect(database)) as db:
        db.executescript(SCHEMA.read_text(encoding='utf-8'))
        meta = dict(verified='1', stamp='synthetic', q=str(h.Q), valley=json.dumps(h.BOX), sha256=h.SHA)
        db.executemany('INSERT INTO meta VALUES(?,?)',meta.items())
        pts = [tuple(round(v*h.Q) for v in project(complex(x))) for x in (0,30,70,130)]
        for n,(x,y) in enumerate(pts,1):
            db.execute('INSERT INTO nodes(id,x64,y64) VALUES(?,?,?)',(n,x,y))
        db.execute("INSERT INTO passage VALUES(2,'gate')")
        length = sum(abs(b-a) for a,b in (clip(p,q) for p,q in zip(pts,pts[1:])))
        db.execute('INSERT INTO ways VALUES(?,?,?,?,?,?,?,?,?,?,?,?)',
                   (1,h.ROAD,'{}',3,1,'private',3,'',4,length,length,0))
        db.executemany('INSERT INTO way_nodes VALUES(?,?,?)',[(1,i,i+1) for i in range(4)])
        db.commit()
    return database,source


class Pipeline(unittest.TestCase):
    def test_reject_wrong_ledger_and_reused_paths(self):
        with TemporaryDirectory() as directory:
            root = Path(directory)
            database, source = fixture(root)
            out = root/'weights'
            self.assertRaises(ValueError, h.build, database, source, out, out)
            with closing(sqlite3.connect(database)) as db:
                db.execute("UPDATE meta SET value='0' WHERE key='verified'")
                db.commit()
            self.assertRaises(ValueError, h.build, database, source, out, root/'report')
            self.assertFalse(out.exists())

    def test_private_fixture_roundtrip(self):
        with TemporaryDirectory() as directory:
            root = Path(directory)
            database, source = fixture(root)
            tsv, report = root/'out.tsv', root/'report.json'
            stats = h.build(database,source,tsv,report)
            self.assertEqual(stats['output']['rows'],3)
            self.assertEqual(stats['output']['sha256'],h.digest(tsv))
            self.assertEqual(stats['blocks']['empty']['blocks'],1)
            self.assertEqual(stats['residential_zero_chords_side_mm']['empty'],
                             2*stats['roads'][h.ROAD]['unassigned_mm'])
            self.assertGreater(stats['roads'][h.ROAD]['unassigned_mm'],0)
            self.assertEqual(json.loads(report.read_text())['output']['rows'],3)
            block = SimpleNamespace(way=1,seq=0,nodes=range(4))
            w, = attach([block],tsv)
            self.assertEqual((w.matched,w.positive,block.units,block.population),(3,2,12,31))
            self.assertRaises(FileExistsError,h.build,database,source,tsv,report)
            h.build(database,source,root/'again.tsv',root/'again.json')
            self.assertEqual(tsv.read_bytes(),(root/'again.tsv').read_bytes())


if __name__ == '__main__':
    unittest.main()
