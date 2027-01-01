"""Boulder hardstand and Winterwood Pavilion, daylight ground only.

© OpenStreetMap contributors (ODbL), pinned Boulder and Nellis panels.
USDA NAIP 16 May 2024, tiles 126215, 126246 and 126247. Local metre
offsets in UTM 11N. The measured banks and planting beds guide material
boundaries, without importing pixels, occupied stalls or baked shadows.
"""

from pathlib import Path
from types import SimpleNamespace

import numpy as np
import shapely as sh

from ..south_district.grid import utm
from . import districtsurvey as ds
from .aviation import _canopy
from .boulderhomes import _pavement
from .districts import grain
from .freight import _finish
from .layers import cells, city, paint, project, tile
from .stallion import _lots

BOULDER = (675700, 3998800)
NELLIS = (674100, 4001800)
SITES = {
    "Boulder": (
        298637588,
        1,
        BOULDER,
        {*range(579895749, 579895754), 579895755, 1307453396},
    ),
    "Nellis": (
        1265717730,
        3,
        NELLIS,
        {
            234908785,
            *range(251231815, 251231824),
            *range(254293469, 254293473),
            1200038750,
        },
    ),
}


def _survey(root, panel):
    ident, version, origin, ids = SITES[panel]
    lot = None
    aisles, streets = {}, []
    window = sh.box(origin[0] - 100, origin[1] - 120, origin[0] + 220, origin[1] + 230)
    sh.prepare(window)
    for key, rev, tags, points in ds.read(root, panel + "-osm"):
        if key == ident and rev == version:
            lot = sh.Polygon(points)
        if "highway" not in tags or len(points) < 2:
            continue
        line = sh.LineString(points)
        if not sh.intersects(window, line):
            continue
        if key in ids and tags.get("service") == "parking_aisle":
            aisles[key] = line
        else:
            streets.append(project(line).buffer(ds.pavement(tags) + 0.08))
    # The planted centre of service loop 234908783 is already BSN1
    # vegetation outside the lot. Keep the whole circle and all access.
    if lot is None or aisles.keys() != ids or not streets:
        raise ValueError(f"Changed {panel} parking registration")
    return lot, aisles, sh.union_all(streets)


def _parked(aisles, x, y):
    """Reserve both potential roadside brushes at each rim slot as in redridge."""
    blocked = np.zeros(len(x), bool)
    for line in aisles.values():
        pins = 2 * np.asarray(project(line).coords) + 0.5
        delta = np.diff(pins, axis=0)
        length = np.linalg.norm(delta, axis=1)
        along = np.r_[0, np.cumsum(length)]
        steps = np.arange(2.5, along[-1], 5)
        seg = np.searchsorted(along, steps, side="right") - 1
        unit = delta[seg] / length[seg, None]
        center = pins[seg] + (steps - along[seg])[:, None] * unit
        normal = unit[:, ::-1] * [-1, 1] * (5 * 0.323 + 1.5)
        sides = np.vstack((center - normal, center + normal))
        taps = sides[:, None, :] + [(0, 0), (1, 0), (2, 1)]
        eps = 0.02 * np.array([(-1, -1), (-1, 1), (1, -1), (1, 1)])
        u, v = np.floor((taps.reshape(-1, 1, 2) + eps) / 2).reshape(-1, 2).T
        blocked |= np.isin(y * 32768 + x, (v * 32768 + u).astype(int))
    return blocked


def _clear(layer, survey, x, y, aisles, streets):
    """Keep existing plates, roofs, trees, parked vehicles and through routes."""
    base = Path(survey.sun.filename).parent
    left, top = x.min(), y.min()
    q = SimpleNamespace(
        origin=(left, top), shape=(y.max() - top + 16, x.max() - left + 1)
    )
    roof, grade = _lots(survey, q, np.zeros(q.shape, "u1"))
    ok = ~((roof != 0) | grade)[y - top, x - left]
    ok &= (survey.rise(x, y) == 0) & ~survey.faces(x, y).any(1)
    sh.prepare(streets)
    ok &= ~sh.intersects(streets, sh.box(x - 0.5, y - 0.5, x + 0.5, y + 0.5))
    key = tile(x, y) * 65536 + (y % 256) * 256 + x % 256
    lo, hi = key.min(), key.max()
    for parts in layer.parts:
        for part in parts:
            k = part["key"]
            held = k[(k >= lo) & (k <= hi)]
            if len(held):
                ok &= ~np.isin(key, held)
    c = city(x, y)
    if c.any():
        a, b = x[c], y[c]
        pos = (b + 1664) // 2 * 2880 + (a + 867) // 2
        bit = (a + 867) % 2 + 2 * ((b + 1664) % 2)
        ok[c] &= (survey.sun[33 + 2 * pos] & (1 << bit)) != 0
        ok[c] &= ~(_canopy(base, a, b) | _pavement(base, a, b))
    kind, day = _finish(survey, x, y)
    r, g, b = day.T
    mineral = (r >= 100) & (r >= g) & (g >= b) & (r - b < 54)
    ok[~c] &= (np.isin(kind, [1, 4]) & mineral)[~c]
    ok[~c] &= ~_parked(aisles, x[~c], y[~c])
    return ok, day


def _banks(aisles, origin, e, n):
    """Distance to finite aisle segments. Preserve the bend at each row end."""
    distance = np.full(e.shape, np.inf)
    for line in aisles.values():
        pts = np.asarray(line.coords) - origin
        for (a, b), (dx, dy) in zip(pts, np.diff(pts, axis=0)):
            u, v = e - a, n - b
            t = np.clip((u * dx + v * dy) / (dx * dx + dy * dy), 0, 1)
            distance = np.minimum(distance, (u - t * dx) ** 2 + (v - t * dy) ** 2)
    return np.sqrt(distance)


