"""Offline USGS checks. Supply the private directory to also test its pinned archive."""

import gzip
import json
import sqlite3
import sys
import unittest
from pathlib import Path
from unittest.mock import patch

from . import usgs as c
from . import usgs_fetch as u


class Policy(unittest.TestCase):
    def test_clock(self):
        self.assertEqual(u.midnight("2026-12-01"), u.stamp("2026-12-01T08:00:00Z"))
        self.assertEqual(u.midnight("2026-07-01"), u.stamp("2026-07-01T07:00:00Z"))
        self.assertEqual(
            u.stamp("2026-12-02T01:40:00-08:00"), u.stamp("2026-12-02T09:40:00Z")
        )
        self.assertRaises(ValueError, u.stamp, "2026-12-02T01:40")

    def test_qualification(self):
        self.assertEqual(c.assess("0.00", "Provisional", None, 0), (0.0, ""))
        self.assertEqual(c.assess("-0.08", "Approved", []), (-0.08, ""))
        for flag in ("ESTIMATED", "FORCEINTERPOLATION", "DISCONTINUED", "UNRECOGNIZED"):
            self.assertEqual(c.assess("10", "Approved", [flag]), (10.0, flag))
        for raw in (None, "", "NaN", "inf", "Ice"):
            self.assertEqual(c.assess(raw, "Approved", None), (None, "missing"))
        self.assertEqual(c.assess("9", "unknown", None)[1], "unverified")

    def test_expiry(self):
        def hold(ms):
            return c.assess("5", "Provisional", None, ms)[1]

        self.assertEqual(hold(c.MAX_AGE - 1), "")
        self.assertEqual(hold(c.MAX_AGE), "expired")
        self.assertEqual(hold(-1), "future")

    def test_identity_units_window(self):
        t = "2026-12-02T09:40:00Z"
        fields = {
            "monitoring_location_id": "USGS-1",
            "parameter_code": "00065",
            "unit_of_measure": "ft",
            "statistic_id": "00011",
        }
        m = {"x": {"geometry": "p", "properties": fields}}
        p = dict(
            fields,
            time=t,
            time_series_id="x",
            approval_status="Approved",
            qualifier=None,
            method_category=None,
            last_modified=t,
            value="1.00",
        )
        ed = {"start_ms": u.stamp(t), "end_ms": u.stamp(t) + 1000}

        def read(**changes):
            f = {"id": "y", "geometry": "p", "properties": dict(p, **changes)}
            return c.observe(f, "history", {"number": 1}, ed, m)

        self.assertEqual(read()[3:5], ("1.00", 1.0))
        for k, v in (
            ("time", "2026-12-02T09:40:01Z"),
            ("unit_of_measure", "m"),
            ("monitoring_location_id", "USGS-2"),
            ("time_series_id", "y"),
            ("statistic_id", "00003"),
            ("parameter_code", "00060"),
        ):
            self.assertRaises(ValueError, read, **{k: v})

    def test_pins_and_continuations(self):
        self.assertRaises(ValueError, c.pin_path, Path("."), "../escape")
        with patch.object(Path, "read_bytes", return_value=b"changed"):
            self.assertRaises(ValueError, u.load, Path("0" * 64 + ".json"))
        prefix = u.OGC + "continuous/items"
        self.assertTrue(u.safe_url(prefix + "?cursor=abc", prefix))
        self.assertFalse(u.safe_url(prefix + "-other?cursor=abc", prefix))
        self.assertFalse(u.safe_url("https://example.org/items", prefix))


