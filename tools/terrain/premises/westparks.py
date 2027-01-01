"""Spring Valley High School, south diamonds and east hard courts only.

USDA NAIP 126223, 16 May 2024. Use class boundaries, never acquisition
brightness, shadows or objects. Court dimensions and centres in UTM 11N
metres from 656000, 3998000. © OpenStreetMap contributors (ODbL).
"""

from pathlib import Path
from types import SimpleNamespace

import numpy as np
import shapely as sh
from PIL import Image
from scipy import ndimage as nd

from ..south_district.grid import utm
from . import districtsurvey as ds
from .blocksun import Footprints
from .collegelot import _ownership
from .districts import group
from .layers import cells, paint, project

DIAMONDS = (64128582, 238463154)
HOOPS = (238463140, 238463142, 238463143, 238463151, 238463152, 238463153)
TENNIS = (238463141, *range(238463144, 238463151))
STADIUM = 238463136
CROP = (520, 780, 940, 1024)


def _plans(root):
    ways = {}
    hold = []
    for key, _, tags, points in ds.read(root, "SpringValley-osm"):
        if key in (*DIAMONDS, *HOOPS, *TENNIS):
            ways[key] = sh.Polygon(points)
        elif key == STADIUM or "building" in tags:
            hold.append(project(sh.Polygon(points)).buffer(0.4))
        elif "highway" in tags or "railway" in tags:
            hold.append(project(sh.LineString(points)).buffer(ds.pavement(tags) + 0.1))
    if len(ways) != 16 or not all(g.is_valid for g in ways.values()):
        raise ValueError("Spring Valley sports footprint mismatch")
    guard = sh.union_all(hold)
    sh.prepare(guard)
    return ways, guard


def _fields(root, ways):
    meta = ds.panels(root)["SpringValley"]
    if meta["region"] != [656264, 3998130, 1320, 1260, 0.6]:
        raise ValueError("Spring Valley registration changed")

    def band(name):
        p = ds.checked(root / ("SpringValley-" + name + ".png"), meta[name])
        with Image.open(p) as im:
            if im.size != (1320, 1260):
                raise ValueError("Wrong Spring Valley dimensions")
            return np.asarray(im.crop(CROP), dtype="i2")

    r, g, b = band("rgb").transpose(2, 0, 1)
    ir = band("nir")
    west = 656264 + 0.6 * CROP[0]
    north = 3998886 - 0.6 * CROP[1]
    j, i = np.indices(r.shape)
    e, n = west + 0.6 * (i + 0.5), north - 0.6 * (j + 0.5)
    big, small = (ways[k] for k in DIAMONDS)
    main = sh.contains_xy(big, e, n)
    east = sh.contains_xy(small, e, n)
    # The mapped west outline generally follows the inside of the
    # warning track. Extend only along connected bands of red mineral.
    edge = sh.contains_xy(big.buffer(6), e, n) & ~main
    warm = (r - g > 26) & (r - b > 32) & (g > 49)
    rim = group(edge & warm, 75)
    red = group(warm & main, 35)
    clay = group(warm & east, 150)
    if not (2400 < red.sum() < 3200 and 2900 < clay.sum() < 3600):
        raise ValueError("Diamond clay registration changed")
    # Separate the more worn eastern grass from the green outfield.
    # Only broad vegetation regions survive. No dark photographic tones.
    dry = nd.uniform_filter(((ir - r) * 5 < ir + r).astype("f4"), size=13) > 0.52
    label = np.zeros_like(r, dtype="u1")
    label[main] = 1
    label[east] = 2
    label[east & dry] = 3
    label[rim] = 4
    label[red | clay] = 5
    return label, west, north


