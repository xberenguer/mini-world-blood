"""Offline checks using synthetic, deliberately out-of-order WSH1 inputs."""

from datetime import datetime, timezone
import json
from pathlib import Path
import struct
import unittest
from unittest.mock import patch

if __package__:
    from . import flamingo as wash
else:
    import flamingo as wash


def series(code):
    rows = []
    for i in reversed(range(wash.COUNT)):
        instant = datetime.fromtimestamp(wash.FIRST + wash.STEP * i, timezone.utc)
        value = i + (123 if code == "00060" else 400)
        rows.append({"properties": {
            "monitoring_location_id": "USGS-" + wash.SITE, "parameter_code": code,
            "time": instant.isoformat(), "value": f"{value // 100}.{value % 100:02d}",
            "statistic_id": "00011", "unit_of_measure": wash.UNITS[code],
            "approval_status": "Approved", "qualifier": None}})
    return {"features": rows}


class FlamingoWash(unittest.TestCase):
    def test_time_order_and_pairing(self):
        with patch.object(Path, "read_bytes", side_effect=[
                json.dumps(series(code)).encode() for code in ("00060", "00065")]):
            data = wash.pack(Path("."))
        self.assertEqual(len(data), 2540)
        self.assertEqual(struct.unpack_from("<4sIII", data), (b"WSH1", 94196781, 1706988600, 300))
        for i in range(631):
            self.assertEqual(struct.unpack_from("<HH", data, 16 + i * 4), (123 + i, 400 + i))
        for payload in (data[:10], data + b"x", data):
            with self.assertRaises(ValueError):
                wash.verify(payload)

    def test_reject_missing_duplicate_or_unapproved_measurements(self):
        valid = series("00060")
        row = valid["features"][0]["properties"]
        for key, change in (
                ("time", valid["features"][1]["properties"]["time"]),
                ("time", "2024-02-06T00:00:00"), ("time", "2024-02-06T00:01:00Z"),
                ("monitoring_location_id", "USGS-000000000"), ("parameter_code", "00065"),
                ("approval_status", "Provisional"), ("statistic_id", "00003"),
                ("unit_of_measure", "m^3/s"), ("qualifier", ["ESTIMATED"]),
                ("value", None), ("value", "0.001"), ("value", "-0.01"), ("value", "655.36")):
            with self.subTest(key=key, change=change), patch.dict(row, {key: change}), \
                    patch.object(Path, "read_bytes", return_value=json.dumps(valid).encode()), \
                    self.assertRaises(ValueError):
                wash.samples(Path("."), "00060")
        valid["features"].pop()
        with patch.object(Path, "read_bytes", return_value=json.dumps(valid).encode()), \
                self.assertRaises(ValueError):
            wash.samples(Path("."), "00060")


if __name__ == "__main__":
    unittest.main()
