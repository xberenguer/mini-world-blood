"""Daylight material repairs at Harry Reid and Windy / Sunset.

Metres in UTM 11N from (650000, 3990000). Registered 16 May 2024 NAIP
and Clark B22 for dimensions, 12 Sep 2025 overhead for continuity and
yard edges, 25 Dec 2026 Sentinel-2B 11SPV for relative large-area tone
only. No cast, sampled light, vehicle or new silhouette in this pass.
© OpenStreetMap contributors (ODbL). SDT1 remains the roof authority.
"""

from pathlib import Path

import numpy as np
import shapely as sh

from ..south_district.grid import utm
from . import districtsurvey as ds
from .districts import grain
from .layers import STAMP, paint, project, tile
from .siteplate import Plate
from .southwest import ORIGIN, ink


def _panels(base):
    """Use the edition actually under the finish, including its two Y origins."""
    raw = np.memmap(base / "south-district.bin", mode="r", dtype="u1")
    h = raw[:64].view("<u4")
    if (
        bytes(raw[:4]) != b"SDT1"
        or h[1] != STAMP
        or tuple(h[4:12]) != (1024, 112, 2800, 1440, 1632, 1520, 1744, 1008)
        or len(raw) != 64 + int(h[12])
    ):
        raise ValueError("Airport finish needs registered bay and silver SDT1 panels")
    offset = 64
    result = []
    for left, top, width, height in h[4:12].reshape(2, 4).astype(int):
        stop = offset + 16 * width * height
        result.append((left, top, raw[offset:stop].reshape(2 * height, 2 * width, 4)))
        offset = stop
    return result


def _prior(layer, x, y):
    """Read the previous winning day and night words without copying the map."""
    key = tile(x, y) * 65536 + (y % 256) * 256 + x % 256
    order = key.argsort()
    index = key[order]
    day = np.zeros(len(x), "u4")
    night = np.zeros_like(day)
    if len(x):
        for part in layer.parts[0]:
            k = part["key"]
            r = part[(k >= index[0]) & (k <= index[-1])]
            i = index.searchsorted(r["key"])
            hit = index[i] == r["key"]
            dest = order[i[hit]]
            day[dest], night[dest] = r["day"][hit], r["night"][hit]
    return day, night


def _window(panel, bounds):
    left, top, plan = panel
    x, y, right, bottom = bounds
    # Include the foreground in district_column order. Even an empty
    # half-row limits the wall of the building behind it.
    taps = plan[
        2 * (y - top) : 2 * (bottom - top) + 64, 2 * (x - left) : 2 * (right - left)
    ]
    rise = taps[:, :, 1].astype("i4")
    dest = np.arange(len(rise), dtype="i4")[:, None] - rise
    front = np.minimum.accumulate(dest[::-1], axis=0)[::-1]
    return taps, dest, front


