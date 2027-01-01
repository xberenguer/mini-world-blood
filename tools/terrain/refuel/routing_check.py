"""Replay both ledgers and every RFA1 record against the offline sources."""
from collections import Counter
import json
import math
from pathlib import Path
import subprocess
import sys

from . import routing as build, routing_format as fmt, routing_graph as road
from . import routing_source as inputs, routing_targets
from .check import require, table
from .source import PINS, digest, memory_check


def replay(g, r, objects, targets):
    """Walk the exported original segment list without running a path search."""
    uid = r["station_id"]
    target = r["target"]
    require(target in targets[uid], "unregistered terminal")
    keys = set()
    edges = []
    refs = r["arcs"]
    require(3 <= len(refs) <= 128, "path length")
    nodes = [refs[0][4]]
    for j, (way, version, seg, direction, a, b) in enumerate(refs):
        key = (way, seg, direction)
        require(nodes[-1] == a and key not in keys and a != b, "disconnected or repeated arc")
        options = [e for e in g.after.get(a, ()) if e.key() == key and e.b == b]
        require(len(options) == 1, "missing or illegal source arc")
        e = options[0]
        require(e.version == version and e.t == r["ways"][str(way)], "mismatched way")
        require(e.service == (0 < j < len(refs)-1), "invalid road handoff")
        require(direction in road.directions(e.t, e.service) and not g.closed.intersection((a, b)),
                "access or barrier")
        if edges:
            require(g.move(edges[-1], e), "turn restriction")
        keys.add(key)
        nodes.append(b)
        edges.append(e)
    k = r["target_arc"]
    require(0 < k < len(edges)-1 and edges[k].way == target["way"]
            and edges[k].index == target["segment"], "wrong target arc")
    require(nodes[1] in g.mouths and nodes[-2] in g.mouths and
            g.mouths.isdisjoint(nodes[2:-2]), "extra street transition")
    require(nodes[:2] != nodes[-1:-3:-1], "reversed street stub")
    require(abs(sum(e.length for e in edges[1:-1])-r["length_m"]) < .001, "length")
    stop = r["stop_index"]
    points = r["vertices"]
    require(1 < stop < len(points)-2, "stop not between mouths")
    require([v[2] for v in points if v[2]] == nodes, "lost surveyed node")
    require([v[2] for j, v in enumerate(points) if j != stop].count(0) == 0, "false intermediate")
    require(stop in (k, k+1), "misplaced split")
    require(math.dist(points[stop][:2], [x*100 for x in target["stop"]]) <= 2.3, "off-lane stop")
    require({str(n): g.controls[n] for n in nodes if n in g.controls} == r["controls"], "node tags")
    for x, y, n, flags in points:
        if n:
            require(math.dist((x*.01, y*.01), g.xy[n]) < .0071, "node shift")
        require(flags == build.controls(g.controls.get(n, {})), "node control changed")
    for tip, leg in [(nodes[k], edges[1:k]), (nodes[k+1], edges[k+1:-1])]:
        length = math.dist(g.xy[tip], target["stop"])+sum(a.length for a in leg)
        require(2 <= length <= road.MAX_LEG, "leg out of bounds")
    eq = target["equipment"]
    if eq:
        unit = objects[eq]
        require(unit["station_id"] == uid and unit["kind"] in ("fuel_pump", "charge_point")
                and not unit["holds"] and target["terminal"] == "equipment_lane", "unproven equipment")
        offset = math.dist((unit["utm_e"], unit["utm_n"]), target["stop"])
        require(offset <= 5.501 and abs(offset-target["lateral_m"]) < .002, "offset")
    eligible = r["eligibility"] == "approach"
    require(eligible == (not r["reasons"]), "hold status")
    if eligible:
        site = objects[uid]
        require(not build.issues(site) and site["access_class"] in build.ACCESS, "unverified site")
        require(target["terminal"] in fmt.STOP and not site["holds"], "unverified endpoint")
        require(site["access_class"] in r["flags"], "missing permission condition")
        require("class_service" in r["flags"] or all(e.access != "class" for e in edges[1:-1]),
                "lost class-default flag")
        if target["terminal"] in ("frontage", "charging_aisle"):
            require(edges[k].t.get("service") == "parking_aisle", "frontage without aisle")
        if target["terminal"] == "charging_area":
            require(target["inside_m"] >= 9 and edges[k].t.get("service") != "alley", "weak approach")
        if target["terminal"] == "canopy":
            require(site["kind"] == "fuel", "fuel canopy type")
    return len(edges)


