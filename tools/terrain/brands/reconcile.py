"""Offline store-to-building review for the two registered atlas editions.

Run with python -m tools.terrain.brands.reconcile ATLAS BRAND_FOLDER OUTPUT
--la-pbf SOCAL. All spatial joins are in EPSG:32611. © OpenStreetMap
contributors, ODbL 1.0. The TSV is a private sidecar. Join site_key, station_key
and nonempty building_key directly. For building_source=la_pbf, use building_id
and building_version with la_roofs() from the same registered source.

Only 'associate' proposes a new store host. 'confirm' rechecks an existing
disputed one. 'class_review' preserves a non-store role with explicit shop
evidence. 'context', 'hold' and 'retain' do not add stores. Verified means the
same OSM object or unambiguous geometry plus a matching full street address.
Inferred means geometry alone or weaker corroboration. Neither establishes
current operation, sole tenancy, brand ownership, frontage or access. A blank
host on hold deliberately preserves the original key in existing_building_key.
Station evidence concerns only co-location and never changes routes or holds.
"""

import argparse
import csv
import json
import os
import sqlite3
from array import array
from dataclasses import dataclass
from pathlib import Path

from ..refuel import source
from . import catalog


def open_atlas(path, folder):
    path = path.resolve(strict=True)
    uri = path.as_uri() + "?mode=ro&immutable=1"
    db = sqlite3.connect(uri, uri=True)
    db.row_factory = sqlite3.Row
    db.executescript(
        "PRAGMA query_only=ON; PRAGMA temp_store=MEMORY;"
        "PRAGMA cache_size=-8192; PRAGMA mmap_size=0;"
    )
    meta = {k: json.loads(v) for k, v in db.execute("SELECT name,value FROM metadata")}
    manifest = folder / "manifest.json"
    if (
        meta["schema"] != 1
        or meta["epsg"] != 32611
        or meta["source_pbf"] != {k: list(v) for k, v in source.PINS.items()}
        or source.digest(manifest) != meta["brand_manifest_sha256"]
    ):
        raise ValueError("Atlas and registered inventories differ")
    pins = json.loads(manifest.read_bytes())
    if pins["pbf_sha256"] != source.VEGAS[1] or pins["sha256"][
        "candidates.csv"
    ] != source.digest(folder / "candidates.csv"):
        raise ValueError("Unregistered Vegas candidate evidence")
    return db


def _nodes(pbf, pool, grid):
    """Retain sorted packed node coordinates in the vicinity of queries only."""
    import numpy as np
    import osmium as osm

    ids, xs, ys = array("q"), array("i"), array("i")
    previous = 0
    for node in osm.FileProcessor(pbf, osm.osm.NODE, thread_pool=pool):
        loc = node.location
        if loc.y // 6000 * 1000000 + loc.x // 6000 in grid:
            if node.id <= previous or len(ids) >= 12500000:
                raise ValueError("Unexpected node ordering or sample size")
            previous = node.id
            ids.append(previous)
            xs.append(loc.x)
            ys.append(loc.y)
    if not ids:
        raise ValueError("LA node window empty")
    return np.frombuffer(ids, "i8"), np.frombuffer(xs, "i4"), np.frombuffer(ys, "i4")


def _batch(nodes, ways, transform, targets, result):
    """A missing vertex rejects that whole ring. Never close a clipped way."""
    import numpy as np
    import shapely as sh

    ids, xs, ys = nodes
    starts = np.cumsum([0] + [len(w[-1]) for w in ways])
    refs = np.fromiter((n for w in ways for n in w[-1]), "i8", count=int(starts[-1]))
    pos = np.minimum(ids.searchsorted(refs), ids.size - 1)
    complete = np.logical_and.reduceat(ids[pos] == refs, starts[:-1])
    selected = np.flatnonzero(complete)
    if not selected.size:
        return
    sizes = np.diff(starts)
    idx = pos[np.repeat(complete, sizes)]
    e, n = transform.transform(xs[idx] / 1e7, ys[idx] / 1e7)
    rings = sh.linearrings(
        np.column_stack((e, n)),
        indices=np.repeat(np.arange(selected.size), sizes[selected]),
    )
    shapes = sh.polygons(rings)
    for i in np.unique(targets.query(shapes, predicate="intersects")[0]):
        uid, version, tags, _ = ways[selected[i]]
        if shapes[i].is_valid and shapes[i].area > 0:
            result[uid] = (version, tags, shapes[i])


