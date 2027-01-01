"""Small, synthetic off-network checks for the native surface builder."""

import json
import unittest
from pathlib import Path
from tempfile import TemporaryDirectory

import numpy as np
import shapely as sh

from .discharge import Discharge, observation
from .recorders import window
from .scene import connected
from .surfaces import classify


class Water(unittest.TestCase):
    def test_banks(self):
        floor = np.array([[0.0, 3.0, 2.0], [0.0, 1.0, 0.0], [2.0, 1.0, 3.0]])
        mask = np.array([[1, 1, 1], [1, 1, 1], [0, 0, 0]], bool)
        spill = connected(floor, mask, (0, 0))
        self.assertEqual(spill[1, 2], 1)
        self.assertEqual(spill[0, 2], 2)
        self.assertTrue(np.isinf(spill[2, 0]))
        mask[1, 1] = False
        self.assertEqual(connected(floor, mask, (0, 0))[1, 2], 3)

    def test_evidence(self):
        v = {
            "t_ms": "1796204400000",
            "flow_approval": "Provisional",
            "flow_cfs": "1970",
            "flow_hold": "",
            "stage_ft": "13.4",
        }
        self.assertEqual(observation(v), (1796204400, 55784))
        self.assertEqual(observation(dict(v, flow_cfs="0"))[1], 0)
        for key, x in [
            ("flow_hold", "estimate"),
            ("flow_cfs", ""),
            ("flow_cfs", "-1"),
            ("flow_cfs", "nan"),
            ("flow_approval", ""),
        ]:
            self.assertIsNone(observation(dict(v, **{key: x})))
        f = Discharge(None)
        site = "USGS-094196781"
        f.stations[site] = sh.Point(0, 0)
        f.rows[site] = [(1796204400, 55784, None)]
        f.periods[site] = 300
        self.assertEqual(
            f.section(1288, sh.Point(0, 90), "FLAMINGO WASH")[:2], (94196781, 300)
        )
        for name, x in [("DUCK CREEK", 1), ("FLAMINGO WASH", 150)]:
            with self.assertRaises(ValueError):
                f.section(1288, sh.Point(0, x), name)

    def test_covers(self):
        self.assertEqual(classify({"bridge": "yes", "highway": "footway"}, False)[0], 3)
        self.assertIsNone(classify({"highway": "primary", "tunnel": "yes"}, False))
        self.assertEqual(classify({"leisure": "swimming_pool"}, True)[0], 2)
        self.assertIsNone(classify({"natural": "water", "intermittent": "yes"}, True))

    def test_chart_requires_all_intervals(self):
        with TemporaryDirectory() as root:
            f = Path(root) / "data.json"
            f.write_text(
                json.dumps(
                    [{"date": "12/1/2026", "time": "4:05:00 PM", "interval_data": 0.12}]
                )
            )
            with self.assertRaises(ValueError):
                window(f, "dec")


if __name__ == "__main__":
    unittest.main()
