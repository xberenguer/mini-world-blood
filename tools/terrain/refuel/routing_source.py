"""Select real service continuations, street mouths and turn relations.
Private offline inputs, © OpenStreetMap contributors, ODbL 1.0.
"""
import argparse
from array import array
import gzip
import json
from pathlib import Path
import sys
import tempfile

from . import source
from .check import array_rows

MANIFEST = "f8459b4c3c2737ad6b9d9c79ef09815f5bd13c5e1a904ac0a1fb1f79af8ce5a8"
CANOPIES = "e1748cd86f32bbc5271d2e05820c62b6ed4d408ba99e5e36aafc98fcbb0509b7"
STREETS = ("primary", "secondary", "tertiary", "unclassified", "residential",
           "living_street", "trunk", "primary_link", "secondary_link", "tertiary_link")
DEPTH = 6
FIELDS = set(("highway service name ref access motor_vehicle motorcar vehicle oneway junction "
              "barrier locked gate private membership opening_hours turn restriction lanes "
              "construction proposed abandoned disused demolished removed temporary closed "
              "military ford seasonal winter_road smoothness surface impassable location "
              "indoor layer level bridge tunnel covered maxspeed width hgv traffic_signals "
              "crossing stop give_way direction traffic_sign railway area toll fee "
              "maxheight maxwidth maxweight maxlength destination hazard lane_markings "
              "divider median change overtaking parking both_ways motorroad").split())


def limits():
    source.limit()
    if sys.platform == "linux":
        import resource
        old, hard = resource.getrlimit(resource.RLIMIT_AS)
        resource.setrlimit(resource.RLIMIT_AS, (min(480_000_000, old), hard))


def validate(root, canopies):
    m = root/"manifest.json"
    if source.digest(m) != MANIFEST or source.digest(canopies) != CANOPIES:
        raise ValueError("Unrecognized station register or roof evidence")
    for file, sha in json.loads(m.read_text())["sha256"].items():
        if source.digest(root/file) != sha:
            raise ValueError("Unrecognized "+file)


def tags(o):
    return {k: v for k, v in o.tags if k.split(":")[0] in FIELDS}


def seeds(root, city):
    """Nearby is a search seed only. Never connect objects by distance."""
    return {int(w["way_id"][1:]) for w in array_rows(root, "paths") if w["city"] == city}


def expand(pbf, pool, wanted):
    """Retain full service ways and successive shared-node neighbors.
    Compact arrays avoid a statewide object graph or disk location cache.
    """
    ids, refs, offsets = array("Q"), array("Q"), array("I", [0])
    touched, selected = set(), set()
    for w in source.services(pbf, pool):
        if len(w.nodes) < 2 or w.tags.get("area") == "yes" or not w.tags.get("highway"):
            continue
        ns = [n.ref for n in w.nodes]
        if w.id in wanted:
            touched.update(ns)
            selected.add(w.id)
        elif w.tags.get("highway") == "service":
            ids.append(w.id)
            refs.extend(ns)
            offsets.append(len(refs))
    if wanted != selected:
        raise ValueError("PBF did not reproduce service way IDs")
    frontier = touched.copy()
    for _ in range(DEPTH):
        extra = set()
        for i, wid in enumerate(ids):
            if not wid:
                continue
            ns = refs[offsets[i]:offsets[i+1]]
            if not frontier.isdisjoint(ns):
                ids[i] = 0
                selected.add(wid)
                extra.update(ns)
        frontier = extra - touched
        if not frontier:
            break
        touched.update(frontier)
    return selected, touched


def write(out, row):
    out.write(json.dumps(row, separators=(",", ":"), ensure_ascii=False).encode()+b"\n")


def collect(city, pbf, root, outdir):
    import osmium as osm
    pool = source.verify(city, pbf)
    selected, touched = expand(pbf, pool, seeds(root, city))
    print(city, len(selected), "connected service ways", len(touched), "nodes", flush=True)
    roads = set()
    extras = set()
    wanted = [("highway", k) for k in (*STREETS, "service")]
    if city == "la":
        wanted.extend([("building", "roof"), ("building", "canopy"), ("building:part", "roof")])
    outdir.mkdir(parents=True, exist_ok=True)
    with tempfile.TemporaryDirectory(dir=outdir) as tmp:
        path = Path(tmp)/(city+"-network.jsonl.gz")
        with gzip.GzipFile(filename=str(path), mode="wb", mtime=0, compresslevel=2) as out:
            write(out, [city, *source.PINS[city], MANIFEST, DEPTH])
            for w in osm.FileProcessor(pbf, osm.osm.WAY, thread_pool=pool).with_filter(osm.filter.TagFilter(*wanted)):
                if len(w.nodes) < 2:
                    continue
                if w.id in selected:
                    write(out, ["s", w.id, w.version, tags(w), [n.ref for n in w.nodes]])
                elif w.tags.get("highway") in STREETS:
                    ns = [n.ref for n in w.nodes]
                    if touched.isdisjoint(ns):
                        continue
                    # Only the public road segments incident on shared nodes.
                    edges = [(i, a, b) for i, (a, b) in enumerate(zip(ns, ns[1:]))
                             if a in touched or b in touched]
                    for _, a, b in edges:
                        extras.update((a, b))
                    roads.add(w.id)
                    write(out, ["r", w.id, w.version, tags(w), edges, len(ns)])
                elif city == "la" and w.tags.get("highway") is None and w.is_closed():
                    ns = [n.ref for n in w.nodes]
                    if len(ns) > 3:
                        extras.update(ns)
                        write(out, ["c", w.id, w.version, {}, ns])
            ways = selected | roads
            for r in osm.FileProcessor(pbf, osm.osm.RELATION, thread_pool=pool):
                if not r.tags.get("type", "").startswith("restriction"):
                    continue
                members = [(m.type, m.ref, m.role) for m in r.members if m.role in ("from", "to", "via")]
                if any(kind == "w" and key in ways for kind, key, _ in members):
                    write(out, ["t", r.id, r.version, dict(r.tags), members])
            touched.update(extras)
            print(city, len(roads), "street ways", len(touched), "needed locations", flush=True)
            for n in osm.FileProcessor(pbf, osm.osm.NODE, thread_pool=pool):
                if n.id in touched:
                    touched.discard(n.id)
                    write(out, ["n", n.id, n.location.x, n.location.y, tags(n) if len(n.tags) else {}])
                    if not touched:
                        break
            if touched:
                raise ValueError("Missing way nodes "+str(len(touched)))
        path.replace(outdir/path.name)
    print(city, (outdir/path.name).stat().st_size, "bytes", source.memory_check(), "peak KiB", flush=True)


if __name__ == "__main__":
    limits()
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("city", choices=source.PINS)
    for arg in ("pbf", "refuel", "canopies", "out"):
        parser.add_argument(arg, type=Path)
    args = parser.parse_args()
    validate(args.refuel, args.canopies)
    collect(args.city, args.pbf, args.refuel, args.out)
