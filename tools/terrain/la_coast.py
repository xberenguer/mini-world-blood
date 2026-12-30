#!/usr/bin/env python3
"""Prepare the public LA coast geometry from the companion dated query.

Run with a saved, unmodified Overpass response. Do not commit that response.
Coordinates use eighths of metres relative to the same UTM origin as LA.
"""
from __future__ import annotations

import argparse
import hashlib
import json
import math
from collections import Counter
from pathlib import Path

import shapely as sh
from pyproj import Transformer
from shapely.geometry import LineString, Point, Polygon, box
from shapely.ops import linemerge, polygonize, unary_union

DIGEST = "5809b00a129a38abfef0cb79703cd3024474a124c65b8dccdf1e7172cbbfcfc5"
PROJECTION = Transformer.from_crs(4326, 32611, always_xy=True)
PIERS = {22728853, 38340876, 49605145, 49605324, 49649926, 49651537, 9363404}
STEP = 4096
SCALE = 8

# Outer Cabrillo. Northing in decimetres from -38200 m at 15 m steps
# east from -4335 m. The October 2023 B23 ground profile is evaluated
# at 1.386 m NAVD88 (NOAA 9410660, mean high water).
CABRILLO = (-112, -49, 9, 69, 117, 154, 184, 209, 230, 247, 262, 276, 282,
            289, 292, 291, 286, 279, 271, 254, 234, 216, 190, 160, 134)


def offset(lon, lat):
    x, y = PROJECTION.transform(lon, lat)
    return x - 385288, y - 3768814


def coords(row):
    return [offset(p["lon"], p["lat"]) for p in row.get("geometry", ()) if p]


def feature(row):
    t = row.get("tags", {})
    if t.get("emergency") in ("lifeguard", "life_guard") or t.get("lifeguard") == "tower" or t.get("tower:type") == "lifeguard":
        return "lifeguard"
    return t.get("natural") or t.get("man_made") or t.get("barrier") or t.get("attraction")


def geometry(row):
    if row["type"] == "node":
        return Point(*offset(row["lon"], row["lat"]))
    if row["type"] == "relation":
        def parts(role):
            edges = [LineString(coords(m)) for m in row["members"]
                     if m["role"] == role and len(coords(m)) > 1]
            return unary_union(list(polygonize(edges)))
        return parts("outer").difference(parts("inner"))
    pts = coords(row)
    if len(pts) < 2:
        return Polygon()
    if len(pts) > 3 and pts[0] == pts[-1]:
        return sh.make_valid(Polygon(pts))
    return LineString(pts)


def polygons(geom):
    if geom.is_empty:
        return
    if geom.geom_type == "Polygon":
        yield geom
    elif hasattr(geom, "geoms"):
        for child in geom.geoms:
            yield from polygons(child)


def pack(poly, kind, edge=None):
    rings = []
    for ring in [poly.exterior, *poly.interiors]:
        xy = []
        for x, y in list(ring.coords)[:-1]:
            p = round(x*SCALE), round(y*SCALE)
            if not xy or xy[-1] != p:
                xy.append(p)
        if len(xy) > 1 and xy[-1] == xy[0]:
            xy.pop()
        if len(set(xy)) < 3:
            if not rings:
                return
            continue
        rings.append(xy)
    pts = [p for xy in rings for p in xy]
    # Split long polygons on a whole grid line to protect the shared scan converter.
    if len(pts) > 620:
        x, y, u, v = poly.bounds
        assert max(u-x, v-y) > 2
        if u-x > v-y:
            zones = box(x-1, y-1, (x+u)/2, v+1), box((x+u)/2, y-1, u+1, v+1)
        else:
            zones = box(x-1, y-1, u+1, (y+v)/2), box(x-1, (y+v)/2, u+1, v+1)
        for zone in zones:
            for sub in polygons(poly.intersection(zone)):
                yield from pack(sub, kind, edge)
        return
    x, y = map(min, zip(*pts))
    u, v = map(max, zip(*pts))
    assert u-x < 65536 and v-y < 65536
    payload = []
    for ring in rings:
        payload.append(len(ring))
        payload.extend(((a-x) << 16) | (b-y) for a, b in ring)
        if kind == 1:
            flags = [edge(*ring[j-1], *point) for j, point in enumerate(ring)]
            for start in range(0, len(flags), 16):
                payload.append(sum(v << (2*j) for j, v in enumerate(flags[start:start+16])))
    yield [(kind << 24) | (len(payload) + 4), x+640000, y+480000, ((u-x) << 16) | (v-y), *payload]


