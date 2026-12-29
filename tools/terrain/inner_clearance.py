"""Whole-roof clearance and residential context for the original seven sheets."""
import numpy as np
import shapely as sh

from . import east_clearance as clear, inner_mask, lots

EXTRA = (
    ("landuse", "cemetery"), ("landuse", "recreation_ground"), ("leisure", "park"),
    ("leisure", "golf_course"), ("leisure", "pitch"), ("leisure", "stadium"),
    ("leisure", "sports_centre"), ("amenity", "grave_yard"), ("amenity", "college"),
    ("amenity", "university"), ("amenity", "bus_station"), ("amenity", "fire_station"),
    ("amenity", "police"), ("aeroway", "aerodrome"), ("aeroway", "apron"),
    ("natural", "water"), ("landuse", "construction"),
)
FLAGS = (("street", 1), ("curb", 2), ("structure", 4), ("water", 8),
         ("plant_or_shade", 16), ("lamp", 32), ("protected_zone", 128))


def scope(shapes):
    x, y, u, v = sh.bounds(shapes).T
    l, t, r, b = lots.OLD
    size = sh.area(shapes)
    ok = (x >= l + 2) & (u <= r - 2) & (y >= t + 14) & (v < b - 2)
    ok &= (u - x < 200) & (v - y < 160) & (size >= 4.5) & (size < 5200)
    return ok & (sh.get_type_id(shapes) == 3) & (sh.get_num_interior_rings(shapes) == 0) & sh.is_valid(shapes)


def outside_artwork(shapes):
    """Leave the complete illustrated view, its wings and the east join intact."""
    x, y, u, v = sh.bounds(shapes).T
    strip = (x < 1380 - lots.LEFT) & (u >= -99 - lots.LEFT) & (y < 846 - lots.TOP) & (v >= -lots.TOP)
    edge = (u > clear.X - 2) & (y < clear.BOTTOM + 14)
    return ~strip & (~edge | clear.in_scope(shapes))


def plates(shapes):
    x, y = (sh.get_coordinates(sh.centroid(shapes)) + [lots.LEFT, lots.TOP]).T
    out = np.full(len(x), -1, "i1")
    for i, (_, l, t, w, h) in enumerate(inner_mask.SHEETS):
        ids = (x >= l) & (x < l + w) & (y >= t) & (y < t + h)
        out[ids] = i
    if np.any(out < 0):
        raise ValueError("Outside original city")
    return out


def sample(grid, x, y):
    u, v = x - lots.OLD[0], y - lots.OLD[1]
    if np.any((u < 0) | (v < 0) | (u >= grid.shape[1]) | (v >= grid.shape[0])):
        raise ValueError("Outside the foreground mask")
    return grid[v, u]


def base(shapes, solar, relief):
    """Count ground samples with no caster and a 2021 built-land vote."""
    for start in range(0, len(shapes), 9000):
        batch = shapes[start:start + 9000]
        k, y, x, end = lots.spans(*sh.get_coordinates(batch, return_index=True))
        row, u, v = lots.unpack(y, x, end)
        owner = k[row]
        ground = sample(solar, u, v)
        built = (relief[(v // 2 + 1) * 8195 + u // 4 + 1, 2] & 15) == 4
        yield tuple(np.bincount(i, minlength=len(batch)) for i in (owner, owner[ground], owner[built]))


def occupancy(prior):
    """Reserve complete previous raised bodies, including casts over a join."""
    l, t, r, b = lots.OLD
    occupied = np.zeros((b - t, r - l), bool)
    for raw in prior:
        x, y, w, h = clear.spans(raw)
        ok = (x + w > l) & (x < r) & (y >= t) & (y - (h.astype("i4") + 1) // 3 < b)
        selected = np.flatnonzero(ok)
        body = clear.columns(selected, x[ok], y[ok], w[ok], h[ok])
        inside = (body.x >= l) & (body.x < r) & (body.y >= t) & (body.y < b)
        occupied[body.y[inside] - t, body.x[inside] - l] = True
    return occupied


def obstructions(body, n, mask, solar, earlier=None):
    def hit(mark):
        return np.bincount(body.owner[mark], minlength=n) != 0

    flags = sample(mask, body.x, body.y)
    yield "solar", hit(~sample(solar, body.x, body.y))
    for name, bit in FLAGS:
        yield name, hit((flags & bit) != 0)
    if earlier is not None:
        yield "prior_body", hit(sample(earlier, body.x, body.y))


def local_street(tags):
    from .. import valley_streets
    road = tags.get("highway")
    return valley_streets.exposed(tags) and (
        road in ("residential", "living_street", "unclassified") or
        (road == "service" and not tags.get("service")))


def context(pbf, shapes):
    """Residential center, no conflicting polygon, a nearby physical street."""
    from . import circuits, rim_clearance
    streets = circuits.streets
    homes, other, local = [], [], []
    for way in streets.ways(pbf, circuits.HOME + circuits.VETO + EXTRA):
        tags = way.tags
        if tags.get("highway") is None:
            polygon = circuits.ring(way)
            if polygon is not None:
                veto = any(tags.get(k) == v for k, v in circuits.VETO + EXTRA)
                (other if veto else homes).append(polygon)
        elif local_street(tags) and len(way.nodes) >= 2 and all(n.location.valid() for n in way.nodes):
            xy = np.array([streets.base.xy(n) for n in way.nodes]) / streets.Q - [lots.LEFT, lots.TOP]
            x, y = xy.T
            l, t, r, b = lots.OLD
            if np.any((x >= l - 64) & (x <= r + 64) & (y >= t - 64) & (y <= b + 64)):
                local.append(sh.LineString(lots.ground(xy)))
    eligible = rim_clearance.residential(shapes, homes, other)
    points = sh.centroid(sh.transform(shapes, lots.ground))
    found = np.zeros(len(shapes), bool)
    pairs = sh.STRtree(local).query(points, predicate="dwithin", distance=60)
    found[pairs[0]] = True
    return eligible, found


def paths(city, streets, shapes, body, eligible):
    """Cull by a conservative envelope before the exact polygon and tap check."""
    boxes = sh.bounds(shapes).copy()
    boxes[:, 1] -= 14
    query = sh.STRtree(sh.transform(sh.box(*boxes.T), lots.ground))
    open_area = eligible.copy()
    for name, (features, radius) in clear.mapped(city, streets, region=True):
        pairs = query.query(features, predicate="dwithin", distance=radius + .25)
        near = np.zeros(len(shapes), bool)
        near[pairs[1]] = True
        near &= open_area
        if near.any():
            ids = np.unique(pairs[0])
            study = [(name, (features[ids], radius[ids]))]
            safe = clear.clear_paths(shapes, body, near, study)
            open_area[near & ~safe] = False
    return open_area
