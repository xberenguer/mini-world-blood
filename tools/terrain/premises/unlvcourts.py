"""Thomas & Mack surface lots. Daylight paving only, no parked objects.

UTM 11N metres relative to (667000, 3997000). Lot rings and circulation
from the Harmon extract (© OpenStreetMap contributors, ODbL). Row centres,
limits, changes of direction and paint intervals measured on USDA NAIP
126219, 16 May 2024, 0.6 m. These are material marks, not stall addresses.
Keep event parking, shuttles and the Tarkanian Way approaches independent.
"""

import gzip
import json
from pathlib import Path
from types import SimpleNamespace

import numpy as np
import shapely as sh
from shapely.affinity import translate

from ..south_district.grid import utm
from . import districtsurvey as ds
from .aviation import _canopy, _empty, _panels, _prior
from .districts import grain
from .layers import cells, paint, project
from .southranch import _free
from .stallion import _lots

ORIGIN = (667000, 3997000)
HARMON = "3e3f8790e7cd8b326cfd5c9a4f848bf77dddf6f47d4c37b8aeca99214e26121a"
SCARLET, GRAY, LOT_M = 135696447, 135696448, 1431036997
HOLD = {1251379057, 1251379058}

# Scarlet double banks from south to north. At E=0, northing, west and
# east stops, stripe phase. The long pale divider is on bank eleven.
SCARLET_ROWS = (
    (-217.2, -62, 86, 0.23),
    (-198.9, -70, 99, -0.72),
    (-180.7, -69, 98, 0.92),
    (-162.7, -69, 97, -0.03),
    (-144.5, -83, 96, -1),
    (-126.2, -82, 96, 0.63),
    (-107.9, -98, 95, -0.33),
    (-89.7, -99, 95, -1.29),
    (-71.4, -124, 94, 0.33),
    (-53.2, -119, 93, -0.67),
    (-34.4, -113, 86, 0.96),
    (-16.6, -84, 58, 0.02),
    (1.6, -71, 27, -0.83),
    (19.9, -59, -27, -0.66),
)

# Gray Lot fans out to the south. Eastings at N=120, 80 and 40 fit the
# bowed spines. Clip each at its own surveyed end before the perimeter
# return. Last two columns are the measured paint repeat along the arc
# and phase at N=80. Both vary along the fan.
GRAY_ROWS = (
    (-374, -366, -356, 64, 128, 2.62, -0.28),
    (-355.3, -347.5, -334, 42, 128, 2.63, -0.03),
    (-336.7, -328.3, -315.1, 31, 128, 2.625, -0.04),
    (-318.7, -309.1, -295.3, 19, 128, 2.63, 0.25),
    (-300.1, -290.5, -275.5, 7, 128, 2.635, 0.25),
    (-281.5, -271.3, -255.7, 14, 128, 2.635, 0.37),
    (-262.9, -252.1, -235.3, 2, 128, 2.645, 0.78),
    (-244.3, -232.3, -214.9, -6, 129, 2.64, 0.31),
    (-225.1, -212.5, -192.7, 7, 132, 2.63, 1.1),
    (-206.5, -193.3, -172.3, 20, 135, 2.645, -0.81),
    (-187.3, -173.5, -149.5, 34, 139, 2.65, -0.12),
    (-168.7, -153.1, -125.5, 46, 142, 2.655, 1.03),
    (-149.5, -132.7, -102, 59, 145, 2.67, -0.57),
    (-130.3, -108.1, -74, 72, 148, 2.66, 0.12),
)

# Lot M. Easting at N=190, south end, north end and stripe phase at
# N=200. Two spines split around a short transverse bank.
M_ROWS = (
    (-232.7, 145, 175, 0),
    (-232.7, 217, 287, 0),
    (-214.7, 146, 252, -0.69),
    (-214.7, 270, 287, -0.69),
    (-196.3, 150, 252, 0.25),
    (-196.3, 270, 287, 0.25),
    (-178.4, 153, 287, 1.2),
    (-160, 156, 287, -0.45),
    (-141.7, 160, 287, 0.5),
)


def _world(g):
    return project(translate(g, *ORIGIN))


