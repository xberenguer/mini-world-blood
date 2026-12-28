"""Small synthetic fixtures only. No survey rows or output files."""
from pathlib import Path
import sys, unittest
sys.path.insert(0,str(Path(__file__).resolve().parent))
import rim_lights as r

def source(agency='CLV',gap='3.000',axis='6.350',**extra):
    return dict(jurisdiction=agency, rank='1', highway='residential', x64='-512001',y64='-123456',
                model_width_m='6.7',axis_m=axis,beyond_edge_m=gap,second_way_axis_m='>24') | extra

def bad_field(data, st, addr, val):
    copy=bytearray(data)
    st.pack_into(copy,addr,val)
    r.WORD.pack_into(copy,len(copy)-4,r.crc32c(copy[:-4]))
    return bytes(copy)

class Lamps(unittest.TestCase):
    def setUp(self):
        self.x,self.y=-8192*64,-2048*64
        x,y=self.x,self.y
        self.pts=[(x-1,y-1,r.CLV|r.TIGHT),(x,y,0),(x+180,y+50,r.LOCAL),
                  (x+84,y+10,r.CLV|r.LOCAL),(x+260,y+90,r.CLV)]
        self.data=r.encode(self.pts)

    def test_layout(self):
        self.assertEqual((r.HEADER.size,r.START,r.SIZE),(64,1828,31704))
        self.assertEqual(r.crc32c(b'123456789'),0xe3069283)
        self.assertEqual(r.WORD.unpack_from(self.data)[0],0x31504c56)
        self.assertEqual(r.validate(self.data,pinned=False),(4,1))
        with self.assertRaises(ValueError):r.validate(self.data)
        self.assertEqual(r.encode(reversed(self.pts)),self.data)
        self.assertEqual(list(r.query(self.data,(-9999999,-9999999,9999999,9999999))),
                         [self.pts[i] for i in (0,1,3,2,4)])
        self.assertEqual(r.WORD.unpack_from(self.data,r.START)[0],0x5fffffff)

    def test_viewports(self):
        x,y=self.x,self.y
        for box in [(x,y,x+1,y+1),(x-10,y-10,x,y),(x,y,x+180,y+50),(x-2,y-2,x+181,y+51),
                    (x,y,x,y+1),(x,y,x+22000,y-1),(-2000000,-2000000,-1000000,-1000000),
                    (2000000,2000000,2000001,2000001)]:
            l,t,h,b=box
            expect=[p for p in self.pts if l<=p[0]<h and t<=p[1]<b]
            self.assertCountEqual(r.query(self.data,box),expect)
        for px in (-16385,-16384,-16383):
            box=px*32,-4097*32,(px+2560)*32,(-4097+1664)*32
            expect=[(u,v,f) for u,v,f in self.pts if 0<=u-32*px<81920 and 0<=v+4097*32<53248]
            self.assertCountEqual(r.query(self.data,box),expect)

    def test_masks(self):
        self.assertEqual(r.lamp(source())[2],r.CLV|r.LOCAL|r.TIGHT)
        self.assertEqual(r.lamp(source('CNTY'))[2],r.LOCAL)
        self.assertEqual(r.lamp(source(gap='4.000',axis='7.350'))[2],r.CLV|r.LOCAL)
        self.assertEqual(r.lamp(source(gap='0.000',axis='3.350'))[2],r.CLV|r.LOCAL)
        self.assertEqual(r.lamp(source(rank='4',highway='secondary'))[2],r.CLV|r.TIGHT)
        for q in (source('PVT'),source(highway='service'),source(gap='6.001',axis='9.351'),
                  source(second_way_axis_m='7.000'),source(axis='nan')):
            with self.assertRaises(ValueError):r.lamp(q)

    def test_no_crossing_old_city(self):
        y=-1700*64
        self.assertTrue(r.exterior(-5000*64,y))
        for x,y in ((-6245*64,0),(-6000*64,-1666*64),(0,0),(-8960*64-1,-2200*64),(-8800*64,-3584*64-1)):
            with self.assertRaises(ValueError):r.encode([(x,y,r.CLV)])
        for pts in ([],self.pts*2,self.pts+[(self.x+1,self.y+1,r.CLV)],[(self.x,self.y,r.TIGHT)]):
            with self.assertRaises(ValueError):r.encode(pts)

    def test_bad_data(self):
        data=self.data
        for invalid in (data[:60],data[:-1],data+b'0',data[:-4]+bytes(4)):
            with self.assertRaises(ValueError):r.validate(invalid,pinned=False)
        for st,at,value in [(r.WORD,8,1),(r.WORD,12,1),(r.WORD,48,1),(r.WORD,60,0),
                            (r.HALF,64,1),(r.HALF,66,65535),(r.HALF,1824,1),(r.HALF,1826,1),
                            (r.WORD,r.START,1<<31),(r.WORD,r.START+4,r.TIGHT),
                            (r.WORD,r.START+8,0),(r.WORD,r.START+8,1)]:
            with self.assertRaises(ValueError):r.validate(bad_field(data,st,at,value),pinned=False)

if __name__=='__main__':unittest.main(verbosity=2)
