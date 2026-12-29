"""Registered body and obstruction checks for the eastern VLB1 supplement."""
from dataclasses import dataclass

import numpy as np
import shapely as sh

from . import lots


# Positive positions are shared with lots.py. The eastern sheet is the only
# part of the original city in this study. Limit the outer extension too.
X, Y = 3357 - lots.LEFT, -1664 - lots.TOP
Z, END, BOTTOM = 4893 - lots.LEFT, 5632 - lots.LEFT, 1536 - lots.TOP
RECORDS = 32 + 10753 * 4


def in_scope(shapes):
    x, y, u, v = sh.bounds(shapes).T
    inside = (x >= X + 2) & (u <= Z - 2)
    outside = (x >= Z + 2) & (u < END)
    ok = (inside | outside) & (y >= Y + 14) & (v < BOTTOM - 2)
    ok &= (u - x < 200) & (v - y < 160)
    area = sh.area(shapes)
    ok &= (area >= 4.5) & (area < 5200)
    return ok & (sh.get_type_id(shapes) == 3) & (sh.get_num_interior_rings(shapes) == 0) & sh.is_valid(shapes)


def spans(data):
    index = np.frombuffer(data, "<u4", 10753, 32)
    tiles = np.repeat(np.arange(10752, dtype="i4"), np.diff(index).astype("i4"))
    rows = np.frombuffer(data, "u1", offset=RECORDS).reshape(-1, 8)
    x = tiles % 128 * 256 + rows[:, 0]
    y = tiles // 128 * 256 + rows[:, 1]
    return x, y, rows[:, 2], rows[:, 4]


@dataclass
class Body:
    owner: np.ndarray
    x: np.ndarray
    y: np.ndarray
    foot: np.ndarray

    def keys(self):
        return self.y * lots.WIDTH + self.x


def columns(owner, x, y, width, height):
    """Visit the foot, roof and *each* wall row exactly as lot_draw can."""
    spans, col, row = lots.unpack(y, x, x + width)
    count = 1 + (height[spans].astype("i4") + 1) // 3
    origin = np.repeat(np.arange(len(count), dtype="i4"), count)
    lift = np.arange(len(origin), dtype="i4") - (np.cumsum(count, dtype="i4") - count)[origin]
    return Body(owner[spans[origin]], col[origin], row[origin] - lift, lift == 0)


def encode(shapes, heights):
    """Use the original style, height model, directory and rasterization."""
    owner, y, x, end = lots.spans(*sh.get_coordinates(shapes, return_index=True))
    ok = np.bincount(owner, weights=end - x, minlength=len(shapes)) >= 4
    if not np.any(ok):
        raise ValueError("No resolved footprints")
    data = b"VLB1" + lots.encode(shapes[ok], heights[ok])[4:]
    use = ok[owner]
    tile = y // 256 * 128 + x // 256
    order = np.lexsort((x[use], y[use], tile[use]))
    positions = spans(data)
    for expected, actual in zip((x, y, end - x), positions):
        if not np.array_equal(expected[use][order], actual):
            raise ValueError("Footprints lost their span registration")
    labels = np.cumsum(ok, dtype="i4") - 1
    return ok, data, columns(labels[owner[use][order]], *positions)


def previous_keys(data):
    """Reserve the current heights and the old edition's maximum 11 m lift."""
    x, y, w, h = spans(data)
    use = (x + w > Z) & (x < END) & (y >= Y) & (y < BOTTOM + 14)
    body = columns(np.flatnonzero(use), x[use], y[use], w[use], np.maximum(11, h[use]))
    return np.unique(body.keys())


