"""Synthetic checks, independent of the offline road and survey packs."""

import unittest
from io import BytesIO
from types import SimpleNamespace

import numpy as np

from .__main__ import PENDING, raw_payload, verify
from .lanes import expected, ground, seed
from .model import budget, covered, reserve, segment_covered
from .residential import index, pass_vol
from .stations import BASE, contacts, path_miles


class Lanes(unittest.TestCase):
    def test_distance_and_start_slots_have_different_units(self):
        # A nominal kilometre east in Q64, followed by a separate copy.
        x, y = 0.277079 * 64000, -0.186376 * 64000
        self.assertAlmostEqual(abs(ground(x, y)), 1000.0)
        p = np.array([[0, 0], [x, y], [0, 0], [x, y]])
        np.testing.assert_allclose(path_miles(p, np.array([0, 2])), [1 / 1.609344] * 2)
        np.testing.assert_allclose(expected(), [578.4637142857143, 550.8275714285714])
        self.assertAlmostEqual(budget()[0], 4503392629 / 366)

    def test_unwrapped_seed(self):
        tokens = np.array([7, 4103, 2**32 + 7], dtype="i8")
        a = seed(tokens, 12345 + 480257)
        self.assertNotEqual(a[0], a[1])
        self.assertEqual(a[0], a[2])

    def test_directional_cut_and_no_join(self):
        p = np.array([[-400, 0, 0], [0, 0, 20], [400, 0, 40]])
        u = ground(1, 0)
        u /= abs(u)
        cut = SimpleNamespace(origin=-BASE, axis=u, valid=True, rank=1, offsets=(0,))

        def rows(data, first):
            return contacts([cut], data, np.array(first), [1] * len(first), True)[0]

        # The cut at the middle vertex is charged once.
        self.assertEqual(len(rows(p, [0])), 1)
        self.assertFalse(rows(p[::-1], [0]))
        cut.offsets = (30,)
        self.assertFalse(rows(p, [0]))
        cut.offsets = (0,)
        both = np.array([[-400, 0, 0], [-100, 0, 50], [100, 0, 0], [400, 0, 50]])
        self.assertFalse(rows(both, [0, 2]))

    def test_one_existing_leg_debited_once(self):
        # Long chord and a repeated forward passage on the same leg.
        pos = ground(np.array([500, 1500, 2500]), 0)
        unit = pos / abs(pos)
        points = np.array([[0, 0], [3000, 0], [0, 0], [3000, 0]])
        mass = pass_vol(
            pos, unit, index(pos), points, np.array([0]), np.array([7.0]), 1.25
        )
        np.testing.assert_array_equal(mass, [[7, 7, 7]])


class Protection(unittest.TestCase):
    def test_support_along_entire_chord(self):
        p = np.array([0j, 6 + 0j])
        v = np.array([6 + 0j, 5 + 0j])
        self.assertTrue(segment_covered(0j, 11 + 0j, p, v))
        self.assertFalse(segment_covered(0j, 11 + 0j, p, v - 2))
        self.assertFalse(segment_covered(0j, 11 + 0j, p + 2j, v))
        self.assertFalse(segment_covered(11 + 0j, 0j, p, v))

    def test_overlap_needs_one_fixed_visible_stream(self):
        p = np.array([[500000, 0, 0, 0], [500300, 0, 500, 0], [500600, 0, 1000, 0]])
        d = SimpleNamespace(
            rank=[3],
            lane_mi=[0.02],
            f=SimpleNamespace(p=p[:, :3]),
            lanes=1,
            first=[0],
            pt=[0],
        )
        g = SimpleNamespace(
            rank=[3], p=p, first=[0], layout=np.array([[0], [30]]), streams=[1]
        )
        self.assertTrue(covered(d, 0, g, 0, 0))
        p[1, 3] = 1
        self.assertFalse(covered(d, 0, g, 0, 0))
        p[1, 3] = 65536
        self.assertFalse(covered(d, 0, g, 0, 0))
        p[1, 3] = 0
        d.lane_mi = [47.0]
        self.assertFalse(covered(d, 0, g, 0, 0))

    def test_long_chain_uses_smallest_guard_once(self):
        d = SimpleNamespace(lanes=1, lane_mi=[47.0])

        def site(aadt):
            return SimpleNamespace(
                sid="mock",
                lanes=[0],
                ambiguous=False,
                cuts=[SimpleNamespace(offsets=(0,))],
                observed=aadt,
                booked=aadt,
                confirmed=True,
                complete=True,
                target_owner="VFO1",
                dense=[[(0, 0, 0, 0.0, 0.0)]],
                bycut=[[("VFO1", 0)]],
            )

        limit, _, protect, duplicate, _ = reserve(
            d, [site(10000), site(8000)], None, None
        )
        self.assertEqual(limit[0], 160.0)
        self.assertTrue(protect[0])
        self.assertFalse(duplicate[0])

    def test_raw_has_no_placeholder_or_unchecked_edition(self):
        with self.assertRaises(ValueError):
            raw_payload({"keep_ppm": np.zeros(171096, "<u4")})
        keep = np.ones(171095, "<u4")
        hold = np.full(171095, "", dtype="U14")
        cols = {"keep_ppm": keep, "zero_reason": hold}
        with self.assertRaisesRegex(ValueError, "pending"):
            raw_payload(cols)
        ix = np.array(PENDING) - 1
        hold[ix] = "pending_access"
        keep[ix] = 0
        with self.assertRaisesRegex(ValueError, "edition"):
            raw_payload(cols)

    def test_npz_only_reserves_zero(self):
        buf = BytesIO()
        np.savez(buf, keep_ppm=np.array([0, 2500, 99], dtype="<i4"))
        buf.seek(0)
        verify(buf, {"keep_ppm": np.array([2500, 99], dtype="<i4")})
        buf.seek(0)
        with self.assertRaises(ValueError):
            verify(buf, {"keep_ppm": np.array([0, 2500], dtype="<i4")})


if __name__ == "__main__":
    unittest.main()
