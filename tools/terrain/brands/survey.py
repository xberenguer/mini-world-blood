"""Make a private survey. No network access and no renderer changes.

python -B -m tools.terrain.brands.survey PBF OUTPUT_DIRECTORY
python -B -m unittest tools.terrain.brands.test_survey

Inputs and all exports are derived from © OpenStreetMap contributors,
ODbL 1.0. Preserve attribution and the edition manifest.
"""

import argparse
import csv
import json
import tempfile
from collections import Counter, defaultdict
from pathlib import Path

from . import source


def tabular(row):
    return {
        k: ("|".join(map(str, v)) if isinstance(v, (tuple, list)) else v)
        for k, v in row.items()
        if k not in ("tags", "polygons_utm")
    }


class Table:
    def __init__(self, folder, name):
        self.path = folder / (name + ".csv")
        self.handle = self.path.open("w", newline="", encoding="utf-8")
        self.writer = None

    def add(self, row):
        record = tabular(row)
        if self.writer is None:
            self.writer = csv.DictWriter(
                self.handle, fieldnames=list(record), lineterminator="\n"
            )
            self.writer.writeheader()
        self.writer.writerow(record)

    def close(self):
        self.handle.close()


def place(f, tags):
    from .join import TO_GEO, TYPES, sh

    c = f.g.centroid
    lon, lat = TO_GEO(c.x, c.y)
    x, y = source.world(lon, lat)
    px, py = source.camera(x, y)
    kind = TYPES[f.uid[0]]
    return {
        "osm_type": kind,
        "osm_id": int(f.uid[1:]),
        "version": f.version,
        "name": tags.get("name", ""),
        "brand": tags.get("brand", ""),
        "brand_qid": tags.get("brand:wikidata", ""),
        "operator": tags.get("operator", ""),
        "building": tags.get("building", ""),
        "shop": tags.get("shop", ""),
        "amenity": tags.get("amenity", ""),
        "industrial": tags.get("industrial", ""),
        "landuse": tags.get("landuse", ""),
        "address": " ".join(
            tags[k]
            for k in ("addr:housenumber", "addr:street", "addr:city", "addr:postcode")
            if k in tags
        ),
        "unit": tags.get("addr:unit", tags.get("unit", "")),
        "level": tags.get("level", ""),
        "height": tags.get("height", ""),
        "levels": tags.get("building:levels", ""),
        "access": tags.get("access", ""),
        "source_stamp": source.STAMP,
        "url": f"https://www.openstreetmap.org/{kind}/{f.uid[1:]}",
        "members": [ref + ":" + role for ref, role in f.parts],
        "anchor": "osm_point" if kind == "node" else "metric_centroid",
        "lon": round(lon, 10),
        "lat": round(lat, 10),
        "utm_e": round(c.x, 4),
        "utm_n": round(c.y, 4),
        "area_m2": round(f.g.area, 3),
        "sheet": source.sheet(x, y),
        "world_x": round(x, 8),
        "world_y": round(y, 8),
        "camera_x": px,
        "camera_y": py,
        "scale": 128,
        "tags": tags,
        "wkt": sh.to_wkt(f.g, rounding_precision=4),
    }


def output(folder, name, rows):
    from .join import sh

    table = Table(folder, name)
    try:
        with source.gzip_out(folder / (name + ".json.gz")) as out:
            out.write(b"[")
            for i, record in enumerate(rows):
                table.add(record)
                # Decode the rounded WKT once so both formats describe
                # exactly the same rings. Do not simplify or fill holes.
                g = sh.from_wkt(record.pop("wkt"))
                if not g.is_valid or g.is_empty:
                    raise ValueError("precision loss at " + str(record["osm_id"]))
                if g.geom_type == "Point":
                    record["polygons_utm"] = []
                else:
                    polys = g.geoms if g.geom_type == "MultiPolygon" else [g]
                    record["polygons_utm"] = [
                        [list(r.coords) for r in [p.exterior, *p.interiors]]
                        for p in polys
                    ]
                if i:
                    out.write(b",\n")
                out.write(source.compact(record))
            out.write(b"]\n")
    finally:
        table.close()


def sites_out(sites, candidates):
    from . import catalog

    for uid, s in sorted(sites.items()):
        yield dict(
            site_id=uid,
            building_id=s.building_id,
            brand_key=s.key,
            category=s.category,
            categories=catalog.categories(s.t, s.category),
            role=s.role,
            identity_basis=s.basis,
            identity_value=s.value,
            lifecycle=s.status,
            association=s.association,
            scope=s.scope,
            lot_ids=s.lot_ids,
            candidate_count=len(candidates[uid]),
            reasons=sorted(s.issues),
            **place(s, s.t),
        )


def hosts_out(hosts, occupants, possible):
    from . import catalog

    for uid in sorted(possible):
        h = hosts[uid]
        rows = occupants.get(uid, [])
        accepted = sorted(s.uid for s in rows)
        # Unrelated houses near a business are never geometry candidates.
        # Suppress private address fields on incidental residential hosts.
        tags = h.t
        if tags.get("building") in catalog.PRIVATE_HOMES:
            tags = {k: v for k, v in tags.items() if not k.startswith("addr:")}
        yield dict(
            building_id=uid,
            site_ids=accepted,
            candidate_site_ids=sorted(possible[uid] - set(accepted)),
            lot_ids=h.lot_ids,
            scopes=sorted({s.scope for s in rows}),
            **place(h, tags),
        )


