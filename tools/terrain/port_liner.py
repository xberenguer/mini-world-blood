"""Check the Queen Mary hull profile with the pinned OSM and optional LAH1 surveys."""

import argparse
import hashlib
import json
import math
from pathlib import Path
import re
import struct

import shapely as sh
from shapely import affinity

if __package__:
    from . import check_la_basin as county
    from .port_traffic import line
else:
    import check_la_basin as county
    from port_traffic import line


SHA256 = "f4056de3898ae7004ec08893a19b627b03fdafaaef90a23d7b3fe6f0feeb09bd"
SOURCE = Path(__file__).resolve().parents[2] / "src/porttrafficliner.blood"


def numbers(text):
    return [float(v) for v in re.findall(r"-?\d+(?:\.\d+)?", text)]


def profile(source, name, count):
    text = source.split("const " + name + ":", 1)[1].split("=[", 1)[1].split("]", 1)[0]
    values = numbers(text)
    if len(values) != 3*count:
        raise ValueError(f"Check {name} section count")
    return zip(values[::3], values[1::3], values[2::3], strict=True)


def survey(path):
    rows = sorted(json.loads(path.read_text())["elements"], key=lambda r: (r["type"], r["id"]))
    canonical = json.dumps(rows, sort_keys=True, separators=(",", ":")).encode()
    if hashlib.sha256(canonical).hexdigest() != SHA256:
        raise ValueError("Expected the pinned five ways from port_liner.osmql")
    shapes = {r["id"]: sh.Polygon(line(r).coords) for r in rows}
    hull, pool = shapes[438331516], shapes[44687400]
    box = hull.minimum_rotated_rectangle
    x, y = box.centroid.coords[0]
    edges = list(zip(box.exterior.coords, list(box.exterior.coords)[1:]))
    a, b = next((a, b) for a, b in edges if a[0] < b[0] and math.dist(a, b) > 300)
    length = math.dist(a, b)
    u, v = (a[0]-b[0])/length, (a[1]-b[1])/length
    transform = [u, v, v, -u, -x*u-y*v, -x*v+y*u]
    shape = affinity.affine_transform(hull, transform)
    source = SOURCE.read_text()
    body = numbers(source.split("PortBerth{", 1)[1].split("}", 1)[0])
    measured = [round(item, 2 if idx not in (2, 3) else 10)
                for idx, item in enumerate((x, y, u, v, length, box.area/length))]
    if body != measured:
        raise ValueError("Liner axis or dimensions changed")
    for station, port, starboard in profile(source, "PORT_LINER", 17):
        cut = shape.intersection(sh.LineString([(station, -50), (station, 50)]))
        if cut.is_empty or (round(cut.bounds[1], 1), round(cut.bounds[3], 1)) != (port, starboard):
            raise ValueError(f"Hull section mismatch at {station} m")
    for way, (a, b, _) in zip([439768917, 439768916, 439768915],
                              profile(source, "PORT_FUNNELS", 3), strict=True):
        center = affinity.affine_transform(shapes[way], transform).centroid
        if (round(center.x, 1), round(center.y, 1)) != (a, b):
            raise ValueError(f"Funnel mismatch for way {way}")
    gap = hull.distance(pool.boundary)
    if not pool.contains(hull) or gap < 7:
        raise ValueError("Liner outside enclosed lagoon or too close to shore")
    print(f"17 hull sections, 3 funnels, {hull.area:.2f} m² footprint, {gap:.2f} m clearance")
    return hull


def check_roofs(path, hull):
    """Resolve potential overlaps using the registered LAH1 ring, including holes."""
    ring = county.RING
    raw = county.verified(path, ring)
    west, south, _, _ = ring.extent
    _, origin_e, origin_n = county.COORDINATES
    nx, ny = ring.header()[10:12]
    overlap = {}
    for i in range(nx*ny):
        pos, count, _, left, bottom, right, top = county.TILE.unpack_from(
            raw, county.HEADER.size + i*county.TILE.size)
        if not count:
            continue
        x, y = west-origin_e+250*(i % nx), south-origin_n+250*(i//nx)
        if not hull.intersects(sh.box(x+left/2, y+bottom/2, x+right/2, y+top/2)):
            continue
        for _ in range(count):
            address = pos
            _, simple, flags, dx, dy, _ = county.BUILDING.unpack_from(raw, pos)
            pos += county.BUILDING.size
            lengths = [simple]
            if not simple:
                n, = struct.unpack_from("<H", raw, pos)
                lengths = struct.unpack_from(f"<{n}H", raw, pos+2)
                pos += 2+2*n
            shape = county.WIDE if flags & 32768 else county.NARROW
            rings = []
            for length in lengths:
                end = pos+length*shape.size
                rings.append([(x+(a+dx)/2, y+(b+dy)/2) for a, b in shape.iter_unpack(raw[pos:end])])
                pos = end
            roof = sh.Polygon(rings[0], rings[1:])
            if hull.intersects(roof):
                overlap[address] = round(hull.intersection(roof).area, 4)
    if overlap != {4051256: 0.2674}:
        raise ValueError(f"Check liner and foreground building overlap {overlap}")
    print("Only roof 4051256 touches the hull, by 0.2674 m²")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("survey", type=Path)
    parser.add_argument("--ring", type=Path, help="Registered la-basin-ring.bin or compressed transport")
    args = parser.parse_args()
    geometry = survey(args.survey)
    if args.ring:
        check_roofs(args.ring, geometry)
