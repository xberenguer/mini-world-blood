"""Compile private RFA1 station approaches and a complete, separate review ledger.

Run as python -B -m tools.terrain.refuel.routing REFUEL CANOPIES OUTPUT
after routing_source and routing_targets for both cities. Local inputs only.
© OpenStreetMap contributors, ODbL 1.0.
"""
from collections import Counter, defaultdict
import csv
import gzip
import json
import math
from pathlib import Path
import sys
import tempfile

from . import evidence, routing_format as fmt, routing_graph as road, routing_source as inputs
from .check import array_rows, require, table
from .source import PINS, digest, memory_check

PRIORITY = dict(equipment_lane=0, station_node=1, canopy=2, charging_area=2,
                charging_aisle=2, frontage=3, forecourt=4)
ACCESS = {"explicit_yes", "customers", "permissive"}
COLUMNS = ("city station_id kind registered name access_class status contacts outcome "
           "reasons approaches review first_route terminals equipment_count").split()


def products(root):
    result = {c: {} for c in PINS}
    for r in array_rows(root, "objects"):
        fields = ("station_id", "kind", "version", "tags", "url", "registered", "status",
                  "holds", "timestamp", "utm_e", "utm_n")
        obj = {k: r[k] for k in fields}
        obj["access_class"] = evidence.access(r["tags"])
        result[r["city"]][r["object_id"]] = obj
    for key in ("fuels", "connectors"):
        for row in table(root, key):
            obj = result[row["city"]][row["object_id"]]
            require(obj["station_id"] == row["station_id"], "product parent changed")
            obj.setdefault(key, []).append(row)
    return result


def issues(obj):
    reasons = set(obj["holds"])
    t = obj["tags"].copy()
    if obj["status"] == "hold":
        reasons.add("source_hold")
    # For an elevated canopy the layer describes the roof. The service
    # centerline beneath must independently be at ground level.
    if obj["kind"] == "fuel" and (t.get("building") in ("roof", "canopy")
                                  or t.get("building:part") == "roof") and t.get("layer") == "1":
        t.pop("layer")
    if t.get("opening_hours") == "unknown":
        t.pop("opening_hours")
    if road.blocked(t) or any(not road.access(t, side, True) for side in ("forward", "backward")):
        reasons.add("site_restriction")
    if obj["access_class"] not in ACCESS:
        reasons.add("access_"+obj["access_class"])
    return reasons


def controls(t):
    marks = {t.get("highway", "")}
    if t.get("crossing") == "traffic_signals":
        marks.add("traffic_signals")
    return fmt.mask(fmt.CONTROL, marks)


def vertices(g, chain, index, stop):
    """Preserve every node. One optional split on the actual target segment."""
    ids = [a.a for a in chain]+[chain[-1].b]
    rows = [[round(g.xy[k][0]*100), round(g.xy[k][1]*100), k,
             controls(g.controls.get(k, {}))] for k in ids]
    p, q = (g.xy[x] for x in ids[index:index+2])
    dx, dy = q[0]-p[0], q[1]-p[1]
    ratio = ((stop[0]-p[0])*dx+(stop[1]-p[1])*dy)/(dx*dx+dy*dy)
    foot = [p[0]+dx*min(1., max(0., ratio)), p[1]+dy*min(1., max(0., ratio))]
    require(math.dist(stop, foot) < .001, "target outside original segment")
    pos = [round(v*100) for v in foot]
    for j in (index, index+1):
        if math.dist(pos, rows[j][:2]) <= 1.5:
            return rows, j
    rows.insert(index+1, [*pos, 0, 0])
    return rows, index+1


