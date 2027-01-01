"""Build NGF1, an offline daylight ground mask for Las Vegas National.

python -B -m tools.terrain.national.ground PBF INPUT NORTH SUN CANOPY OUTPUT
See --help for the registered sources. No network, image export or city edits.
Geometry © OpenStreetMap contributors, ODbL 1.0, Nevada 2026-12-26.
"""
import argparse
import hashlib
import os
from pathlib import Path
import struct

import numpy as np
from PIL import Image
from pyproj import Transformer
import shapely as sh

from ... import canopy, northgolf as ng
from .. import strip_roofs
from ..east_mask import ROOT
from ..lots import checked
from . import osm

# USDA NAIP, 2024-05-16, rasters 126219/126216/126250/126247. South-west
# corner in EPSG:32611. USGS NV_ClarkCo_2_B22 relief from south_district
# sources.relief, signed decimetres above local grade, -1000 = no return.
EAST, NORTH, STEP = 668400, 3998640, .60
COLS, ROWS = 1690, 2390
SOURCES = {
    "n-rgb.png": (7457839, "8883853a4c2a9d05a9549d4028c7f90db2920853c8a449eae78029d2f69ae190"),
    "n-nir.png": (2288776, "eaa85d9585648e8c7e02c64449fd84df2d23e35973ada2313d83b6733aa1aa3d"),
    "n-z.npy": (8078328, "814031b768aeeaa1f70ef3673ba15e9997a5f0eec8bfdc31d6c95077d2af8c3e"),
}
# Same neutral MWLN, SUN1 and CNP1 as the original northern survey.
LEFT, TOP, WIDTH, HEIGHT = 1536, -752, 464, 416
STAMP, MWLN, SUN, CNP = 1798320081, 0xd8ab8858, 0xa3a10ea4, 0x380fb3c6
HEADER = struct.Struct("<4s5I4h")
EARTH = 31
FAIR = osm.FAIRWAYS + osm.FAIRWAY_RELATIONS
BITS = np.array([1, 2, 4, 8], dtype="u1")
GEO = Transformer.from_crs(32611, 4326, always_xy=True)


def require(ok, message):
    if not ok:
        raise ValueError(f"National registration failed ({message})")


def verify(folder, north, sun, trees):
    for name, pin in SOURCES.items():
        checked(folder / name, *pin)
    checked(north, *strip_roofs.EDITION["north.bin"])
    checked(sun, *strip_roofs.EDITION["sun.bin"])
    checked(trees, canopy.PACK_SIZE, canopy.PACK_SHA256)
    for path, end in ((north, MWLN), (sun, SUN), (trees, CNP)):
        with path.open("rb") as f:
            f.seek(-4, 2)
            require(f.read() == struct.pack("<I", end), path.name)


def native(geom, clipped=False):
    def project(e, n):
        lon, lat = GEO.transform(e, n)
        # Recover the PBF's integer locations before map_nodes arithmetic.
        # Keep interpolated endpoints of the clipped open drain at full precision.
        if not clipped:
            lon = np.rint(lon * 1e7) * 1e-7
            lat = np.rint(lat * 1e7) * 1e-7
        return strip_roofs.native(lon, lat)
    return sh.transform(geom, project, interleaved=False)


def coverage(polygon):
    def ring(line):
        return ng.union({0: list(line.coords)}, [0])
    bits = ring(polygon.exterior)
    for hole in polygon.interiors:
        for k, cut in ring(hole).items():
            bits[k] &= ~cut
    return {k: v for k, v in bits.items() if v}


def geometry(layers):
    course = native(layers["course"])
    keys = np.array(sorted(k for k, m in coverage(course).items() if m == 15), "i4")
    y, x = divmod(keys, ng.COLS)
    x, y = x + ng.LEFT, y + ng.TOP
    require(len(keys) == 53119 and x.min() >= LEFT and x.max() < LEFT + WIDTH and
            y.min() >= TOP and y.max() < TOP + HEIGHT, "course footprint")

    # Retain the identity of each original brush, including lawn on 3.
    # Resolve interiors before combining the fairways. Never infer a green
    # or tee from a pin, or extend the course through the residential island.
    ids = np.zeros_like(keys)
    bits = np.zeros(len(keys), "u1")
    plots = [*layers["fairway"].geoms, layers["range"], *layers["rough"].geoms]
    for way, poly in zip((*FAIR, osm.RANGE, *osm.GRASS), plots, strict=True):
        require(len(poly.interiors) == int(way in osm.FAIRWAY_RELATIONS), "fairway rings")
        cells = coverage(native(poly))
        use = np.fromiter(cells.keys(), "i4")
        _, row, idx = np.intersect1d(keys, use, assume_unique=True, return_indices=True)
        require(not ids[row].any(), "overlapping paint")
        ids[row] = way
        bits[row] = np.fromiter(cells.values(), "u1")[idx]

    # Check *whole* native footprints as well as centre taps. A narrow line
    # or a sliver of bunker can run between all four samples. Tracks do not
    # inherit the other club's service-road brush. Tioga includes its casing.
    guards = [native(layers[name], name == "wash") for name in
              ("water", "bunkers", "lot", "buildings", "path", "wash", "bridges")]
    guards.append(guards[-1].geoms[-1].buffer((8 * .323 + 1.75) / 2))
    sh.prepare(course)
    for guard in guards:
        sh.prepare(guard)
    inside = np.zeros(len(keys), bool)
    for i in range(0, len(keys), 4096):
        s = slice(i, i + 4096)
        footprint = sh.box(x[s] - .5, y[s] - .5, x[s] + .5, y[s] + .5)
        inside[s] = sh.contains_properly(course, footprint)
        for guard in guards:
            inside[s] &= ~sh.intersects(guard, footprint)
    return keys, ids, bits, inside


