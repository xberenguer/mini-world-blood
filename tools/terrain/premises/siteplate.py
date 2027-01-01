"""Depth-sorted neighborhood art in UTM metres, resolved into native taps.

Only the surveyed material endpoints are stored. The terrain renderer
supplies moving cast shadows and all unoccupied portions of a receiver.
"""

import itertools

import numpy as np
import shapely as sh

from ..south_district.grid import world
from .layers import paint


class Plate:
    """Orthographic faces sampled at their true screen depth, frontmost wins."""

    def __init__(self, origin, window, groups=("work",), scale=6):
        self.origin = origin
        self.window = window
        self.groups = groups
        self.scale = scale
        _, _, WIDTH, HEIGHT = window
        S = self.scale
        shape = (HEIGHT * S, WIDTH * S)
        self.z = np.full(shape, -1, dtype="f")
        self.rgb = np.zeros((*shape, 6), "u1")
        self.owner = np.zeros(shape, "u1")
        self.group = 0
        self.casters = []

    def _xy(self, points):
        e, n = np.asarray(points).T
        return np.column_stack(world(e + self.origin[0], n + self.origin[1]))

    def _fill(self, points, depth, color, holes=()):
        LEFT, TOP, WIDTH, HEIGHT = self.window
        S = self.scale
        # Map the cell centred at integer (x,y) onto S by S subsamples.
        q = (points - [LEFT - 0.5, TOP - 0.5]) * S
        x0, y0 = np.floor(q.min(axis=0)).astype(int)
        x1, y1 = np.ceil(q.max(axis=0)).astype(int)
        if x0 < 0 or y0 < 0 or x1 > WIDTH * S or y1 > HEIGHT * S:
            raise ValueError("Material fragment exceeds the local plate")
        j, i = np.ogrid[y0:y1, x0:x1]
        spaces = [(ring - [LEFT - 0.5, TOP - 0.5]) * S for ring in holes]
        y, x = np.nonzero(sh.contains_xy(sh.Polygon(q, spaces), i + 0.5, j + 0.5))
        x += x0
        y += y0
        if isinstance(depth, tuple):
            # Vertical span between endpoints at grade. At the same x,
            # larger elevation is closer along this SW-facing view ray.
            a, b, slope = depth
            ground = b + slope * (LEFT - 0.5 + (x + 0.5) / S - a)
            h = (2 * (ground - TOP + 0.5 - (y + 0.5) / S)).astype("f")
        else:
            h = np.full(len(x), depth, "f")
        # Submillimetre reprojection error between two points along the
        # same wall must not eat a coplanar window or rail.
        keep = h >= self.z[y, x] - 0.002
        y, x = y[keep], x[keep]
        self.z[y, x] = h[keep]
        self.rgb[y, x] = color
        self.owner[y, x] = self.group

    def roof(self, outline, h, color):
        self._fill(self._xy(outline) - [0, h / 2], h, color)

    def wall(self, a, b, lo, hi, color):
        (x, y), (u, v) = self._xy([a, b])
        if abs(u - x) < 0.001:
            return
        face = np.array(
            [(x, y - lo / 2), (u, v - lo / 2), (u, v - hi / 2), (x, y - hi / 2)]
        )
        self._fill(face, (x, y, (v - y) / (u - x)), color)

    def solid(self, outline, h, roof, side, lo=0):
        self.casters.append((self._xy(outline), h))
        for a, b in zip(outline, outline[1:] + outline[:1]):
            self.wall(a, b, lo, h, side)
        self.roof(outline, h, roof)

    def building(self, polygon, h, roof, side, lo=0):
        """A closed plan including open courtyards at both roof and grade."""
        if (
            polygon.geom_type != "Polygon"
            or not polygon.is_valid
            or polygon.is_empty
            or h <= lo
        ):
            raise ValueError("Invalid building envelope")
        rings = []
        for ring in (polygon.exterior, *polygon.interiors):
            vertices = list(ring.coords)
            rings.append(self._xy(vertices))
            for a, b in itertools.pairwise(vertices):
                self.wall(a, b, lo, h, side)
        self.casters.append((sh.Polygon(rings[0], rings[1:]), h))
        delta = np.array([0, h / 2])
        self._fill(rings[0] - delta, h, roof, [v - delta for v in rings[1:]])

    def band(self, a, b, width, h, color):
        a, b = np.array(a), np.array(b)
        dx, dy = b - a
        d = np.array([-dy, dx]) * (width * 0.5 / np.hypot(dx, dy))
        self.roof([a - d, b - d, b + d, a + d], h, color)

    def rim(self, outline, width, h, color):
        for a, b in zip(outline, outline[1:] + outline[:1]):
            self.band(a, b, width, h, color)

    def emit(self, layer, opacity=255, mask=None):
        LEFT, TOP, WIDTH, HEIGHT = self.window
        S = self.scale
        GROUPS = self.groups
        # Average only covered subsamples. VPR1 blends the unfilled area
        # with the previous terrain and projects no second wall.
        valid = self.z >= 0
        shape = (HEIGHT, S, WIDTH, S)
        count = valid.reshape(shape).sum((1, 3))
        y, x = np.nonzero(count)
        sums = self.rgb.reshape(*shape, 6).sum((1, 3))
        rgb = sums[y, x] / count[y, x, None]
        h = np.rint(self.z.reshape(shape).max((1, 3))[y, x]).astype(int)
        alpha = np.rint(opacity * count[y, x] / (S * S)).astype(int)
        if mask is not None:
            allowed = mask(x + LEFT, y + TOP, h)
            alpha = np.where(allowed, alpha, 0)
        relief = getattr(layer, "relief", None)
        if relief is not None and self.casters:
            for polygon, height in self.casters:
                relief.solid(polygon, height)
            raised = (h > 0) & (alpha >= 100)
            relief.receivers(x[raised] + LEFT, y[raised] + TOP)
        total = layer.add(
            x + LEFT, y + TOP, paint(rgb[:, :3]), paint(rgb[:, 3:]), alpha, h
        )
        groups = np.stack(
            [
                ((self.owner == i) & valid).reshape(shape).sum((1, 3))[y, x]
                for i in range(len(GROUPS))
            ]
        )
        counts = np.bincount(groups.argmax(axis=0)[alpha > 0], minlength=len(GROUPS))
        return dict(total=total, **dict(zip(GROUPS, map(int, counts))))
