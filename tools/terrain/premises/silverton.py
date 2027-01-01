"""Small daylight material changes south of Silverton, in registered VPR1 cells.

The private silver.npz window pairs USDA NAIP 126221 (16 May 2024, 0.6 m)
with USGS B22 ground-relative decimetres, the pinned Nevada ways and the
matching SDT1, CNP1 and VPR1 masks. No imagery goes into the layer.
© OpenStreetMap contributors, ODbL 1.0.
"""

import hashlib
from pathlib import Path

import numpy as np
from scipy import ndimage as nd

from ..south_district.grid import utm
from .layers import Layer, Survey, paint, tile

WINDOW = "c3efd31d162a162f940e46df3444487eae70c4ef3d3092f18c4b95047bdfe043"
LEFT, TOP = 2640, 2240


def _free(layer, survey, x, y):
    # SDT1 also tests the individual SUN1 aperture bit. A clear 2x2 caster
    # alone is insufficient. Reject mixed facade and roof receivers too.
    u, v = x + 867, y + 1664
    aperture = survey.sun[33 + 2 * ((v // 2) * 2880 + u // 2)]
    keep = (aperture & (1 << (u % 2 + 2 * (v % 2)))) != 0
    keep &= (survey.rise(x, y) == 0) & ~survey.faces(x, y).any(axis=1)
    # Also leave any earlier contributor in the current bake in control.
    key = (tile(x, y) << 16) + (y % 256) * 256 + x % 256
    if layer.parts[0]:
        prior = np.concatenate([part["key"] for part in layer.parts[0]])
        local = prior[(prior >= key.min()) & (prior <= key.max())]
        keep &= ~np.isin(key, local)
    return keep


def _materials(data, e, n, kind, plan, detail, lot):
    # Four receiver taps in UTM 11N metres from (664000,3990000). The
    # north-up window starts at column 350, row 1210 of the Silver panel.
    r, g, b = np.moveaxis(data["rgb"].astype("i2"), -1, 0)
    ir, z = data["nir"].astype("i2"), data["z"]
    i = np.floor((e + 754) / 0.6).astype(int)
    j = len(z) - 1 - np.floor((n + 294) / 0.6).astype(int)

    def support(mask, size):
        return nd.uniform_filter(mask.astype("f"), size)[j, i].mean(axis=1)

    # Broad neutral pavement votes only. Exclude paint, deep shade, high
    # returns and missing heights. Never transfer individual parked cars,
    # cracks, a pole shadow or the survey's exposure to the ground.
    asphalt = (
        (abs(z) <= 6)
        & (g >= 85)
        & (g <= 155)
        & (abs(r - g) < 9)
        & (abs(g - b) < 13)
        & (ir < 1.3 * r)
    )
    roadbed = support(asphalt, 19)
    dark = support(asphalt & (g < 112), 19)
    grey = support(asphalt & (g < 119), 19)
    worn = support(asphalt & (g >= 125), 19)
    row = lot[:, 0]
    # SDT1 marks the worn fields with detail 2 and the other banks with
    # detail 0. Detail 1 is reserved for an aisle, including at mixed edges.
    expected = np.where((lot == 2) | (lot == 3), 2, 0)
    bank = (
        (lot == row[:, None]).all(axis=1)
        & ((kind == 1) & (plan == lot) & (detail == expected)).all(axis=1)
        & (roadbed > 0.54)
    )
    # The seven Bass Pro banks in 196508109 flank a cross drive. Exclude
    # the short rotated row, the turn-in and both ends of every aisle.
    bass = bank & (row == 1) & ((n < -104) & (n > -262)).all(axis=1)
    # Faded patches in 196508110/106 below The Berkley stop at the darker
    # west overflow (1421473767). Retain the original worn stripe contrast.
    west = bank & ((row == 2) | (row == 3)) & ((n < -92) & (n > -178)).all(axis=1)
    outer = bank & (row == 4) & ((n < -55) & (n > -168)).all(axis=1)

    # Three pale gravel beds above Shelbourne. B22 also picks out their
    # shallow insets. Use the lighter aggregate, never a baked rim shadow.
    stone = (
        (z >= -19)
        & (z <= 4)
        & (r > 165)
        & (r < 235)
        & (g > 150)
        & (b > 122)
        & (g - b > 9)
        & (g - b <= 30)
        & (r - g >= 5)
        & (r - g < 23)
        & (ir < 1.16 * r)
    )
    beds = (
        ((e > -658) & (e < -610))
        | ((e > -585) & (e < -508))
        | ((e > -491) & (e < -410))
    )
    gravel = (beds & (n > -212) & (n < -191) & (kind == 4)).all(axis=1)

    # Isolated green returns on the curb are unreliable. Require both
    # clustered NIR foliage and height support in the planted margins.
    leaf = (
        (z > 7)
        & (z < 128)
        & (r < 163)
        & (g > 51)
        & (g > b + 5)
        & (g >= r - 14)
        & (ir > 99)
        & (ir > 1.33 * r)
        & (ir > r + 27)
    )
    border = ((e > -587) & (e < -374) & (n > -190) & (n < -179)) | (
        (e > -345)
        & (e < -154)
        & (n > -268)
        & (n < -103)
        & ((e < -318) | (e > -177) | ((n > -208) & (n < -183)))
    )
    # On the approach side only deepen an already complete planted cell.
    # Stay clear of the bridge, its two pools and the short turned stalls.
    front = (kind == 5) & (
        ((e > -177) & (e < -154) & (n > -104) & (n < -49))
        | ((e > -334) & (e < -258) & (n > -102) & (n < -91))
    )
    plants = (border | front).all(axis=1) & (kind == 5).any(axis=1)
    # These are signed material offsets. The original surface, texture,
    # solar response and stall markings remain underneath every sample.
    return (
        ("planting", plants, support(leaf, 5), (-13, 3, -7)),
        ("gravel", gravel, support(stone, 5), (-4, 15, 21)),
        ("berkley", west, worn, (7, 14, 18)),
        ("bass_pro", bass, dark, (-16, -7, -2)),
        ("overflow", outer, grey, (-18, -10, -6)),
    )


def add(layer: Layer, survey: Survey, root: Path) -> dict:
    """Append only exposed, unclaimed ground. Return per-material cell counts."""
    path = root / "silver.npz"
    with path.open("rb") as source:
        if hashlib.file_digest(source, "sha256").hexdigest() != WINDOW:
            raise ValueError(
                "Silverton survey window does not match the reviewed edition"
            )
        source.seek(0)
        with np.load(source, allow_pickle=False) as records:
            data = dict(records)

    # Each veto covers the entire pixel. The private controls union the
    # four buffered OSM road/footway taps, projected SDT1 roof and wall
    # columns, pools, CNP1 brushes and previously registered premises.
    stop = data["road"] | data["solid"] | data["brush"] | data["prior"]
    y, x = np.nonzero(~stop)
    u = 2 * x[:, None] + [0, 1, 0, 1]
    v = 2 * y[:, None] + [0, 0, 1, 1]
    kind, height, plan, detail = np.moveaxis(data["plate"][v, u], -1, 0)
    lot = data["lot"][v, u]
    x, y = x + LEFT, y + TOP
    # Reserve the entire lodge rectangle and projected frontage. No
    # store, walk, crossing, deck, blank quarter or elevated plan tap.
    ground = ((height == 0) & (detail != 1) & np.isin(kind, (1, 4, 5))).all(axis=1)
    ground &= (x < 2664) | (x >= 2762) | (y >= 2307)
    e, n = utm(LEFT + 0.5 * u - 0.25, TOP + 0.5 * v - 0.25)
    e, n = e - 664000, n - 3990000
    ground &= ((e > -745) & (e < -152) & (n > -278) & (n < -48)).all(axis=1)
    # Keep both bands of hand-placed island centres from frontage.silver
    # unchanged, including adjoining quarters of the same receiver.
    tips = ((n > -191.6) & (n < -187.6)) | ((n > -205.5) & (n < -200.8))
    ground &= ~((e > -316) & (e < -193) & tips).any(axis=1)
    x, y, e, n, kind, plan, detail, lot = (
        a[ground] for a in (x, y, e, n, kind, plan, detail, lot)
    )
    keep = _free(layer, survey, x, y)
    audit = {"painted": 0, "protected": 0, "surfaces": {}}
    for name, area, vote, delta in _materials(data, e, n, kind, plan, detail, lot):
        alpha = np.rint(np.clip((vote - 0.16) * 340, 0, 220)).astype(int)
        candidate = area & (alpha >= 52)
        audit["protected"] += int((candidate & ~keep).sum())
        take = keep & candidate
        # VPR1 mode 128 is a zero-rise daylight residual. Night stays
        # byte-identical, with no extra receiver or shadow caster.
        count = layer.add(
            x[take], y[take], paint(128 + np.array(delta)), 0, alpha[take], 128
        )
        audit["surfaces"][name] = count
        audit["painted"] += count
        keep[take] = False
    return audit
