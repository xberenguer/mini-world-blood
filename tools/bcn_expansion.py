"""Build supplemental Barcelona sheets using the same metre grid and owner layout."""
from hashlib import sha256
import argparse
import gzip
from pathlib import Path
import struct

from bcn_pack import Tile
from bcn_roads import INNER, OUTER, POINT, RECORD
from bcn_west import west_buildings
from pack_sphere import crc32c

ORIGINAL = "dd3d313d7288dec8fbbac37460a2e615e88f1800cfac75c3edcce9f43ae7a454"
CORE = "7928cd7ba5145aac4349a3a9f6346ffa3259037d9b5bf78113a8d64816b74fe3"
METRO = "126328a2492baf992b73b0a10f63c3d8f7f0f4b59318c7655ca0af3b3456b77b"
STREETS = (
    ("inside.gz", 2908460, "6345931fae87ce84daa89a82507b9ff46428db35b88aff4e7655671b94f29772"),
    ("outside.gz", 10737948, "0cb9e690c01f909c5548de1a691871b84104ee473aa1a89e4bae6514fc080f66"),
)
INDEX = struct.Struct("<6i4I")
HEADER = struct.Struct("<4s15I")


def checked(path, size, digest, compressed=False):
    path = Path(path)
    if path.is_symlink() or not path.is_file() or path.stat().st_size > size:
        raise ValueError(f"Invalid {path.name} size or path")
    with (gzip.open if compressed else open)(path, "rb") as src:
        raw = src.read(size+1)
    if len(raw) != size or sha256(raw).hexdigest() != digest:
        raise ValueError(f"Incorrect {path.name} content")
    return raw


