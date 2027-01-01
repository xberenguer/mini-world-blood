"""Offline numeric checks of the western housing pass. No map files needed."""

import unittest
from pathlib import Path
from types import SimpleNamespace
from unittest.mock import patch

import numpy as np
import shapely as sh

from . import westblocks, westhomes
from .blocksun import Y0, Footprints
from .layers import Layer, project


def _fixture(east=656860, height=5.9):
    # Synthetic clear tile and signal. These observations are test data.
    g = sh.box(east, 3995320, east + 14, 3995338)
    plan = project(g)
    left, top = np.floor(plan.bounds[:2]).astype(int) - 10
    shape = (32, 32)
    bands = np.broadcast_to([175, 149, 121, 142, 0, 0, 0, 9, 9], (*shape, 9))
    q = SimpleNamespace(
        origin=(left, top),
        free=np.ones(shape, bool),
        hard=np.zeros(shape, bool),
        used=np.zeros(shape, bool),
        records=[],
        bands=bands,
        owner=np.ones(shape, "i4"),
    )
    home = ((1, 2), g, height, "test", 1)
    return q, home, (Footprints(west=True), Footprints())


class WestHomesTest(unittest.TestCase):
    def test_registered_join_has_exactly_one_owner(self):
        specs, owners = westblocks.sheets()
        e = np.asarray([656890, 656910, 656945, 656999.9, 657000, 657001])
        n = np.full(len(e), 3995325)
        claimed = westhomes._ownership("Buffalo", e, n, specs["Buffalo"], owners)
        old = westhomes._ownership("ElCamino01", e, n, {}, owners)
        self.assertTrue(np.all(claimed ^ old))
        self.assertFalse(claimed[-2])
        # A new material owner cannot change the registered housing join.
        more = {(0, -1), (1, -1), (0, -2), (1, -2)}
        for plan in (owners - more, owners | more):
            other = westhomes._ownership("Buffalo", e, n, specs["Buffalo"], plan)
            np.testing.assert_array_equal(other, claimed)
        np.testing.assert_array_equal(claimed, [True, True, True, True, False, False])

    def test_crossing_ring_keeps_the_other_panels_guards(self):
        q, home, pair = _fixture(east=656991)
        j, i = westhomes._interior(q, project(home[1]))
        q.owner[:] = 0
        q.owner[j[0], i[0]] = 15
        q.hard[j[-1], i[-1]] = True
        westhomes._join(q, [home])
        self.assertEqual(q.owner[j[0], i[0]], 15)
        self.assertTrue(np.all(q.owner[j[1:], i[1:]] == 1))
        self.assertEqual(np.count_nonzero(q.owner), len(i))
        self.assertEqual(westhomes._house(q, home, pair), "conflict")
        q.owner[j[0], i[0]] = 1
        self.assertEqual(westhomes._house(q, home, pair), "present")
        self.assertFalse(q.records)

    def test_height_rejection_preserves_plan_only(self):
        for metres in (None, -2, 0, 0.3, 2.49, 30, np.nan):
            self.assertEqual(westhomes._height(metres), 0)
        q, home, pair = _fixture(height=0.3)
        self.assertEqual(westhomes._house(q, home, pair), "plan")
        self.assertFalse(q.records[0][-1].any())
        self.assertTrue(all(not p.cover and not p.raised for p in pair))
        # Replaying the same plan within a plate cannot double count it.
        self.assertEqual(westhomes._house(q, home, pair), "protected")
        self.assertEqual(len(q.records), 1)

    def test_grade_casters_match_real_plan_and_receivers_are_lifted(self):
        for east, owner in ((656860, 1), (655000, 0)):
            q, home, pair = _fixture(east)
            self.assertEqual(westhomes._house(q, home, pair), "raised")
            live, unused = pair[owner], pair[1 - owner]
            self.assertFalse(unused.raised or unused.cover)
            self.assertTrue(live.raised and live.cover)
            plan = project(home[1])
            for k, height in live.raised.items():
                x, y = live.x0 + k % live.nx * 2, Y0 + k // live.nx * 2
                self.assertTrue(sh.contains_xy(plan, x + 0.5, y + 0.5))
                self.assertEqual(height, 3)
            x, y, _, alpha, rise = q.records[0]
            self.assertTrue((x < 0).all())
            self.assertTrue(((rise > 0) & (rise < 3)).any())
            self.assertTrue((y < plan.bounds[1]).any())
            expected = Footprints(west=live.west)
            take = (alpha >= 100) & (rise > 0)
            expected.receivers(x[take], y[take])
            self.assertEqual(live.cover, expected.cover)

    def test_prior_silhouette_protects_the_whole_house(self):
        q, home, pair = _fixture()
        plan = project(home[1])
        j, i = np.mgrid[:32, :32]
        hit = sh.contains_xy(plan, i + q.origin[0], j + q.origin[1])
        y, x = np.argwhere(hit)[0]
        # Above the plan but in the path of the lifted roof.
        q.hard[y - 1, x] = True
        self.assertEqual(westhomes._house(q, home, pair), "present")
        self.assertFalse(q.records or pair[1].raised or pair[1].cover)

    def test_protected_pixel_is_neither_painted_nor_cast(self):
        q, home, pair = _fixture()
        plan = project(home[1])
        a, b = q.origin
        x, y = np.rint(plan.centroid.coords[0]).astype(int)
        q.free[y - b, x - a] = False
        self.assertEqual(westhomes._house(q, home, pair), "raised")
        self.assertFalse(q.used[y - b, x - a])
        p = pair[1]
        addr = (y - Y0) // 2 * p.nx + (x - p.x0) // 2
        self.assertNotIn(addr, p.raised)

    def test_inset_changes_material_only(self):
        g = sh.box(656696, 3995399, 656705, 3995418)
        plan, tone = project(g), np.array((178, 150, 128))
        bare = westhomes._draw(g, plan, 3, tone, (0, 0))
        inset = westhomes._draw(g, plan, 3, tone, (5, 5520))
        for i in (0, 1, 3, 4):
            np.testing.assert_array_equal(bare[i], inset[i])
        self.assertTrue(np.any(bare[2] != inset[2]))

    def test_reject_water_vegetation_and_unregistered_images(self):
        for sample in (
            [65, 160, 193, 33, 0, 9, 0, 0, 9],
            [98, 141, 76, 220, 9, 0, 0, 0, 9],
        ):
            self.assertIsNone(westhomes._tone(np.tile(sample, (15, 1))))
        with self.assertRaisesRegex(ValueError, "alignment"):
            westhomes._verify(
                np.zeros((128, 128, 4), "u1"), [sh.box(40, 40, 60, 60)], 0, 0
            )

    def test_day_only_and_relief_pair_order(self):
        layer = Layer()
        q, home, pair = _fixture()
        layer.relief = pair[::-1]
        with self.assertRaisesRegex(ValueError, "relief pair"):
            westhomes.add(layer, None, None)
        layer.relief = pair
        self.assertEqual(westhomes._house(q, home, pair), "raised")
        with (
            patch.object(
                westhomes.districtsurvey, "panels", return_value={"ElCamino01": {}}
            ),
            patch.object(westhomes, "_block", side_effect=[({}, q.records), ({}, [])]),
        ):
            westhomes.add(layer, None, Path("."))
        rows = layer.parts[0][0]
        self.assertTrue(np.all((rows["night"] & 0xFFFFFF) == 0))
        self.assertTrue(np.array_equal(rows["night"] >> 24, q.records[0][-1]))
        self.assertFalse(layer.parts[1])


if __name__ == "__main__":
    unittest.main()
