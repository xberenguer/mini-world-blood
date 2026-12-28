"""Synthetic regressions for VLT1 augmentation. No real tiles or data services."""
from ast import literal_eval
from contextlib import redirect_stdout
import io
from pathlib import Path
import struct
import unittest
import numpy as np
import shapely as sh
if __package__:
    from . import block_survey as block, lots
else:
    import block_survey as block, lots


def encode(a, heights=None):
    with redirect_stdout(io.StringIO()):
        return lots.encode(a, heights)


def entry(shapes, heights, mapped, independent):
    return tuple(np.array(v,dtype=t) for v,t in zip(
        (shapes, heights, mapped, independent), (object,'u1',bool,bool)))


class CombinedFixture:
    def replace(self, module, key, value):
        self.addCleanup(setattr, module, key, getattr(module, key))
        setattr(module, key, value)

    def combine(self, old, groups, road):
        # Only extra, nonoverlapping candidates may reach these tiny surfaces.
        class Memory:
            def __getattr__(self, name):
                return getattr(np, name)

            def memmap(self, path, **kw):
                return np.zeros(60000 if path.name=='basin.bin' else 8195*14*4, 'u1')

        self.replace(block, 'np', Memory())
        self.replace(block.outer_source, 'groups', lambda _: iter(groups))
        self.replace(block, 'inventory', lambda obj: obj)
        self.replace(lots, 'road_conflicts', lambda _, a: np.asarray(road, bool))
        with redirect_stdout(io.StringIO()) as text:
            shapes, z = block.combine(Path('.'), None, np.asarray(old, object))
        return shapes, z, literal_eval(text.getvalue().strip())


