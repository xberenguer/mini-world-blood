"""Centennial Center, the west anchors, garden centre and east shopping rows.

Use centennial.json and the sibling districts/Centennial-{osm.jsonl.gz,
rgb.png,nir.png} during authoring. The numeric inputs are private.
© OpenStreetMap contributors, ODbL. USDA NAIP 126286 and 126283, 1 June 2024. No sign copy,
assumed merchandise, parked vehicles, new lights or baked solar shading.
"""

import gzip
import hashlib
import json

import numpy as np
import shapely as sh
from PIL import Image
from scipy import ndimage as nd
from scipy.spatial import cKDTree

from .centennial import DIGEST, ORIGIN, _local
from .freight import _finish
from .layers import STAMP, cells, city, paint, project, tile

PINS = {
    "osm.jsonl.gz": "efe6159fbf52c124a247b09ba87b5db1eeff27eab7a89d0c8a1396dbfbe1bd8f",
    "rgb.png": "6d202bf1af4a8faa15b36d0877cd5cfeb4f678fd25445a5e9286487ab5674bf2",
    "nir.png": "737f79f898b762ec2854f6d98c938eb0ee03e5026504103405dac0f0becd95cc",
}
MALL = 589551172
DEPOT = 973292507
GARDEN = 1254217001
WALMART = 689792410
SAMS = 689792406


def _project(p):
    return project(sh.transform(p, lambda xy: xy + ORIGIN))


def _sources(root):
    raw = (root / "centennial.json").read_bytes()
    if hashlib.sha256(raw).hexdigest() != DIGEST:
        raise ValueError("Unregistered Centennial measurements")
    trace = json.loads(raw)
    if trace["stamp"] != STAMP:
        raise ValueError("Changed Centennial survey")
    district = root.parent / "districts"
    if not district.is_dir():
        district = root / "inputs" if (root / "inputs").is_dir() else root
    files = {k: district / ("Centennial-" + k) for k in PINS}
    for name, path in files.items():
        with path.open("rb") as stream:
            if hashlib.file_digest(stream, "sha256").hexdigest() != PINS[name]:
                raise ValueError(f"Changed Centennial source {name}")
    with gzip.open(files["osm.jsonl.gz"], "rt") as stream:
        ways = {
            k: (tags, np.asarray(points) - ORIGIN)
            for k, _, tags, points in map(json.loads, stream)
        }
    return trace, ways, files


def _layout(trace, ways):
    lot = sh.Polygon(ways[MALL][1])
    sh.prepare(lot)
    # Retain the full station parcels, the charger and the southeast basin.
    excluded = [
        sh.Polygon(ways[k][1]).buffer(d)
        for k, d in [
            (973292454, 8),
            (973292476, 26),
            (973292474, 12),
            (1552120432, 6),
            (903967625, 2),
        ]
    ]
    drives, aisles = [], []
    plans = {}
    for k, (tags, points) in ways.items():
        if "highway" in tags:
            road = sh.LineString(points)
            if not sh.dwithin(road, lot, 20):
                continue
            kind = tags["highway"]
            if kind == "service":
                (aisles if tags.get("service") == "parking_aisle" else drives).append(
                    road
                )
            else:
                width = {
                    "footway": 1.9,
                    "cycleway": 2.9,
                    "residential": 6.7,
                    "unclassified": 6.7,
                    "secondary_link": 6.2,
                }.get(kind, 13.5)
                excluded.append(road.buffer(width))
        if (
            "building" in tags
            and len(points) >= 4
            and np.array_equal(points[0], points[-1])
        ):
            plan = sh.Polygon(points)
            if plan.is_valid and lot.covers(plan.centroid):
                plans[k] = plan
    # Two measured southern roofs extend beyond the edge of the 90 cm sheet.
    anchors = {a["way"]: a for a in trace["roofs"]}
    for k, row in anchors.items():
        plans.setdefault(k, sh.Polygon(row["outline"]))
    for k, radius, points in trace["corridors"]:
        if k not in ways:
            excluded.append(sh.LineString(points).buffer(radius))
    outer = sh.union_all(excluded)
    paths = [
        sh.union_all(lines).buffer(width)
        for lines, width in ((aisles, 2.85), (drives, 3.75))
    ]
    return lot, outer, paths, plans, anchors