def _courts(e, n, tennis):
    # Two banks of four green tennis courts, adjoining two banks of
    # three grey basketball courts. Centre lines follow the slight skew
    # of the slab. Use fractional stripe coverage at the native scale.
    if tennis:
        x = np.minimum.reduce(
            [np.abs(e - c + 0.014 * (n - 636)) for c in (749, 763.6, 778.4, 793)]
        )
        y = np.abs(np.abs(n - 636.4 - 0.014 * (e - 771)) - 18.35)
        inside = (x <= 5.4) & (y <= 11.9)
        lines = ((np.minimum(abs(x - 5.4), abs(x - 4.1)) < 0.24) & (y < 12)) | (
            (abs(y - 11.9) < 0.25) & (x < 5.5)
        )
        lines |= ((abs(y - 6.35) < 0.23) & (x < 4.1)) | ((x < 0.22) & (y < 6.35))
        rgb = np.where(inside[..., None], [76, 103, 83], [112, 140, 91])
        rgb = np.where((inside & (y < 0.3))[..., None], [65, 76, 63], rgb)
    else:
        x = np.minimum.reduce(
            [np.abs(e - c + 0.013 * (n - 569)) for c in (753.3, 772.7, 792.2)]
        )
        y = np.abs(np.abs(n - 569.5 - 0.013 * (e - 773)) - 14.3)
        inside = (x < 7.65) & (y < 13.2)
        lines = (np.abs(x - 7.65) < 0.28) & (y < 13.3)
        lines |= ((np.abs(y - 13.2) < 0.28) | (y < 0.24)) & (x <= 7.65)
        lines |= inside & (
            (abs(np.hypot(x, y) - 1.9) < 0.22)
            | (abs(np.hypot(x, y - 11.7) - 6.3) < 0.24)
        )
        lines |= (y > 7.45) & (y < 13.2) & (abs(x - 1.85) < 0.22)
        rgb = np.where(inside[..., None], [116, 118, 118], [128, 128, 124])
    return np.where(lines[..., None], [169, 172, 156], rgb)


def add(layer, survey, root):
    """Add signed daytime material offsets to unoccupied west samples."""
    ways, guard = _plans(root)
    label, west, north = _fields(root, ways)
    # Read the existing VSW1 occupancy even when this section is run
    # without a mutable relief table. Never alter the solar grid.
    relief = getattr(layer, "relief", None)
    if not getattr(relief, "west", False):
        relief = Footprints(west=True)
        relief.restore(Path(survey.sun.filename).parent, survey.west[0])
    base = SimpleNamespace(parts=layer.parts, relief=relief)
    v, u = (np.indices((8, 8)).reshape(2, -1) - 3.5) / 8
    report = {}
    for name, keys in (
        ("diamonds", DIAMONDS),
        ("tennis", TENNIS),
        ("basketball", HOOPS),
    ):
        area = sh.union_all(
            [ways[k].buffer(6) if k == DIAMONDS[0] else ways[k] for k in keys]
        )
        x, y, _ = cells(project(area))
        free, canopy, old = _ownership(base, survey, x, y)
        keep = (
            free
            & ~canopy
            & (old == 0)
            & ~sh.intersects(guard, sh.box(x - 0.5, y - 0.5, x + 0.5, y + 0.5))
        )
        x, y = x[keep], y[keep]
        e, n = utm(x[:, None] + u, y[:, None] + v)
        if name == "diamonds":
            i = np.floor((e - west) / 0.6).astype(int)
            j = np.floor((north - n) / 0.6).astype(int)
            if np.any(
                (i < 0) | (j < 0) | (i >= label.shape[1]) | (j >= label.shape[0])
            ):
                raise ValueError("Short Spring Valley crop")
            t = label[j, i]
            palette = np.array(
                [
                    [0, 0, 0],
                    [85, 123, 53],
                    [112, 131, 66],
                    [148, 138, 93],
                    [171, 109, 65],
                    [195, 128, 79],
                ]
            )
            rgb = palette[t]
            active = t != 0
        else:
            active = sh.contains_xy(area, e, n)
            rgb = _courts(e - 656000, n - 3998000, name == "tennis")
        count = active.sum(1)
        target = (rgb * active[..., None]).sum(1) / np.maximum(1, count[:, None])
        # valley_rgb stores blue first. Signed ink retains solar and local
        # lighting while zero night RGB preserves the old evening survey.
        offset = 32 + 3 * ((y + 1664) * 2688 + x + 3555)
        current = survey.west[0][offset[:, None] + [2, 1, 0]].astype(int)
        tint = np.rint(target - current).clip(-128, 127)
        strength = np.rint(count * 224 / 64).astype(int)
        strength[(count < 4) | (np.abs(tint).max(1) < 3)] = 0
        report[name] = layer.add(x, y, paint(128 + tint), 0, strength, 128)
    return {"total": sum(report.values()), **report}
