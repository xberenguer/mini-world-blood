"""Compile selected seafront outlines, checking the patio against mapped paths.

Run shore_food.osmql once and retain its unedited JSON outside Git. Needs
pyproj and Shapely 2.1+. Only local metric outlines go into the projector.
"""
import argparse
import json
from pathlib import Path

from pyproj import Transformer
from shapely import constrained_delaunay_triangles
from shapely.geometry import LineString, Polygon
from shapely.geometry.polygon import orient

# Way, start and end of the seaward frontage, usable patio depth (dm).
# Negative depths use roof space. Zero means glazing and no projected seating.
SITES = [
    (440270395, 4379988549, 4379988547, -58, "Gaucho Beach"),
    (441318164, 4390804694, 4390804697, 45, "Saltwater Deck"),
    (60447166, 753136469, 6949685069, 30, "Mariasol"),
    (336894277, 3439778870, 3439778866, 0, "Perry's 1200"),
    (408470207, 4103924671, 4103924669, 34, "Perry's 2400"),
    (413243961, 4145983650, 4145983658, 30, "Perry's 2600"),
    (422268212, 4220089169, 4220089204, 41, "Back on the Beach"),
    (412766818, 2624373021, 4141054361, -48, "The Venice Whaler"),
    (413242003, 4145969439, 4145969509, 27, "The Waterfront"),
    (413168561, 14401034544, 4144998436, 27, "Sidewalk Cafe"),
    (336889635, 4386278863, 4386278867, 27, "The Albright"),
    (336889637, 3439710011, 3435875575, 0, "Pier Burger"),
    (336889638, 5599380325, 6050363783, 0, "Bubba Gump"),
    (441469044, 4392113103, 4392113108, 33, "Belmont Brewing"),
    (442661322, 4403333241, 4403333277, 0, "The Strand House"),
    (336889649, 3439710065, 3439710063, 34, "Big Dean's"),
]
HALF_WIDTH = dict(residential=4, tertiary=5, secondary=7, service=2.7,
                  cycleway=1.9, pedestrian=2.5, footway=1.1, path=1.15)
PROJECT = Transformer.from_crs(4326, 32611, always_xy=True)


def xy(point):
    e, n = PROJECT.transform(point["lon"], point["lat"])
    return (round((e - 385288) * 100), round((n - 3768814) * 100))


def clear(seats, depth, footprint, obstacles, name):
    if depth < 0:
        if not footprint.covers(seats):
            raise ValueError(f"{name}: seating outside roof")
    elif depth > 0:
        if footprint.intersection(seats).area > 0.01:
            raise ValueError(f"{name}: patio crosses a wall")
        for key, shape in obstacles:
            if shape.intersects(seats):
                raise ValueError(f"{name}: review clearance at way {key}")


def venue(row, features):
    key, left, right, depth, name = row
    source = features[key]
    outline = list(map(xy, source["geometry"]))
    ring = orient(Polygon(outline), sign=-1)
    if not (outline[0] == outline[-1] and ring.is_valid):
        raise ValueError(f"{name}: invalid building")
    path = list(ring.exterior.coords)[:-1]
    if len(path) > 48 or len(set(path)) != len(path):
        raise ValueError(f"{name}: invalid vertex count")
    nodes = dict(zip(source["nodes"], outline))
    a, b = path.index(nodes[left]), path.index(nodes[right])
    if abs(a - b) not in (1, len(path)-1):
        raise ValueError(f"{name}: front no longer on an edge")
    x = round((path[a][0] + path[b][0]) / 2)
    y = round((path[a][1] + path[b][1]) / 2)
    dx, dy = path[b][0] - path[a][0], path[b][1] - path[a][1]
    length = (dx * dx + dy * dy)**0.5
    if not 650 < length < 3100:
        raise ValueError(f"{name}: review frontage")

    def local(u, v):
        return x + u*dx - dy*v/length, y + u*dy + dx*v/length

    if depth:
        outer, inner = (depth*10+8, -50) if depth < 0 else (depth*10, 35)
        zones = []
        for idx, feature in features.items():
            tags = feature.get("tags", {})
            if idx == key:
                continue
            if "highway" in tags:
                way = LineString(list(map(xy, feature["geometry"])))
                zones.append((idx, way.buffer(100*HALF_WIDTH.get(tags["highway"], 2))))
            elif "building" in tags:
                zones.append((idx, Polygon(list(map(xy, feature["geometry"]))).buffer(0)))
        seats = Polygon([local(u, v) for u, v in
                         ((-.40, inner), (.40, inner), (.40, outer), (-.40, outer))])
        clear(seats, depth, ring, zones, name)
    triangles = constrained_delaunay_triangles(ring)
    faces = sorted(tuple(sorted(path.index(pt) for pt in tri.exterior.coords[:-1]))
                   for tri in triangles.geoms)
    if len(faces) != len(path)-2 or abs(triangles.area - ring.area) > .01:
        raise ValueError(f"{name}: invalid cap")
    points = [(int(u)-x, int(v)-y) for u, v in path]
    return (x, y, a, b, depth), points, faces


