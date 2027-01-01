"""Read-only numeric survey for the El Camino field-128 crop.

The pixel (x,y) is the centre of a native world cell at grade. The four
source map rays are (+/- 0.25, +/- 0.25). No image-space relief here.
"""

import gzip
import hashlib
import json
from dataclasses import dataclass
from pathlib import Path

import numpy as np
import shapely as sh
from PIL import Image
from pyproj import Transformer

from ..south_district.grid import utm, world

# Matched camera (-885,3419), visible window starts at (186,167).
# A 2128 by 1326 display crop in half-cells. Never output a gutter.
LEFT, TOP, WIDTH, HEIGHT = -349, 1793, 1064, 663
SHAPE = (HEIGHT, WIDTH)
Y, X = np.ogrid[TOP : TOP + HEIGHT, LEFT : LEFT + WIDTH]
ZONE = sh.Polygon(
    [
        utm(x, y)
        for x, y in ((-349.5, 1793), (714.5, 1793), (714.5, 2456), (-349.5, 2456))
    ]
)
PINS = {
    row.split()[1]: row.split()[0]
    for row in Path(__file__).with_name("sources.txt").read_text().splitlines()
    if row and not row.startswith("#")
}


def verified(path):
    with gzip.open(path) if path.suffix == ".gz" else path.open("rb") as stream:
        digest = hashlib.file_digest(stream, "sha256").hexdigest()
    if digest != PINS[path.name]:
        raise ValueError(f"Different survey input {path.name}")
    return path


def declarations(folder):
    spec = json.loads(verified(folder / "camino.json").read_text())
    assert sorted(spec) == ["ElCamino00", "ElCamino01", "ElCamino10", "ElCamino11"]
    for name, row in spec.items():
        i, j = int(name[-2]), int(name[-1])
        assert row["region"] == [
            657000 + 2040 * i,
            3992850 + 2016 * j,
            3600,
            3500,
            0.60,
        ]
        assert set(row["sources"]) == ({"126220"} if i else {"126220", "126223"})
        assert all(k.endswith("_11_060_20240516") for k in row["sources"].values())
        for band in ("rgb", "nir"):
            assert row[band] == PINS[f"{name}-{band}.png"]
    return spec


def project(g):
    return sh.transform(g, world, interleaved=False)


def features(folder):
    """The shared export duplicates records in its overlaps. Keep one."""
    ways, buildings = {}, {}
    q = ZONE.buffer(90)
    sh.prepare(q)
    for key in declarations(folder):
        with gzip.open(verified(folder / (key + "-osm.jsonl.gz")), "rt") as f:
            for line in f:
                num, _version, t, points = json.loads(line)
                if num in ways:
                    assert ways[num][0] == t
                    continue
                # A closed parking loop or footway is still a path,
                # unless it was explicitly exported as an area.
                stroke = ("highway" in t or "railway" in t) and "area:highway" not in t
                polygon = not stroke and len(points) >= 4 and points[0] == points[-1]
                g = sh.Polygon(points) if polygon else sh.LineString(points)
                if not g.is_valid:
                    g = sh.make_valid(g)
                if q.intersects(g):
                    ways[num] = (t, g)
        with gzip.open(verified(folder / (key + "-overture.jsonl.gz")), "rt") as f:
            for line in f:
                group, row, meta, wkb = json.loads(line)
                if (group, row) in buildings:
                    assert buildings[group, row][0] == meta
                    continue
                p = sh.from_wkb(wkb)
                if not p.is_valid:
                    p = sh.make_valid(p)
                if p.area > 0 and p.intersects(ZONE):
                    buildings[group, row] = (meta, p)
    assert all(
        k in ways for k in (27525093, 144461369, 144461359, 1008744069, 263420886)
    )
    assert len(buildings) == 3696
    return ways, buildings


@dataclass
class Ortho:
    e: np.ndarray
    n: np.ndarray
    # Robust, area-sampled measurements for classification only.
    rgbn: np.ndarray
    live: np.ndarray
    aqua: np.ndarray
    white: np.ndarray
    clear: np.ndarray
    neutral: np.ndarray
    sand: np.ndarray

    def bands(self):
        return np.moveaxis(self.rgbn.astype("i2"), 2, 0)


