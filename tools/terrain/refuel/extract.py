"""Bounded, exact OSM geometry pass. Keep all coordinates and way IDs.
The compressed intermediate can be reused for tag and scope checks.
"""
from collections import Counter
import gzip
import json
import math
from pathlib import Path
import sys
import tempfile
import time

from . import source

RADIUS = 35.0
METRES = None
TYPES = {"n": "node", "w": "way", "r": "relation"}


def metres(lon, lat):
    global METRES
    if METRES is None:
        from pyproj import Transformer
        METRES = Transformer.from_crs(4326, 32611, always_xy=True)
    return METRES.transform(lon, lat)


def world(lon, lat):
    east = (lon+115.1728)*90000
    north = (lat-36.1142)*111000
    x = 830.8245+.277079*east-.267761*north
    y = 513.8031-.186376*east-.195327*north
    return x, y


def camera(x, y):
    def rounded(v):
        return int(math.copysign(math.floor(abs(v)+.5), v))
    return max(-37888, min(25088, rounded(2*x-1280))), max(-21504, min(19840, rounded(2*y-832)))


def inside(city, lon, lat, e, n):
    if city == "la":
        return 320000 <= e < 448000 and 3712000 < n <= 3808000
    x, y = world(lon, lat)
    return -18944 <= x < 13824 and -10752 <= y < 10752


def url(uid):
    return "https://www.openstreetmap.org/"+TYPES[uid[0]]+"/"+uid[1:]


def shape(row, ways, point):
    import shapely as sh
    uid = row["object_id"]
    if "ll" in row:
        return sh.Point(*metres(*row["ll"])), "point"
    if uid.startswith("w"):
        refs = ways[uid]
        row["node_ids"] = refs
        if len(refs) > 3 and refs[0] == refs[-1] and row["tags"].get("area") != "no":
            g = sh.Polygon([point[k] for k in refs])
            if not g.is_valid:
                return sh.make_valid(g), "invalid_ring_review"
            return g, "closed_way"
        return sh.LineString([point[k] for k in refs]), "open_way_review"
    parts = row["members"]
    if row["tags"].get("type") == "multipolygon":
        lines = [[point[k] for k in ways[w]] for w, role in parts
                 if w[0] == "w" and role in ("", "outer", "inner")]
        if not lines:
            raise ValueError("No mapped rings for "+uid)
        g = sh.build_area(sh.MultiLineString(lines))
        if g.is_empty or not g.is_valid:
            raise ValueError("Unassembled geometry for "+uid)
        return g, "multipolygon"
    # A site relation is a collection. Never turn its envelope into a lot.
    pts = [point[int(k[1:])] for k, _ in parts if k.startswith("n")]
    lines = [sh.LineString([point[i] for i in ways[k]]) for k, _ in parts if k in ways]
    return sh.GeometryCollection([sh.Point(q) for q in pts]+lines), "member_collection"


def locations(city, features, ways, positions, raw):
    import shapely as sh
    from pyproj import Transformer
    reverse = Transformer.from_crs(32611, 4326, always_xy=True).transform
    xy = {k: metres(*v) for k, v in positions.items()}
    found = {}
    for uid, row in sorted(features.items()):
        g, geom = shape(row, ways, xy)
        if g.is_empty:
            raise ValueError("No geometry for "+uid)
        p = g.centroid
        lon, lat = row.get("ll", reverse(p.x, p.y))
        if not inside(city, lon, lat, p.x, p.y):
            continue
        if uid in raw:
            proof = raw[uid]
            if int(proof["version"]) != row["version"] or abs(p.x-float(proof["utm_e"])) > .02 or abs(p.y-float(proof["utm_n"])) > .02:
                raise ValueError("Station geometry mismatch at "+uid)
        row.update(city=city, url=url(uid), timestamp=source.PINS[city][2],
                   utm_e=round(p.x, 4), utm_n=round(p.y, 4), lon=round(lon, 10), lat=round(lat, 10),
                   geometry=geom, wkt=sh.to_wkt(g, rounding_precision=4))
        found[uid] = (row, g)
    if raw and not raw.keys() <= found.keys():
        raise ValueError("Missing registered objects "+str(sorted(raw.keys()-found.keys())[:6]))
    return found


def groups(pbf, pool):
    rows = []
    for w in source.services(pbf, pool):
        if w.tags.get("area") == "yes" or not w.tags.get("highway") or len(w.nodes) < 2:
            continue
        refs = [n.ref for n in w.nodes]
        t = {k: v for k, v in w.tags if k.split(":")[0] in (
            "highway", "service", "access", "vehicle", "motor_vehicle", "motorcar", "hgv", "goods",
            "bus", "psv", "bicycle", "foot", "emergency", "delivery", "oneway", "name", "ref",
            "width", "maxwidth", "maxheight", "maxweight", "maxlength", "maxspeed", "lanes",
            "turn", "surface", "bridge", "tunnel", "layer", "level", "indoor", "junction",
            "barrier", "toll", "opening_hours", "destination", "smoothness", "incline", "drive_through")}
        rows.append(("w"+str(w.id), w.version, t, refs))
        if len(rows) == 1024:
            yield rows
            rows = []
    if rows:
        yield rows


