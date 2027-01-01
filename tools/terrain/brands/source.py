"""Read the pinned Nevada PBF locally. All map data © OpenStreetMap
contributors, ODbL 1.0. Keep survey outputs outside the checkout.

The intermediate stream has one row per typed node or assembled area.
libosmium joins outer ways and holes before the metric spatial pass.
"""

import gzip
import hashlib
import json
import math
import os
import sys
import tempfile
from pathlib import Path

STAMP = "2026-12-26T21:21:21Z"
SIZE = 124670407
SHA = "9c3bddcb5d2fcbc0c648e59301325a34def8986118c1943c26db9afa77ee3c25"
RIDGE = -18944, -10752, 13824, 10752
CORE = -6243, -1664, 4893, 3200
SOURCE = "survey.jsonl.gz"
LICENSE = (
    "© OpenStreetMap contributors, ODbL 1.0, https://www.openstreetmap.org/copyright"
)
LIFE = (
    "abandoned",
    "demolished",
    "disused",
    "removed",
    "vacant",
    "razed",
    "closed",
    "destroyed",
    "was",
    "proposed",
    "construction",
    "former",
)
IDENTITY = (
    "brand",
    "brand:wikidata",
    "name",
    "name:en",
    "official_name",
    "alt_name",
    "short_name",
    "operator",
    "operator:wikidata",
    "wikidata",
    "branch",
    "ref",
)
USES = (
    "shop",
    "amenity",
    "office",
    "craft",
    "tourism",
    "leisure",
    "healthcare",
    "industrial",
    "man_made",
    "landuse",
    "building",
    "building:part",
    "aeroway",
)
HISTORY = tuple(
    a + ":" + b
    for a in LIFE
    for b in ("brand", "name", "shop", "amenity", "building", "industrial", "office")
)
KEYS = IDENTITY[:9] + USES + HISTORY + ("indoor", "brand:en")
KEEP = set(
    IDENTITY
    + USES
    + LIFE
    + HISTORY
    + (
        "addr:street",
        "addr:housenumber",
        "addr:city",
        "addr:postcode",
        "addr:unit",
        "unit",
        "level",
        "indoor",
        "entrance",
        "building:use",
        "building:levels",
        "height",
        "building:colour",
        "roof:shape",
        "roof:colour",
        "access",
        "opening_hours",
        "highway",
        "public_transport",
        "railway",
        "type",
        "location",
        "vending",
        "parking",
        "cuisine",
        "fuel:brand",
        "distribution",
        "service",
        "brand:en",
        "delivery",
        "post_office",
        "area",
        "warehouse",
        "military",
        "company",
        "site",
    )
)


def limit():
    for key in (
        "OPENBLAS_NUM_THREADS",
        "MKL_NUM_THREADS",
        "NUMEXPR_NUM_THREADS",
        "BLIS_NUM_THREADS",
        "OMP_NUM_THREADS",
        "OSMIUM_POOL_THREADS",
    ):
        os.environ[key] = "1"
    os.environ["OSMIUM_USE_POOL_THREADS_FOR_PBF_PARSING"] = "false"
    os.environ["PROJ_NETWORK"] = "OFF"
    os.umask(0o077)
    if sys.platform.startswith("linux"):
        import resource

        if os.environ.get("MALLOC_ARENA_MAX") != "1":
            os.environ["MALLOC_ARENA_MAX"] = "1"
            os.execv(sys.executable, sys.orig_argv)
        os.sched_setaffinity(0, {min(os.sched_getaffinity(0))})
        os.nice(max(0, 15 - os.nice(0)))
        old, hard = resource.getrlimit(resource.RLIMIT_AS)
        cap = 685_000_000
        resource.setrlimit(
            resource.RLIMIT_AS, (cap if old == -1 else min(old, cap), hard)
        )


def digest(path):
    with path.open("rb") as f:
        return hashlib.file_digest(f, "sha256").hexdigest()


def verify(path):
    if path.stat().st_size != SIZE or digest(path) != SHA:
        raise ValueError("Expected the pinned December 26 Nevada extract")


def world(lon, lat):
    e = (lon + 115.1728) * 90000
    n = (lat - 36.1142) * 111000
    return (
        830.8245 + 0.277079 * e - 0.267761 * n,
        513.8031 - 0.186376 * e - 0.195327 * n,
    )


def inside(x, y, bounds=RIDGE):
    left, top, right, bottom = bounds
    return left <= x < right and top <= y < bottom


def camera(x, y):
    def axis(u, start, end, size):
        offset = u * 2 - size / 2
        pixel = int(math.copysign(math.floor(abs(offset) + 0.5), offset))
        return max(2 * start, min(2 * end - size, pixel))

    return axis(x, RIDGE[0], RIDGE[2], 2560), axis(y, RIDGE[1], RIDGE[3], 1664)


