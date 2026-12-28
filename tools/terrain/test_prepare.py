"""Small offline checks. No imagery, service access or full terrain allocation."""
from datetime import date, timedelta
import hashlib
from pathlib import Path
import tempfile
import unittest
from unittest.mock import MagicMock, patch

import numpy as np

import climate
import observations
import pins
import prepare
import registration as reg
import relief
import sentinel


class Geometry(unittest.TestCase):
    def test_signed_sites_include_guard_and_match_climate(self):
        self.assertEqual(reg.RELIEF, (10755, 8195))
        self.assertEqual(reg.CLIMATE, (337, 513))
        rows = np.array([0, 1, 5377, 10753, 10754])
        lon, lat = reg.sites(rows)
        for actual, climate_grid in zip((lon, lat), reg.nodes()):
            np.testing.assert_array_equal(actual[1:-1, 1:-1:16], climate_grid[[0, 168, 336]])
        e, n = (lon + 115.1728) * 90000, (lat - 36.1142) * 111000
        np.testing.assert_allclose((830.8245 + .277079 * e - .267761 * n)[0, [0, -1]],
                                   [-18948, 13828], atol=1e-8, rtol=0)
        np.testing.assert_allclose((513.8031 - .186376 * e - .195327 * n)[:, 0],
                                   [-10754, -10752, 0, 10752, 10754], atol=1e-8, rtol=0)

    def test_grid_manifest(self):
        self.assertEqual(set(pins.DEM), {x[0] for x in relief.quadrants()})
        self.assertEqual(sum(h * w for _, _, _, (h, w) in relief.quadrants()), 11664 * 14472)
        self.assertEqual(set(pins.SENTINEL),
                         {k for group in sentinel.BOUNDS for k, _, _ in sentinel.windows(group)})
        self.assertEqual([len(list(sentinel.windows(g))) for g in ("shore", "survey")], [17, 50])
        self.assertEqual(sentinel.asset("QA", *sentinel.OBSERVATIONS["shore"][0], "SCL"),
                         sentinel.BASE + "/QA/2026/12/S2C_T11SQA_20261210T182952_L2A/SCL.tif")

    def test_spectral_masks_and_quantization(self):
        a = sentinel.indices(np.array([4, 6, 5]), np.array([2000, 2000, 100]),
                             np.array([1000] * 3), np.array([4000] * 3))
        b = sentinel.indices(np.array([3, 0, 6]), *([np.array([1200] * 3)] * 3))
        np.testing.assert_array_equal(sentinel.paired(a, b), [31 | (9 << 5) | (2 << 9), 0, 0])
        np.testing.assert_array_equal(sentinel.water(np.array([6, 6, 4, 3]), np.array([6, 5, 5, 3])),
                                      [1, 0, 2, 0])

    def test_lake_requires_nearby_water_and_low_ground(self):
        water = np.zeros((420, 460), "u1")
        water[:400, :400] = 1
        water[200, [409, 452]] = 1
        water[205, 410] = 2
        result = relief.shoreline(water)
        self.assertEqual(result[200, 409], 1)
        self.assertEqual(result[200, 452], 0)
        self.assertEqual(result[205, 410], 2)
        lon, lat = np.full(3, -114.8), np.full(3, 36.1)
        east, north = reg.UTM.transform(lon[0], lat[0])
        kind = np.array([4, 4, 7], "u1")
        z = np.array([4099, 4100, 3900])
        for flag, expected in ((1, [7, 4, 7]), (2, [5, 4, 5])):
            relief.lake_update(kind, z, lon, lat, np.array([[flag]]), east - 1, north + 1)
            np.testing.assert_array_equal(kind, expected)


