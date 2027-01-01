"""Offline road, rail, shore and cover registration.

Pin the same OSM edition as the city. The buffers are conservative
game visibility clearances, not measurements of a pavement or right of way.
A missing lane width never grants permission to inundate a road.
"""

import argparse
import gzip
import hashlib
import math
import struct
from collections import Counter
from pathlib import Path

import numpy as np
import osmium as osm
import shapely as sh

from ..south_district.grid import PBF, XY

REGION = sh.box(628420, 3975000, 691780, 4028450)
# Lake Las Vegas is the requested eastern endpoint. Do not include Lake Mead.
EAST = sh.box(684500, 3993000, 691780, 4001200)
INLAND = sh.union(sh.box(628420, 3975000, 684500, 4028450), EAST)
ROADS = {
    "motorway": 3,
    "trunk": 2,
    "primary": 2,
    "secondary": 2,
    "tertiary": 2,
    "residential": 2,
    "living_street": 1,
    "service": 1,
    "unclassified": 2,
    "road": 2,
    "busway": 1,
    "track": 1,
    "pedestrian": 1,
    "raceway": 1,
}
WATER = {"lake", "pond", "reservoir", "river", "canal", "oxbow", "lagoon", "stream"}
TAG = struct.Struct("<BQfI")


def classify(t, ring):
    if t.get("tunnel") not in (None, "no") or t.get("location") == "underground":
        return None
    if ring and (
        t.get("building", "no") != "no" or t.get("building:part", "no") != "no"
    ):
        return 1, 1.25
    if ring and (
        t.get("leisure") in ("pitch", "track", "stadium", "swimming_pool", "playground")
        or t.get("amenity") in ("parking", "parking_space")
        or t.get("aeroway") == "apron"
    ):
        return 2, 0.65
    if ring and t.get("natural") == "water" and t.get("water", "pond") in WATER:
        if t.get("intermittent") == "yes" or t.get("seasonal") == "yes":
            return None
        return 4, 0.0
    highway = t.get("highway", "")
    if t.get("railway") in ("rail", "monorail", "light_rail", "tram"):
        return 3, 4.1
    if t.get("bridge", "no") != "no" and highway:
        return 3, 4.5 if highway not in ROADS else 3.0 * ROADS[highway] + 1.5
    if highway.endswith("_link") or highway in ROADS:
        try:
            lanes = float(t.get("lanes", str(ROADS.get(highway, 1))))
        except ValueError:
            lanes = ROADS.get(highway, 1)
        if not math.isfinite(lanes) or not 1 <= lanes <= 15:
            lanes = ROADS.get(highway, 1)
        return 3, lanes * 1.8 + 1.45
    return None


def prepare(pbf, output):
    with pbf.open("rb") as f:
        if hashlib.file_digest(f, "sha256").hexdigest() != PBF:
            raise ValueError("wrong state edition")
    src = osm.FileProcessor(
        str(pbf), osm.osm.NODE | osm.osm.WAY, thread_pool=osm.io.ThreadPool(1)
    )
    src.with_locations("flex_mem").with_filter(osm.filter.EntityFilter(osm.osm.WAY))
    src.with_filter(
        osm.filter.KeyFilter(
            "building",
            "building:part",
            "leisure",
            "amenity",
            "highway",
            "railway",
            "aeroway",
            "natural",
        )
    )
    n = Counter()
    tmp = output.with_suffix(".pending")
    with (
        tmp.open("wb") as raw,
        gzip.GzipFile(
            filename="", fileobj=raw, mode="wb", mtime=0, compresslevel=2
        ) as f,
    ):
        f.write(bytes.fromhex(PBF))
        for w in src:
            if len(w.nodes) < 2:
                continue
            pos = w.nodes[0].location
            if not pos.valid() or not (
                -115.76 < pos.lon < -114.73 and 35.80 < pos.lat < 36.51
            ):
                continue
            kind = classify(w.tags, w.is_closed() and len(w.nodes) >= 4)
            if kind is None:
                continue
            if not all(pt.location.valid() for pt in w.nodes):
                continue
            coords = np.array([(p.lon, p.lat) for p in w.nodes])
            e, y = XY(coords[:, 0], coords[:, 1])
            xy = np.column_stack((e, y))
            g = sh.LineString(xy) if kind[0] == 3 else sh.Polygon(xy)
            if not sh.intersects(INLAND, g) or g.is_empty:
                continue
            if kind[0] == 4 and (g.area < 140 or g.area > 2e6):
                continue
            if not g.is_valid:
                g = sh.make_valid(g)
            part = sh.to_wkb(g)
            f.write(TAG.pack(kind[0], w.id, kind[1], len(part)))
            f.write(part)
            n[kind[0]] += 1
    tmp.replace(output)
    print(n, flush=True)


class Cover:
    def __init__(self, path):
        kinds = []
        widths = []
        ids = []
        geoms = []
        with gzip.open(path) as f:
            if f.read(32) != bytes.fromhex(PBF):
                raise ValueError("wrong occlusion edition")
            while t := f.read(TAG.size):
                k, i, w, length = TAG.unpack(t)
                kinds.append(k)
                widths.append(w)
                ids.append(i)
                geoms.append(f.read(length))
        self.shape = sh.from_wkb(geoms)
        self.width = np.asarray(widths)
        self.ids = np.asarray(ids)
        self.kind = np.asarray(kinds)
        self.idx = sh.STRtree(self.shape)

    def protected(self, g, e, n, pond=False):
        # Query local features only. A clipped water sample can never spill
        # from one side of a road deck into the other during animation.
        group = self.idx.query(sh.envelope(g).buffer(32))
        if pond:
            group = group[self.kind[group] != 4]
        if len(group) == 0:
            return np.zeros(len(e), bool)
        dist = sh.distance(self.shape[group], g)
        group = group[dist <= self.width[group] + 1]
        if len(group) == 0:
            return np.zeros(len(e), bool)
        shape = sh.buffer(self.shape[group], self.width[group], quad_segs=2)
        a = sh.STRtree(shape)
        protected = np.zeros(len(e), bool)
        for k in range(0, len(e), 32768):
            pts = sh.points(e[k : k + 32768], n[k : k + 32768])
            matches = a.query(pts, predicate="intersects")[0]
            protected[k + matches] = True
        return protected


if __name__ == "__main__":
    p = argparse.ArgumentParser()
    p.add_argument("pbf", type=Path)
    p.add_argument("output", type=Path)
    a = p.parse_args()
    prepare(a.pbf, a.output)
