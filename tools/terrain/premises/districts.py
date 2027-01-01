"""Measured neighborhood surfaces for the two Vegas terrain caches.

Compile one panel at a time. Tags describe land use, the multi-band survey
identifies materials, and the independent geometry decides what is visible.
Never bake the acquisition sun or still cars into the evening or day pass.
"""

import numpy as np
from scipy import ndimage as nd

from .districtsurvey import Geometry, panels
from .layers import city, color, paint, tile

SOUTHWEST = ("ElCamino10", "ElCamino00", "ElCamino11", "ElCamino01")
NEIGHBORS = ("Durango", "Craig", "Centennial", "Chinatown")
REGIONS = SOUTHWEST + NEIGHBORS
EXTRA = (
    "AirportIndustry",
    "Boulder",
    "Silverado",
    "Nellis",
    "Charleston",
    "BlueDiamond",
    "Veterans",
    "PaloVerde",
    "Darling",
    "Cameron",
    "SpringValley",
    "Fertitta",
)


def prior_keys(layer):
    # The earlier Camino soil survey is uniquely identified by its
    # registration, opacity, material range and neutral night family. Reuse
    # the exact old night endpoint if we refine the mineral mix here.
    pieces = [part for seq in layer.parts for part in seq]
    table = np.concatenate(pieces)
    k = table["key"]
    x = -18944 + ((k >> 16) % 128 * 256 + k % 256).astype("i4")
    y = -10752 + ((k >> 16) // 128 * 256 + (k >> 8) % 256).astype("i4")
    c = color(table["day"] & 0xFFFFFF).astype("i2")
    earth = (
        (x >= -349)
        & (x <= 714)
        & (y >= 1793)
        & (y <= 2455)
        & ((table["day"] >> 24) == 211)
        & (table["night"] >= 0x1E1F32)
        & (table["night"] <= 0x27283C)
        & (c[:, 0] > 178)
        & (c[:, 0] - c[:, 2] > 31)
    )
    return np.unique(k), np.sort(table[earth], order="key")


def taken(keys, x, y):
    key = tile(x, y) * 65536 + (y % 256) * 256 + x % 256
    return (
        keys[np.searchsorted(keys, key).clip(max=len(keys) - 1)] == key
        if len(keys)
        else np.zeros_like(x, bool)
    )


def group(m, size):
    lab, count = nd.label(m)
    if not count:
        return m
    return m & (np.bincount(lab.ravel())[lab] >= size)


def grain(x, y):
    """Stationary, nondirectional mineral grain, independent of acquisition light."""
    h = x.astype("u4") * 747796405 + y.astype("u4") * 2891336453
    h = ((h >> ((h >> 28) + 4)) ^ h) * 277803737
    return (((h >> 22) ^ h) % 13).astype("i2") - 6


def preserve(q):
    # Church, garden and lit access, the three nines, range and clubhouse
    # have separate surveys. Preserve these exactly, also across panel seams.
    x, y = q.x, q.y
    ex = 1.87768864 * (x + 823.9107853112) - 2.57400046 * (y - 2415.6879021932)
    ny = -1.79164220 * (x + 823.9107853112) - 2.66357488 * (y - 2415.6879021932)
    church = (x >= 54) & (x <= 175) & (y >= 1884) & (y <= 1980)
    course = (ex > -1535) & (ex < 1645) & (ny > -318) & (ny < 519)
    return church | course | q.road[q.take] | q.reserved[q.take] | ~q.visible


def write(layer, q, sel, finish, strength, height=0, night=0):
    x, y = q.x[sel], q.y[sel]
    # Taper only at a true survey edge, never at an internal tile line.
    fringe = np.minimum(1, (q.edge[sel] - 3) / 76.0)
    alpha = np.rint(strength[sel] * fringe).clip(0, 255).astype("u1")
    h = np.broadcast_to(height, q.x.shape)[sel].astype("i4")
    return layer.add(
        x,
        y - (h + 1) // 2,
        paint(finish[sel]),
        np.broadcast_to(night, q.x.shape)[sel],
        alpha,
        h,
    )


def ground(layer, q, keys, soil_table, survey, band, skip, lift):
    r, g, b, f, live, water, neutral, warm, clear = band
    x, y = q.x, q.y
    core = city(x, y)
    faces = survey.faces(x, y)
    kind = survey.kind(x, y)
    valid = (core | (kind == 0)) & ~faces.any(axis=1) & (lift == 0)
    blocked = taken(keys, x, y)
    old = np.zeros(len(x), "u4")
    if q.name in SOUTHWEST and len(soil_table):
        k = tile(x, y) * 65536 + (y % 256) * 256 + x % 256
        v = soil_table[
            np.searchsorted(soil_table["key"], k).clip(max=len(soil_table) - 1)
        ]
        old = np.where(k == v["key"], v["night"], 0)
    vacant = ~blocked | (old > 0)
    valid &= ~skip & ~(q.building | (q.roof > 0))[q.take] & vacant
    valid &= clear >= 6

    def clump(m, k):
        return group(q.field(m), k)[q.take]

    # A spectral class needs independent adjacent support. Dark receivers
    # do not imply asphalt. Newly graded sites are never populated by guess.
    grass = clump((live >= 3) & (f > 78) & ((f - r) * 100 > 19 * (f + r)), 2)
    waterbody = clump(
        (water >= 5) & (b > r + 38) & (g > 107) & (f < 72) & (g > 2 * f), 3
    )
    pavement = clump(
        (neutral >= 5) & (live < 3) & (water < 3) & (r > 73) & (f > 47) & (g > 77), 5
    )
    soil = clump(
        (warm >= 5)
        & (r > 150)
        & (f > 124)
        & (live < 3)
        & (r - g < 0.216 * r)
        & (r - b < 0.46 * r),
        9,
    )
    drives = q.aisle[q.take]
    parking = q.lot[q.take]
    # Commercial service aprons and public lots have different surfaces.
    # Work in broad reflectance bands. Use the same material on both sides
    # of a shadow edge and reject the dark fringe instead of tracing it.
    near = nd.maximum_filter((q.roof > 0) | q.lot | q.aisle, size=25)[q.take]
    paved = pavement & (near | parking | drives | ((neutral >= 7) & (g >= 122)))
    asphalt = paved & ((g < 129) | drives | ((g < 144) & parking))
    cement = paved & ~asphalt
    ground = np.zeros((len(x), 3), "i2")
    opacity = np.zeros(len(x), "i2")

    def shade(m, rgb, strength):
        ground[m] = rgb
        opacity[m] = strength

    # Warmth bins preserve the break between local soils, grading, gravel
    # and exposed pads. The project has an earlier layer on parts of Camino.
    warmth = (r - b) * 100 / np.maximum(1, r)
    shade(soil, (205, 170, 132), 176)
    shade(soil & (warmth < 27), (205, 181, 154), 192)
    shade(soil & (warmth < 21), (215, 196, 166), 188)
    shade(soil & (warmth < 17), (215, 203, 182), 190)
    shade(soil & (warmth >= 32), (196, 157, 119), 190)
    shade(soil & (warmth >= 36), (185, 145, 110), 188)
    shade(soil & (warmth >= 39), (179, 137, 102), 175)
    # Fine tracks in undeveloped ground can be much cooler than the
    # alluvium. Adjacent support and low NIR contrast rule out shrubs.
    grading = clump((warmth < 19) & (f > 105) & (g > 122) & (live < 2) & (water < 2), 4)
    shade(grading & ~near, (182, 169, 148), 188)
    shade(grading & ~near & (warmth < 12), (173, 162, 148), 192)
    shade(cement, (146, 144, 139), 190)
    shade(cement & (g >= 160), (169, 165, 154), 190)
    shade(cement & (g >= 189), (197, 192, 177), 178)
    shade(asphalt, (93, 93, 95), 215)
    shade(asphalt & (b - r > 4), (75, 83, 91), 214)
    shade(asphalt & drives, (75, 77, 81), 219)
    shade(grass, (116, 122, 79), 197)
    shade(grass & ((f - r) * 100 > 29 * (f + r)), (85, 108, 67), 218)
    shade(grass & ((f - r) * 100 > 40 * (f + r)), (58, 87, 53), 224)
    shade(grass & ((f - r) * 100 > 53 * (f + r)), (42, 77, 57), 224)
    shade(waterbody, (61, 143, 164), 224)
    ground += grain(x, y)[:, None]
    draw = valid & (opacity > 0)
    return {
        "grade": write(layer, q, draw, ground, opacity, night=old),
        "mineral_updates": np.count_nonzero(draw & (old != 0)),
        "planted": np.count_nonzero(grass & draw),
        "paved": np.count_nonzero(paved & draw),
        "pools": np.count_nonzero(waterbody & draw),
    }


def roofs(layer, q, keys, survey, band, skip, lift):
    r, _g, b, f, live, water, neutral, _warm, clear = band
    x, y = q.x, q.y
    building = q.roof[q.take]
    good = (
        (building > 0)
        & (live <= 2)
        & (water <= 2)
        & (clear >= 7)
        & (r >= 92)
        & (f > 46)
    )
    count = np.bincount(building, minlength=len(q.size))
    used = np.bincount(building[good], minlength=len(q.size))
    stable = (count >= 5) & (used >= count * 0.56) & (q.size >= 48)
    stable[0] = False

    def typical(v):
        return (
            np.bincount(building[good], weights=v[good], minlength=len(q.size))
            / np.maximum(1, used)
        )[building]

    # The building index is unique within each panel. Choose one material
    # for a whole roof. Separate finishes require broad interior agreement.
    red, blue = typical(r), typical(b)
    warmth = red - blue
    large = q.size[building] >= 1080
    roof = np.empty((len(x), 3), "i2")
    roof[:] = (157, 149, 142)
    roof[(warmth < 20) & (red < 176)] = (118, 117, 116)
    roof[(warmth < 24) & (red >= 192)] = (204, 201, 192)
    roof[(warmth < 18) & (red >= 217)] = (222, 220, 210)
    roof[(warmth < 18) & (red >= 236)] = (230, 229, 221)
    roof[(warmth >= 24) & (warmth < 47)] = (184, 151, 119)
    roof[(warmth >= 47) & (warmth < 68)] = (182, 126, 95)
    roof[warmth >= 68] = (160, 92, 68)
    roof[warmth < -16] = (113, 129, 137)
    # Register to the solar surface, using local rise at the base. The
    # nearest rooftop does not confer a height on an unmapped neighbor.
    h = lift
    dest = y - (h + 1) // 2
    core = city(x, dest)
    faces = survey.faces(x, dest)
    roof_hit = ((faces > 0) & (faces < 250)).sum(1) >= 2
    match = np.where(
        core, np.where(x >= -867, roof_hit, True), survey.kind(x, dest) == 3
    )
    keep = stable[building] & ~skip & match & (h > 0) & (h <= 12)
    keep &= ~taken(keys, x, dest)
    # Substantial cool or pale equipment clusters on larger roofs only.
    # Never derive a footprint from a single dark pixel on its own.
    inner = (nd.minimum_filter(q.roof, 3) == nd.maximum_filter(q.roof, 3))[q.take]
    grille = group(
        q.field(large & inner & good & (neutral >= 6) & (red > 191) & (r < red - 33)), 2
    )[q.take]
    cap = group(
        q.field(large & inner & good & (neutral >= 6) & (red < 210) & (r > red + 38)), 2
    )[q.take]
    roof[grille] = (151, 149, 139)
    roof[cap] = (215, 210, 197)
    roof += grain(x, y)[:, None]
    opacity = np.where(large, 181, 200)
    opacity[~inner] = 159
    opacity[grille | cap] = 191
    return {
        "roof": write(layer, q, keep, roof, opacity, h),
        "buildings": np.unique(building[keep]).size,
        "fittings": np.count_nonzero((grille | cap) & keep),
    }


def add(layer, survey, root, names=REGIONS):
    specs = panels(root)
    keys, soil_table = prior_keys(layer)
    audit = {}
    for name in names:
        geo = Geometry(name, specs[name])
        geo.layout(root)
        audit[name] = surface(layer, survey, root, geo, keys, soil_table)
    return audit


def surface(layer, survey, root, geo, keys, soil_table, *, yards=False):
    """One checked sheet. Never inherit a neighboring survey's roof height."""
    band = geo.spectrum(root)
    blocked = preserve(geo)
    h = survey.rise(geo.x, geo.y)
    result = {}
    if yards:
        from .parishlots import gaps

        # The established clump and roof finishes win over finer fragments.
        result.update(gaps(layer, geo, keys, survey, band, blocked, h))
    result.update(ground(layer, geo, keys, soil_table, survey, band, blocked, h))
    result.update(roofs(layer, geo, keys, survey, band, blocked, h))
    # The acquisition supports a cooler pavement finish. Shift only
    # neutral road material, preserving markings and all nighttime lamps.
    _r, g, _b, _f, live, aqua, neutral, _, _clear = band
    x, y = geo.x, geo.y
    road = (
        geo.road[geo.take]
        & geo.visible
        & (h == 0)
        & (neutral >= 7)
        & (g > 59)
        & (g < 139)
        & (aqua < 2)
        & (live < 2)
    )
    road &= ~taken(keys, x, y) & ~survey.faces(x, y).any(axis=1)
    road &= ~geo.reserved[geo.take] & ~geo.building[geo.take]
    road &= city(x, y) | (survey.kind(x, y) == 1)
    result["pavement"] = layer.add(
        x[road],
        y[road],
        0x6E7B89,
        0,
        np.rint(181 * np.minimum(1, (geo.edge[road] - 3) / 90.0)),
        128,
    )
    return result
