"""Small in-memory district checks. No plate, survey archive or bake required."""

import io
import json
import unittest
from contextlib import ExitStack
from pathlib import Path
from unittest.mock import patch

import numpy as np

from tools.terrain.premises.layers import Layer, tile

if __package__:
    from . import yardlinks as yl
else:
    import yardlinks as yl


class Panel:
    """Two overlapping sheets across the city/rim seam and a tile row."""

    def __init__(self, name, spec):
        self.name, self.spec = name, spec
        self.origin = 4887, -4
        self.shape = 8, 12
        self.take = np.nonzero(np.ones(self.shape, bool))
        j, i = self.take
        self.x, self.y = i + 4887, j - 4
        self.edge = np.full(len(i), 90.0)
        self.visible = self.edge > 3

    def layout(self, root):
        self.root = root
        self.roof = np.zeros(self.shape, "i4")
        self.size = np.array([0])
        self.aisle = np.ones(self.shape, bool)
        self.lot = np.zeros(self.shape, bool)
        self.building = np.zeros(self.shape, bool)
        self.reserved = np.zeros(self.shape, bool)
        self.reserved[0, 4] = True
        self.road = np.zeros(self.shape, bool)
        self.road[0, 1] = True

    def spectrum(self, root):
        if self.root != root or self.spec == "damaged":
            raise ValueError("Wrong district revision")
        # Two green returns pass the small-yard filter but not the older
        # three-return clump. A neutral slab satisfies both classifiers.
        values = (
            [60, 104, 68, 142, 2, 0, 0, 0, 8]
            if self.spec == "yard"
            else [116, 113, 110, 94, 0, 0, 5, 0, 9]
        )
        return np.tile(np.array(values, "i2")[:, None], (1, len(self.x)))

    def field(self, values):
        return values.reshape(self.shape)


class Flat:
    @staticmethod
    def rise(x, y):
        return np.zeros_like(x)

    kind = rise

    @staticmethod
    def faces(x, y):
        return np.zeros((len(x), 4), "u1")


class YardLinks(unittest.TestCase):
    def sheets(self, specs):
        stack = ExitStack()
        self.addCleanup(stack.close)
        for obj, name, value in (
            (yl.districts, "REGIONS", ("first",)),
            (yl.districts, "EXTRA", ("later",)),
            (yl.districtsurvey, "panels", lambda root: specs),
            (yl.districtsurvey, "Geometry", Panel),
        ):
            stack.enter_context(patch.object(obj, name, value))

    def test_real_surface_yards_preserve_pools_and_first_owner_on_replay(self):
        self.sheets({"later": "slab", "first": "yard"})
        layer = Layer()
        layer.add(np.array([4892, 4893]), np.zeros(2, "i4"), 0x418BAD, 0, 210, 0)
        old = [parts[0].copy() for parts in layer.parts]
        result = yl.add(layer, Flat(), Path("."))
        self.assertEqual(list(result), ["first", "later"])
        self.assertEqual(result["first"]["yard_candidates"], 92)
        self.assertEqual(result["first"]["grade"], 0)
        self.assertEqual(result["first"]["city"], 45)
        self.assertEqual(result["first"]["rim"], 47)
        self.assertEqual(result["later"]["total"], 0)
        json.dumps(result)
        again = yl.add(layer, Flat(), Path("."))
        self.assertTrue(all(row["total"] == 0 for row in again.values()))
        for parts, pool in zip(layer.parts, old, strict=True):
            self.assertEqual(len(parts), 2)
            np.testing.assert_array_equal(parts[0], pool)
            self.assertFalse(np.isin(parts[1]["key"], pool["key"]).any())
            self.assertTrue((parts[1]["night"] == 0).all())

    def test_duplicate_receivers_keep_the_shared_classifier_winner(self):
        self.sheets({"first": "slab", "later": "yard"})
        layer = Layer()
        report = yl.add(layer, Flat(), Path("."))
        self.assertEqual(report["first"]["yard_candidates"], 94)
        self.assertEqual(report["first"]["grade"], 94)
        self.assertEqual(report["first"]["total"], 94)
        cells = np.concatenate([part for parts in layer.parts for part in parts])
        self.assertEqual(len(np.unique(cells["key"])), 94)
        self.assertTrue((cells["day"] >> 24 == 219).all())

    def test_unsorted_previous_labels_and_lift_across_tile_row(self):
        layer = Layer()
        x, y = np.array([4892, 4890, 4888]), np.array([2, -6, 0])
        layer.add(x, y, 0x86543A, 0, 201, 6)
        saved = layer.parts[0][0].copy()
        geo = Panel("first", "yard")
        geo.origin = 4887, 0
        keys = yl._window(yl._index(layer), geo)
        self.assertTrue(yl.districts.taken(keys, x, y).all())
        lifted = tile(4890, -6) * 65536 + 250 * 256 + 4890 % 256
        self.assertIn(lifted, keys)
        np.testing.assert_array_equal(saved, layer.parts[0][0])

    def test_late_bad_survey_cannot_publish_any_section(self):
        self.sheets({"first": "yard", "later": "damaged"})
        layer = Layer()
        with self.assertRaisesRegex(ValueError, "revision"):
            yl.add(layer, Flat(), Path("."))
        self.assertEqual(layer.parts, [[], []])

    def test_projected_collision_guard_preserves_an_earlier_pool(self):
        x, y = np.array([-1, -2]), np.array([-1, -1])
        old = Layer()
        old.add(x[:1], y[:1], 0x307F93, 0x172A31, 191, 0)
        incoming = Layer()
        incoming.add(x, y, 0xA68D70, 0, 185, 0)
        incoming.add(x, y, 0x82705A, 0, 210, 6)
        keys = old.parts[0][0]["key"]
        kept = yl._receivers(incoming.parts[0], keys)
        self.assertEqual(len(kept), 1)
        self.assertNotIn(kept["key"][0], keys)
        self.assertEqual(kept["night"][0] >> 24, 6)
        self.assertEqual(kept["day"][0] & 0xFFFFFF, 0x82705A)
        self.assertEqual(old.parts[0][0]["night"][0], 0x172A31)

    def test_unexpected_or_repeated_labels_fail_before_layout(self):
        self.sheets({"first": "yard", "unknown": "yard"})
        with self.assertRaisesRegex(ValueError, "label"):
            yl._panels(Path("."))
        with (
            patch.object(yl.districts, "EXTRA", ("first", "unknown")),
            self.assertRaisesRegex(ValueError, "label"),
        ):
            yl._panels(Path("."))

    def test_pinned_manifest_is_required(self):
        with (
            patch.object(Path, "open", return_value=io.BytesIO(b"{}")),
            self.assertRaisesRegex(ValueError, "revision"),
        ):
            yl._panels(Path("."))
