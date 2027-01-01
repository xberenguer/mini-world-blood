"""Offline extension of yardlinks to additional registered Nevada grid squares.

Place beside yardlinks or import from the private directory. Call after all
higher resolution passes. Supply these read-only children under the section
root (symlinks suffice): gridvectors/manifest.json and clips, older/ with
camino.json and regions.json, aerial/ with requests.csv and hashes.csv, and
naip24/ with verified.jsonl. The last two directories contain the local TIFFs.

eligible(root) gives a reproducible ranked inventory from metadata alone.
add(layer, survey, root) tries the four best new areas for each plate.
Use names=... to choose exact GridX_Y names instead. caps=(city,rim) can
lower the TOTAL record ceilings. A tile that cannot fit is omitted whole.
No atlas, scratch rasters, source images or derived geometry are written.
USDA NAIP 2024, Overture Buildings and OpenStreetMap contributors (ODbL).
"""

import json
from pathlib import Path

import numpy as np
import rasterio
import shapely as sh
from rasterio.windows import Window
from scipy.ndimage import distance_transform_cdt

from tools.terrain.premises import (
    districts,
    layers,
    spectrum,
    valleypools,
    westblocks,
    yardlinks,
)
from tools.terrain.premises import districtsurvey as ds

STEP = 2000
PAD = 180
HALO = 80
# Leave 2 MiB per plate for independent road details.
LIMIT = (
    layers.MAX_PLATE - 2 * 1024**2 - 32 - 4 * (layers.NC + 1) - 4
) // layers.RECORD.itemsize
PINS = {
    "gridvectors/manifest.json": "ff49b6d4918abeb74fd7b115a27ef667b9fa468f677d9d922ee3b0b9e59f3591",
    "aerial/hashes.csv": "5e5aebf90ddd671521e9c76f2d113228f7040c75e137a5734665a7be163a9755",
    "aerial/requests.csv": "39eadd41f9b67151daa24f5ae701fcae4222bd03bd1387acc917161f993c0a20",
    "naip24/verified.jsonl": "4f4988ee0fe4aee0761c2da1a4facf82e5142b94a0c33cbdeac0098f37734689",
}
WEST = "2919446bcdf56ad6f039e07f27e204470dcbf1a59b2ed3f15b408126fa54995a"
BOUNDS = ("left", "bottom", "right", "top")


def _old(root):
    """All earlier districts plus the westblocks ownership interiors."""
    ds.checked(Path(westblocks.__file__).with_suffix(".txt"), WEST)
    west, _ = westblocks.sheets()
    older = ds.panels(root / "older")
    if len(west) != 20 or set(older) != set(districts.REGIONS + districts.EXTRA):
        raise ValueError("Unexpected older district set")
    boxes = []
    for specs, guard in ((older, 0), (west, westblocks.GUARD)):
        for spec in specs.values():
            x, y, w, h, s = spec["region"]
            boxes.append(
                sh.box(x + guard, y + guard, x + w * s - guard, y + h * s - guard)
            )
    return sh.union_all(boxes)


def _origin(name, spec):
    a, b, c, d = spec["bounds"]
    x, y = a + PAD, b + PAD
    if (
        name != f"Grid{x}_{y}"
        or x % STEP
        or y % STEP
        or (c, d) != (x + STEP + PAD, y + STEP + PAD)
        or spec["buildings"] < 8
        or min(spec["rows"][t] for t in ("osm", "overture")) <= 0
    ):
        raise ValueError(f"Bad grid registration {name}")
    return x, y


def _sources(root):
    items = []
    for directory, row in valleypools.registers(root / "aerial", root / "naip24"):
        bounds = tuple(float(row[k]) for k in BOUNDS)
        if not str(row["date"]).startswith("2024") or float(row["valid"]) != 1:
            raise ValueError("Unexpected NAIP edition")
        footprint = sh.transform(
            sh.box(*bounds), valleypools.UTM.transform, interleaved=False
        )
        items.append((directory, row, footprint))
    # Use the finer 1.5 m register before 2 m. Ties have a stable owner.
    items.sort(key=lambda p: (p[0].name != "naip24", -int(p[1]["date"]), p[1]["key"]))
    return items


