"""Separate pale LAS membranes from apron concrete. Use the survey3 directory.

OSM building outlines © OpenStreetMap contributors (ODbL). Areas in m².
RGB medians come from the May 16, 2024 USDA NAIP tile 126219, sampled
2 m inside each outline. They set the material tint only. Keep the native
roof steps, service returns, ribs, shadows and the previous overrides.
"""

from pathlib import Path

import numpy as np
import shapely as sh

from ..south_district import grid
from .aviation import _panels, _roofs
from .southwest import ORIGIN

# Way, roof family, rounded area, native projection window, interior median.
# A, B and C use the same membrane family. T1 and T3 have different returns.
ROOFS = (
    (18544876, 42, 9723, (2127, 739, 2225, 846), (248, 247, 240)),
    (543168103, 42, 10709, (2232, 765, 2324, 875), (248, 247, 239)),
    (18545080, 42, 17872, (2332, 733, 2514, 826), (250, 250, 244)),
    (543168097, 41, 56985, (2158, 697, 2352, 836), (241, 238, 227)),
    (143878600, 44, 57944, (2459, 418, 2675, 602), (246, 245, 235)),
)


def _surface(outline, code, pale):
    # Keep these two reference tones and step heights in sync with
    # district_airport_roof. Soft additive corrections retain roof grain.
    terminal3 = code == 44
    high_tone = (230, 220, 204) if terminal3 else (225, 214, 195)
    step = 12 if terminal3 else 9

    def material(e, n, kind, height, finish, detail):
        owned = (
            (kind == code)
            & sh.contains_xy(outline, e + ORIGIN[0], n + ORIGIN[1])
            & np.isin(finish, (0, 1, 2, 11))
        )
        membrane = np.where((height >= step)[:, None], high_tone, (220, 209, 191))
        strength = np.where((detail // 16 <= 1)[:, None], 0.22, 0.69)
        shift = (np.array(pale) - membrane) * strength
        shift[finish == 2] = (2, 4, 6)
        shift[finish == 11] = (6, 6, 2) if terminal3 else (5, 6, 5)
        owner = np.zeros(len(e), dtype="u1")
        owner[owned] = 1
        owner[owned & (finish == 11)] = 2
        owner[owned & (finish == 2)] = 3
        return ("membrane", "metal", "returns"), owner, 128 + shift, True

    return material


def add(layer, survey, root):
    ways = grid.read_ways(root)
    panel = _panels(Path(survey.sun.filename).parent)[0]
    result = {}
    for uid, code, area, window, median in ROOFS:
        tags, poly = ways[uid]
        if tags.get("aeroway") != "terminal" or round(poly.area) != area:
            raise ValueError(f"Recheck LAS terminal footprint {uid}")
        sh.prepare(poly)
        result[tags["name"]] = _roofs(
            layer, panel, window, _surface(poly, code, median)
        )
    return result
