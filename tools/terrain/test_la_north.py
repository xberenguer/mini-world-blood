"""Synthetic tests for the northern roof survey and immutable LAU1 references."""
from dataclasses import replace
import struct
import unittest

import numpy as np
from scipy.spatial import cKDTree
import shapely as sh

from tools.terrain import check_la_basin as wire
from tools.terrain import la_north_buildings as pack
from tools.terrain import la_north_lidar as lidar


def correction():
    at = wire.HEADER.size+16*256*192
    key = wire.HEADER.size+16*512*384+pack.RING
    return (wire.LIFT.pack(at, 42)+wire.LIFT.pack(key, 65)
            +wire.FOOTER.pack(b"LAU1", wire.CORE.crc, wire.RING.crc, 0, 2, 65))


class Addresses(unittest.TestCase):
    def test_immutable_core_ring_references(self):
        sample = replace(wire.NORTH, lifted=2)
        result = wire.lifts(correction(), sample, 0)
        self.assertEqual(result, {64+16*256*192: 42, (1 << 31)+64+16*512*384: 65})
        self.assertFalse(wire.REPAIRS.lifted)

    def test_wrong_target_order_or_shape(self):
        sample = replace(wire.NORTH, lifted=2)
        for pos, field, value in ((0, "I", 64), (0, "I", wire.CORE.size),
                                  (6, "I", 64+16*256*192), (6, "I", pack.RING+64),
                                  (4, "H", 0), (10, "H", 651),
                                  (12, "I", 0), (16, "I", wire.RING.crc),
                                  (20, "I", wire.CORE.crc), (24, "I", 1),
                                  (28, "I", 3), (32, "I", 64)):
            raw = bytearray(correction())
            struct.pack_into("<"+field, raw, pos, value)
            with self.assertRaises(ValueError):
                wire.lifts(raw, sample, 0)
        for raw in (correction()[:-1], correction()+b"a"):
            with self.assertRaises(ValueError):
                wire.lifts(raw, sample, 0)

    def test_shared_walls_and_slivers(self):
        shapes = np.array([sh.box(0, 0, 10, 10), sh.box(10, 0, 20, 10),
                           sh.box(20, 0, 30, 10)])
        self.assertEqual(len(pack.overlaps(shapes)), 0)
        shapes[2] = sh.box(19.999, 0, 30, 10)
        self.assertEqual(pack.overlaps(shapes).tolist(), [1, 2])

    def test_signed_source_inventory(self):
        self.assertEqual(len(lidar.inventory()), 608)
        self.assertEqual(sum(t[0] for t in lidar.inventory().values()), 218138085)


class GroundChecks(unittest.TestCase):
    def setUp(self):
        self.foot = sh.box(-7, -7, 7, 7)
        self.ground = [[x, y, 130, 2] for x in range(-15, 16, 3)
                       for y in range(-15, 16, 3) if max(abs(x), abs(y)) >= 9]
        self.roof = [[x, y, 134.75, 1] for x in range(-5, 6, 2) for y in range(-5, 6, 2)]

    def estimate(self):
        points = np.array(self.ground+self.roof, dtype=float).reshape(-1, 4)
        return lidar.estimate(self.foot, points, cKDTree(points[:, :2]))

    def test_observed_level_roof(self):
        self.assertEqual(self.estimate(), (48, 36, 0, 0))

    def test_withhold_without_evidence(self):
        self.roof.clear()
        self.assertEqual(self.estimate(), "few interior returns")
        self.ground.clear()
        self.assertEqual(self.estimate(), "few nearby observations")

    def test_withhold_sparse_or_displaced_ground(self):
        self.ground = [p for p in self.ground if p[0] >= 9]
        self.assertEqual(self.estimate(), "ground on too few sides")
        self.ground.clear()
        self.assertEqual(self.estimate(), "few ground returns")

    def test_withhold_slopes_and_non_roofs(self):
        for p in self.ground:
            p[2] = 130+p[0]*.2
        self.assertEqual(self.estimate(), "steep ground")
        for p in self.roof:
            p[3] = 2
        self.assertEqual(self.estimate(), "open ground")

    def test_repeated_returns_cannot_stand_in_for_coverage(self):
        self.roof = self.roof[:5]*5
        self.assertEqual(self.estimate(), "few distinct cells")

    def test_withhold_elevated_outliers(self):
        for p in self.roof[::3]:
            p[2] += 5.
        self.assertEqual(self.estimate(), "irregular surface")


if __name__ == "__main__":
    unittest.main()
