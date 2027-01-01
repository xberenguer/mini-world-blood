#!/usr/bin/env python3
"""Offline Vegas RNB1 writer. Supply routine IEM reports and optional local MWX1 or MRMS."""

import argparse
import csv
import datetime as dt
import hashlib
import json
import os
import re
import struct
import sys
import tempfile
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
UTC = dt.UTC
STATIONS = ("HND", "LAS", "VGT", "LSV")
MINUTES = (56, 56, 53, 55)
HEAD = struct.Struct("<4s15I")
ROW = struct.Struct("<IIHBB")
PLANE = struct.Struct("<III")
MWX_SIZE = 983172
SIDE = 96
STRIDE = PLANE.size + 2 * SIDE * SIDE
LIMIT = 40 * 1024**2
GRID = (608000, 4032000, SIDE, SIDE, 1000, ROW.size, STRIDE, 0)
TRACE = 65535
try:
    from google_crc32c import value as crc32c
except ImportError:

    def _word(x):
        for _ in range(8):
            x = (x >> 1) ^ (0x82F63B78 if x & 1 else 0)
        return x

    _CRC = tuple(map(_word, range(256)))

    def crc32c(data):
        value = 0xFFFFFFFF
        for byte in data:
            value = (value >> 8) ^ _CRC[(value ^ byte) & 255]
        return value ^ 0xFFFFFFFF


def check(ok, detail):
    if not ok:
        raise ValueError(detail)


def size(path, limit):
    check(not path.is_symlink() and path.is_file(), f"Expected a regular file: {path}")
    n = path.stat().st_size
    check(0 < n <= limit, f"Bad input length: {path}")
    return n


def weather(codes):
    rain = 0
    frozen = False
    for word in codes.split():
        if word.startswith("VC"):
            continue
        if re.search("SN|PL|SG|FZ|IC", word):
            frozen = True
        if "RA" in word or "DZ" in word:
            rain = max(
                rain, 1 if word.startswith("-") else 3 if word.startswith("+") else 2
            )
    return 4 if frozen else rain


def remark(text):
    matches = re.findall(r"(?<!\S)P([0-9]{4}|////)(?=\s|$)", text)
    check(len(matches) <= 1, "Ambiguous METAR P group")
    if not matches:
        return None
    if matches[0] == "////":
        return -1
    return int(matches[0]) or TRACE


def iem(path):
    """IEM ASOS onlycomma UTC, report_type=3. Never sum SPECI or 3/6/24 h groups."""
    size(path, 16 << 20)
    with path.open(encoding="ascii", newline="") as stream:
        rows = csv.reader(stream, strict=True)
        check(
            next(rows, None) == ["station", "valid", "p01i", "wxcodes", "metar"],
            "Unexpected IEM fields",
        )
        for key, stamp, rain, codes, raw in rows:
            if key not in STATIONS:
                continue
            time = dt.datetime.strptime(stamp, "%Y-%m-%d %H:%M").replace(tzinfo=UTC)
            station = STATIONS.index(key)
            if (
                time.minute != MINUTES[station]
                or rain == "M"
                or raw.startswith("SPECI ")
            ):
                continue
            check(
                raw.removeprefix("METAR ").startswith(f"K{key} {time:%d%H%M}Z "),
                "IEM METAR time/site",
            )
            check(re.fullmatch(r"T|[0-9]{1,2}\.[0-9]{2}", rain), "Bad p01i")
            value = TRACE if rain == "T" else int(rain.replace(".", ""))
            p = remark(raw)
            if p == -1 or "PNO" in raw.split():
                continue
            check(value == (p or 0), "p01i disagrees with P group")
            sec = int(time.timestamp())
            yield station, sec, sec, value, weather(codes), 0


def awc(path):
    """Optional raw current AWC METAR capture. Missing P is not a reported zero."""
    size(path, 262143)
    reports = json.loads(path.read_bytes())
    check(isinstance(reports, list) and 0 < len(reports) <= 1024, "Bad AWC response")
    for r in reports:
        key = r.get("icaoId", "")
        if (
            not key.startswith("K")
            or key[1:] not in STATIONS
            or r.get("metarType") != "METAR"
        ):
            continue
        station = STATIONS.index(key[1:])
        sec = r["obsTime"]
        check(type(sec) is int and 0 < sec < 2**32, "Invalid AWC timestamp")
        time = dt.datetime.fromtimestamp(sec, UTC)
        if time.minute != MINUTES[station] or time.second:
            continue
        raw = r["rawOb"].removeprefix("METAR ")
        check(raw.startswith(f"{key} {time:%d%H%M}Z "), "AWC METAR time/site")
        receipt = dt.datetime.fromisoformat(r["receiptTime"])
        check(receipt.tzinfo and receipt >= time, "Bad AWC receipt time")
        value = remark(raw)
        if value is None or value < 0 or "PNO" in raw.split():
            continue
        yield (
            station,
            sec,
            int(receipt.timestamp()) + bool(receipt.microsecond),
            value,
            weather(r.get("wxString") or ""),
            1,
        )