def _survey(root):
    lots, reserved, paths = {}, [], []
    path = ds.checked(root / "Harmon-osm.jsonl.gz", HARMON)
    with gzip.open(path, "rt") as stream:
        for key, _, tags, pts in map(json.loads, stream):
            if key in (SCARLET, GRAY, LOT_M):
                lots[key] = sh.Polygon(np.asarray(pts) - ORIGIN)
            elif key in HOLD or key in (27847970, 1268662464):
                reserved.append(_world(sh.Polygon(np.asarray(pts) - ORIGIN)))
            elif "highway" in tags or "railway" in tags:
                paths.append((tags, sh.LineString(np.asarray(pts) - ORIGIN)))
    area = sh.union_all(list(lots.values()))
    if len(reserved) != 4 or round(area.area) != 134303:
        raise ValueError("UNLV boundary registration changed")
    aisles = []
    for tags, line in paths:
        if not sh.dwithin(area, line, 26):
            continue
        if (
            tags.get("service") == "parking_aisle"
            and line.intersection(area).length > 3
        ):
            aisles.append(line.buffer(2.7, quad_segs=4))
        else:
            reserved.append(_world(line).buffer(ds.pavement(tags) + 0.08, quad_segs=5))
    if len(aisles) != 55:
        raise ValueError("UNLV aisle registration changed")
    # Stop short of the open staging apron behind the west addition.
    area = area.difference(sh.box(-116, 211, 0, 350))
    guard, drives = sh.union_all(reserved), sh.union_all(aisles)
    for g in (area, guard, drives, *lots.values()):
        sh.prepare(g)
    return area, guard, drives, lots


def _receivers(layer, survey, area, guard):
    x, y, _ = cells(_world(area))
    base = Path(survey.sun.filename).parent
    a, b = x.min(), y.min()
    shape = (int(y.max() - b + 15), int(x.max() - a + 1))
    q = SimpleNamespace(origin=(a, b), shape=shape)
    roof, ground = _lots(survey, q, np.zeros(shape, "u1"))
    day, night = _prior(layer, x, y)
    keep = _free(survey, x, y) & _empty(_panels(base), x, y)
    keep &= ~((roof != 0) | ground)[y - b, x - a]
    keep &= (day == 0) & (night == 0) & ~_canopy(base, x, y)
    keep &= ~sh.intersects(guard, sh.box(x - 0.5, y - 0.5, x + 0.5, y + 0.5))
    return x[keep], y[keep]


