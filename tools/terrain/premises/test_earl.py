import unittest

import numpy as np
import shapely as sh

from . import earl, poolfill
from .layers import Layer
from .poolplans import MESA


class Equipment(unittest.TestCase):
    def test_dark_array_never_deposits_blue_on_the_parking_court(self):
        x, y, colors, w = earl.plane(earl.panels())
        self.assertTrue(np.all((x < -230) & (x >= -256)))
        self.assertTrue(np.all(colors.max(axis=1) < 130))
        self.assertTrue(np.any((w > 0) & (w < 1)))
        x, y, colors, w = earl.plane(earl.ground())
        court = (x + 214.926) ** 2 + (y - 1904.936) ** 2 < 3.3**2
        self.assertGreater(court.sum(), 26)
        self.assertLess(np.ptp(colors[court], axis=1).max(), 5)
        self.assertTrue(np.all(w[court] > 0.93))

    def test_school_detail_is_distinct_and_does_not_light_at_night(self):
        class Sample:
            def rise(self, x, y):
                return np.zeros_like(x)

            def faces(self, x, y):
                return np.zeros((len(x), 4), np.uint8)

        canvas = Layer()
        n = earl.surface(canvas, Sample(), False)
        taps = canvas.parts[0][0]
        self.assertEqual(n, len(np.unique(taps["key"])))
        self.assertEqual(int(taps["night"].max()), 0)
        rgb = earl.color(taps["day"] & 0xFFFFFF).astype(int)
        self.assertGreater(np.sum(rgb[:, 2] - rgb[:, 0] > 42), 30)
        self.assertGreater(np.sum(rgb[:, 0] - rgb[:, 2] > 35), 5)
        self.assertEqual(earl.surface(canvas, Sample(), True), 0)

    def test_survey_merge_protects_prior_sources_and_eliminates_shared_edges(self):
        registered = sh.box(650001, 4000001, 650008, 4000005)
        neighbor = sh.box(650018, 4000002, 650025, 4000005)
        roof = sh.box(650009, 4000000, 650017, 4000017)
        tree = sh.STRtree([roof, MESA])
        new = [
            ("valley-grid#" + str(i), "blue", p)
            for i, p in enumerate(
                [registered, neighbor, neighbor, roof, MESA, sh.box(1, 1, 8, 6)]
            )
        ]
        output = list(poolfill.additional(tree, [("prior", "blue", registered)], new))
        self.assertEqual([row[0] for row in output], ["valley-grid#1"])
        self.assertTrue(output[0][2].equals(neighbor))

    def test_unverified_survey_is_rejected_before_any_read(self):
        with self.assertRaises(ValueError):
            list(poolfill.panel_plans(None, {"key": "bad-key", "sha": "missing"}))
