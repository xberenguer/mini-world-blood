"""Select connected service streets supported by mapped residential land.

The transient topology checks only physical continuity. No node reference,
access rule, land-use polygon or building attribute enters VST1.
"""
from collections import defaultdict, deque

import numpy as np
import shapely as sh

from .. import valley_streets as streets
from . import lots

base = streets.base
HOME = (("landuse", "residential"), ("residential", "trailer_park"))
VETO = (("landuse", "commercial"), ("landuse", "industrial"), ("landuse", "military"),
        ("landuse", "retail"), ("tourism", "caravan_site"), ("amenity", "parking"),
        ("amenity", "fuel"), ("amenity", "school"), ("amenity", "hospital"))
ACCESS = (None, "yes", "private", "destination", "permissive", "discouraged")


def service(t):
    if t.get("highway") != "service" or t.get("name", "").strip() or t.get("service"):
        return False
    if not streets.exposed(t) or t.get("layer", "0") != "0" or t.get("bridge", "no") != "no":
        return False
    if any(t.get(k) for k in ("parking", "amenity", "building", "ford")):
        return False
    return all(t.get(k) in ACCESS and not t.get(k + ":conditional")
               for k in ("access", "vehicle", "motor_vehicle", "motorcar"))


def ring(way):
    if not way.is_closed() or len(way.nodes) < 4:
        return None
    if not all(n.location.valid() for n in way.nodes):
        return None
    points = np.array([base.xy(n) for n in way.nodes]) / base.Q - [base.LEFT, base.TOP]
    polygon = sh.Polygon(lots.ground(points))
    return polygon if sh.is_valid(polygon) else None


def in_region(point):
    x, y = point
    return (base.LEFT * base.Q <= x <= (base.LEFT + lots.WIDTH) * base.Q and
            base.TOP * base.Q <= y <= (base.TOP + lots.HEIGHT) * base.Q)


def survey(pbf, registered):
    """Anchors must be the same OSM node and on the packed street grid."""
    known = set(map(tuple, registered[(registered[:, 5] >> 8) == 8, :4].reshape(-1, 2).tolist()))
    anchors, homes, blocked = set(), [], []
    links = {}
    keys = HOME + VETO + tuple(("highway", h) for h in base.HIGHWAYS)
    for w in streets.ways(pbf, keys):
        t = w.tags
        h = t.get("highway")
        if h is None:
            shape = ring(w)
            if shape is not None:
                (blocked if any(t.get(k) == v for k, v in VETO) else homes).append(shape)
        elif h in base.HIGHWAYS or (h in streets.TYPES and h != "service"):
            for n in w.nodes:
                if n.location.valid() and base.xy(n) in known:
                    anchors.add(n.ref)
        elif w.id not in base.PAVED_ENDS and service(t):
            dm, _, flags = streets.stroke(t)
            start, previous = None, None
            for n in w.nodes:
                end = base.xy(n) if n.location.valid() else None
                if (start and end and start != end and in_region(start) and in_region(end)
                        and not streets.interior(start, end)):
                    key = (previous, n.ref) if previous < n.ref else (n.ref, previous)
                    links.setdefault(key, (*start, *end, dm, flags))
                start, previous = end, n.ref
    return (np.asarray(list(links)), np.asarray(list(links.values())), anchors,
            np.asarray(homes, dtype=object), np.asarray(blocked, dtype=object))


def networks(links, anchors):
    """Strip dangling branches before finding loops or links between streets."""
    adjacent = defaultdict(set)
    for i, (a, b) in enumerate(links):
        adjacent[a].add(i)
        adjacent[b].add(i)
    leaves = deque(n for n, edges in adjacent.items() if len(edges) == 1 and n not in anchors)
    while leaves:
        node = leaves.popleft()
        if not adjacent[node]:
            continue
        edge = adjacent[node].pop()
        a, b = links[edge]
        other = b if node == a else a
        adjacent[other].remove(edge)
        if len(adjacent[other]) == 1 and other not in anchors:
            leaves.append(other)

    # Every surviving non-anchor has degree >= 2. A connected tree must
    # therefore have two distinct street anchors. A loop still needs one.
    seen = set()
    for root in adjacent:
        if root not in anchors or root in seen:
            continue
        group, pending = set(), [root]
        while pending:
            node = pending.pop()
            if node in seen:
                continue
            seen.add(node)
            for edge in adjacent[node]:
                group.add(edge)
                pending.extend(links[edge])
        if group:
            yield sorted(group)


def residential_length(lines, areas):
    """Actual metres in residential polygons. Count overlapping rings once."""
    total = sh.length(lines)
    covered = np.zeros(len(lines))
    i, j = sh.STRtree(areas).query(lines, predicate="intersects")
    inside = i[sh.covered_by(lines[i], areas[j])]
    covered[inside] = total[inside]
    partial = defaultdict(list)
    for a, b in zip(i, j):
        if not covered[a]:
            partial[a].append(b)
    for a, ids in partial.items():
        mask = sh.union_all(areas[sorted(ids)])
        covered[a] = sh.length(sh.intersection(lines[a], mask))
    return covered


def supported(links, anchors, lines, homes, centres, existing):
    """Count distinct, newly close footprints along the sides of a road."""
    residential = residential_length(lines, homes)
    lengths = sh.length(lines)
    front = defaultdict(set)
    i, j = sh.STRtree(centres).query(lines, predicate="dwithin", distance=50)
    # Ignore proximity to end caps and to short links between roads that
    # already come within the same distance of a building.
    ids = np.unique(j)
    new = np.zeros(len(centres), bool)
    nearest = sh.STRtree(existing).nearest(centres[ids])
    new[ids] = sh.distance(centres[ids], existing[nearest]) > 50
    t = sh.line_locate_point(lines[i], centres[j], normalized=True)
    keep = new[j] & (t > 0) & (t < 1)
    for a, b in zip(i[keep], j[keep]):
        front[a].add(b)
    use = np.zeros(len(lines), bool)
    for group in networks(links, anchors):
        if residential[group].sum() < .80 * lengths[group].sum():
            continue
        if len(set().union(*(front[k] for k in group))) >= 4:
            use[group] = True
    return use


def select(inputs, buildings, existing, geometry, clearance):
    links, rows, anchors, homes, blocked = inputs
    lines = geometry(rows)
    clear = np.ones(len(rows), bool)
    obstacles = sh.STRtree(blocked)
    clear[obstacles.query(lines, predicate="intersects")[0]] = False
    # Reject whole edges before pruning. Fresh cuts would leave unsupported
    # ends in a network whose only evidence is continuous mapped geometry.
    conflicts = sh.STRtree(buildings).query(lines, predicate="dwithin",
                                           distance=rows[:, 4]/20 + clearance + .05)
    clear[conflicts[0]] = False
    boundary = sh.difference(sh.box(0, 0, lots.WIDTH, lots.HEIGHT), sh.box(*lots.OLD))
    clear &= sh.covered_by(lines, sh.transform(boundary, lots.ground))
    centres = sh.centroid(buildings)
    ids = np.unique(sh.STRtree(homes).query(centres, predicate="within")[0])
    blocked_ids = obstacles.query(centres, predicate="intersects")[0]
    frontage = centres[np.setdiff1d(ids, blocked_ids)]
    mask = supported(links[clear], anchors, lines[clear], homes, frontage, existing)
    print(f"{mask.sum():,} service edges in {sum(1 for _ in networks(links[clear][mask], anchors))} "
          "residential networks")
    return rows[clear][mask]
