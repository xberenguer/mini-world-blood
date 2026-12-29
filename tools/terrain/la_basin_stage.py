"""Stream the County survey into temporary 4 km cells for LAH1."""
from collections import Counter, defaultdict
import json
import struct

if __package__:
    from . import la_basin_county as county
    from . import la_sources
else:
    import la_basin_county as county
    import la_sources

AREA = 320000, 3712000, 448000, 3808000
INNER = 352000, 3744000, 416000, 3792000
ENTRY = struct.Struct("<BBHhhH")
STAGE = struct.Struct("<IHHH")  # temporary County key, epoch, tile, bytes


def districts(folder):
    """Reserve even rejected records owned by the finer district surveys."""
    keys = set()
    for district in (la_sources.CIVIC, la_sources.ECHO, la_sources.SOUTH):
        keys.update(row["attributes"]["OBJECTID"] for row in la_sources.pages(folder, district))
    return keys


def quantize(path):
    """Round to half metres. Omit consecutive duplicates and collinear points."""
    if not path or path[-1] != path[0]:
        raise ValueError("Open County boundary")
    output = []
    for x, y in path[:-1]:
        a, b = round(x*2), round(y*2)
        if output and output[-1] == (a, b):
            continue
        while len(output) > 1:
            i, j = output[-2]
            u, v = output[-1]
            if (u-i)*(b-v) != (v-j)*(a-u):
                break
            output.pop()
        if not output or output[-1] != (a, b):
            output.append((a, b))
    if len(output) >= 2 and output[-1] == output[0]:
        output.pop()
    return output


def feature(item, reserved):
    attrs = item["attributes"]
    key = attrs["OBJECTID"]
    if key in reserved:
        return "district"
    area = (attrs["AREA"] or 0)*.3048**2
    if area < 15:
        return "small"
    dm = round((attrs["HEIGHT"] or 0)*3.048)
    if dm < 0 or 0 < dm < 20 or dm > 4000:
        return "height"
    rings = []
    double = 0
    for path in item["geometry"]["rings"]:
        loop = quantize(path)
        if len(loop) < 3:
            continue
        signed = 0
        x, y = loop[-1]
        for u, v in loop:
            signed += x*v - y*u
            x, y = u, v
        if signed:
            double += signed
            rings.append(loop)
    if not rings:
        return "collapsed"
    if abs(abs(double)*.125-area) > max(3., .13*area):
        return "area"
    points = rings[0] if len(rings) == 1 else [p for ring in rings for p in ring]
    if len(points) > 640:
        return "large"
    x, y = zip(*points)
    x0, x1, y0, y1 = min(x), max(x), min(y), max(y)
    if x0 < AREA[0]*2 or x1 > AREA[2]*2 or y0 < AREA[1]*2 or y1 > AREA[3]*2:
        return "outside"
    # The bounding-box midpoint owns the whole object. A crossing roof
    # therefore retains all vertices and contributes a single shadow.
    east = (x0+x1)//2 - AREA[0]*2
    north = (y0+y1)//2 - AREA[1]*2
    block = east//8000 + 32*(north//8000)
    local = east//500 % 16 + 16*(north//500 % 16)
    left = x0 - AREA[0]*2 - (east//500)*500
    bottom = y0 - AREA[1]*2 - (north//500)*500
    span = max(x1-x0, y1-y0)
    visible = min(255, max((span+1)//2, (dm+9)//10))
    count = len(points) if len(rings) == 1 and len(points) < 256 else 0
    flags = dm | (32768 if span > 255 else 0)
    entry = ENTRY.pack(visible, count, flags, left, bottom, 0)
    if not count:
        entry += struct.pack(f"<{1+len(rings)}H", len(rings), *map(len, rings))
    offsets = (c for a, b in points for c in (a-x0, b-y0))
    vertices = struct.pack(f"<{2*len(points)}H", *offsets) if span > 255 else bytes(offsets)
    year = int(attrs["DATE_"]) if str(attrs["DATE_"]).isdecimal() else 0
    raw = entry + vertices
    return block, STAGE.pack(key, year, local, len(raw)) + raw


def owned(sector):
    return 8 <= sector % 32 < 24 and 8 <= sector//32 < 20


def stage(survey, detailed, out):
    totals = Counter()
    reserved = districts(detailed)
    for page, raw in enumerate(county.pages(survey), 1):
        sectors = defaultdict(bytearray)
        for item in json.loads(raw):
            result = feature(item, reserved)
            if isinstance(result, str):
                totals[result] += 1
                continue
            block, encoded = result
            totals["core" if owned(block) else "ring"] += 1
            sectors[block].extend(encoded)
        for block, data in sectors.items():
            with (out / f"block-{block:03}.buf").open("ab") as dest:
                dest.write(data)
        if page % 100 == 0:
            print("Processed County pages", page, flush=True)
    return totals