def _plan(specs, imagery, old):
    """Use actual new area and surveyed density, never a guessed fill ratio."""
    coverage = sh.union_all([p for _, _, p in imagery]).difference(old)
    city = sh.box(-6243, -1664, 4893, 3200)
    result = {}
    for name, spec in specs.items():
        x, y = _origin(name, spec)
        free = sh.intersection(sh.box(x, y, x + STEP, y + STEP), coverage)
        area = round(free.area)
        if not area:
            continue
        projected = layers.project(free)
        inner = round(area * projected.intersection(city).area / projected.area)
        result[name] = {
            "buildings": spec["buildings"],
            "new_m2": area,
            "city_m2": inner,
            "rim_m2": area - inner,
        }
        # A fragment at the edge should not require a full 2 km raster.
        # Round outward. The exact source and historical masks still decide.
        a, b, c, d = free.bounds
        result[name]["window"] = (
            int(np.floor(a)),
            int(np.floor(b)),
            int(np.ceil(c)),
            int(np.ceil(d)),
        )
    return dict(
        sorted(
            result.items(), key=lambda t: (-t[1]["buildings"] * t[1]["new_m2"], t[0])
        )
    )


def _catalog(root):
    for filename, sha in PINS.items():
        ds.checked(root / filename, sha)
    specs = json.loads((root / "gridvectors/manifest.json").read_bytes())
    old = _old(root)
    imagery = _sources(root)
    return specs, old, imagery, _plan(specs, imagery, old)


def eligible(root):
    """Ranked metadata, including the default shortlist. Areas are estimates."""
    plan = _catalog(Path(root))[-1]
    chosen = set(_select(plan, None))
    return {name: row | {"default": name in chosen} for name, row in plan.items()}


def _select(plan, names):
    if names is not None:
        names = tuple(names)
        chosen = set(names)
        if len(names) != len(chosen) or chosen - plan.keys():
            raise ValueError("Duplicate or ineligible grid")
    else:
        chosen = set()
        for key in ("city_m2", "rim_m2"):
            ranked = sorted(
                (k for k in plan if plan[k][key]),
                key=lambda k: (-plan[k]["buildings"] * plan[k][key], k),
            )
            chosen.update(ranked[:4])
    return [k for k in plan if k in chosen]


def _check(src, row):
    tr = src.transform
    if (
        src.crs != rasterio.crs.CRS.from_epsg(3857)
        or src.count != 4
        or set(src.dtypes) != {"uint8"}
        or (src.width, src.height) != (int(row["width"]), int(row["height"]))
        or tr.b
        or tr.d
        or not 1.49 <= tr.a <= 2.01
        or abs(tr.a + tr.e) > 0.02
        or not np.allclose(
            src.bounds, [float(row[k]) for k in BOUNDS], rtol=0, atol=0.1
        )
    ):
        raise ValueError(f"Unregistered four-band image {row['key']}")


def _collect(taps, src, east, north, dx, dy, index):
    """Contribute only real in-bounds pixels. Adjacent sources can finish a tap set."""
    t = src.transform
    cols = (east[index] - t.c) / t.a
    rows = (north[index] - t.f) / t.e
    dc, dr = dx / t.a, dy / t.e
    x = max(0, int(np.floor(cols.min() + dc.min())))
    y = max(0, int(np.floor(rows.min() + dr.min())))
    w = min(src.width, int(np.floor(cols.max() + dc.max())) + 1) - x
    h = min(src.height, int(np.floor(rows.max() + dr.max())) + 1) - y
    if w <= 0 or h <= 0:
        return
    # A zero return in any band is not evidence. A missing band, a mask or
    # an out-of-bounds tap cannot be replaced by clamping to another pixel.
    pixels = src.read(window=Window(x, y, w, h), masked=True).filled(0)
    pixels = np.ascontiguousarray(np.moveaxis(pixels, 0, -1)).reshape(-1, 4)
    for i in range(9):
        c = np.floor(cols + dc[i]).astype("i4") - x
        r = np.floor(rows + dr[i]).astype("i4") - y
        ok = (c >= 0) & (c < w) & (r >= 0) & (r < h) & (taps[i, index, 3] == 0)
        values = pixels[r[ok] * w + c[ok]]
        hit = np.all(values != 0, axis=1)
        taps[i, index[ok][hit]] = values[hit]


