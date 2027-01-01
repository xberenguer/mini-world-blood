"""Separate OSM site evidence, explicit equipment and unresolved aliases."""
from collections import defaultdict
import re

import shapely as sh

from .evidence import limits

SITES = {"fuel", "charging_station"}
FUEL = {"fuel", "fuel_pump", "fuel_evidence"}


def identity(t):
    raw = t.get("brand:wikidata") or t.get("brand") or t.get("name") or t.get("operator", "")
    return re.sub(r"[^a-z0-9]", "", raw.lower())


def issue(r, reason, other=""):
    r["holds"].add(reason)
    if other:
        r["related"].add(other)


def register(records, normal, raw):
    """Never create an extra Nevada fuel site from a secondary node."""
    sites = {}
    for uid, r in records.items():
        t = r["tags"]
        r.update(station_id="", status="component", registered=0, related=set(), holds=limits(t),
                 basis="", geometry_type="node" if uid.startswith("n") else "area")
        if r["geometry"].endswith("_review"):
            issue(r, r["geometry"])
        if r["geometry"] == "member_collection":
            r["geometry_type"] = "collection"
            issue(r, "member_collection")
        if t.get("start_date", "")[:10] > r["timestamp"][:10] and re.fullmatch(
                r"\d{4}-\d{2}-\d{2}", t.get("start_date", "")):
            issue(r, "future_start")
        if (re.fullmatch(r"\d{4}-\d{2}-\d{2}", t.get("end_date", ""))
                and t["end_date"] <= r["timestamp"][:10]):
            issue(r, "end_date")
        if "only tesla" in t.get("description", "").lower():
            issue(r, "vehicle_compatibility")
        if r["kind"] == "charging_station" and t.get("man_made") in ("charge_point", "charging_point"):
            issue(r, "dual_site_point_tags")
        if uid in raw:
            proof = raw[uid]
            if uid not in normal:
                if proof["primary"] != uid:
                    r.update(status="registered_alias", basis="fuel_register")
                    issue(r, "registered_alias", proof["primary"])
                else:
                    r.update(status="excluded", basis="fuel_register")
                    issue(r, proof["status"])
                continue
            r.update(station_id=uid, registered=1, status="registered", basis="fuel_register")
        elif r["kind"] in SITES:
            r.update(station_id=uid, status="mapped", basis="station_tag")
        else:
            continue
        sites[uid] = r
    if normal and {uid for uid, r in sites.items() if r["registered"]} != set(normal):
        raise ValueError("Nevada registration changed")
    return sites


def link(records, sites):
    """Review close copies without collapsing real neighboring stations."""
    ids = list(sites)
    geom = {uid: sh.from_wkt(r["wkt"]) for uid, r in records.items()}
    tree = sh.STRtree([geom[u] for u in ids])
    members = defaultdict(set)
    for uid, station in sites.items():
        for ref, _ in station.get("members", ()):
            members[ref].add(uid)
    for uid, row in records.items():
        if row["status"] in ("registered_alias", "excluded"):
            continue
        group = "fuel" if row["kind"] in FUEL else "charging_station"
        g = geom[uid]
        nearby = sorted(ids[i] for i in tree.query(g, predicate="dwithin", distance=35)
                        if ids[i] != uid and sites[ids[i]]["kind"] == group)
        enclosed = [key for key in nearby if geom[key].geom_type in ("Polygon", "MultiPolygon")
                    and geom[key].contains(g)]
        explicit = sorted(k for k in members[uid] if sites[k]["kind"] == group and k != uid)
        if uid in sites:
            if row["registered"]:
                continue
            for k in set(enclosed+explicit):
                issue(row, "station_inside_station" if k in enclosed else "station_member", k)
                issue(sites[k], "possible_site_alias", uid)
            for candidate in nearby:
                if candidate < uid:
                    continue
                d = geom[candidate].distance(g)
                a, b = identity(row["tags"]), identity(sites[candidate]["tags"])
                if d <= .25 or (a and b == a and d <= 15):
                    issue(row, "possible_site_alias", candidate)
                    issue(sites[candidate], "possible_site_alias", uid)
            continue
        if row["kind"] in ("socket_evidence", "fuel_evidence", "charge_evidence",
                            "charging_space", "bicycle_charging_station"):
            issue(row, "ancillary_evidence")
        eligible = explicit or enclosed
        if len(eligible) == 1:
            parent = eligible[0]
            station = sites[parent]
            a, b = row["tags"], station["tags"]
            conflict = any(a.get(k) and b.get(k) and a[k] != b[k] for k in (
                "network:wikidata", "brand:wikidata", "network", "level"))
            if conflict or station["geometry"].endswith("_review"):
                issue(row, "parent_review", parent)
            else:
                row.update(station_id=parent, basis="relation_member" if explicit else "inside_area")
        else:
            issue(row, "ambiguous_parent" if eligible else "unassigned_equipment")
            row["related"].update(eligible or nearby)
    for uid, row in records.items():
        if row["holds"] and row["status"] == "mapped":
            row["status"] = "hold"
        row["holds"] = sorted(row["holds"])
        row["related"] = sorted(row["related"])


def road_basis(way, r, basis):
    path, obj = way["tags"], r["tags"]
    if path.get("level") and obj.get("level") and path["level"] != obj["level"]:
        return "level_conflict"
    if path.get("layer") and obj.get("layer") and path["layer"] != obj["layer"]:
        return "layer_conflict"
    if basis == "proximity":
        return "near_only"
    if (path.get("bridge") not in (None, "no") or path.get("tunnel") not in (None, "no")
            or path.get("level") != obj.get("level") or path.get("layer") != obj.get("layer")):
        return "vertical_review"
    if r["geometry"].endswith("_review"):
        return "geometry_review"
    if basis in ("station_node", "member_way"):
        return "direct_reference"
    return "geometric_only"
