"""Rebuild local fuel, charging and service evidence with no network access.

python -B -m tools.terrain.refuel.survey NEVADA SOCAL REGISTER_DIRECTORY OUTPUT_DIRECTORY
Use --reuse to read the two already extracted local intermediates.
Data © OpenStreetMap contributors, ODbL 1.0.
"""
import argparse
from collections import Counter
from contextlib import ExitStack
import csv
import gzip
import json
from pathlib import Path
import tempfile

from . import source, extract, evidence


class Csv:
    def __init__(self, stack, folder, name):
        self.handle = stack.enter_context((folder/(name+".csv")).open("w", encoding="utf-8", newline=""))
        self.writer = None

    def add(self, row):
        if self.writer is None:
            self.writer = csv.DictWriter(self.handle, fieldnames=list(row), lineterminator="\n")
            self.writer.writeheader()
        self.writer.writerow({k: "|".join(v) if isinstance(v, list) else v for k, v in row.items()})


class Json:
    def __init__(self, stack, folder, name):
        self.file = stack.enter_context(gzip.GzipFile(filename=str(folder/(name+".json.gz")), mode="wb", mtime=0))
        self.file.write(b"[")
        self.first = True

    def add(self, row):
        if not self.first:
            self.file.write(b",\n")
        self.first = False
        self.file.write(json.dumps(row, ensure_ascii=False, separators=(",", ":"), allow_nan=False).encode())

    def finish(self):
        self.file.write(b"]\n")


def rows(folder, city):
    with gzip.open(folder/(city+".jsonl.gz"), "rt", encoding="utf-8") as src:
        if json.loads(next(src)) != [city, *source.PINS[city]]:
            raise ValueError("mismatched city input")
        for line in src:
            yield json.loads(line)


def mount(folder, city, register):
    from . import join
    normal, raw = source.registry(register) if city == "vegas" else ({}, {})
    records = {}
    for row in rows(folder, city):
        if "way_id" in row:
            break
        uid = row["object_id"]
        if uid in records or row["city"] != city:
            raise ValueError("duplicate or misplaced object "+uid)
        records[uid] = row
    sites = join.register(records, normal, raw)
    join.link(records, sites)
    for r in records.values():
        r["evidence_gaps"] = evidence.gaps(r["tags"], r["kind"])
    return records, sites


def root(row):
    return {k: row[k] for k in ("city", "station_id", "object_id", "kind", "version", "status",
                                "basis", "registered", "timestamp", "url")}


def footprint(row):
    t = row["tags"]
    if row["geometry"] == "point":
        return "point"
    if row["geometry"] in ("open_way_review", "member_collection"):
        return row["geometry"]
    if any(t.get(k) in ("roof", "canopy") for k in ("building", "building:part", "man_made")):
        return "canopy"
    if t.get("building") not in (None, "no") or t.get("building:part") not in (None, "no"):
        return "building"
    return "mapped_area"


def card(row):
    t = row["tags"]
    if row["city"] == "vegas":
        x, y = extract.world(row["lon"], row["lat"])
        cx, cy = extract.camera(x, y)
        x, y = round(x, 7), round(y, 7)
    else:
        x = y = cx = cy = ""
    return dict(**root(row), geometry=row["geometry"], footprint=footprint(row),
                holds=row["holds"], related=row["related"],
                evidence_gaps=row["evidence_gaps"],
                name=t.get("name", ""), brand=t.get("brand", ""), operator=t.get("operator", ""),
                network=t.get("network", ""), network_qid=t.get("network:wikidata", ""),
                ref=t.get("ref", ""), access_class=evidence.access(t), access=t.get("access", ""),
                charging_access=t.get("charging_station:access", ""),
                access_conditional=t.get("access:conditional", ""), vehicle=t.get("vehicle", ""),
                motor_vehicle=t.get("motor_vehicle", ""), motorcar=t.get("motorcar", ""),
                hgv=t.get("hgv", ""), bicycle=t.get("bicycle", ""), membership=t.get("membership", ""),
                fee=t.get("fee", ""), charge=t.get("charge", ""), hours=t.get("opening_hours", ""),
                start_date=t.get("start_date", ""), check_date=t.get("check_date", ""),
                level=t.get("level", ""), layer=t.get("layer", ""), covered=t.get("covered", ""),
                **evidence.ratings(t), fuel_yes=[f["tag"] for f in evidence.fuels(t)
                    if f["availability"] == "yes" and f["group"] != "other_tag"],
                lon=row["lon"], lat=row["lat"], utm_e=row["utm_e"], utm_n=row["utm_n"],
                world_x=x, world_y=y, camera_x=cx, camera_y=cy)


