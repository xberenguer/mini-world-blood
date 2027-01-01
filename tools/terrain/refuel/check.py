"""Verify the exported rows and geometry offline.

python -B -m tools.terrain.refuel.check REGISTER_DIRECTORY OUTPUT_DIRECTORY
"""
from collections import Counter, defaultdict
import csv
import gzip
import json
from pathlib import Path
import sys

from . import extract, source


def require(ok, why):
    if not ok:
        raise ValueError(why)


def table(folder, stem):
    with (folder/(stem+".csv")).open(encoding="utf-8") as f:
        yield from csv.DictReader(f)


def array_rows(folder, stem):
    # Each item in the exported JSON array is a complete line. Verify the
    # opening and closing delimiters without loading all road points.
    with gzip.open(folder/(stem+".json.gz"), "rt", encoding="utf-8") as f:
        require(f.read(1) == "[", "array header")
        for line in f:
            text = line.rstrip("\n")
            if text.endswith("]"):
                if text != "]":
                    yield json.loads(text[:-1])
                require(not f.read(), "array trailing bytes")
                return
            require(text.endswith(","), "array delimiter")
            yield json.loads(text[:-1])
        raise ValueError("missing array end")


def check(register, folder):
    import shapely as sh
    normal, raw = source.registry(register)
    manifest = json.loads((folder/"manifest.json").read_text())
    for name, digest in manifest["sha256"].items():
        require(source.digest(folder/name) == digest, name+" digest")
    objects, shapes = {}, {}
    for item in array_rows(folder, "objects"):
        uid, city = item["object_id"], item["city"]
        key = (city, uid)
        require(key not in objects and item["url"] == extract.url(uid), "duplicate or bad link")
        g = sh.from_wkt(item["wkt"])
        require(g.is_valid and not g.is_empty, "invalid "+uid)
        require(abs(g.centroid.x-item["utm_e"]) < .04 and abs(g.centroid.y-item["utm_n"]) < .04, "anchor "+uid)
        require(extract.inside(city, item["lon"], item["lat"], item["utm_e"], item["utm_n"]), "out of bounds")
        shapes[key], objects[key] = g, item
    registered, stations, components = set(), set(), set()
    for row in table(folder, "stations"):
        uid, city = row["station_id"], row["city"]
        key = city, uid
        require(row["object_id"] == uid and key in objects and key not in stations, "station key")
        if row["registered"] == "1":
            require(city == "vegas" and row["kind"] == "fuel" and uid in normal, "unknown registered ID")
            proof = normal[uid]
            for field in ("version", "camera_x", "camera_y"):
                require(proof[field] == row[field], "original register discrepancy "+uid+" "+field)
            for field in ("utm_e", "utm_n"):
                require(abs(float(proof[field])-float(row[field])) < .02, "shifted "+uid)
            registered.add(uid)
        if city == "la":
            require(not row["camera_x"] and not row["world_y"], "Vegas coordinate leaked into LA")
        if row["access_class"] == "explicit_yes":
            require(any(row[k].lower() in ("yes", "public") for k in ("access", "charging_access")), "public access")
        stations.add(key)
    require(registered == set(normal), "606 station mismatch")
    require(all(("vegas", uid) in objects for uid in raw), "missing secondary Nevada evidence")
    for row in table(folder, "components"):
        key = row["city"], row["object_id"]
        require(key in objects and key not in stations and key not in components, "equipment key")
        components.add(key)
        if row["station_id"]:
            parent = row["city"], row["station_id"]
            require(parent in stations, "equipment parent missing")
            if row["basis"] == "inside_area":
                require(shapes[parent].contains(shapes[key]), "equipment outside parent")
            else:
                require(any(k == key[1] for k, _ in objects[parent]["members"]), "missing membership")
    checks = Counter()
    for name in ("connectors", "fuels", "holds"):
        for r in table(folder, name):
            k = r["city"], r["object_id"]
            t = objects[k]["tags"]
            require(objects[k]["station_id"] == r["station_id"], "unverified inheritance")
            if name == "fuels":
                require(t[r["tag"]] == r["value"], "fuel tag changed")
            if name == "connectors":
                require(t.get(r["tag"], "") == r["value"], "socket count changed")
                if r["output_tag"]:
                    require(t[r["output_tag"]] == r["output_raw"], "socket output changed")
                if r["power_kw"]:
                    require("w" in r["output_raw"].lower() or
                            r["banks_kw"] and "kw" in t["description"].lower(), "missing unit evidence")
            checks[name] += 1
    links = defaultdict(list)
    for row in table(folder, "path_links"):
        oid, cid = row["object_id"], row["city"]
        require(objects[cid, oid]["station_id"] == row["station_id"], "invalid station link")
        links[cid, row["way_id"]].append((oid, row["basis"], float(row["distance_m"])))
    path_count = 0
    points_by_id = {}
    for way in array_rows(folder, "paths"):
        city, ref = way["city"], way["way_id"]
        ids, points = way["node_ids"], way["points_utm"]
        require(len(ids) == len(points) >= 2 and (city, ref) in links, "orphan or broken way "+ref)
        require({int(x) for x in way["node_tags"]} <= set(ids), "off-way control")
        for nid, pt in zip(ids, points):
            previous = points_by_id.setdefault((city, nid), tuple(pt))
            require(previous == tuple(pt), "node changed position "+str(nid))
            station = objects.get((city, "n"+str(nid)))
            if station:
                require(abs(station["utm_e"]-pt[0]) < .001 and abs(station["utm_n"]-pt[1]) < .001,
                        "station and service way disagree")
        line = sh.LineString(points)
        for oid, basis, distance in links.pop((city, ref)):
            require(abs(line.distance(shapes[city, oid])-distance) < .001 and distance <= extract.RADIUS,
                    "wrong path distance "+ref)
            if basis == "station_node":
                require(oid[0] == "n" and int(oid[1:]) in ids, "invalid shared node")
            if basis == "member_way":
                require(any(k == ref for k, _ in objects[city, oid]["members"]), "invalid member way")
            checks["links"] += 1
        path_count += 1
    require(not links, "link without a path")
    return dict(registered=len(registered), objects=len(objects), stations=len(stations),
                components=len(components), paths=path_count, way_nodes=len(points_by_id), **checks)


if __name__ == "__main__":
    source.limit()
    print(check(Path(sys.argv[1]), Path(sys.argv[2])))