def route(g, key, objects, target, result, conflict):
    city, uid = key
    site = objects[uid]
    distance, chain, at = result
    tag = site["tags"]
    why = issues(site)
    if target["terminal"] == "forecourt":
        why.add("site_only_no_pump_lane")
    if target["terminal"] == "charging_area" and (
            target["inside_m"] < 9 or chain[at].t.get("service") == "alley"):
        why.add("weak_charging_crossing")
    if conflict:
        why.add("competing_terminal")
    if target["equipment"]:
        unit = objects[target["equipment"]]
        require(unit["station_id"] == uid, "equipment host mismatch")
        why.update("unit_"+k for k in issues(unit) if k != "access_unspecified")
    if any(e.t.get("service") in ("drive-through", "drive_through") and
           "oneway" not in e.t for e in chain):
        why.add("unsigned_drive_through")
    service = {a.access for a in chain[1:-1]}
    flags = {site["access_class"]} & ACCESS
    if any("permissive" in e.t.values() for e in chain):
        flags.add("permissive")
    if "customers" in service:
        flags.update(("customers", "customers_on_path"))
    if "destination" in service:
        flags.add("destination")
    if "class" in service:
        flags.add("class_service")
    if "class" in (chain[0].access, chain[-1].access):
        flags.add("class_street")
    if chain[0].d == -1:
        flags.add("entry_reverse")
    if chain[-1].d == -1:
        flags.add("exit_reverse")
    if site["registered"]:
        flags.add("registered")
    if tag.get("opening_hours") != "24/7":
        flags.add("hours_unverified")
    if tag.get("fee") == "yes" or tag.get("parking:fee") == "yes":
        flags.add("fee")
    if any(k.startswith("authentication:") and v == "yes" for k, v in tag.items()):
        flags.add("authentication")
    points, stop = vertices(g, chain, at, target["stop"])
    return dict(city=city, station_id=uid, target=target, length_m=round(distance, 3),
                eligibility="review" if why else "approach", reasons=sorted(why), flags=sorted(flags),
                stop_index=stop, target_arc=at, vertices=points,
                arcs=[[a.way, a.version, a.index, a.d, a.a, a.b] for a in chain],
                ways={str(e.way): e.t for e in chain},
                controls={str(n): g.controls[n] for _, _, n, _ in points if n in g.controls})


def select(g, city, uid, objects, items, competitors):
    served = {x["way"] for x in items if x["terminal"] != "forecourt"}
    failed = set()
    choices = []
    for t in items:
        result, why = g.through(t, served)
        if result is None:
            failed.update(why)
            continue
        conflict = any(other != uid and math.dist(t["stop"], point) <= 2
                       for other, point in competitors[t["way"]])
        choices.append(route(g, (city, uid), objects, t, result, conflict))
    if not choices:
        return [], failed or {"no_mapped_terminal"}
    # One lane per individual pump/charger. Else one per surveyed
    # service way on each covered zone. Keep lot-only leads out of RFA1.
    tier = min(PRIORITY[r["target"]["terminal"]] for r in choices)
    aisle = any(r["target"]["terminal"] == "charging_area" and not r["reasons"] and
                r["ways"][str(r["target"]["way"])].get("service") == "parking_aisle" for r in choices)
    picked = {}
    for r in choices:
        t = r["target"]
        if PRIORITY[t["terminal"]] != tier:
            continue
        if (aisle and t["terminal"] == "charging_area" and not r["reasons"]
                and r["ways"][str(t["way"])].get("service") != "parking_aisle"):
            r["reasons"] = ["prefer_mapped_aisle"]
            r["eligibility"] = "review"
        key = t["equipment"] or (t["reference"], t["way"])
        score = (bool(r["reasons"]), t["lateral_m"] or 0, -t["inside_m"],
                 r["length_m"], r["arcs"])
        if key not in picked or score < picked[key][0]:
            picked[key] = (score, r)
    return [picked[key][1] for key in sorted(picked)], set()


def save_gz(path, data):
    with gzip.GzipFile(filename=str(path), mode="wb", mtime=0) as out:
        out.write(json.dumps(data, separators=(",", ":"), ensure_ascii=False, sort_keys=True).encode())