def la_roofs(db, pbf):
    """Supplement LA's same-object inventory with complete simple building ways.

    Return {typed_osm_id: (version, tags, polygon)} for joining external hosts.
    Only query windows are buffered, never store points or building edges.
    Very large or multipart buildings may remain unknown. Exclude relation
    outlines to avoid filling a hole with an outer way.
    """
    import math

    import osmium as osm
    import shapely as sh
    from pyproj import Transformer

    pool = source.verify("la", pbf)
    to_geo = Transformer.from_crs(32611, 4326, always_xy=True)
    to_utm = Transformer.from_crs(4326, 32611, always_xy=True)
    grid, targets = set(), []
    for e, n, brand, wkt in db.execute(
        "SELECT utm_e,utm_n,brand_key,wkt FROM stores "
        "WHERE city='la' AND status!='linked' UNION ALL "
        "SELECT utm_e,utm_n,'',wkt FROM features JOIN stations USING(key) "
        "WHERE city='la' AND stations.kind='fuel' AND json_extract(tags_json,'$.shop')='convenience'"
    ):
        lon, lat = to_geo.transform(e, n)
        x, y = math.floor(lon / 0.0006), math.floor(lat / 0.0006)
        radius = 6 if brand in (*catalog.TARGETS, "costco", "lowes", "ikea") else 1
        for j in range(y - radius, y + radius + 1):
            start = j * 1000000 + x
            grid.update(range(start - radius, start + radius + 1))
        targets.append(wkt)
    targets = sh.STRtree(sh.from_wkt(targets))
    nodes = _nodes(pbf, pool, grid)
    del grid
    members = set()
    for rel in osm.FileProcessor(pbf, osm.osm.RELATION, thread_pool=pool):
        if rel.tags.get("type") == "multipolygon" or rel.tags.get("building"):
            members.update(
                m.ref for m in rel.members if m.type == "w" and m.role != "inner"
            )
    known = {
        r[0]
        for r in db.execute(
            "SELECT building_id FROM buildings JOIN features USING(key) WHERE city='la'"
        )
    }
    batch, result = [], {}
    for w in osm.FileProcessor(pbf, osm.osm.WAY, thread_pool=pool).with_filter(
        osm.filter.KeyFilter("building")
    ):
        if w.id in members or len(w.nodes) < 4 or not w.is_closed():
            continue
        uid = "w" + str(w.id)
        if uid in known or not catalog.building(w.tags):
            continue
        batch.append((uid, w.version, dict(w.tags), [n.ref for n in w.nodes]))
        if len(batch) == 2048:
            _batch(nodes, batch, to_utm, targets, result)
            batch.clear()
    if batch:
        _batch(nodes, batch, to_utm, targets, result)
    return result


@dataclass(slots=True)
class Feature:
    uid: str
    version: int
    tags: dict
    geom: object
    key: str = ""
    status: str = ""
    holds: str = ""


@dataclass(slots=True)
class Match:
    confidence: str
    reason: str
    host: Feature | None = None


def hold(reason):
    return Match("uncertain", reason)


class Index:
    def __init__(self, features):
        import shapely as sh

        self.items = {f.uid: f for f in features}
        self.rows = list(self.items.values())
        self.tree = sh.STRtree([f.geom for f in self.rows])

    def intersect(self, geom):
        return [self.rows[i] for i in self.tree.query(geom, predicate="intersects")]


def _feature(row):
    import shapely as sh

    return Feature(
        row["osm_id"],
        row["version"],
        json.loads(row["tags_json"]),
        sh.from_wkt(row["wkt"]),
        row["key"],
        row["status"],
    )


def _atlas_features(db, city, layer):
    for row in db.execute(
        "SELECT * FROM features WHERE city=? AND layer=? ORDER BY key", (city, layer)
    ):
        yield _feature(row)


