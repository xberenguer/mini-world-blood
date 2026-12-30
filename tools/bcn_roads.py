"""Build measured metropolitan roads and point fixtures outside Volta's outline.

Offline data preparation. Requires pyosmium and Shapely 2. Geofabrik
Catalunya 2026-12-29, OpenStreetMap contributors, ODbL 1.0. Only numeric
coordinates, classes and dimensions leave the converter. The input extract
has no trip histories. Driving and signal control are separate layers.
"""
import argparse
import gzip
from hashlib import sha256
import json
from pathlib import Path
import re
import struct
import tempfile

PBF = 'cataluna-261229.osm.pbf'
DIGEST = '7febe52ad570b286afe8c289e825ec6b1ab15f3581577118c7e5b2b1383ea6de'
BORDER = '4809b549d6f6e740a7b720120bec914a90c0b2c0585cd4f73c5e036d928fd391'
INNER = (-10240, -8192, 5376, 9472)
OUTER = (-20480, -15360, 32768, 30720)
# Order is the published Volta/BCN1 rank. Keep access roads distinct.
RANK = dict(trunk=0, motorway=0, primary=1, secondary=2, tertiary=3,
            unclassified=4, residential=5, living_street=6, service=7, pedestrian=8,
            cycleway=9, footway=10, path=11, track=11)
WIDTH = ((7, 13), (7, 12), (6.6, 10.5), (6.2, 9), (5.2, 7.6),
         (5, 7.2), (4.4, 5.5), (3.6, 4.2), (4, 5), (1.6, 2.4),
         (1.5, 2.4), (1.4, 2.8))
RECORD = struct.Struct('<HBB')
POINT = struct.Struct('<ii')


def number(raw):
    m = re.fullmatch(r'\s*(\d+(?:\.\d+)?)\s*(?:m)?\s*', raw or '')
    return float(m[1]) if m else 0.0


def style(tags):
    name = tags.get('highway', '')
    main = name.removesuffix('_link')
    rank = RANK.get(main)
    if (rank is None or tags.get('area') == 'yes' or tags.get('location') == 'underground' or
            tags.get('tunnel', 'no') not in ('no', 'building_passage') or
            tags.get('covered') == 'underground'):
        return None
    if rank == 10 and tags.get('footway') in ('crossing', 'sidewalk'):
        return None
    try:
        level = int(tags.get('layer', '0'))
    except ValueError:
        return None
    if level < 0 or level > 7:
        return None
    if tags.get('bridge', 'no') != 'no':
        level = max(1, level)
    link = main != name
    one = tags.get('oneway') in ('yes', '1', '-1', 'true') or tags.get('junction') == 'roundabout'
    lane = number(tags.get('lanes'))
    width = number(tags.get('width'))
    if not 0.6 <= width <= 32:
        if main == 'motorway' or tags.get('motorroad') == 'yes':
            width = min(22, (lane or (1 if link else 3)) * 3.5 + 2)
        else:
            width = (5 if one else 7) if link else WIDTH[rank][not one]
            if lane and rank < 8:
                width = max(width * 0.8, min(lane * 3.1 + 0.5, 17))
    return round(10 * width), (level + 8) * 16 + rank


def coordinate(loc):
    return round((loc.lon-2.17)*836410), round((loc.lat-41.387)*1110610)


def append_line(out, line, width, flag, stats):
    if line.is_empty:
        return
    if line.geom_type != 'LineString':
        for part in getattr(line, 'geoms', ()):
            append_line(out, part, width, flag, stats)
        return
    old = None
    parts = []
    for x, y in line.coords:
        q = round(x), round(y)
        if old != q:
            parts.append(q)
            old = q
    if len(parts) < 2:
        return
    # Retain a shared endpoint between chunks. A local coordinate sits
    # within 3276.7 m of its tile. Keep long rural ways comfortably inside.
    start = 0
    for i in range(1, len(parts)):
        if (i == len(parts)-1 or i-start == 180 or
                max(abs(parts[i][k]-parts[start][k]) for k in (0, 1)) > 11000):
            piece = parts[start:i+1]
            out.write(RECORD.pack(width, flag, len(piece)))
            for p in piece:
                out.write(POINT.pack(*p))
            stats[0] += 1
            stats[1] += len(piece)
            start = i