class District:
    def __init__(self):
        self.tiles = {}
        self.counts = [0]*6

    def restore(self, source):
        magic, total, count, first, last, *fields = HEADER.unpack_from(source)
        if (magic, total, count, first, last) not in (
                (b"BCN1", 37332649, 1752, 11446637, 37331699),
                (b"BCN2", 52085669, 3439, 25807677, 51692739)):
            raise ValueError("Unrecognised core survey")
        self.counts = fields[:6]
        for e, n, a, b, c, d, i, j, k, end in INDEX.iter_unpack(source[64:64+40*count]):
            t = Tile(e, n)
            t.bounds = (a, b, c, d)
            t.homes.extend(source[i:j])
            t.streets.extend(source[j:k])
            t.points.extend(source[k:end])
            self.tiles[e, n] = t
        return source[first:last], source[last:]

    def span(self, points):
        x, y = zip(*points)
        a, b, c, d = min(x), min(y), max(x), max(y)
        key = ((a+c)//5120*2560, (b+d)//5120*2560)
        if key not in self.tiles:
            self.tiles[key] = Tile(*key)
        t = self.tiles[key]
        west, south, east, north = t.bounds
        t.bounds = (min(a, west), min(b, south), max(c, east), max(d, north))
        return t, a, b, c, d

    def roads(self, folder, outside=False):
        name, size, digest = STREETS[outside]
        raw = checked(folder/name, size, digest, True)
        x0, y0, x1, y1 = (v*10 for v in (OUTER if outside else INNER))
        pos = 0
        counts = [0]*4
        while pos < len(raw):
            width, tag, length = RECORD.unpack_from(raw, pos)
            start = pos+RECORD.size
            pos = start+POINT.size*length
            if pos > len(raw) or not length:
                raise ValueError("Truncated street record")
            pts = list(POINT.iter_unpack(raw[start:pos]))
            t, a, b, c, d = self.span(pts)
            if a < x0 or b < y0 or c > x1 or d > y1:
                raise ValueError("Record leaves mapped bounds")
            if not width:
                if tag not in (0, 1) or length != 1:
                    raise ValueError("Unknown fixture")
                # Placement is surveyed. Leaf palette and lamp hue remain
                # stable per location when the display scale changes.
                t.points.extend(t.coordinate(a, b) + bytes([tag, (a*7+b*17) % 256]))
                counts[2+tag] += 1
            else:
                if length < 2 or width > 320 or tag//16 < 8 or tag%16 > 11:
                    raise ValueError("Incorrect pavement class or length")
                t.streets.extend(RECORD.pack(width, tag, length))
                t.path(pts, t.streets)
                counts[0] += 1
                counts[1] += length
        self.counts[4] += counts[0]
        self.counts[5] += counts[2]+counts[3]
        print("Additional streets, vertices, trees, lights", *counts, flush=True)

    def geometry(self):
        at = HEADER.size + INDEX.size*len(self.tiles)
        directory, content = bytearray(), bytearray()
        for key, t in sorted(self.tiles.items()):
            road = at+len(t.homes)
            point = road+len(t.streets)
            end = point+len(t.points)
            directory.extend(INDEX.pack(*key, *t.bounds, at, road, point, end))
            content.extend(t.homes)
            content.extend(t.streets)
            content.extend(t.points)
            at = end
        return directory + content


def city(root):
    from bcn_harbor import harbor
    from bcn_traffic import traffic

    data = root/'public/data'
    sheet = District()
    land, bus = sheet.restore(checked(root/'barcelona.bin', 37332649, ORIGINAL))
    for i, n in enumerate(west_buildings(data, sheet.span), 1):
        sheet.counts[i] += n
    sheet.roads(root/'metro')
    body = sheet.geometry()
    first = 64+len(body)
    last = first+len(land)
    start = last+len(bus)
    cars, berths = traffic(data), harbor(data)
    end = start+len(cars)
    total = end+len(berths)
    header = HEADER.pack(b"BCN2", total, len(sheet.tiles), first, last,
                         *sheet.counts, start, end, total, 0, 0)
    return header + body + land + bus + cars + berths


def metropolitan(root):
    from bcn_metro import metro_buildings
    from bcn_arterials import arterials
    from bcn_metro_land import metropolitan_ground

    sheet = District()
    land, services = sheet.restore(checked(root/'b2/barcelona.bin', 52085669, CORE))
    for i, n in enumerate(metro_buildings(root/'public/data', sheet.span), 1):
        sheet.counts[i] += n
    sheet.roads(root/'metro', True)
    body = sheet.geometry()
    first = 64 + len(body)
    terrain = metropolitan_ground(root/'metro/icgc', land)
    last = first + len(land) + len(terrain)
    start = last + 950
    end = start + 380364
    total = last + len(services)
    if total != end + 11616:
        raise ValueError("Unknown public transport or harbor payload")
    # Traffic refers to exact packed path offsets. The lookup validates
    # the entire geometry section independently of the file length.
    prefix = HEADER.pack(b"BCN3", total, len(sheet.tiles), first, last,
                         *sheet.counts, start, end, total, 0, 0)
    table = arterials(root, prefix+body)
    size = total+len(table)
    header = HEADER.pack(b"BCN3", size, len(sheet.tiles), first, last,
                         *sheet.counts, start, end, total, size, 0)
    return b''.join((header, body, land, terrain, services, table))


def build(root, path, outer=False):
    if path.resolve().is_relative_to(Path(__file__).resolve().parents[1]):
        raise ValueError("Choose an external output folder")
    raw = metropolitan(root) if outer else city(root)
    if sha256(raw).hexdigest() != (METRO if outer else CORE):
        raise ValueError("Unexpected Barcelona edition")
    print(HEADER.unpack_from(raw), flush=True)
    print(len(raw), sha256(raw).hexdigest(), f"{crc32c(raw):08x}", flush=True)
    with path.open("xb") as out:
        out.write(raw)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("directory", type=Path)
    parser.add_argument("output", type=Path)
    parser.add_argument("--metro", action="store_true")
    opt = parser.parse_args()
    build(opt.directory, opt.output, opt.metro)
