"""Build the two optional LAH1 layers from verified numeric sources."""
import argparse
from collections import Counter, defaultdict
from functools import lru_cache
import hashlib
from pathlib import Path
import struct
import sys
import tempfile

import numpy as np
from PIL import Image
import shapely as sh

if __package__:
    from .. import la_basin_sources
    from . import check_la_basin, la_basin_heights, la_basin_stage as stage, la_buildings
else:
    sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
    import check_la_basin
    import la_basin_heights
    import la_basin_sources
    import la_basin_stage as stage
    import la_buildings

TILE = struct.Struct("<IHH4h")


def complex_shape(segments):
    """Preserve the exact Esri rings used by the renderer and the index.

    A polygon repair that drops a wing would shrink the tile bounds and
    change the color support, while the wire would still carry that wing.
    Reject ambiguous nesting and leave invalid topology to the validity test.
    """
    loops = [sh.LinearRing(ring) for ring in segments]
    outer = [ring for ring in loops if not ring.is_ccw]
    inner = [ring for ring in loops if ring.is_ccw]
    if len(outer) == 1:
        return sh.Polygon(outer[0], inner)
    if len(outer) > 1 and not inner:
        return sh.MultiPolygon([sh.Polygon(ring) for ring in outer])
    return sh.Polygon()


