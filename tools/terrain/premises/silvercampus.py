"""Silverton Village and Bass Pro Shops, on the native south district grid.

The private window combines Clark B22 above-grade decimetres, NAIP 126221
(2024-05-16) and registered SDT1, CNP1 and premises controls. The September
2025 grading review supersedes the older cuts west of Dean Martin and south
of Hyatt. Coordinates are UTM 11N metres from 664000 E, 3990000 N.
© OpenStreetMap contributors, ODbL 1.0.
"""

import hashlib

import numpy as np
from scipy.ndimage import uniform_filter

from ..south_district.grid import utm
from .layers import LEFT as SHEET_LEFT
from .layers import TOP as SHEET_TOP
from .layers import color, paint, tile

WINDOW = "ac64e8acc1c0cb51d8377a01688930ef34bf9a49cc8d56392b58732c7c32e286"
STORE = "3529743df8412e78257508ab90b7faaaef816994642ac7f2c7c14fa3442b2202"
LEFT, TOP = 2512, 2208


def _claims(layer, earlier, x, y):
    # VPR1 takes the last material at each address. Only the exact prior
    # survey may be refined. An edit to even one byte wins over us.
    keys = tile(x, y) * 65536 + (y % 256) * 256 + x % 256
    order = keys.argsort()
    ordered = keys[order]
    taken = np.zeros(len(x), bool)
    matched = taken.copy()
    if not len(x):
        return taken, matched
    for part in layer.parts[0]:
        k = part["key"]
        local = part[(k >= ordered[0]) & (k <= ordered[-1])]
        at = np.searchsorted(ordered, local["key"])
        hit = ordered[at] == local["key"]
        addresses = order[at[hit]]
        local = local[hit]
        i = np.searchsorted(earlier["key"], local["key"]).clip(max=len(earlier) - 1)
        same = earlier[i] == local
        taken[addresses[~same]] = True
        matched[addresses[same]] = True
    return taken, matched


def _evidence(data, east, north):
    # The source runs north to south from row 870 to 2009 of the Silver
    # sheet. Measure populations of materials, never a brightness texture.
    i = np.floor((east + 964) / 0.6).astype(int)
    j = 1139 - np.floor((north + 516) / 0.6).astype(int)
    r, g, b = np.moveaxis(data["rgb"].astype("i2"), -1, 0)
    ir, z = data["nir"].astype("i2"), data["z"]

    def share(mask, width):
        values = uniform_filter(mask.astype("f"), width)[j, i]
        return values.mean(axis=1)

    # Low, exposed mineral returns. The broad grey area and its darker
    # east inset differ from the buff south rim in chroma as well as NIR.
    low = (z >= -8) & (z <= 8)
    fill = (
        low & (r > 164) & (g > 146) & (r > g) & (g > b) & (ir > 130) & (ir < 1.22 * r)
    )
    pale = share(fill & (g > 212) & (ir > 211), 13)
    grey = share(fill & (r - b < 39) & (g - b < 27), 13)
    dense = share(fill & (r - b < 38) & (ir < 195) & (g < 197), 13)
    ochre = share(fill & (r - b > 54), 9)
    # A wide vote discards individual vehicles, stall lines and pole shade.
    paved = (
        low
        & (g > 84)
        & (g < 156)
        & (abs(r - g) < 9)
        & (abs(g - b) < 13)
        & (ir < 1.3 * r)
    )
    asphalt = share(paved, 19)
    faded = share(paved & (g >= 125), 19)
    leaf = (z > 7) & (z < 128) & (g > 51) & (g > b + 5) & (r < 163) & (g >= r - 14)
    canopy = share(leaf & (ir > 99) & (ir > 1.33 * r) & (ir > r + 27), 5)
    stone = (z >= -19) & (z <= 4) & (r > 165) & (r < 235) & (g > 150) & (b > 122)
    gravel = share(
        stone
        & (g - b > 9)
        & (g - b <= 30)
        & (r - g >= 5)
        & (r - g < 23)
        & (ir < 1.16 * r),
        5,
    )
    return pale, grey, dense, ochre, asphalt, faded, canopy, gravel


