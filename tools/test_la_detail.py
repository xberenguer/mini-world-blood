"""Local material masks, placement, ZIP layout and an unsigned ground test."""

import hashlib
from pathlib import Path
import re
import tempfile
import unittest
from unittest.mock import patch

import numpy as np

import archive_la_detail as pack
import la_detail as detail
import pack_la_grain as grain


class Grain(unittest.TestCase):
    def test_interpolation(self):
        # Positions 1/8..7/8 relative to the two sample centres, on
        # either side of the target cell. No edge repeats at a seam.
        v = np.array([0, 8, 16, 24], np.int32)
        self.assertEqual(grain.linear(v, 0).tolist(), [40,56,72,88,104,120,136,152])
        a = np.vstack((v, v+1))
        self.assertTrue(np.array_equal(grain.linear(a, 1)[0], grain.linear(v, 0)))

    def test_material_codes(self):
        # 0x8410 expands to RGB (132,130,132).
        baseline = np.full((3, 4), 0x8410, np.uint16)
        land = np.zeros_like(baseline)
        rgb = np.full((4, 8, 3), 131, np.uint8)
        rgb[0,:4] = [[4,5,6], [251,251,251], [60,95,62], [144,120,60]]
        rgb[1,0] = 253
        land[1,2] = 8 << 12
        q, n, missing = grain.classify(rgb, land, baseline)
        self.assertEqual((n, missing), (15, 1))
        self.assertEqual(q[0,:2].tolist(), [4,8])
        self.assertTrue(9 <= q[0,2] <= 12 and 13 <= q[0,3] <= 15)
        self.assertFalse(np.any(q[1:]) or np.any(q[:,4:]))
        with self.assertRaises(ValueError):
            grain.classify(rgb, land, baseline[:-1])

    def test_sign_and_range(self):
        # Two weak deviations followed by two strong ones, repeated
        # four times. No contrast can cross into the masked second patch.
        values = np.array([144,112,80,176,0,255,0,255], np.uint8)
        rgb = np.broadcast_to(values[None,:,None], (4,8,3))
        blocks, scales, active = detail.classify(rgb, np.array([[True,False]]))
        self.assertEqual(blocks, bytes([0xe4,0])*4)
        self.assertEqual((scales, active), (bytes([10]), 1))
        rgb = np.broadcast_to(values[::-1][None,:,None], (4,8,3))
        blocks, scales, active = detail.classify(rgb, np.array([[False,True]]))
        self.assertEqual((scales, active), (bytes([0xa0]), 1))
        self.assertEqual(blocks, bytes([0,0x1b])*4)

    def test_no_amplification(self):
        land = np.ones((1,2), bool)
        for v in (0, 129, 253):
            rgb = np.full((4, 8, 3), v, np.uint8)
            self.assertEqual(detail.classify(rgb, land), (bytes(8), bytes(1), 0))
        with self.assertRaises(ValueError):
            detail.classify(rgb.astype(float), land)
        with self.assertRaises(ValueError):
            detail.classify(rgb, land[:, :1])

    def test_geographic_index_and_blood_pins(self):
        tiles = list(detail.tiles())
        reviewed = detail.reviewed()
        self.assertEqual(len(tiles), 160)
        self.assertEqual(len(dict(tiles)), len(tiles))
        self.assertEqual(sum(int(v[4]) for v in reviewed.values()), 132970556)
        for i, (x, y, ids) in tiles:
            self.assertEqual((x,y), (320000+i%16*8000,3800000-i//16*8000))
            self.assertTrue(ids)
        self.assertFalse(set(reviewed) - set(dict(tiles)))
        source = (detail.HERE.parents[1]/"src/ladetailpins.blood").read_text()
        codes = [int(k,0) for k in re.findall(r"0x[0-9a-f]+|0", source.split("=[",1)[1])]
        self.assertEqual(len(codes), 192)
        self.assertEqual({k: f"{v:08x}" for k,v in enumerate(codes) if v},
                         {k: row[2] for k,row in reviewed.items()})

    def test_layout(self):
        expected = list(pack.records())
        self.assertEqual(len(expected), 150)
        self.assertEqual(sum(76+len(k)*2+n for k,n,_ in expected)+22, 766526506)
        self.assertEqual(sum(46+len(k) for k,_,_ in expected)+22, 9364)

    def test_approved_files_only(self):
        with tempfile.TemporaryDirectory() as temp:
            root = Path(temp)
            valid = root/"la-detail-24.bin"
            valid.write_bytes(b"classifications")
            (root/"personal.jpg").write_bytes(b"excluded")
            row = (valid.name, valid.stat().st_size, hashlib.sha256(valid.read_bytes()).hexdigest())
            with patch.object(pack, "records", return_value=[row]):
                zip1, zip2 = root/"a.zip", root/"b.zip"
                pack.archive(root,zip1)
                pack.archive(root,zip2)
                self.assertEqual(pack.check(zip1), pack.check(zip2))
                self.assertNotIn(b"personal.jpg",zip1.read_bytes())
                with self.assertRaises(ValueError):
                    pack.archive(root,zip1)
                valid.write_bytes(b"classificationS")
                with self.assertRaises(ValueError):
                    pack.archive(root,root/"bad.zip")
                self.assertFalse((root/"bad.zip").exists())


if __name__ == "__main__":
    unittest.main()
