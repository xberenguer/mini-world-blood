"""Keep the original VIB1, all street samples and real vegetation clear."""
import numpy as np
import shapely as sh

from . import check_inner_gaps as check, ground_land, inner_clearance as survey
from . import inner_mask, lots


def trees(pbf):
    """Supplement the landscape replay with mapped trees, shrubs and hedges."""
    import osmium
    nodes, lines = [], []
    items = osmium.FileProcessor(pbf, osmium.osm.NODE | osmium.osm.WAY,
                                 thread_pool=osmium.io.ThreadPool(1))
    items.with_locations("sparse_mem_array")
    items.with_filter(osmium.filter.KeyFilter("natural", "barrier", "landcover"))
    for item in items:
        tags = item.tags
        if (tags.get("natural") not in ("tree", "tree_row", "wood", "shrub", "scrub", "hedge") and
                tags.get("barrier") not in ("tree_row", "hedge", "hedge_bank") and
                tags.get("landcover") not in ("trees", "shrubs")):
            continue
        if isinstance(item, osmium.osm.Node) and item.location.valid():
            nodes.append((item.lon, item.lat))
        elif isinstance(item, osmium.osm.Way) and len(item.nodes) >= 2:
            if all(n.location.valid() for n in item.nodes):
                xy = np.array([(n.lon, n.lat) for n in item.nodes])
                lines.append(sh.LineString(lots.ground(lots.project(xy))))
    if not nodes or not lines:
        raise ValueError("Expected mapped vegetation")
    points = sh.points(lots.ground(lots.project(np.array(nodes))))
    return sh.STRtree(np.r_[points, lines])


def landscape(pbf, shapes, body):
    """Check roofs and raised bodies against protected land and a 3 m tree buffer."""
    n = len(shapes)
    tags = ground_land.land(pbf)
    blocked = (survey.sample(tags, body.x, body.y) & ground_land.PROTECTED) != 0
    yield "landmark", np.bincount(body.owner[blocked], minlength=n) > 0
    del tags
    index = trees(pbf)
    i, _ = index.query(sh.transform(shapes, lots.ground), predicate="dwithin", distance=3)
    protected = np.bincount(i, minlength=n) > 0
    points = sh.points(lots.ground(np.column_stack((body.x, body.y))))
    j, _ = index.query(points, predicate="dwithin", distance=3)
    yield "tree", protected | (np.bincount(body.owner[j], minlength=n) > 0)


def materials(pavement, ground):
    """Reserve entire occupied pavement and soil runs, plus registration sites."""
    roads = check.roads
    earth = check.ground
    street = roads.inspect(check.pins.read(pavement, roads.EDITION))
    surface = earth.inspect(check.pins.read(ground, earth.EDITION), pavement=street)
    dims = (inner_mask.HEIGHT, inner_mask.WIDTH)
    yield "pavement", np.frombuffer(street, "u1").reshape(dims)
    yield "ground", np.frombuffer(surface, "u1").reshape(dims)
    protected = np.zeros(dims, bool)
    for l, t, r, b in earth.RESERVED:
        protected[t - roads.TOP:b - roads.TOP, l - roads.LEFT:r - roads.LEFT] = True
    yield "reserved", protected


def contacts(n, body, shade, mask):
    """Count each sample only once, even under consecutive walls of one house."""
    key = body.owner.astype("i8") * (1 << 30) + body.keys()
    take = np.unique(key, return_index=True)[1]
    owners = body.owner[take]
    x, y = body.x[take], body.y[take]
    values = survey.sample(shade, x, y)
    if np.any((values > 0) != ((survey.sample(mask, x, y) & 16) != 0)):
        raise ValueError("Shade disagrees with the original landscape")
    points = np.bincount(owners, minlength=n)
    changed = np.bincount(owners, weights=values, minlength=n).astype("i4")
    if np.any(points == 0):
        raise ValueError("Empty projection")
    # Every non-shadow alteration contributes 255, independently vetoing
    # the building. Up to 12 shadow subpixels and 1/8 of its area may touch.
    return changed, (changed > 12) | (2 * changed > points)
