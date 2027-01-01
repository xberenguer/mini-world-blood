"""LAS Concourse D daylight roof separation. Use the pinned survey3 root.

OSM 143887543, © OpenStreetMap contributors (ODbL). Coordinates in metres
from UTM 11N (664000,3995000). Measured on NAIP 126219, 16 May 2024,
terminal / delta / middle. The 12 Sep 2025 overhead confirms the white
cross, six blue-grey barrels and two fan ends. Clark B22 puts the deck
around 10-11 m and the barrels around 14-16 m. Retain actual SDT1 heights,
the central skylight, ramp tower, facade, parked craft and gate lighting.
"""

from pathlib import Path

import numpy as np
import shapely as sh

from ..south_district import grid
from .aviation import _panels, _roofs
from .southwest import ORIGIN

# Centre, long-axis vector, half width and median RGB, north pair then the
# two southern pairs. Rounded inset dimensions keep the light deck rim.
BARRELS = (
    (3578.5, -326.9, 30, -28.6, 10.7, (158, 175, 174)),
    (3783.5, -321.8, 27.7, 30.3, 11.5, (150, 171, 173)),
    (3584.0, -424.1, 37.1, 37.9, 11.0, (154, 175, 177)),
    (3507.6, -503.1, 36.8, 38.5, 11.0, (153, 173, 176)),
    (3781.8, -420.4, 39.7, -38.3, 10.9, (158, 177, 178)),
    (3861.0, -496.6, 39.5, -38.6, 10.9, (155, 176, 178)),
)


def _material(outline):
    def surface(e, n, kind, h, s, detail):
        e, n = e + ORIGIN[0] - 664000, n + ORIGIN[1] - 3995000
        owned = (
            (kind == 43)
            & sh.contains_xy(outline, e + 664000, n + 3995000)
            & np.isin(s, (0, 1, 2, 11))
        )
        # Match district_airport_roof's low and high membrane bases.
        # Two thirds of the white-field median difference, leaving the
        # original edge, ribs, grain and sunlight variations legible.
        edge = detail // 16 <= 1
        base = np.where((h >= 9)[:, None], (221, 211, 188), (220, 209, 191))
        shift = ((250, 249, 242) - base) * np.where(edge[:, None], 0.39, 0.68)
        shift[s == 2] = (6, 9, 12)
        shift[s == 11] = (3, 6, 7)
        owner = np.where(owned, 1, 0).astype("u1")
        owner[owned & (s == 11)] = 2

        for x, y, dx, dy, half, color in BARRELS:
            length = np.hypot(dx, dy)
            u = ((e - x) * dx + (n - y) * dy) / length
            v = ((n - y) * dx - (e - x) * dy) / length
            bank = owned & (abs(u) < length / 2 - 0.6) & (abs(v) < half)
            # Carry the fitted strip through light interruptions only on
            # the existing raised return. Preserve the outer white ledge.
            bank &= (h >= 7) & ~edge & (s != 2)
            old = np.where((s[bank] == 11)[:, None], (147, 166, 166), base[bank])
            shift[bank] = (color - old) * 0.74
            owner[bank] = 3

        # North ends have different tones. The NE joints radiate at
        # 25, 40, 55, 70 and 88 degrees. Give them a narrow material break
        # only, never the broad dark offset seen under the acquisition sun.
        for side, x, y in ((-1, 3542, -292), (1, 3831, -272)):
            u, v = side * (e - x), n - y
            r = np.hypot(u, v)
            angle = np.degrees(np.arctan2(v, u))
            fan = owned & ~edge & (r > 15) & (r < 43) & (angle > 2) & (angle < 89)
            fan &= (h >= 7) & (s != 2)
            old = np.where((s[fan] == 11)[:, None], (147, 166, 166), base[fan])
            if side > 0:
                target = np.where(
                    (angle[fan] > 70)[:, None], (228, 228, 214), (150, 174, 176)
                )
                gap = np.min(abs(angle[fan, None] - (25, 40, 55, 70, 88)), axis=1)
                joint = np.clip(1 - r[fan] * np.radians(gap) / 1.6, 0, 1)
                target = target - 30 * joint[:, None]
            else:
                target = np.where(
                    (angle[fan] < 21)[:, None], (193, 202, 193), (148, 165, 165)
                )
            shift[fan] = (target - old) * 0.77
            owner[fan] = 4 if side < 0 else 5
        return (
            ("deck", "other_metal", "barrels", "northwest", "northeast"),
            owner,
            128 + shift,
            True,
        )

    return surface


def add(layer, survey, root):
    """Project four visible roof taps per cell, skipping earlier VPR1 work."""
    tags, outline = grid.read_ways(root)[143887543]
    if tags.get("aeroway") != "terminal" or round(outline.area) != 46070:
        raise ValueError("Recheck Concourse D registration")
    sh.prepare(outline)
    bay, _ = _panels(Path(survey.sun.filename).parent)
    return _roofs(layer, bay, (2584, 540, 2777, 704), _material(outline))