def _candidates(folder):
    """Keep original disputed alternatives for review, never sort by distance."""
    from collections import defaultdict

    found = defaultdict(dict)
    with (folder / "candidates.csv").open(encoding="utf-8", newline="") as src:
        for row in csv.DictReader(src):
            if row["accepted"] == "True":
                continue
            relation = row["relation"]
            if row["matching_address"] == "True":
                relation += "+address"
            if row["matching_identity"] == "True":
                relation += "+label"
            found[row["site_id"]][row["building_id"]] = relation
    return found


DIRECTIONS = {
    "north": "n",
    "south": "s",
    "west": "w",
    "east": "e",
    "northwest": "nw",
    "northeast": "ne",
    "southwest": "sw",
    "southeast": "se",
}
SUFFIXES = {
    "street": "st",
    "avenue": "ave",
    "boulevard": "blvd",
    "drive": "dr",
    "road": "rd",
    "place": "pl",
    "court": "ct",
    "lane": "ln",
    "highway": "hwy",
    "parkway": "pkwy",
    "terrace": "ter",
    "circle": "cir",
    "route": "rte",
}


def address(tags):
    # Keep directional prefixes, units, house ranges and ZIPs. Do not translate
    # "St" in a name to "street" or turn two partial addresses into a match.
    parts = catalog.slug(tags.get("addr:street", "")).split("_")
    if len(parts) > 1:
        parts[0] = DIRECTIONS.get(parts[0], parts[0])
        parts[-1] = SUFFIXES.get(parts[-1], parts[-1])
    unit = tags.get("addr:unit") or tags.get("unit", "")
    return (
        tags.get("addr:housenumber", "").strip().casefold(),
        "_".join(parts),
        tags.get("addr:postcode", "").split("-")[0].strip(),
        catalog.slug(unit),
        catalog.slug(tags.get("addr:city", "")),
    )


def compare_address(a, b):
    left, right = address(a), address(b)
    if any(x and y and x != y for x, y in zip(left, right)):
        return "conflict"
    if all(left[:2]) and all(right[:2]) and ";" not in left[0]:
        return "equal"
    return "unknown"


BLOCKED = {"no", "private", "restricted", "delivery", "employees", "military", "permit"}
BIG_BOX = {"walmart", "target", "home_depot", "lowes", "costco", "ikea"}
BAD_HOSTS = (
    catalog.PRIVATE_HOMES
    | catalog.EXCLUDE_ROOF
    | {
        "garage",
        "garages",
        "shed",
        "parking",
        "barn",
        "outbuilding",
        "utility",
        "shelter",
        "toilets",
        "transformer_tower",
        "storage_tank",
        "hangar",
        "container",
    }
)
VETO = {
    "brand_conflict",
    "possible_duplicate",
    "duplicate_identity",
    "multiple_brands",
    "nested_footprint",
    "noncommercial_host",
    "host_lifecycle",
    "restricted_access",
    "lifecycle",
}


def identity_issue(tags, family, category):
    if any(";" in tags.get(k, "") for k in ("brand", "brand:wikidata")):
        return "multiple_brands"
    keyed = catalog.FAMILIES.get(tags.get("brand:wikidata"))
    declared = tags.get("brand") or tags.get("brand:en", "")
    label = catalog.alias(tags.get("name", ""))
    known = {v for v in (keyed, catalog.alias(declared), label) if v}
    if (
        len(known) > 1
        or (known and family and family not in known)
        or (keyed and declared and catalog.alias(declared) != keyed)
    ):
        return "brand_conflict"
    if family in catalog.TARGETS and catalog.role(tags, family, category) != "business":
        return "department_or_class"
    if family == "7_eleven" and tags.get("shop") != "convenience":
        return "class_conflict"
    if tags.get("shop") == "convenience" and category != "retail":
        return "mixed_use"
    return ""


def _host_issue(host):
    t = host.tags
    if host.status == "inactive" or catalog.historical(t):
        return "host_lifecycle"
    if t.get("access") in BLOCKED:
        return "restricted_host"
    if t.get("building:part", "no") != "no":
        return "building_part"
    if not catalog.building(t) or t["building"] in BAD_HOSTS:
        return "noncommercial_host"
    if t.get("amenity") == "fuel" or t["building"] in {"gas_station", "fuel"}:
        return "pump_or_station"
    if (
        not host.geom.is_valid
        or host.geom.geom_type not in ("Polygon", "MultiPolygon")
        or host.geom.area < 5
    ):
        return "invalid_or_tiny_host"
    return ""


