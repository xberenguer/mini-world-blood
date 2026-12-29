"""Build the continuous, southbound Vegas to LA drive. See docs/world/I15ROUTE.md."""
import argparse
import csv
import hashlib
import json
import math
import struct
from pathlib import Path

import shapefile
from pyproj import Transformer


SOURCES = {
    "32003": "dba759001381d6c502160dc6f8b1987bef4e89544ac475943820cd870f07fbf9",
    "06071": "94146a6655fceda2f0352125f9380f53de3ddbe1022fac56fcc5d36ea4c6c135",
    "06037": "ad60fa2d60de84a5f51625f14980f985764550442089c0d052701c0a89beb9d1",
}
# FIPS, LINEARID, first and last source vertices (inclusive), outgoing stage.
# The downtown split is on one continuous record. A crossing does not imply a turn.
LEGS = [
    ("32003", 110686709735, 1, 11, 0),       # W Flamingo, west of Las Vegas Blvd
    ("32003", 1106072573245, 0, 16, 0),
    ("32003", 110686801942, 0, 22, 1),       # southbound entrance
    ("32003", 1104486562246, 490, 0, 2),     # I-15 south
    ("06071", 11020508601175, 0, 2000, 2),
    ("06071", 1104262100752, 0, 10, 3),      # Ontario
    ("06071", 1101438197847, 0, 9, 3),
    ("06071", 1102341945889, 0, 14, 3),
    ("06071", 11015922199662, 324, 0, 4),    # I-10 west
    ("06037", 11042973271873, 517, 37, 4),
    ("06037", 11041743145179, 0, 59, 4),
    ("06037", 11041743145179, 59, 137, 5),   # downtown spur
    ("06037", 1109072947921, 75, 120, 5),    # US 101 north
    ("06037", 1104454037607, 0, 22, 6),      # exit 2C
    ("06037", 1101576694465, 7, 6, 7),       # N Spring southbound
    ("06037", 1106080860879, 2, 0, 7),       # Arcadia westbound
    ("06037", 1106080861275, 5, 0, 7),       # N Broadway southbound
]
UTM = Transformer.from_crs(4269, 32611, always_xy=True)
SHA256 = "5d928252207f7e5a27746472d64eab631b180f9f068a5c2bd1bb03dfb12c75c6"
HEADER = struct.Struct("<4s15I")
RECORD = struct.Struct("<III")


def read_lines(directory):
    lines = {}
    for county, digest in SOURCES.items():
        source = directory / f"tl_2026_{county}_roads.zip"
        with source.open("rb") as handle:
            if hashlib.file_digest(handle, "sha256").hexdigest() != digest:
                raise ValueError(f"wrong 2026 survey: {source}")
        wanted = {str(k) for c, k, *_ in LEGS if c == county}
        with shapefile.Reader(str(source)) as reader:
            for row in reader.iterRecords(fields=["LINEARID"]):
                if row[0] not in wanted:
                    continue
                k = int(row[0])
                shape = reader.shape(row.oid)
                if k in lines or len(shape.parts) != 1:
                    raise ValueError(f"unexpected multipart or duplicate {k}")
                lines[k] = shape.points
        if any(int(k) not in lines for k in wanted):
            raise ValueError(f"missing road in {county}")
    return lines


def lerp(a, b, t):
    return tuple(x + (y - x) * t for x, y in zip(a, b))


def along(a, b, metres):
    gap = math.dist(a, b)
    if not 0 < metres < gap:
        raise ValueError("turn does not fit between junctions")
    return lerp(a, b, metres / gap)


def curve(controls, steps):
    """Sample a quadratic turn or cubic taper, including both ends."""
    for i in range(steps + 1):
        row = controls
        while len(row) > 1:
            row = [lerp(a, b, i / steps) for a, b in zip(row, row[1:])]
        yield row[0]


# © OpenStreetMap contributors (ODbL 1.0), 2026-12-29. See I15ROUTE.md.
STATION = (93554613, 508262726, 971201221, 971201220, 971201232, 807701919,
           971201265, 971201270, 807701920, 971201246, 807701916, 807701918)