def _finish(e, n, drives, lots, gold):
    scarlet, gray, campus = (
        sh.contains_xy(lots[k], e, n) for k in (SCARLET, GRAY, LOT_M)
    )
    aisle = sh.contains_xy(drives, e, n)
    # A cool charcoal seal, with the lighter worn service end and the
    # distinct older apron immediately east of Tarkanian Way.
    value = np.full(len(e), 106.0)
    value[campus] = 110
    value[gray & (e < -283)] = 111
    value[gray & (e > -106) & (n > 104)] = 118
    value[aisle] -= 6
    surface = value.copy()

    def bank(idx, u, v, half=5.35, pitch=2.59, spine=0.44, end=None):
        radius = np.abs(u) if end is None else np.hypot(u, np.maximum(0, half - end))
        hit = radius < half
        k = idx[hit]
        delta = np.abs((v[hit] + pitch / 2) % pitch - pitch / 2)
        bars = np.clip((0.37 - delta) * 1.16, 0, 0.43)
        rule = np.clip((spine - np.abs(u[hit])) * 1.45, 0, 0.88)
        # Round off the tips without extending stripes across the returns.
        if end is not None:
            tip = end[hit] < half
            bars[tip] = np.clip((radius[hit][tip] - half + 0.7) * 0.52, 0, 0.36)
            rule[tip] = 0
        # Treat the fine lines as fractional paint. A native pixel is
        # already wider than a single stall in the foreshortened direction.
        body = surface[k] + 19
        value[k] = np.maximum(value[k], body + (211 - body) * np.maximum(rule, bars))

    clear = ~aisle

    def rows(mask, x, y, table, slope):
        d = np.hypot(1, slope)
        for centre, start, end, phase in table:
            across = y - centre - slope * x
            sel = np.flatnonzero(
                mask & (x >= start) & (x <= end) & (np.abs(across) < 6)
            )
            bank(
                sel,
                across[sel] / d,
                (x[sel] - phase + slope * across[sel] / d**2) * d,
                end=np.minimum(x[sel] - start, end - x[sel]),
            )

    rows(scarlet & clear, e, n, SCARLET_ROWS, 0.048)
    rows(
        campus & clear,
        n - 190,
        e,
        [(c, a - 190, b - 190, p + 10) for c, a, b, p in M_ROWS],
        -0.046,
    )

    # Rows perpendicular to the main banks near Campus Services.
    for start, end, level in (
        (-300, -250, 287),
        (-295, -250, 267),
        (-281, -250, 252),
        (-298, -250, 233),
        (-224, -195, 263),
    ):
        j = np.flatnonzero(campus & clear & (e > start) & (e < end))
        bank(j, n[j] - level, e[j] - start, 4.8, 2.59, 0.78)

    for upper, mid, lower, stop, start, pitch, phase in GRAY_ROWS:
        j = np.flatnonzero(
            gray & clear & (n >= stop) & (n <= start) & (np.abs(e - mid) < 65)
        )
        h = n[j] - 80
        a = (upper + lower - 2 * mid) / 3200
        b = (upper - lower) / 80
        dx = e[j] - (mid + (a * h + b) * h)
        slope = 2 * a * h + b
        norm = np.hypot(1, slope)
        # Approximate arc length with Simpson's rule, correcting for the
        # lateral offset so the bars stay normal to each changing tangent.
        arc = h * (np.hypot(1, b) + 4 * np.hypot(1, b + a * h) + norm) / 6
        bank(
            j,
            dx / norm,
            arc + dx * slope / norm - phase,
            5.4,
            pitch,
            0.41,
            np.minimum(n[j] - stop, start - n[j]),
        )

    # Short perimeter rows turn around the south point of Gray Lot.
    # The outside edges stop at breaks in the curb and the return drive.
    for x0, y0, x1, y1 in (
        (-245, 4, -186, -22),
        (-182, -21, -128, 42),
        (-379, 68, -365, 49),
        (-365, 49, -340, 33),
        (-340, 33, -266, -1),
        (-57, -230, 79, -226),
    ):
        dx, dy = x1 - x0, y1 - y0
        length = np.hypot(dx, dy)
        v = ((e - x0) * dx + (n - y0) * dy) / length
        j = np.flatnonzero((gray | scarlet) & clear & (v > 0) & (v < length))
        u = ((n[j] - y0) * dx - (e[j] - x0) * dy) / length
        bank(j, u, v[j], 2.55, 2.6, 0)

    # White transverse line and the stepped ochre outline at the eastern
    # end of Scarlet. These cross the bank centres and narrow aisle spans.
    stripe = np.abs(n + 34.4 - 0.048 * e)
    line = scarlet & (e > -111) & (e < 85)
    value[line] += (220 - value[line]) * np.clip((0.98 - stripe[line]) * 1.6, 0, 1)
    rgb = value[:, None] + [1, 0, -1]
    mark = scarlet & sh.contains_xy(gold, e, n)
    rgb[mark] = [182, 151, 99]
    return rgb


def add(layer, survey, root):
    """Append daylight-only VPR1 cells over unoccupied surface lots."""
    area, guard, drives, lots = _survey(root)
    x, y = _receivers(layer, survey, area, guard)
    gold = sh.LineString(
        [(46, -33), (46, -50), (70, -49), (71, -85), (93, -84), (91, -40), (85, -41)]
    ).buffer(0.38, cap_style="flat")
    sh.prepare(gold)
    # One merged boundary avoids conflicting fractional records along
    # the shared edge of Gray and M. Filter in native receiver space.
    v, u = np.mgrid[:8, :8].reshape(2, -1) / 8 - 0.4375
    total = 0
    for k in range(0, len(x), 512):
        i, j = x[k : k + 512], y[k : k + 512]
        e, n = utm(i[:, None] + u, j[:, None] + v)
        e, n = e - ORIGIN[0], n - ORIGIN[1]
        inside = sh.contains_xy(area, e, n)
        count = inside.sum(1)
        rows = np.nonzero(inside)[0]
        samples = _finish(e[inside], n[inside], drives, lots, gold)
        rgb = np.stack(
            [np.bincount(rows, c, minlength=len(i)) for c in samples.T], axis=1
        )
        rgb /= np.maximum(count, 1)[:, None]
        rgb += grain(i, j)[:, None] * 0.62
        total += layer.add(
            i, j, paint(rgb), 0, np.rint(count * 225 / 64).astype(int), 0
        )
    return {"total": total, "lots": len(lots), "aisles": 55}