def features(rows):
    coast = linemerge([LineString(coords(r)) for r in rows if feature(r) == "coastline"])
    main, *islands = sorted(coast.geoms, key=lambda p: -p.length)
    assert not main.is_ring and all(g.is_ring for g in islands)
    assert main.coords[0][0] < -65000 and main.coords[-1][0] > -4000
    # Adjust the exposed beach profile only. Keep the inner harbor
    # coastline and all navigational polygons in port_traffic unchanged.
    vertices = list(main.coords)
    first = next(i for i, (x,y) in enumerate(vertices) if -4364 < x < -4350 and y < -38150)
    end = next(i for i, (x,y) in enumerate(vertices) if -3975 < x < -3900 and y < -38165)
    assert first < end and 8 < end-first < 30
    outer = [(-4335+15*i, -38200+n/10) for i,n in enumerate(CABRILLO)]
    main = LineString(vertices[:first] + outer + vertices[end:])
    assert main.is_simple
    coast = sh.MultiLineString([main, *islands])

    # Keep both water passes under the entire 1.3 km San Pedro blend.
    # Return along the spine of the outer beach, avoiding the sheltered
    # basin. The southern boundary tapers only in open water.
    edge = [offset(-118.300, 34.1 - i/100) for i in range(39)]
    edge += [(-5750,-37750), (-4380,-37750), (-4380,-38080),
             (-4210,-38080), (-4110,-38108), (-3976,-38147),
             (-3875,-38193), (-3675,-38313), (-3600,-38365),
             (-3600,-47500), (-3600,-51000)]
    clip = Polygon([(-76000, 7000), *edge, (-76000,-51000)])
    assert clip.is_valid
    sea = Polygon([*main.coords, (2000, -51000), (-76000, -51000), (-76000, 5000)])
    sea = sh.make_valid(sea).difference(unary_union([Polygon(i) for i in islands]))
    marina = next(geometry(r) for r in rows if r["id"] == 27624580)
    assert marina.area > 1e6
    sea = sea.union(marina).intersection(clip).simplify(0.68)
    assert sea.is_valid
    shore = coast.intersection(clip)
    near = shore.buffer(500, quad_segs=2).union(marina.buffer(40))
    parts = {i: [] for i in range(1, 10)}
    codes = Counter()
    for r in rows:
        key = feature(r)
        if key in (None, "coastline", "water", "big_wheel"):
            continue
        geom = geometry(r)
        if geom.is_empty or (key != "pier" and not geom.intersects(near)):
            continue
        code, width = 0, 0.0
        if key in ("beach", "sand", "shingle"):
            if key == "sand" and geom.distance(shore) > 75:
                continue
            code = 2
        elif key in ("rock", "rocks", "scree", "bare_rock", "cliff"):
            if geom.distance(shore) > 90:
                continue
            code, width = 3, 2.6 if key == "cliff" else 1.8
        elif key == "reef":
            code, width = 4, 2.0
        elif key in ("seawall", "breakwater", "groyne"):
            code, width = 5, {"seawall": 1.8, "groyne": 3.0, "breakwater": 5.5}[key]
        elif key == "pier":
            if r["id"] == 545584977:  # Centerline of the Hermosa polygon.
                continue
            code, width = (7, 4.2) if r["id"] in PIERS else (6, 1.2)
        elif key == "lifeguard":
            code, width = 8, 1.65
            geom = geom.centroid
        if not code:
            continue
        if geom.area == 0 and width:
            geom = geom.buffer(width, quad_segs=1, cap_style="square", join_style="bevel")
        geom = geom.intersection(clip)
        if geom.is_empty or geom.area < 1:
            continue
        codes[key] += 1
        parts[code].extend(polygons(geom))
    parts[1] = [sea]
    # Preserve mapped dry beach inland of the surveyed waterline.
    # Do not fill a marina basin with a generalized sand polygon.
    # Match edges to their shoreline setting. An
    # artificial polygon cut must never seed a line of breaking waves.
    waterline = sea.boundary.buffer(0.12, quad_segs=2)
    beach = unary_union(parts[2]).buffer(16)
    open_coast = shore.buffer(2, quad_segs=3)
    for area in (waterline, beach, open_coast):
        sh.prepare(area)

    def edge(a, b, c, d):
        x, y = (a+c)/(2*SCALE), (b+d)/(2*SCALE)
        if not sh.contains_xy(waterline, x, y):
            return 0
        if not sh.contains_xy(open_coast, x, y):
            return 1 if x < -11000 and y > -16000 else 0
        if sh.contains_xy(beach, x, y):
            return 3
        # Shelter the inner marinas and Ballona channel.
        if (-20400 < x < -17500 and -10700 < y < -7600) or (-15300 < x < -13400 and -24500 < y < -21900):
            return 1
        return 2

    for kind in range(1, 9):
        group = unary_union(parts[kind])
        if kind == 2:
            group = group.difference(sea)
        if kind == 4:
            # Submerged reef polygons cannot cover dry cliff faces.
            group = group.intersection(sea)
        if kind > 1:
            group = group.simplify({2: 0.6, 3: 0.58, 4: 0.5, 5: 0.35, 6: 0.28, 7: 0.1, 8: 0.1}[kind])
        for p in sorted(polygons(group), key=lambda q: q.bounds):
            x, y, u, v = p.bounds
            if u-x < STEP and v-y < STEP:
                yield from pack(p, kind, edge)
                continue
            for a in range(math.floor(x/STEP), math.ceil(u/STEP)):
                for b in range(math.floor(y/STEP), math.ceil(v/STEP)):
                    region = box(a*STEP, b*STEP, (a+1)*STEP, (b+1)*STEP)
                    for q in polygons(p.intersection(region)):
                        yield from pack(q, kind, edge)
    print(f"Shore {shore.length / 1000:.2f} km. Selected features {dict(sorted(codes.items()))}")