def lots_out(lots, sites, hosts, possible):
    from . import catalog

    linked, buildings = defaultdict(list), defaultdict(list)
    for uid, s in sites.items():
        for key in s.lot_ids:
            linked[key].append(uid)
    for uid in possible:
        for key in hosts[uid].lot_ids:
            buildings[key].append(uid)
    for uid in sorted(set(linked) | set(buildings)):
        lot = lots[uid]
        yield dict(
            lot_id=uid,
            lot_type=catalog.lot(lot.t),
            site_ids=sorted(linked[uid]),
            building_ids=sorted(buildings[uid]),
            **place(lot, lot.t),
        )


def export(folder, sites, lots, hosts, occupants, candidates, issues):
    from . import catalog, join

    alternative = Table(folder, "candidates")
    review = Table(folder, "review")
    possible, groups = defaultdict(set), defaultdict(list)
    for uid, s in sorted(sites.items()):
        for hid, kind in sorted(candidates[uid]):
            possible[hid].add(uid)
            alternative.add(
                dict(
                    **join.relationship(s, hosts[hid], kind),
                    accepted=hid == s.building_id,
                )
            )
        if s.scope != "direct_business" or s.issues:
            review.add(
                {
                    "site_id": uid,
                    "version": s.version,
                    "brand_key": s.key,
                    "category": s.category,
                    "role": s.role,
                    "building_id": s.building_id,
                    "association": s.association,
                    "scope": s.scope,
                    "reasons": sorted(s.issues or {s.scope}),
                    "url": f"https://www.openstreetmap.org/{join.TYPES[uid[0]]}/{uid[1:]}",
                }
            )
        if s.key:
            groups[s.key].append(s)
    for uid, version, reason in sorted(set(issues)):
        review.add(
            {
                "site_id": uid,
                "version": version,
                "brand_key": "",
                "category": "",
                "role": "",
                "building_id": "",
                "association": "invalid_geometry",
                "scope": "unresolved",
                "reasons": [reason],
                "url": f"https://www.openstreetmap.org/{join.TYPES[uid[0]]}/{uid[1:]}",
            }
        )
    alternative.close()
    review.close()
    output(folder, "sites", sites_out(sites, candidates))
    output(folder, "buildings", hosts_out(hosts, occupants, possible))
    output(folder, "lots", lots_out(lots, sites, hosts, possible))
    chains = Table(folder, "chains")
    selected = {}
    for key, rows in sorted(groups.items()):
        if key not in catalog.TARGETS and not any(
            r.basis.startswith("brand") or r.basis.endswith("_alias") for r in rows
        ):
            continue
        active = [s for s in rows if not s.status]
        business = [s for s in active if s.role == "business"]
        row = {
            "brand_key": key,
            "records": len(rows),
            "active_business_records": len(business),
            "linked_business": sum(bool(s.building_id) for s in business),
            "business_buildings": len(
                {s.building_id for s in business if s.building_id}
            ),
            "direct_business": sum(s.scope == "direct_business" for s in business),
            "inactive": len(rows) - len(active),
            "other_roles": len(active) - len(business),
            "brand_qids": sorted(
                {s.t["brand:wikidata"] for s in rows if "brand:wikidata" in s.t}
            ),
        }
        chains.add(row)
        if key in catalog.TARGETS:
            selected[key] = row
    chains.close()
    if set(selected) != set(catalog.TARGETS):
        raise ValueError("missing a requested family")
    return {
        "records": len(sites),
        "buildings": len(possible),
        "associated_buildings": len(occupants),
        "associations": Counter(s.association for s in sites.values()),
        "scopes": Counter(s.scope for s in sites.values()),
        "unassembled": sorted(set(issues)),
        "targets": selected,
    }


def run(pbf, folder, reuse=False, keep=False):
    if not reuse:
        source.extract(pbf, folder)
    else:
        source.verify(pbf)
    # Defer geometry imports until after the PBF index has been released.
    from . import join

    sites, lots, members, issues = join.read_sites(folder)
    hosts = join.buildings(folder, sites, lots, members, issues)
    occupants, candidates = join.associate(sites, hosts, lots)
    with tempfile.TemporaryDirectory(dir=folder) as scratch:
        dest = Path(scratch)
        report = export(dest, sites, lots, hosts, occupants, candidates, issues)
        report.update(
            osm=source.LICENSE,
            pbf_sha256=source.SHA,
            timestamp=source.STAMP,
            bounds=source.RIDGE,
            epsg=32611,
            candidate_radius_m=join.RADIUS,
            sha256={p.name: source.digest(p) for p in sorted(dest.iterdir())},
        )
        for path in sorted(dest.iterdir()):
            path.replace(folder / path.name)
        (dest / "manifest.json").write_text(
            json.dumps(report, indent=2, sort_keys=True) + "\n", encoding="utf-8"
        )
        (dest / "manifest.json").replace(folder / "manifest.json")
    if not keep and not reuse:
        (folder / source.SOURCE).unlink()
    return report


def main():
    source.limit()
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("pbf", type=Path)
    p.add_argument("directory", type=Path)
    p.add_argument(
        "--reuse-stream",
        action="store_true",
        help="read the matching local source.py intermediate",
    )
    p.add_argument(
        "--keep-stream",
        action="store_true",
        help="keep the local intermediate for repeated checks",
    )
    args = p.parse_args()
    report = run(args.pbf, args.directory, args.reuse_stream, args.keep_stream)
    print(
        report["records"],
        "source records,",
        report["associated_buildings"],
        "associated outlines",
    )


if __name__ == "__main__":
    main()
