"""Offline Flamingo Wash checks. FLAMINGO_COUNTY enables the pinned input test."""

import os
import sqlite3
import unittest
from pathlib import Path
from unittest.mock import patch

import numpy as np
import shapely as sh

from ..premises.layers import project
from . import conveyance as flow
from . import flamingo as f


def fixture():
    """Small stand-ins for the mouth directions and the last bends only."""
    rows = {}

    def put(oid, width, *points, kind=3):
        d = {"OBJECTID": oid, "FACTYPE": kind, "W_FT": width, "FAC_DESC": ""}
        rows[oid] = d, sh.LineString(f._ORIGIN + points)

    put(1357, 11, (819, 647), (1219, 522), kind=27)
    put(1365, 50, (1247, 521), (1290, 518))
    put(1383, 30, (1290, 518), (1486, 441), (1579, 438), (1603, 442), (1644, 454))
    put(4700, 12, (2453, 394), (2457, 396), kind=27)
    put(1321, 10, (2817, 467), (2864, 473), kind=19)
    put(1364, 40, (3244, 534), (3332, 583), (3474, 609), (3535, 606))
    put(4710, 47, (3535, 606), (3578, 603), kind=41)
    put(1363, 40, (3623, 600), (3773, 599), (4004, 689), (4022, 702))
    put(1113, 0, (4029, 782), (4022, 702), kind=26)
    return rows


def inside(bed, e, n):
    return sh.contains_xy(bed.shape, *(f._ORIGIN + (e, n)))


def native(beds):
    seen = set()
    counts = {}
    for oid, bed in beds.items():
        x, y, count = bed.receivers(project(bed.shape), None)
        good = count > 0
        keys = set(zip(x[good], y[good]))
        if seen & keys:
            raise AssertionError(f"overlapping receivers at {oid}")
        seen.update(keys)
        counts[oid] = len(keys)
    return counts


