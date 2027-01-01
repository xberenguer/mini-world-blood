"""Metric spatial joins. A candidate is never an inferred tenant."""

from collections import defaultdict
from dataclasses import dataclass, field

import shapely as sh
from pyproj import Transformer

from . import catalog as cat
from . import source

TO_METRES = Transformer.from_crs(4326, 32611, always_xy=True).transform
TO_GEO = Transformer.from_crs(32611, 4326, always_xy=True).transform
RADIUS = 25.0  # review candidates only, never sufficient for association
TYPES = {"n": "node", "w": "way", "r": "relation"}


@dataclass(slots=True)
class Feature:
    uid: str
    version: int
    t: dict
    g: object
    parts: list = field(default_factory=list)
    category: str = ""
    role: str = ""
    key: str = ""
    basis: str = ""
    value: str = ""
    status: str = ""
    lot_ids: tuple = ()
    building_id: str = ""
    association: str = "unmatched"
    scope: str = "unresolved"
    issues: set = field(default_factory=set)

    def classify(self, table):
        t = cat.effective(self.t)
        self.category = cat.category(t)
        self.status = cat.historical(self.t)
        self.key, self.basis, self.value, conflict = cat.identity(t, table)
        self.role = cat.role(t, self.key, self.category)
        if conflict:
            self.issues.add("brand_conflict")
        if self.status:
            self.issues.add("lifecycle")
        if self.t.get("access") in (
            "no",
            "private",
            "employees",
            "military",
            "restricted",
        ):
            self.issues.add("restricted_access")
        if self.basis in ("name_only", "operator_only"):
            self.issues.add(self.basis)
        if (
            self.t.get("addr:unit")
            or self.t.get("unit")
            or self.t.get("indoor")
            or self.t.get("level")
        ):
            self.issues.add("unit_or_level")
        if self.t.get("building:part") and self.t.get("building:part") != "no":
            self.issues.add("building_part")
        if ";" in self.t.get("brand", "") or ";" in self.t.get("brand:wikidata", ""):
            self.issues.add("multiple_brands")

    def address(self):
        t = self.t
        if not (t.get("addr:street") and t.get("addr:housenumber")):
            return None
        return (cat.slug(t["addr:housenumber"]), cat.slug(t["addr:street"]))


def center(g):
    p = g.centroid
    return source.world(*TO_GEO(p.x, p.y))


def project(g):
    return sh.transform(g, TO_METRES, interleaved=False)


def read_sites(folder):
    sites, lots, issues, members = {}, {}, [], defaultdict(set)
    for uid, version, tags, geom, parts in source.records(folder):
        if geom is None:
            issues.append((uid, version, "unassembled_area_statewide"))
            continue
        node = uid[0] == "n"
        if (
            not node
            and len(tags) == 1
            and tags.get("building") not in cat.WAREHOUSE | cat.FACTORY
            and ("building" in tags or "building:part" in tags)
        ):
            continue
        context = "" if node else cat.lot(tags)
        use = cat.category(cat.effective(tags))
        relation = uid[0] == "r" and cat.building(tags)
        if not (use or context or relation):
            continue
        g = project(sh.Point(*geom) if node else sh.from_wkb(geom))
        if g.is_empty or not g.is_valid:
            issues.append((uid, version, "invalid_source_area"))
            continue
        x, y = center(g)
        if not source.inside(x, y) and not (context or relation):
            continue
        f = Feature(uid, version, tags, g, parts)
        if relation:
            for ref, role in parts:
                if role in ("", "outer"):
                    members[ref].add(uid)
        if context and source.inside(x, y, (-19944, -11752, 14824, 11752)):
            lots[uid] = f
        if use and source.inside(x, y):
            sites[uid] = f
    lookup = cat.label_table(f.t for f in sites.values())
    for site in sites.values():
        site.classify(lookup)
    return sites, lots, members, issues


class LotIndex:
    def __init__(self, lots):
        self.features = list(lots.values())
        self.tree = sh.STRtree([x.g for x in self.features])

    def covers(self, geom):
        return tuple(
            sorted(
                self.features[i].uid
                for i in self.tree.query(geom, predicate="covered_by")
            )
        )


def batches(folder, n=2048):
    buf = []
    for row in source.records(folder):
        uid, _, tags, geom, _ = row
        if uid[0] == "n" or not geom or not cat.building(tags):
            continue
        buf.append(row)
        if len(buf) >= n:
            yield buf
            buf = []
    if buf:
        yield buf


