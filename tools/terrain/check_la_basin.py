"""Verify LAH1 and LAP1 basin buildings without image or GIS dependencies."""
import argparse
from collections import Counter
from dataclasses import dataclass
import gzip
import hashlib
import io
from pathlib import Path
import struct

if __package__:
    from .check_la_buildings import crc32c
else:
    from check_la_buildings import crc32c

HEADER = struct.Struct("<4s15I")
TILE = struct.Struct("<IHH4h")
BUILDING = struct.Struct("<BBHhhH")
NARROW = struct.Struct("<BB")
WIDE = struct.Struct("<HH")
COORDINATES = 32611, 385288, 3768814
CORE_EXTENT = 352000, 3744000, 416000, 3792000
RING_EXTENT = 320000, 3712000, 448000, 3808000
ORANGE_EXTENT = 392000, 3712000, 448000, 3760000


@dataclass(frozen=True)
class Edition:
    size: int
    sha256: str
    compressed: int
    transport: str
    crc: int
    extent: tuple
    buildings: int
    populated: int
    observed: int
    single: int
    flat: int
    sparse: bool = False
    lifted: int = 0

    def header(self):
        x0, y0, x1, y1 = self.extent
        region = 2 if self.extent == ORANGE_EXTENT else int(self.extent == CORE_EXTENT)
        return (b"LAP1" if self.sparse else b"LAH1", self.size, *COORDINATES, *self.extent, 250,
                (x1-x0)//250, (y1-y0)//250, 2, self.buildings,
                self.populated, 3 if self.sparse else region)


CORE = Edition(
    65594942, "7dc0e38f9715d8de343730ef7771c2e93704f22ef3dabac79057ad9452f279ea",
    45625745, "9afffa21be127e8015223bcdd0c6f0a35cf7c612af16a041db69a120ae470c8d",
    0x9e8a200c, CORE_EXTENT, 2026778, 33593, 339855, 218302, 11716)
RING = Edition(
    23873988, "ce5f7cf9d67391f6b239fd789f81d1bb9d20ddf609fe60c8b6851c4b7294cbc0",
    15114777, "c439da68581437438f6aba6008f059654d9819b3ddc8d55834f8eb89f3a4ee18",
    0x18db5b3e, RING_EXTENT, 614774, 16530, 144582, 101913, 3)
ORANGE = Edition(
    14053602, "e09660b40012df7b1a35aeff4a9aac06d9975ea45443025d21532c9f303576d3",
    9710323, "cb42fef99b811c2cf1a79eb0f66a27ec73f73f328212cc0e3c12e6133fd01e9e",
    0x734c8144, ORANGE_EXTENT, 621106, 17314, 263791, 164646, 534)
REPAIRS = Edition(
    30276, "438daa33b7b57926d9f748f993b73bf481f61d197596679c8a4f8ab83cba8022",
    25183, "a1c1eb645ce35a4bf43137fff52700ee35ab75554648758ccc40082d6140bfc2",
    0xd355646f, RING_EXTENT, 204, 203, 204, 0, 5, sparse=True)

NORTH = Edition(
    389732, "7d79d3b7b892a3c08b1398115725f54e361858cb96f8b5b7bd149ce30cde8bb6",
    274342, "ec67e5d49f821d27c2926f8a85aef02de104e0545cabc149b4bd8e00efa5933f",
    0x96322b85, RING_EXTENT, 9587, 1386, 204, 0, 5, sparse=True, lifted=2607)
LIFT = struct.Struct("<IH")
FOOTER = struct.Struct("<4s5I")