def mwx(path):
    """Crop the rate plane of each CRC-checked MWX1 without loading an entire archive."""
    length = size(path, 96 * MWX_SIZE)
    check(length % MWX_SIZE == 0, "Partial MWX1")
    last = 0
    with path.open("rb") as stream:
        for _ in range(length // MWX_SIZE):
            b = stream.read(MWX_SIZE)
            h = struct.unpack_from("<4s31I", b)
            check(
                h[:9] == (b"MWX1", MWX_SIZE, 32611, 320000, 4032000, 384, 320, 1000, 8)
                and h[9] > last
                and 1 <= h[10] <= 31
                and h[11] <= 1
                and h[12:16] == (600, 1200, 18, 0)
                and h[31] == 0,
                "MWX1 layout",
            )
            check(crc32c(b[:-4]) == int.from_bytes(b[-4:], "little"), "MWX1 CRC")
            last = h[9]
            if not h[10] & 1:
                continue
            check(
                0 < h[16] <= h[9] <= h[16] + 600
                and h[21] > 0
                and (h[11] == 0 or h[21] <= h[9]),
                "MWX1 rate time",
            )
            present = b[135:-4:8].translate(bytes(i & 1 for i in range(256)))
            check(present.count(1) == h[26] > 0, "MWX1 coverage")
            rates = bytearray(2 * SIDE * SIDE)
            for y in range(SIDE):
                p = y * 384 + 288
                a = 128 + p * 8
                j = 2 * y * SIDE
                rates[j : j + 2 * SIDE : 2] = b[a : a + 8 * SIDE : 8]
                rates[j + 1 : j + 2 * SIDE : 2] = b[a + 1 : a + 8 * SIDE : 8]
                for x in range(SIDE):
                    k = j + 2 * x
                    check(
                        bool(present[p + x])
                        == (rates[k] != 255 or rates[k + 1] != 255),
                        "MWX1 missing rate",
                    )
            yield h[16], max(h[21], h[9]), bytes(rates)


def encode(rows, scans):
    stations = [{} for _ in STATIONS]
    for site, at, known, hundredths, weather_code, source in rows:
        check(
            0 <= site < 4
            and 0 < at <= known < 2**32
            and at % 3600 == MINUTES[site] * 60,
            "Gauge time or station",
        )
        check(
            (0 <= hundredths <= 5000 or hundredths == TRACE)
            and 0 <= weather_code <= 4
            and source in (0, 1),
            "Gauge code",
        )
        item = known, hundredths, weather_code, source
        old = stations[site].get(at)
        if old:
            check(old[1] == hundredths, "Conflicting reports for the same observation")
            # A known reception time wins over an unknown publication time.
            if old[3] > source:
                continue
            if old[3] == source:
                check(item == old, "Ambiguous correction")
        stations[site][at] = item
    planes = {}
    for at, known, rates in scans:
        check(
            0 < at <= known < 2**32 and len(rates) == STRIDE - PLANE.size,
            "Radar record",
        )
        if at in planes:
            check(planes[at][1] == rates, "Conflicting radar cells")
            known = min(known, planes[at][0])
        planes[at] = known, rates
        check(len(planes) <= 2048, "Too many scans")
    counts = [len(d) for d in stations]
    length = HEAD.size + sum(counts) * ROW.size + len(planes) * STRIDE + 4
    check(68 < length <= LIMIT and max(counts) <= 32768, "Empty or oversized rainbook")
    out = bytearray(HEAD.pack(b"RNB1", length, 4, len(planes), *counts, *GRID))
    for d in stations:
        for at in sorted(d):
            out.extend(ROW.pack(at, *d[at]))
    for at, (known, data) in sorted(planes.items()):
        out.extend(PLANE.pack(at, known, 0))
        out.extend(data)
    out.extend(struct.pack("<I", crc32c(bytes(out))))
    return bytes(out)


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--iem", type=Path, action="append", default=[])
    p.add_argument("--awc", type=Path, action="append", default=[])
    p.add_argument("--mwx", type=Path, action="append", default=[])
    p.add_argument(
        "--mrms",
        type=Path,
        action="append",
        default=[],
        help="Local verified NOAA inventory TSV",
    )
    p.add_argument("--out", type=Path, required=True)
    args = p.parse_args()
    path = args.out
    check(
        not path.resolve().is_relative_to(ROOT) and not path.is_symlink(),
        "Keep rainbook outside checkout",
    )
    check(not path.exists() or path.is_file(), "Expected regular output")

    def groups():
        for source in args.iem:
            yield from iem(source)
        for source in args.awc:
            yield from awc(source)

    def scans():
        for source in args.mwx:
            yield from mwx(source)
        if args.mrms:
            sys.path.insert(0, str(Path(__file__).resolve().parent))
            from radar import inventory

            for source in args.mrms:
                yield from inventory(source)

    raw = encode(groups(), scans())
    with tempfile.NamedTemporaryFile(dir=path.parent, delete=False) as f:
        try:
            f.write(raw)
            f.flush()
            os.replace(f.name, path)
        finally:
            Path(f.name).unlink(missing_ok=True)
    print(
        len(raw),
        hashlib.sha256(raw).hexdigest(),
        "radar, HND, LAS, VGT, LSV",
        HEAD.unpack_from(raw)[3:8],
    )


if __name__ == "__main__":
    main()