class Seasons(unittest.TestCase):
    def test_granules_and_gaps(self):
        items = climate.selection()
        expected = {date(y, 1, 1) + timedelta(days=n) for y in climate.YEARS for n in range(0, 365, 16)}
        gaps = {date(2023, 2, 18), date(2024, 8, 12), date(2024, 12, 18)}
        gaps.update(date(2025, 7, 12) + timedelta(days=16 * i) for i in range(8))
        self.assertEqual(expected - set(items), gaps)
        self.assertEqual(len(items), 127)
        self.assertEqual(len(pins.ASSET_NAMES), 6)
        for key, name in pins.ASSET_NAMES.items():
            self.assertIn(key, items.values())
            self.assertEqual(key[:28], name[:28])
            self.assertTrue(observations.modis_url(key, "NDVI").endswith(f"/{name}_250m_16_days_NDVI.tif"))

    def test_reliability_and_reflectance(self):
        fields = observations.reduce_fields(np.array([0, -2000, 30, 20, 10001, 5]),
                                            np.array([0, 0, 1, 2, 0, 255]),
                                            np.array([0, 10001, 352, 8, 11, 6]))
        np.testing.assert_array_equal(fields["values"], [0, -2000, -3000, -3001, -3000, -3000])
        np.testing.assert_array_equal(fields["red"], [0, -3000, -3000, -3000, -3000, -3000])
        self.assertTrue(climate.season_window(date(2024, 12, 18), 1))
        curve = np.full((12, 1), -3000, "i2")
        curve[[11, 1], 0] = [1000, 2000]
        filled, count = climate.fill_circle(curve)
        self.assertEqual((filled[0, 0], count[0]), (1500, 2))

    def test_wire_format(self):
        days = list(climate.selection())
        h = np.array([[1600, 2000, 1000, 1500]], "i2")
        kind = np.array([[2, 0, 9, 4]], "u1")
        level = np.zeros(h.shape, "f4")
        samples = np.tile(np.array([3000, -3001, -3001, -3000], "i2"), (len(days), 1, 1))
        reds = np.tile(np.array([1600, -3000, -3000, -3000], "i2"), (6, 1, 1))
        out = climate.encode(h, kind, level, samples, reds, days)
        self.assertEqual(out.shape, (1, 4, 24))
        self.assertEqual(out[0, 0].tolist(), [64, 8, 34, 255, 0, 76] + [100] * 12 + [0] * 6)
        self.assertEqual(out[0, 1, 5:].tolist(), [0] + [40] * 12 + [255] * 6)
        self.assertEqual(out[0, 2, 18:].tolist(), [0] * 6)
        self.assertEqual(out[0, 3, 5], 0)

    def test_night_uses_the_median(self):
        levels = observations.radiance([np.full((264, 324), n, "f4") for n in (3, 8, 2, 5000, -1)])
        self.assertEqual(levels.shape, reg.CLIMATE)
        self.assertTrue((levels == 3).all())

    def test_public_links_are_not_redirected_or_logged(self):
        session = MagicMock()
        reply = session.get.return_value.__enter__.return_value
        reply.status_code = 200
        reply.json.return_value = {"href": "https://example.invalid/file?private=value"}
        with patch.object(observations.rio, "open") as remote:
            with self.assertRaises(ValueError) as caught:
                observations.read_band(session, next(iter(pins.MODIS)), "NDVI", None)
            self.assertNotIn("private", str(caught.exception))
            remote.assert_not_called()


class Files(unittest.TestCase):
    def test_atomic_no_replace(self):
        with tempfile.TemporaryDirectory() as d:
            path = Path(d) / "ridge.bin"
            with self.assertRaises(ValueError), reg.staged(path) as temp:
                temp.write_bytes(b"incomplete")
                reg.verify(temp, pins.OUTPUTS[path.name])
            self.assertEqual(list(Path(d).iterdir()), [])
            with self.assertRaises(FileExistsError), reg.staged(path) as temp:
                temp.write_bytes(b"one")
                path.write_bytes(b"two")
            self.assertEqual(path.read_bytes(), b"two")
            with self.assertRaises(ValueError):
                prepare.relief.build(Path(d))

    def test_malformed_or_replaced_inputs(self):
        with tempfile.TemporaryDirectory() as d:
            path = Path(d) / "test.npy"
            a = np.arange(8, dtype="<u2")
            pin = hashlib.sha256(a).hexdigest()
            reg.cache_array(path, (8,), "<u2", pin, lambda: a)
            np.testing.assert_array_equal(reg.read_array(path, (8,), "<u2", pin), a)
            for shape, digest in (((4, 2), pin), ((8,), "0" * 64)):
                with self.assertRaises(ValueError):
                    reg.read_array(path, shape, "<u2", digest)
            archive = path.with_suffix(".npz")
            day, item = next(iter(climate.selection().items()))
            np.savez_compressed(archive, values=a, id=item)
            with self.assertRaises(ValueError):
                climate.observation(archive, day, item)


if __name__ == "__main__":
    unittest.main()