def lifts(raw, edition, pos):
    """Validate LAU1 addresses and both referenced immutable editions."""
    end = pos+edition.lifted*LIFT.size
    if not edition.sparse or not edition.lifted or end+FOOTER.size != len(raw):
        raise ValueError("Unexpected LAU1 table length")
    magic, core, ring, offset, count, peak = FOOTER.unpack_from(raw, end)
    if (magic, core, ring, offset, count) != (b"LAU1", CORE.crc, RING.crc, pos, edition.lifted):
        raise ValueError("Unregistered LAU1 references")
    heights = {}
    previous = -1
    for address, dm in LIFT.iter_unpack(raw[pos:end]):
        ref = RING if address >> 31 else CORE
        start = address & 0x7fffffff
        nx, ny = ref.header()[10:12]
        if (address <= previous or start < HEADER.size+TILE.size*nx*ny or
                start+BUILDING.size > ref.size or not 23 <= dm <= 650):
            raise ValueError("Invalid height or ambiguous LAU1 address")
        heights[address] = dm
        previous = address
    if max(heights.values()) != peak:
        raise ValueError("Incorrect LAU1 peak")
    return heights


def verified(path, edition):
    if (path.is_symlink() or not path.is_file() or
            path.stat().st_size not in (edition.size, edition.compressed)):
        raise ValueError("Expected a regular building file of the registered size")
    raw = path.read_bytes()
    if len(raw) == edition.compressed:
        if hashlib.sha256(raw).hexdigest() != edition.transport:
            raise ValueError("Unregistered building transport")
        with gzip.GzipFile(fileobj=io.BytesIO(raw)) as src:
            raw = src.read(edition.size+1)
    if (len(raw) != edition.size or hashlib.sha256(raw).hexdigest() != edition.sha256
            or crc32c(raw) != edition.crc):
        raise ValueError("Unregistered building edition")
    return raw