def emit_city(folder, city, register, tables, objects, paths):
    from . import join
    records, sites = mount(folder, city, register)
    counts = Counter()
    for uid, r in records.items():
        objects.add(r)
        counts["objects"] += 1
        registered = uid in sites
        if registered:
            tables["stations"].add(card(r))
            counts[r["kind"]] += 1
        elif r["status"] == "component":
            tables["components"].add(card(r))
            counts["components"] += 1
        if r["holds"] or r["evidence_gaps"]:
            tables["holds"].add(dict(**root(r), holds=r["holds"], related=r["related"],
                                     evidence_gaps=r["evidence_gaps"]))
            counts["holds"] += 1
        for s in evidence.connectors(r["tags"]):
            tables["connectors"].add(dict(**root(r), **s))
            counts["socket_rows"] += 1
        for product in evidence.fuels(r["tags"]):
            tables["fuels"].add(dict(**root(r), **product))
            counts["fuel_rows"] += 1
    for way in rows(folder, city):
        if "way_id" not in way:
            continue
        for uid, basis, d in way.pop("links"):
            r = records[uid]
            t = way["tags"]
            tables["path_links"].add(dict(city=city, station_id=r["station_id"], way_id=way["way_id"],
                object_id=uid, kind=r["kind"], status=r["status"], registered=r["registered"],
                basis=basis, distance_m=d, footprint=footprint(r), evidence=join.road_basis(way, r, basis),
                highway=t.get("highway", ""), service=t.get("service", ""), access=t.get("access", ""),
                motor_vehicle=t.get("motor_vehicle", ""), oneway=t.get("oneway", ""),
                maxspeed=t.get("maxspeed", ""), level=t.get("level", ""), layer=t.get("layer", ""),
                version=way["version"], url=way["url"]))
            counts["links"] += 1
        paths.add(way)
        counts["paths"] += 1
    return counts


def export(folder, register, cities):
    with tempfile.TemporaryDirectory(dir=folder) as tmp:
        dest = Path(tmp)
        result = {}
        with ExitStack() as stack:
            tables = {k: Csv(stack, dest, k) for k in (
                "stations", "components", "connectors", "fuels", "holds", "path_links")}
            objects = Json(stack, dest, "objects")
            paths = Json(stack, dest, "paths")
            for city in cities:
                result[city] = emit_city(folder, city, register, tables, objects, paths)
            objects.finish()
            paths.finish()
        hashes = {p.name: source.digest(p) for p in sorted(dest.iterdir())}
        manifest = dict(license="© OpenStreetMap contributors, ODbL 1.0, https://www.openstreetmap.org/copyright",
                        epsg=32611, pins={city: source.PINS[city] for city in cities},
                        registry=source.REGISTER, review_distance_m=extract.RADIUS,
                        totals=result, sha256=hashes)
        for p in sorted(dest.iterdir()):
            p.replace(folder/p.name)
        (dest/"manifest.json").write_text(json.dumps(manifest, sort_keys=True, indent=2)+"\n", encoding="utf-8")
        (dest/"manifest.json").replace(folder/"manifest.json")
    return result


def main():
    source.limit()
    p = argparse.ArgumentParser(description=__doc__)
    for key in ("nevada", "socal", "registry", "out"):
        p.add_argument(key, type=Path)
    p.add_argument("--reuse", action="store_true")
    p.add_argument("--keep", action="store_true")
    args = p.parse_args()
    for city, file in (("vegas", args.nevada), ("la", args.socal)):
        if args.reuse:
            source.verify(city, file)
        else:
            extract.run(city, file, args.registry, args.out)
    print(export(args.out, args.registry, ("vegas", "la")))
    if not (args.keep or args.reuse):
        for city in source.PINS:
            (args.out/(city+".jsonl.gz")).unlink()


if __name__ == "__main__":
    main()
