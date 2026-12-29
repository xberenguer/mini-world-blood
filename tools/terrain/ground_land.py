"""Ground protection from footprint geometry and surveyed land designations."""
import numpy as np
import shapely as sh
from scipy.ndimage import maximum_filter

from . import check_inner_blocks as homes, inner_mask as m, lots


SHAPE = (m.HEIGHT, m.WIDTH)
PROTECTED = 1
DEVELOPED = 2
# Positive observation only. An absent land-use polygon says nothing about
# vacancy, access, ownership, or whether a pictured surface is parking.
HARD = {
    "landuse": "grass meadow orchard farmland forest recreation_ground village_green garages "
               "cemetery military railway basin reservoir religious",
    "natural": "wood grassland tree_row water wetland",
    "leisure": "garden park playground pitch golf_course nature_reserve stadium sports_centre "
               "swimming_pool track",
    "landcover": "grass trees",
    "golf": "fairway green rough tee",
    "amenity": "parking parking_space fuel school hospital kindergarten college university "
               "grave_yard place_of_worship bus_station fire_station police",
    "parking": "surface multi-storey underground",
    "aeroway": "runway taxiway aerodrome apron helipad",
    "waterway": "canal drain ditch stream river",
    "surface": "asphalt concrete paving_stones concrete:plates paved bricks sett",
}
BUILT = {"landuse": "residential commercial retail industrial", "residential": "trailer_park"}


def pairs(categories):
    return {(k, item) for k, items in categories.items() for item in items.split()}


def in_map(polygons):
    l, t, r, b = lots.OLD
    x, y, u, v = sh.bounds(polygons).T
    return (u >= l - 1) & (v >= t - 1) & (x < r) & (y < b)


def centers(shapes):
    """Fill every exterior. A courtyard inside a large roof is also protected."""
    xy, owners = sh.get_coordinates(shapes, return_index=True)
    if not len(xy):
        return np.empty(0, "i4"), np.empty(0, "i4")
    _, y, x, end = lots.spans(xy, owners)
    _, u, v = lots.unpack(y, x, end)
    return u - lots.OLD[0], v - lots.OLD[1]


def mark(grid, u, v, value):
    ok = (u >= 0) & (u < grid.shape[1]) & (v >= 0) & (v < grid.shape[0])
    grid[v[ok], u[ok]] |= value


def perimeter(grid, rings, value):
    """Also catch thin or corner-only intersections with a unit sample square.

    Every edge point is within 0.45 of a densified vertex. If a unit square
    touches the edge, its center must be within 0.95 of one of these vertices
    along both axes. Mark all four incident integer positions conservatively.
    """
    points = sh.get_coordinates(sh.segmentize(rings, .9))
    u, v = np.floor(points - lots.OLD[:2]).astype("i4").T
    for dx, dy in ((0, 0), (0, 1), (1, 0), (1, 1)):
        mark(grid, u + dx, v + dy, value)


def add(grid, shapes, value, edge=None):
    rings = sh.get_exterior_ring(sh.get_parts(shapes))
    mark(grid, *centers(rings), value)
    perimeter(grid if edge is None else edge, rings, value)