# Crop metres relative to (655000,4015000) in UTM zone 11N (EPSG:32611).
# Pixel corner (820,1080) on the 3200 x 2720 survey. South edge is -360 m.
LEFT, TOP, STEP = -156.0, 1116.0, 0.9


class _Evidence:
    def __init__(self, files):
        def crop(name):
            with Image.open(files[name]) as image:
                return np.asarray(image.crop((820, 1080, 2920, 2720)))

        self.rgb = crop("rgb.png")
        ir = crop("nir.png").astype("i2")
        r = self.rgb[:, :, 0].astype("i2")
        b = self.rgb[:, :, 2].astype("i2")
        # Classify coherent patches. Discard the individual source brightness,
        # isolated bright and dark specks, and the direction of any cast.
        live = (ir > 61) & ((ir - r) > 0.17 * (ir + r + 1)) & (r < 154)
        self.leaf = nd.uniform_filter(live.astype("f4"), 3) > 0.39
        pavement = (r > 39) & (r < 143) & (b - r > -17) & (abs(r - b) < 35) & ~live
        self.paved = nd.uniform_filter(pavement.astype("f4"), 9) > 0.43
        warm = (r > 108) & (r - b > 23) & ~live
        self.gravel = nd.uniform_filter(warm.astype("f4"), 5) > 0.53
        self.ir = ir

    def sample(self, e, n):
        i = np.floor((e - LEFT) / STEP).astype(int)
        j = np.floor((TOP - n) / STEP).astype(int)
        ny, nx = self.ir.shape
        ok = (i >= 0) & (i < nx) & (j >= 0) & (j < ny)
        i, j = np.clip(i, 0, nx - 1), np.clip(j, 0, ny - 1)
        return ok, ok & self.paved[j, i], ok & self.leaf[j, i], ok & self.gravel[j, i]

    def roof(self, g, anchor):
        if anchor:
            return np.array(anchor["membrane"]), np.array(anchor["fittings"])
        x, y, right, high = g.bounds
        if y < TOP - self.ir.shape[0] * STEP + 1:
            return None
        j, i = np.mgrid[
            int((TOP - high) / STEP) : int((TOP - y) / STEP) + 1,
            int((x - LEFT) / STEP) : int((right - LEFT) / STEP) + 1,
        ]
        e = LEFT + (i + 0.5) * STEP
        n = TOP - (j + 0.5) * STEP
        inside = sh.contains_xy(g.buffer(-2.4), e, n)
        if inside.sum() < 40:
            return None
        rgb = self.rgb[j, i].astype(float)
        ir = self.ir[j, i]
        base = np.median(rgb[inside], axis=0)
        tone = np.clip(base * [0.86, 0.85, 0.84] + [13, 11, 9], 105, 227)
        fittings = []
        dark = (
            inside
            & (rgb.mean(2) < base.mean() - 18)
            & (ir < np.median(ir[inside]) - 14)
        )
        labels, _ = nd.label(dark, np.ones((3, 3)))
        for idx, area in enumerate(nd.find_objects(labels), 1):
            q = labels[area] == idx
            if 3 <= q.sum() <= 60 and max(q.shape) <= 11:
                fittings.append(
                    (
                        e[area][q].mean(),
                        n[area][q].mean(),
                        0.45 * q.shape[1],
                        0.45 * q.shape[0],
                        int(q.sum() > 11),
                    )
                )
        return tone, np.array(fittings)