def read_gz(path):
    with gzip.open(path, "rb") as f:
        return json.load(f)


def compile_city(directory, city, objects, entries, active, review):
    targets = read_gz(directory/(city+"-targets.json.gz"))
    competing = defaultdict(list)
    for uid, items in targets.items():
        require(objects[uid]["station_id"] == uid, "unknown target host")
        for t in items:
            if t["terminal"] != "forecourt":
                competing[t["way"]].append((uid, t["stop"]))
    g = road.Graph().load(directory, city, targets)
    stats = Counter()
    for uid in sorted(objects):
        obj = objects[uid]
        if obj["station_id"] != uid:
            continue
        items = targets.get(uid, [])
        rows, missing = select(g, city, uid, objects, items, competing)
        if not rows:
            missing.update(issues(obj))
        first = len(active)
        for r in rows:
            group = active if r["eligibility"] == "approach" else review
            r["index"] = len(group)
            group.append(r)
        n = len(active)-first
        outcome = "approach" if n else "review" if rows else "unresolved"
        stats[outcome] += 1
        stats["approach_paths"] += n
        stats["review_paths"] += len(rows)-n
        reasons = missing.union(*(r["reasons"] for r in rows))
        entries.append(dict(city=city, station_id=uid, kind=obj["kind"], registered=int(obj["registered"]),
                            name=obj["tags"].get("name", ""), access_class=obj["access_class"],
                            status=obj["status"], contacts=len(items), outcome=outcome,
                            reasons="|".join(sorted(reasons)), approaches=n, review=len(rows)-n,
                            first_route=first if n else "",
                            terminals="|".join(sorted({r["target"]["terminal"] for r in rows})),
                            equipment_count=sum(bool(r["target"]["equipment"]) for r in rows)))
    stats["closed_nodes"] = len(g.closed)
    stats.update(g.audit)
    print(city, dict(stats), memory_check(), "peak KiB", flush=True)
    return dict(stats)


def run(root, canopy, directory):
    inputs.validate(root, canopy)
    data = products(root)
    active, review, entries = [], [], []
    counts = {city: compile_city(directory, city, data[city], entries, active, review) for city in PINS}
    require(sum(r["registered"] for r in entries) == 606, "lost registered stations")
    binary = fmt.encode(active, data)
    require(len(fmt.decode(binary)) == len(active), "record count")
    with tempfile.TemporaryDirectory(dir=directory) as temp:
        work = Path(temp)
        save_gz(work/"products.json.gz", data)
        save_gz(work/"routes.json.gz", active)
        save_gz(work/"review.json.gz", review)
        (work/"routing.bin").write_bytes(binary)
        with (work/"stations.csv").open("w", newline="", encoding="utf-8") as f:
            writer = csv.DictWriter(f, COLUMNS, lineterminator="\n")
            writer.writeheader()
            writer.writerows(entries)
        outputs = {p.name: digest(p) for p in sorted(work.iterdir())}
        sources = {city+suffix: digest(directory/(city+suffix)) for city in PINS
                   for suffix in ("-network.jsonl.gz", "-targets.json.gz")}
        meta = dict(format="RFA1", pins=PINS, survey=inputs.MANIFEST, canopies=inputs.CANOPIES,
                    counts=counts, sha256=outputs, inputs=sources,
                    license="© OpenStreetMap contributors, ODbL 1.0, https://www.openstreetmap.org/copyright",
                    flags=fmt.FLAGS, control=fmt.CONTROL, fuels=fmt.FUEL, sockets=fmt.SOCKET)
        (work/"manifest.json").write_text(json.dumps(meta, sort_keys=True, indent=2)+"\n")
        for name in (*outputs, "manifest.json"):
            (work/name).replace(directory/name)
    print(len(entries), "sites", len(binary), "runtime bytes")


if __name__ == "__main__":
    inputs.limits()
    run(*map(Path, sys.argv[1:]))
