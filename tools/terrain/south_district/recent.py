"""Dated airport changes, the two LAS tower envelopes and Silverton's pavilion.

Coordinates are local metres. These small supplements do not increment
the OSM fit count. Keep their evidence and height proxies separate.
"""

import numpy as np
import shapely as sh
from shapely.affinity import translate

from . import roofs


def local(grid, geom):
    """Evaluate normals before cropping to the taps, with room for smoothing."""
    hit = grid.mask([translate(geom, 664000, 3990000 if grid.name == "silver" else 3995000)])
    at = np.nonzero(hit)
    if len(at[0]) < 8 or not grid.mask_valid[at].all():
        raise ValueError("Incomplete site supplement")
    rows, cols = (i - i.min() + 6 for i in at)
    box = np.zeros((rows.max() + 7, cols.max() + 7), bool)
    box[rows, cols] = True
    axis, edge = roofs.normal(box)
    face = axis[rows, cols] | (np.rint(edge[rows, cols]).clip(0, 15).astype(int) << 4)
    return at, face, *grid.coords(at)


def insert(out, at, face, kind, height, material, accept=None):
    if accept is None:
        accept = np.ones(face.shape, bool)
    if not np.any(accept):
        raise ValueError("Suppressed site supplement")
    cells = out[at]
    cells[accept, 0] = kind
    cells[accept, 1] = np.broadcast_to(np.rint(height * 0.55), face.shape)[accept]
    cells[accept, 2] = np.broadcast_to(material, face.shape)[accept]
    cells[accept, 3] = face[accept]
    out[at] = cells


def crossings(grid, out):
    """Only the exposed T3 spans between departures and the parking towers."""
    for x, south, bay in ((3587, 202, 3588), (3721, 205, 3718), (3855, 208, 3852)):
        # At the south end the departure lanes already cover the walkway.
        # Keep the remainder of the much longer footway out of the roof.
        cross = sh.Polygon(
            [(x - 4.4, south), (x + 5.0, south), (x + 4.4, south + 29), (x - 5.0, south + 29)]
        )
        at, face, e, n = local(grid, cross)
        available = out[at][:, 0] == 0
        h = grid.profiles[0][at]
        match = (h >= 8.0) & (h < 12.0)
        if match.sum() < 26 or available.sum() < 68:
            raise ValueError("T3 elevated crossing lacks measured returns or clear grade")
        # The side rail and the membrane are at the same sampled level.
        skin = (abs(e - x + 0.02 * (n - south)) > 3.4).astype("u1")
        rise = np.clip(np.median(h[match]), 10.1, 11.0)
        insert(out, at, face, 70, rise, skin, available)
        box = sh.box(bay - 8.5, south + 29, bay + 8.5, south + 42)
        at, face, e, n = local(grid, box)
        h = grid.profiles[0][at]
        match = (h >= 31.0) & (h <= 37.0)
        if match.sum() < 16:
            raise ValueError("T3 bay top unconfirmed")
        rise = np.clip(np.median(h[match]), 34, 35)
        cover = (out[at][:, 0] == 0) | (out[at][:, 0] == roofs.GARAGE3)
        insert(out, at, face, 71, rise, (face >> 4) == 1, cover)


def airport(grid, out):
    crossings(grid, out)
    # Project 2481. The concession elbows are distinct from the neighbouring
    # arms. Extend to the existing outline, retaining its original parapet
    # and avoiding any extrusion across the open slot or service building.
    for points, proxy in (
        (
            [
                (2281, 63),
                (2298, 64),
                (2297, 49),
                (2315, 39),
                (2306, 23),
                (2300, 26),
                (2286, 37),
                (2281, 48),
            ],
            8.9,
        ),
        ([(2814, -469), (2838, -519), (2810, -527), (2798, -499), (2805, -472)], 10.2),
    ):
        at, face, e, n = local(grid, sh.Polygon(points))
        insert(out, at, face, roofs.ABC, proxy, 11, out[at][:, 0] == 0)
    # Project 2365. Retain the old freight building across the gap to the
    # east. Height proxy is the median measured next door. The two plant
    # groups are materials only, the new penthouse heights are unresolved.
    at, face, e, n = local(grid, sh.Polygon([(4367, -68), (4456, -66), (4458, -139), (4369, -141)]))
    service = (np.minimum(abs(e - 4391), abs(e - 4433)) < 3.8) & (abs(n + 102) < 10)
    insert(out, at, face, roofs.FREIGHT, 8.1, np.where(service, 3, 0), out[at][:, 0] == 0)
    # The tall FAA facility and the separate, much shorter D ramp cab.
    # Fit the outer lip, inner cap and shoulder, then let Blood narrow
    # the exposed shaft below the elevated ring at each screen column.
    for x, y, r, brim, cap, shoulder, height, kind in (
        (3322.8, -31.2, 10.5, 8.0, 7.0, 97.5, 107.3, roofs.TOWER),
        (3682, -307, 12, 10, 7.5, 40, 47, 57),
    ):
        at, face, e, n = local(grid, sh.Point(x, y).buffer(r))
        d = np.hypot(e - x, n - y)
        rise = np.where(d < cap, height, np.where(d < brim, height - 1.0, shoulder))
        material = np.where(d < cap, 0, np.where(d < brim, 1, 2))
        insert(out, at, face, kind, rise, material)


def veil(grid, out, field):
    # Approximately 11,000 sq ft. White membrane, cross seams and a short
    # west vestibule. Two eaves share the measured WSW–ENE ridge direction.
    pavilion = sh.Polygon(
        [
            (-467.2, 180.1),
            (-435.6, 191.8),
            (-429.6, 161.9),
            (-458.0, 150.7),
            (-466.1, 153.4),
            (-471.8, 169.8),
            (-465.4, 172.6),
        ]
    )
    at, face, e, n = local(grid, pavilion)
    along = 0.936 * (e + 450) + 0.352 * (n - 171)
    across = 0.936 * (n - 171) - 0.352 * (e + 450)
    # Reject surrounding trees and the service apron. Preserve the ridge
    # even where individual sparse returns straddle an eave.
    measured = field.height[at]
    good = (measured >= 5.4) & (measured <= 11.5)
    if good.mean() < 0.65:
        raise ValueError("Veil roof heights unresolved")
    crest = np.percentile(measured[good], 94)
    eave = np.percentile(measured[good], 8)
    profile = eave + (crest - eave) * np.clip(1.0 - np.abs(across) / 14.8, 0, 1)
    rise = np.where(along < -14.8, np.minimum(profile, 7.8), profile)
    skin = np.where(along < -14.8, 3, np.where(abs(across) < 1.6, 2, np.where(across > 0, 1, 0)))
    insert(out, at, face, 54, rise, skin, out[at][:, 1] == 0)
