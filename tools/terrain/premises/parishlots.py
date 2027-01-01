"""Fill measured gaps between the older El Camino roofs and streets.

Nine 60 cm observations per sample in the church district, and a one-metre
source on the adjoining sheets. Resolve materials only. The existing solar,
vegetation, church calendar, street lights and traffic retain their own clocks.
"""

import numpy as np
from scipy import ndimage as nd

from . import districts as d
from .districtsurvey import Geometry, panels
from .layers import city


def finishes(q, band):
    """Use connected neighbourhood support, including across property edges.

    No brightness gradient from a flight is transferred to a roof or yard.
    Avoid treating a dark return alone as blacktop, water or tree cover.
    """
    r, g, b, f, live, water, neutral, warm, clear = band
    planned = q.roof > 0
    near = nd.maximum_filter(planned | q.aisle | q.lot, size=13)[q.take]

    def clump(m, size):
        return d.group(q.field(m), size)[q.take]

    dry = (clear >= 6) & (water < 2) & (live < 3)
    slab = clump(dry & (neutral >= 5) & (g >= 68) & (f >= 54) & (g < 182), 3) & near
    gravel = (
        clump(
            dry
            & (warm >= 4)
            & (f > 104)
            & (r >= 124)
            & (r - g < r * 0.215)
            & (r - b < r * 0.43),
            4,
        )
        & near
    )
    # A small backyard pool can have fewer than three *whole* cells.
    # Require high NIR absorption and a connected core with blue support.
    wet = (water >= 4) & (b > r + 38) & (g > 106) & (f < 73) & (g > 2 * f)
    chip = (
        clump(wet, 2) & nd.maximum_filter(q.field(wet & (water >= 6)), 3)[q.take] & near
    )
    leaves = clump(
        (live >= 2)
        & (f > 98)
        & ((f - r) * 100 > 22 * (f + r))
        & (water == 0)
        & (clear >= 4),
        2,
    )
    tone = np.zeros((len(q.x), 3), "i2")
    alpha = np.zeros(len(q.x), "i2")

    def set_tone(m, colour, amount):
        tone[m] = colour
        alpha[m] = amount

    set_tone(gravel, (182, 151, 123), 155)
    set_tone(gravel & (r - b < 38), (195, 172, 148), 161)
    set_tone(slab, (108, 106, 104), 170)
    set_tone(slab & (g < 103), (86, 88, 92), 183)
    set_tone(slab & (g >= 134), (167, 159, 148), 155)
    set_tone(leaves, (112, 116, 79), 158)
    set_tone(leaves & ((f - r) * 100 > 34 * (f + r)), (77, 101, 66), 181)
    set_tone(leaves & ((f - r) * 100 > 48 * (f + r)), (58, 84, 55), 185)
    set_tone(chip, (65, 139, 159), 201)
    tone += d.grain(q.x, q.y)[:, None]
    return tone, alpha, chip


def gaps(layer, q, keys, survey, band, skip, rise):
    tone, alpha, water = finishes(q, band)
    x, y = q.x, q.y
    clear = (alpha > 0) & ~skip & ~(q.building | (q.roof > 0))[q.take] & (rise == 0)
    clear &= city(x, y) | (survey.kind(x, y) == 0)
    clear &= ~d.taken(keys, x, y) & ~survey.faces(x, y).any(axis=1)
    return {
        "yard_candidates": d.write(layer, q, clear, tone, alpha),
        "water_candidates": np.count_nonzero(water & clear),
    }


def add(layer, survey, root):
    specs = panels(root)
    keys = np.concatenate([part["key"] for sheet in layer.parts for part in sheet])
    keys.sort()
    report = {}
    for name in d.SOUTHWEST:
        q = Geometry(name, specs[name])
        q.layout(root)
        band = q.spectrum(root)
        skip = d.preserve(q)
        h = survey.rise(q.x, q.y)
        detail = gaps(layer, q, keys, survey, band, skip, h)
        # Keep a partial lip only when a single receiver belongs to the
        # *same* local roof as a well supported interior. Never spread a
        # neighboring roof through an aisle or change the caster height.
        b = q.roof[q.take]
        y = q.y - (h + 1) // 2
        faces = survey.faces(q.x, y)
        count = ((faces > 0) & (faces < 250)).sum(1)
        valid = (
            (b > 0)
            & (h > 0)
            & (h <= 10)
            & (q.size[b] >= 66)
            & (q.size[b] <= 800)
            & ~skip
        )
        valid &= (q.x >= -867) & city(q.x, y)
        hits = np.bincount(b[valid & (count >= 2)], minlength=len(q.size))
        r, _, blue, f, live, wet, _, _, clear = band
        lit = valid & (r > 96) & (f > 55) & (clear >= 7) & (wet <= 1) & (live <= 1)
        numbers = np.bincount(b[lit], minlength=len(q.size))
        warm = np.bincount(
            b[lit], weights=(r - blue)[lit], minlength=len(q.size)
        ) / np.maximum(1, numbers)
        red = np.bincount(b[lit], weights=r[lit], minlength=len(q.size)) / np.maximum(
            1, numbers
        )
        rim = (
            valid
            & (count == 1)
            & (hits[b] >= 6)
            & (numbers[b] >= 6)
            & ~d.taken(keys, q.x, y)
        )
        tone = np.full((len(q.x), 3), (150, 143, 137), "i2")
        tone[(warm[b] < 18) & (red[b] < 170)] = (121, 119, 117)
        tone[(warm[b] < 22) & (red[b] > 192)] = (198, 193, 181)
        tone[warm[b] >= 27] = (177, 146, 119)
        tone[warm[b] >= 48] = (175, 125, 96)
        tone[warm[b] >= 70] = (164, 102, 76)
        tone += d.grain(q.x, y)[:, None]
        detail["roof_edges"] = d.write(layer, q, rim, tone, np.full_like(q.x, 98), h)
        report[name] = detail
    return report