def _inside(host, geom):
    if geom.geom_type == "Point":
        return host.geom.contains(geom)
    return geom.geom_type in ("Polygon", "MultiPolygon") and host.geom.covers(geom)


def _host_label(host):
    t = host.tags
    key, basis, _, conflict = catalog.identity(t, {})
    if conflict or basis == "operator_only":
        return ""
    return key


def _unit_fit(site, host):
    """Surveyed unit walls may miss the parent wall by centimetres.

    This never moves a point or alters a shape. Only explicit building parts
    strictly inside one commercial envelope or spilling at most 25 mm and
    0.1% of floor area can qualify. Require an interior representative point.
    """
    g, h = site.geom, host.geom
    if (
        site.tags.get("building:part", "no") == "no"
        or g.area < 5
        or host.tags.get("building") not in {"retail", "commercial", "mall", "yes"}
        or g.area >= 0.95 * h.area
        or not h.contains(g.representative_point())
    ):
        return False
    return g.difference(h).area <= g.area * 0.001 and h.buffer(
        0.025, join_style="bevel"
    ).covers(g)


def decide(site, family, category, issues, hosts, existing="", retained=None):
    """Classify one physical host. No snapping, lot centroids or nearest paths."""
    t, g = site.tags, site.geom
    if site.status == "restricted" or t.get("access") in BLOCKED:
        return hold("restricted")
    if catalog.historical(t) or site.status == "inactive":
        return hold("inactive")
    if g.is_empty or not g.is_valid:
        return hold("invalid_site")
    if bad := sorted(issues & VETO):
        return hold("+".join(bad))
    if bad := identity_issue(t, family, category):
        return hold(bad)
    part = t.get("building:part", "no") != "no"
    if "building_part" in issues and not part:
        return hold("building_part")
    if t.get("building") in BAD_HOSTS:
        return hold("excluded_site_structure")
    direct = hosts.items.get(site.uid)
    if direct is not None:
        if existing and existing != direct.key:
            return hold("atlas_host_conflict")
        if bad := _host_issue(direct):
            return hold(bad)
        if direct.version != site.version or not direct.geom.equals(g):
            return hold("object_geometry_conflict")
        if "address_conflict" in issues:
            return hold("address_conflict")
        return Match("verified", "same_osm_object", direct)

    hits = hosts.intersect(g)
    if not hits:
        return hold(
            "outside_retained_roofs" if retained else "no_complete_intersection"
        )
    if len(hits) != 1 or "ambiguous" in issues:
        return hold("competing_footprints")
    h = hits[0]
    if existing and existing != h.key:
        return hold("atlas_host_conflict")
    if bad := _host_issue(h):
        return hold(bad)
    addr = compare_address(t, h.tags)
    if addr == "conflict" or ("address_conflict" in issues and addr != "equal"):
        return hold("address_conflict")
    if family in BIG_BOX and h.geom.area < 1000:
        return hold("implausible_anchor_size")
    label = _host_label(h)
    same = bool(family and label == family)
    unit = _unit_fit(site, h)
    if part and not unit:
        return hold("unconfirmed_building_part")
    if not unit and not _inside(h, g):
        if (
            g.geom_type == "Point"
            and h.geom.covers(g)
            and addr == "equal"
            and h.tags["building"] in {"retail", "commercial"}
            and not label
            and (retained or {}).get(h.uid) == "point_on_edge+address"
        ):
            return Match("inferred", "mapped_edge+address", h)
        # A parcel around pads, a tangent or a partial outline is not a unit.
        # Only a sole class-consistent enclosed building with two independent
        # attribute matches is a plausible host. Never place a tenant on a lot.
        if (
            g.area
            and g.covers(h.geom)
            and addr == "equal"
            and same
            and catalog.category(h.tags) == category
            and h.geom.area / g.area >= 0.1
        ):
            return Match("inferred", "enclosed+address+identity", h)
        return hold("boundary_or_partial" if not g.covers(h.geom) else "site_not_unit")
    if g.geom_type == "Point" and h.geom.boundary.distance(g) < 0.5:
        return hold("edge_uncertainty")
    if h.tags["building"] not in catalog.BUSINESS_BUILDINGS | {"yes", "mixed_use"}:
        return hold("host_class_unconfirmed")
    if label and family and not same:
        if label in BIG_BOX and family in BIG_BOX:
            return hold("different_anchor")
        if (
            t.get("shop")
            and t.get("shop") == h.tags.get("shop")
            and t["shop"] not in {"mall", "yes"}
        ):
            return hold("different_identity_same_trade")
        # Co-tenants are possible. A name mismatch alone cannot establish one.
        if (
            h.tags.get("shop") != "mall"
            and h.tags["building"] != "mall"
            and addr != "equal"
            and not t.get("indoor")
        ):
            return hold("different_host_label")
    if h.tags.get("shop") == "vacant" or catalog.identity(h.tags, {})[3]:
        return hold("host_identity_conflict")
    if unit:
        if addr == "equal":
            return Match("verified", "mapped_unit+address", h)
        return Match("inferred", "mapped_unit", h)
    if "on_boundary" in issues or "partial_overlap" in issues:
        return hold("prior_boundary_dispute")
    kind = "interior_point" if g.geom_type == "Point" else "covered_unit"
    if addr == "equal":
        return Match("verified", kind + "+address", h)
    return Match("inferred", kind + ("+identity" if same else ""), h)


