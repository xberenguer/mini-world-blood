"""Registered scene geometry which the offline retouch must leave alone."""

import re
import struct
from dataclasses import dataclass

from rasterio.features import rasterize
from rasterio.transform import Affine

from .sources import HEIGHT, LEFT, SHAPE, TOP, WIDTH, X, Y, np, project, verified


def fill(items, *, touch=False, step=1, dtype="u1"):
    # Shapes already in world space. Current OSM projection samples at
    # x+/-0.25. The same edge origin works at every sampling density.
    transform = Affine(1 / step, 0, LEFT - 0.5, 0, 1 / step, TOP - 0.5)
    return rasterize(
        items,
        out_shape=(HEIGHT * step, WIDTH * step),
        transform=transform,
        all_touched=touch,
        dtype=dtype,
    )


def mask(polygons, *, touch=False):
    return fill(((p, 1) for p in polygons), touch=touch).astype(bool)


def measure(value):
    match = re.match(r"[0-9]+(?:[.][0-9]+)?", value)
    if not match:
        return 0
    meters = float(match.group())
    if value.endswith(("ft", "'")):
        meters *= 0.3048
    return int(meters + 0.5)


def pavement(t):
    """Native radius including the project's curb. Reserve trails too.

    OSM width and lane counts take precedence. The extracted local tag
    set omits one-way, so use the wider two-way default on a missing
    arterial width. Don't lose small driveways and clipped link ends.
    """
    k = t.get("highway", "")
    width = min(100, measure(t.get("width", "")))
    lanes = min(12, measure(t.get("lanes", "")))
    if k in ("primary", "secondary", "trunk", "tertiary"):
        meters, edge = 4 * (lanes or 4) + 1, 2.5
    elif k.endswith("_link"):
        meters, edge = 4 * (lanes or 1) + 3, 1.75
    elif k in ("residential", "unclassified", "living_street", "construction"):
        meters, edge = 8, 1.75
    elif k in ("footway", "cycleway", "path", "steps", "pedestrian"):
        meters, edge = 2, 0.5
    elif "railway" in t:
        meters, edge = 4, 1.1
    else:
        meters, edge = 5, 0.5
    return 0.5 * ((width or meters) * 0.323 + edge)


def roads(ways):
    surfaces = []
    for t, g in ways.values():
        if "area:highway" in t:
            surfaces.append(project(g))
        elif "highway" in t or "railway" in t:
            # The outward allowance exceeds the maximum arc chord error,
            # plus coordinate rounding and the last approach to a curb.
            p = project(g)
            surfaces.append(p.buffer(pavement(t) + 0.15, quad_segs=12))
    return mask(surfaces, touch=True)


def landmarks(ways):
    # JOHN_X/Y/W/H are in display half-cells. Include the complete dome,
    # paths, parked car rows and gates, with an additional 4 native cells.
    stay = (X >= 54) & (X <= 175) & (Y >= 1884) & (Y <= 1980)
    stay |= mask([project(ways[27525093][1].buffer(8))], touch=True)
    # Course limits in src/spanishcourse.blood are local east/north, not
    # screen coordinates. Allow a 60 m margin at each outside cut.
    a = X + 823.9107853112
    b = Y - 2415.6879021932
    e = 1.87768864 * a - 2.57400046 * b
    n = -1.79164220 * a - 2.66357488 * b
    stay |= (e < 1645) & (e > -1535) & (n > -318) & (n < 519)
    # Keep every sampled approach registration for Hacienda and Russell.
    for x, y in (
        (381, 2014),
        (165, 2164),
        (-47, 2313),
        (-56, 2323),
        (160, 2172),
        (373, 2024),
        (172, 1853),
        (-50, 2007),
        (-267, 2157),
        (-277, 2167),
        (-57, 2015),
        (164, 1863),
    ):
        stay[y - TOP : y - TOP + 2, x - LEFT : x - LEFT + 2] = True
    # The two tagged construction plots can postdate the photography.
    stay |= mask(
        [project(g) for t, g in ways.values() if t.get("landuse") == "construction"],
        touch=True,
    )
    return stay