class Archive(unittest.TestCase):
    folder = None

    @classmethod
    def setUpClass(cls):
        if not cls.folder:
            raise unittest.SkipTest("supply an archive directory")
        cls.report = json.loads((cls.folder / c.REPORT).read_bytes())
        cls.db = sqlite3.connect(
            (cls.folder / c.DB).resolve().as_uri() + "?mode=ro", uri=True
        )
        cls.addClassCleanup(cls.db.close)

    def test_integrity(self):
        with patch.object(u, "get", side_effect=AssertionError("offline")):
            c.verify(self.folder, self.report)

    def test_point_and_reach(self):
        with gzip.open(self.folder / c.LAYERS, "rb") as f:
            lines = json.load(f)["features"]
        self.assertEqual(len(lines), self.report["counts"]["flowlines"])
        self.assertEqual(
            self.db.execute(
                """SELECT main_order FROM sites JOIN flowlines USING(comid)
                                          WHERE site=?""",
                (u.OUTLET,),
            ).fetchone(),
            (0,),
        )
        self.assertEqual(
            self.db.execute("""SELECT count(*) FROM sites
            WHERE (comid IS NULL)<>(nldi_offset_m IS NULL)""").fetchone(),
            (0,),
        )
        ed = u.load(c.pin_path(self.folder, self.report["edition"]))
        refs = {
            f["id"]: f["properties"]["comid"]
            for _, f in u.rows(self.folder, ed, "index")
        }
        for site, comid in self.db.execute("SELECT site,comid FROM sites"):
            self.assertEqual(comid, refs.get(site))

    def test_snapshot(self):
        asof = self.report["as_of_ms"]
        invalid = self.db.execute(
            """SELECT count(*) FROM current WHERE
         NOT (t_ms<=? AND ?<expires_ms) OR (stage_ft IS NULL AND flow_cfs IS NULL)""",
            (asof, asof),
        )
        self.assertEqual(invalid.fetchone(), (0,))
        self.assertEqual(
            self.db.execute("""SELECT count(*) FROM samples WHERE hold<>'' AND value IS NOT NULL
                      OR flags<>'' AND hold=''""").fetchone(),
            (0,),
        )
        totals = self.db.execute(
            "SELECT count(stage_ft)+count(flow_cfs) FROM history"
        ).fetchone()
        n = self.report["counts"]
        self.assertEqual(totals, (n["history_records"] - n["history_held"],))

    def test_no_cross_time_pairing(self):
        for view, source in (("current", "latest"), ("history", "history")):
            for col, code in (("stage_ft", "00065"), ("flow_cfs", "00060")):
                exported = self.db.execute(
                    f"SELECT site,t_ms,{col} FROM {view} WHERE {col} IS NOT NULL"
                )
                observed = self.db.execute(
                    """SELECT site,t_ms,value FROM samples
                    WHERE batch=? AND code=? AND hold=''""",
                    (source, code),
                )
                self.assertTrue(set(exported) == set(observed))

    def test_december_wash(self):
        original = c.pin_path(
            self.folder,
            "4d00c9245dd3608897c38930e405a9f18d3661d8d68ff17d6d8dae2366b06156",
        )

        def history(path):
            return [
                p["sha256"] for p in u.load(path)["pages"] if p["group"] == "history"
            ]

        if not original.exists() or history(original) != history(
            c.pin_path(self.folder, self.report["edition"])
        ):
            self.skipTest("different storm source pages")
        self.assertEqual(
            self.report["sha256"]["history.csv"],
            "1e3126dd999f44eac42b11e3c4ca048b0bcd5de402e506b624e25642882e26f0",
        )
        for station, clock, expected in (
            ("094196781", "01:40", (13.4, 1970, 1970, "")),
            ("09419700", "02:22:30", (9.2, 9910, 9910, "")),
            ("09419756", "03:15", (33.23, 9230, 9230, "")),
            ("09419800", "04:25", (13.5, None, 9490, "ESTIMATED")),
            ("09419696", "01:35", (None, None, 5260, "ESTIMATED")),
        ):
            t = u.stamp("2026-12-02T" + clock + "-08:00")
            sample = self.db.execute(
                """SELECT stage_ft,flow_cfs,reported_cfs,flow_hold
                                    FROM history WHERE site=? AND t_ms=?""",
                ("USGS-" + station, t),
            )
            self.assertEqual(sample.fetchone(), expected)
        self.assertEqual(
            self.db.execute(
                """SELECT count(*) FROM history WHERE site='USGS-09419749'
                          AND reported_cfs IS NOT NULL AND t_ms>? AND t_ms<?""",
                (u.stamp("2026-12-02T07:00Z"), u.stamp("2026-12-02T18:45Z")),
            ).fetchone(),
            (0,),
        )


if __name__ == "__main__":
    c.network.limits()
    if len(sys.argv) > 1 and not sys.argv[1].startswith("-"):
        Archive.folder = Path(sys.argv.pop(1))
    unittest.main()