def _roofs(layer, panel, bounds, material):
    left, top, right, bottom = bounds
    w = right - left
    taps, dest, front = _window(panel, bounds)
    # Strict inequality gives the southern tap ownership on a tie. Walls
    # and grade never qualify, including where a higher return hides a roof.
    above = dest[:-1] < front[1:]
    v, u = np.nonzero(
        above
        & (taps[:-1, :, 1] > 0)
        & (dest[:-1] >= 0)
        & (dest[:-1] < 2 * (bottom - top))
    )
    kind, h, s, detail = taps[v, u].T
    e, n = utm(left + u * 0.5 - 0.25, top + v * 0.5 - 0.25)
    names, owner, rgb, signed = material(
        e - ORIGIN[0], n - ORIGIN[1], kind, h, s, detail
    )
    cell = (dest[v, u] // 2) * w + u // 2
    selected = owner > 0
    full = np.flatnonzero(np.bincount(cell[selected]) == 4)
    x, y = left + full % w, top + full // w
    day, night = _prior(layer, x, y)
    free = (day == 0) & (night == 0)
    dst = full[free]
    x, y = x[free], y[free]
    if not len(full):
        raise ValueError("Missing airport roof controls for " + names[0])
    # Keep the exact existing half-sample relief. The packed high bit
    # requests a signed color correction on ribbed, already textured metal.
    roof = np.zeros(w * (bottom - top), dtype="u1")
    np.maximum.at(roof, cell, h)
    channels = np.stack([np.bincount(cell, weights=c)[dst] for c in rgb.T], axis=1) / 4
    if not signed:
        channels += grain(x, y)[:, None] * 0.55
    counts = np.stack(
        [np.bincount(cell, weights=owner == i)[dst] for i in range(1, len(names) + 1)]
    )
    dominant = np.bincount(counts.argmax(axis=0), minlength=len(names))
    total = layer.add(x, y, paint(channels), 0, 232, roof[dst] + (128 if signed else 0))
    return dict(
        total=total, retained=int((~free).sum()), **dict(zip(names, map(int, dominant)))
    )


def _terminal(e, n, kind, h, s, detail):
    # Garage axes, origin on the centre cross aisle. The two overlapping
    # ways 111394030 and 372750765 describe one stepped structure.
    norm = np.hypot(1, 0.466)
    u = ((e - 16590) + 0.466 * (n - 5030)) / norm
    v = ((n - 5030) - 0.466 * (e - 16590)) / norm
    owner = np.zeros(len(e), "u1")
    rgb = np.zeros((len(e), 3))

    def coat(mask, group, color):
        owner[mask], rgb[mask] = group, color

    deck = (kind == 45) & np.isin(s, (0, 2, 14)) & (h >= 14)
    main = deck & (u >= -65) & (u <= 115) & (v >= -57) & (v <= 42)
    # Concrete returns at the two narrow breaks between each bank.
    pair = ((v >= 5.8) & (v <= 41.5)) | ((v >= -56.7) & (v <= -22.5))
    coat(main & pair, 1, (167, 163, 152))
    for a, b, north, south in (
        (-64.7, -1, 9, -53.8),
        (5, 65, 8.4, -52.8),
        (72, 115, 9.4, -53.4),
    ):
        field = main & pair & (u >= a) & (u <= b)
        coat(field, 1, (185, 133, 125))
        # 1.52 m pitch read along the two NAIP banks. Resolve at actual
        # district taps before averaging, without a second screen pattern.
        phase = v[field] - np.where(v[field] > 0, north, south)
        rgb[field] += 6 * np.cos(phase[:, None] * (2 * np.pi / 1.52))
    spans = ((u >= -58) & (u <= -6)) | ((u >= 8) & (u <= 60))
    bridge = spans & (v >= -14) & (v <= -3)
    bridge |= (u >= 75) & (u <= 106) & (v >= -4) & (v <= 1)
    coat(main & bridge & (s == 14), 1, (163, 105, 105))
    # High pale returns interrupt the red walking spine.
    cores = (
        ((abs(u + 69) < 6) & (h >= 17))
        | ((abs(u - 2) < 6) & (h >= 17))
        | ((abs(u - 68) < 6) & (h >= 20))
    )
    coat(
        cores & (abs(v + 7.5) < 11.5) & np.isin(kind, (41, 45)) & (s == 0),
        2,
        (219, 213, 196),
    )

    # Gold (111339177) has two banks running across the main deck axis.
    # Leave its circular ramps and all the centre drive uncovered.
    q = u + 0.012 * (v + 8)
    gold = deck & (q >= 153.2) & (q <= 270.6) & (v >= -110) & (v <= 100)
    aisles = gold & (((v >= 17) & (v <= 86)) | ((v >= -96) & (v <= -27)))
    coat(aisles & (q >= 159.4) & (q <= 264.6), 3, (174, 168, 158))
    cross = q - np.where(v < 0, 0.4, 0)
    for a, b in (
        (164.6, 175.8),
        (181, 192.2),
        (197.6, 209.8),
        (215, 226.2),
        (231.4, 242.8),
        (248, 259.2),
    ):
        field = aisles & (cross >= a) & (cross <= b)
        if a == 248:
            field &= (v >= 25) | (v <= -35)
        coat(field, 3, (184, 128, 130))
    rim = (q <= 159.4) | (q >= 264.6) | (v >= 94) | (v <= -105)
    coat(gold & rim & ((v >= 17) | (v <= -27)), 3, (173, 119, 120))

    # T1 low membranes on either side of the garage, and the raised
    # tram roof. Leave existing plant, glass, flanking parapets and towers.
    membrane = np.isin(s, (0, 14)) & (detail >= 32)
    north = (kind == 45) & (h <= 9) & (u >= -5) & (u <= 70) & (v >= 55) & (v <= 96)
    south = (kind == 41) & (h <= 11) & (u >= 2) & (u <= 67) & (v >= -178) & (v <= -61)
    coat(north & membrane, 4, (224, 216, 199))
    coat(south & membrane, 4, (220, 213, 198))
    coat(south & membrane & (v < -111), 4, (231, 224, 211))
    coat(south & membrane & (abs(v + 111) < 0.85), 4, (186, 177, 162))
    # The inset rim enclosing the three existing raised service panels.
    rim = np.minimum(8.2 - abs(u - 15.6), 23.3 - abs(v + 150.3))
    coat(south & membrane & (rim > 0) & (rim < 1.45), 4, (162, 130, 110))
    # Two finishes meet along the oblique west roof break. The narrower
    # warm return lies on the airside of the long bright membrane.
    west = (kind == 41) & (h <= 8) & (s == 0) & (detail >= 32)
    for outline, color in (
        (
            [
                (16434, 5186),
                (16465, 5179),
                (16472, 5167),
                (16481, 5170),
                (16494, 5123),
                (16446, 5112),
            ],
            (232, 227, 215),
        ),
        ([(16476, 5119), (16494, 5123), (16519, 5053), (16494, 5042)], (177, 150, 134)),
    ):
        coat(west & sh.contains_xy(sh.Polygon(outline), e, n), 5, color)
    return ("main", "cores", "gold", "terminal", "west"), owner, rgb, False


def _dewey(e, n, kind, h, s, detail):
    # PGAL opening and FAA 2024-AWP-5025..5073-NRA, per dewey.PARTS.
    # Red-band medians EJM 5120 < NetJets 5560 < Pinball 6540. These
    # constrain relative brightness, not a new spectral or paint match.
    ejm = (kind == 28) & (s == 15) & np.isin(h, (4, 7))
    jets = (kind == 28) & (s == 16) & np.isin(h, (5, 8))
    edge = detail < 32
    owner = np.zeros(len(e), "u1")
    owner[ejm], owner[jets] = 1, 2
    delta = np.zeros((len(e), 3))
    delta[ejm] = (-39, -30, -18)
    delta[ejm & edge] = (-21, -15, -7)
    delta[jets] = (54, 39, 30)
    delta[jets & (h == 5)] = (35, 26, 20)
    # East door head follows the slight skew of the high bay. Keep
    # the underlying rib signal, stepped west strip and the open loop.
    door = jets & (h == 8) & (e + 0.033 * (n - 4946) >= 14792.5)
    delta[door] = (14, 10, 7)
    return ("ejm", "netjets"), owner, 128 + delta, True


def _yard_plate():
    p = Plate(ORIGIN, (1926, 1417, 86, 137), ("windy", "north"), scale=4)
    # Stock changes. Keep only the graded footprint, the mixed northern
    # margin and the darker compacted centre, with its surrounding apron.
    p.roof(
        [(14030, 3385), (14149, 3388), (14157, 3395), (14155, 3486), (14032, 3484)],
        0,
        ink("908979"),
    )
    p.roof(
        [(14035, 3459), (14090, 3460), (14091, 3484), (14034, 3483)], 0, ink("776f5f")
    )
    p.roof(
        [(14076, 3409), (14117, 3404), (14133, 3412), (14128, 3443), (14077, 3446)],
        0,
        ink("796e5e"),
    )
    # Existing dark pad and the separate northern hardstand. Leave the
    # west compound and the southeast trailer staging strip alone.
    p.group = 1
    p.roof(
        [(14219, 3589), (14267, 3589), (14266, 3630), (14220, 3630)], 0, ink("635d55")
    )
    p.roof(
        [(14221, 3637), (14294, 3637), (14294, 3687), (14285, 3700), (14221, 3699)],
        0,
        ink("77746c"),
    )
    left, top, w, h = p.window
    y, x = np.mgrid[top : top + h, left : left + w]
    z = p.rgb.reshape(h, p.scale, w, p.scale, 6)
    z[..., :3] = np.clip(z[..., :3] + grain(x, y)[:, None, :, None, None], 0, 255)
    return p


def _streets(root):
    roads = []
    region = sh.box(663990, 3993340, 664340, 3993740)
    sh.prepare(region)
    for _, _, tags, coords in ds.read(root, "AirportIndustry-osm"):
        if len(coords) < 2 or not ("highway" in tags or "railway" in tags):
            continue
        line = sh.LineString(coords)
        if sh.intersects(region, line):
            # Reserve even a corner overlap with a service lane.
            roads.append(project(line).buffer(ds.pavement(tags) + 0.72))
    if not roads:
        raise ValueError("AirportIndustry road registration missing")
    return sh.union_all(roads)


def _canopy(base, x, y):
    # CNP1 brushes include existing plantings and registered parking.
    raw = np.memmap(base / "canopy.bin", mode="r", dtype="u1")
    if bytes(raw[:4]) != b"CNP1" or tuple(raw[:32].view("<i4")[1:]) != (
        STAMP,
        11136,
        4864,
        -6243,
        -1664,
        16,
        8,
    ):
        raise ValueError("Unexpected airport canopy registration")
    index = raw[64 : 64 + 4 * (696 * 608 + 1)].view("<u4")
    records = raw[64 + index.nbytes : -4].reshape(-1, 2)
    cells = []
    for t in np.unique((y + 1664) // 8 * 696 + (x + 6243) // 16):
        for mask, code in records[index[t] : index[t + 1]].astype(int):
            px = (t % 696) * 16 - 6243 + 4 * ((code >> 2) & 3)
            py = (t // 696) * 8 - 1664 + (code >> 5)
            cells.extend(py * 16384 + px + j for j in range(4) if mask & (3 << (2 * j)))
    return np.isin(y * 16384 + x, cells)


def _empty(panels, x, y):
    # Match southview at the Bay / Silver join. A tie with the following
    # row belongs to the foreground, including its roof and walls.
    free = np.zeros(len(x), bool)
    for panel, take in zip(panels, (y < 1536, y >= 1536)):
        if not take.any():
            continue
        a, b = x[take], y[take]
        left, top = a.min(), b.min()
        taps, _, front = _window(panel, (left, top, a.max() + 1, b.max() + 1))
        rows = (b - top)[:, None] * 2 + [0, 0, 1, 1]
        cols = (a - left)[:, None] * 2 + [0, 1, 0, 1]
        free[take] = ((taps[rows, cols, 0] == 0) & (front[rows + 1, cols] > rows)).all(
            axis=1
        )
    return free


def _yards(layer, survey, panels, base, root):
    p = _yard_plate()
    roads = _streets(root)
    audit = {}

    def allow(x, y, _h):
        day, night = _prior(layer, x, y)
        # Only supersede the base districts.py soil / grading / cement
        # endpoints. Preserve dedicated art, planted edges and night work.
        neutral = day == 0
        noise = grain(x, y)[:, None]
        for color, alpha in (
            ((215, 203, 182), 190),
            ((215, 196, 166), 188),
            ((205, 181, 154), 192),
            ((205, 170, 132), 176),
            ((182, 169, 148), 188),
            ((173, 162, 148), 192),
            ((197, 192, 177), 178),
            ((169, 165, 154), 190),
            ((146, 144, 139), 190),
        ):
            neutral |= day == (paint(noise + color) | (alpha << 24))
        openbits = survey.sun[33 + 2 * ((y + 1664) // 2 * 2880 + (x + 867) // 2)]
        opened = (openbits & (1 << ((x + 867) % 2 + 2 * ((y + 1664) % 2)))) != 0
        free = (
            opened
            & (survey.rise(x, y) == 0)
            & ~survey.faces(x, y).any(axis=1)
            & _empty(panels, x, y)
            & ~_canopy(base, x, y)
            & ~sh.intersects_xy(roads, x, y)
            & neutral
            & (night == 0)
        )
        audit.update(
            replaced=int((free & (day != 0)).sum()), retained=int((~free).sum())
        )
        return free

    return {**p.emit(layer, 232, allow), **audit}


def add(layer, survey, root):
    """Apply after the registered districts. All night RGB words stay zero."""
    base = Path(survey.sun.filename).parent
    panels = _panels(base)
    t1 = _roofs(layer, panels[0], (2150, 640, 2356, 782), _terminal)
    fbo = _roofs(layer, panels[0], (1695, 1043, 1810, 1140), _dewey)
    yards = _yards(layer, survey, panels, base, root)
    total = t1["total"] + fbo["total"] + yards["total"]
    return {
        "total": total,
        "added": total - yards["replaced"],
        "t1": t1,
        "dewey": fbo,
        "yards": yards,
    }
