"""Synthetic QA for spatial registration, colour safety and packet handling."""
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch
from tools.terrain.la_soil import pack
from tools.terrain.la_soil.pack import crc32c, word_code
from tools.terrain.la_soil.codec import low_tile, rgb565, material, paint, W, HEADER
from tools.terrain.la_soil.pack import transfer

class Ramp:
    def __getitem__(self,i):
        y,x=divmod(i,4000)
        return rgb565(40+x%181,60+y%151,140)

class Check(unittest.TestCase):
    def test_crc_and_last_tap_convention(self):
        self.assertEqual(crc32c(b'123456789'),0xe3069283)
        b=HEADER+b'\xa4'+bytes(W//2-1)+b'\x8f'
        self.assertEqual([word_code(b,x,y) for y in range(2) for x in range(2)],[4,10,15,8])

    def test_cross_window_halo(self):
        # Edges sample the same 32 m anchor just inside and outside each
        # window. No one-sided clamp is allowed at an interior tile border.
        a=low_tile(Ramp(),0,0)
        b=low_tile(Ramp(),2000,0)
        c=low_tile(Ramp(),0,2000)
        self.assertEqual(a[0],a[1])
        self.assertTrue(all(row[0]==row[1] for row in a))
        self.assertEqual(a[-2:],c[:2])
        self.assertTrue(all(q[-2:]==r[:2] for q,r in zip(a,b)))

    def test_row_major_overwrite_is_reversible(self):
        class Rows:
            def __init__(self):self.mem={}
            def seek(self,p):self.p=p
            def write(self,row):self.mem[self.p]=row
            def read(self,_):return self.mem[self.p]
        r=Rows()
        name='T-400000-3728000-16000-8.png'
        body=b''.join(bytes([k%251])*1000 for k in range(2000))
        transfer(r,name,body)
        self.assertEqual(len(r.mem),2000)
        self.assertEqual(min(r.mem.keys()),64+(8000*W+10000)//2)
        self.assertEqual(transfer(r,name),body)

    def test_thresholds_for_neutral_samples_and_bright_residual(self):
        self.assertEqual(material(141,141,141,10),0)
        self.assertEqual(material(142,142,142,131),0)
        self.assertEqual(material(142,142,142,130),1)
        self.assertEqual(material(157,157,157,134),2)
        self.assertEqual(material(178,178,178,142),3)
        for low in (45,110,190):
            for r in range(0,255,11):
                for g in range(0,255,11):
                    for b in range(0,255,11):
                        code=material(r,g,b,low)
                        if (r+2*g+b)<416:self.assertEqual(code,0)
                        self.assertTrue(0<=code<=15)
                        x,y,z=paint((low,low,low),code)
                        self.assertGreaterEqual(x+2*y+z,4*low)


    def test_protect_existing_file_and_reject_wrong_size(self):
        with tempfile.TemporaryDirectory() as folder:
            scene = Path(folder)
            out = scene / 'la-materials.bin'
            out.write_bytes(b'LAM8')
            with self.assertRaises(FileExistsError):
                pack.build(out, scene, scene)
            with self.assertRaises(ValueError):
                pack.verify(out, scene)
            self.assertEqual(out.read_bytes(), b'LAM8')

    def test_all_four_water_rows_and_both_exclusions(self):
        # One 32 m parent, followed by miniature yard and hold masks.
        plane = bytearray(64 + 4 * W // 2)
        water = [8 << 12]
        with patch.object(pack, 'YARDS', (4, 0, 8, 4)), patch.object(pack, 'HOLD', (8, 0, 12, 4)):
            self.assertEqual(pack.enforce_holes(plane, water), 16)
            for row in range(4):
                for col in range(6):
                    i = 64 + row * W // 2 + col
                    plane[i] = 0x10
                    with self.assertRaises(ValueError):
                        pack.enforce_holes(plane, water)
                    plane[i] = 0


if __name__ == '__main__':
    unittest.main()