class Survey(CombinedFixture, unittest.TestCase):
    def test_height_bounds_and_unchanged_seed(self):
        v = np.array([np.nan,np.inf,-1,0,2.49,2.5,9.5,40,40.01])
        self.assertEqual(block.observed(v).tolist(),[0,0,0,0,0,3,10,40,0])
        a = [sh.box(253,254,259,258)]
        original = encode(a)
        self.assertEqual(encode(a,[0]), original)
        tall = encode(a,[40])
        self.assertEqual(struct.unpack_from('<4s7I',tall),(b'VLT1',128,84,1,4,24,256,8))
        delta = [i for i,(u,v) in enumerate(zip(original,tall)) if u!=v]
        self.assertEqual(delta, [43044+4+i*8 for i in range(4)])
        self.assertTrue(all(tall[i]==40 for i in delta))
        for bad in ([2], [41], [-1], [3.0], [], [4,5]):
            with self.assertRaises(ValueError):
                encode(a,bad)

    def test_whole_outline_and_raised_inner_boundary(self):
        l,t,r,b = lots.OLD
        y = b+8
        old = [sh.box(l+10,y,l+14,b+38), sh.box(l+18,b+13,l+22,b+38)]
        high = [sh.box(p.bounds[0],b+14,p.bounds[2],b+38) for p in old]
        fresh = sh.box(12,16,15,19)
        self.assertEqual(block.visible(np.array(old+high)).tolist(),[False,False,True,True])
        shapes, h, summary = self.combine(old,[entry(high+[fresh],[40]*3,[True]*3,[True]*3)],[False])
        self.assertEqual(h.tolist(),[0,40,40])
        self.assertEqual(summary['matched heights'],1)
        self.assertTrue(sh.equals_exact(shapes[:2],old,0).all())
        # Decode the actual spans, including fallback elevations.
        data = encode(shapes,h)
        for i in range(43044,len(data),8):
            row = data[i+1]
            if data[i] in ((l+10)%256,(l+18)%256):
                self.assertGreaterEqual(row-(data[i+4]+1)//3,b%256)

    def test_water_buildings_and_vote(self):
        # One packet at y=16. One conflicting pixel is sufficient.
        base = 8256+10752*4
        raw = np.zeros(base+3152+192,'u1')
        struct.pack_into('<I',raw,8256,base)
        struct.pack_into('<HH',raw,base,0,1)
        raw[base+8+2*64]=1
        ridge = np.zeros((8195*12,4),'u1')
        boxes = np.array([sh.box(0,16,4,18)]*2)
        def result():
            ok,vote=block.clear_ground(raw,ridge,boxes,np.array([False,True]))
            return ok.tolist(),vote.tolist()
        self.assertEqual(result(),([False,True],[False,False]))
        ridge[8195*9+1,2]=4
        self.assertEqual(result(),([True,True],[True,True]))
        cells = raw[base+3152+2::3].reshape(8,8)
        for kind in (2,3):
            cells[1,3]=kind<<4
            self.assertEqual(result()[0],[False,False])
        cells[1,3]=0
        cells[0,:4]=5<<4
        self.assertEqual(result()[0],[False,False])
        cells[0,0]=0
        self.assertEqual(result()[0],[True,True])
        ridge[8195*9+1,2]=7
        self.assertEqual(result()[0],[False,False])

    def test_overlap_priority_counts_and_ground_union(self):
        a=sh.box(10,16,20,20)
        edge=sh.box(20,16,24,20)
        road=sh.box(25,16,29,20)
        sliver=sh.box(19.75,16,22,20)
        groups=[entry([sh.box(10,16,18,20),sliver,edge],[7,6,12],[False]*3,[True]*3),
                entry([a,road,edge,sh.box(30,16,34,20)],[9,5,0,3],
                      [True]*4,[True,True,True,False])]
        shapes,h,c=self.combine([a],groups,[False,True,False])
        self.assertEqual(h.tolist(),[9,0])
        self.assertTrue(sh.equals_exact(shapes,[a,edge],0).all())
        self.assertEqual(c,{'within limits':7,'no old overlap':4,'clear surface':3,
                            'outside pavement':2,'matched heights':1,'additional buildings':1,
                            'additional heights':0,'mapped outlines':1,'without 2021 vote':1})
        k,y,x,end=lots.spans(*sh.get_coordinates(shapes,return_index=True))
        _,px,py=lots.unpack(y,x,end)
        self.assertEqual(len(set(zip(px,py))),len(px))
        self.assertEqual(len(px),56)

    def test_inventory_rejection_and_land_vote_exception(self):
        # Synthetic WKB in the public outer grid, with nullable metadata.
        det=-.277079*.195327-.267761*.186376
        def inverse(xy):
            a,b=(xy+[lots.LEFT-830.8245,lots.TOP-513.8031]).T
            return np.column_stack(((-.195327*a+.267761*b)/det/90000-115.1728,
                                    (.186376*a+.277079*b)/det/111000+36.1142))
        def sample(box):
            return sh.to_wkb(sh.transform(box,inverse))
        polygon=sample(sh.box(100,100,108,108))
        def row(conf, height, mapped=False, **extra):
            source=dict(property='',license='ODbL-1.0',confidence=conf,
                        dataset='OpenStreetMap' if mapped else 'Microsoft ML Buildings')
            item=dict(geometry=polygon, sources=[source], is_underground=None,
                      has_parts=None,min_height=None,height=height)
            item['class']=None
            return dict(item,**extra)
        rows=[row(.899,8),row(.90,8),row(.95,0),row(.95,8),row(None,0,True),
              row(1,4,has_parts=True),row(1,4,is_underground=True),row(1,4,min_height=1),
              row(1,4,geometry=sample(sh.box(100,100,101,101)))]
        for v in ('construction','demolished','proposed','roof','shelter','ruins'):
            rows.append(row(1,4,True,**{'class':v}))
        def table(rows):
            if hasattr(block.outer_source.pa,'Table'):
                return block.outer_source.pa.Table.from_pylist(rows)
            return TinyTable(rows)
        g,h,manual,supported=block.inventory(table(rows))
        self.assertEqual(len(g),4)
        self.assertEqual(h.tolist(),[8,0,8,0])
        self.assertEqual(manual.tolist(),[False,False,False,True])
        self.assertEqual(supported.tolist(),[False,False,True,True])
        for key in ('dataset','license','property'):
            bad=row(.99,9)
            bad['sources'][0][key]='wrong'
            with self.assertRaisesRegex(ValueError,'provenance'):
                block.inventory(table([bad]))

    def test_original_and_final_digest_guards(self):
        shape=np.array([sh.box(50,50,54,54)])
        raw=encode(shape)
        # Wrong hash, right length. No paths are read or written.
        class NoOutput:
            def resolve(self):
                return self

            def is_relative_to(self, root):
                return False

            def open(self, mode):
                raise AssertionError('write before pin validation')

        self.replace(block,'SURVEY',[('synthetic',0,'')]*5+[('lots.bin',len(raw),'0'*64)])
        self.replace(lots,'ORIGINAL',block.SURVEY[5])
        self.replace(block,'HOMES',block.SURVEY[5])
        self.replace(lots,'checked',lambda *a: None)
        self.replace(lots,'outlines',lambda a: shape)
        self.replace(lots,'select',lambda folder, a: a)
        with redirect_stdout(io.StringIO()):
            with self.assertRaisesRegex(ValueError,'Original outlines'):
                block.baseline(Path('.'),None)
            self.replace(block,'baseline',lambda *a: shape)
            self.replace(block,'combine',lambda *a: (shape,[0]))
            with self.assertRaisesRegex(ValueError,'derived supplement'):
                block.build(None,None,None,NoOutput())


class TinyTable:
    """Used only by the no-Arrow runner."""
    def __init__(self, rows):
        self.rows=rows

    def __getitem__(self, name):
        return TinyColumn([q[name] for q in self.rows])

    def take(self, ids):
        return TinyTable([self.rows[i] for i in ids])


class TinyColumn(list):
    def to_numpy(self, zero_copy_only=False):
        return np.asarray(self)

    def fill_null(self, x):
        return TinyColumn([x if v is None else v for v in self])

    def to_pylist(self):
        return list(self)