def occupied(trees, keys):
    """Decode only CNP1 blocks intersecting the site. No projected shadows."""
    raw = trees.read_bytes()
    count, = struct.unpack_from("<I", raw, 32)
    require(raw[:64] == canopy.header(count), "CNP1")
    index = np.frombuffer(raw, "<u4", canopy.BLOCKS + 1, 64)
    x0, y0 = 2 * (LEFT - canopy.LEFT), 2 * (TOP - canopy.TOP)
    x1, y1 = x0 + WIDTH * 2, y0 + HEIGHT * 2
    require(y0 % 16 == y1 % 16 == 0, "CNP1 block rows")
    marks = np.zeros((HEIGHT * 2, WIDTH * 2), bool)
    for j in range(y0 // 16, y1 // 16):
        for i in range(x0 // 32, (x1 + 31) // 32):
            block = j * (canopy.WIDTH // 16) + i
            lo, hi = (canopy.INDEX_END + 2 * int(a) for a in index[block:block+2])
            for lane, code in struct.iter_unpack("BB", raw[lo:hi]):
                v = j * 16 + (code >> 4) - y0
                u = i * 32 + 8 * ((code >> 2) & 3) - x0
                for bit in range(8):
                    if lane & (1 << bit) and 0 <= u + bit < 2 * WIDTH:
                        marks[v, u + bit] = True
    y, x = divmod(keys, ng.COLS)
    cells = marks.reshape(HEIGHT, 2, WIDTH, 2).sum(axis=(1, 3))
    hits = cells[y + ng.TOP - TOP, x + ng.LEFT - LEFT]
    require(hits.sum() == 11290 and np.count_nonzero(hits) == 3991, "CNP1 occupancy")
    return hits != 0


def registered(north, sun, keys):
    """Reproduce solar_clear band 1 on the exact requested keys, in order."""
    y, x = divmod(keys, ng.COLS)
    words = np.memmap(north, "<u4", "r", 32, (ng.BAND,))[keys]
    atlas = np.memmap(sun, "u1", "r")
    flags = atlas[33 + 2 * ((y // 2) * 2880 + x // 2)]
    receiver = (flags >> (x % 2 + 2 * (y % 2))) & 1
    opened = ((words >> 24) == 0) & (receiver != 0)
    day = words & 0xffffff
    # SUN1 repairs use the wider absolute survey stride, unlike MWLN.
    rows = {int(k): i for i, k in enumerate(y * 5760 + x)}
    for k, old, new in struct.iter_unpack("<III", memoryview(atlas)[ng.SOLAR_BASE:-4]):
        i = rows.get(k)
        if i is not None and day[i] == old:
            day[i] = new & 0xffffff
    require(opened.sum() == 52755, "solar receivers")
    return day, opened


def old_lawn(k, prior, mask):
    """Exact original tap values at a lawn edge, including untouched soil."""
    y, x = divmod(k, ng.COLS)
    colors = []
    for j in range(4):
        u, v = 2 * x + j % 2, 2 * y + j // 2
        grain = ng.grain(u, v)
        if mask & (1 << j):
            delta = prior - 15 + ng.grain(u // 4, v // 3) % 29 - 14 + grain % 17 - 8
            base = (121, 145, 67)
        else:
            delta = ng.grain(x, y) % 12 + grain % 16 + ng.grain(u // 19, v // 11) % 7 - 16
            base = (210, 181, 158)
        colors.append(tuple(c + delta for c in base))
    rgb = [((a+c)//2 + (b+d)//2)//2 for a, b, c, d in zip(*colors)]
    # day_grade clips dark blue to 12 (notably the range's low seed).
    return sum(max(floor, (6*c-bias)//5) << shift for c, bias, floor, shift in
               zip(rgb, (251, 234, 209), (6, 6, 12), (16, 8, 0)))


def materials(keys, ids, bits, day, opened):
    soil = np.fromiter((ng.soil(int(k)) for k in keys), "u4") == day
    ways = np.isin(ids, osm.FAIRWAYS)
    relations = np.isin(ids, osm.FAIRWAY_RELATIONS)
    prior = np.where((ids == 0) | relations, EARTH, ids % 31).astype("u1")
    exact = soil.copy()
    for i in np.flatnonzero(prior != EARTH):
        exact[i] = old_lawn(int(keys[i]), int(prior[i]), int(bits[i])) == day[i]
    exact &= opened
    require((soil & opened).sum() == 36843 and (exact & relations).sum() == 5604,
            "neutral ground")
    full = exact & (bits == 15)
    require((full & ways).sum() == 5360 and (full & (ids == osm.RANGE)).sum() == 1628,
            "way-specific lawns")
    return exact, prior


def locations(keys):
    """NAIP and lidar indices in south-up order for TL TR BL BR."""
    y, x = divmod(keys, ng.COLS)
    xy = np.column_stack((x + ng.LEFT, y + ng.TOP))
    centres = xy[:, None] + np.array([[-.25, -.25], [.25, -.25], [-.25, .25], [.25, .25]])
    en = strip_roofs.metric(centres.reshape(-1, 2))
    cols, rows = np.floor((en - [EAST, NORTH]) / STEP).astype("i4").T
    require(cols.min() >= 16 and rows.min() >= 16 and
            cols.max() < COLS - 16 and rows.max() < ROWS - 16, "sheet extent")
    return rows.reshape(-1, 4), cols.reshape(-1, 4)


def photo(folder, band, mode):
    with Image.open(folder / f"n-{band}.png") as im:
        require(im.size == (COLS, ROWS) and im.mode == mode, band)
        return np.asarray(im)[::-1]


def observations(folder, keys):
    """Box means over 1.8 m, centred separately on each quarter."""
    y, x = locations(keys)

    def total(a):
        out = np.zeros(x.shape, "i4")
        for j in (-1, 0, 1):
            for i in (-1, 0, 1):
                out += a[y+j, x+i]
        return out

    rgb = photo(folder, "rgb", "RGB")
    red, green, blue = (total(channel) // 9 for channel in rgb.transpose(2, 0, 1))
    nir = total(photo(folder, "nir", "L")) // 9
    z = np.load(folder / "n-z.npy", allow_pickle=False, mmap_mode="r")
    require(z.shape == (ROWS, COLS) and z.dtype == "<i2", "lidar")
    low = total((z >= -8) & (z <= 8))
    high = total(z > 13)
    return red, green, blue, nir, low, high


def neighbourhood(keys, values, radius):
    """Nearby quarter sums. The course has more than one radius of padding."""
    y, x = divmod(keys, ng.COLS)
    r = 2 * (y + ng.TOP - TOP)[:, None] + [0, 0, 1, 1]
    c = 2 * (x + ng.LEFT - LEFT)[:, None] + [0, 1, 0, 1]
    table = np.zeros((2 * HEIGHT + 1, 2 * WIDTH + 1), "i4")
    table[r+1, c+1] = values
    table.cumsum(axis=0, out=table)
    table.cumsum(axis=1, out=table)
    r0, r1 = r-radius, r+radius+1
    c0, c1 = c-radius, c+radius+1
    return table[r1, c1] - table[r1, c0] - table[r0, c1] + table[r0, c0]


def classify(keys, ids, bits, eligible, observation):
    red, green, blue, nir, low, high = observation
    # Digital counts, not surface reflectance. A pond here has higher
    # apparent NDVI than the fairways. Keep the polygon guards, near-IR
    # floor and positive low returns independent of the red/NIR test.
    ndvi = (nir - red) * 100 // (nir + red)
    excess = 2 * green - red - blue
    ground = (low >= 1) & (high == 0)
    here = ground & eligible[:, None]
    green_cut = (nir >= 135) & (ndvi >= 25) & (excess >= 10)
    worn = (nir >= 175) & (ndvi >= 12) & (green - blue >= 26) & (excess >= 17)
    # A separate test for shaded turf. Do not imprint a May tree shadow as
    # a bare-earth gap or pass its darkness to the seasonal palette.
    shade = (nir >= 50) & (ndvi >= 36) & (green - red >= 3) & (low >= 2)
    support = neighbourhood(keys, here & (green_cut | worn | shade), 2)
    turf = here & (support >= 5) & (green_cut | worn | shade)
    # A documented fairway may be worn. Honour its footprint without
    # crossing an elevated object, open water or a patch of hard surfacing.
    mapped = (bits[:, None] & BITS) != 0
    hard = ((nir < 135) & (ndvi < 15)) | ((ndvi < 7) & (excess < 10))
    keep = (here & ~hard) | ~mapped
    permitted = eligible & keep.all(axis=1)
    practice = ids == osm.RANGE
    grass = np.isin(ids, osm.GRASS)
    # The driving range is a separate material. Require positive turf
    # evidence within the original range itself, even for a mapped lawn.
    permitted &= ~practice | (turf & mapped).any(axis=1)
    fair = np.where(grass, 0, bits).astype("u1")
    rough = np.where(grass, bits, (turf & ~mapped) @ BITS).astype("u1")
    fair[~permitted] = 0
    rough[~permitted] = 0

    # Broad vigour only, never a luminance channel. Pool supported,
    # sunlit samples over 11 x 11 quarter positions and quantize once per
    # native cell. With too little evidence keep the neutral category.
    lit = here & (nir >= 175) & (green - blue >= 10) & (turf | mapped) & ~hard
    weight = neighbourhood(keys, lit, 5).sum(axis=1)
    value = neighbourhood(keys, ndvi * lit, 5).sum(axis=1)
    mean = np.where(weight >= 24, value // np.maximum(1, weight), 46)
    vigour = np.searchsorted([27, 40, 53], mean, side="right").astype("u1")
    return fair, rough, vigour


def pack(keys, day, ids, bits, eligible, prior, fair, rough, vigour):
    """One LE pair per changed native cell. Old RGB is a registration
    check, never the new paint. The range flag reinterprets fair bits only.
    """
    take = (fair | rough) != 0
    practice = (ids == osm.RANGE) & take
    require(not (take & ~eligible).any() and not (fair & rough).any(), "cell ownership")
    require(np.all((fair | rough) < 16) and np.all(prior <= EARTH) and
            np.all(vigour < 4) and np.all(day <= 0xffffff), "record lanes")
    # For every original lawn, the consumer must be able to infer exactly
    # which taps were lawn, including the grass-only pieces either side of 3.
    lawn = take & (prior != EARTH)
    require(np.all(np.where(fair, fair, rough)[lawn] == bits[lawn]), "old lawn taps")
    require(set(ids[take]) == {0, *FAIR, *osm.GRASS, osm.RANGE}, "course coverage")
    require(np.all(np.diff(keys) > 0) and 0 <= keys[0] <= keys[-1] < ng.BAND < 1 << 24,
            "north index")

    data = np.empty((take.sum(), 2), "<u4")
    change = fair.astype("u4") | (rough.astype("u4") << 4)
    source = prior.astype("u4") | (practice.astype("u4") << 5) | (vigour.astype("u4") << 6)
    data[:, 0] = keys[take].astype("u4") | (change[take] << 24)
    data[:, 1] = day[take] | (source[take] << 24)
    head = HEADER.pack(b"NGF1", STAMP, MWLN, SUN, CNP, len(data), LEFT, TOP, WIDTH, HEIGHT)
    raw = head + data.tobytes()
    return raw + struct.pack("<I", canopy.crc32c(raw))


def build(pbf, folder, north, sun, trees):
    verify(folder, north, sun, trees)
    keys, ids, bits, inside = geometry(osm.load(pbf))
    day, opened = registered(north, sun, keys)
    exact, prior = materials(keys, ids, bits, day, opened)
    eligible = exact & inside & ~occupied(trees, keys)
    fair, rough, vigour = classify(keys, ids, bits, eligible, observations(folder, keys))
    return pack(keys, day, ids, bits, eligible, prior, fair, rough, vigour)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("pbf", type=Path, help="registered Nevada OSM PBF")
    parser.add_argument("input", type=Path, help="directory with n-rgb.png, n-nir.png and n-z.npy")
    parser.add_argument("north", type=Path, help="neutral MWLN v2")
    parser.add_argument("sun", type=Path, help="matching SUN1 including the repair trailer")
    parser.add_argument("canopy", type=Path, help="matching neutral CNP1")
    parser.add_argument("output", type=Path, help="new private national.bin outside the checkout")
    args = parser.parse_args()
    dst = args.output
    if dst.is_symlink() or dst.resolve().is_relative_to(ROOT):
        parser.error("Use a private output outside the checkout")
    blob = build(args.pbf, args.input, args.north, args.sun, args.canopy)
    if dst.exists():
        checked(dst, len(blob), hashlib.sha256(blob).hexdigest())
    else:
        fd = os.open(dst, os.O_WRONLY | os.O_CREAT | os.O_EXCL, 0o600)
        with os.fdopen(fd, "wb") as f:
            f.write(blob)
    crc, = struct.unpack_from("<I", blob, len(blob) - 4)
    print(f"NGF1 {(len(blob)-36)//8} cells, {len(blob)} bytes, CRC32C {crc:08x}, "
          f"SHA256 {hashlib.sha256(blob).hexdigest()}")


if __name__ == "__main__":
    main()