def parse(raw):
    """Decode one private 4 km staging cell, in local half metres."""
    at = 0
    fields = []
    special = {}
    while at < len(raw):
        key, year, tile, size = stage.STAGE.unpack_from(raw, at)
        at += stage.STAGE.size
        rank, count, flags, x, y, _ = stage.ENTRY.unpack_from(raw, at)
        p = at + stage.ENTRY.size
        if not count:
            rings, = struct.unpack_from("<H", raw, p)
            lengths = np.frombuffer(raw, offset=p+2, count=rings, dtype="<u2")
            p += 2*(rings+1)
            count = int(lengths.sum())
            special[len(fields)] = lengths
        if p+count*(4 if flags & 32768 else 2) != at+size:
            raise ValueError("Incomplete LAH1 staging record")
        fields.append((key, year, tile, at, size, p, rank, count, flags,
                       x + 500*(tile % 16), y + 500*(tile//16)))
        at += size
    rows = np.array(fields, dtype="i4")
    _, _, _, _, _, start, _, counts, flags, west, south = rows.T
    owner = np.repeat(np.arange(len(rows)), counts)
    indices = np.arange(len(owner)) - (np.cumsum(counts)-counts)[owner]
    wide = (flags[owner] & 32768) > 0
    data = np.frombuffer(raw, dtype="u1")
    stride = 1 + wide
    first = start[owner] + indices*(stride*2)
    u = data[first].astype("i4")
    v = data[first+stride].astype("i4")
    u[wide] += 256*data[first[wide]+1].astype("i4")
    v[wide] += 256*data[first[wide]+3].astype("i4")
    coords = np.column_stack((u+west[owner], v+south[owner]))
    shapes = sh.polygons(sh.linearrings(coords, indices=owner))
    offsets = np.r_[0, np.cumsum(counts)]
    for i, lengths in special.items():
        points = coords[offsets[i]:offsets[i+1]]
        shapes[i] = complex_shape(np.split(points, np.cumsum(lengths)[:-1]))
    return rows, shapes


def clean(rows, shapes, stats):
    valid = sh.is_valid(shapes) & ~sh.is_empty(shapes) & (sh.area(shapes) >= 52)
    stats["invalid"] += int((~valid).sum())
    good = np.flatnonzero(valid)
    if not len(good):
        return valid
    # Only compute polygon intersection for pairs that could actually
    # be duplicates. A touch between neighbours is never sufficient.
    index = sh.STRtree(shapes[good])
    left, right = index.query(shapes[good])
    mask = left < right
    if not mask.any():
        return valid
    a, b = good[left[mask]], good[right[mask]]
    u, v = sh.area(shapes[a]), sh.area(shapes[b])
    box = sh.bounds(shapes)
    low = np.maximum(box[a, :2], box[b, :2])
    high = np.minimum(box[a, 2:], box[b, 2:])
    maximum = np.maximum(u, v)
    select = ((high-low).prod(axis=1) >= .9*maximum) & (np.minimum(u, v) >= .9*maximum)
    if select.any():
        a, b = a[select], b[select]
        overlap = sh.area(sh.intersection(shapes[a], shapes[b]))
        test = overlap >= .95*maximum[select]
        for i, j in zip(a[test], b[test]):
            before = min((i, j), key=lambda k: (rows[k, 1], (rows[k, 8] & 4095) != 0, rows[k, 0]))
            valid[before] = False
            stats["duplicate"] += 1
    return valid


class Observations:
    def __init__(self, survey):
        la_basin_sources.verify_naip(survey)
        self.files = {p.name: p for p in la_basin_sources.load_naip(survey)}

    @lru_cache(maxsize=2)
    def samples(self, ix, iy):
        name = f"T-{320000+16000*ix}-{3712000+16000*iy}-16000-8.png"
        if name not in self.files:
            return None
        with Image.open(self.files[name]) as image:
            if image.mode != "RGB" or image.size != (2000, 2000):
                raise ValueError("Unexpected LA observation window")
            return np.asarray(image)[::-1].copy()


def color(rows, shapes, valid, sector, image, stats):
    """Require a complete 8 m cell inside the roof, including its courtyards."""
    bx, by = sector % 32, sector//32
    result = np.zeros(len(shapes), np.uint16)
    many = np.zeros(len(shapes), bool)
    if image is None:
        return result, many
    good = np.flatnonzero(valid)
    bounds = sh.bounds(shapes[good]).astype(np.int32)
    # Stay on the survey side of the owning 4 km sector at image edges.
    start = np.maximum(0, (bounds[:, :2]+15)//16)
    count = np.maximum(0, np.minimum(500, bounds[:, 2:]//16)-start)
    total = count.prod(axis=1)
    n = np.repeat(np.arange(len(good)), total)
    if not len(n):
        return result, many
    i = good[n]
    p = np.arange(len(n)) - (np.cumsum(total)-total)[n]
    x = start[n, 0] + p % count[n, 0]
    y = start[n, 1] + p//count[n, 0]
    r, g, b = image[y+500*(by % 4), x+500*(bx % 4)].astype("i4").T
    lum = (r+2*g+b)//4
    ok = ((lum > 92) & (lum < 242) & (b <= r+28)
          & ~((g > r+5) & (g >= b+8)) & ~((lum < 115) & (b >= r+5)))
    i, x, y, r, g, b = (arr[ok] for arr in (i, x, y, r, g, b))
    # Additional height-related margin against roof displacement.
    pad = np.maximum(0, (rows[i, 8] & 4095)//30-3)
    covered = sh.covers(shapes[i], sh.box(x*16-pad, y*16-pad, x*16+16+pad, y*16+16+pad))
    ids = i[covered]
    if not len(ids):
        return result, many
    stats["spectral taps"] += len(ids)
    used, first, counts = np.unique(ids, return_index=True, return_counts=True)
    many[used] = counts >= 2

    def median(channel):
        values = channel[covered]
        return values[np.lexsort((values, ids))][first+counts//2]

    r, g, b = map(median, (r, g, b))
    result[used] = ((r >> 3) << 11) | ((g >> 2) << 5) | (b >> 3)
    return result, many


def elevations(rows, shapes, valid, boxes, sector, peaks, stats):
    east = 320000 + 4000*(sector % 32)
    north = 3712000 + 4000*(sector//32)
    for i in np.flatnonzero(valid & ((rows[:, 8] & 4095) >= 200)):
        dm = int(rows[i, 8]) & 4095
        a, b, c, d = map(int, boxes[i])
        if la_basin_heights.requires_check(dm, c-a, d-b):
            stats["height checked"] += 1
            if not peaks.check(int(rows[i, 0]), shapes[i], dm, east, north):
                stats["height withheld"] += 1
                rows[i, 8] &= 32768
                rows[i, 6] = min(255, (max(c-a, d-b)+1)//2)


def sector_records(path, sector, sources, peaks, stats):
    raw = path.read_bytes()
    rows, shapes = parse(raw)
    valid = clean(rows, shapes, stats)
    boxes = sh.bounds(shapes)
    elevations(rows, shapes, valid, boxes, sector, peaks, stats)
    image = sources.samples((sector % 32)//4, sector//128)
    colors, multi = color(rows, shapes, valid, sector, image, stats)
    # Flat geometry without an actual survey color adds no evidence to
    # the existing ground field. Leave those observations untouched.
    stats["candidate"] += len(valid)
    mask = valid & ((rows[:, 8] & 4095) == 0) & (colors == 0)
    stats["flat unknown"] += int(mask.sum())
    valid[mask] = False
    return encode(raw, rows, valid, boxes, colors, multi, stats)


def encode(raw, rows, valid, boxes, colors, multi, stats):
    """Serialize accepted half-metre records for any LAH1 survey."""
    tiles = defaultdict(list)
    stats["accepted"] += int(valid.sum())
    stats["flat"] += int(((rows[valid, 8] & 4095) == 0).sum())
    stats["colored"] += int(np.count_nonzero(colors[valid]))
    stats["many"] += int(multi[valid].sum())
    for i in np.flatnonzero(valid):
        key, _, tile, at, size, _, rank, _, flags, _, _ = map(int, rows[i])
        blob = bytearray(raw[at:at+size])
        if colors[i]:
            if not multi[i]:
                flags |= 16384
            struct.pack_into("<H", blob, 8, int(colors[i]))
        blob[0] = rank
        struct.pack_into("<H", blob, 2, flags)
        bounds = tuple(int(t) - (tile % 16 if k % 2 == 0 else tile//16)*500
                       for k, t in enumerate(boxes[i]))
        tiles[tile].append((rank, key, flags & 4095, bounds, blob))
    return tiles


def output(folder, sources, peaks, central=True):
    def records(k, stats):
        path = folder / f"block-{k:03}.buf"
        if stage.owned(k) == central and path.is_file():
            return sector_records(path, k, sources, peaks, stats)
        return {}

    return pack(stage.INNER if central else stage.AREA, int(central), records)


def pack(extent, owner, records_for_sector):
    """Pack a rectangular set of whole sectors in southwest row order."""
    x0, y0 = (extent[0]-stage.AREA[0])//4000, (extent[1]-stage.AREA[1])//4000
    width, height = (extent[2]-extent[0])//250, (extent[3]-extent[1])//250
    cells = width*height
    prefix = 64 + cells*TILE.size
    table = bytearray(cells*TILE.size)
    payload = bytearray()
    stats = Counter()
    order = 0
    # One 4 km row at a time. The final index is a dense grid so the
    # renderer can query row ranges directly from the inverse projection.
    for sy in range(y0, y0+height//16):
        bins = [{} for _ in range(width//16)]
        for sx in range(x0, x0+width//16):
            bins[sx-x0] = records_for_sector(sx+32*sy, stats)
        for ty in range(16):
            for blocks in bins:
                for tx in range(16):
                    records = blocks.get(tx+16*ty, [])
                    records.sort(key=lambda item: (-item[0], item[1]))
                    peak = max((r[2] for r in records), default=0)
                    box = tuple((min if i < 2 else max)(r[3][i] for r in records)
                                for i in range(4)) if records else (0, 0, 0, 0)
                    TILE.pack_into(table, order*TILE.size, prefix+len(payload), len(records),
                                   peak, *box)
                    order += 1
                    if records:
                        stats["active"] += 1
                        stats["maximum"] = max(stats["maximum"], len(records))
                        for row in records:
                            payload.extend(row[4])
        print("Processed survey row", sy, "buildings", stats["accepted"], flush=True)
    if order != cells:
        raise ValueError("Incomplete LAH1 directory")
    header = struct.pack("<4s15I", b"LAH1", prefix+len(payload), 32611, 385288, 3768814,
                         *extent, 250, width, height, 2, stats["accepted"],
                         stats["active"], owner)
    print("Decisions", sorted(stats.items()))
    return header + table + payload


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("county", type=Path, help="Verified County and peak inputs")
    parser.add_argument("districts", type=Path, help="Original three LAB1 County inventories")
    parser.add_argument("regional", type=Path, help="Verified LAG1 observation windows")
    parser.add_argument("destination", type=Path)
    args = parser.parse_args()
    if args.destination.resolve().is_relative_to(Path(__file__).resolve().parents[2]):
        parser.error("Keep staging and generated files outside the checkout")
    args.destination.mkdir(parents=True, exist_ok=True)
    sources = Observations(args.regional)
    peaks = la_basin_heights.PeakSurvey(args.county)
    with tempfile.TemporaryDirectory(dir=args.destination) as directory:
        folder = Path(directory)
        print("Early decisions", sorted(stage.stage(args.county, args.districts, folder).items()))
        packs = (("la-basin-buildings.bin", check_la_basin.CORE),
                 ("la-basin-ring.bin", check_la_basin.RING))
        for name, edition in packs:
            raw = output(folder, sources, peaks, central=edition == check_la_basin.CORE)
            if len(raw) != edition.size or hashlib.sha256(raw).hexdigest() != edition.sha256:
                raise ValueError(f"Changed building survey for {name}")
            la_buildings.write_pack(args.destination / name, raw)
            del raw
        if peaks.seen != set(peaks.sites):
            raise ValueError("Unverified peak inventory")


if __name__ == "__main__":
    main()
