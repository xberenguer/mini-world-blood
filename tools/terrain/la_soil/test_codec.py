"""Isolated synthetic checks, no aerial/archive or renderer needed."""
from pathlib import Path
import tempfile
import unittest
import struct
import zlib
from tools.terrain.la_soil.codec import (H,W,HOLD,YARDS,SIZE,HEADER,LIGHT,TINT,bounds,in_box,trimmed,
                          pack_pairs,paint,rgb565,unpack565,material)
from tools.terrain.la_soil.png_rgb import decode
from tools.terrain.la_soil.pack import transfer, sources

TARGET = 'T-400000-3728000-16000-8.png'


def png_chunk(name,data):
    return struct.pack('>I',len(data))+name+data+struct.pack('>I',zlib.crc32(name+data))

class MaterialTests(unittest.TestCase):
    def test_header_and_layer_pins(self):
        self.assertEqual(struct.unpack('<16I',HEADER),(0x384d414c,96000064,32611,
            320000,3808000,16000,12000,8,4,1,32,2024,0x85436709,0x56d77174,1,0))
        self.assertEqual(64+((W*H-1)>>1),SIZE-1)
        self.assertEqual(pack_pairs(bytes([1,2,3,15,10,0])),b'\x21\xf3\x0a')
        with self.assertRaises(ValueError):pack_pairs(b'\x02')

    def test_axis_and_window_order(self):
        self.assertEqual(len({bounds(x) for x in sources.pins() if sources.AIR.fullmatch(x)}),40)
        self.assertEqual(bounds('T-320000-3792000-16000-8.png'),(0,0))
        self.assertEqual(bounds('T-432000-3712000-16000-8.png'),(14000,10000))
        self.assertEqual(bounds(TARGET),(10000,8000))
        with self.assertRaises(ValueError):bounds('T-400001-3728000-16000-8.png')
        for x in [HOLD,YARDS]: self.assertTrue(all(v%4==0 for v in x))
        self.assertEqual(YARDS,(4000,4000,10000,7000))
        self.assertFalse(in_box(10000,4000,YARDS))
        self.assertTrue(in_box(9999,6999,YARDS))
        self.assertFalse(in_box(4000,7000,YARDS))

    def test_hold_is_aligned_and_half_open(self):
        self.assertEqual(HOLD,(10000,8256,10640,8800))
        self.assertTrue(in_box(10000,8256,HOLD))
        self.assertTrue(in_box(10639,8799,HOLD))
        self.assertFalse(in_box(10640,8799,HOLD))
        self.assertFalse(in_box(10639,8800,HOLD))

    def test_png_preserves_transparent_missing_key(self):
        def png(block):
            return (b'\x89PNG\r\n\x1a\n'+png_chunk(b'IHDR',struct.pack('>IIBBBBB',4,4,8,2,0,0,0))
                    +png_chunk(b'tRNS',b'\x00\xfd'*3)
                    +png_chunk(b'IDAT',zlib.compress(b''.join(b'\0'+block[k:k+12] for k in range(0,48,12))))
                    +png_chunk(b'IEND',b''))
        with tempfile.TemporaryDirectory() as d:
            p=Path(d)/'tiny.png'
            sample=bytes([253]*6+[138,125,104]*14)
            p.write_bytes(png(sample))
            self.assertEqual(decode(p,4,4),sample)
            with self.assertRaises(ValueError):decode(p)
            self.assertEqual(trimmed(sample),rgb565(138,125,104))
            self.assertIsNone(trimmed(bytes([253]*9+[130,118,102]*13)))

    def test_baseline_roundtrip(self):
        for c in range(65536):
            self.assertEqual(rgb565(*unpack565(c)),c)
        sample=b''.join(bytes([i,255-i,127]) for i in range(16))
        self.assertEqual(trimmed(sample),rgb565(8,248,127))

    def test_neutral_dark_and_missing(self):
        for low in (0,75,130,253):
            for level in range(104):
                self.assertEqual(material(level,level,level,low),0)
            for rgb in [(253,253,253),(26,64,92),(88,98,78),(120,130,187)]:
                self.assertEqual(material(*rgb,low),0)
        self.assertEqual(material(213,213,213,213),0)
        self.assertEqual(material(204,204,204,142),3)

    def test_all_classes_reachable_and_tint_has_no_luma(self):
        for family,(dr,dg,db) in enumerate(TINT):
            self.assertEqual(dr+2*dg+db,0)
            for k,y in enumerate([120,146,162,184]):
                # Use each tested hue on a low frequency neutral background.
                sr,sg,sb=((0,0,0),(13,0,-13),(-10,10,-10),(6,6,-18))[family]
                code=material(y+sr,y+sg,y+sb,128)
                self.assertEqual(code,4*family+k)
                a,b,c=paint((128,128,128),code)
                self.assertEqual(a+2*b+c,512+4*LIGHT[k])
                self.assertLessEqual(max(abs(a-128),abs(b-128),abs(c-128)),26)
        self.assertEqual(paint((17,21,236),0),(17,21,236))
        self.assertEqual(paint((255,252,251),3),(255,255,255))

    def test_stride_never_wraps(self):
        # Dictionary-backed single-slot fake. No 96 MB fixture or output.
        class Row:
            def seek(self,k): self.k=k
            def write(self,b):
                self.last=self.k
                self.assertion(len(b)==1000)
        r=Row()
        r.assertion=self.assertTrue
        transfer(r,'T-432000-3712000-16000-8.png',bytes(2000000))
        self.assertEqual(r.last+1000,SIZE)
        with self.assertRaises(ValueError):transfer(r,TARGET,b'')

if __name__=='__main__':unittest.main()