def fuels(db, city):
    rows = db.execute(
        "SELECT f.*,s.holds,s.site_key,t.building_key FROM features f JOIN stations s USING(key) "
        "LEFT JOIN sites t ON t.key=s.site_key "
        "WHERE city=? AND s.kind='fuel' ORDER BY f.key",
        (city,),
    )
    for row in rows:
        f = _feature(row)
        f.holds = row["holds"]
        yield f, row["site_key"] or "", row["name"], row["building_key"] or ""


def fuel_match(site, stations):
    """Evidence for a shared site only. Never borrow a shop or fuel brand."""
    nearby = []
    for i in stations.tree.query(site.geom, predicate="dwithin", distance=65):
        fuel = stations.rows[i]
        if site.uid == fuel.uid:
            if fuel.holds or fuel.status == "hold":
                return hold("station_held")
            return Match("verified", "same_osm_object", fuel)
        # A fuel outline can be the pump roof. Only non-building site
        # polygons witness containment. A point requires an address match.
        inside = (
            fuel.geom.area > 0
            and fuel.tags.get("building", "no") == "no"
            and _inside(fuel, site.geom)
        )
        addr = compare_address(site.tags, fuel.tags)
        if inside or addr == "equal":
            nearby.append((fuel, inside, addr))
    if not nearby:
        return hold("no_site_evidence")
    if len(nearby) != 1:
        return hold("multiple_stations")
    fuel, inside, addr = nearby[0]
    if fuel.holds or fuel.status == "hold":
        return hold("station_held")
    if addr == "conflict":
        return hold("fuel_address_conflict")
    if inside and addr == "equal":
        return Match("verified", "fuel_site+address", fuel)
    return Match(
        "inferred", "fuel_site_contains" if inside else "same_address_within_65m", fuel
    )


FIELDS = (
    "city",
    "record",
    "site_key",
    "osm_id",
    "name",
    "brand_key",
    "identity_basis",
    "atlas_role",
    "category",
    "shop",
    "status",
    "prior_reasons",
    "existing_building_key",
    "action",
    "confidence",
    "reason",
    "building_key",
    "building_id",
    "building_version",
    "building_source",
    "scope",
    "candidates",
    "station_key",
    "station_confidence",
    "station_reason",
)


def building_columns(match):
    h = match.host
    if not h:
        return {}
    return {
        "building_key": h.key,
        "building_id": h.uid,
        "building_version": h.version,
        "building_source": "atlas" if h.key else "la_pbf",
    }


def station_columns(match):
    return {
        "station_key": match.host.key if match.host else "",
        "station_confidence": match.confidence,
        "station_reason": match.reason,
    }


def _stores(db, city):
    return db.execute(
        "SELECT f.*,s.brand_key,s.building_key,s.category,s.scope,s.association,"
        "s.reasons,s.identity_basis,s.role FROM features f JOIN sites s USING(key) "
        "WHERE city=? AND (s.role='business' OR "
        "(s.role='department' AND f.status='context') OR "
        "(s.role IN ('industrial','warehouse','distribution','device','label','shipping') "
        "AND json_extract(f.tags_json,'$.shop') IS NOT NULL AND f.status!='inactive')) "
        "ORDER BY f.key",
        (city,),
    )


