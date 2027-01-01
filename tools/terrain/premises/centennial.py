"""Centennial Center, Las Vegas. Six measured roofs and four parking fields.

Read the private OSM / USDA measurements only at survey time. Call add after
the other VPR1 contributors. No earlier receiver can be replaced here.
© OpenStreetMap contributors, ODbL 1.0. NAIP 126286, 2024-06-01.
"""

import hashlib
import json

import numpy as np
import shapely as sh
from scipy.spatial import cKDTree

from ..south_district.grid import utm
from .layers import STAMP, cells, city, paint, project, tile

DIGEST = "5068fbb09ad7b41b5f00a6fdb2add8519cc686f603f78653d4e3734083aba99f"
ORIGIN = (655000, 4015000)  # UTM 11N
TAPS = (np.arange(4) + 0.5) / 4 - 0.5


def _local(x, y):
    east, north = utm(x, y)
    return east - ORIGIN[0], north - ORIGIN[1]


def _samples(g):
    # The survey's cells() returns the covered native samples, including
    # holes. Resolve thin features within those cells before reducing to RGB.
    x, y, taps = cells(project(sh.transform(g, lambda p: p + ORIGIN)))
    dx, dy = np.meshgrid(TAPS, TAPS)
    e, n = _local(x[:, None] + dx.ravel(), y[:, None] + dy.ravel())
    return x, y, e, n, taps


def _roof(row, survey):
    g = sh.Polygon(row["outline"])
    x, y, e, n, taps = _samples(g)
    h = row["rise"]
    # Use exactly the same tie rounding as premises.stores.hosts.
    top = y - round(h / 2)
    keep = (survey.rise(x, y) == h) & np.where(
        city(x, top), taps >= 3, survey.kind(x, top) == 3
    )
    inside = sh.contains_xy(g, e, n)
    edge = inside & ~sh.contains_xy(g.buffer(-1.05), e, n)
    delta = edge[..., None] * np.array([-22.0, -20.0, -17.0])
    # Move the broad roof toward its own tempered NAIP sample. Preserve
    # grain, existing trim and the mixed receivers at the building edge.
    bias = (np.asarray(row["membrane"]) - row["plate"]) * 0.44
    delta[sh.contains_xy(g.buffer(-2.1), e, n)] += np.clip(bias, -17, 13)

    # The smaller repeated fittings and wider equipment groups have
    # different profiles. Draw short seams around the measured caps, never
    # the direction or luminance of any dark cast in the source image.
    fittings = np.asarray(row["fittings"])
    tree = cKDTree(fittings[:, :2])
    _, idx = tree.query(np.stack((e, n), -1), workers=1)
    u, v, a, b, large = np.moveaxis(fittings[idx], -1, 0)
    dist = np.maximum(abs(e - u) / a, abs(n - v) / b)
    rim = np.where(dist < 0.56, 5 - 12 * large, -32 - 8 * large)
    delta += (rim * (dist < 1.0))[..., None] * [1.0, 0.95, 0.85]

    # On the north projection at Home Depot the pale transverse strips
    # separate green-gray panels. Walmart has a different, lighter south cap.
    if row["way"] == 973292507:
        u = e + 0.021 * (n - 252)
        panel = (u > 686.7) & (u < 710.7) & (n > 251.7)
        strips = np.min(abs(u[..., None] - [689.6, 692.5, 705.1, 708.4]), -1)
        delta[panel] += [-42, -22, -8]
        delta[panel & (strips < 0.65)] += [23, 15, 9]
    elif row["way"] == 689792410:
        panel = (e > 343.3) & (n < 368.5) & (n > 344.0)
        delta[panel] += [-20, -10, -6]

    # VPR1 signed corrections leave every night sample and the registration
    # of the moving sun alone. Do not transfer a wing to a different rise.
    tint = np.clip((delta * inside[..., None]).mean(1), -38, 13)
    keep &= np.max(abs(tint), axis=1) >= 1.5
    return x, top, paint(128 + tint), 0, keep * 166, h + 128


def _islands(plot, survey):
    patches = [sh.Polygon(ring) for _, ring in plot["leaves"]]
    denser = sh.union_all(
        [g for g, (value, _) in zip(patches, plot["leaves"]) if value >= 26]
    )
    plants = sh.union_all(patches)
    strips = sh.union_all(
        [
            sh.LineString([(x, y), (u, v)]).buffer(w * 0.5)
            for x, y, u, v, w in plot["bands"]
        ]
    )
    x, y, e, n, _ = _samples(sh.union(plants, strips))
    foliage = sh.contains_xy(plants, e, n)
    green = foliage.mean(1)
    dark = sh.contains_xy(denser, e, n).mean(1)
    curb = (sh.contains_xy(strips, e, n) & ~foliage).mean(1)
    # Translucent, unlit planting and two measured divider runs only.
    # Do not stamp a parking texture across the remaining asphalt.
    weight = green * 86 + curb * 80
    blend = (green * 86 / np.maximum(weight, 1))[:, None]
    leaf = [114, 122, 89] - dark[:, None] * [20, 12, 15]
    day = leaf * blend + [182, 171, 148] * (1 - blend)
    # Only dark, low-chroma Summerlin receivers have a stable ambient band.
    # The basin recomputes road albedo at night. Keep that result intact.
    levels = {(u, v): band for u, v, band in plot["quiet"]}
    ambient = np.array([levels.get(pt, -1) for pt in zip(x, y)])
    town = city(x, y)
    signed = (ambient < 0) | ~town
    palette = [[0, 0, 0], [29, 31, 38], [36, 39, 45], [43, 45, 51], [48, 50, 56]]
    night = np.array(palette)[np.where(signed, 0, ambient + 1)]
    tint = 128 + [16, 14, 9] * (1 - blend) - [52, 23, 39] * blend
    day[signed] = tint[signed]
    clear = (survey.rise(x, y) == 0) & (town | np.isin(survey.kind(x, y), [0, 1, 4]))
    alpha = np.rint(weight * clear).astype(int)
    return x, y, paint(day), paint(night), alpha, signed * 128


def add(layer, survey, root):
    """Append only new VPR1 cells. The same input may safely be called twice."""
    raw = (root / "centennial.json").read_bytes()
    if hashlib.sha256(raw).hexdigest() != DIGEST:
        raise ValueError("Unmatched Centennial Center measurements")
    data = json.loads(raw)
    if data["stamp"] != STAMP:
        raise ValueError("Unmatched Nevada survey")
    roads = sh.union_all(
        [sh.LineString(line).buffer(radius) for _, radius, line in data["corridors"]]
    )
    sh.prepare(roads)
    items = {f"w{r['way']}": _roof(r, survey) for r in data["roofs"]}
    items.update({p["name"]: _islands(p, survey) for p in data["plots"]})
    # Protect actual projected positions on both sides of the Summerlin
    # boundary. Layer.finish normally gives later contributors priority.
    parts = [part["key"] for sheet in layer.parts for part in sheet]
    prior = np.concatenate(parts) if parts else np.empty(0, dtype="u4")
    touched = np.concatenate([tile(x, y) for x, y, *_ in items.values()])
    occupied = set(prior[np.isin(prior >> 16, np.unique(touched))])
    audit = {}
    for name, (x, y, day, night, alpha, rise) in items.items():
        keys = tile(x, y) * 65536 + (y % 256) * 256 + x % 256
        keep = np.array([k not in occupied for k in keys])
        keep &= ~sh.intersects_xy(roads, *_local(x, y))
        audit[name] = layer.add(x, y, day, night, alpha * keep, rise)
        occupied.update(keys[keep & (alpha > 0)])
    return audit
