"""Independently check LAH1 and LAP1 RGB565 support against the pinned regional samples."""
import argparse
from collections import Counter
from pathlib import Path
import struct
import sys

import numpy as np
from PIL import Image
import shapely as sh

if __package__:
    from .. import la_basin_sources
    from . import check_la_basin as wire
else:
    sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
    import check_la_basin as wire
    import la_basin_sources


def colored(raw, tile, east, north, observed_only=True):
    """Decode absolute half-metre UTM polygons, by default only observed roofs."""
    yield from records(raw, 64 + tile*16, east, north, observed_only)


def records(raw, entry, east, north, observed_only=True):
    """Decode a populated tile in either a dense or a sparse directory."""
    pos, n, *_ = wire.TILE.unpack_from(raw, entry)
    for _ in range(n):
        _, simple, bits, x, y, rgb = wire.BUILDING.unpack_from(raw, pos)
        pos += 10
        lengths = (simple,)
        if not simple:
            rings, = struct.unpack_from("<H", raw, pos)
            lengths = struct.unpack_from(f"<{rings}H", raw, pos+2)
            pos += 2*(rings+1)
        knot = wire.WIDE if bits & 32768 else wire.NARROW
        if observed_only and not rgb:
            pos += knot.size*sum(lengths)
            continue
        paths = []
        for count in lengths:
            end = pos + count*knot.size
            path = [(east*2+x+u, north*2+y+v) for u, v in knot.iter_unpack(raw[pos:end])]
            paths.append(path+[path[0]])
            pos = end
        shape = sh.Polygon(paths[0]) if len(paths) == 1 else sh.build_area(sh.MultiLineString(paths))
        yield shape, bits & 4095, bool(bits & 16384), rgb


def evidence(shape, dm, east, north, image):
    """Read north-first observations directly in the global UTM lattice."""
    pad = max(0, dm//30-3)
    x0, y0, x1, y1 = map(int, shape.bounds)
    west = east//4000*500
    south = north//4000*500
    candidates = []
    for j in range(max((y0+pad+15)//16, south), min((y1-pad)//16, south+500)):
        for i in range(max((x0+pad+15)//16, west), min((x1-pad)//16, west+500)):
            r, g, b = map(int, image[1999-j%2000, i%2000])
            light = (r+2*g+b)//4
            if not 92 < light < 242 or b > r+28 or (g > r+5 and g >= b+8):
                continue
            if light < 115 and b >= r+5:
                continue
            cell = sh.box(i*16-pad, j*16-pad, i*16+16+pad, j*16+16+pad)
            if shape.covers(cell):
                candidates.append((r, g, b, ((i*137 ^ j*53) % 5) == 0))
    return candidates


def median(samples):
    return tuple(sorted(channel)[len(samples)//2] for channel in list(zip(*samples))[:3])


def check_one(samples, single, color, totals):
    if not samples or single != (len(samples) == 1):
        raise ValueError("Unsupported survey color or wrong confidence flag")
    r, g, b = median(samples)
    if color != ((r//8) << 11 | (g//4) << 5 | b//8):
        raise ValueError("Incorrect observed color")
    totals["buildings"] += 1
    totals["samples"] += len(samples)
    # A second fit keeps one in five globally indexed observations aside.
    # It measures within-roof variation, using only already eligible samples.
    fit = [s for s in samples if not s[3]]
    test = [s for s in samples if s[3]]
    if fit and test:
        chosen = median(fit)
        totals["holdout roofs"] += 1
        for p in test:
            diff = [abs(a-b) for a, b in zip(chosen, p)]
            totals["holdout cells"] += 1
            totals["residual"] += sum(diff)
            totals["below 30"] += max(diff) < 30


def audit(raw, edition, files):
    tally = Counter()
    columns, rows = edition.header()[10:12]
    sparse = {}
    if edition.sparse:
        for i in range(edition.populated):
            tile, = struct.unpack_from("<I", raw, 64+20*i)
            sparse[tile] = 68+20*i
    # The first survey tile can lie inside a 16 km source window.
    for by in range(-(edition.extent[1] % 16000)//250, rows, 64):
        for bx in range(-(edition.extent[0] % 16000)//250, columns, 64):
            west = edition.extent[0]+bx*250
            south = edition.extent[1]+by*250
            source = files.get(f"T-{west}-{south}-16000-8.png")
            image = None
            if source:
                with Image.open(source) as raster:
                    image = np.asarray(raster)
            for y in range(max(0, -by), min(64, rows-by)):
                for x in range(max(0, -bx), min(64, columns-bx)):
                    tile = (by+y)*columns + bx+x
                    if edition.sparse and tile not in sparse:
                        continue
                    entry = sparse[tile] if edition.sparse else 64+tile*16
                    east, north = west+x*250, south+y*250
                    for shape, dm, single, color in records(raw, entry, east, north):
                        if image is None:
                            raise ValueError("Observation outside the registered windows")
                        check_one(evidence(shape, dm, east, north, image), single, color, tally)
    if tally["buildings"] != edition.observed:
        raise ValueError("Missing roof observations")
    return tally


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("path", type=Path)
    parser.add_argument("survey", type=Path)
    group = parser.add_mutually_exclusive_group()
    group.add_argument("--ring", action="store_true")
    group.add_argument("--orange", action="store_true")
    group.add_argument("--repairs", action="store_true")
    args = parser.parse_args()
    edition = (wire.REPAIRS if args.repairs else wire.ORANGE if args.orange else
               wire.RING if args.ring else wire.CORE)
    raw = wire.verified(args.path, edition)
    la_basin_sources.verify_naip(args.survey)
    files = {p.name: p for p in la_basin_sources.load_naip(args.survey)}
    totals = audit(raw, edition, files)
    print(args.path.name, totals)
    print("Mean absolute RGB error", totals["residual"]/(3*totals["holdout cells"]))


if __name__ == "__main__":
    main()