def buildings(folder, sites, lots, members, issues):
    """Stream anonymous footprints after the point and property pass.

    Keep direct evidence, the review radius, and commercial lots holding
    unplaced points. A parking area is never a host or a retail building.
    """
    contexts = LotIndex(lots)
    properties = set()
    targets = []
    for s in sites.values():
        s.lot_ids = contexts.covers(s.g)
        if s.uid[0] == "n" or not cat.building(s.t) or s.uid in members:
            if s.role == "complex" and s.category == "leisure":
                continue
            if s.role != "device":
                properties.update(
                    k
                    for k in s.lot_ids
                    if cat.lot(lots[k].t) not in ("parking", "industrial")
                )
            targets.append(s.g)
        elif s.t.get("building:part"):
            targets.append(s.g)
    targets.extend(lots[k].g for k in sorted(properties))
    search = sh.STRtree(targets)
    result = {}
    for batch in batches(folder):
        shapes = project(sh.from_wkb([row[3] for row in batch]))
        clean = sh.is_valid(shapes) & ~sh.is_empty(shapes)
        near = set(search.query(shapes, predicate="dwithin", distance=RADIUS)[0])
        for i, (uid, version, tags, _, parts) in enumerate(batch):
            if uid not in sites and i not in near:
                continue
            if not clean[i]:
                issues.append((uid, version, "invalid_host"))
                continue
            g = shapes[i]
            if uid in members:
                # Don't fill a courtyard by accepting an outer way a second time.
                continue
            f = Feature(uid, version, tags, g, parts)
            f.lot_ids = contexts.covers(g)
            result[uid] = f
    return result


def same_address(a, b):
    addr = a.address()
    return addr is not None and addr == b.address()


def same_identity(a, b):
    key, basis, _, conflict = cat.identity(b.t, {})
    return bool(
        key
        and a.key == key
        and not conflict
        and basis != "operator_only"
        and a.basis != "operator_only"
    )


def geometric_link(s, h):
    if h.uid == s.uid:
        return "on_building"
    if s.g.geom_type == "Point":
        if h.g.contains(s.g):
            return "point_inside"
        if h.g.covers(s.g):
            return "point_on_edge"
    elif h.g.covers(s.g):
        return "unit_inside"
    elif s.g.covers(h.g):
        return "site_encloses"
    elif s.g.intersects(h.g):
        return "touches" if s.g.touches(h.g) else "overlap"
    return "nearby"


def relationship(s, h, kind):
    shared = tuple(sorted(set(s.lot_ids).intersection(h.lot_ids)))
    return {
        "site_id": s.uid,
        "building_id": h.uid,
        "relation": kind,
        "distance_m": round(s.g.distance(h.g), 3),
        "shared_lot_ids": shared,
        "matching_address": same_address(s, h),
        "matching_identity": same_identity(s, h),
        "overlap_m2": round(s.g.intersection(h.g).area, 3)
        if kind in ("on_building", "unit_inside", "overlap", "site_encloses")
        else 0,
    }


def link(s, hosts, alternatives):
    """Accept identity on the building or unambiguous containment only."""
    if s.uid in hosts:
        s.building_id, s.association = s.uid, "on_building"
        return
    inside = [(h, k) for h, k in alternatives if k in ("point_inside", "unit_inside")]
    boundary = any(k == "point_on_edge" for _, k in alternatives)
    if len(inside) == 1 and not boundary and s.role not in ("complex",):
        h, kind = inside[0]
        s.building_id, s.association = h.uid, kind
        if h.address() and s.address() and not same_address(s, h):
            s.issues.add("address_conflict")
        return
    if inside:
        s.association = "ambiguous" if len(inside) > 1 or boundary else "complex_only"
    elif boundary:
        s.association = "on_boundary"
    elif any(k == "site_encloses" for _, k in alternatives):
        s.association = "contains_pads"
    elif any(k in ("overlap", "touches") for _, k in alternatives):
        s.association = "partial_overlap"
    elif alternatives:
        s.association = "candidates_only"
    s.issues.add(s.association)