def _boulder(e, n, distance):
    # The rows turn through a right angle at the transverse service road.
    # Retain the pale diagonal repair and the lighter apron south of it.
    south = n < 35
    warm = (e > n - 77) & (e < 21) & (n < 95)
    rgb = np.where(south[..., None], [192, 182, 164], [161, 155, 145])
    rgb += (warm & ~south)[..., None] * [16, 12, 7]
    diagonal = (n > 39) & (n < 86) & (np.abs(e - n + 75) < 0.85)
    seam = (n > 37) & (np.abs(e - 11) < 0.8)
    rgb[diagonal | seam] = [191, 184, 166]
    rgb -= (n < -14)[..., None] * [11, 10, 7]
    rgb -= (distance < 3.6)[..., None] * 6
    rgb += ((distance > 4) & (distance < 9.6))[..., None] * 5
    # Two narrow ochre dividers flank the pale transverse walk. The
    # four pairs terminate at the aisles, not across their centre lines.
    bank = np.abs(e[..., None] - [-32, -11, 11, 32]).min(-1) < 5.7
    rgb[np.abs(n + 3 - 0.02 * e) < 2.1] = [202, 195, 181]
    rgb[bank & (np.abs(np.abs(n + 3 - 0.02 * e) - 3.1) < 0.95)] = [164, 138, 108]
    # Leave the curved entry and the more easterly landscaped strips alone.
    valid = (e > -49) & (e < np.where(n > 35, 29, 39)) & (n > -61)
    return rgb, valid


# Bed centres and approximate lengths in metres, grouped by axis.
# Two long interior islands point southeast across the northeast aisles.
BEDS = (
    ((0.894, -0.448), ((17, 79, 12), (29, 127, 12))),
    ((0.894, 0.448), ((4, 52, 13), (46, 55, 9), (69, 65, 7))),
    (
        (0.448, -0.894),
        (
            (-19, 120, 8),
            (-20, 99, 8),
            (-17, 80, 7),
            (-10, 65, 6),
            (55, 140, 7),
            (65, 124, 8),
            (80, 94, 7),
            (91, 75, 7),
            (57, 39, 7),
            (65, 23, 7),
            (74, 7, 7),
            (82, -10, 7),
            (91, -27, 7),
            (95, -44, 7),
            (100, -61, 7),
        ),
    ),
)


def _winterwood(e, n, distance):
    # Cool worn asphalt, slightly lighter in the south wing. Resolve the
    # aggregate stripe contrast at cell scale, not fictitious stall lines.
    rgb = np.broadcast_to([83, 88, 91], e.shape + (3,)).copy()
    rgb += (n < 0)[..., None] * [6, 5, 4]
    rgb -= (distance < 3.5)[..., None] * [6, 6, 5]
    rgb += ((distance > 4) & (distance < 9.8))[..., None] * [5, 5, 5]
    rgb += ((distance > 7.9) & (distance < 9.4))[..., None] * 8
    # Pale divider between aisles 251231820 and 251231822. Its west
    # section is warmer and wider than the thin continuation to the east.
    offset = np.abs(n - 0.5 * e - 30)
    rgb[(e > 49) & (e < 68) & (offset < 1.5)] = [152, 143, 117]
    rgb[(e >= 68) & (e < 90) & (offset < 1.1)] = [125, 124, 116]
    for (dx, dy), beds in BEDS:
        for a, b, length in beds:
            u, v = e - a, n - b
            along = np.maximum(np.abs(dx * u + dy * v) - length * 0.5 + 2.6, 0)
            d = along**2 + (dx * v - dy * u) ** 2
            rgb[d < 3.1**2] = [152, 142, 122]
            rgb[d < 2.1**2] = [106, 109, 79]
    return rgb, distance < 11.5


def add(layer, survey, root):
    """Apply both lots together so the Boulder seam uses one material plan."""
    report = {}
    u, v = (np.indices((6, 6)).reshape(2, -1) - 2.5) / 6
    for panel, (_, _, origin, _) in SITES.items():
        lot, aisles, streets = _survey(root, panel)
        footprint = project(lot)
        x, y, _ = cells(footprint)
        keep, day = _clear(layer, survey, x, y, aisles, streets)
        keep &= sh.contains_xy(footprint, x, y)
        x, y, day = x[keep], y[keep], day[keep]
        e, n = utm(x[:, None] + u, y[:, None] + v)
        inside = sh.contains_xy(lot, e, n)
        e, n = e - origin[0], n - origin[1]
        distance = _banks(aisles, origin, e, n)
        material = _boulder if panel == "Boulder" else _winterwood
        rgb, valid = material(e, n, distance)
        weight = inside & valid
        count = weight.sum(1)
        target = (rgb * weight[..., None]).sum(1) / np.maximum(count[:, None], 1)
        target += grain(x, y)[:, None] * 0.45
        # BSN1 supports a signed change against its stored day palette.
        # SUN1 uses an absolute day coat. Both modes restore night exactly.
        c = city(x, y)
        color = np.where(
            c[:, None], target, 128 + np.rint(target - day).clip(-128, 127)
        )
        alpha = np.where(count >= 16, np.rint(212 * count / len(u)), 0)
        report[panel] = layer.add(x, y, paint(color), 0, alpha, np.where(c, 0, 128))
    report["total"] = sum(report.values())
    return report
