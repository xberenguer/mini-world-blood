"""Read the registered valley panels. Never copy aerial pixels to the map.

Each receiver gets a material class from nine samples. Nighttime lights,
street geometry, relief and solar direction are independent of this survey.
© OpenStreetMap contributors (ODbL). Overture Maps Buildings, December 2026.
USDA NAIP four-band acquisitions from 16 May and 1 June 2024.
"""

import gzip
import hashlib
import json
from pathlib import Path

import numpy as np
import shapely as sh
from rasterio.features import rasterize
from rasterio.transform import Affine

from ..camino.masks import pavement
from ..south_district.grid import utm
from .layers import project

PINS = {
    row.split()[1]: row.split()[0]
    for row in Path(__file__).with_name("districts.txt").read_text().splitlines()
}


def checked(path, sha=None):
    with path.open("rb") as fp:
        if hashlib.file_digest(fp, "sha256").hexdigest() != (sha or PINS[path.name]):
            raise ValueError(f"Wrong district revision for {path.name}")
    return path


def panels(root):
    return {
        key: value
        for doc in ("camino.json", "regions.json")
        for key, value in json.loads(checked(root / doc).read_text()).items()
    }


def read(root, name, payload=None):
    path = root / (name + ".jsonl.gz")
    if payload is None:
        checked(path)
    else:
        # New sheets pin the uncompressed stream, independent of gzip timestamps.
        with gzip.open(path, "rb") as stream:
            if hashlib.file_digest(stream, "sha256").hexdigest() != payload:
                raise ValueError(f"Wrong district geometry for {name}")
    with gzip.open(path, "rt") as fp:
        for line in fp:
            yield json.loads(line)


class Geometry:
    """One geographic owner for every tap, including overlapping UTM strips."""

    def __init__(self, name, spec):
        self.name = name
        self.spec = spec
        x0, y0, w, h, s = spec["region"]
        p = project(sh.box(x0, y0, x0 + w * s, y0 + h * s))
        self.origin = a, b = np.floor(p.bounds[:2]).astype(int) - 14
        end, base = np.ceil(p.bounds[2:]).astype(int) + 14
        self.shape = (base - b, end - a)
        self.transform = Affine.translation(a - 0.5, b - 0.5)
        self.j, self.i = np.nonzero(self.burn([(p, 1)]))
        self.x, self.y = self.i + a, self.j + b
        self.e, self.n = utm(self.x, self.y)
        east = self.e - x0
        north = self.n - y0
        edges = [east, w * s - east, north, h * s - north]
        owner = np.ones(len(self.x), bool)
        if name.startswith("ElCamino"):
            i, j = map(int, name[-2:])
            owner = ((self.e >= 659100) == bool(i)) & ((self.n >= 3994908) == bool(j))
            edges = [edges[i], edges[2 + j]]
        self.edge = np.where(owner, np.minimum.reduce(edges), 0)
        self.take = (self.j, self.i)
        self.visible = self.edge > 3

    def burn(self, paths, dtype="u1", touch=False):
        if not paths:
            return np.zeros(self.shape, dtype)
        return rasterize(
            paths, self.shape, transform=self.transform, dtype=dtype, all_touched=touch
        )

    def field(self, values):
        out = np.zeros(self.shape, values.dtype)
        out[self.take] = values
        return out

    def spectrum(self, root):
        from .spectrum import spectrum

        return spectrum(self, root)

    def layout(self, root):
        roads, aisles, lots, protected, outlines = [], [], [], [], []
        for _, _, tags, points in read(root, self.name + "-osm", self.spec.get("osm")):
            line = tags.get("highway")
            if line or "railway" in tags:
                g = project(sh.LineString(points))
                if line == "service" and tags.get("service") in (
                    "parking_aisle",
                    "driveway",
                ):
                    aisles.append((g.buffer(0.9, quad_segs=3), 1))
                else:
                    roads.append((g.buffer(pavement(tags) + 0.14, quad_segs=4), 1))
                continue
            if len(points) < 4 or points[0] != points[-1]:
                continue
            geom = sh.Polygon(points)
            if not geom.is_valid:
                geom = sh.make_valid(geom)
            p = project(geom)
            if tags.get("area:highway"):
                roads.append((p, 1))
            elif "building" in tags or "building:part" in tags:
                outlines.append((p, 1))
            elif tags.get("amenity") == "parking":
                lots.append((p, 1))
            elif (
                tags.get("natural") == "water"
                or tags.get("waterway")
                or tags.get("leisure") in ("pitch", "golf_course", "track")
                or tags.get("aeroway")
                or tags.get("golf")
            ):
                protected.append((p, 1))
        roof = []
        sizes = [0]
        heights = [0]
        for _, _, meta, wkb in read(
            root, self.name + "-overture", self.spec.get("overture")
        ):
            p = sh.from_wkb(wkb)
            if not p.is_valid:
                p = sh.make_valid(p)
            if p.area < 12:
                continue
            roof.append((project(p), len(sizes)))
            sizes.append(p.area)
            heights.append(meta[1] or 0)
        self.roof = self.burn(roof, "i4")
        self.size = np.asarray(sizes)
        self.height = np.asarray(heights)
        self.lot = self.burn(lots).astype(bool)
        self.aisle = self.burn(aisles).astype(bool)
        self.road = self.burn(roads, touch=True).astype(bool)
        self.reserved = self.burn(protected).astype(bool)
        self.building = self.burn(outlines).astype(bool)
