"""Run python -B test_gridyards.py with the project on PYTHONPATH.

No installed maps, downloads, checkout edits, temporary files or bakes.
"""

import io
import json
import unittest
from pathlib import Path
from unittest.mock import patch

import numpy as np
import shapely as sh
from rasterio.transform import Affine

if __package__:
    from . import gridyards as gy
else:
    import gridyards as gy


class Image:
    """Windowed, four-band TIFF stand-in. Values are indexed north to south."""

    crs = gy.rasterio.crs.CRS.from_epsg(3857)
    count = 4
    dtypes = ("uint8",) * 4

    def __init__(self, data, left):
        self.hwc = data
        self.height, self.width = data.shape[:2]
        self.bounds = (left, 0, left + self.width * 2, self.height * 2)
        self.transform = Affine(2, 0, left, 0, -2, self.height * 2)

    def read(self, *, window, masked):
        assert masked
        j, i = window.toslices()
        return np.ma.asarray(np.moveaxis(self.hwc[j, i], -1, 0))


def square(x, y):
    return f"Grid{x}_{y}", {
        "bounds": [x - 180, y - 180, x + 2180, y + 2180],
        "buildings": 100,
        "rows": {"osm": 10, "overture": 121},
    }


class Samples(unittest.TestCase):
    def test_uneven_join_and_class_equivalence(self):
        rng = np.random.default_rng(1226)
        pixels = rng.integers(1, 256, (20, 21, 4), dtype="u1")
        first = Image(pixels[:, :10], -40)
        second = Image(pixels[:, 10:], -20)
        east, north = np.meshgrid(np.arange(-37, -1, 2.0), np.arange(3.0, 39.0, 2.0))
        e, n = east.ravel(), north.ravel()
        dy, dx = np.mgrid[-1:2, -1:2].reshape(2, 9) * 2.0
        taps = np.zeros((9, len(e), 4), "u1")

        def collect(src):
            gy._collect(taps, src, e, n, dx, dy, np.arange(len(e)))

        collect(first)
        self.assertTrue((gy._classes(taps)[:, e == -21] == 0).all())
        collect(second)
        # A later overlapping source cannot take an already observed tap.
        collect(Image(np.full_like(pixels, 178), -40))
        expected = gy.spectrum.sample(
            pixels[:, :, :3], pixels[:, :, 3], e, n, dx, dy, -40, 0, 2.0
        )
        np.testing.assert_array_equal(gy._classes(taps), expected)

    def test_missing_border_zero_and_mask_do_not_clamp(self):
        p = np.ma.array(np.full((7, 7, 4), 120, "u1"), mask=False)
        p[3, 3, 1] = np.ma.masked
        p[5, 5, 3] = 0
        e = np.array([1.0, 7.0, 11.0, 3.0])
        n = np.array([1.0, 7.0, 3.0, 11.0])
        dy, dx = np.mgrid[-1:2, -1:2].reshape(2, 9) * 2.0
        taps = np.zeros((9, len(e), 4), "u1")
        gy._collect(taps, Image(p, 0), e, n, dx, dy, np.arange(len(e)))
        classes = gy._classes(taps)
        self.assertFalse(classes[:, :3].any())
        self.assertEqual(classes[8, 3], 9)
        self.assertEqual(classes[6, 3], 9)

    def test_registration_and_digests(self):
        src = Image(np.ones((5, 7, 4), "u1"), -14)
        row = {
            "key": "sample",
            "width": 7,
            "height": 5,
            **dict(zip(gy.BOUNDS, src.bounds, strict=True)),
        }
        gy._check(src, row)
        for attr, value in (
            ("count", 3),
            ("crs", None),
            ("transform", Affine(2, 0.5, -14, 0, -2, 10)),
        ):
            with patch.object(src, attr, value), self.assertRaises(ValueError):
                gy._check(src, row)
        with self.assertRaises(ValueError):
            gy._check(src, row | {"bottom": 1})
        with (
            patch.object(Path, "open", return_value=io.BytesIO(b"{}")),
            self.assertRaisesRegex(ValueError, "revision"),
        ):
            gy.eligible(".")


class Inventory(unittest.TestCase):
    def test_intersection_priority_and_stable_selection(self):
        west, a = square(670000, 3992000)
        mid, b = square(672000, 3992000)
        east, c = square(674000, 3992000)
        old = sh.box(670000, 3992000, 673000, 3994000)
        # Duplicate imagery cannot inflate the UTM area.
        imagery = [(None, None, sh.box(670000, 3992000, 676000, 3994000))] * 2
        plan = gy._plan({mid: b, west: a, east: c}, imagery, old)
        self.assertEqual(list(plan), [east, mid])
        self.assertEqual(plan[mid]["new_m2"], 2000000)
        self.assertEqual(plan[mid]["window"], (673000, 3992000, 674000, 3994000))
        self.assertEqual(plan[east]["new_m2"], 4000000)
        self.assertEqual(gy._select(plan, [mid, east]), [east, mid])
        for names in ([west], [mid, mid]):
            with self.assertRaises(ValueError):
                gy._select(plan, names)
        with self.assertRaises(ValueError):
            gy._origin(west, b)

    def test_half_open_owner_and_lifted_destinations(self):
        e = np.array([0.0, 100.0, 150.0, 1999.0, 2000.0])
        n = np.full(5, 20.0)
        old = sh.box(100, 0, 150, 100)
        np.testing.assert_array_equal(gy._owned(e, n, 0, 0, old), [1, 0, 0, 1, 0])
        np.testing.assert_array_equal(gy._owned(e, n, 2000, 0, old), [0, 0, 0, 0, 1])
        layer = gy.layers.Layer()
        layer.add([-3, -2], [-3, -3], 0x8B837B, 0, 214, 6)
        x, y = gy.ds.utm(-3, -3)
        kept = gy._protect_lift(
            layer.parts[0][0], sh.box(x - 0.2, y - 0.2, x + 0.2, y + 0.2)
        )
        self.assertEqual(len(kept), 1)
        self.assertEqual(int(kept["key"][0]) % 256, 254)