def geometry(root, canopy, directory):
    for city in PINS:
        targets = build.read_gz(directory/(city+"-targets.json.gz"))
        require(targets == routing_targets.targets(city, root, canopy, directory), "target drift")
    print("Source contacts verified", memory_check(), "peak KiB", flush=True)


def verify(root, canopy, directory):
    inputs.validate(root, canopy)
    meta = json.loads((directory/"manifest.json").read_text())
    require(meta["survey"] == inputs.MANIFEST and meta["canopies"] == inputs.CANOPIES
            and meta["pins"] == {k: list(v) for k, v in PINS.items()}, "stale survey")
    for name, sha in {**meta["sha256"], **meta["inputs"]}.items():
        require(Path(name).name == name and digest(directory/name) == sha, "digest "+name)
    # Finish GEOS/NumPy and release their virtual mappings before loading
    # the directed graph. Both phases inherit the same one-core ceiling.
    subprocess.run([sys.executable, "-B", "-m", __spec__.name, "--geometry",
                    root, canopy, directory], check=True)
    data = build.read_gz(directory/"products.json.gz")
    require(data == build.products(root), "products changed")
    active = build.read_gz(directory/"routes.json.gz")
    review = build.read_gz(directory/"review.json.gz")
    binary = fmt.decode((directory/"routing.bin").read_bytes())
    require(len(binary) == len(active), "lost runtime route")
    cursor = 0
    for r, (record, points) in zip(active, binary):
        require(record == fmt.record(r, data, cursor), "record mismatch")
        require(points == [tuple(v) for v in r["vertices"]], "binary geometry mismatch")
        cursor += len(points)
    entries = list(table(directory, "stations"))
    seen = set()
    counts = Counter()
    for r in entries:
        key = r["city"], r["station_id"]
        require(key not in seen, "duplicate site")
        seen.add(key)
        obj = data[key[0]][key[1]]
        require(obj["access_class"] == r["access_class"] and obj["kind"] == r["kind"]
                and int(obj["registered"]) == int(r["registered"]), "source row changed")
        n = int(r["approaches"])
        if n:
            start = int(r["first_route"])
            require(all((a["city"], a["station_id"]) == key for a in active[start:start+n]),
                    "noncontiguous site")
        expected = "approach" if n else "review" if int(r["review"]) else "unresolved"
        require(r["outcome"] == expected and (n or r["reasons"]), "silent omission")
        counts[(*key, "approach")] = n
        counts[(*key, "review")] = int(r["review"])
    require(seen == {(s["city"], s["station_id"]) for s in table(root, "stations")}, "missing site")
    require(sum(int(s["registered"]) for s in entries) == 606, "missing fuel ID")
    for city in PINS:
        targets = build.read_gz(directory/(city+"-targets.json.gz"))
        g = road.Graph().load(directory, city, targets)
        arcs = 0
        for group, ledger in (("approach", active), ("review", review)):
            for i, r in enumerate(ledger):
                if r["city"] != city:
                    continue
                require(r["index"] == i and r["eligibility"] == group, "wrong route ledger")
                counts[(city, r["station_id"], group)] -= 1
                arcs += replay(g, r, data[city], targets)
        print(city, arcs, "directed segments verified", memory_check(), "peak KiB", flush=True)
        del g
    require(not any(counts.values()), "route count disagreement")
    print("OK", len(entries), "sites", len(active), "runtime routes", len(review), "held paths",
          cursor, "runtime vertices")


if __name__ == "__main__":
    inputs.limits()
    if sys.argv[1:2] == ["--geometry"]:
        geometry(*map(Path, sys.argv[2:]))
    else:
        verify(*map(Path, sys.argv[1:]))
