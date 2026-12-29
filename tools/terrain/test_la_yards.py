"""Exercise quadrant orientation, shadow rejection and registration independently."""
import hashlib
from pathlib import Path
import tempfile
import unittest
from urllib.parse import parse_qs, urlparse

import numpy as np
import rasterio
from rasterio.transform import from_origin

if __package__:
    from . import la_yards as pack, la_yard_sources as windows
else:
    import la_yards as pack
    import la_yard_sources as windows


class Land(unittest.TestCase):
    def test_bright_parking_road_shadow_and_pale_roof(self):
        rgb = np.repeat(np.array([[49, 98, 115, 160, 196]], dtype=np.uint8)[..., None], 3, axis=2)
        nir = np.array([[55, 92, 110, 158, 190]], np.uint8)
        self.assertEqual(pack.surface(rgb, nir).tolist(), [[1, 1, 2, 3, 4]])

    def test_no_water_guess_from_blue_and_no_data(self):
        rgb = np.array([[[253, 253, 253], [72, 110, 150], [10, 22, 40]]], np.uint8)
        nir = np.array([[253, 79, 4]], np.uint8)
        self.assertEqual(pack.surface(rgb, nir).tolist(), [[0, 1, 0]])

    def test_infrared_moves_the_same_visible_patch_between_materials(self):
        rgb = np.array([[[100, 110, 93]] * 5], np.uint8)
        nir = np.array([[110, 122, 150, 185, 236]], np.uint8)
        self.assertEqual(pack.surface(rgb, nir).tolist(), [[1, 7, 8, 9, 10]])
        with self.assertRaises(ValueError):
            pack.surface(rgb, nir[:, 1:])

    def test_crown_votes_keep_direction_and_threshold(self):
        a = np.zeros((16, 16), np.uint8)
        a[:1, :4] = a[:1, 12:16] = a[12:13, :4] = a[12:13, 12:16] = 1
        a[5, 5:8] = 1
        self.assertEqual(pack.crowns(a).tolist(), [[1, 2], [4, 8]])
        a[5, 4] = 1
        self.assertEqual(pack.crowns(a)[0, 0], 9)
        self.assertEqual(pack.crowns(np.ones((8, 8), np.uint8))[0, 0], 15)
        for bad in (a[:, 1:], a * 2, a.astype(np.int16)):
            with self.assertRaises(ValueError):
                pack.crowns(bad)

    def test_affine_checks_the_full_survey_not_just_the_box(self):
        with tempfile.TemporaryDirectory() as d:
            path = Path(d) / "survey.tif"
            with rasterio.open(path, "w", driver="GTiff", count=1, width=4000, height=4000,
                               transform=from_origin(352000, 3756000, 1, 1), crs="EPSG:32611",
                               compress="lzw", dtype="uint8") as out:
                out.write(np.zeros((1, 4000, 4000), np.uint8))
            self.assertEqual(pack.read_canopy(path, 352000, 3752000).shape, (500, 500))
            with self.assertRaises(ValueError):
                pack.read_canopy(path, 352001, 3752000)

    def test_even_and_odd_samples_round_trip_in_both_planes(self):
        cells = np.zeros((pack.HEIGHT, pack.WIDTH), np.uint8)
        cells[0, :2] = (0x53, 0x8a)
        cells[-1, -2:] = (0x41, 0x12)
        data = pack.encode(cells)
        self.assertEqual(len(data), pack.SIZE)
        half = (pack.SIZE - 64)//2
        self.assertEqual(data[64], 0xa3)
        self.assertEqual(data[64+half], 0x85)
        self.assertEqual(data[63+half], 0x21)
        self.assertEqual(data[-1], 0x14)
        cells[0, 0] = 0xff
        with self.assertRaises(ValueError):
            pack.encode(cells)


class Inputs(unittest.TestCase):
    def test_public_endpoints_and_grid(self):
        rows = dict(windows.sources())
        self.assertEqual(len(rows), 78)
        for name, url in rows.items():
            spot = urlparse(url)
            values = parse_qs(spot.query)
            self.assertEqual(spot.scheme, "https")
            self.assertEqual(values["imageSR"], ["32611"])
            self.assertEqual(values["bboxSR"], ["32611"])
            if name.startswith("PW-"):
                self.assertEqual(spot.netloc, "image.gis.lacounty.gov")
                self.assertEqual(values["size"], ["4000,4000"])
                self.assertEqual(values["interpolation"], ["RSP_NearestNeighbor"])
            else:
                self.assertEqual(spot.netloc, "apps.geo.fpac.usda.gov")
                self.assertEqual(values["bandIds"], ["3"])
                self.assertEqual(values["size"], ["2000,2000"])

    def test_manifest_cannot_hide_a_gap_or_duplicate(self):
        keys = list(dict(windows.sources()))
        digest = hashlib.sha256(b"point").hexdigest()
        with tempfile.TemporaryDirectory() as d:
            p = Path(d) / "manifest"
            rows = [f"{key} 5 {digest}\n" for key in keys]
            p.write_text("".join(rows))
            self.assertEqual(len(windows.pins(p)), len(keys))
            for bad in (rows[1:], rows + rows[:1], rows + ["../other 5 " + digest]):
                p.write_text("".join(bad))
                with self.assertRaises(ValueError):
                    windows.pins(p)


if __name__ == "__main__":
    unittest.main()