def paths(city, sites, pbf, pool, keys, coords, controls):
    import numpy as np
    import shapely as sh
    selected = [(k, g) for k, (r, g) in sites.items()
                if r["kind"] in ("fuel", "charging_station", "fuel_pump", "charge_point")]
    tree = sh.STRtree([g for _, g in selected])
    for serial, batch in enumerate(groups(pbf, pool)):
        if serial % 32 == 0:
            source.memory_check()
        refs = np.array([i for _, _, _, ns in batch for i in ns], dtype=np.uint64)
        at = keys.searchsorted(refs)
        if np.any(keys[at] != refs):
            raise ValueError("Way reference outside service index")
        data = coords[at]
        ok = np.all(data != 0, axis=1)
        counts = np.array([len(w[3]) for w in batch])
        valid = np.logical_and.reduceat(ok, np.cumsum(counts)-counts)
        if not valid.all():
            # Never span a clipped missing waypoint.
            batch = [item for i, item in enumerate(batch) if valid[i]]
            data = data[np.repeat(valid, counts)]
            counts = counts[valid]
            if not batch:
                continue
        x, y = metres(data[:, 0]*1.e-7, data[:, 1]*1.e-7)
        lines = sh.linestrings(np.column_stack([x, y]), indices=np.repeat(np.arange(len(batch)), counts))
        close = {}
        for i, k in zip(*tree.query(lines, predicate="dwithin", distance=RADIUS)):
            uid, g = selected[k]
            wid, _, _, ns = batch[i]
            row = sites[uid][0]
            line = lines[i]
            if uid.startswith("n") and int(uid[1:]) in ns:
                basis = "station_node"
            elif any(m == wid for m, _ in row.get("members", [])):
                basis = "member_way"
            elif g.geom_type in ("MultiPolygon", "Polygon") and g.covers(line):
                basis = "within_area"
            elif g.intersects(line):
                basis = "touch" if g.touches(line) else "intersects"
            else:
                basis = "proximity"
            close.setdefault(i, []).append((uid, basis, round(g.distance(line), 4)))
        for i, links in sorted(close.items()):
            uid, version, tags, ns = batch[i]
            coords_utm = [[round(a, 4), round(b, 4)] for a, b in lines[i].coords]
            yield dict(city=city, way_id=uid, version=version, url=url(uid), timestamp=source.PINS[city][2],
                       node_ids=ns, points_utm=coords_utm, tags=tags,
                       node_tags={k: rules for k in ns if (rules := controls.get(k))}, links=sorted(links))


def write(out, row):
    out.write(json.dumps(row, ensure_ascii=False, separators=(",", ":"), allow_nan=False).encode()+b"\n")


def run(city, pbf, registry, folder):
    started = time.monotonic()
    pool = source.verify(city, pbf)
    raw = source.registry(registry)[1] if city == "vegas" else {}
    features, ways, ids = source.select(pbf, pool)
    count, requested = source.service_ids(pbf, pool)
    print(city, len(features), "source objects,", count, "service ways,", len(requested), "node refs", flush=True)
    keys, coords, positions, controls = source.coordinates(pbf, pool, requested, ids)
    retained = locations(city, features, ways, positions, raw)
    print(city, Counter(row["kind"] for row, _ in retained.values()), flush=True)
    folder.mkdir(parents=True, exist_ok=True)
    with tempfile.TemporaryDirectory(dir=folder) as tmp:
        path = Path(tmp)/(city+".jsonl.gz")
        with gzip.GzipFile(filename=str(path), mode="wb", mtime=0) as out:
            write(out, [city, *source.PINS[city]])
            for row, _ in retained.values():
                write(out, row)
            lines = 0
            for row in paths(city, retained, pbf, pool, keys, coords, controls):
                write(out, row)
                lines += 1
        path.replace(folder/path.name)
    print(city, lines, "nearby ways", int(time.monotonic()-started), "seconds",
          source.memory_check(), "peak KiB", flush=True)


if __name__ == "__main__":
    source.limit()
    if len(sys.argv) != 5 or sys.argv[1] not in source.PINS:
        raise SystemExit("python -B -m tools.terrain.refuel.extract vegas|la PBF REGISTER OUT")
    run(sys.argv[1], *(Path(p) for p in sys.argv[2:]))