class Flamingo(unittest.TestCase):
    def setUp(self):
        self.rows = fixture()
        self.beds = f._layout(self.rows)

    def test_inlet_only(self):
        b = self.beds[1357]
        self.assertTrue(b.data["portal"])
        self.assertFalse(self.rows[1357][0].get("portal"))
        for point in [(815, 646), (838, 635), (840, 645), (990, 594)]:
            self.assertFalse(inside(b, *point))
        self.assertTrue(inside(b, 847, 634))
        self.assertFalse(b.visible(664838, 3998635))

    def test_koval_stop_is_oblique_and_graph_continues(self):
        b = self.beds[1365]
        self.assertFalse(inside(b, 1245.9, 520))
        self.assertTrue(inside(b, 1246.1, 520))
        b = self.beds[1383]
        self.assertTrue(inside(b, 1601, 438))
        self.assertFalse(inside(b, 1601, 443))
        self.assertFalse(inside(b, 1644, 454))
        self.assertGreater(b.line.length - b.axis.length, 44)
        self.assertIs(b.line, self.rows[1383][1])

    def test_subcell_cover(self):
        class Mask:
            def protected(self, shape, east, north, pond):
                return np.arange(len(east)) % 4 < self.blocked

        b = self.beds[1357]
        pg = project(b.shape)
        mask = Mask()
        _, _, original = b.receivers(pg, None)
        mask.blocked = 2
        _, _, half = b.receivers(pg, mask)
        self.assertEqual(half.max(), 2)
        self.assertTrue(np.all(half <= original))
        mask.blocked = 4
        _, _, empty = b.receivers(pg, mask)
        self.assertTrue(np.all(empty == 0))

    def test_palos_excludes_boxes_and_new_work(self):
        b = self.beds[f.PALOS]
        self.assertEqual(b.data["FACTYPE"], 1)
        self.assertFalse(inside(b, 2454, 394))
        self.assertFalse(inside(b, 2818, 466))
        for point in [(2500, 411), (2580, 427), (2650, 436), (2760, 454)]:
            self.assertTrue(inside(b, *point))
        info = flow.DATA.unpack(
            flow.pack([], {}, b.data, *b.line.coords[0], f.PALOS, 0)
        )
        self.assertEqual(info[:3], (6000, 0, 0))
        self.assertEqual(info[5], 0)
        self.assertFalse(f._PLANNED.intersection(self.beds))

    def test_cambridge_taper(self):
        b = self.beds[4710]
        self.assertEqual(self.rows[4710][0]["FACTYPE"], 41)
        self.assertEqual(b.data["FACTYPE"], 3)
        taps = sh.line_interpolate_point(b.axis, [0, 0.5, 1], normalized=True)
        along, cross, radius = b.profile(taps)
        np.testing.assert_allclose(2 * radius, np.array([40, 47, 54]) * 0.3048)
        np.testing.assert_allclose(cross, 0, atol=1e-8)
        self.assertTrue(np.all(np.diff(along) > 0))
        self.assertAlmostEqual(b.shape.area, b.width * b.line.length, places=6)
        self.assertFalse(inside(b, 3581, 603))
        self.assertFalse({4711, 4709, 1335}.intersection(self.beds))

    def test_maryland_and_algonquin(self):
        b = self.beds[1363]
        self.assertFalse(inside(b, 3621.9, 599))
        self.assertTrue(inside(b, 3622.1, 599))
        self.assertFalse(inside(b, 4015, 696))
        self.assertFalse(b.visible(668015, 3998696))
        self.assertTrue(inside(b, 4012, 694))
        self.assertTrue(inside(b, 4018, 698))
        self.assertFalse(inside(b, 4021, 701))
        self.assertEqual(len(b.shape.geoms), 2)

    def test_register_once(self):
        ordinary = ({"OBJECTID": 1310}, sh.LineString(), 15.24)
        previous = (*self.rows[1383], 9.144)
        items = [previous, ordinary, previous]
        with patch.object(f, "surfaces", return_value=self.beds):
            result, beds = f.register(None, {}, items)
        self.assertIs(result[1], ordinary)
        self.assertEqual(len(items), 3)
        ids = [d["OBJECTID"] for d, _, _ in result]
        self.assertEqual(ids[:3], [1383, 1310, 1357])
        self.assertCountEqual(ids, [1310, *beds])
        self.assertTrue(all(native(beds).values()))

    def test_reject_unsurveyed_edition(self):
        with (
            patch.dict(f.network.PINS, Channels=(0, 0, "different")),
            self.assertRaisesRegex(ValueError, "county edition"),
        ):
            f.surfaces(None, {})

    def test_reject_changed_network(self):
        accepted = dict.fromkeys(f._OPEN, "open")
        accepted.update(dict.fromkeys(f._COVERED, "underground"))
        with patch.object(f.network, "validate") as check:
            for oid in [1357, 1364, 4695, f.PALOS]:
                with self.assertRaisesRegex(ValueError, "visibility"):
                    f.surfaces(None, {**accepted, oid: "open"})
            check.assert_called_with(None, "Channels")

    def test_recheck_palos_status_before_using_old_trough(self):
        accepted = dict.fromkeys(f._OPEN, "open")
        accepted.update(dict.fromkeys(f._COVERED, "underground"))
        changed = {"OBJECTID": 4695, "STATUS": "COM", "STATUS_MPU": "E"}
        records = [(changed, {"paths": [[(0, 0), (1, 0)]]})]
        with (
            patch.object(f.network, "validate"),
            patch.object(f.network, "records", return_value=records),
            self.assertRaisesRegex(ValueError, "facility 4695"),
        ):
            f.surfaces(None, accepted)

    @unittest.skipUnless(os.getenv("FLAMINGO_COUNTY"), "local Channels not supplied")
    def test_registered_receivers(self):
        root = Path(os.environ["FLAMINGO_COUNTY"])
        uri = (root / "network.sqlite").resolve().as_uri() + "?mode=ro&immutable=1"
        db = sqlite3.connect(uri, uri=True)
        try:
            accepted = dict(
                db.execute(
                    "SELECT object_id,visibility FROM facilities WHERE layer='Channels'"
                )
            )
        finally:
            db.close()
        beds = f.surfaces(root, accepted)
        # Native tap geometry before the edition-specific roof and road masks.
        self.assertEqual(
            native(beds),
            {
                1357: 29,
                1365: 79,
                1383: 390,
                f.PALOS: 309,
                1364: 452,
                4710: 77,
                1363: 619,
            },
        )
        self.assertAlmostEqual(beds[1383].axis.length, 327.59, places=2)
        length = beds[1364].axis.length + beds[4710].axis.length
        self.assertAlmostEqual(length, 349.41, places=2)
        for oid in (1364, 4710):
            bed = beds[oid]
            center = bed.line.centroid.coords[0]
            info = flow.DATA.unpack(flow.pack([], {}, bed.data, *center, oid, 0))
            self.assertEqual(info[3:7], (15, 0, 5, 0))  # Lined, eastbound, local only.
            self.assertEqual(info[-3:], (0, 0, 0))


if __name__ == "__main__":
    unittest.main()