def open_sun(sun, x, y):
    # solar_band sets a bit only after four height and occlusion tests.
    u, v = x + lots.LEFT + 867, y + lots.TOP + 1664
    offset = 33 + 2 * ((v // 2) * 2880 + u // 2)
    return (sun[offset] & (1 << (u % 2 + 2 * (v % 2)))) != 0


def ground(body, n, mask, sun, previous, basin, relief):
    """Mark whole outlines. A failed upper tap cannot leave a cut roof."""
    x, y, owner = body.x, body.y, body.owner
    city = x < Z
    if (np.any(x < X + 2) or np.any(x >= END) or np.any((x >= Z - 2) & (x < Z + 2)) or
            np.any(y < Y) or np.any(y >= BOTTOM - 2) or np.any(y[body.foot] < Y + 14)):
        raise ValueError("Out-of-scope span")
    blocked = np.zeros(n, dtype=bool)
    old = mask[y[city] - Y, x[city] - X] != 0
    old |= ~open_sun(sun, x[city], y[city])
    blocked[owner[city][old]] = True
    kind, land = lots.surfaces(basin, relief, x, y)
    # A kind-4 glow can hide a tree. Preserve every indeterminate decoration.
    conflict = (kind >= 2) | (land == 7) | np.isin(body.keys(), previous)
    blocked[owner[~city & conflict]] = True
    total = np.bincount(owner[body.foot], minlength=n)
    votes = np.bincount(owner[body.foot & (land == 4)], minlength=n)
    return ~blocked, votes * 4 >= total


def conflict(shapes, prior):
    """Touching walls are allowed. Even slight positive area is a veto."""
    i, j = sh.STRtree(prior).query(shapes, predicate="intersects")
    hit = sh.area(sh.intersection(shapes[i], prior[j])) > 0
    blocked = np.zeros(len(shapes), dtype=bool)
    blocked[i[hit]] = True
    return blocked


def distinct(shapes, body, eligible, priority):
    """Keep disjoint polygons and disjoint raised samples in stable order."""
    order = np.argsort(body.owner, kind="stable")
    keys = body.keys()[order]
    index = np.r_[0, np.cumsum(np.bincount(body.owner, minlength=len(shapes)))]
    near = sh.STRtree(shapes)
    used = set()
    keep = np.zeros(len(shapes), dtype=bool)
    for i in np.argsort(-priority, kind="stable"):
        if not eligible[i]:
            continue
        coverage = keys[index[i]:index[i + 1]].tolist()
        if not used.isdisjoint(coverage):
            continue
        adjacent = near.query(shapes[i], predicate="intersects")
        seen = adjacent[keep[adjacent]]
        if len(seen) and np.any(sh.area(sh.intersection(shapes[i], shapes[seen])) > 0):
            continue
        keep[i] = True
        used.update(coverage)
    return keep


def roads(path, skip, region=False):
    data = path.read_bytes()
    idx = np.frombuffer(data, "<u4", 10753, skip + 32)
    tile = np.repeat(np.arange(10752), np.diff(idx))
    records = np.frombuffer(data, "<i2", len(tile) * 6, skip + RECORDS).reshape(-1, 6)
    points = records[:, :4].reshape(-1, 2, 2) / 64
    points[:, :, 0] += (tile % 128 * 256)[:, None]
    points[:, :, 1] += (tile // 128 * 256)[:, None]
    return lines(points, records[:, 4] / 20, region)


def lines(points, radius, region=False):
    if region:
        return sh.linestrings(lots.ground(points)), radius
    # All radii, including the VFO lane envelopes, are below 30 m.
    extent = [X - 32, Y - 32], [END + 32, BOTTOM + 32]
    hit = (points.max(axis=1) >= extent[0]) & (points.min(axis=1) <= extent[1])
    use = hit.all(axis=1)
    return sh.linestrings(lots.ground(points[use])), radius[use]


def routes(data, region=False):
    """VFO1. Include all lane transitions and even the covered sections."""
    routes = np.frombuffer(data, "<u4", 41663 * 8, 978556).reshape(-1, 8)
    knots = np.frombuffer(data, "<i4", 508639 * 4, 2311772).reshape(-1, 4)
    slots = np.frombuffer(data, "<i2", 173 * 8, 10494948).reshape(-1, 8)
    count = (routes[:, 5] & 65535).astype(int)
    starts = routes[:, 0].astype(int)
    if not np.array_equal(starts, np.cumsum(count) - count) or count.sum() != len(knots):
        raise ValueError("Unrecognized route directory")
    offsets = np.abs(slots[knots[:, 3] & 65535]).max(axis=1)
    # Take the largest through offset over the entire route, plus 3 m.
    reach = np.maximum.reduceat(offsets, starts) / 10 + 3
    use = np.ones(len(knots), dtype=bool)
    use[starts + count - 1] = False
    i = np.flatnonzero(use)
    xy = knots[:, :2] / 64 - [lots.LEFT, lots.TOP]
    return lines(np.stack((xy[i], xy[i + 1]), axis=1), np.repeat(reach, count - 1), region)


def lamps(data, detail):
    """Reserve the whole light pool, 13 m normally and 30 m at high masts."""
    cols, rows, x0, y0, offset, count = (
        (128, 84, 0, 0, 21572, 300) if detail else (44, 20, 39, 28, 1828, 7468))
    index = np.frombuffer(data, "<u2", cols * rows + 1, 64)
    tile = np.repeat(np.arange(cols * rows), np.diff(index))
    words = np.frombuffer(data, "<u4", count, offset)
    x = (tile % cols + x0) * 256 + words % 16384 / 64
    y = (tile // cols + y0) * 256 + words // 16384 % 16384 / 64
    radius = np.where(detail & (words >> 28 == 1), 30., 13.)
    return sh.points(lots.ground(np.column_stack((x, y)))), radius


def mapped(folder, streets, *, region=False):
    yield "VRD1", roads(folder / "mountain-roads.bin", 0, region)
    yield "VST1", roads(streets, 16, region)
    yield "VFO1", routes((folder / "mountain-traffic.bin").read_bytes(), region)
    yield "VLP1", lamps((folder / "mountain-lamps.bin").read_bytes(), False)
    yield "VXD1", lamps((folder / "mountain-details.bin").read_bytes(), True)


def clear_paths(shapes, body, eligible, survey):
    # A roof can overhang a different surface from its continuous footprint.
    # Check both, with the same quarter-metre reserve as the street survey.
    use = np.flatnonzero(eligible)
    plan = sh.STRtree(sh.transform(shapes[use], lots.ground))
    keep = np.flatnonzero(eligible[body.owner])
    keys = np.unique(body.keys()[keep])
    points = np.column_stack((keys % lots.WIDTH, keys // lots.WIDTH))
    walls = sh.STRtree(sh.points(lots.ground(points)))
    clear = eligible.copy()
    for name, (features, radius) in survey:
        _, polygons = plan.query(features, predicate="dwithin", distance=radius + .25)
        _, samples = walls.query(features, predicate="dwithin", distance=radius + .25)
        blocked = np.zeros(len(shapes), dtype=bool)
        blocked[use[polygons]] = True
        # A shared point can belong to multiple unselected candidates.
        if len(samples):
            blocked[body.owner[np.isin(body.keys(), keys[samples])]] = True
        clear &= ~blocked
        print(f"{name}: {len(np.unique(polygons))} polygons, "
              f"{len(np.unique(samples))} projected samples in conflict")
    return clear