def _classes(taps):
    """Same four medians and five votes as spectrum.sample, across TIFF joins."""
    ok = np.all(taps[:, :, 3] != 0, axis=0)
    result = np.zeros((len(ok), 9), "i2")
    for start in range(0, len(ok), 16384):
        q = slice(start, start + 16384)
        v = taps[:, q]
        result[q, :4] = spectrum._median9(v)
        r, g, b, f = np.ascontiguousarray(v.transpose(2, 0, 1), dtype="i2")
        clear = (f > 21) & (r + g + b > 151)
        green = (f - r) * 100 > 24 * (f + r)
        pool = (b > r + 25) & (g > r + 19) & (f < g - 11) & (b > 80)
        solid = clear & ~green & ~pool
        neutral = (abs(r - g) < 18) & (abs(g - b) < 19) & (abs(r - b) < 22)
        for j, mask in enumerate(
            (
                green & clear,
                pool,
                solid & neutral,
                solid & (r > b + 24) & (r > g + 4),
                clear,
            ),
            4,
        ):
            result[q, j] = mask.sum(axis=0, dtype="i2")
    result[~ok] = 0
    return result.T


def _web(e, n):
    return valleypools.UTM.transform(e, n, direction="INVERSE")


def _measure(geo, imagery):
    # Transform the actual receivers and the same thirds of a lattice step as
    # Geometry.spectrum. Each TIFF has its own independently checked x/y scale.
    e, n = _web(geo.e, geo.n)
    x, y = np.mean(geo.x), np.mean(geo.y)
    v, u = np.mgrid[-1:2, -1:2].reshape(2, 9) / 3
    a, b = _web(*ds.utm(x, y))
    du, dv = _web(*ds.utm(x + u, y + v))
    dx, dy = du - a, dv - b
    taps = np.zeros((9, len(e), 4), "u1")
    window = sh.box(geo.e.min(), geo.n.min(), geo.e.max(), geo.n.max()).buffer(5)
    for directory, row, extent in imagery:
        if not extent.intersects(window):
            continue
        l, s, r, t = (float(row[k]) for k in BOUNDS)
        chosen = np.flatnonzero(
            (e + dx.max() >= l)
            & (e + dx.min() < r)
            & (n + dy.max() > s)
            & (n + dy.min() <= t)
        )
        chosen = chosen[~np.all(taps[:, chosen, 3] != 0, axis=0)]
        if not len(chosen):
            continue
        path = ds.checked(directory / (row["key"] + ".tif"), row["sha256"])
        with rasterio.open(path) as src:
            _check(src, row)
            _collect(taps, src, e, n, dx, dy, chosen)
    return _classes(taps)


class _Grid(ds.Geometry):
    def spectrum(self, root):
        return self.band


def _owned(e, n, x, y, old):
    return (
        (e >= x)
        & (e < x + STEP)
        & (n >= y)
        & (n < y + STEP)
        & ~sh.intersects_xy(old, e, n)
    )