def houses(root):
    path = verified(root / "city-homes.bin")
    # VIB1. One span can begin in the previous section or cast its
    # projected top into the crop from the next section down.
    idx = np.memmap(path, "<u4", "r", offset=32, shape=10753)
    spans = np.memmap(path, "u1", "r", offset=32 + 4 * 10753, shape=(int(idx[-1]), 8))
    assert idx[-1] == 270474
    x0, y0 = LEFT + 18944, TOP + 10752
    target = np.zeros(SHAPE, bool)
    for j in range(y0 // 256, (y0 + HEIGHT + 14) // 256 + 1):
        for i in range(x0 // 256 - 1, (x0 + WIDTH) // 256 + 1):
            k = j * 128 + i
            for x, y, w, _, z, *_ in spans[idx[k] : idx[k + 1]].astype("i4"):
                x += i * 256 - x0
                y += j * 256 - y0
                first = y - (z + 1) // 3
                if x + w <= 0 or x >= WIDTH or y < 0 or first >= HEIGHT:
                    continue
                target[
                    max(first, 0) : min(HEIGHT, y + 1), max(x, 0) : min(WIDTH, x + w)
                ] = True
    assert np.count_nonzero(target) == 2417
    return target


def pavement_tones(root):
    row0, col0 = TOP + 1664, LEFT + 6243
    data = np.memmap(verified(root / "city-pavement.bin"), "u1", "r")
    out = np.zeros(SHAPE, bool)
    for j in range(row0 // 64, (row0 + HEIGHT - 1) // 64 + 1):
        for i in range(col0 // 64, (col0 + WIDTH - 1) // 64 + 1):
            (p,) = struct.unpack_from("<I", data, 64 + 4 * (174 * j + i))
            if not p:
                continue
            ptr = p + 24
            for groups in struct.unpack_from("<3Q", data, p):
                for group in range(64):
                    if not (groups >> group) & 1:
                        continue
                    (word,) = struct.unpack_from("<Q", data, ptr)
                    ptr += 8
                    for bit in range(64):
                        if not (word >> bit) & 1:
                            continue
                        x = i * 64 + 8 * (group % 8) + bit % 8 - col0
                        y = j * 64 + 8 * (group // 8) + bit // 8 - row0
                        if 0 <= x < WIDTH and 0 <= y < HEIGHT:
                            out[y, x] = True
    return out


def ground_tones(root):
    v = np.memmap(verified(root / "city-ground.bin"), "<u4", "r", offset=64)
    out = np.zeros(SHAPE, bool)
    for y in range(HEIGHT):
        j = y + TOP + 1664
        for word in v[4865 + int(v[j]) : 4865 + int(v[j + 1])]:
            x = (int(word) & 16383) - 6243 - LEFT
            end = x + 1 + (int(word) >> 20)
            if x < WIDTH and end > 0:
                out[y, max(0, x) : min(WIDTH, end)] = True
    return out


def canopy(root):
    path = verified(root / "canopy.bin")
    index = np.memmap(path, "<u4", "r", offset=64, shape=696 * 608 + 1)
    seq = np.memmap(
        path, "u1", "r", offset=64 + index.nbytes, shape=(int(index[-1]), 2)
    )
    out = np.zeros(SHAPE, bool)
    x0, y0 = LEFT + 6243, TOP + 1664
    for j in range(y0 // 8, (y0 + HEIGHT - 1) // 8 + 1):
        for i in range(x0 // 16, (x0 + WIDTH - 1) // 16 + 1):
            k = 696 * j + i
            for bits, key in seq[index[k] : index[k + 1]].astype("i4"):
                y = 8 * j + key // 32 - y0
                if 0 <= y < HEIGHT:
                    x = 16 * i + 4 * ((key // 4) % 4) - x0
                    for q in range(4):
                        if (bits >> (2 * q)) & 3 and 0 <= x + q < WIDTH:
                            out[y, x + q] = True
    return out


def projection(root):
    data = np.memmap(
        verified(root / "sun.bin"), "u1", "r", offset=32, shape=(2432, 2880, 2)
    )
    assert struct.unpack("<4s5I", (root / "sun.bin").open("rb").read(24)) == (
        b"SUN1",
        1798320081,
        557152606,
        3635120216,
        1956967931,
        0,
    )
    z, opens = data[(Y + 1664) // 2, (X + 867) // 2].transpose(2, 0, 1)
    inside = ((opens >> (((X + 867) & 1) + 2 * (Y & 1))) & 1) == 0
    # Check sparse roof receivers separately from wall and ground bits.
    r = np.memmap(
        verified(root / "roof-sun.bin"), "<u4", "r", offset=32, shape=(5487775, 2)
    )
    for start in range(0, len(r), 65536):
        pts = r[start : start + 65536]
        y = (pts[:, 0] // 5760).astype("i4") - 1664 - TOP
        x = (pts[:, 0] % 5760).astype("i4") - 867 - LEFT
        ok = (x >= 0) & (x < WIDTH) & (y >= 0) & (y < HEIGHT)
        if ok.any() and not np.all(inside[y[ok], x[ok]]):
            raise ValueError("RFS1 disagrees with SUN1")
    assert int(inside.sum()) == 168488
    return inside, z


def base_material(root):
    north = 1536 * 3200
    size = north + 5760 * 1664
    data = np.memmap(
        verified(root / "valley.bin"), "u1", "r", offset=32, shape=(2, size, 3)
    )
    day, night = data[:, north + (Y - 1536) * 5760 + X + 867, 2::-1]
    return day, night


@dataclass
class Guard:
    road: np.ndarray
    stay: np.ndarray
    occupied: np.ndarray
    rise: np.ndarray
    home: np.ndarray
    trees: np.ndarray
    pavement: np.ndarray
    tone: np.ndarray
    bright: np.ndarray

    def reserve(self):
        return (
            self.road
            | self.stay
            | self.occupied
            | (self.rise != 0)
            | self.home
            | self.trees
            | self.pavement
            | self.bright
        )


def registrations(root, ways):
    cover, z = projection(root)
    # Leave the street and lane palette, blended edges and dark recesses
    # of the original raster intact, even outside the mapped OSM buffer.
    day, night = base_material(root)
    r, g, b = day.astype("i2").transpose(2, 0, 1)
    lane = (r - b >= 15) & (r - b <= 28) & (g - b >= 0) & (g - b <= 8) & (g <= 126)
    return Guard(
        roads(ways) | lane,
        landmarks(ways),
        cover,
        z,
        houses(root),
        canopy(root),
        pavement_tones(root),
        ground_tones(root),
        night.max(axis=2) > 100,
    )
