"""Small source and compositor fixtures for the third original-map edition."""
import unittest
from unittest.mock import patch

import numpy as np
import shapely as sh

from tools.terrain import check_inner_depth as check, depth_clearance as depth
from tools.terrain import east_clearance as clear, ground_land, inner_spans, lots


def columns(*items):
    """A row of ten taps per footprint, at y varying over adjacent foundations."""
    x, y, h = np.array(items, dtype="i4").T
    return clear.columns(np.arange(len(items)), x, y, np.full(len(items), 10), h)


def pack(*items):
    a, b, h = np.array(items, dtype="i4").T
    x, y = a - lots.LEFT, b - lots.TOP
    seed = ((x * 7381 + y * 1877 + 10 * 131) ^ (x * 113 + y * 563) // 17) & 255
    rows = np.array([[u % 256, v % 256, 10, s, z, 17, 0, 1]
                     for u, v, s, z in zip(x, y, seed, h)], "u1")
    return inner_spans.finish(x, y, rows, len(items))


class GroundProof(unittest.TestCase):
    def test_street_and_sidewalk_perimeter(self):
        u, v = lots.OLD[:2]
        boxes = np.array([sh.box(u + 2, v + 2, u + 4.5, v + 4),
                          sh.box(u + 2, v + 2, u + 4.49, v + 4)])
        image = np.zeros((10, 10), "u1")
        for bit in (1, 2, 4, 8, 128):
            image[3, 5] = bit
            self.assertEqual(depth.edge_conflicts(boxes, image).tolist(), [True, False])
        image[3, 5] = 64
        self.assertFalse(depth.edge_conflicts(boxes, image).any())

    def test_real_intersection_despite_different_samples(self):
        shapes = np.array([sh.box(0, 0, 9.51, 1), sh.box(9.49, 0, 19, 1)])
        body = columns((0, 1, 3), (10, 1, 3))
        winner = depth.disjoint(shapes, body, np.array([2, 3]))
        self.assertEqual(winner.tolist(), [False, True])

    def test_unscreened_survey_also_blocks_small_overlaps(self):
        left, right = sh.box(0, 0, 2, 2), sh.box(2, 0, 4, 2)
        small = sh.box(3.99, 1, 4.25, 1.25)
        with patch.object(depth, "SOURCE_COUNT", 3), patch.object(
                ground_land, "buildings", return_value=[np.array([left, right, small])]):
            both = np.array([left, right])
            self.assertEqual(depth.survey_conflicts(both, None).tolist(), [False, True])
            with self.assertRaises(ValueError):
                depth.survey_conflicts(np.array([sh.box(1, 2, 3, 4)]), None)

    def test_duplicate_geometry_has_no_unique_observation(self):
        box = sh.box(0, 0, 2, 2)
        with patch.object(depth, "SOURCE_COUNT", 2), patch.object(
                ground_land, "buildings", return_value=[np.array([box, box])]):
            self.assertTrue(depth.survey_conflicts(np.array([box]), None)[0])


class StreetSupport(unittest.TestCase):
    def test_distance_limits_and_nearest_way_tie(self):
        streets = [sh.LineString([(-100, y), (100, y)]) for y in (-12, 12)]
        sites = sh.points([[0, y] for y in (0, 17, 18, 57, 58)])
        self.assertEqual(depth.frontage(sites, streets).tolist(), [0, -1, 1, 1, -1])

    def test_same_way_and_cluster_required(self):
        centers = sh.points([[x, 0] for x in (0, 10, 20, 30, 40, 100, 300)])
        roads = np.array([0, 0, 0, 1, 1, 1, 1])
        support = np.ones(7, bool)
        self.assertEqual(depth.neighborhoods(centers, roads, support).tolist(), [True] * 6 + [False])
        support[5] = False
        self.assertFalse(depth.neighborhoods(centers, roads, support).any())
        support[5] = True
        roads[0] = 2
        self.assertEqual(depth.neighborhoods(centers, roads, support).tolist(), [False] * 3 + [True] * 3 + [False])
        roads[0] = -1
        self.assertFalse(depth.neighborhoods(centers, roads, support).any())


class VisibleRoofs(unittest.TestCase):
    def test_ground_contact_always_fails(self):
        with self.assertRaises(ValueError):
            depth.visible(columns((0, 5, 6), (9, 5, 3)), 1, np.array([1]))

    def test_earlier_and_new_roof_limits(self):
        for overlap in (1, 2, 3):
            old, new = (0, 5, 3), (10 - overlap, 6, 6)
            self.assertEqual(bool(depth.visible(columns(old, new), 1, np.array([1]))[0]), overlap <= 1)
            self.assertEqual(bool(depth.visible(columns(new, old), 1, np.array([1]))[0]), overlap <= 2)

    def test_wall_limit_and_no_earlier_overlap(self):
        for overlap in (5, 6):
            body = columns((0, 5, 3), (10 - overlap, 6, 3))
            self.assertEqual(bool(depth.visible(body, 1, np.array([1]))[0]), overlap == 5)
            with self.assertRaises(ValueError):
                depth.visible(body, 2, np.array([]))

    def test_cumulative_losses_in_priority_order_and_rejected_rollback(self):
        both = columns((10, 5, 3), (19, 6, 6), (1, 6, 6))
        self.assertEqual(depth.visible(both, 1, np.array([4, 2])).tolist(), [True, False])
        self.assertEqual(depth.visible(both, 1, np.array([2, 4])).tolist(), [False, True])
        first_rejected = columns((10, 5, 3), (18, 6, 6), (1, 6, 6))
        self.assertEqual(depth.visible(first_rejected, 1, np.array([4, 2])).tolist(), [False, True])

    def test_one_body_counts_each_receiver_once(self):
        body = columns((10, 5, 6), (10, 6, 6))
        body.owner[:] = 0
        counts, tops, shared = depth.receivers(body)
        self.assertEqual((counts.tolist(), tops.tolist(), dict(shared)), ([40], [20], {}))


class IndependentReplay(unittest.TestCase):
    def setUp(self):
        for obj, field, value in ((check.homes, "MASK", (64 * 64, "")), (check.roads, "WIDTH", 64),
                                  (check.roads, "LEFT", -1100), (check.roads, "TOP", -300)):
            hook = patch.object(obj, field, value)
            hook.start()
            self.addCleanup(hook.stop)
        self.old = (-1080, -280, 3)
        self.near = (-1071, -279, 6)

    def test_pin_size(self):
        self.assertEqual(check.EDITION[0], check.homes.START + check.COUNTS[1] * 8)
        self.assertGreater(check.COLORED, check.previous.COLORED)
        self.assertEqual(check.COLORED - check.previous.COLORED, check.COUNTS[1] - check.previous.COUNTS[1])

    def test_known_depth_in_both_directions(self):
        data = pack(self.old, self.near)
        self.assertEqual(check.replay(data, pack(self.old)), ((1, 2, 1), (0, 0, 0), (0, 0)))
        self.assertEqual(check.replay(data, pack(self.near)), ((0, 0, 0), (1, 2, 1), (0, 0)))

    def test_reject_lost_prior_span_or_excessive_loss(self):
        with self.assertRaises(ValueError):
            check.replay(pack(self.near), pack(self.old))
        with self.assertRaises(ValueError):
            check.replay(pack(self.old, (-1072, -279, 6)), pack(self.old))
        with self.assertRaises(ValueError):
            check.replay(pack(self.old, (-1071, -280, 3)), pack(self.old))

    def test_detect_missing_material_or_bad_seed(self):
        for column, value in ((3, 0), (5, 1)):
            data = bytearray(pack(self.old, self.near))
            data[-8 + column] = value
            with self.assertRaises(ValueError):
                check.replay(data, pack(self.old))

    def test_even_hidden_samples_keep_terrain_protection(self):
        data = pack(self.old, self.near)
        hit = 20 * 64 + 29
        sky = [bytearray([255] * 4096) for _ in range(3)]
        marks, shade = bytearray(4096), bytearray(4096)
        with patch.object(check.homes, "clear_ground", return_value=True):
            marks[hit] = 2
            with self.assertRaises(ValueError):
                check.replay(data, pack(self.near), (marks, shade, sky))
            marks[hit], shade[hit] = 16, 2
            self.assertEqual(check.replay(data, pack(self.near), (marks, shade, sky))[-1], (1, 2))
        with patch.object(check.homes, "clear_ground", return_value=False):
            with self.assertRaises(ValueError):
                check.replay(data, pack(self.near), (marks, shade, sky))


if __name__ == "__main__":
    unittest.main()