def extract(directory):
    import osmium as osm
    from shapely import LineString, Polygon, box, contains_xy, prepare

    directory = Path(directory).resolve()
    data = directory / 'public/data'
    folder = directory / 'metro'
    if directory.is_relative_to(Path(__file__).resolve().parents[1]):
        raise ValueError('Build outside the checkout')
    world = folder / PBF
    if world.is_symlink() or world.stat().st_size != 276208543:
        raise ValueError('Wrong Catalonia extract')
    h = sha256()
    with world.open('rb') as src:
        for block in iter(lambda: src.read(1 << 20), b''):
            h.update(block)
    if h.hexdigest() != DIGEST:
        raise ValueError('Unexpected OSM edition')
    outline = (data / 'outline.json').read_bytes()
    if sha256(outline).hexdigest() != BORDER:
        raise ValueError('Different Volta boundary')
    core = Polygon([(10*x, -10*z) for x, z in json.loads(outline)['ring']])
    inner, outer = [box(*(n*10 for n in bounds)) for bounds in (INNER, OUTER)]
    regions = (inner.difference(core), outer.difference(inner))
    for shape in (inner, outer, core, *regions):
        prepare(shape)
    stats = [[0]*5 for _ in regions]
    with tempfile.TemporaryDirectory(dir=folder) as temp:
        cache = Path(temp)
        index = 'sparse_file_array,' + str(cache / 'index')
        source = (osm.FileProcessor(str(world), osm.osm.NODE | osm.osm.WAY)
                  .with_locations(index)
                  .with_filter(osm.filter.KeyFilter('highway', 'natural')))
        with (cache/'inside').open('wb') as first, (cache/'outside').open('wb') as second:
            streams = (first, second)
            for obj in source:
                if obj.is_node():
                    if obj.tags.get('highway') == 'street_lamp':
                        kind = 1
                    elif obj.tags.get('natural') == 'tree':
                        kind = 0
                    else:
                        continue
                    x, y = coordinate(obj.location)
                    if not contains_xy(outer, x, y) or contains_xy(core, x, y):
                        continue
                    k = int(not contains_xy(inner, x, y))
                    streams[k].write(RECORD.pack(0, kind, 1) + POINT.pack(x, y))
                    stats[k][2+kind] += 1
                    continue
                if 'highway' not in obj.tags or len(obj.nodes) < 2:
                    continue
                firstnode = obj.nodes[0].location
                if not firstnode.valid():
                    continue
                # Keep a wide margin for ways that cross the perimeter.
                if not (1.55 < firstnode.lon < 3.0 and 41.0 < firstnode.lat < 42.0):
                    continue
                ink = style(obj.tags)
                if not ink:
                    continue
                coords = [coordinate(node.location) for node in obj.nodes if node.location.valid()]
                if len(coords) < 2 or len(coords) != len(obj.nodes):
                    continue
                line = LineString(coords)
                if core.covers(line):
                    continue
                for k, region in enumerate(regions):
                    if not region.intersects(line):
                        continue
                    seg = line if region.covers(line) else line.intersection(region)
                    append_line(streams[k], seg, *ink, stats[k])
                    if obj.tags.get('ref') == 'B-23':
                        stats[k][4] += round(seg.length)
        for i, name in enumerate(('inside', 'outside')):
            raw = (cache/name).read_bytes()
            print(name, len(raw), sha256(raw).hexdigest(), stats[i])
            with (folder / (name+'.gz')).open('xb') as out:
                out.write(gzip.compress(raw, compresslevel=5, mtime=0))


if __name__ == '__main__':
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument('directory', type=Path)
    extract(cli.parse_args().directory)
