#!/usr/bin/env python3
"""Reproduce SPV1 using approved measurements below Sepulveda Dam, 3–7 Feb 2024."""

import argparse
from datetime import datetime, timezone
from decimal import Decimal
import hashlib
import json
from pathlib import Path
import struct
from urllib.parse import urlencode

SITE = 11092450
FIRST = 1706947200
STEP = 900
COUNT = 385
HEADER = struct.pack("<4sIII", b"SPV1", SITE, FIRST, STEP)
UNITS = {"00060": "ft^3/s", "00065": "ft", "63160": "ft"}
DIGEST = "3d1e1d4a2caa559fc170f837a91c5fc0961f944b27f2dce55f0ee6ef629e1afe"


def sources():
    base = "https://api.waterdata.usgs.gov/ogcapi/v1/collections/continuous/items?"
    for code in UNITS:
        yield code + ".json", base + urlencode(dict(monitoring_location_id=f"USGS-{SITE}",
            parameter_code=code, datetime="2024-02-03T08:00:00Z/2024-02-07T08:00:00Z",
            limit=3000, f="json"))


def series(directory, code):
    data = json.loads((directory / (code + ".json")).read_bytes())
    values = {}
    for item in data["features"]:
        row = item["properties"]
        when = datetime.fromisoformat(row["time"].replace("Z", "+00:00"))
        if (row["monitoring_location_id"] != f"USGS-{SITE}" or row["parameter_code"] != code
                or row["unit_of_measure"] != UNITS[code] or row["approval_status"] != "Approved"
                or row["qualifier"] is not None or row["value"] is None or when in values
                or when.tzinfo is None):
            raise ValueError(f"{code} invalid or duplicate measurement at {when}")
        values[when] = Decimal(row["value"])
    stamps = [datetime.fromtimestamp(FIRST + STEP * k, timezone.utc) for k in range(COUNT)]
    if set(values) != set(stamps):
        raise ValueError(f"{code} expected exactly {COUNT} quarter-hour samples")
    return [values[t] for t in stamps]


def pack(directory):
    flow, stage, elevation = (series(directory, code) for code in UNITS)
    raw = bytearray(HEADER)
    for i, (q, h, z) in enumerate(zip(flow, stage, elevation)):
        if z - h != Decimal("655.13"):
            raise ValueError(f"gauge datum mismatch at record {i}")
        # Lossless over this survey. Low 20 bits in tenths of ft³/s,
        # high 12 in hundredths of a foot relative to the gauge datum.
        rate, level = q * 10, h * 100
        if not (0 <= rate < 2**20 and 0 <= level < 2**12 and int(rate) == rate and int(level) == level):
            raise ValueError(f"unrepresentable record {i}")
        raw.extend(struct.pack("<I", int(rate) | (int(level) << 20)))
    return bytes(raw)


def verify(raw):
    if len(raw) != len(HEADER) + 4 * COUNT or not raw.startswith(HEADER):
        raise ValueError("invalid SPV1 header or length")
    digest = hashlib.sha256(raw).hexdigest()
    if digest != DIGEST:
        raise ValueError(f"unexpected SPV1 SHA-256 {digest}")
    print(f"SPV1 {COUNT} samples, {len(raw)} bytes, SHA-256 {digest}")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    group = parser.add_mutually_exclusive_group(required=True)
    group.add_argument("--sources", action="store_true", help="print USGS filenames and URLs")
    group.add_argument("--build", nargs=2, type=Path, metavar=("INPUT_DIR", "OUTPUT_FILE"))
    group.add_argument("--verify", type=Path, metavar="FILE")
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