def record(raw, pos, previous, totals):
    if pos+BUILDING.size > len(raw):
        raise ValueError("Truncated LAH1 record")
    extent, simple, flags, west, south, rgb = BUILDING.unpack_from(raw, pos)
    pos += BUILDING.size
    height = flags & 4095
    if (not 1 <= extent <= previous or flags & 12288 or height > 4000 or
            0 < height < 20 or not rgb and (flags & 16384 or not height)):
        raise ValueError("Bad size order, roof support or height")
    knot = WIDE if flags & 32768 else NARROW
    if simple:
        lengths = (simple,)
    else:
        if pos+2 > len(raw):
            raise ValueError("Missing ring count")
        count, = struct.unpack_from("<H", raw, pos)
        pos += 2
        if not 1 <= count <= 640//3 or pos+2*count > len(raw):
            raise ValueError("Invalid ring table")
        lengths = struct.unpack_from(f"<{count}H", raw, pos)
        pos += 2*count
        if len(lengths) == 1 and lengths[0] < 256:
            raise ValueError("Noncanonical simple ring")
    n = sum(lengths)
    if min(lengths) < 3 or n > 640 or pos+n*knot.size > len(raw):
        raise ValueError("Missing or oversized building outline")
    xmin = ymin = 65535
    xmax = ymax = area = 0
    for count in lengths:
        end = pos + count*knot.size
        x, y = knot.unpack_from(raw, end-knot.size)
        twice = 0
        for a, b in knot.iter_unpack(raw[pos:end]):
            if a == x and b == y:
                raise ValueError("Repeated vertex in LAH1")
            if a < xmin:
                xmin = a
            if a > xmax:
                xmax = a
            if b < ymin:
                ymin = b
            if b > ymax:
                ymax = b
            twice += x*b-y*a
            x, y = a, b
        if not twice:
            raise ValueError("Empty ring in LAH1")
        area += twice
        pos = end
    if area >= 0 or xmin or ymin or not xmax or not ymax:
        raise ValueError("Inconsistent origin, area or ring orientation")
    span = max(xmax, ymax)
    if (extent != min(255, max((span+1)//2, (height+9)//10)) or
            bool(flags & 32768) != (span > 255)):
        raise ValueError("Incorrect culling extent or vertex width")
    if not (0 <= 2*west+xmax < 1000 and 0 <= 2*south+ymax < 1000):
        raise ValueError("Building not owned by its midpoint tile")
    totals["buildings"] += 1
    totals["vertices"] += n
    totals["rings"] += len(lengths)
    totals["observed"] += bool(rgb)
    totals["single"] += bool(flags & 16384)
    totals["flat"] += not height
    totals["wide"] += knot == WIDE
    return pos, extent, height, west, south, west+xmax, south+ymax


def audit(raw, edition):
    if len(raw) != edition.size or len(raw) < 64 or HEADER.unpack_from(raw) != edition.header():
        raise ValueError("Unregistered building projection, extent or counts")
    columns, rows = edition.header()[10:12]
    count = edition.populated if edition.sparse else columns*rows
    stride = TILE.size + 4 if edition.sparse else TILE.size
    pos = HEADER.size + count*stride
    if pos > len(raw):
        raise ValueError("Missing building directory")
    totals = Counter()
    last = -1
    for i in range(count):
        p = HEADER.size + i*stride
        tile = i
        if edition.sparse:
            tile, = struct.unpack_from("<I", raw, p)
            if not last < tile < columns*rows:
                raise ValueError("Unsorted or out-of-bounds LAP1 tile")
            last = tile
            p += 4
        offset, num, peak, *bounds = TILE.unpack_from(raw, p)
        if offset != pos or num > 256:
            raise ValueError("Bad building tile pointer or count")
        if not num:
            if edition.sparse or peak or any(bounds):
                raise ValueError("Empty tile has geometry")
            continue
        x = edition.extent[0] + 250*(tile % columns)
        y = edition.extent[1] + 250*(tile // columns)
        in_core = CORE_EXTENT[0] <= x < CORE_EXTENT[2] and CORE_EXTENT[1] <= y < CORE_EXTENT[3]
        if (not edition.sparse and edition.extent != ORANGE_EXTENT and
                in_core != (edition.extent == CORE_EXTENT)):
            raise ValueError("Tile reused between regions")
        totals["populated"] += 1
        altitude, previous = 0, 255
        west = south = 65535
        east = north = -65535
        for _ in range(num):
            pos, previous, h, x0, y0, x1, y1 = record(raw, pos, previous, totals)
            west, south = min(west,x0), min(south,y0)
            east, north = max(east,x1), max(north,y1)
            altitude = max(altitude, h)
        if bounds != [west, south, east, north] or peak != altitude:
            raise ValueError(f"Incorrect culling box or peak in tile {tile}")
        if min(west, south) < -1000 or max(east, north) > 1500:
            raise ValueError("Projection margin insufficient")
        if (2*x + west < 2*RING_EXTENT[0] or 2*y + south < 2*RING_EXTENT[1] or
                2*x + east > 2*RING_EXTENT[2] or 2*y + north > 2*RING_EXTENT[3]):
            raise ValueError("Outline outside the regional survey")
        totals["peak_dm"] = max(totals["peak_dm"], altitude)
    for key in ("buildings", "populated", "observed", "single", "flat"):
        if totals[key] != getattr(edition, key):
            raise ValueError(f"Incorrect building {key} total")
    if edition.lifted:
        heights = lifts(raw, edition, pos)
        totals["raised flats"] = len(heights)
        totals["lift peak dm"] = max(heights.values())
    elif pos != len(raw):
        raise ValueError("Unclaimed building bytes")
    return totals


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("path", type=Path)
    group = parser.add_mutually_exclusive_group()
    group.add_argument("--ring", action="store_true")
    group.add_argument("--orange", action="store_true")
    group.add_argument("--repairs", action="store_true")
    group.add_argument("--north", action="store_true")
    args = parser.parse_args()
    edition = (NORTH if args.north else REPAIRS if args.repairs else
               ORANGE if args.orange else RING if args.ring else CORE)
    print(args.path.name, audit(verified(args.path, edition), edition))


if __name__ == "__main__":
    main()