def aerial(folder):
    """One source panel in memory. Use the interior of each 60 cm pair.

    The 120 m E/W and 84 m N/S overlaps align at the pixel lattice. Each
    world cell belongs to the source whose centre is nearer. A 5 by 5
    footprint samples material fractions, not a light or colour texture.
    """
    e, n = utm(*np.broadcast_arrays(X, Y))
    e, n = np.asarray(e), np.asarray(n)
    data = Ortho(
        e, n, np.zeros((*SHAPE, 4), "u1"), *[np.zeros(SHAPE, "u1") for _ in range(6)]
    )
    count = np.zeros(SHAPE, "u1")
    dv, du = np.mgrid[-2:3, -2:3].reshape(2, 25) / 5.0
    # Change of the local UTM basis across the crop is under 2 mm per
    # tap. Check the actual worst corner before using a shared offset.
    ref_e, ref_n = utm(182.5, 2124.5)
    de, dn = utm(182.5 + du, 2124.5 + dv)
    de, dn = de - ref_e, dn - ref_n
    for x, y in ((-349, 1793), (-349, 2455), (714, 1793), (714, 2455)):
        a, b = utm(x + du, y + dv)
        c, d = utm(x, y)
        assert np.max(np.hypot(a - c - de, b - d - dn)) < 0.002
    for key, row in declarations(folder).items():
        x0, y0, w, h, step = row["region"]
        loc = ((e >= 659100) == (key[-2] == "1")) & ((n >= 3994908) == (key[-1] == "1"))
        count[loc] += 1
        jj, ii = np.nonzero(loc)
        with Image.open(verified(folder / (key + "-rgb.png"))) as photo:
            assert photo.mode == "RGB" and photo.size == (w, h)
            rgb = np.asarray(photo)
        with Image.open(verified(folder / (key + "-nir.png"))) as photo:
            assert photo.mode == "L" and photo.size == (w, h)
            nir = np.asarray(photo)
        for q in range(0, len(ii), 4096):
            j, i = jj[q : q + 4096], ii[q : q + 4096]
            u = np.floor((e[j, i, None] + de - x0) / step).astype("i4")
            v = np.floor(h - (n[j, i, None] + dn - y0) / step).astype("i4")
            if u.min() < 0 or u.max() >= w or v.min() < 0 or v.max() >= h:
                raise ValueError("Survey coverage lost")
            c = np.concatenate((rgb[v, u], nir[v, u, None]), axis=2)
            r, g, b, f = np.moveaxis(c.astype("i2"), 2, 0)
            good = (f > 17) & (r + g + b > 134)
            live = (f - r) * 100 > 24 * (f + r)
            water = (b > r + 22) & (g > r + 18) & (f < g - 8) & (b > 79)
            dry = good & ~water & ~live
            gray = (np.abs(r - g) < 18) & (np.abs(g - b) < 19)
            data.rgbn[j, i] = np.partition(c, 12, axis=1)[:, 12]
            data.live[j, i] = (live & good).sum(1)
            data.aqua[j, i] = water.sum(1)
            data.white[j, i] = (dry & (r > 194) & (g > 190) & (b > 172)).sum(1)
            data.clear[j, i] = good.sum(1)
            data.neutral[j, i] = (dry & gray).sum(1)
            data.sand[j, i] = (dry & (r > 146) & (r > b + 23) & (r > g + 4)).sum(1)
        del rgb, nir
    assert np.all(count == 1)
    return data


def point_controls(folder):
    """Local Clark County B22 cache, EPT levels 1 through 8.

    Return independent class-1 hits over a robust local class-2 ground
    plane. The neighbourhood has uneven EPT depth. Never fill a missing
    return from the nearest building. Discard both noise classes 7 and 18.
    """
    import laspy
    from scipy.spatial import cKDTree

    info = json.loads(verified(folder / "ept.json").read_text())
    assert info["srs"]["horizontal"] == "3857" and info["span"] == 128
    convert = Transformer.from_crs(3857, 32611, always_xy=True).transform
    rows = []
    for name in sorted(k for k in PINS if k.endswith(".laz")):
        las = laspy.read(
            verified(folder / "laz" / name), laz_backend=laspy.LazBackend.Lazrs
        )
        cl = np.asarray(las.classification)
        ok = ((cl == 1) | (cl == 2)) & ~np.asarray(las.withheld, dtype=bool)
        e, n = convert(np.asarray(las.x)[ok], np.asarray(las.y)[ok])
        x, y = world(e, n)
        inside = (
            (x > LEFT - 70)
            & (x < LEFT + WIDTH + 70)
            & (y > TOP - 70)
            & (y < TOP + HEIGHT + 70)
        )
        rows.append(
            np.column_stack(
                (e[inside], n[inside], np.asarray(las.z)[ok][inside], cl[ok][inside])
            )
        )
        del las
    xyz = np.concatenate(rows)
    dem = xyz[xyz[:, 3] == 2, :3]
    points = xyz[xyz[:, 3] == 1, :3]
    del rows, xyz
    tree = cKDTree(dem[:, :2])
    heights = []
    for start in range(0, len(points), 2048):
        pts = points[start : start + 2048]
        distances, k = tree.query(pts[:, :2], 12, workers=1)
        local = dem[k] - pts[:, None, :]
        xy = np.concatenate((local[:, :, :2], np.ones((*k.shape, 1))), axis=2)
        z = local[:, :, 2]
        weight = 1.0 / (distances + 2.0)
        for _ in range(2):
            w = (xy * weight[:, :, None]).transpose(0, 2, 1)
            coef = np.linalg.solve(w @ xy + np.eye(3) * 1e-8, (w @ z[:, :, None]))
            residual = np.abs((xy @ coef)[:, :, 0] - z)
            weight = weight / np.maximum(1.0, residual / 0.45)
        rise = -coef[:, 2, 0]
        ok = (
            (distances[:, 0] < 105)
            & (distances[:, -1] < 190)
            & (np.median(residual, axis=1) < 0.55)
            & (rise >= 2.0)
            & (rise <= 33.0)
        )
        heights.append(np.column_stack((pts[ok, :2], rise[ok], distances[ok, 0])))
    return np.concatenate(heights)
