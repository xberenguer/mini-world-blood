"""Torrey Pines at Reno. Site-specific materials for two neighboring properties.

Coordinates are local 0.6 m taps of the registered May 16 2024 NAIP survey.
Only permanent surfaces were traced. No people, parked cars or fixed shadows.
"""

import numpy as np
import shapely as sh
from affine import Affine
from rasterio.features import rasterize

from . import districtsurvey
from .aviation import _prior
from .layers import color, paint, project

# Southwest end of Tropicana at Torrey Pines. Local origin near the school.
WEST, NORTH, STEP = 658560, 3996456, 0.6
RED, GOLD, BLUE, TEAL, CHALK = 0xBE5B4F, 0xD4A448, 0x4886B1, 0x438A83, 0xBCBFB9


def ground():
    # Asphalt and play boundaries. Leave the grass field, school roof, access
    # road, steps, trees and private yards in the original survey.
    yield (
        sh.Polygon(
            [
                (16, 395),
                (139, 389),
                (140, 461),
                (348, 459),
                (353, 635),
                (208, 642),
                (200, 598),
                (224, 555),
                (162, 489),
                (95, 518),
                (31, 543),
                (15, 490),
            ]
        ),
        0x53555B,
    )
    yield sh.box(16, 397, 135, 459), 0x5C5B5D
    for x, y, w, h in [
        (56, 397, 75, 24),
        (99, 421, 18, 32),
        (120, 421, 16, 32),
        (259, 465, 84, 29),
        (257, 495, 88, 26),
        (301, 523, 42, 107),
        (65, 464, 29, 17),
        (20, 394, 34, 57),
    ]:
        yield sh.box(x, y, x + w, y + h).exterior.buffer(0.73), 0x95948D
    # Four-square pads and the eastern targets. Subpixel weights are taken
    # before the ASCII projection, without inflating circles to whole glyphs.
    for x, y, dx, dy in [
        (262, 499, 10, 11),
        (273, 499, 10, 11),
        (262, 510, 10, 10),
        (273, 510, 10, 10),
    ]:
        yield (
            sh.box(x, y, x + dx, y + dy),
            {(262, 499): BLUE, (273, 499): RED, (262, 510): TEAL, (273, 510): GOLD}[
                x, y
            ],
        )
    for x, y, tones, step in [
        (64, 432, [BLUE, GOLD, TEAL, RED], 9),
        (310, 532, [TEAL, GOLD, BLUE, RED], 9),
        (274, 481, [GOLD, CHALK, TEAL, 0x59636B, 0x62686F, BLUE, RED, CHALK], 8.1),
        (293, 511, [CHALK, BLUE, 0x525B67, RED, CHALK, GOLD, CHALK], 7.7),
        (68, 408, [BLUE, CHALK, GOLD, 0x606570, 0x606570, RED, TEAL, CHALK], 8.2),
    ]:
        for i, tone in enumerate(tones):
            yield sh.Point(x + i * step, y).buffer(3.55), tone
    for x, y in [(82, 452), (145, 483), (272, 534)]:
        yield sh.Point(x, y).buffer(8).exterior.buffer(1.1), 0xA48D69
    for i, tone in enumerate([RED, TEAL, BLUE, GOLD]):
        a = i * np.pi / 2
        yield (
            sh.Polygon(
                [(82, 452)]
                + [
                    (82 + 6.4 * np.cos(k), 452 + 6.4 * np.sin(k))
                    for k in np.linspace(a, a + np.pi / 2, 7)
                ]
            ),
            tone,
        )
    # Three fabric shade sails. Four different panels per canopy, no
    # directional lighting baked into their surface.
    for x, y, w, h in [(40, 457, 24, 33), (229, 510, 24, 28), (207, 600, 21, 20)]:
        corners = [(x, y), (x + w, y), (x + w, y + h), (x, y + h)]
        for i, tone in enumerate((0x224C82, 0x336FA1, 0x366C9C, 0x255484)):
            yield (
                sh.Polygon([corners[i], corners[(i + 1) % 4], (x + w / 2, y + h / 2)]),
                tone,
            )

    # Southern, eastern and northern parking banks at Christ the King.
    # The break between the two banks is the actual church courtyard.
    yield (
        sh.Polygon(
            [
                (521, 375),
                (576, 372),
                (575, 346),
                (587, 314),
                (607, 302),
                (649, 302),
                (662, 362),
                (660, 453),
                (641, 459),
                (521, 465),
            ]
        ),
        0x5F5F61,
    )
    yield (
        sh.Polygon(
            [(575, 184), (659, 185), (655, 296), (605, 305), (602, 224), (575, 219)]
        ),
        0x56595C,
    )
    for x, top, foot in [
        (541, 377, 461),
        (572, 377, 461),
        (608, 192, 292),
        (621, 316, 457),
        (641, 318, 454),
    ]:
        for y in range(top, foot, 5):
            yield sh.box(x, y, x + 9, y + 0.64), 0x959494
    for left, top in [(543, 377), (621, 317), (613, 225)]:
        yield sh.box(left, top, left + 1.4, top + 31), 0x8B8985