def _surfaces(data, e, n, kind, plan, lot, deck):
    pale, grey, dense, ochre, asphalt, faded, canopy, gravel = _evidence(data, e, n)
    # Place the broad transitions on four measured quarters. Only the
    # registered material classes can carry the colour of the open fields.
    land = kind == 4
    central = (
        (land & (plan == 2))
        | ((kind == 12) & (plan == 0))
        | ((kind == 10) & (plan == 0))
    )
    court = central & (e > -744) & (e < -364) & (n > -408) & (n < -216)
    # Match the separate Blood sand, darker inset and pale north cut
    # palettes. Keep their own aggregate grain and all dynamic illumination.
    base = np.select(
        [(kind == 12)[..., None], (kind == 10)[..., None]],
        [[166, 144, 125], [203, 178, 153]],
        default=[197, 172, 146],
    ).mean(axis=1)
    target = (
        [206, 188, 164]
        + pale[:, None] * [32, 36, 36]
        - grey[:, None] * [29, 19, 9]
        - dense[:, None] * [21, 21, 21]
        + ochre[:, None] * [0, -14, -26]
    )
    cut = (kind == 10).all(axis=1)
    target[cut] = [235, 221, 198]
    yield "shelbourne", court.all(axis=1), target - base, 234

    # The recent west and southeast pads are smoother. Only use their
    # confirmed plan limits. Do not retain superseded excavations, stockpiles
    # or lines from the 2024 work. Avoid the uncertain Camero connection.
    flat = land & (plan == 1)
    west = flat & (e > -935) & (e < -745) & (n > -354) & (n < -216)
    south = flat & (e > -355) & (e < -157) & (n > -482) & (n < -398)
    khaki = (
        (kind == 12) & (plan == 1) & (e > -242) & (e < -168) & (n > -388) & (n < -337)
    )
    # Taper toward the edge of the checked area. Neither the west
    # extension nor the south parcel has a surveyed straight fence.
    margin = np.minimum(e.mean(axis=1) + 935, n.mean(axis=1) + 354)
    border = np.minimum.reduce(
        [
            e.mean(axis=1) + 355,
            -157 - e.mean(axis=1),
            n.mean(axis=1) + 482,
            -398 - n.mean(axis=1),
        ]
    )
    yield "west_grade", west.all(axis=1), [25, 38, 45], 219 * np.clip(margin / 26, 0, 1)
    yield (
        "south_grade",
        south.all(axis=1),
        [26, 32, 28],
        226 * np.clip(border / 15, 0, 1),
    )
    yield "hyatt_edge", khaki.all(axis=1), [-15, -12, -31], 223

    # Inside the OSM parking banks only, never the mapped aisles. The
    # existing 2.78 m worn paint, crossings and parked bodies stay in place.
    # 196508109, 196508110/106, 1421473767 and the two retail lots.
    row = lot[:, 0]
    bank = ((kind == 1) & (lot == row[:, None])).all(axis=1) & (asphalt > 0.47)
    bass = (
        bank
        & (row == 1)
        & (plan == 1).all(axis=1)
        & ((n < -104) & (n > -263)).all(axis=1)
    )
    worn = (
        bank
        & ((row == 2) | (row == 3))
        & (plan == lot).all(axis=1)
        & ((n < -92) & (n > -178)).all(axis=1)
    )
    overflow = (
        bank
        & (row == 4)
        & (plan == 4).all(axis=1)
        & ((n < -55) & (n > -168)).all(axis=1)
    )
    retail = bank & ((row == 5) | (row == 6)) & (plan == 6).all(axis=1)
    wear = np.clip((faded - 0.12) * 1.8, 0, 1)[:, None]
    yield "bass_pro", bass, [-28, -15, -8] + wear * [19, 18, 16], 229
    yield "berkley", worn, [-11, -1, 0] + wear * [33, 32, 34], 234
    yield "overflow", overflow, [-35, -21, -14] + wear * [20, 19, 16], 226
    yield "retail", retail, [-25, -12, -11], 218

    beds = (
        ((e > -658) & (e < -610))
        | ((e > -585) & (e < -508))
        | ((e > -491) & (e < -410))
    )
    gravel_bed = (beds & (n > -212) & (n < -191) & land).all(axis=1)
    yield (
        "gravel",
        gravel_bed & (gravel > 0.31),
        [8, 35, 47],
        np.clip(gravel * 330, 0, 234),
    )
    # The dark fringe along the south lots and the curved drive was
    # present in both surveys. Require existing plants plus NIR and height.
    trees = ((kind == 5) & (n < -88) & (n > -394)).all(axis=1)
    yield (
        "planting",
        trees & (canopy > 0.36),
        [-23, -6, -15],
        np.clip(canopy * 340, 0, 224),
    )

    # West garage 196508107. Pale exposed concrete on the existing deck.
    # Keep the lips and both surveyed ramp cuts at their original palette.
    run = 0.89257 * e + 0.45091 * n + 560.70
    down = 0.45091 * e - 0.89257 * n + 362.47
    ramps = (
        (((run > 13) & (run < 40)) | ((run > 95) & (run < 128)))
        & (down > 14)
        & (down < 40)
    )
    yield "garage", deck & ~ramps.any(axis=1), [10, 17, 27], 212


def _load(path, expected):
    with path.open("rb") as src:
        if hashlib.file_digest(src, "sha256").hexdigest() != expected:
            raise ValueError(
                "Silverton campus window does not match the reviewed edition"
            )
        src.seek(0)
        with np.load(src, allow_pickle=False) as inp:
            return dict(inp)