class _Field:
    def __init__(self, lot, outer, survey):
        parcel = _project(lot)
        self.x, self.y, _ = cells(parcel)
        x, y = self.x, self.y
        self.survey = survey
        self.town = core = city(x, y)
        self.kind = np.zeros(len(x), int)
        self.kind[~core], _ = _finish(survey, x[~core], y[~core])
        self.rise = survey.rise(x, y)
        # In the MWLW west extension read the matching SUN1 ground aperture.
        u = x[core] + 6243
        v = y[core] + 1664
        west = survey.west[1]
        aperture = west[33 + 6 * 2688 * 4864 + 2 * (v // 2 * 1344 + u // 2)]
        self.open = np.isin(self.kind, [0, 1, 4])
        self.open[core] = (aperture & (1 << (u % 2 + 2 * (v % 2)))) != 0
        guard = _project(outer)
        sh.prepare(guard)
        boxes = sh.box(x - 0.5, y - 0.5, x + 0.5, y + 0.5)
        self.allowed = sh.covers(parcel, boxes) & sh.disjoint(guard, boxes)
        self.target = np.zeros((len(x), 3))
        self.alpha = np.zeros(len(x), int)
        self.height = np.zeros(len(x), int)
        self.score = np.zeros(len(x), int)
        self.owner = np.zeros(len(x), int)

    def preserve(self, layer):
        # Existing bespoke night colours (including the quiet planted
        # islands) and incompatible raised receivers win. Restrict work to
        # our tiles, even when the caller has loaded the whole valley.
        keys = tile(self.x, self.y) * 65536 + self.y % 256 * 256 + self.x % 256
        order = np.argsort(keys)
        sorted_keys = keys[order]
        for sheet in layer.parts:
            for part in sheet:
                for offset in range(0, len(part), 131072):
                    chunk = part[offset : offset + 131072]
                    k = chunk["key"]
                    prior = chunk[(k >= sorted_keys[0]) & (k <= sorted_keys[-1])]
                    if not len(prior):
                        continue
                    ix = order[np.searchsorted(sorted_keys, prior["key"])]
                    night = prior["night"]
                    old = (night >> 24) & 127
                    protect = ((night & 0xFFFFFF) != 0) | (
                        (old > 0) & (old != self.height[ix])
                    )
                    self.allowed[ix[protect & (keys[ix] == prior["key"])]] = False

    def write(self, layer):
        use = (self.alpha > 0) & self.allowed
        # Zero night is the VPR1 daylight-only path on BOTH plates. This
        # also avoids placing native lamp samples on a different wide tap.
        return layer.add(
            self.x[use],
            self.y[use],
            paint(self.target[use]),
            0,
            self.alpha[use],
            self.height[use],
        )


def _inside(e, n, a, b, c, d):
    return (e > a) & (e < c) & (n > b) & (n < d)


# Circular and faceted blue caps in the crescent shops. Centre, extent and
# orientation measured separately. Keep each within its own outline.
CAPS = {
    973292500: [(451.4, 220.9, 5.6, 0, False)],
    973292461: [(688, 563.4, 5.4, -0.64, False)],
    973292471: [(526.6, 378, 7.6, 0, True)],
    973292498: [(555.5, 389, 7.9, 0, True), (599, 405, 6.6, -0.36, False)],
    973292496: [(611, 352, 7.2, 0.62, False)],
    973292495: [(701, 383, 6.7, -0.16, False)],
    973292457: [(610, 493, 6.8, 0, True)],
    973292463: [(670, 446, 6.1, 0, False)],
}


def _special(way, e, n, day):
    for x, y, r, bearing, round_cap in CAPS.get(way, ()):
        a, b = np.cos(bearing), np.sin(bearing)
        u = (e - x) * a + (n - y) * b
        v = (n - y) * a - (e - x) * b
        d = np.hypot(u, v) if round_cap else np.maximum(abs(u), abs(v))
        day[d < r + 1.25] = [178, 165, 141]
        cap = d <= r
        day[cap] = [118, 158, 177] if way != 973292463 else [186, 92, 72]
        if round_cap:
            if way != 973292471:
                day[cap] = [175, 189, 182]
            day[cap & (d < r * 0.74)] += 11
        else:
            day[cap & (abs(u) > abs(v))] += 15
    if way == DEPOT:
        u = e + 0.021 * (n - 252)
        cap = (u > 686.7) & (u < 710.8) & (n > 251.7)
        day[cap] = [103, 137, 130]
        for x in [689.6, 692.5, 705.1, 708.4]:
            day[cap & (abs(u - x) < 0.77)] = [219, 213, 172]
        day[_inside(e, n, 719, 252, 765, 256)] = [121, 146, 145]
        day[_inside(e, n, 771, 253, 793, 258)] = [208, 209, 201]
    elif way == GARDEN:
        u = e + 0.024 * (n - 198)
        bar = np.where(n > 245, e, n)
        day[:] = [99, 135, 125]
        day[((bar - 198) % 3.6) < 1.1] = [202, 206, 170]
        day[(u < 808) | (n > 252.2)] = [174, 183, 157]
    elif way == WALMART:
        cap = _inside(e, n, 343, 344, 364, 369)
        day[cap] = [183, 197, 184]
        day[cap & (((n - 344) % 6) < 1.2)] = [219, 221, 197]
        day[(e > 356) & ((abs(n - 503) < 6.5) | (abs(n - 430) < 11))] = [198, 203, 197]
    elif way == SAMS:
        day[(e > 344) & (n < 622)] = [200, 202, 199]
    elif way == 973292505:
        day[(n > 243.1) & (e < 628)] = [119, 159, 177]
    elif way == 467627202:
        # Three transverse breaks across the long eastern retail hall.
        for seam in (1340, 1405, 1448):
            day[abs(e - seam) < 1.2] = [132, 139, 138]
        day[_inside(e, n, 1342, -113, 1403, -108)] = [141, 151, 147]


def _building(field, way, plan, observation, h):
    g = _project(plan)
    sh.prepare(g)
    a, b, c, d = g.bounds
    index = np.flatnonzero(
        _inside(field.x, field.y, a - 1, b - h / 2 - 1, c + 1, d + 1) & field.allowed
    )
    if not len(index):
        return 0
    x, y = field.x[index], field.y[index]
    px = x[:, None] + [-0.25, 0.25, -0.25, 0.25]
    py = y[:, None] + [-0.25, -0.25, 0.25, 0.25]
    top = sh.contains_xy(g, px, py + h / 2)
    base = field.survey.rise(x, y + h // 2) == h
    if h % 2:
        base |= field.survey.rise(x, y + (h + 1) // 2) == h
    top &= base[:, None]
    # Walk the real stepped silhouette down to its nearest return. Adjacent
    # tenants can have different heights. Keep the upper face at shared edges.
    z = np.full(px.shape, h / 2)
    seen = top.copy()
    for step in range(h - 1, -1, -1):
        side = (
            (~seen)
            & (field.rise[index, None] == h)
            & sh.contains_xy(g, px, py + step * 0.5)
        )
        seen |= side
        z[side] = step * 0.5
    count = seen.sum(1)
    score = 16 * top.sum(1) + count + h
    keep = (count >= 2) & (score > field.score[index])
    keep &= np.where(field.town[index], ~field.open[index], field.kind[index] == 3)
    if not keep.any():
        return 0
    e, n = _local(px[top], (py + z)[top])
    plate, fittings = observation
    day = np.broadcast_to(plate, (len(e), 3)).astype(float).copy()
    # Broad light roofs share a finish, never the arrangement of the caps.
    if way in (WALMART, SAMS, DEPOT):
        day += [9, 13, 15]
    inset = sh.contains_xy(plan.buffer(-1.45), e, n)
    day[~inset] *= 0.79
    if len(fittings):
        _, near = cKDTree(fittings[:, :2]).query(np.column_stack((e, n)))
        u, v, w, r, large = fittings[near].T
        dist = np.maximum(
            abs(e - u) / np.clip(w * 1.12, 1.14, 4),
            abs(n - v) / np.clip(r * 1.12, 1.14, 4),
        )
        day[dist < 1.31] = [178, 173, 159]
        day[dist < 0.91] = [126, 132, 131]
        day[(dist < 0.58) & (large == 1)] = [160, 161, 151]
    _special(way, e, n, day)
    colours = np.zeros(px.shape + (3,))
    colours[top] = day
    side = seen & ~top
    colours[side] = np.clip(plate * 0.64, [78, 74, 70], [163, 149, 129])
    colours[side & (z >= h / 2 - 1)] = plate * 0.79
    ix = index[keep]
    field.target[ix] = colours[keep].sum(1) / count[keep, None]
    field.score[ix] = score[keep]
    field.alpha[ix] = count[keep] * 60
    field.height[ix] = h
    field.owner[ix] = way
    return len(ix)


# Double parking rows between the mapped aisles. Endpoints are in the local
# survey frame. These are bands of paint and pavement, not individual stalls
# or an inventory of the cars in the orthophoto.
WEST = (
    (363, 375, 458),
    (383, 375, 478),
    (401.5, 375, 525),
    (420, 375, 542),
    (439.7, 375, 570),
    (458, 375, 573),
    (478, 375, 575),
    (499, 375, 575),
    (519, 375, 580),
    (536.5, 375, 584),
    (556, 365, 587),
    (575, 365, 575),
    (595, 365, 579),
    (614.5, 365, 534),
    (633, 365, 461),
    (652, 365, 460),
    (671, 365, 460),
)
SOUTH = (
    (495, 239, 304),
    (515, 241, 311),
    (534, 243, 316),
    (554, 244, 322),
    (574, 247, 331),
    (594, 249, 336),
    (613, 253, 328),
    (632, 256, 324),
    (652, 258, 320),
    (691, 277, 350),
    (711, 276, 364),
    (731, 274, 383),
    (751, 274, 386),
    (771, 273, 390),
    (791, 272, 390),
    (817, 271, 375),
    (833, 271, 375),
    (849, 271, 374),
    (868, 327, 383),
    (888, 327, 382),
    (908, 327, 382),
    (928, 327, 380),
    (948, 325, 370),
    (968, 320, 355),
    (988, 315, 343),
    (1007, 312, 332),
    (1027, 311, 325),
)
EAST = (
    (1268, -358, -278),
    (1287, -358, -275),
    (1305, -358, -271),
    (1323, -358, -266),
    (1344, -358, -263),
    (1364, -358, -266),
    (1383, -358, -272),
    (1417, -358, -284),
    (1436, -358, -291),
    (1455, -358, -299),
    (1473, -358, -306),
    (1493, -358, -314),
    (1513, -358, -323),
    (1531, -358, -335),
)
SHOPS = (
    (1355, -149, -132),
    (1374, -154, -132),
    (1392, -161, -132),
    (1411, -167, -132),
    (1429, -171, -143),
    (1447, -178, -144),
    (1465, -183, -147),
    (1483, -203, -153),
    (1503, -212, -156),
)


def _rank(across, along, rows):
    center, start, end = np.asarray(rows).T
    i = np.searchsorted((center[1:] + center[:-1]) * 0.5, across)
    return np.where(
        (start[i] <= along) & (along <= end[i]), abs(across - center[i]), 100.0
    )


def _court(e, n, parking):
    v = n - 0.023 * (e - 370)
    u = e + 0.024 * (n - 252)
    west = sh.contains_xy(parking, e, n)
    across = np.minimum(
        _rank(u, n, SOUTH), np.minimum(_rank(e, n, EAST), _rank(e, n, SHOPS))
    )
    d = np.where(west, _rank(v, e, WEST), across)
    return d, west | _inside(e, n, 482, 235, 1046, 403) | _inside(
        e, n, 1253, -360, 1547, -264
    )


def _ground(f, trace, ways, lot, paths, plans, ev):
    leaves = sh.union_all(
        [sh.Polygon(ring) for plot in trace["plots"] for _, ring in plot["leaves"]]
    )
    strips = sh.union_all(
        [
            sh.LineString([(x, y), (u, v)]).buffer(w * 0.5)
            for plot in trace["plots"]
            for x, y, u, v, w in plot["bands"]
        ]
    )
    halls = sh.union_all(list(plans.values()))
    walk = halls.buffer(3.2)
    garden = sh.Polygon(ways[1254216999][1])
    inner = garden.buffer(-2.3)
    parking = sh.Polygon(ways[1428011865][1])
    forecourt = sh.Polygon(
        [(1256, -68), (1253, 15), (1431, 19), (1479, -56), (1474, -67)]
    )
    for g in [forecourt, leaves, strips, halls, walk, garden, inner, parking, *paths]:
        sh.prepare(g)
    eligible = np.flatnonzero(f.allowed & f.open & (f.rise == 0) & (f.height == 0))
    dx, dy = np.meshgrid(np.arange(4) * 0.25 - 0.375, np.arange(4) * 0.25 - 0.375)
    audit = {
        "rows": 0,
        "aisles": 0,
        "service": 0,
        "plants": 0,
        "concrete": 0,
        "garden": 0,
    }
    for first in range(0, len(eligible), 4096):
        ix = eligible[first : first + 4096]
        e, n = _local(f.x[ix, None] + dx.ravel(), f.y[ix, None] + dy.ravel())
        ok, pave, green, warm = ev.sample(e, n)
        live = sh.contains_xy(lot, e, n) & ~sh.contains_xy(halls, e, n)
        aisle, drive = [sh.contains_xy(g, e, n) for g in paths]
        street = aisle | drive
        band = sh.contains_xy(strips, e, n)
        plant = sh.contains_xy(leaves, e, n)
        garden_pad = sh.contains_xy(garden, e, n)
        # The rear aprons are much lighter than the continuous loop road.
        # Use their actual western setback and the south step behind Ross.
        apron = (
            _inside(e, n, 223, 386, 243, 535)
            | _inside(e, n, 221, 584, 254, 673)
            | _inside(e, n, 553, 175, 626, 186)
            | _inside(e, n, 671, 166, 706, 178)
            | _inside(e, n, 811, 178, 832, 198)
        )
        sidewalk = sh.contains_xy(walk, e, n)
        d, court = _court(e, n, parking)
        # The northeast auto court and the central portion of the eastern
        # shopping field are visibly much paler than the western asphalt.
        pale = sh.contains_xy(forecourt, e, n)
        worn = _inside(e, n, 1335, -358, 1498, -260) & (n < (-257 - 0.327 * (e - 1335)))
        # Ignore unclassified open land and the southern no-data edge.
        # Keep traced islands and dividers even below the image limit.
        live &= (
            (
                ok
                & (
                    pave
                    | green
                    | warm
                    | street
                    | pale
                    | worn
                    | apron
                    | sidewalk
                    | garden_pad
                )
            )
            | plant
            | band
        )
        rank = (d <= 5.85) & (pave | worn)
        finish = np.empty(e.shape + (3,), dtype="f4")
        finish[:] = [91, 95, 98]
        finish[court] = [78, 82, 88]
        finish[rank] = [105, 109, 113]
        # Narrow centres and outside stripe ends survive the reduction to
        # native cells without a repeated lattice of synthetic car spaces.
        finish[rank & ((d < 0.62) | (d > 5.13))] = [144, 145, 140]
        finish[worn] = [130, 129, 123]
        finish[worn & rank] = [146, 144, 137]
        finish[pale] = [154, 152, 142]
        finish[warm] = [165, 143, 114]
        finish[sidewalk] = [166, 159, 144]
        finish[apron] = [160, 156, 146]
        finish[garden_pad] = [155, 151, 132]
        finish[sh.contains_xy(inner, e, n)] = [80, 92, 87]
        finish[band] = [184, 171, 147]
        finish[green | plant] = [94, 115, 73]
        finish[plant & green] = [78, 100, 63]
        # Last precedence on every sub-sample, even at intersecting aisles.
        finish[aisle] = [72, 77, 84]
        finish[drive] = [80, 84, 87]
        finish[worn & street] = [117, 118, 117]
        finish[pale & street] = [136, 135, 130]
        for key, mask in (
            ("rows", rank & ~street & ~(green | plant | warm | sidewalk | band)),
            ("aisles", aisle & ~drive),
            ("service", drive),
            ("plants", (green | plant) & ~street),
            ("concrete", (apron | band | sidewalk) & ~street),
            ("garden", garden_pad & ~street),
        ):
            audit[key] += int(((mask & live).sum(1) >= 8).sum())
        count = live.sum(1)
        keep = count >= 6
        f.target[ix[keep]] = (finish * live[..., None]).sum(1)[keep] / count[keep, None]
        f.alpha[ix[keep]] = 14 * count[keep]
    return audit


def add(layer, survey, root):
    """Apply after districts and centennial, using the same Centennial root."""
    trace, ways, files = _sources(root)
    lot, outer, paths, plans, anchors = _layout(trace, ways)
    ev = _Evidence(files)
    f = _Field(lot, outer, survey)
    for way, g in plans.items():
        if way in (1428011862, 973292474, 973292475, 973292476) or g.area < 250:
            continue
        x, y, _ = cells(_project(g))
        heights = survey.rise(x, y)
        h = anchors[way]["rise"] if way in anchors else int(np.median(heights))
        if not 1 <= h <= 12 or np.mean(heights == h) < 0.54:
            continue
        observation = ev.roof(g, anchors.get(way))
        if observation is not None:
            _building(f, way, g, observation, h)
    f.preserve(layer)
    ground = _ground(f, trace, ways, lot, paths, plans, ev)
    keys, counts = np.unique(f.owner[(f.owner != 0) & f.allowed], return_counts=True)
    buildings = {f"w{k}": int(count) for k, count in zip(keys, counts)}
    use = (f.alpha > 0) & f.allowed
    return {
        "painted": f.write(layer),
        "city": int((use & f.town).sum()),
        "rim": int((use & ~f.town).sum()),
        "roofs": int((use & (f.height > 0)).sum()),
        "ground": int((use & (f.height == 0)).sum()),
        "buildings": buildings,
        "courts": ground,
    }