def array(name, types, rows, width):
    values = [str(r).replace(" ", "") for r in rows]
    lines = [",".join(values[i:i+width]) for i in range(0, len(rows), width)]
    return "const {}:[({});{}]=[\n    {}]\n".format(name, types, len(rows), ",\n    ".join(lines))


# Primary intersecting County record for each facade. Preserve the
# surveyed height of a building already extruded by the LAH1 layer.
# Ring entries are signed. The two adjacent forms at Belmont and the
# smaller outbuildings at Dean's keep their own dimensions in the map.
MATCHES = (0, -4407998, 28824456, 29982666, 27641912, 27276684, 31502358,
           23626288, 26539936, 25298112, 29208166, 28824762, 28824720,
           -4304064, 7489860, 29208474)


def registered(folder):
    import hashlib
    if __package__:
        from . import check_la_basin as wire
    else:
        import check_la_basin as wire
    matched = {}
    for name, spec, sign in (("buildings", wire.CORE, 1), ("ring", wire.RING, -1)):
        raw = (folder / f"la-basin-{name}.bin").read_bytes()
        if hashlib.sha256(raw).hexdigest() != spec.sha256:
            raise ValueError(f"review the {name} edition before matching fronts")
        for key in MATCHES:
            if key*sign > 0:
                _, _, bits, _, _, color = wire.BUILDING.unpack_from(raw, abs(key))
                matched[key] = bits & 4095, color
    return matched


def compile_venues(data, matches):
    if "remark" in data:
        raise ValueError(data["remark"])
    features = {e["id"]: e for e in data["elements"] if e["type"] == "way"}
    if not any("highway" in v.get("tags", {}) for v in features.values()):
        raise ValueError("missing walk and cycle networks")
    rows, points, faces = [], [], []
    colors = []
    for site, address in zip(SITES, MATCHES, strict=True):
        (e, n, a, b, depth), path, cap = venue(site, features)
        if address:
            height, rgb = matches[address]
        else:
            height = round(float(features[site[0]]["tags"]["height"]) * 10)
            rgb = 0
        if not 25 < height < 140:
            raise ValueError(f"{site[-1]}: invalid height")
        rows.append((e, n, height, a, b, depth, len(points), len(path), len(faces)))
        colors.append(str(rgb))
        points.extend(path)
        faces.extend(cap)
    result = """namespace projector

// Generated by tools/terrain/shore_food.py. OpenStreetMap contributors,
// ODbL 1.0. Snapshot 2026-12-30. Vertex offsets in cm. Height and usable
// patio depth in dm. See docs/la/WATERFRONT.md for limits and estimates.
// East, north, height, front edge, patio, vertex start/count, face start.
"""
    return (result + array("CAFE_SITES", "i32,i32,i32,u64,u64,i32,u64,u64,u64", rows, 1)
            + "\nconst CAFE_RGB:[u16;16]=[" + ",".join(colors) + "]\n"
            + "\n" + array("CAFE_POINTS", "i16,i16", points, 6)
            + "\n" + array("CAFE_FACES", "u8,u8,u8", faces, 8))


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("survey", type=Path)
    parser.add_argument("pack", type=Path)
    parser.add_argument("output", type=Path)
    args = parser.parse_args()
    args.output.write_text(compile_venues(json.loads(args.survey.read_bytes()), registered(args.pack)))