def _store(layer, survey, data, audit):
    # OSM 196508094. Each row belongs to four visible roof taps in the
    # original district projection east of the lodge. White membrane,
    # sage metal and rooftop equipment. Eight of ten measured groups
    # have eligible taps. Their B22 medians are 11.8 to 13.1 m above
    # grade. Keep the original smaller caps and gable shading.
    prior = data["store"]
    key = prior["key"].astype(int)
    x = (key % 256) + (key // 65536 % 128) * 256 + SHEET_LEFT
    y = ((key >> 8) % 256) + (key // 65536 // 128) * 256 + SHEET_TOP
    taken, matched = _claims(layer, prior, x, y)
    valid = (survey.rise(x, y) == 2) & (survey.faces(x, y) == 2).all(axis=1)
    keep = valid & matched & ~taken
    # Compose into the uniform earlier daylight offset. Same coverage and
    # receiver word, no second pass. Even slightly different equipment
    # tints, roof edges, signs, the canopy and porch are excluded.
    white, metal, plant = data["votes"].astype(float).T
    field = (white[:, None] * [14, 19, 27] + metal[:, None] * [4, 16, 21]) / 4
    hardware = np.minimum(plant[:, None] / 2, 1)
    offset = (1 - hardware) * field + hardware * [-51, -46, -39]
    rgb = paint(color(prior["day"] & 0xFFFFFF) + offset)
    alpha = prior["day"][keep] >> 24
    receiver = prior["night"][keep] >> 24
    count = layer.add(x[keep], y[keep], rgb[keep], 0, alpha, receiver)
    audit["surfaces"]["store"] = count
    audit["painted"] += count
    audit["refined"] += count
    audit["protected"] += int((~keep).sum())


def add(layer, survey, root):
    """Append the campus after silverton.add, sharing its private input root."""
    if root.name == "silvercampus" and not (root / "campus.npz").is_file():
        root = root.with_name("silverton")
    data = _load(root / "campus.npz", WINDOW)
    store = _load(root / "campus-roof.npz", STORE)

    # Reject entire cells with even one protected road, old car, roof
    # projection or previous artist. The exposed garage is the sole exception
    # to the building veto. Its measured roof already projects by four cells.
    blocked = data["road"] | data["brush"] | data["prior"]
    deck = data["deck"].copy()
    deck[:4] = False
    deck[4:] &= ~blocked[:-4]
    v, u = np.nonzero(~blocked & (~data["solid"] | deck))
    y, x = v + TOP, u + LEFT
    j, i = 2 * v[:, None] + [0, 0, 1, 1], 2 * u[:, None] + [0, 1, 0, 1]
    e, n = utm(LEFT + i * 0.5 - 0.25, TOP + j * 0.5 - 0.25)
    e, n = e - 664000, n - 3990000
    kind, height, plan, detail = np.moveaxis(data["plate"][j, i], -1, 0)
    lot = data["lot"][j, i]
    roof = deck[v, u]
    y = y - 4 * roof
    keep = ((e > -945) & (e < -148) & (n > -490) & (n < 145)).all(axis=1)
    keep &= (x < 2664) | (x >= 2762) | (y >= 2307)
    tips = ((n > -191.6) & (n < -187.6)) | ((n > -205.5) & (n < -200.8))
    keep &= ~((e > -316) & (e < -193) & tips).any(axis=1)
    # Preserve the hand-drawn store, lodge, promenade, crossings and water.
    plain = ((height == 0) & (detail != 1) & np.isin(kind, (1, 4, 5, 10, 12))).all(
        axis=1
    )
    open_bit = 1 << ((x + 867) % 2 + 2 * ((y + 1664) % 2))
    index = 33 + 2 * ((y + 1664) // 2 * 2880 + (x + 867) // 2)
    live = survey.rise(x, y)
    faces = survey.faces(x, y)
    ground = (
        plain & (live == 0) & ~faces.any(axis=1) & ((survey.sun[index] & open_bit) != 0)
    )
    # SUN1 and RFS1 recorded the earlier seven-tap receiver. SDT1
    # measures eight here. Neither height nor the lighting is rewritten.
    keep &= ground | (roof & (live == 7) & (faces == 7).all(axis=1))
    x, y, e, n, kind, plan, lot, roof = (
        a[keep] for a in (x, y, e, n, kind, plan, lot, roof)
    )
    taken, earlier = _claims(layer, data["earlier"], x, y)
    audit = {"painted": 0, "refined": 0, "protected": 0, "surfaces": {}}
    for name, mask, delta, coverage in _surfaces(data, e, n, kind, plan, lot, roof):
        alpha = np.broadcast_to(np.rint(coverage).astype(int), x.shape)
        tint = np.broadcast_to(np.rint(delta).astype(int), (len(x), 3))
        wanted = mask & (np.max(abs(tint), axis=1) >= 5) & (alpha >= 32)
        ok = wanted & ~taken
        count = layer.add(
            x[ok], y[ok], paint(128 + tint[ok]), 0, alpha[ok], 128 + 8 * roof[ok]
        )
        audit["surfaces"][name] = count
        audit["painted"] += count
        audit["refined"] += int(np.sum(ok & earlier))
        audit["protected"] += int(np.sum(wanted & taken))
        taken |= ok
    _store(layer, survey, store, audit)
    return audit
