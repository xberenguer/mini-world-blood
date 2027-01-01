"""Surface parking in the Vegas valley. Use the checked district panels.

© OpenStreetMap contributors (ODbL) for individual parking and aisle
geometry. USDA NAIP, May and June 2024, for pavement families, surviving
vegetation and the location of the covered banks. No aerial textures,
parked cars, lamps or fixed cast shadows. Colours and stripe widths are
display approximations. All distances are in UTM 11N metres.
"""

from itertools import pairwise
from pathlib import Path

import numpy as np
import shapely as sh
from PIL import Image
from scipy import ndimage as nd

from ..south_district.grid import utm
from . import districtsurvey as ds
from .ballfields import _clear
from .blocksun import Footprints
from .districts import grain, group
from .layers import cells, paint, project

# Pavement RGB and centres of adjacent stall stripes. Each checked lot
# has its own measured boundary and circulation geometry. The southern
# construction pad at Town Square is deliberately outside this list.
GROUPS = {
    "AirportIndustry": {
        k: ((63, 67, 72), 2.82)
        for k in (
            196825910,
            196825911,
            196825912,
            196825913,
            196825914,
            196825916,
            196825917,
            196825918,
            196825920,
            196825921,
            196825922,
        )
    },
    "Durango": {1431531390: ((76, 80, 81), 2.85)},
    "Centennial": {
        1152521415: ((115, 112, 106), 2.82),
        1152521401: ((102, 101, 102), 2.82),
        1246712989: ((66, 72, 78), 2.78),
    },
    "Craig": {1197492199: ((126, 119, 109), 2.84)},
    "PaloVerde": {27574815: ((114, 111, 107), 2.78)},
    "Fertitta": {718250404: ((69, 72, 76), 2.80)},
    "BlueDiamond": {196809109: ((81, 80, 79), 2.76)},
    "SpringValley": {238463139: ((109, 107, 102), 2.8)},
    "ElCamino01": {136536969: ((84, 82, 79), 2.78)},
}


def _plans(root, name):
    lots, aisles, held = {}, [], []
    for key, _, tags, xy in ds.read(root, name + "-osm"):
        if key in GROUPS[name]:
            area = sh.Polygon(xy)
            if (
                tags.get("amenity") != "parking"
                or tags.get("parking", "surface") != "surface"
                or xy[0] != xy[-1]
                or not area.is_valid
            ):
                raise ValueError(f"Recheck open parking at {key}")
            lots[key] = area
        elif tags.get("service") == "parking_aisle" and len(xy) >= 2:
            aisles.append(sh.LineString(xy))
        elif ("highway" in tags or "railway" in tags) and len(xy) >= 2:
            held.append(project(sh.LineString(xy)).buffer(ds.pavement(tags) + 0.2))
        elif (
            "building" in tags or "building:part" in tags or "man_made" in tags
        ) and len(xy) > 2:
            held.append(project(sh.Polygon(xy)).buffer(0.5))
    if lots.keys() != GROUPS[name].keys():
        raise ValueError(f"Missing registered lot in {name}")
    return lots, aisles, held


def _segments(area, aisles):
    result = []
    for line in sh.intersection(area, aisles):
        for path in sh.get_parts(line):
            if path.geom_type != "LineString" or path.length < 4:
                continue
            p = sh.get_coordinates(path)
            for a, b in pairwise(p):
                length = np.linalg.norm(b - a)
                if length >= 1.5:
                    result.append((a, (b - a) / length, length))
    if len(result) < 3:
        raise ValueError("Unregistered circulation")
    return result


def _banks(e, n, lines, spacing):
    # Project each tap onto the closest finite centreline. Short links
    # contribute to the drive only. Leave the heads of the aisles open.
    near = np.full_like(e, 1.0e6)
    phase = np.zeros_like(e)
    inside = np.zeros(e.shape, bool)
    for (x, y), (ux, uy), length in lines:
        dx, dy = e - x, n - y
        run = dx * ux + dy * uy
        side = dx * uy - dy * ux
        gap = np.hypot(side, run - run.clip(0, length))
        hit = gap < near
        near[hit] = gap[hit]
        inside[hit] = (length > 21) & (run[hit] > 2) & (run[hit] < length - 2)
        phase[hit] = run[hit]
    bay = inside & (near >= 3.25) & (near < 8.8)
    stripe = bay & ((phase + 0.13) % spacing < 0.26)
    spine = inside & (abs(near - 8.58) < 0.33)
    return near, bay, stripe, spine


