"""Lower Flamingo Wash at the LINQ, seen from the southwest.

USGS Clark 2 B22, Sept 12 2025 overhead, OSM w115771879 and w395437078.
Elevations are measured top minus nearby pavement. Passage under the deck
is not an exposed channel. The separate WDR1 inlet remains the only water.
"""

import numpy as np

from .siteplate import Plate
from .southwest import box, ink

ORIGIN = (664000, 3998000)
DECK = [
    (736, 616.2),
    (736.1, 581.3),
    (804.4, 581.5),
    (804.2, 650.7),
    (804.2, 675.7),
    (689.6, 675.4),
    (689.7, 637.3),
    (758.6, 637.5),
    (758.6, 616.3),
]
LIP = [(840, 644), (845, 646), (859, 632), (848, 622), (839, 631)]


def _station(p):
    # Muted blue metal, stepped at the expansion joint. The middle of
    # the long canopy arches above the lower ends of the platform.
    def at(t, e):
        return (820.3 - 0.026 * t + e, 641.8 + t + 0.026 * e)

    p.group = 1
    joint = ink("696e71")
    edge = ink("b1b8ba")
    for i in range(37):
        j = i * 2
        a, b, c, d = at(j, 0), at(j, 16.8), at(j + 2, 16.8), at(j + 2, 0)
        h = 8 + 4.1 * max(0.0, 1 - ((j - 30.0) / 18) ** 2)
        p.roof([a, b, c, d], h, ink("939fa6" if i % 2 else "9ea9af"))
        p.band(a, d, 1.3, h, edge)
        p.wall(a, d, h - 1.8, h, joint)
        if i in [0, 26, 27, 36]:
            p.band(a, b, 1.05, h, joint)
        if i == 0:
            p.wall(a, b, h - 1.8, h, joint)
    # The narrow rail deck continues south, well clear of the east lip.
    p.band((834, 619), (834, 643), 3.6, 5.6, ink("92928b"))
    p.band((834, 619), (834, 643), 0.9, 5.6, ink("5b5d5e"))


def _garage(p):
    p.group = 0
    # Recessed wall below the pale top. Restore the height difference at
    # the garage edge without a static cast onto the pavement.
    p.solid(DECK, 10.6, ink("d4c7b8"), ink("79716b"))
    for a, b in zip(DECK, DECK[1:] + DECK[:1]):
        for h in (2.4, 5, 7.6, 10.2):
            p.wall(a, b, h - 0.48, h, ink("b4a69a"))
    p.rim(DECK, 1.25, 10.6, ink("e3dace"))
    for n in [598, 615, 632, 648, 665]:
        p.band((761, n), (802, n), 0.45, 10.6, ink("b7a99d"))
    # Concrete joints on the three connected spans. No invented cars.
    for e in [773, 790]:
        p.band((e, 583), (e, 673), 0.62, 10.6, ink("bcae9d"))
    p.group = 2
    # Recessed inlet walls flank the mapped four-row cut. The upstream
    # paving between structures stays dry here. It is partly occluded
    # at this camera angle even when the underlying channel is running.
    p.rim(LIP, 1.55, 0, ink("c7bba9"))
    p.roof(box(810, 642, 819, 654), 0, ink("877e74"))
    p.band((839, 639), (844, 645), 2, 0, ink("544e49"))


def add(layer, survey, root):
    p = Plate(ORIGIN, (753, 317, 87, 73), ("garage", "station", "inlet"), scale=8)
    _garage(p)
    _station(p)
    # The raised guideway hides fractions of the inlet in projection.
    # Check the exact coverage used by linq_exposure in the renderer.
    over = (p.z > 0).reshape(73, 8, 87, 8).sum((1, 3))[29:33, 61:66]
    if over.tolist() != [
        [18, 0, 0, 0, 0],
        [61, 34, 1, 0, 0],
        [12, 55, 48, 6, 0],
        [0, 3, 42, 58, 17],
    ]:
        raise ValueError("Stale guideway coverage")

    def safe(x, y, h):
        # Keep the neighboring shops at the southeast edge of the deck.
        stop = np.where(y < 366, 826, 820 - ((y - 366) * 3 + 1) // 2)
        return (x >= 761) & (x < stop) & (y >= 325) & (y < 378)

    out = p.emit(layer, 206, safe)
    if not (120 < out["station"] < 260 and 1120 < out["garage"] < 1250):
        raise ValueError(f"Unregistered LINQ material {out}")
    return out
