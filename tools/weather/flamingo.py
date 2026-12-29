#!/usr/bin/env python3
"""Rebuild the Nellis Boulevard WSH1 replay from approved USGS values."""

import argparse
from datetime import datetime, timezone
from decimal import Decimal
import hashlib
import json
from pathlib import Path
import struct
from urllib.parse import urlencode


SITE = "094196781"
FIRST, STEP, COUNT = 1706988600, 300, 631
HEADER = struct.pack("<4sIII", b"WSH1", int(SITE), FIRST, STEP)
UNITS = {"00060": "ft^3/s", "00065": "ft"}
DIGEST = "ce22b7322c867c010ddec11bfe869d11dd478b90a847b8f2302ccbc79e0ec390"


def sources():
    base = "https://api.waterdata.usgs.gov/ogcapi/v1/collections/continuous/items?"
    for code in UNITS:
        yield code + ".json", base + urlencode(dict(
            monitoring_location_id="USGS-" + SITE, parameter_code=code,
            datetime="2024-02-03T19:30:00Z/2024-02-06T00:00:00Z", limit=900, f="json"))


def samples(directory, code):
    data = json.loads((directory / (code + ".json")).read_bytes())
    expected = [datetime.fromtimestamp(FIRST + STEP * i, timezone.utc) for i in range(COUNT)]
    values = {}
    for item in data["features"]:
        row = item["properties"]
        stamp = datetime.fromisoformat(row["time"].replace("Z", "+00:00"))
        if (row["monitoring_location_id"] != "USGS-" + SITE or row["parameter_code"] != code
                or row["statistic_id"] != "00011" or row["unit_of_measure"] != UNITS[code]
                or row["approval_status"] != "Approved" or row["qualifier"] is not None
                or row["value"] is None or stamp.tzinfo is None or stamp in values):
            raise ValueError(f"{code} invalid or duplicate observation at {stamp}")
        scaled = Decimal(str(row["value"])) * 100
        if not (0 <= scaled <= 65535 and scaled == int(scaled)):
            raise ValueError(f"{code} unrepresentable observation at {stamp}")
        values[stamp] = int(scaled)
    if set(values) != set(expected):
        raise ValueError(f"{code} expected {COUNT} five-minute readings")
    return [values[stamp] for stamp in expected]


def pack(directory):
    flow, stage = (samples(directory, code) for code in UNITS)
    return HEADER + b"".join(struct.pack("<HH", q, h) for q, h in zip(flow, stage))


def verify(raw):
    if len(raw) != len(HEADER) + 4 * COUNT or not raw.startswith(HEADER):
        raise ValueError("invalid WSH1 header or length")
    digest = hashlib.sha256(raw).hexdigest()
    if digest != DIGEST:
        raise ValueError(f"unexpected WSH1 SHA-256 {digest}")
    print(f"WSH1 {COUNT} pairs, {len(raw)} bytes, SHA-256 {digest}")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    mode = parser.add_mutually_exclusive_group(required=True)
    mode.add_argument("--sources", action="store_true", help="print USGS filenames and URLs")
    mode.add_argument("--build", nargs=2, type=Path, metavar=("INPUT_DIR", "OUTPUT_FILE"))
    mode.add_argument("--verify", type=Path, metavar="FILE")
    args = parser.parse_args()
    try:
        if args.sources:
            for name, url in sources():
                print(name, url)
        elif args.build:
            directory, target = args.build
            raw = pack(directory)
            verify(raw)
            with target.open("xb") as output:
                output.write(raw)
        else:
            verify(args.verify.read_bytes())
    except (ValueError, KeyError, ArithmeticError, OSError) as error:
        parser.error(str(error))
