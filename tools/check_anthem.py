"""Verify the optional VFO1 routes and derive the hourly checks in anthemtests.blood."""
from argparse import ArgumentParser
from hashlib import sha256
from io import BytesIO
from pathlib import Path
import re

from check_outer_pack import HEAD, KNOT, MARK, ROUTE, WEEK, crc32c, need


def pinned(path, limit, expected):
    with path.open("rb") as source:
        data = source.read(limit + 1)
    need(len(data) <= limit and sha256(data).hexdigest() == expected, "unreviewed input")
    return data


def report(path):
    from pypdf import PdfReader

    pdf = pinned(path, 1 << 20, "adc525450d8841d7f0b2f54f43dcea4ff2f45e6629fe17c2ac4645a2e8f868b7")
    pages = PdfReader(BytesIO(pdf)).pages
    need(len(pages) == 2, "expected both March weeks")
    week = {}
    for page, doc in enumerate(pages):
        text = doc.extract_text(extraction_mode="layout")
        need(re.search(r"(Road\s+W\s+E\s+){7}", text), "unexpected direction order")
        for row in text.splitlines():
            if not re.match(r"^\s*\d\d:00\s+", row):
                continue
            stamp, *cells = row.replace(",", "").split()
            hour = int(stamp[:2])
            # Tue 11 March from 11:00, then Tue 18 March through 10:00.
            days = range(0, 3 if hour < 11 else 2) if page else range(3 if hour < 11 else 2, 7)
            need(0 <= hour < 24 and len(cells) == 3 * len(days), "short or shifted row")
            for i, day in enumerate(days):
                both, west, east = map(int, cells[3*i:3*i+3])
                k = day * 24 + hour
                need(both == west + east and k not in week, "total mismatch or duplicate hour")
                week[k] = (west, east)
    need(len(week) == 168, "incomplete week")
    for direction, name, annual, observed in [(0, "west", 4036, 30279), (1, "east", 6711, 50340)]:
        target = round(7 * 10700 * annual / 10747)
        count = reserved = 0
        series = []
        for hour in range(168):
            count += week[hour][direction]
            total = round(target * count / observed)
            series.append(total - reserved)
            reserved = total
        need(count == observed and reserved == target, "weekly count mismatch")
        checksum = crc32c(WEEK.pack(*series))
        need(checksum == (0x0d07c3b9, 0xc281bc0d)[direction], "hourly profile mismatch")
        print(f"{name}: {observed} observed, {target} scheduled, CRC32C {checksum:08x}")


def roads(path):
    raw = pinned(path, 11 << 20, "bad85f46c30b1cdb1744694df1aff9b9a09f38477a6394017e10e279f3c9c004")
    routes, points, marks = HEAD.unpack_from(raw)[11:14]
    # Unique keys, number of streams, signal marker and downstream conflict limit.
    wanted = {1489270602: (2, 230339014, 11719, 14440), 294934084: (1, 29289616, 96421, 98418),
              755172026: (2, 374796586, 107282, 110081), 2118634043: (2, None, 0, 1116)}
    found = set()
    for i in range(routes, points, ROUTE.size):
        p, m, _, _, key, size, stops, _, lanes, _, flags = ROUTE.unpack_from(raw, i)
        if key not in wanted:
            continue
        n, control, start, end = wanted[key]
        need(key not in found and n == lanes and flags == 8, "wrong route or duplicate key")
        found.add(key)
        times = [KNOT.unpack_from(raw, points + j * KNOT.size)[2] for j in range(p, p+size)]
        signals = [MARK.unpack_from(raw, marks + j * MARK.size) for j in range(m, m+stops)]
        need(end in times and (not control or [(a, b) for a, b, _, t, _ in signals
              if b == control and t == 1] == [(start, control)]), "lost intersection")
        print(f"route {(i-routes)//ROUTE.size}, key {key}, crossing interval {start}..{end} ms")
    need(found == set(wanted), "missing route")


if __name__ == "__main__":
    parser = ArgumentParser(description=__doc__)
    parser.add_argument("traffic", type=Path)
    parser.add_argument("hourly_pdf", type=Path)
    args = parser.parse_args()
    roads(args.traffic)
    report(args.hourly_pdf)