def _islands(spec, bands, lot, key):
    west, bottom, width, height, step = spec["region"]
    north = bottom + height * step
    l, b, r, t = lot.bounds
    i0 = max(0, int((l - west) / step) - 3)
    j0 = max(0, int((north - t) / step) - 3)
    crop = np.s_[
        j0 : min(height, int((north - b) / step) + 4),
        i0 : min(width, int((r - west) / step) + 4),
    ]
    red, green, blue = bands[0][crop].transpose(2, 0, 1)
    ir = bands[1][crop]
    # Treat clusters of positive near-IR response as planted islands.
    # The long blue canopies at Palo Verde are a separate survey. Mask
    # their whole footprints including mixed edge cells.
    growth = group(
        ((ir - red) * 100 > 25 * (ir + red)) & (ir > 90) & (green >= red - 2), 9
    )
    labels = nd.binary_closing(growth, iterations=1).astype("u1")
    if key == 27574815:
        roof = group((blue > red + 20) & (red < 100), 45)
        labels[nd.binary_dilation(roof, iterations=2)] = 2
    return labels, west + i0 * step, north - j0 * step, step


def _ink(x, y, area, lines, finish, mask):
    labels, west, north, step = mask
    v, u = (np.indices((6, 6)).reshape(2, -1) - 2.5) / 6
    e, n = utm(x[:, None] + u, y[:, None] + v)
    a = np.floor((e - west) / step).astype(int)
    b = np.floor((north - n) / step).astype(int)
    covered = (a >= 0) & (b >= 0) & (a < labels.shape[1]) & (b < labels.shape[0])
    land = np.zeros_like(a)
    land[covered] = labels[b[covered], a[covered]]
    sh.prepare(area)
    valid = covered & sh.contains_xy(area, e, n)
    base, spacing = finish
    near, bay, stripe, spine = _banks(e, n, lines, spacing)
    # Pavement and paint are resolved together. Sample the thin stripes
    # over a whole cell so that panning cannot switch the pattern on/off.
    drive = np.clip(3.5 - near, 0, 1)
    tone = bay * 5 + stripe * 68 + spine * 43 - drive * 11
    taps = np.array(base) + tone[..., None]
    green = (land == 1) & (near > 3.3)
    taps[green] = [78, 93, 56]
    active = valid.sum(axis=1)
    rgb = (taps * valid[..., None]).sum(axis=1) / np.maximum(1, active[:, None])
    rgb += grain(x, y)[:, None] * 0.5
    weight = np.where(
        (active >= 10) & ~(land == 2).any(axis=1), np.rint(active * 193 / 36), 0
    )
    return paint(rgb), weight


def add(layer, survey, root):
    west = Footprints(west=True)
    west.restore(Path(survey.sun.filename).parent, survey.west[0])
    panels = ds.panels(root)
    report = {}
    for name, locations in GROUPS.items():
        spec = panels[name]
        bands = []
        for band in ("rgb", "nir"):
            with Image.open(ds.checked(root / f"{name}-{band}.png", spec[band])) as im:
                if im.size != tuple(spec["region"][2:4]):
                    raise ValueError(f"Wrong {name} panel")
                bands.append(np.asarray(im, dtype="i2"))
        lots, aisles, holds = _plans(root, name)
        index = sh.STRtree(holds)
        for key, finish in locations.items():
            area = lots[key]
            plan = project(area)
            lines = _segments(area, aisles)
            guard = sh.union_all(index.geometries[index.query(plan.buffer(1))])
            sh.prepare(guard)
            x, y, _ = cells(plan)
            free = _clear(layer, survey, west, x, y)
            free &= ~sh.intersects(guard, sh.box(x - 0.5, y - 0.5, x + 0.5, y + 0.5))
            x, y = x[free], y[free]
            mask = _islands(spec, bands, area, key)
            day, alpha = _ink(x, y, area, lines, finish, mask)
            n = layer.add(x, y, day, 0, alpha, 0)
            if n < 25:
                raise ValueError(f"Recheck lot and existing ground for {key}: {n}")
            report[key] = n
    return {"lots": len(report), "total": sum(report.values()), "surfaces": report}
