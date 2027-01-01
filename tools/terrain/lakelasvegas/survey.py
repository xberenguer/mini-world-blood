"""Offline physical features for Lake Las Vegas. OSM contributors, ODbL 1.0.

One bounded node crop, no statewide node index, addresses or downloaded tiles.
See prepare.py for the entry point and reprojection.
"""

import json
from hashlib import file_digest, sha256
from pathlib import Path

import numpy as np
import shapely as sh

from ..south_district.grid import PBF, XY

LAKE, DAM = 109629546, 109629543
SOUTH, REFLECTION = 3947496, 7729531
# Pinned physical tags only. Do not retain names, addresses or other metadata.
KEYS = (
    "natural",
    "leisure",
    "landuse",
    "golf",
    "waterway",
    "man_made",
    "building",
    "building:part",
    "highway",
    "tunnel",
    "bridge",
    "amenity",
    "area:highway",
    "water",
    "intermittent",
    "location",
    "layer",
    "surface",
)
PIN = "c6a65cdad28233072ee7e5ed94a160991e587204b015201bf1ee8e7ebefe14af"


def require(ok, issue):
    if not ok:
        raise ValueError(f"Lake Las Vegas survey mismatch ({issue})")


def crop(path):
    import osmium as osm

    with path.open("rb") as f:
        require(file_digest(f, "sha256").hexdigest() == PBF, "Nevada edition")
    pool = osm.io.ThreadPool(1)

    def read(kind):
        return osm.FileProcessor(str(path), kind, thread_pool=pool)

    # Omit ways with no vertex near the two course envelopes. A crossing
    # motor street is also guarded by its independent VRD1/VST1 path below.
    nodes = {
        p.id: (p.location.x, p.location.y)
        for p in read(osm.osm.NODE)
        if -114.965 < p.lon < -114.875 and 36.076 < p.lat < 36.151
    }
    rels = {}
    rels_in = read(osm.osm.RELATION).with_filter(
        osm.filter.KeyFilter("golf", "leisure")
    )
    for r in rels_in:
        if r.tags.get("type") != "multipolygon" or not (
            "golf" in r.tags or r.id in (SOUTH, REFLECTION)
        ):
            continue
        members = [(m.ref, m.role) for m in r.members if m.type == "w"]
        rels[r.id] = (dict(r.tags), members)
    ids = {i for _, members in rels.values() for i, _ in members}
    items = {}
    for w in read(osm.osm.WAY):
        refs = w.nodes
        if len(refs) < 2 or not (
            refs[0].ref in nodes
            or refs[-1].ref in nodes
            or refs[len(refs) // 2].ref in nodes
        ):
            continue
        if w.id in ids or any(key in w.tags for key in KEYS[:13]):
            items[w.id] = (dict(w.tags), [n.ref for n in refs])
    # A tiny set of remote endpoints has very sparse 64-bit IDs. Avoid a
    # library bitset sized by their numerical range on low-memory machines.
    extra = {n for _, refs in items.values() for n in refs if n not in nodes}
    for p in read(osm.osm.NODE):
        if p.id in extra:
            nodes[p.id] = (p.location.x, p.location.y)
            extra.remove(p.id)
            if not extra:
                break
    data = {
        i: (t, [nodes[n] for n in refs])
        for i, (t, refs) in items.items()
        if all(n in nodes for n in refs)
    }
    return encode(data, rels)


def encode(ways, rels):
    def tags(t):
        return {k: t[k] for k in KEYS if k in t}

    selected = {
        i: [tags(t), v]
        for i, (t, v) in rels.items()
        if ("golf" in t or i in (SOUTH, REFLECTION)) and any(j in ways for j, _ in v)
    }
    members = {j for t, v in selected.values() for j, _ in v}
    local = {
        i: [tags(t), v]
        for i, (t, v) in ways.items()
        if i in members or any(k in t for k in KEYS[:13])
    }
    return json.dumps([local, selected], sort_keys=True, separators=(",", ":")).encode()


def survey(pbf: Path, folder: Path, check: bool):
    cache = folder / "local.json"
    require(not cache.is_symlink(), "private cache path")
    data = cache.read_bytes() if cache.exists() else crop(pbf)
    require(sha256(data).hexdigest() == PIN, "local geometry")
    if not cache.exists() and not check:
        with cache.open("xb") as f:
            f.write(data)
    ways, rels = json.loads(data)
    return {int(i): v for i, v in ways.items()}, {int(i): v for i, v in rels.items()}


def geo(points):
    lon, lat = np.asarray(points).T / 1e7
    return sh.LineString(np.column_stack(XY(lon, lat)))


def ring(lines):
    # Join split ways before filling. A broken relation cannot give a lawn
    # or fairway just by connecting the endpoints with a chord.
    if not lines:
        return sh.Polygon()
    # A tee and a rough can both be tagged as outer and overlap. Fill
    # closed members independently. Only chain the unclosed fragments.
    whole = [sh.Polygon(p) for p in lines if p.is_ring]
    parts = [p for p in lines if not p.is_ring]
    polygons, cuts, tails, bad = sh.polygonize_full(parts)
    require(cuts.is_empty and tails.is_empty and bad.is_empty, "open ring")
    return sh.union_all([*whole, *polygons.geoms])


def relation(index, item):
    _, members = item
    if not any(role == "outer" for _, role in members):
        return None

    def part(which):
        return ring([index[i] for i, role in members if role == which])

    shell, cut = part("outer"), part("inner")
    require(shell.is_valid and not shell.is_empty, "empty shell")
    return shell.difference(cut)
