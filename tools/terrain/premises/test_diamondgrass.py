"""Offline tests with synthetic samples. No assets, build or render required."""

import gzip
import hashlib
import io
import json
import unittest
from pathlib import Path
from types import SimpleNamespace
from unittest.mock import patch

import numpy as np
import shapely as sh

if __package__:
    from . import diamondgrass as d
else:
    import diamondgrass as d


def green(n):
    return np.repeat(np.array([[76, 111, 61, 202, 9, 0, 0, 0, 9]], "i2").T, n, axis=1)


class Diamonds(unittest.TestCase):
    def test_pitch_scope_and_exclusions(self):
        box = sh.box(0, 0, 80, 80)
        pitch = {"sport": "baseball", "leisure": "pitch"}
        for sp in d.SPORT:
            self.assertIsNone(d._skip(12, pitch | {"sport": sp}, box))
        for extra in (
            {"sport": "soccer"},
            {"sport": "baseball;multi"},
            {"leisure": "park"},
            {"leisure": "stadium"},
            {"surface": "artificial_turf"},
            {"covered": "yes"},
            {"surface": "clay"},
            {"surface": "dirt"},
        ):
            self.assertIsNotNone(d._skip(12, pitch | extra, box))
        for k in d.PROTECTED | d.MOJAVE:
            self.assertIsNotNone(d._skip(k, pitch, box))
        self.assertEqual(d._skip(12, pitch, sh.box(0, 0, 20, 30)), "outline")

    def test_collar_duplicates_and_source_pins(self):
        points = [[1990, 1010], [2020, 1010], [2000, 960], [1990, 1010]]
        line = (
            json.dumps([700, 2, {"sport": "softball", "leisure": "pitch"}, points])
            + "\n"
        ).encode()
        specs = {
            f"Grid{x}_0": {
                "bounds": [x - 180, -180, x + 2180, 2180],
                "buildings": 10,
                "rows": {"osm": 1, "overture": 1},
                "osm": hashlib.sha256(line).hexdigest(),
            }
            for x in [0, 2000]
        }
        with patch.object(gzip, "open", side_effect=lambda *a: io.BytesIO(line)):
            ways, owners = d._inventory(Path("."), specs)
            self.assertEqual(list(ways), [700])
            self.assertEqual(owners[700], "Grid0_0")
            specs["Grid2000_0"]["osm"] = "0" * 64
            with self.assertRaisesRegex(ValueError, "geometry"):
                d._inventory(Path("."), specs)

    def test_aerial_vetoes(self):
        a = green(9)
        a[:, 1] = (192, 119, 65, 142, 0, 0, 0, 9, 9)
        for i, (band, value) in enumerate(
            ((4, 6), (8, 7), (5, 1), (6, 1), (7, 1), (3, 0), (1, 70)), 2
        ):
            a[band, i] = value
        self.assertEqual(d._grass(a).tolist(), [True] + [False] * 8)
        self.assertFalse(d._grass(np.zeros((9, 1), "i2")).any())

    def test_fixed_clay_and_foreign_materials_survive(self):
        rgb = np.array(
            [
                (86, 128, 49),
                (185, 121, 80),
                (99, 135, 85),
                (232, 225, 214),
                (71, 73, 67),
            ],
            "u1",
        )
        self.assertEqual(d._stock(rgb).tolist(), [True, False, False, False, False])
        self.assertFalse(d._stock(rgb[1:], rim=True).any())

    def test_isolated_infield_and_holes(self):
        y, x = np.mgrid[:20, :20]
        mask = (y < 9) | ((x > 8) & (x < 12) & (y >= 14))
        mask[3, 2] = False
        result = d._broad(x.ravel(), y.ravel(), mask.ravel())
        np.testing.assert_array_equal(result, ((y < 9) & mask).ravel())

    def test_open_ground_respects_prior_roofs_and_city_mask(self):
        x, y = np.arange(8), np.zeros(8, int)
        prev = d.layers.Layer()
        prev.add(3, 0, 0xF1C148, 0x161120, 183, 0)
        rise = np.array([0, 0, 1, 0, 0, 0, 0, 0])
        survey = SimpleNamespace(rise=lambda a, b: rise)
        free = np.array([False] + [True] * 7)
        rgb = np.tile([86, 128, 49], (8, 1))
        rgb[6] = (185, 121, 80)
        roof = np.zeros((15, 8), int)
        roof[0, 5] = 1
        base = np.zeros_like(roof, dtype=bool)
        base[0, 4] = True
        with (
            patch.object(d.fieldnotes, "_city_free", return_value=free),
            patch.object(d, "_lots", return_value=(roof, base)),
            patch.object(d, "_city_rgb", return_value=rgb),
        ):
            ok = d._open(survey, d.yardlinks._index(prev), x, y)
        self.assertEqual(np.flatnonzero(ok).tolist(), [1, 7])

    def test_old_interiors_precede_coarse_samples(self):
        x, y = np.arange(3), np.ones(3)
        specs = [(Path("."), "fine", {}, sh.box(-1, 0, 1.4, 2))]
        with (
            patch.object(d.ds, "utm", return_value=(x, y)),
            patch.object(d, "spectrum", return_value=green(2)),
            patch.object(d.gy, "_measure", return_value=np.zeros((9, 1), "i2")),
        ):
            band, fine = d._sample(x, y, specs, [])
        self.assertEqual(fine.tolist(), [True, True, False])
        self.assertEqual(d._grass(band).tolist(), [True, True, False])

    def test_seam_and_atomic_budget(self):
        before, staged = d.layers.Layer(), d.layers.Layer()
        for x in [4892, 4893]:
            staged.add(x, 0, 0x567840, 0, 189, 0)
        staged.add(4894, 0, 0x567840, 0, 189, 0)
        with patch.object(d.gy, "LIMIT", 1), self.assertRaises(ValueError):
            d._publish(before, staged)
        self.assertEqual(before.parts, [[], []])
        staged.add(4894, 0, 0x567840, 0, 189, 0)
        with self.assertRaisesRegex(ValueError, "Overlapping"):
            d._publish(before, staged)
        self.assertEqual(before.parts, [[], []])

    def test_end_to_end_fence_clay_and_other_pitch(self):
        # Exercise both sheets on one synthetic pitch. An old infield, a
        # crossing sport, a prior and any point outside the fence must survive.
        x0 = 4882
        y, x = np.mgrid[0:21, x0 : x0 + 21]
        band = green(x.size)
        band[:, x.ravel() == x0 + 4] = np.array([[179, 123, 77, 140, 0, 0, 0, 9, 9]]).T
        cover = np.full(x.size, 4)
        cover[y.ravel() == 0] = 3
        other = sh.box(x0 + 11, 10, x0 + 15, 16)

        def sample(u, v, *args):
            return band[:, cover == 4], np.zeros(len(u), bool)

        def available(survey, runs, u, v):
            return (u != x0 + 8) | (v != 9)

        def run():
            staged = d.layers.Layer()
            row = {3: {}}
            with (
                patch.object(d, "_guards", return_value=other),
                patch.object(d.layers, "project", side_effect=lambda g: g),
                patch.object(
                    d.layers, "cells", return_value=(x.ravel(), y.ravel(), cover)
                ),
                patch.object(d, "_sample", side_effect=sample),
                patch.object(d, "_open", side_effect=available),
            ):
                d._tile(Path("."), "A", {}, {3: other}, [], [], None, [], staged, row)
            return staged, row[3]

        one, row = run()
        two, _ = run()
        self.assertEqual(row["status"], "corrected")
        for i in range(2):
            raw = one.parts[i][0]
            np.testing.assert_array_equal(raw, two.parts[i][0])
            self.assertTrue(np.all(raw["night"] == 0))
            self.assertTrue(np.all(raw["day"] >> 24 == 189))
            k = raw["key"]
            u = d.layers.LEFT + ((k >> 16) % 128 * 256 + k % 256).astype(int)
            v = d.layers.TOP + ((k >> 16) // 128 * 256 + k // 256 % 256).astype(int)
            self.assertFalse(
                np.any((u == x0 + 4) | (v == 0) | ((u == x0 + 8) & (v == 9)))
            )
            self.assertFalse(sh.intersects_xy(other, u, v).any())
            self.assertTrue(np.all(d.layers.city(u, v) == (i == 0)))
        band[:, 21:22] = 0
        short, row = run()
        self.assertEqual(row["status"], "short_aerial")
        self.assertEqual(short.parts, [[], []])


if __name__ == "__main__":
    unittest.main()