def panels():
    # Three roof sections with measured array boundaries. The largest has
    # a narrow pale gap through it. No blue material in the parking stalls.
    for x, y, w, h in [
        (522, 298, 30, 48),
        (526, 239, 27, 5),
        (526, 246, 29, 5),
        (532, 253, 23, 4),
        (571, 236, 17, 6),
        (568, 247, 8, 15),
        (579, 257, 11, 4),
        (564, 264, 13, 10),
        (563, 278, 7, 10),
    ]:
        yield sh.box(x, y, x + w, y + h), 0x35485B
        for i in range(y + 4, y + h, 5):
            yield sh.box(x, i, x + w, i + 0.6), 0x657380


def plane(parts):
    """Antialias once in map coordinates and preserve valid uncovered edges."""

    def anchor(arr):
        return np.array([WEST, NORTH]) + arr * np.array([STEP, -STEP])

    paths = [(project(sh.transform(p, anchor)), rgb) for p, rgb in parts]
    x0, y0, x1, y1 = sh.total_bounds([p for p, _ in paths])
    left, top = int(np.floor(x0 - 0.5)), int(np.floor(y0 - 0.5))
    w, h = int(np.ceil(x1 - left + 0.5)), int(np.ceil(y1 - top + 0.5))
    scale = 8
    lattice = Affine.translation(left - 0.5, top - 0.5) * Affine.scale(1 / scale)
    pixels = rasterize(paths, (h * scale, w * scale), transform=lattice, dtype="uint32")
    cover = (pixels != 0).reshape(h, scale, w, scale).sum((1, 3))
    j, i = np.nonzero(cover >= 3)
    hits = cover[j, i]
    rgb = color(pixels.reshape(h, scale, w, scale)[j, :, i, :].ravel()).reshape(
        len(i), scale, scale, 3
    )
    return i + left, j + top, rgb.sum((1, 2)) / hits[:, None], hits / (scale * scale)


def surface(layer, survey, raised):
    x, y, rgb, weight = plane(panels() if raised else ground())
    height = survey.rise(x, y)
    if raised:
        accepted = (height >= 1) & (height <= 7)
        y = y - (height + 1) // 2
    else:
        accepted = (height == 0) & ~survey.faces(x, y).any(axis=1)
    old, night = _prior(layer, x, y)
    h = night >> 24
    accepted &= (h == 0) | (h == height)
    prior = old >> 24
    # Keep the exact opacity of an existing night material and the original
    # terrain lighting everywhere else.
    a = np.where(
        (night & 0xFFFFFF) != 0, prior, np.maximum(prior, np.rint(236 * weight))
    )
    blend = np.minimum(1, 239 * weight / np.maximum(a, 1))
    ink = np.where(prior[:, None] > 0, color(old & 0xFFFFFF), rgb)
    day = paint(ink + (rgb - ink) * blend[:, None])
    keep = accepted & (a > 0)
    return layer.add(
        x[keep], y[keep], day[keep], night[keep] & 0xFFFFFF, a[keep], height[keep]
    )


def add(layer, survey, root):
    spec = districtsurvey.panels(root)["ElCamino01"]
    if tuple(spec["region"]) != (657000, 3994866, 3600, 3500, STEP):
        raise ValueError("Unexpected Marion Earl registration")
    districtsurvey.checked(root / "ElCamino01-rgb.png", spec["rgb"])
    return {
        "school_and_parking": surface(layer, survey, False),
        "solar": surface(layer, survey, True),
    }
