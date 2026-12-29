"""Measure the mountain study outside M. See docs/MOUNTAINCOVERAGE.md.

Reads local public Census TIGER/Line shapes and the road packs derived
from © OpenStreetMap contributors (ODbL 1.0). Prints aggregates only.
"""
from argparse import ArgumentParser
import hashlib
from pathlib import Path
import struct

import numpy as np
from pyproj import Transformer
import shapefile
import shapely

if __package__:
    from . import valley_roads as roads, valley_streets as streets
    from .terrain.export import STREETS
else:
    import valley_roads as roads
    import valley_streets as streets
    from terrain.export import STREETS


PLACES = "9842a490c27930be50f19cbc21b0c623f16b6d1d40f2e4cb1b0b2b5c7b2f7d83"
URBAN = "e28a0b738230496b66038756a80eb1f04f9bf8c622dc2578ee46f885bb1c059c"
PROJECT = Transformer.from_crs(4326, 32611, always_xy=True)
TIGER = Transformer.from_crs(4269, 32611, always_xy=True)


def verify(path, *digests):
    with path.open("rb") as f:
        if hashlib.file_digest(f, "sha256").hexdigest() not in digests:
            raise ValueError(f"Unexpected input for {path.name}")


def utm(xy):
    # Invert strip_xy before measuring physically. Accept a pair or a
    # batch of ordered point pairs in signed source coordinates.
    a, b = xy[..., 0] - 830.8245, xy[..., 1] - 513.8031
    det = 0.277079 * 0.195327 + 0.267761 * 0.186376
    lon = (0.195327 * a - 0.267761 * b) / det / 90000 - 115.1728
    lat = (-0.186376 * a - 0.277079 * b) / det / 111000 + 36.1142
    return np.stack(PROJECT.transform(lon, lat), axis=-1)


def rectangle(l, t, r, b):
    corners = np.array([[l, t], [r, t], [r, b], [l, b], [l, t]])
    sides = [np.linspace(a, z, int(np.ceil(max(abs(z - a)) / 20)), endpoint=False)
             for a, z in zip(corners, corners[1:])]
    return shapely.Polygon(utm(np.concatenate(sides)))


def segments(data):
    n = roads.COLS * roads.ROWS
    pos = struct.unpack_from(f"<{n + 1}I", data, 32)
    rows = memoryview(data)[32 + 4 * (n + 1):-4]
    points = set()
    for i, (start, end) in enumerate(zip(pos, pos[1:])):
        x = (roads.LEFT + i % roads.COLS * roads.SIDE) * roads.Q
        y = (roads.TOP + i // roads.COLS * roads.SIDE) * roads.Q
        for a, b, c, d, *_ in roads.ROW.iter_unpack(rows[start * 12:end * 12]):
            points.add((x + a, y + b, x + c, y + d))
    return shapely.linestrings(utm(np.array(sorted(points)).reshape(-1, 2, 2) / roads.Q))


def measure(lines, area):
    chosen = lines[shapely.intersects(area, lines)]
    full = shapely.covers(area, chosen)
    length = shapely.length(chosen[full]).sum()
    partial = shapely.length(shapely.intersection(area, chosen[~full]))
    count = np.count_nonzero(full) + np.count_nonzero(partial > 0)
    return f"{count:,} | {(length + partial.sum()) / 1000:,.1f}"


def region(reader, field, key):
    i = next(i for i, record in enumerate(reader.iterRecords()) if record[field] == key)
    poly = shapely.geometry.shape(reader.shape(i).__geo_interface__)
    return shapely.make_valid(shapely.transform(poly, TIGER.transform, interleaved=False))


if __name__ == "__main__":
    parser = ArgumentParser(description=__doc__)
    for name in ("places", "urban", "roads", "streets"):
        parser.add_argument(name, type=Path)
    args = parser.parse_args()
    verify(args.places, PLACES)
    verify(args.urban, URBAN)
    verify(args.roads, roads.OUTPUT_SHA)
    verify(args.streets, streets.OUTPUT_SHA, STREETS[2])
    major = segments(args.roads.read_bytes())
    local = segments(args.streets.read_bytes()[16:])
    old = rectangle(streets.LEFT, streets.TOP, streets.RIGHT, streets.BOTTOM)
    outer = rectangle(roads.LEFT, roads.TOP, roads.LEFT + roads.COLS * roads.SIDE,
                      roads.TOP + roads.ROWS * roads.SIDE)
    with shapefile.Reader(str(args.places)) as db, shapefile.Reader(str(args.urban)) as urban:
        areas = {k: region(db, "NAME", k) for k in ("Henderson", "North Las Vegas", "Las Vegas")}
        areas["Urban area"] = region(urban, "UACE20", "47995")
    for label, polygon in areas.items():
        if not outer.covers(polygon):
            raise ValueError(f"Uncovered boundary at {label}")
        extra = polygon - old
        shapely.prepare(extra)
        print(f"| {label} | {polygon.area / 1e6:,.2f} | {(polygon & old).area / 1e6:.2f} | "
              f"{extra.area / 1e6:.2f} | {measure(major, extra)} | {measure(local, extra)} |")
