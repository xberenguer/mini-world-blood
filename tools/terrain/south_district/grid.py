"""USGS/USDA UTM 11N to the shared 2x2 Valley sample lattice."""

import hashlib
import json
from pathlib import Path

import numpy as np
import shapely as sh
import shapely.ops
from pyproj import Transformer
from rasterio.features import rasterize
from rasterio.transform import Affine

XY = Transformer.from_crs(4326, 32611, always_xy=True).transform
GEO = Transformer.from_crs(32611, 4326, always_xy=True).transform
SPACING = 0.60
# USDA raster ID, SW corner in EPSG:32611, columns, rows.
AREAS = {
    "bay": (126219, 663480, 3994620, 2320, 2560),
    "corridor": (126219, 664842, 3994620, 2620, 2560),
    "hangar": (126219, 664842, 3996120, 2620, 1620),
    "north": (126219, 663480, 3996120, 2320, 1620),
    "silver": (126221, 663036, 3989430, 2100, 2100),
}
# The finer level 11 EPT subsets are only used for roof edges at these sites.
DETAIL = {
    "tower": (126219, 663825, 3995190, 1050, 1150),
    "store": (126221, 663340, 3989640, 1100, 1080),
}
BAY = (1024, 336, 1312, 1072)
SILVER = (2384, 2000, 704, 528)
STAMP = 1798320081
PBF = "9c3bddcb5d2fcbc0c648e59301325a34def8986118c1943c26db9afa77ee3c25"
PINS = dict(
    line.split()[::-1]
    for line in Path(__file__).with_name("sources.txt").read_text().splitlines()
    if line
)


def verified(path):
    with path.open("rb") as f:
        digest = hashlib.file_digest(f, "sha256").hexdigest()
    if digest != PINS[path.name]:
        raise ValueError(f"Survey edition mismatch for {path.name}")
    return path


def window(spec):
    _, x, y, w, h = spec
    return sh.box(x, y, x + w * SPACING, y + h * SPACING)


def world(east, north):
    lon, lat = GEO(east, north)
    e = (np.asarray(lon) + 115.1728) * 90000
    n = (np.asarray(lat) - 36.1142) * 111000
    return 830.8245 + 0.277079 * e - 0.267761 * n, 513.8031 - 0.186376 * e - 0.195327 * n


def utm(x, y):
    u = x - 830.8245
    v = y - 513.8031
    return XY(
        -115.1728 + (1.87768864 * u - 2.57400046 * v) / 90000,
        36.1142 + (-1.79164220 * u - 2.66357488 * v) / 111000,
    )


class Grid:
    """One rectangular view on a world-indexed buffer, cropped to each input."""

    def __init__(self, area, block, data, ways):
        self.name = area
        self.spec = AREAS[area]
        self.bounds = window(self.spec)
        self.ways = {k: pair for k, pair in ways.items() if pair[1].intersects(self.bounds)}
        bx, by, bw, bh = block
        x, y = world(*np.array(self.bounds.exterior.coords).T)
        self.left = max(bx, int(x.min()) - 2)
        self.top = max(by, int(y.min()) - 2)
        self.width = min(bx + bw, int(x.max()) + 3) - self.left
        self.height = min(by + bh, int(y.max()) + 3) - self.top
        self.shape = (2 * self.height, 2 * self.width)
        self.transform = Affine(0.5, 0, self.left - 0.5, 0, 0.5, self.top - 0.5)
        x0, y0 = 2 * (self.left - bx), 2 * (self.top - by)
        self.data = data[y0 : y0 + self.shape[0], x0 : x0 + self.shape[1]]
        v, u = np.indices(self.shape, dtype=np.int32)
        self.x, self.y = self.left + u // 2, self.top + v // 2
        e, n = utm(self.left + u * 0.5 - 0.25, self.top + v * 0.5 - 0.25)
        _, base_e, base_n, cols, rows = self.spec
        self.i = np.clip(np.floor((e - base_e) / SPACING).astype(int), 0, cols - 1)
        self.j = np.clip(np.floor((n - base_n) / SPACING).astype(int), 0, rows - 1)
        self.e = e - 664000
        self.n = n - (3990000 if area == "silver" else 3995000)
        self.inside = (
            (e >= base_e)
            & (e < base_e + cols * SPACING)
            & (n >= base_n)
            & (n < base_n + rows * SPACING)
        )
        self.mask_valid = self.inside.copy()
        # Never paint the immutable first-city illustration or a partial
        # duplicate from one of the deliberately overlapping input margins.
        self.inside &= (self.x >= 1380) | (self.y >= 832)
        if area in ("bay", "north"):
            self.inside &= e < 664860
        if area in ("corridor", "hangar"):
            self.inside &= e >= 664860
        if area in ("bay", "corridor"):
            self.inside &= n < 3996138
        if area in ("north", "hangar"):
            self.inside &= n >= 3996138

    def draw(self, shapes, dtype="uint8"):
        valid = [
            (shapely.ops.transform(world, geom), int(value))
            for geom, value in shapes
            if not geom.is_empty
        ]
        if not valid:
            return np.zeros(self.shape, dtype)
        return rasterize(valid, out_shape=self.shape, transform=self.transform, dtype=dtype)

    def mask(self, shapes):
        return self.draw((geom, 1) for geom in shapes).astype(bool)


def read_ways(root):
    ways = {}
    for key, (tags, points, _) in json.loads(verified(root / "ways.json").read_text()).items():
        closed = len(points) >= 4 and points[0] == points[-1]
        line = sh.LineString(points)
        if closed and ("highway" not in tags or tags.get("area:highway")):
            geom = sh.Polygon(points)
            if not geom.is_valid:
                geom = geom.buffer(0)
        else:
            geom = line
        if not geom.is_empty:
            ways[int(key)] = tags, geom
    return ways
