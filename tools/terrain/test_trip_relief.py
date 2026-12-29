"""Network-free controls for TRH1 sample locations, packing and pinned ranges."""
from dataclasses import replace
import hashlib
from io import BytesIO
from pathlib import Path
import struct
import tempfile
import unittest
from unittest.mock import patch

import numpy as np
from rasterio.transform import from_origin

if __package__:
    from . import check_trip_relief as verify, trip_relief as prep
else:
    import check_trip_relief as verify
    import trip_relief as prep


class HeightTests(unittest.TestCase):
    def test_signed_extrema_and_last_address(self):
        h = np.full((2, 64, 64), 900, dtype=np.int16)
        h[0, 3, 1] = 1155
        h[1] = 4000
        h[1, -1, -1] = 3997
        data = prep.encode(h)
        self.assertEqual(data[:4], b"TRH1")
        self.assertEqual(struct.unpack_from("<H", data, 64)[0], 1028)
        self.assertEqual(data[64+1024], 128)
        self.assertEqual(data[64+1024+3*64+1], 127)
        self.assertEqual(struct.unpack_from("<H", data, 64+5120+1022)[0], 3999)
        self.assertEqual(data[-1], 254)
        blocks = np.frombuffer(data, "u1", offset=64).reshape(2, -1)
        np.testing.assert_array_equal(verify.decode(blocks), h)
        blocks[0, 1024+3*64+1] = 124
        with self.assertRaises(ValueError):
            verify.decode(blocks)

    def test_refuse_clipping_or_missing_heights(self):
        h = np.full((1, 64, 64), 1000, dtype=np.int16)
        for bad in (0, -1, 1256, 12000):
            h[0, 3, 1] = bad
            with self.assertRaises(ValueError):
                prep.encode(h)
        with self.assertRaises(ValueError):
            prep.encode(h[:, :63])

    def test_xy_order_across_neighbors_and_batch(self):
        y, x = np.indices((64, 64))
        h = 500 + x + y*2 + np.arange(129)[:, None, None]*64
        data = prep.encode(h)
        blocks = np.frombuffer(data, "u1", offset=64).reshape(129, -1)
        decoded = verify.decode(blocks)
        np.testing.assert_array_equal(decoded, h)
        self.assertTrue((decoded[1:, :, 0]-decoded[:-1, :, -1] == 1).all())

    def test_geographic_half_pixel_and_no_clamping(self):
        class Raster:
            transform = from_origin(10, 14, 1, 1)
            width = height = 3
            values = np.array([[110, 112, 114], [130, 132, 134], [150, 152, 154]], dtype="f4")

            def read(self, band, window):
                rows, columns = window.toslices()
                return self.values[rows, columns]

        ds = Raster()
        lon = np.array([10.5, 11, 11.75])
        lat = np.array([13.5, 13, 12.25])
        np.testing.assert_array_equal(prep.interpolate(ds, lon, lat), [440, 484, 550])
        with self.assertRaises(ValueError):
            prep.interpolate(ds, lon-1, lat)
        ds.values[1, 1] = -999999
        with self.assertRaises(ValueError):
            prep.interpolate(ds, lon, lat)

    def test_ground_ties(self):
        records = np.array([[12, 2, 51], [7, 1.5, 50], [12, 1, 54], [7, 1.5, 49]])
        np.testing.assert_array_equal(verify.nearest(records), [[7, 1.5, 49], [12, 1, 54]])


class RangeTests(unittest.TestCase):
    def test_inventory(self):
        pins = prep.pins()
        self.assertEqual(set(pins), set(verify.PROJECTS))
        parts = [part for rows in pins.values() for part in rows]
        self.assertEqual(sum(part.size for part in parts), 137556547)
        for key, rows in pins.items():
            self.assertEqual(rows[0].date, "20250916" if key == "n35w119" else "20260610")

    def test_no_full_download_or_range_substitution(self):
        sample = b"test"
        pin = prep.Part("n35w119-4-4.lzw", "20250916", 100, 30, 4,
                        hashlib.sha256(sample).hexdigest())

        def fetch(status=206, span="bytes 30-33/100", data=sample):
            response = BytesIO(data)
            response.status = status
            response.headers = {"Content-Range": span}
            with patch.object(prep, "urlopen", return_value=response) as read:
                payload = prep.retrieve(pin)
                request = read.call_args.args[0]
                self.assertEqual(request.get_header("Range"), "bytes=30-33")
                self.assertTrue(request.full_url.endswith("n35w119/USGS_13_n35w119_20250916.tif"))
                return payload

        self.assertEqual(fetch(), sample)
        for change in (dict(status=200), dict(span="bytes 30-33/101"), dict(data=b"fail"),
                       dict(data=b"tes"), dict(data=b"test!")):
            with self.assertRaises(ValueError):
                fetch(**change)

    def test_existing_inputs_are_never_replaced(self):
        with tempfile.TemporaryDirectory() as root:
            folder = Path(root)
            pin = prep.pins()["n35w117"][0]
            file = folder / pin.name
            file.write_bytes(b"123")
            link = folder / "alias"
            link.symlink_to(file)
            alias = replace(pin, name="alias", size=3, sha=hashlib.sha256(b"123").hexdigest())
            with patch.object(prep, "urlopen") as fetch:
                for part in (pin, alias):
                    with self.assertRaises(ValueError):
                        prep.download(folder, part)
                fetch.assert_not_called()
            self.assertEqual(file.read_bytes(), b"123")
            self.assertTrue(link.is_symlink())
        with self.assertRaises(ValueError):
            prep.outside(prep.MANIFEST)


if __name__ == "__main__":
    unittest.main()
