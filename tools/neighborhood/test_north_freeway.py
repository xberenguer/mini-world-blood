"""Synthetic north freeway controls. No private survey needed."""
import unittest
from . import neon_decks as decks, north_freeway as main


class NorthFreeway(unittest.TestCase):
    def test_unknown_lane_annotations_fail(self):
        basic = dict(lanes="3", maxspeed="65 mph")
        self.assertEqual(main.through(basic), 0)
        for update in ({"hov:lanes": "designated|no|no"},
                       {"placement": "left_of:9"}, {"lanes": "2"},
                       {"maxspeed": "45 mph"}, {"turn:lanes": "through|through|right"}):
            with self.subTest(update=update), self.assertRaises(ValueError):
                main.through({**basic, **update})

    def test_three_eligible_through_lanes(self):
        tags = {"lanes": "5", "maxspeed": "65 mph", "placement": "right_of:4",
                "hov:lanes": "designated|designated|no|no|no"}
        self.assertEqual(main.through(tags), -main.PITCH / 2)
        self.assertEqual(main.through({**tags, "lanes": "4"}), main.through(tags))

    def test_changes_of_grade_have_their_own_knot(self):
        samples = main.knots(100, [-3, 8.03, 11.76, 54.71, 119])
        self.assertIn(8.03, samples)
        self.assertNotIn(8., samples)
        self.assertIn(11.76, samples)
        self.assertEqual(samples, sorted(set(samples)))
        self.assertEqual((samples[0], samples[-1]), (0, 100))

    def test_no_forks_or_missing_carriageways(self):
        tags = {"lanes": "3", "maxspeed": "65 mph"}
        a = (10, 7, tags, [(1, 120, 64), (2, 120, -110000)])
        b = (11, 7, tags, [(3, 560, -110000), (4, 560, 64)])
        c = (12, 7, tags, [(1, 120, 64), (5, 120, -1500)])
        paths = main.directions({10: a, 11: b})
        self.assertEqual(len(paths), 2)
        for chain in paths.values():
            self.assertLess(chain[0][1][1], chain[0][0][1])
        for bad in ({10: a}, {10: a, 11: b, 12: c}):
            with self.assertRaises(ValueError):
                main.directions(bad)

    def test_grade_and_mask_bits_are_independent(self):
        groups = decks.od.Groups({})
        near = {(42, 0): ((1, 2, 3, 4, 50),)}
        self.assertEqual(decks.bind(groups, {}, 11, 0, 0), 0)
        self.assertEqual(decks.bind(groups, {}, 11, 0, 2), 2)
        self.assertEqual(decks.bind(groups, near, 42, 0, 0), 4)
        self.assertEqual(decks.bind(groups, near, 42, 0, 2), 6)
        with self.assertRaises(ValueError):
            decks.bind(groups, near, 42, 0, 1)
        with self.assertRaises(ValueError):
            decks.bind(groups, near, 42, 0, 4)