def generate(path):
    rows = sorted(json.loads(path.read_text())["elements"], key=lambda r: (r["type"], r["id"]))
    payload = json.dumps(rows, separators=(",", ":"), sort_keys=True).encode()
    if hashlib.sha256(payload).hexdigest() != DIGEST:
        raise ValueError("coast survey changed, inspect coverage and topology before accepting")
    records = list(features(rows))
    out = ["namespace projector", "", "// Rebuild with tools/terrain/la_coast.py. See tools/terrain/LA-COAST.md.",
           "// OpenStreetMap contributors, ODbL 1.0. Shapes in eighths of a metre.", ""]
    for index, (lo, hi) in enumerate(((1, 1), (2, 5), (6, 6), (7, 8))):
        data = [v for record in records if lo <= record[0] >> 24 <= hi for v in record]
        print(lo, hi, len(data), "words")
        out += [f"priv fn coast_layer_{index}()->[u32;{len(data)}] {{", "    ["]
        for k in range(0, len(data), 9):
            row = ",".join(f"0x{x:08x}" for x in data[k:k+9])
            out.append("        " + row + ("," if k+9 < len(data) else ""))
        out += ["    ]", "}", ""]
    return "\n".join(out)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("response", type=Path)
    parser.add_argument("output", type=Path)
    opts = parser.parse_args()
    opts.output.write_text(generate(opts.response))
