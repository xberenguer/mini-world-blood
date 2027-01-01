"""6500 IKEA Way. The stair-step plan, sign and apron all have separate anchors."""

import numpy as np
import shapely as sh
from scipy import ndimage as nd

from ..south_district.grid import utm, world
from .layers import cells, paint, project
from .material import read, shape
from .roofs import STEP, source

ID = "w696050618"
LOT = "w1170366398"


def local(x, y):
    east, north = utm(x, y)
    return east - 654000, north - 3992000


def panels(g, cap, x, y):
    # Group surveyed PV strips by bay. Do not bake cloud cover, sun
    # direction, reflected hotspots or the survey's color into the art.
    key, arr = cap
    _, e, n, w, h = key
    bright = arr.astype(float).mean(axis=-1)
    j, i = np.indices((h, w))
    inside = sh.contains_xy(
        g.buffer(-2), e + (i + 0.5) * STEP, n + (h - j - 0.5) * STEP
    )
    dark = (bright < 237) & (bright > 148) & inside
    along = nd.uniform_filter(dark.astype(float), (2, 6))
    bank = nd.uniform_filter(((along > 0.38) & inside).astype(float), (4, 5))
    east, north = utm(x, y)
    return nd.map_coordinates(
        bank, [h - (north - n) / STEP - 0.5, (east - e) / STEP - 0.5], order=1
    )


def pavement(lot, shell, target, survey):
    # Surveyed parking rows on the west and south. The delivery bays
    # on the far side lie on a separate concrete apron. Keep the
    # receiving lanes wide enough to separate the diagonal dock cuts.
    x, y, a = cells(project(lot))
    e, n = local(x, y)
    u = e + 0.024 * (n - 930)
    v = n - 0.024 * (e - 760)
    west = (u > 616) & (u < 749) & (v > 797) & (v < 1056) & (v > 933 - 1.72 * (u - 628))
    south = (u > 751) & (u < 853) & (v > 796) & (v < 847) & (v > 796 + 0.85 * (u - 818))
    north = (u > 620) & (u < 913) & (v > 1056) & (v < 1081)
    dock = (u > 875) & (u < 913) & (v > 875) & (v < 1054)
    near = (u > 744) & (u < 883) & (v > 847) & (v < 1055)
    kind = survey.kind(x, y)
    keep = (
        (west | south | north | dock | near)
        & (kind != 2)
        & ~sh.contains_xy(shell, x, y)
    )
    # Green medians and pedestrian paths are limited to the actual
    # breaks between double ranks. Vary the surface with the row axis.
    dt = np.where(
        south,
        np.abs((u - 758 + 8.85) % 17.7 - 8.85),
        np.abs((v - 815 + 9.52) % 19.04 - 9.52),
    )
    rows = (dt < 4.85) & ((west & (u < 738)) | south | north)
    band = rows & (dt < 1.02)
    walk = west & ((np.abs(v - 913) < 2.1) | (np.abs(v - 1051) < 1.8))
    trees = (
        rows
        & west
        & ((np.abs(u - 665) < 2.4) | (np.abs(u - 734) < 2.3) | (np.abs(u - 707) < 1.8))
    )
    lit = np.tile([83, 84, 88], (len(e), 1))
    lit[rows] = [100, 101, 104]
    lit[band] = [129, 127, 122]
    lit[walk] = [172, 161, 139]
    lit[trees] = [89, 98, 67]
    lit[near] = [152, 145, 133]
    lit[dock] = [178, 170, 154]
    lip = (u > 744) & (u < 756) & (v > 904) & (v < 1021)
    lit[lip] = [185, 175, 158]
    return target.add(
        x, y, paint(lit), paint(lit * 0.16 + [16, 16, 19]), np.where(keep, 41 * a, 0), 0
    )