def assess(s, h, occupants, lots):
    """Keep association and advice separate. Never promote a POI to facade."""
    if h is None:
        return
    if h.t.get("building") in cat.PRIVATE_HOMES | {"shed", "garage", "garages"}:
        s.issues.add("noncommercial_host")
    if cat.historical(h.t):
        s.issues.add("host_lifecycle")
    if h.t.get("shop") == "mall" or h.t.get("building") == "mall":
        s.issues.add("mall_host")
    if any(cat.lot(lots[k].t) == "mall" for k in s.lot_ids):
        s.issues.add("mall_parcel")
    if h.t.get("building:part"):
        s.issues.add("building_part")
    if len(h.g.geoms if h.g.geom_type == "MultiPolygon" else (h.g,)) > 1:
        s.issues.add("multipart_building")
    for other in occupants:
        if other.uid == s.uid or other.status or other.role == "device":
            continue
        if s.key and s.key == other.key and s.role == other.role:
            s.issues.add("possible_duplicate")
        elif other.role not in ("department", "label") or other.key != s.key:
            s.issues.add("shared_footprint")
        elif other.role == "department":
            s.issues.add("internal_department")
    if s.status:
        s.scope = "inactive"
    elif s.role in ("device", "department", "fuel"):
        s.scope = s.role
    elif s.role == "label":
        s.scope = "label_only"
    elif s.role == "complex":
        s.scope = "complex_only"
    elif "shared_footprint" in s.issues or "mall_host" in s.issues:
        s.scope = "shared_tenant"
    elif (
        s.association != "on_building" or {"unit_or_level", "building_part"} & s.issues
    ):
        s.scope = "tenant"
    elif not s.key:
        s.scope = "use_only"
    elif s.role in ("industrial", "distribution", "warehouse"):
        s.scope = "facility"
    elif not any(
        k in s.t
        for k in (
            "shop",
            "amenity",
            "office",
            "tourism",
            "healthcare",
            "leisure",
            "craft",
        )
    ):
        s.scope = "label_only"
    elif s.issues:
        s.scope = "review"
    else:
        s.scope = "direct_business"


def associate(sites, hosts, lots):
    queue = list(hosts.values())
    index = sh.STRtree([h.g for h in queue])
    property_hosts = defaultdict(set)
    for h in queue:
        for k in h.lot_ids:
            if cat.lot(lots[k].t) not in ("parking", "industrial"):
                property_hosts[k].add(h.uid)
    occupants, candidates = defaultdict(list), {}
    for s in sites.values():
        if s.uid in hosts:
            options = [(hosts[s.uid], "on_building")]
            for i in index.query(s.g, predicate="covered_by"):
                h = queue[i]
                if h.uid != s.uid:
                    s.issues.add("nested_footprint")
                    options.append((h, "unit_inside"))
        elif s.role == "complex" and s.category == "leisure":
            # Golf courses contain completely unrelated residential islands.
            options = []
        else:
            near = {
                queue[i].uid
                for i in index.query(s.g, predicate="dwithin", distance=RADIUS)
            }
            if s.role != "device":
                for parcel in s.lot_ids:
                    near.update(property_hosts[parcel])
            options = []
            for uid in sorted(near):
                h = hosts[uid]
                kind = geometric_link(s, h)
                if kind in ("site_encloses", "nearby", "touches", "overlap"):
                    if h.t.get("building") in cat.PRIVATE_HOMES | {
                        "garage",
                        "garages",
                        "shed",
                    }:
                        continue
                    if kind == "nearby" and s.role == "complex":
                        continue
                    if kind == "nearby" and s.g.distance(h.g) > RADIUS:
                        kind = "same_lot"
                options.append((h, kind))
        link(s, hosts, options)
        if s.building_id:
            occupants[s.building_id].append(s)
            options = [
                (h, k)
                for h, k in options
                if h.uid == s.building_id or k not in ("nearby", "same_lot")
            ]
        elif s.role == "device":
            options = [(h, k) for h, k in options if k != "nearby"]
        candidates[s.uid] = [(h.uid, k) for h, k in options]
        if not s.building_id:
            if s.status:
                s.scope = "inactive"
            for h, _ in options:
                if same_identity(s, h):
                    s.issues.add("matching_label_candidate")
                if same_address(s, h):
                    s.issues.add("matching_address_candidate")
    for s in sites.values():
        assess(s, hosts.get(s.building_id), occupants.get(s.building_id, ()), lots)
    return occupants, candidates
