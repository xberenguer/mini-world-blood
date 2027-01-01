"""Offline synthetic checks. Run with python3 -B tools/terrain/test_waterlevels.py."""

import csv
import datetime as dt
import io
import tempfile
import unittest
from contextlib import redirect_stdout
from pathlib import Path
from unittest.mock import Mock, patch

if __package__:
    from . import waterlevels as w
else:
    import waterlevels as w


def record(data):
    return {
        "url": w.ROOT + "/example",
        "fetched": "2027-01-01T12:00:00+00:00",
        "data": data,
    }


class StageTests(unittest.TestCase):
    def test_pacific_offsets(self):
        for wall, z in (
            ("2026-09-01T00:00", "2026-09-01T07:00"),
            ("2026-11-01T00:00", "2026-11-01T07:00"),
            ("2026-11-01T02:00", "2026-11-01T10:00"),
            ("2026-12-02T01:24", "2026-12-02T09:24"),
            ("2027-01-01T02:00", "2027-01-01T10:00"),
        ):
            expected = int(dt.datetime.fromisoformat(z + "+00:00").timestamp()) * 1000
            self.assertEqual(w.epoch_ms(dt.datetime.fromisoformat(wall)), expected)
        for wall in ("2026-11-01T01:00", "2026-11-01T01:30", "2026-03-08T02:30"):
            with self.assertRaises(ValueError):
                w.epoch_ms(dt.datetime.fromisoformat(wall))

    def test_report_clock_signed_and_identity(self):
        data = {
            "stn_id": "4478",
            "stn_name": w.SITES[4478][1],
            "depth": "-0.11",
            "enddatevalue": "8.50",
            "lastreport": "1/1/2027 12:00:13 AM",
        }
        site, oid, stamp, feet, quality, _ = w.snapshot(4478, record(data))
        self.assertEqual((site, oid, feet), (4478, 126, -0.11))
        self.assertEqual(dt.datetime.fromtimestamp(stamp / 1000, w.UTC).hour, 8)
        self.assertTrue(quality.endswith("_negative"))
        for invalid in (
            {"stn_id": "4479"},
            {"stn_name": "Other WL"},
            {"lastreport": ""},
            {"lastreport": "1/1/2027 9:00:00 AM"},
            {"depth": "NaN"},
            {"depth": None},
            {"depth": True},
        ):
            with self.assertRaises(ValueError):
                w.snapshot(4478, record(data | invalid))

    def test_verified_pair_not_rain(self):
        entries = ["4478 ? Sample DB WL", "4479 ? Sample DB Rain"]
        sensors = w.water_sensors(entries)
        self.assertEqual(sensors, {4478: "Sample DB WL"})
        attrs = {"OBJECTID": 126, "FACNAME": "COUNTY BASIN", "STATUS": "COM"}
        with patch.dict(
            w.SITES, {4478: (126, "Sample DB WL", "COUNTY BASIN")}, clear=True
        ):
            w.match_basins([{"attributes": attrs}], sensors)
            for changed in (
                {"OBJECTID": 127},
                {"STATUS": "PLN"},
                {"FACNAME": "OTHER"},
            ):
                with self.assertRaises(ValueError):
                    w.match_basins([{"attributes": attrs | changed}], sensors)
            with self.assertRaises(ValueError):
                w.match_basins([{"attributes": attrs}], {4478: "Rain"})

    def test_inclusive_end_and_duplicate_fall(self):
        start = dt.datetime(2026, 11, 1)
        data = [
            {"date": "11/1/2026", "time": f"{h}:00:00 AM", "interval_data": h}
            for h in (1, 1, 2, 3)
        ]
        issues = []
        rows = w.interval_rows(
            4478, record(data), 3600, start, start.replace(hour=3), issues
        )
        self.assertEqual([r[3] for r in rows], [2, 3])
        self.assertEqual(len(issues), 2)
        self.assertTrue(all("ambiguous" in i[3] for i in issues))

    def test_missing_and_duplicate_are_never_zeros(self):
        start = dt.datetime(2026, 12, 2)
        data = [
            {"date": "12/2/2026", "time": f"12:0{m}:00 AM", "interval_data": ft}
            for m, ft in [(0, 1), (1, 2), (1, 3), (2, None), (3, 0)]
        ]
        issues = []
        rows = w.interval_rows(
            4478, record(data), 60, start, start.replace(minute=3), issues
        )
        self.assertEqual([r[3] for r in rows], [0])
        self.assertEqual(len(issues), 4)

    def test_splits(self):
        for step in (60, 3600):
            windows = [(a, b) for s, a, b in w.windows(4478) if step == s]
            for first, last in windows:
                self.assertLess(
                    (w.epoch_ms(last) - w.epoch_ms(first)) / (1000 * step), 200
                )
            self.assertEqual([b for a, b in windows[:-1]], [a for a, b in windows[1:]])

    def test_offline_miss(self):
        with (
            tempfile.TemporaryDirectory() as folder,
            patch.object(w.urllib.request, "urlopen") as net,
        ):
            collector = w.Collector(Path(folder), offline=True)
            with self.assertRaises(FileNotFoundError):
                collector.current(4478)
            net.assert_not_called()

    def test_undated_zero_is_not_an_observation(self):
        collector = Mock()
        sites = {4478: (126, "Example DB WL", "EXAMPLE BASIN")}
        collector.fetch.return_value = record(["4478 ? Example DB WL"])
        collector.current.return_value = record(
            {
                "stn_id": "4478",
                "stn_name": "Example DB WL",
                "lastreport": "",
                "depth": "0.00",
            }
        )
        features = [
            {
                "attributes": {
                    "OBJECTID": 126,
                    "FACNAME": "EXAMPLE BASIN",
                    "STATUS": "COM",
                }
            }
        ]
        with (
            tempfile.TemporaryDirectory() as folder,
            patch.dict(w.SITES, sites, clear=True),
        ):
            output = Path(folder)
            with redirect_stdout(io.StringIO()):
                w.export(output, collector, features)
            with (output / "current.csv").open() as f:
                self.assertEqual(list(csv.reader(f)), [list(w.FIELDS)])
            self.assertIn("no lastreport", (output / "issues.csv").read_text())
            collector.fetch.assert_called_once_with("directory", w.DIRECTORY)


if __name__ == "__main__":
    unittest.main()