def sheet(x, y):
    if not inside(x, y, CORE):
        return "outer_ridge"
    if x < -3555:
        return "summerlin"
    if x < -867:
        return "west"
    if x >= 3357 or y >= 1536:
        return "valley"
    return "north" if y < 0 or x < -99 else "south"


def compact(value):
    return json.dumps(
        value, separators=(",", ":"), ensure_ascii=False, allow_nan=False
    ).encode()


def gzip_out(path):
    return gzip.GzipFile(filename=str(path), mode="wb", compresslevel=3, mtime=0)


def tags(obj):
    return {k: v for k, v in obj.tags if k in KEEP}


def extract(pbf, folder):
    """Two bounded passes over sorted locations and ways. No dense ID table."""
    import osmium as osm

    verify(pbf)
    folder.mkdir(parents=True, exist_ok=True)
    pool = osm.io.ThreadPool(1)
    factory = osm.geom.WKBFactory()
    relations = {}
    counts = {"node": 0, "way": 0, "relation": 0, "missing": 0}
    manager = osm.area.AreaManager()

    class Members(osm.SimpleHandler):
        def relation(self, obj):
            if obj.tags.get("type") == "multipolygon":
                relations[obj.id] = [
                    (m.type + str(m.ref), m.role) for m in obj.members if m.type == "w"
                ]

    class Features(osm.SimpleHandler):
        def node(self, obj):
            loc = obj.location
            if not inside(*world(loc.lon, loc.lat)):
                return
            t = tags(obj)
            if not t:
                return
            stream.write(
                compact(["n" + str(obj.id), obj.version, t, [loc.lon, loc.lat], []])
                + b"\n"
            )
            counts["node"] += 1

        def area(self, obj):
            # Keep complete polygons. A closed footprint can span the ridge
            # boundary. Only its final metric centroid decides site inclusion.
            t = tags(obj)
            if not t or t.get("area") == "no":
                return
            if not (
                "building" in t
                or "building:part" in t
                or "shop" in t
                or "amenity" in t
                or "industrial" in t
                or "office" in t
                or "craft" in t
                or "tourism" in t
                or "healthcare" in t
                or "brand" in t
                or "brand:wikidata" in t
                or "brand:en" in t
                or "indoor" in t
                or "operator" in t
                or t.get("man_made") in ("works", "factory")
                or t.get("landuse")
                in ("retail", "commercial", "industrial", "warehouse", "depot")
                or "leisure" in t
                or any(k in t for k in HISTORY)
            ):
                return
            way = obj.from_way()
            oid = obj.orig_id()
            ref = ("w" if way else "r") + str(oid)
            parts = [] if way else relations.get(oid, [])
            try:
                geom = factory.create_multipolygon(obj)
            except RuntimeError as exc:
                if "invalid area" not in str(exc):
                    raise
                # Do not close a missing ring, infer a convex hull or draw
                # a pad. Retain the source ID for the separate review.
                geom = None
                counts["missing"] += 1
            stream.write(compact([ref, obj.version, t, geom, parts]) + b"\n")
            counts["way" if way else "relation"] += 1

    with tempfile.TemporaryDirectory(dir=folder) as scratch:
        tmp = Path(scratch)
        path = tmp / SOURCE
        features = Features()
        idx = osm.index.create_map("sparse_file_array," + str(tmp / "locations"))
        loc = osm.NodeLocationsForWays(idx)
        loc.ignore_errors()
        with gzip_out(path) as stream:
            stream.write(compact([SHA, STAMP, LICENSE]) + b"\n")
            with osm.io.Reader(pbf, osm.osm.NODE, thread_pool=pool) as reader:
                if reader.header().get("osmosis_replication_timestamp") != STAMP:
                    raise ValueError("unexpected Nevada replication time")
                osm.apply(reader, loc, osm.filter.KeyFilter(*KEYS), features)
            with osm.io.Reader(pbf, osm.osm.RELATION, thread_pool=pool) as reader:
                osm.apply(
                    reader,
                    osm.filter.KeyFilter(*KEYS),
                    osm.filter.TagFilter(("type", "multipolygon")),
                    Members(),
                    manager.first_pass_handler(),
                )
            with osm.io.Reader(
                pbf, osm.osm.WAY | osm.osm.RELATION, thread_pool=pool
            ) as reader:
                osm.apply(
                    reader,
                    loc,
                    manager.second_pass_handler(osm.filter.KeyFilter(*KEYS), features),
                )
        path.replace(folder / SOURCE)
    return counts


def records(folder):
    with gzip.open(folder / SOURCE, "rb") as f:
        if json.loads(next(f)) != [SHA, STAMP, LICENSE]:
            raise ValueError("mismatched survey stream")
        for line in f:
            yield json.loads(line)


if __name__ == "__main__":
    limit()
    if len(sys.argv) != 3:
        raise SystemExit(
            "python -B -m tools.terrain.brands.source PBF OUTPUT_DIRECTORY"
        )
    print(extract(Path(sys.argv[1]), Path(sys.argv[2])))