def read_station(directory):
    """Passenger I-15 through the Mt. Pass inspection station, excluding I-15 Truck."""
    survey = json.loads((directory / "i15-station.json").read_bytes())
    ways = {w["id"]: w for w in survey["elements"] if w["type"] == "way"}
    project = Transformer.from_crs(4326, 32611, always_xy=True)
    points = []
    previous = None
    for k in STATION:
        w = ways[k]
        t = w["tags"]
        if (t["highway"], t["ref"], t["oneway"]) != ("motorway", "I 15", "yes"):
            raise ValueError(f"check passenger direction on {k}")
        path = [project.transform(p["lon"], p["lat"]) for p in w["geometry"]]
        if points:
            if w["nodes"][0] != previous or path[0] != points[-1]:
                raise ValueError(f"broken inspection lane at {k}")
            path = path[1:]
        points.extend(path)
        previous = w["nodes"][-1]
    return points


def drive(lines, station):
    # Store the outgoing LINEARID, source vertex and stage at each point.
    raw = []
    for _, k, start, end, stage in LEGS:
        if raw:
            old, vertex, _ = raw.pop()
            if lines[old][vertex] != lines[k][start]:
                raise ValueError(f"broken source join {old} to {k}")
        step = 1 if end > start else -1
        raw.extend((k, v, stage) for v in range(start, end + step, step))
    xy = [UTM.transform(*lines[k][v]) for k, v, _ in raw]
    for i, (k, v, stage) in enumerate(raw):
        p = xy[i]
        if k == 11020508601175 and v in (11, 12):
            # Census carries a straight line past the active inspection plaza.
            if v == 11:
                for q in station:
                    yield q, stage
            continue
        if k == 11020508601175 and v in (1051, 1292):
            # Isolated lateral excursions at Barstow and north of Victorville.
            # Keep both neighbours. Caltrans offsets are in the route guide.
            continue
        if k == 1102341945889 and v >= 10:
            if v == 10:
                # Spread the abrupt Ontario link-to-westbound step across
                # the merge, keeping its incoming and outgoing tangents.
                dest = xy[i + 4]
                back = -40 / math.dist(dest, xy[i + 5])
                controls = [p, along(p, xy[i + 1], 46), lerp(dest, xy[i + 5], back), dest]
                for q in list(curve(controls, 16))[:-1]:
                    yield q, stage
            continue
        if k == 110686801942 and v == 0:
            # The map's cross-median link starts before the actual junction.
            # Align the turn to the next westbound point across from the
            # eastbound carriageway and stay within the intersection.
            p = UTM.transform(*lines[1106072573245][17])
            setback = 16
        elif k == 1101576694465 and v == 7:
            setback = 18
        elif k == 1106080860879 and v == 2:
            setback = 10
        elif k == 1106080861275 and v == 5:
            setback = 15
        else:
            if i == len(raw) - 1:
                p = along(p, xy[i - 1], 26)  # stop before W 1st Street
            yield p, stage
            continue
        a = along(p, xy[i - 1], setback)
        b = along(p, xy[i + 1], setback)
        for j, q in enumerate(curve([a, p, b], 12)):
            yield q, stage if j >= 6 else raw[i - 1][2]


def vertices(lines, station):
    result = []
    distance = 0.0
    previous = None
    for (e, n), stage in drive(lines, station):
        if previous is not None:
            distance += math.dist(previous, (e, n))
        result.append((round(distance * 100), round(e * 100), round(n * 100), stage))
        previous = e, n
    return result


def pack(rows):
    starts = [next(i for i, r in enumerate(rows) if r[3] == s) for s in range(8)]
    length = rows[-1][0]
    header = HEADER.pack(b"I15B", 32611, 2026, 100, RECORD.size, len(rows), length,
                         HEADER.size, *starts)
    return header + b"".join(RECORD.pack(m | (s << 29), e, n) for m, e, n, s in rows)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("directory", type=Path)
    parser.add_argument("output", type=Path)
    parser.add_argument("--csv", type=Path)
    args = parser.parse_args()
    rows = vertices(read_lines(args.directory), read_station(args.directory))
    data = pack(rows)
    digest = hashlib.sha256(data).hexdigest()
    if digest != SHA256:
        raise ValueError(f"check projection and route before publishing: {digest}")
    if args.csv and (args.csv.exists() or args.csv.resolve() == args.output.resolve()):
        raise FileExistsError(args.csv)
    with args.output.open("xb") as output:
        output.write(data)
    if args.csv:
        with args.csv.open("x", newline="") as f:
            writer = csv.writer(f)
            writer.writerow(("metre", "east", "north", "stage"))
            for m, e, n, s in rows:
                writer.writerow((f"{m/100:.2f}", f"{e/100:.2f}", f"{n/100:.2f}", s))
    print(len(rows), len(data), digest)


if __name__ == "__main__":
    main()
