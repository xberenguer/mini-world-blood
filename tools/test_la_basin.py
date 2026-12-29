"""Check the LA ground sources and encoding without the survey files."""
import hashlib
import json
from pathlib import Path
import tempfile
import unittest
from urllib.parse import parse_qs, urlparse

import la_basin_sources as inputs

try:
    import numpy as np
    import pack_la_basin as basin
except ImportError:
    basin = None


class SourceTest(unittest.TestCase):
    def test_extent_and_lock(self):
        pins = inputs.pins()
        self.assertEqual(len(pins),46)
        files = inputs.load_naip(Path("/tmp/region"))
        self.assertEqual(len(files),40)
        for path in files:
            coords = inputs.AIR.fullmatch(path.name)
            x, y = map(int,coords.groups())
            _, _, ids = pins[path.name]
            u = urlparse(inputs.source_url(path.name,ids))
            params = parse_qs(u.query)
            self.assertEqual(u.scheme,"https")
            self.assertEqual(params["bbox"],[f"{x},{y},{x+16000},{y+16000}"])
            self.assertEqual(params["size"],["2000,2000"])
            self.assertEqual(params["bboxSR"],params["imageSR"])
            self.assertEqual(params["imageSR"],["32611"])
            self.assertEqual(json.loads(params["mosaicRule"][0])["lockRasterIds"],list(ids))

    def test_no_implicit_network_or_unpinned_urls(self):
        with self.assertRaises(ValueError):
            inputs.source_url("other",())
        with tempfile.TemporaryDirectory() as folder:
            with self.assertRaisesRegex(ValueError,"Missing"):
                inputs.verify_naip(Path(folder))
            self.assertEqual(list(Path(folder).iterdir()),[])

    def test_only_exact_regular_files(self):
        with tempfile.TemporaryDirectory() as folder:
            p = Path(folder)/"sample"
            m = Path(folder)/"link"
            pin = (2,hashlib.sha256(b"ab").hexdigest(),())
            p.write_bytes(b"ab")
            inputs.verify(p,pin)
            m.symlink_to(p)
            with self.assertRaises(ValueError):
                inputs.verify(m,pin)
            p.write_bytes(b"ba")
            with self.assertRaisesRegex(ValueError,"revision"):
                inputs.retrieve(p,pin,True)
            self.assertEqual(p.read_bytes(),b"ba")


@unittest.skipIf(basin is None,"requires the geographic preparation dependencies")
class EncodingTest(unittest.TestCase):
    def test_negative_height_and_channel_order(self):
        self.assertEqual(basin.SIZE,58372868)
        z = np.array([[-1,0,2499]],dtype="<i2")
        kind = np.array([[1,8,5]],dtype="uint8")
        rgb = np.array([[[255,0,0],[0,255,0],[0,0,255]]],dtype="uint8")
        data = np.frombuffer(basin.ground(z,kind,rgb),dtype="<u2")
        self.assertEqual(data.tolist(),[0x103f,0x8040,5*4096+2563,0xf800,0x07e0,0x001f])

    def test_planar_mip_and_season_boundaries(self):
        fine = 2*2*4000*3000
        self.assertEqual(64+fine+fine//16,51000064)
        self.assertEqual(51000064+640*480*24+4,basin.SIZE)
        self.assertEqual((4032000-basin.NORTH)//200,17*64+32)
        self.assertEqual(4000*32,128000)
        self.assertEqual(3000*32,96000)


if __name__ == "__main__":
    unittest.main()
