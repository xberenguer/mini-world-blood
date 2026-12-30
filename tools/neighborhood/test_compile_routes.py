"""Local numeric tools. No map, address or vehicle observations needed."""

from io import StringIO
from pathlib import Path
import tempfile
import unittest

from . import compile_routes as compiler
from .home_paths import BRAKE, Unresolved
from .test_home_detours import fixture


def example():
    n = fixture()
    n.blocks[1].units = 4.625
    n.blocks[1].population = 12.7
    n.tags.clear()
    return n


class Pack(unittest.TestCase):
    def test_both_legs_contiguous_controlled_and_timeless(self):
        n = example()
        out = StringIO()
        data, report, used = compiler.encode(n, out)
        self.assertEqual(report["blocks"], 3)
        self.assertEqual(report["routes"], 1)
        self.assertEqual(report["milli_units"], 4625)
        self.assertEqual(report["status"]["no local frontage estimate"], 2)
        self.assertEqual(set(used), {1, 2, 3})
        self.assertIn("1\t0\tok\t1,2,3\t-3,-2,-1", out.getvalue())
        magic, routes, knots, offset, peak, units, rwidth, pwidth = compiler.HEADER.unpack_from(data)
        self.assertEqual(
            (magic, routes, offset, units, rwidth, pwidth), (b"VNH1", 1, 72, 4625, 40, 12)
        )
        self.assertEqual(offset + knots * pwidth, len(data))
        first, back, last, x0, y0, x1, y1, units, population, flags = compiler.RECORD.unpack_from(
            data, 32
        )
        self.assertEqual((first, last, units, population, flags), (0, knots, 4625, 12700, 0))
        self.assertTrue(first + 1 < back < last - 1)
        points = list(compiler.KNOT.iter_unpack(data[offset:]))
        self.assertEqual(max(points[back - 1][2], points[last - 1][2]), peak)
        for leg in points[:back], points[back:]:
            compiler.hazard(leg)
            self.assertTrue(all(x0 <= x <= x1 and y0 <= y <= y1 for x, y, t in leg))

    def test_replay_byte_equal(self):
        self.assertEqual(
            compiler.encode(example(), StringIO()), compiler.encode(example(), StringIO())
        )

    def test_refuses_wrong_way_disconnected_and_missing_exit(self):
        n = example()
        with self.assertRaises(ValueError):
            compiler.route_check(n, 1, (1, 3), (-3, -2, -1))
        n.blocks[1].dirs = 1
        with self.assertRaises(ValueError):
            compiler.route_check(n, 1, (1, 2, 3), (-3, -2, -1))
        n.port.clear()
        with self.assertRaises(ValueError):
            compiler.route_check(n, 1, (1, 2, 3), (-3, -2, -1))

    def test_rejects_plate_and_broken_dwell(self):
        start = (-501 * 64, 0, 0)
        end = (-500 * 64, 0, 1450)
        with self.assertRaises(Unresolved):
            compiler.hazard([start, (33, 77, 500)])
        with self.assertRaises(Unresolved):
            compiler.hazard([start, (99999999, 0, 500)])
        with self.assertRaises(ValueError):
            compiler.hazard([start, end, end])
        with self.assertRaises(ValueError):
            compiler.hazard([start, (*start[:2], 1100), end])
        compiler.hazard([(*start[:2], BRAKE), (*start[:2], 1100), end])

    def test_status_for_held_signal_and_no_frontal_demand(self):
        n = example()
        n.tags[3] = {"highway": "traffic_signals"}
        out = StringIO()
        _, r, used = compiler.encode(n, out)
        self.assertEqual(r["routes"], 0)
        self.assertEqual(used, {})
        self.assertIn("signal review", out.getvalue())
        self.assertEqual(len(out.getvalue().splitlines()), 4)

    def test_rejects_changed_survey_before_loading_roads(self):
        with tempfile.TemporaryDirectory() as tmp:
            table = Path(tmp) / "owners.tsv"
            table.write_text("bad data")
            with self.assertRaisesRegex(ValueError, "reviewed edition"):
                compiler.network(Path(tmp) / "absent", table, table)
