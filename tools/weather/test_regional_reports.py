"""Offline checks for the fixed public IEM query and replay boundaries."""
from hashlib import sha256
from pathlib import Path
from tempfile import TemporaryDirectory
import unittest
from unittest.mock import MagicMock, patch
from urllib.parse import parse_qs, urlsplit

import regional_reports as reports

DATE = 1707170160
SPAN = ("2024-02-04T22:30Z", "2024-02-06T00:00Z")
ROW = b"LAX,2024-02-05 21:56,OVC,M,M,M,700,M,M,M,RA,8,230,M,54.0,2.5,0.07\n"
TABLE = reports.HEADER + ROW


class Reports(unittest.TestCase):
    def test_replay_intervals_are_disjoint_and_fit_the_native_import(self):
        intervals = reports.INTERVALS
        self.assertEqual(len(intervals), 21)
        self.assertTrue(all(a < b for a, b, *_ in intervals))
        self.assertTrue(all(a[1] <= b[0] for a, b in zip(intervals, intervals[1:])))
        size = sum(item[2] for item in intervals) - (len(intervals)-1)*len(reports.HEADER)
        self.assertEqual(size, 597725)
        self.assertEqual(size, reports.ARCHIVE_BYTES)
        reports.validate(reports.HEADER + ROW*448, *SPAN)
        with self.assertRaises(ValueError):
            reports.validate(reports.HEADER + ROW*449, *SPAN)
        reports.validate(reports.HEADER + ROW*512, *SPAN, archive=True)
        with self.assertRaises(ValueError):
            reports.validate(reports.HEADER + ROW*513, *SPAN, archive=True)

    def test_request_uses_fixed_fields_and_previous_ninety_minutes(self):
        self.assertEqual(reports.bounds(DATE), SPAN)
        self.assertEqual(reports.bounds(1709251200), ("2024-02-29T22:30Z","2024-03-02T00:00Z"))
        url = urlsplit(reports.endpoint(*SPAN))
        self.assertEqual(url.netloc, "mesonet.agron.iastate.edu")
        self.assertEqual(url.scheme, "https")
        query = parse_qs(url.query)
        self.assertEqual(query["data"], reports.FIELDS.split(","))
        self.assertEqual(query["station"], [reports.STATIONS])
        self.assertEqual(len(set(reports.STATIONS.split(","))), 32)
        self.assertEqual(query["latlon"], ["no"])
        self.assertEqual(query["tz"], ["Etc/UTC"])
        self.assertEqual(query["report_type"], ["3,4"])
        self.assertEqual(query["sts"]+query["ets"], list(SPAN))

    @patch.object(reports, "urlopen")
    def test_fetch_checks_status_identity_and_cap(self, opening):
        response = MagicMock(status=200)
        link = reports.endpoint(*SPAN)
        response.geturl.return_value = link
        response.read.return_value = TABLE
        opening.return_value.__enter__.return_value = response
        self.assertEqual(reports.fetch(*SPAN), TABLE)
        response.read.assert_called_once_with(reports.MAX_BYTES+1)
        req = opening.call_args.args[0]
        self.assertEqual(req.full_url, link)
        self.assertIsNone(req.data)
        self.assertEqual(req.get_header("Accept-encoding"), "identity")
        for status, url in [(429,link), (200,link+"#unexpected")]:
            response.geturl.return_value = url
            response.status = status
            with self.assertRaises(ValueError):
                reports.fetch(*SPAN)

    def test_reject_out_of_window_unexpected_or_overlong_lines(self):
        self.assertEqual(reports.validate(TABLE,*SPAN),TABLE)
        for raw in (b"", reports.HEADER, TABLE[:-1], TABLE.replace(b"LAX", b"ABC"),
                    TABLE.replace(b"05 21:56", b"06 00:00"), TABLE.replace(b"05 21:56", b"04 22:29"),
                    TABLE.replace(b"05 21:56", b"05 26:00"), TABLE.replace(b"RA", b"<RA>"),
                    TABLE.replace(b"RA", b"RA,BR"), TABLE.replace(b"RA", b"R"*256),
                    b"x"*reports.MAX_BYTES+TABLE):
            with self.assertRaises(ValueError):
                reports.validate(raw,*SPAN)

    def test_external_fresh_destination_only(self):
        with TemporaryDirectory() as tmp:
            dst = Path(tmp) / "weather.csv"
            reports.write(dst, TABLE)
            with self.assertRaises(ValueError):
                reports.write(dst, b"new")
            alias = dst.with_suffix(".tmp")
            alias.symlink_to(dst)
            with self.assertRaises(ValueError):
                reports.write(alias,b"ignore")
            self.assertEqual(dst.read_bytes(), TABLE)
            with self.assertRaises(ValueError):
                reports.external(reports.ROOT / "new.csv")

    @patch.object(reports,"fetch",side_effect=AssertionError("network in offline test"))
    def test_no_network_for_missing_invalid_or_changed_offline_input(self, _):
        with self.assertRaises(ValueError):
            reports.replay(offline=True)
        digest = sha256(TABLE).hexdigest()
        with TemporaryDirectory() as tmp, patch.object(reports, "INTERVALS", [(*SPAN,len(TABLE),digest)]):
            folder = Path(tmp)
            item = folder / (digest+".csv")
            for data in (None,TABLE[:-1],TABLE.replace(b"LAX",b"LAS")):
                if data is not None:
                    item.write_bytes(data)
                with self.assertRaises(ValueError):
                    reports.replay(folder, offline=True)
            item.unlink()
            (folder / "other").write_bytes(TABLE)
            item.symlink_to(folder / "other")
            with self.assertRaises(ValueError):
                reports.replay(folder, offline=True)


if __name__ == "__main__":
    unittest.main()