def _protect_lift(cells, old):
    # Roof pixels move up by as much as six lattice cells. A source outside a
    # historic survey does not grant permission to paint into it.
    rise = cells["night"] >> 24
    lifted = np.flatnonzero((rise > 0) & (rise < 128))
    if not len(lifted):
        return cells
    keys = cells["key"][lifted]
    x = layers.LEFT + ((keys >> 16) % 128 * 256 + keys % 256).astype("i4")
    y = layers.TOP + ((keys >> 16) // 128 * 256 + (keys >> 8) % 256).astype("i4")
    keep = np.ones(len(cells), bool)
    keep[lifted] = ~sh.intersects_xy(old, *ds.utm(x, y))
    return cells[keep]


def _panel(folder, name, spec, old, imagery, survey, runs, window):
    x, y = _origin(name, spec)
    # The clip includes whole padded features. Keep the collar for component
    # sizes and roof medians, but only a core receiver can generate paint.
    a, b, c, d = window
    region = [a - HALO, b - HALO, c - a + 2 * HALO, d - b + 2 * HALO, 1.0]
    geo = _Grid(name, spec | {"region": region})
    keys = yardlinks._window(runs, geo)
    geo.visible = _owned(geo.e, geo.n, x, y, old)
    geo.visible &= ~districts.taken(keys, geo.x, geo.y)
    geo.layout(folder)
    geo.band = _measure(geo, imagery)
    # Coarse colour is useful for plants, paving and roof groups. Do not
    # infer new pool plans, geometry, solar heights or lights from it.
    observed = geo.band[8] >= 6
    audit = {"observed": int(np.count_nonzero(observed & geo.visible))}
    geo.visible &= observed & (geo.band[5] < 2)
    # Fade only toward unsupported imagery, not a shared 2 km ownership line.
    support = geo.field(geo.band[3] > 0)
    distance = distance_transform_cdt(support)[geo.take]
    geo.edge = np.minimum(96, 3 + 5 * distance)
    del support, distance, observed
    panel = layers.Layer()
    if geo.visible.any():
        audit.update(
            districts.surface(panel, survey, folder, geo, keys, (), yards=True)
        )
    del geo
    groups = [
        _protect_lift(yardlinks._receivers(parts, keys), old)
        if parts
        else np.empty(0, dtype=layers.RECORD)
        for parts in panel.parts
    ]
    return groups, {k: int(v) for k, v in audit.items()}


def add(layer, survey, root, *, names=None, caps=(LIMIT, LIMIT)):
    """One atomic, bounded batch. Only city/rim/total count new unique records."""
    root = Path(root)
    if len(caps) != 2 or any(type(n) is not int or not 0 <= n <= LIMIT for n in caps):
        raise ValueError("Bad VPR1 ceilings")
    specs, old, imagery, plan = _catalog(root)
    chosen = _select(plan, names)
    sh.prepare(old)
    # Count raw prior rows conservatively even if another section duplicated
    # an address. Avoid building any map-wide deduplication table here.
    room = [
        max(0, n - sum(map(len, parts)))
        for n, parts in zip(caps, layer.parts, strict=True)
    ]
    runs = yardlinks._index(layer)
    staged = layers.Layer()
    report = {}
    with rasterio.Env(GDAL_CACHEMAX=8 * 1024**2, GDAL_NUM_THREADS="1"):
        for name in chosen:
            row = report[name] = {"city": 0, "rim": 0, "total": 0}
            if not any(room):
                row["limited"] = 1
                continue
            groups, audit = _panel(
                root / "gridvectors",
                name,
                specs[name],
                old,
                imagery,
                survey,
                runs,
                plan[name]["window"],
            )
            row.update(audit)
            sizes = list(map(len, groups))
            if any(n > left for n, left in zip(sizes, room, strict=True)):
                row.update(limited=1, omitted=sum(sizes))
                continue
            for i, cells in enumerate(groups):
                if len(cells):
                    runs.append(cells["key"])
                    staged.parts[i].append(cells)
                    room[i] -= len(cells)
            row.update(city=sizes[0], rim=sizes[1], total=sum(sizes))
    # A damaged late source never publishes a partial selection.
    for parts, additions in zip(layer.parts, staged.parts, strict=True):
        parts.extend(additions)
    return report