class TinyGrid:
    def __init__(self, name, spec):
        self.name = name
        self.origin = (4886, -5)
        self.shape = (10, 14)
        j, i = np.mgrid[1:9, 1:13]
        self.take = (j.ravel(), i.ravel())
        self.x = self.take[1] + self.origin[0]
        self.y = self.take[0] + self.origin[1]
        self.e, self.n = gy.ds.utm(self.x, self.y)

    def layout(self, root):
        self.roof = np.zeros(self.shape, "i4")
        self.size = np.array([0])
        for k in ("aisle", "lot", "reserved", "building", "road"):
            setattr(self, k, np.zeros(self.shape, bool))
        self.reserved[1, 1] = self.building[1, 2] = self.road[1, 3] = True

    def field(self, values):
        out = np.zeros(self.shape, values.dtype)
        out[self.take] = values
        return out

    def spectrum(self, root):
        return self.band


class Flat:
    @staticmethod
    def faces(x, y):
        out = np.zeros((len(x), 4), "u1")
        out[5, 0] = 8
        return out

    @staticmethod
    def kind(x, y):
        out = np.zeros_like(x)
        out[6] = 3
        return out

    @staticmethod
    def rise(x, y):
        out = np.zeros_like(x)
        out[7] = 6
        return out


def bands(geo, items):
    data = np.tile(
        np.array([60, 104, 68, 142, 9, 0, 0, 0, 9], "i2")[:, None], (1, len(geo.x))
    )
    data[:, 3] = 0
    data[5, 4] = 5
    return data


class Batch(unittest.TestCase):
    def setUp(self):
        self.name, spec = square(672000, 3992000)
        self.specs = {self.name: spec}
        self.start = gy.layers.Layer()
        self.start.add([4892, 4889], [0, 0], 0x4896BA, 0x112233, 211, 0)
        self.original = self.start.parts[0][0].copy()
        self.plan = {
            self.name: {
                "window": (673485, 3992395, 673525, 3992435),
                "city_m2": 800,
                "rim_m2": 800,
                "buildings": 100,
            }
        }
        self.catalog = (self.specs, sh.Polygon(), [], self.plan)
        self.enterContext(patch.object(gy, "_catalog", return_value=self.catalog))
        self.enterContext(patch.object(gy, "_Grid", TinyGrid))
        self.enterContext(patch.object(gy, "_measure", side_effect=bands))

    def test_shared_classifier_prior_keys_and_replay(self):
        self.assertTrue(gy.eligible(".")[self.name]["default"])
        result = gy.add(self.start, Flat(), ".")
        json.dumps(result)
        # 96 minus two priors and eight independently blocked addresses.
        self.assertEqual(result[self.name]["total"], 86)
        self.assertEqual(result[self.name]["city"], 40)
        self.assertEqual(result[self.name]["rim"], 46)
        self.assertTrue(
            all(
                (part["night"] == 0).all()
                for part in (self.start.parts[0][1], self.start.parts[1][0])
            )
        )
        np.testing.assert_array_equal(self.start.parts[0][0], self.original)
        again = gy.add(self.start, Flat(), ".", names=[self.name])
        self.assertEqual(again[self.name]["total"], 0)

    def test_independent_caps_keep_tile_whole(self):
        for caps in ((41, 46), (42, 45)):
            row = gy.add(self.start, Flat(), ".", names=[self.name], caps=caps)[
                self.name
            ]
            self.assertEqual((row["limited"], row["omitted"], row["total"]), (1, 86, 0))
            self.assertEqual(list(map(len, self.start.parts)), [1, 0])
        with self.assertRaises(ValueError):
            gy.add(self.start, Flat(), ".", caps=(gy.LIMIT + 1, 0))
        row = gy.add(self.start, Flat(), ".", names=[self.name], caps=(42, 46))[
            self.name
        ]
        self.assertEqual(row["total"], 86)

    def test_late_failure_is_atomic(self):
        other, spec = square(674000, 3992000)
        self.specs[other] = spec
        self.plan[other] = {"window": (674000, 3992395, 674100, 3992435)}
        original = gy._panel

        def fail(folder, name, *args):
            if name == other:
                raise ValueError("Damaged clip")
            return original(folder, name, *args)

        with (
            patch.object(gy, "_panel", side_effect=fail),
            self.assertRaisesRegex(ValueError, "clip"),
        ):
            gy.add(self.start, Flat(), ".", names=[self.name, other])
        self.assertEqual(list(map(len, self.start.parts)), [1, 0])
        np.testing.assert_array_equal(self.original, self.start.parts[0][0])


if __name__ == "__main__":
    unittest.main()