def building(target, g, shell, cap):
    # Physical 12 m wall at the ordinary half sample vertical scale.
    # Subsample facade returns separately to retain the corner ribbon.
    x0, y0, x1, y1 = shell.bounds
    ys, xs = np.mgrid[int(y0) - 6 : int(y1) + 2, int(x0) - 2 : int(x1) + 2]
    x = xs.ravel()
    y = ys.ravel()
    day = np.zeros((len(x), 3))
    night = day.copy()
    seen = np.zeros_like(x)
    for dy in (-0.375, -0.125, 0.125, 0.375):
        for dx in (-0.375, -0.125, 0.125, 0.375):
            px = x + dx
            py = y + dy
            # The nearest hit at the highest visible elevation hides
            # the far return, including the recess around the entrance.
            top = sh.contains_xy(shell, px, py + 3.5)
            z = top.astype(float) * 3.5
            front = top.copy()
            for step in range(13, -1, -1):
                side = (~front) & sh.contains_xy(shell, px, py + step * 0.25)
                z[side] = step * 0.25
                front |= side
            e, n = local(px, py + z)
            solar = panels(g, cap, px, py + z)
            roof = np.array([219, 211, 198]) - solar[:, None] * [108, 83, 55]
            lip = top & ~sh.contains_xy(shell.buffer(-0.49), px, py + 3.5)
            roof[lip] = [163, 164, 161]
            # The west face includes the yellow entrance volume. Two
            # smaller letter groups face the lot and a third faces I-215.
            frontbox = (e < 783.8) & (n < 933.65) & (n > 893.9)
            south = (n < 863) | (frontbox & (n < 897))
            glass = frontbox & (z > 1.55) & (z < 2.28)
            doors = frontbox & (z < 1.07) & (n > 899.2) & (n < 930)
            ribbon = (~frontbox) & (e < 765) & (n > 933) & (z > 1.15) & (z < 1.74)
            loading = (e < 764) & (n > 941) & (n < 1012) & (z > 1.01) & (z <= 1.32)
            kick = (z < 0.42) & (~frontbox)
            westword = (e < 767) & (n > 1023) & (n < 1048)
            stepword = (e < 786) & (n > 864) & (n < 883)
            freeway = (n < 863) & (e > 808) & (e < 850)
            letters = (westword | stepword | freeway) & (z >= 1.94) & (z < 3.14)
            join = np.where(
                freeway,
                (e - 808) / 42,
                np.where(westword, (n - 1023) / 25, (n - 864) / 19),
            )
            letters &= 4 * join % 1 < 0.85
            face = np.tile([30, 80, 143], (len(x), 1))
            face[south] = [25, 69, 123]
            face[frontbox] = [235, 176, 40]
            face[frontbox & south] = [208, 152, 43]
            face[glass | doors | ribbon] = [45, 69, 76]
            face[loading] = [182, 175, 159]
            face[kick] = [113, 113, 111]
            face[letters] = [240, 184, 48]
            low = face * [0.226, 0.238, 0.28] + [9, 11, 15]
            low[frontbox] = [100, 80, 37]
            low[letters] = [180, 147, 59]
            low[glass | ribbon] = [52, 66, 74]
            low[doors] = [142, 125, 83]
            low[loading] = [102, 96, 82]
            face[top] = np.rint(roof[top])
            low[top] = roof[top] * [0.136, 0.15, 0.172] + [11, 12, 14]
            day[front] += face[front]
            night[front] += low[front]
            seen += front
    scale = np.maximum(seen[:, None], 1)
    return target.add(
        x, y, paint(day / scale), paint(night / scale), np.minimum(seen * 16, 254), 7
    )


def pylon(target):
    # Lidar crest 30.8 m. Use the measured top, not the permitted
    # maximum, and the measured centroid rather than image parallax.
    px, py = world(654667, 3992764)
    pole = np.arange(round(py) - 8, round(py) + 1)
    target.add(round(px), pole, 0xC7BEB0, 0x312E2A, 161, 17)
    # Two visible blue returns, broken yellow lettering, narrow top.
    # Character scale precludes lettering or a legible wordmark.
    tri = project(sh.Polygon([(654658, 3992769), (654675, 3992769), (654667, 3992756)]))
    x, y, a = cells(tri)
    edge = ~sh.contains_xy(tri, x, y + 1)
    for i in (2, 1, 0):
        text = (abs(x - px) > 0.45) & (abs(x - px) < 2.75) & edge & (i == 1)
        target.add(
            x,
            y - 8 + i,
            np.where(text, 0xDBAD40, 0x215987 if i else 0x6C8391),
            np.where(text, 0xB69239, 0x172F44),
            a * 60,
            17,
        )
    return len(x)


def install(q, target, survey, caps):
    g = shape(
        next(b for b in read(q / "brands/buildings.json.gz") if b["building_id"] == ID)
    )
    lot = shape(next(b for b in read(q / "brands/lots.json.gz") if b["lot_id"] == LOT))
    cap = source(caps, ID, g)
    if cap is None or cap[0][0] != 126223 or not lot.contains(g):
        return None
    shell = project(g)
    x, y, _ = cells(shell)
    if np.mean(survey.rise(x, y) == 3) < 0.95:
        return None
    return (
        pavement(lot, shell, target, survey),
        building(target, g, shell, cap),
        pylon(target),
    )