def occupancy(db, city, hosts, stations):
    """Count co-tenants and competing same-family objects before accepting any."""
    from collections import Counter

    occupants, identities, shops = Counter(), Counter(), Counter()
    for row in _stores(db, city):
        if row["status"] == "inactive":
            continue
        site = _feature(row)
        host = hosts.items.get(site.uid)
        if host is None:
            hits = hosts.intersect(site.geom)
            if len(hits) == 1 and (
                _inside(hits[0], site.geom) or _unit_fit(site, hits[0])
            ):
                host = hits[0]
        if host:
            occupants[host.uid] += 1
            if row["brand_key"] and row["role"] != "department":
                identities[host.uid, row["brand_key"]] += 1
        if site.tags.get("shop") == "convenience":
            fuel = fuel_match(site, stations)
            if fuel.host:
                shops[fuel.host.uid] += 1
    return occupants, identities, shops


def _evidence(site, hosts, prior):
    # Typed IDs are diagnostic only. They can include blocked or rejected roofs.
    hits = {h.uid: "intersects" for h in hosts.intersect(site.geom)}
    hits.update(prior)
    return "|".join(k + ":" + hits[k] for k in sorted(hits))


def class_review(site, role, family, existing, hosts, issues):
    """Separate building construction/use from explicit retail evidence."""
    t = site.tags
    if (
        role not in {"industrial", "warehouse", "label"}
        or not existing
        or t.get("industrial")
        or t.get("warehouse")
        or t.get("landuse")
        or (t.get("amenity") and t.get("parking") != "rooftop")
        or family not in (*catalog.TARGETS, "7_eleven")
        or not all(address(t)[:2])
        or not t.get("opening_hours")
        or catalog.alias(t.get("name", "")) != family
        or catalog.alias(t.get("brand", "")) != family
        or not t.get("brand:wikidata")
    ):
        return hold("nonstore_class")
    if site.uid not in hosts.items:
        return hold("no_same_object_building")
    match = decide(site, family, "retail", issues, hosts, existing)
    if match.host:
        match.reason = "shop_on_same_object+brand+address+hours"
    return match


def _store_rows(db, city, hosts, stations, candidates):
    occupants, identities, shops = occupancy(db, city, hosts, stations)
    for row in _stores(db, city):
        site = _feature(row)
        family = row["brand_key"]
        existing = row["building_key"] or ""
        shop = site.tags.get("shop", "")
        prior = candidates.get(site.uid, {})
        issues = set(row["reasons"].split("|"))
        role = row["role"]
        record = "store"
        if site.status == "inactive":
            record, match = "inactive", hold("inactive")
        elif role == "department":
            record = "department"
            match = hold("department_not_store")
        elif role != "business":
            record = "class"
            match = class_review(site, role, family, existing, hosts, issues)
        else:
            match = decide(
                site, family, row["category"], issues, hosts, existing, prior
            )
        if match.host and identities[match.host.uid, family] > 1:
            match = hold("same_family_same_host")
        if (
            site.status == "linked"
            and match.host
            and shop != "convenience"
            and family not in catalog.TARGETS
        ):
            continue
        if record in ("department", "inactive"):
            action = "context"
        elif not match.host:
            action = "hold"
        elif record == "class":
            action = "class_review"
        elif not existing:
            action = "associate"
        else:
            action = "retain" if site.status == "linked" else "confirm"
        scope = ""
        if match.host:
            shared = (
                occupants[match.host.uid] > 1
                or "shared_footprint" in issues
                or "mall_host" in issues
                or "internal_department" in issues
                or match.host.tags.get("shop") == "mall"
            )
            scope = "shared_host" if shared else "host_only"
        gas = {}
        if (
            shop == "convenience"
            and record in ("store", "class")
            and (record == "store" or match.host)
        ):
            fuel = fuel_match(site, stations)
            if site.status == "restricted" or match.reason == "mixed_use":
                fuel = hold("shop_restricted_or_mixed")
            if fuel.host and shops[fuel.host.uid] > 1:
                fuel = hold("competing_shops")
            gas = station_columns(fuel)
        yield dict(
            city=city,
            record=record,
            atlas_role=role,
            site_key=site.key,
            osm_id=site.uid,
            name=row["name"],
            brand_key=family,
            identity_basis=row["identity_basis"],
            category=row["category"],
            shop=shop,
            status=site.status,
            prior_reasons=row["reasons"],
            existing_building_key=existing,
            action=action,
            confidence=match.confidence,
            reason=match.reason,
            scope=scope,
            candidates=_evidence(site, hosts, prior) if not match.host else "",
            **building_columns(match),
            **gas,
        )


