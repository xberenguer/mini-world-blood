"""Optional offline MRMS PrecipRate input. No imagery, network or credentials."""

import datetime as dt
import gzip
import hashlib
import io
import re
import struct
from pathlib import Path

from rainbook import GRID, SIDE, UTC, check, size

# The complete grid, field, packing and bitmap sections checked in
# src/noaamrms.blood. WGS84 nearest cells use the same asymmetric GRIB edges.
GRID_SHA = "6f53bc8c5989614f441d3cc7dbd393ffe203a94b04af141cbc4589f20e51a377"
BASE = "https://noaa-mrms-pds.s3.amazonaws.com/CONUS/PrecipRate_00.00/"


def positions():
    from pyproj import Transformer

    transform = Transformer.from_crs(32611, 4326, always_xy=True)
    dx = (299.994998 - 230.005) / 6999
    dy = (54.995 - 20.005001) / 3499
    for j in range(SIDE):
        for i in range(SIDE):
            lon, lat = transform.transform(
                GRID[0] + 500 + i * 1000, GRID[1] - 500 - j * 1000
            )
            yield round((lon + 129.995) / dx), round((54.995 - lat) / dy)


def unpack(path, digest, observed, cells):
    from PIL import Image

    size(path, 3 << 20)
    gz = path.read_bytes()
    check(hashlib.sha256(gz).hexdigest() == digest, "NOAA source changed")
    with gzip.GzipFile(fileobj=io.BytesIO(gz)) as stream:
        b = stream.read((4 << 20) + 1)
    check(
        236 <= len(b) <= 4 << 20
        and b[:8] == b"GRIB\x00\x00\xd1\x02"
        and int.from_bytes(b[8:16], "big") == len(b)
        and b[-4:] == b"7777"
        and b[16:28] == bytes.fromhex("000000150100a10000ff0103")
        and b[35:37] == b"\x02\x07"
        and hashlib.sha256(b[37:170]).hexdigest() == GRID_SHA
        and int.from_bytes(b[170:174], "big") == len(b) - 174
        and b[174] == 7,
        "Unsupported CONUS GRIB2",
    )
    moment = dt.datetime(*struct.unpack_from(">H5B", b, 28), tzinfo=UTC)
    check(int(moment.timestamp()) == observed, "GRIB observation timestamp")
    # GRIB template 5.41 encodes the physical samples as unsigned 16-bit PNG.
    with Image.open(io.BytesIO(b[175:-4]), formats=["PNG"]) as image:
        check(
            image.size == (7000, 3500) and image.mode in ("I;16", "I"),
            "Unexpected rate array",
        )
        image.verify()
    with Image.open(io.BytesIO(b[175:-4]), formats=["PNG"]) as image:
        values = image.load()
        rates = [values[p] for p in cells]
    return struct.pack(
        f"<{SIDE * SIDE}H",
        *(65535 if v < 30 else min(65534, (v - 30) * 10) for v in rates),
    )


def inventory(path):
    size(path, 1 << 20)
    cells = tuple(positions())
    with Path(path).open(encoding="ascii") as stream:
        for line in stream:
            name, posted, digest, url = line.strip().split("\t")
            match = re.fullmatch(
                r"MRMS_PrecipRate_00\.00_(\d{8})-(\d{6})\.grib2\.gz", name
            )
            check(
                match and url == BASE + match[1] + "/" + name, "Unrecognized MRMS key"
            )
            moment = dt.datetime.strptime(match[1] + match[2], "%Y%m%d%H%M%S").replace(
                tzinfo=UTC
            )
            at = int(moment.timestamp())
            check(at <= int(posted) < 2**32, "MRMS publication time")
            yield at, int(posted), unpack(path.parent / name, digest, at, cells)
