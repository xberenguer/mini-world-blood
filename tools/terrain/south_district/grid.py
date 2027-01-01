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
# Adjacent windows overlap by at least 30 m. The joined airport plan
# is solved only after all the tiles have supplied their full measurements.
AIRFIELD = {
    "laswest": (126219, 664440, 3993420, 2500, 2050),
    "cross": (126219, 665910, 3993420, 2500, 2050),
    "middle": (126219, 667380, 3993420, 2400, 2050),
    "threshold": (126216, 668790, 3993420, 1140, 2050),
    "terminal": (126219, 666378, 3994602, 2070, 2040),
    "delta": (126219, 667590, 3994602, 2050, 2040),
    "cargo": (126216, 668790, 3994602, 1140, 2040),
    "forecourt": (126219, 666378, 3995790, 2070, 1590),
    "eastdeck": (126219, 667590, 3995790, 2050, 1140),
}
AREAS.update(AIRFIELD)
# Airport perimeter and the Boulevard between the two districts.
APPROACH = {
    "davis": (126216, 669402, 3993420, 1140, 2070),
    "russell": (126216, 669402, 3994590, 1140, 1810),
    "spencer": (126216, 668760, 3992388, 1440, 1780),
    "sunset": (126219, 667386, 3992388, 2370, 1780),
    "robin": (126221, 667785, 3991830, 2125, 1095),
    "welcome": (126219, 663594, 3993330, 2200, 2220),
    "town": (126219, 663600, 3992388, 2220, 1660),
    "outlet": (126221, 663606, 3991098, 2520, 2220),
    "village": (126221, 664254, 3989490, 1550, 2750),
    "martin": (126221, 663036, 3990648, 2100, 820),
}
AREAS.update(APPROACH)
# The finer level 11 EPT subsets are only used for roof edges at these sites.
DETAIL = {
    "tower": (126219, 663825, 3995190, 1050, 1150),
    "store": (126221, 663340, 3989640, 1100, 1080),
}
BAY = (1024, 112, 2800, 1440)
SILVER = (1632, 1520, 1744, 1008)
STAMP = 1798320081
PBF = "9c3bddcb5d2fcbc0c648e59301325a34def8986118c1943c26db9afa77ee3c25"
PINS = dict(
    line.split()[::-1]
    for line in Path(__file__).with_name("sources.txt").read_text().splitlines()
    if line
)


def verified(path, *, pins=PINS):
    with path.open("rb") as f:
        digest = hashlib.file_digest(f, "sha256").hexdigest()
    if digest != pins[path.name]:
        raise ValueError(f"Survey edition mismatch for {path.name}")
    return path


def window(spec):
    _, x, y, w, h = spec
    return sh.box(x, y, x + w * SPACING, y + h * SPACING)


def world(east, north):
    lon, lat = GEO(east, north)
    e = (np.asarray(lon) + 115.1728) * 90000
    n = (np.asarray(lat) - 36.1142) * 111000
    return (
        830.8245 + 0.277079 * e - 0.267761 * n,
        513.8031 - 0.186376 * e - 0.195327 * n,
    )


def utm(x, y):
    u = x - 830.8245
    v = y - 513.8031
    return XY(
        -115.1728 + (1.87768864 * u - 2.57400046 * v) / 90000,
        36.1142 + (-1.79164220 * u - 2.66357488 * v) / 111000,
    )


class Lattice:
    """A world-aligned half-sample raster with an absolute local origin."""

    def extent(self, left, top, width, height):
        self.left, self.top, self.width, self.height = left, top, width, height
        self.shape = (2 * height, 2 * width)
        self.transform = Affine(0.5, 0, left - 0.5, 0, 0.5, top - 0.5)

    def draw(self, shapes, dtype="uint8"):
        valid = [
            (shapely.ops.transform(world, geom), int(value))
            for geom, value in shapes
            if not geom.is_empty
        ]
        if not valid:
            return np.zeros(self.shape, dtype)
        return rasterize(
            valid, out_shape=self.shape, transform=self.transform, dtype=dtype
        )

    def mask(self, shapes):
        return self.draw((geom, 1) for geom in shapes).astype(bool)


class Grid(Lattice):
    """One rectangular view on a world-indexed buffer, cropped to each input."""

    def coords(self, box):
        return self.e[box], self.n[box]

    def __init__(self, area, block, data, ways):
        self.name = area
        self.spec = AREAS[area]
        self.bounds = window(self.spec)
        self.ways = {
            k: pair for k, pair in ways.items() if pair[1].intersects(self.bounds)
        }
        bx, by, bw, bh = block
        x, y = world(*np.array(self.bounds.exterior.coords).T)
        self.left = max(bx, int(x.min()) - 2)
        self.top = max(by, int(y.min()) - 2)
        self.width = min(bx + bw, int(x.max()) + 3) - self.left
        self.height = min(by + bh, int(y.max()) + 3) - self.top
        self.extent(self.left, self.top, self.width, self.height)
        x0, y0 = 2 * (self.left - bx), 2 * (self.top - by)
        if data is not None:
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
        if area in AIRFIELD:
            # The same northing is used on both sides of each seam.
            if area in ("laswest", "cross", "middle", "threshold"):
                self.inside &= n < 3994620
            else:
                self.inside &= (n >= 3994620) & (e >= 666396)
            if area in ("laswest", "cross", "middle", "threshold"):
                self.inside &= (e >= max(664440, base_e + 15)) & (
                    e < base_e + cols * SPACING - 15
                )
            elif area in ("terminal", "delta", "cargo"):
                self.inside &= (
                    (e >= base_e + 15)
                    & (e < base_e + cols * SPACING - 15)
                    & (n < 3995808)
                )
            else:
                self.inside &= (
                    (e >= base_e + 15)
                    & (e < base_e + cols * SPACING - 15)
                    & (n >= 3995808)
                )
        elif area in ("corridor", "hangar"):
            self.inside &= e < 666396


def read_ways(root, *, check=verified):
    ways = {}
    for key, (tags, points, _) in json.loads(
        check(root / "ways.json").read_text()
    ).items():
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