def _fuel_rows(db, city):
    """Keep every fuel record for parity. A dual tag is not a second store."""
    for fuel, site_key, name, existing in fuels(db, city):
        shop = fuel.tags.get("shop", "")
        dual = shop == "convenience"
        status = (
            hold("station_held")
            if fuel.holds or fuel.status == "hold"
            else Match("verified", "mapped_dual_use" if dual else "mapped_fuel", fuel)
        )
        # A shop tag on the station, pumps or roof confirms the use on site,
        # but cannot by itself locate the shop within the site.
        yield {
            "city": city,
            "record": "fuel_shop" if dual else "fuel",
            "atlas_role": "fuel" if site_key else "",
            "site_key": site_key,
            "osm_id": fuel.uid,
            "name": name,
            "category": "fuel",
            "shop": shop,
            "status": fuel.status,
            "prior_reasons": fuel.holds,
            "existing_building_key": existing,
            "action": "context",
            "confidence": "uncertain",
            "reason": "shop_envelope_unknown" if dual else "fuel_only",
            "station_key": fuel.key,
            "station_confidence": status.confidence,
            "station_reason": status.reason,
        }


def _buildings(db, city, extra):
    yield from _atlas_features(db, city, "building")
    if city == "la":
        for uid, (version, tags, geom) in extra.items():
            yield Feature(uid, version, tags, geom)


def rows(db, folder, extra):
    """Confidence concerns the host only. Station evidence is independent."""
    for city in ("vegas", "la"):
        hosts = Index(_buildings(db, city, extra))
        stations = Index(f for f, _, _, _ in fuels(db, city))
        candidates = _candidates(folder) if city == "vegas" else {}
        yield from _store_rows(db, city, hosts, stations, candidates)
        yield from _fuel_rows(db, city)


def write_report(db, folder, path, extra):
    """Create a new TSV. A prior report or input can never be overwritten."""
    from collections import Counter

    summary = Counter()
    with path.open("x", encoding="utf-8", newline="") as out:
        writer = csv.DictWriter(
            out, fieldnames=FIELDS, delimiter="\t", lineterminator="\n"
        )
        writer.writeheader()
        for row in rows(db, folder, extra):
            row["name"] = row["name"].translate({9: " ", 10: " ", 13: " "})
            writer.writerow(row)
            summary[row["city"], row["record"], row["action"], row["confidence"]] += 1
    return summary


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("atlas", type=Path)
    parser.add_argument("brands", type=Path)
    parser.add_argument("output", type=Path)
    parser.add_argument("--la-pbf", type=Path, required=True)
    args = parser.parse_args()
    if args.output.exists():
        parser.error("Output must be a new private file")
    os.umask(0o077)
    for name in (
        "OPENBLAS_NUM_THREADS",
        "OMP_NUM_THREADS",
        "MKL_NUM_THREADS",
        "OSMIUM_POOL_THREADS",
    ):
        os.environ[name] = "1"
    os.environ["OSMIUM_USE_POOL_THREADS_FOR_PBF_PARSING"] = "false"
    for queue in ("INPUT", "OSMDATA", "WORK"):
        os.environ["OSMIUM_MAX_" + queue + "_QUEUE_SIZE"] = "2"
    os.environ["PROJ_NETWORK"] = "OFF"
    db = open_atlas(args.atlas, args.brands)
    try:
        extra = la_roofs(db, args.la_pbf)
        for key, count in sorted(
            write_report(db, args.brands, args.output, extra).items()
        ):
            print(*key, count)
    finally:
        db.close()


if __name__ == "__main__":
    main()
