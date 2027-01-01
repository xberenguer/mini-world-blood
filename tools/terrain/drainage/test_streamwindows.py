"""Offline checks. Set STREAMWINDOWS_BASE and STREAMWINDOWS_DIR for the pinned data."""

import os
import unittest
from itertools import pairwise
from pathlib import Path
from unittest.mock import patch

from . import streamwindows as sw

START, END = sw.WINDOWS["oct26"]
CUTOFF = sw.stamp("2027-01-01T13:43:05.273Z")


def sample(**changes):
    point = [-115.04, 36.11]
    record = {
        "time_series_id": "local",
        "parameter_code": "00060",
        "statistic_id": "00011",
        "unit_of_measure": "ft^3/s",
        "time": "2026-10-11T00:00:00-07:00",
        "last_modified": "2026-10-12T07:00:01Z",
        "value": "10",
        "approval_status": "Approved",
        "qualifier": None,
    }
    record.update(changes)
    item = {
        "properties": record,
        "geometry": {"type": "Point", "coordinates": point},
    }
    return sw._sample(item, ("local", point, 300), START, END, END + 1000)


class Policy(unittest.TestCase):
    def test_registered_sites_and_dst(self):
        self.assertEqual(len(sw.SITES), 13)
        self.assertIn("USGS-094196781", sw.SITES)
        self.assertIn("USGS-09419749", sw.SITES)
        self.assertNotIn("USGS-09419756", sw.SITES)
        self.assertEqual(sw.iso(START), "2026-10-11T07:00:00Z")
        self.assertEqual(sw.iso(sw.WINDOWS["sep23"][0]), "2023-09-01T07:00:00Z")
        self.assertEqual(sw.iso(sw.WINDOWS["dec26"][0]), "2026-12-26T08:00:00Z")

    def test_exact_clock_and_litres(self):
        self.assertEqual(sample(), (START // 1000, 283, ""))
        self.assertEqual(
            sample(
                time="2026-10-11T07:03:31Z", approval_status="Provisional", value="0"
            ),
            (START // 1000 + 211, 0, ""),
        )
        self.assertEqual(sample(time="2026-10-12T06:55:00Z")[1], 283)
        self.assertEqual(sample(time="2026-10-12T06:56:00Z")[2], "partial")

    def test_no_stage_wrong_series_or_future(self):
        for key, bad in [
            ("statistic_id", "00003"),
            ("parameter_code", "00065"),
            ("unit_of_measure", "ft"),
            ("time_series_id", "other"),
            ("time", "2026-10-11T07:00:00.001Z"),
            ("time", "2026-10-11T06:59:59Z"),
            ("time", "2026-10-12T07:00:00Z"),
            ("time", "2026-10-11T08:00:00"),
            ("last_modified", "2026-10-11T06:59:59Z"),
            ("last_modified", "2026-10-12T07:00:02Z"),
        ]:
            with self.subTest(key=key, value=bad), self.assertRaises(ValueError):
                sample(**{key: bad})

    def test_holds_never_become_zero(self):
        for value in ["", None, "NaN", "-0.01", "inf", "2000000"]:
            self.assertIsNone(sample(value=value)[1])
        for flag in ["ESTIMATED", "FORCEINTERPOLATION", "UNKNOWN"]:
            self.assertEqual(sample(qualifier=[flag])[1:], (None, flag))
        self.assertEqual(sample(approval_status="Unknown")[2], "unverified")

    def test_short_burst_cannot_bleed_across_hold(self):
        rows = [(0, 0, ""), (300, 25, ""), (360, 26, ""), (420, None, "ESTIMATED")]
        kept, intervals, holds = sw._select(rows[::-1], 300)
        self.assertEqual(kept, [(0, 0, None)])
        self.assertEqual(intervals[60], 2)
        self.assertEqual(holds, {"interrupted": 2, "ESTIMATED": 1})
        with self.assertRaisesRegex(ValueError, "duplicate"):
            sw._select(rows + [(420, 0, "")], 300)

    def test_no_latest_endpoint(self):
        entry = {"window": "oct26", "url": sw.OGC + "latest-continuous/items"}
        with self.assertRaisesRegex(ValueError, "historical"):
            sw._page(None, entry, {}, CUTOFF)


@unittest.skipUnless(
    os.getenv("STREAMWINDOWS_BASE") and os.getenv("STREAMWINDOWS_DIR"),
    "private discharge edition not supplied",
)
class Registered(unittest.TestCase):
    def setUp(self):
        self.base = Path(os.environ["STREAMWINDOWS_BASE"])
        self.folder = Path(os.environ["STREAMWINDOWS_DIR"])
        self.rivers = sw.Discharge(self.base)
        self.original = self.rivers.rows.copy()

    def attach(self, cutoff=CUTOFF):
        with patch("socket.socket.connect", side_effect=AssertionError("offline")):
            return sw.attach(self.rivers, self.base, self.folder, as_of_ms=cutoff)

    def test_publication_and_integrity_before_mutation(self):
        with self.assertRaisesRegex(ValueError, "cutoff"):
            self.attach(CUTOFF - 1)
        with (
            patch.object(sw, "EDITION", "0" * 64),
            self.assertRaisesRegex(ValueError, "edition"),
        ):
            self.attach()
        manifest = sw._pinned(self.folder / "manifest.json", sw.EDITION)
        page = manifest["pages"][0] | {"sha256": "f" * 64}
        with self.assertRaisesRegex(ValueError, "changed USGS"):
            sw._page(self.folder, page, {page["window"]: set()}, CUTOFF)
        self.rivers.periods["USGS-09419753"] = 900
        with self.assertRaisesRegex(ValueError, "registration"):
            self.attach()
        self.assertEqual(self.rivers.rows, self.original)

    def test_replay(self):
        info = self.attach()
        for label, expected in [
            ("sep23", (4187, 3058)),
            ("oct26", (2999, 2963)),
            ("dec26", (18485, 18480)),
        ]:
            parts = [info[label, k] for k in sw.SITES]
            self.assertEqual(
                (sum(i.reported for i in parts), sum(i.added for i in parts)), expected
            )
            for part in parts:
                self.assertEqual(part.reported, part.added + sum(part.held.values()))
                self.assertEqual(sum(part.approval.values()), part.reported)
        self.assertEqual(info["sep23", "USGS-094196783"].added, 0)
        self.assertEqual(info["oct26", "USGS-09419745"].intervals_s[60], 160)
        self.assertEqual(info["oct26", "USGS-09419747"].held["ESTIMATED"], 36)
        self.assertEqual(info["dec26", "USGS-09419749"].held["partial"], 1)
        self.assertEqual(self.rivers.periods["USGS-09419696"], 300)
        for key, old in self.original.items():
            rows = self.rivers.rows[key]
            if key not in sw.SITES:
                self.assertIs(rows, old)
                continue
            self.assertTrue(set(old) <= set(rows))
            self.assertTrue(all(a[0] < b[0] for a, b in pairwise(rows)))
            self.assertTrue(
                all(
                    t > 0 and 0 <= q <= 57000000 and code is None for t, q, code in rows
                )
            )
        exact = sw.stamp("2023-09-01T14:33:31Z") // 1000
        self.assertIn(
            (exact, round(96.1 * 28.316846592), None), self.rivers.rows["USGS-09419665"]
        )
        first = self.rivers.rows.copy()
        with self.assertRaisesRegex(ValueError, "overlapping"):
            self.attach()
        self.assertEqual(self.rivers.rows, first)


if __name__ == "__main__":
    unittest.main()
