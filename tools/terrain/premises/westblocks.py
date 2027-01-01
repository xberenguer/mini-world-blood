"""Extend the southwest El Camino survey over adjoining mapped blocks.

The 90 m collars support roofs, road geometry and material classification on
both sides of a sheet boundary. Only the middle 2420 x 1920 m owns receivers.
Earlier registered cells keep priority, including artwork and night lights.
"""

import json
from pathlib import Path

import numpy as np

from . import districts
from .districtsurvey import Geometry

STEP = (2420, 1920)
START = (656820, 3996770)
GUARD = 90


def sheets():
    specs = json.loads(Path(__file__).with_suffix(".txt").read_text())
    owners = set()
    for name, item in specs.items():
        i, j = item["ij"]
        x, y, w, h, scale = item["region"]
        if (
            (i, j) in owners
            or (x, y) != (START[0] + STEP[0] * i, START[1] + STEP[1] * j)
            or (w, h, scale) != (2600, 2100, 1)
            or not item["sources"]
        ):
            raise ValueError(f"Incorrect sheet registration for {name}")
        owners.add((i, j))
    return specs, owners


def ownership(e, n, spec, owners):
    """Half-open boundaries in UTM. Fade the perimeter, never an internal join."""
    i, j = spec["ij"]
    u = e - (spec["region"][0] + GUARD)
    v = n - (spec["region"][1] + GUARD)
    dx, dy = STEP
    valid = (u >= 0) & (u < dx) & (v >= 0) & (v < dy)
    edge = np.full(u.shape, 96.0)
    for key, distance in (
        ((i - 1, j), u),
        ((i + 1, j), dx - u),
        ((i, j - 1), v),
        ((i, j + 1), dy - v),
    ):
        if key not in owners:
            edge = np.minimum(edge, distance)
    return np.where(valid, edge, 0)


def add(layer, survey, root):
    specs, owners = sheets()
    # The prior two sorted sheets have disjoint addresses. The old interior
    # mineral revision belongs only to El Camino, never to this extension.
    keys = np.concatenate([part["key"] for parts in layer.parts for part in parts])
    keys.sort()
    audit = {}
    for name, spec in specs.items():
        geo = Geometry(name, spec)
        geo.layout(root)
        geo.edge = ownership(geo.e, geo.n, spec, owners)
        geo.visible = geo.edge > 3
        audit[name] = districts.surface(layer, survey, root, geo, keys, (), yards=True)
        del geo
    return audit
