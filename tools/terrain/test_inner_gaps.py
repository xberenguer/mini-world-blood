"""Small numerical tests for the additive city survey. No external data."""
import unittest
from unittest.mock import patch

import numpy as np

from tools.terrain import check_inner_gaps as check, east_clearance as clear
from tools.terrain import gap_clearance, inner_gaps, inner_mask, inner_spans, lots


def body(n, copies=1):
    x = lots.OLD[0] + np.tile(np.arange(n), copies)
    y = np.full_like(x, lots.OLD[1])
    return clear.Body(np.zeros_like(x), x, y, np.arange(len(x)) < n)


def observations():
    obs = dict(scores=np.zeros((1, 5, 5)), codes=np.zeros((1, 5), "u1"),
               strength=np.full((1, 5), 32), imbalance=np.full((1, 5), 45),
               cores=np.ones((1, 5), bool), color=np.full((1, 3), 180))
    obs["scores"][0, 0] = [.27, .26, 2, .6, 33]
    obs["codes"][0, 0] = 9
    obs["strength"][0, 0] = 42
    return obs


def pack(*spans):
    x, y, color = np.array(spans).T
    x, y = x - lots.LEFT, y - lots.TOP
    seed = ((x * 7381 + y * 1877 + 4 * 131) ^ (x * 113 + y * 563) // 17) & 255
    rows = np.array([[u % 256, v % 256, 4, s, 6, c * 16, 0, 1]
                     for u, v, c, s in zip(x, y, color, seed)], "u1")
    return inner_spans.finish(x, y, rows, len(rows))


class Receivers(unittest.TestCase):
    def test_known_layout(self):
        self.assertEqual(check.SHADE, inner_mask.SHADE)
        self.assertEqual(check.EDITION[0], check.homes.START + 8 * check.COUNTS[1])
        self.assertGreater(check.PROJECTED, check.homes.PROJECTED)

    def test_only_verified_shadow_and_faint_spill(self):
        for optional in (0, 64):
            self.assertTrue(check.clear(optional, 0))
            for shade in range(1, 5):
                self.assertTrue(check.clear(optional | 16, shade))
                self.assertFalse(check.clear(optional, shade))
                for hard in (1, 2, 4, 8, 32, 128):
                    self.assertFalse(check.clear(optional | hard | 16, shade))
            for bad in (0, 5, 255):
                self.assertFalse(check.clear(optional | 16, bad))

    def test_same_column_on_three_rows_counts_once(self):
        tag = np.array([[2, 1, 0, 0, 0, 0]], "u1")
        shadows, fail = gap_clearance.contacts(1, body(6, 3), tag, 16 * (tag > 0))
        self.assertEqual(shadows.tolist(), [3])
        self.assertFalse(fail[0])

    def test_absolute_and_relative_shadow_limits(self):
        for count, n, reject in ((12, 24, False), (12, 23, True), (13, 50, True)):
            values = (np.arange(n) < count).astype("u1")[None, :]
            _, fail = gap_clearance.contacts(1, body(n), values, values * 16)
            self.assertEqual(bool(fail[0]), reject)
        values = np.zeros((1, 90), "u1")
        values[0, 0] = 255
        _, fail = gap_clearance.contacts(1, body(90), values, 16 * (values > 0))
        self.assertTrue(fail[0])

    def test_wrong_shade_registration(self):
        with self.assertRaises(ValueError):
            gap_clearance.contacts(1, body(4), np.zeros((1, 4), "u1"), np.full((1, 4), 16))


class Localization(unittest.TestCase):
    def test_two_runs_strong_color_and_no_alternate(self):
        self.assertTrue(inner_gaps.localized(observations(), 0)[0])
        for key, index, bad in (("codes", (0, 0), 0), ("codes", (0, 1), 8),
                                ("strength", (0, 0), 41), ("strength", (0, 3), 33),
                                ("imbalance", (0, 0), 46), ("cores", (0, 0), False),
                                ("scores", (0, 0, 1), .2599), ("scores", (0, 0, 2), 1),
                                ("scores", (0, 0, 4), 32.9999)):
            with self.subTest(key=key, index=index):
                obs = observations()
                obs[key][index] = bad
                self.assertFalse(inner_gaps.localized(obs, 0)[0])

    def test_displaced_edge_is_a_veto(self):
        obs = observations()
        obs["scores"][0, 3] = [.5, .6, 4, .3, 65]
        result = inner_gaps.evidence(np.array([True]), [(np.array([0]), obs)])
        self.assertTrue(result[4][0])
        self.assertTrue(result[5][0])

    def test_first_aligned_measurement_decides(self):
        weak = observations()
        weak["strength"][0, 0] = 35
        visits = [(np.array([0]), value) for value in (None, weak, observations())]
        result = inner_gaps.evidence(np.array([True]), visits)
        self.assertTrue(result[1][0])
        self.assertFalse(result[4][0])


class EarlierEdition(unittest.TestCase):
    first = (-5376, -513, 11)

    def setUp(self):
        for obj, key, val in ((check.homes, "MASK", (20 * 20, "")),
                              (check.roads, "WIDTH", 20), (check.roads, "TOP", -520),
                              (check.roads, "LEFT", -5380), (check.ground, "RESERVED", ())):
            item = patch.object(obj, key, val)
            item.start()
            self.addCleanup(item.stop)

    def test_old_records_keep_color_height_style_and_lift(self):
        old = pack(self.first)
        added = (-5372, -511, 2)
        self.assertEqual(check.retained(pack(added, self.first), old), (12, 0, 0))
        with self.assertRaises(ValueError):
            check.retained(pack(added), old)
        with self.assertRaises(ValueError):
            check.retained(pack(added, (*self.first[:2], 12)), old)
        with self.assertRaises(ValueError):
            check.retained(pack(self.first, (-5375, -511, 2)), old)

    def test_new_projections_cannot_overlap_one_another(self):
        with self.assertRaises(ValueError):
            check.retained(pack(self.first, (-5372, -511, 2), (-5371, -509, 3)), pack(self.first))

    def test_new_rows_must_reproduce_the_seed(self):
        broken = bytearray(pack(self.first, (-5372, -511, 2)))
        broken[-5] ^= 1
        with self.assertRaises(ValueError):
            check.retained(bytes(broken), pack(self.first))

    def test_new_roof_hits_protected_registration(self):
        with patch.object(check.ground, "RESERVED", ((-5372, -513, -5371, -512),)):
            with self.assertRaises(ValueError):
                check.retained(pack(self.first, (-5372, -511, 2)), pack(self.first))

    def test_shade_and_solar_checked_on_top_row(self):
        initial = pack(self.first)
        new = pack(self.first, (-5372, -511, 2))
        contact, shadow = bytearray(400), bytearray(400)
        i = 7 * 20 + 8
        contact[i] = 16
        shadow[i] = 2
        with patch.object(check.homes, "clear_ground", return_value=True):
            self.assertEqual(check.retained(new, initial, (contact, shadow, ())), (12, 1, 2))
            shadow[i] = 255
            with self.assertRaises(ValueError):
                check.retained(new, initial, (contact, shadow, ()))
            shadow[i] = 2
        with patch.object(check.homes, "clear_ground", side_effect=lambda _, u, v: v != 7):
            with self.assertRaises(ValueError):
                check.retained(new, initial, (contact, shadow, ()))


if __name__ == "__main__":
    unittest.main()