def land(pbf):
    """Use the edition's PBF way polygons only. Keep anonymous flags in memory."""
    import osmium
    from . import east_mask
    lots.checked(pbf, *east_mask.PBF[1:])
    zones = np.zeros(SHAPE, "u1")
    hard, built = pairs(HARD), pairs(BUILT)
    keys = sorted({k for k, _ in hard | built} | {"building", "building:part"})
    ways = osmium.FileProcessor(pbf, osmium.osm.NODE | osmium.osm.WAY,
                                thread_pool=osmium.io.ThreadPool(1))
    ways.with_locations("sparse_mem_array").with_filter(osmium.filter.EntityFilter(osmium.osm.WAY))
    ways.with_filter(osmium.filter.KeyFilter(*keys))
    pending = {PROTECTED: [], DEVELOPED: []}
    for way in ways:
        if not way.is_closed() or len(way.nodes) < 4:
            continue
        tags = {(p.k, p.v) for p in way.tags if p.k in keys}
        roof = any(k in ("building", "building:part") and v != "no" for k, v in tags)
        value = PROTECTED if roof or tags & hard else DEVELOPED if tags & built else 0
        if not value or not all(n.location.valid() for n in way.nodes):
            continue
        points = lots.project(np.array([(n.lon, n.lat) for n in way.nodes]))
        low, high = points.min(axis=0), points.max(axis=0)
        if np.any(high < np.subtract(lots.OLD[:2], 1)) or np.any(low >= lots.OLD[2:]):
            continue
        polygon = sh.Polygon(points)
        if not sh.is_valid(polygon):
            # A malformed area gives no support. Keep its immediate bounds clear.
            polygon = sh.box(*low, *high)
            value = PROTECTED
        if sh.area(polygon) > 200000:
            l, t, r, b = lots.OLD
            polygon = polygon.intersection(sh.box(l - 3, t - 3, r + 3, b + 3))
        pending[value].append(polygon)
        if len(pending[value]) >= 256:
            add(zones, pending[value], value)
            pending[value].clear()
    for value, polygons in pending.items():
        if polygons:
            add(zones, polygons, value)
    return zones


def buildings(ranges):
    from . import outer_source
    for table in outer_source.groups(ranges):
        rings = sh.from_wkb(table["geometry"].to_numpy(zero_copy_only=False))
        polygons = sh.transform(rings, lots.project)
        yield polygons[in_map(polygons)]


def protect(zones, blocks, ranges):
    """Reserve VIB1 bodies and all Overture geometry, even unrendered buildings."""
    body = np.zeros_like(zones)
    for _, x, y, row in homes.spans(blocks):
        top = homes.bounds(x, y, row)
        body[top - m.TOP:y + 1 - m.TOP, x - m.LEFT:x + row[2] - m.LEFT] = PROTECTED
    if np.count_nonzero(body) != homes.PROJECTED:
        raise ValueError("Incomplete city house coverage")
    count = 0
    for polygons in buildings(ranges):
        count += len(polygons)
        for start in range(0, len(polygons), 1024):
            add(body, polygons[start:start + 1024], PROTECTED, zones)
    if count != 313137:
        raise ValueError("Unexpected Overture inventory")
    zones |= maximum_filter(body, size=3)


def verify(ranges, pack):
    """Independent closed unit squares versus continuous Overture geometry."""
    from . import check_ground as check
    data = check.pins.read(pack, check.EDITION)
    grid = np.frombuffer(check.inspect(data), "u1")
    index = np.flatnonzero(grid).astype("i4")
    first = np.flatnonzero(np.r_[True, (np.diff(index) != 1) | (index[1:] % m.WIDTH == 0)])
    width = np.diff(np.r_[first, len(index)])
    y, x = np.divmod(index[first], m.WIDTH)
    x += lots.OLD[0]
    y += lots.OLD[1]
    # Adjacent closed sample squares exactly fill this one-row rectangle.
    tree = sh.STRtree(sh.box(x - .5, y - .5, x + width - .5, y + .5))
    count = 0
    for batch in buildings(ranges):
        count += len(batch)
        if tree.query(batch, predicate="intersects").size:
            raise ValueError("Ground sample touches building geometry")
    if count != 313137:
        raise ValueError("Missing Overture geometry")
    print("No intersections", len(index), "sample squares and", count, "building geometries")


if __name__ == "__main__":
    import argparse
    from pathlib import Path
    parser = argparse.ArgumentParser(description=verify.__doc__)
    parser.add_argument("ranges", type=Path)
    parser.add_argument("pack", type=Path)
    verify(**vars(parser.parse_args()))
