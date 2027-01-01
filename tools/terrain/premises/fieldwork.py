"""Static daylight materials at Henderson Executive and the LSV airfield.

© OpenStreetMap contributors, ODbL. The digest is over the uncompressed
airways.jsonl stream from the 26 Dec 2026 Nevada survey (south_district.grid.PBF).
Select ways with all nodes located, first vertex inside the open rectangle
(-115.65,35.73,-114.78,36.54) and aeroway in runway, taxiway, apron,
parking_position, hangar, aerodrome, holding_position or helipad. Omit
swimming pools. Write compact ASCII JSON with LF per way, in PBF order:
[id,version,tags,[[lon,lat],...]]. Retain tags in source order from aeroway,
leisure, layer, location, indoor, building, covered, disused, seasonal,
sport, abandoned, surface, length, width and ref.

No height or traffic changes. Contains modified
Copernicus Sentinel-2 measurements from July and August 2024 via ridge.bin
(see docs/TERRAIN-BUILD.md). Only broad material ranks survive filtering.

HND dimensions and marking class: FAA Southwest Chart Supplement, 24 Dec
2026 p.402, diagram 06514AD. Taxi widths: HND Master Plan 2022 table 1.6.
White paint is a ground-scale interpretation of FAA AC 150/5340-1M and AIM
2-3, following the existing VGT nonprecision drawing. LSV is limited to
static materials on existing public map geometry. No simulated lighting.
"""

import gzip
import hashlib
import json
from pathlib import Path

import numpy as np
import shapely as sh
from rasterio.features import rasterize
from rasterio.transform import Affine
from scipy import ndimage as nd
from shapely.affinity import translate

from tools.terrain.premises.freight import _finish
from tools.terrain.premises.layers import (
    LEFT,
    STAMP,
    TOP,
    cells,
    city,
    paint,
    project,
    tile,
)
from tools.terrain.premises.losee import _structures
from tools.terrain.south_district.grid import XY, utm

AIRWAYS = "eca89a25e0ae3f05c4a8de411a5f0e1873f558c51fd438f27179217862394613"
# Boundary, world window with a filter margin, SHA-256 of just its
# little-endian ridge knots. No scan of the rest of the valley.
FIELDS = {
    "HND": (
        165632150,
        (5456, 2496, 928, 800),
        "9b1bd30655fb28d415a173a609fd1a77067b5060c9c9facbfeb7d59d1df85846",
    ),
    "LSV": (
        162570573,
        (144, -5072, 1168, 1312),
        "1846704aedf951eb4126b725f5f8150403d907e3d9d69a9d9760756165b348a5",
    ),
}
FT = 0.3048
WEST, EAST = 147508696, 147508697
CIVIL = {WEST: (6501, 100), EAST: (5001, 75)}
# Physical pavement ends (FAA records effective 24 Dec 2026, via AirNav
# HND and LSV). Use the same registration as the independent light layer.
ENDPOINTS = {
    147508696: ((-115.1355332167, 35.96304145), (-115.1353144167, 35.9808938)),
    147508697: ((-115.133119, 35.9671418667), (-115.13294825, 35.9808748667)),
    27545154: ((-115.0468027833, 36.22669445), (-115.0241666667, 36.24758055)),
    27545141: ((-115.04425555, 36.2248833333), (-115.0217722167, 36.2456277833)),
}
WIDTH = {WEST: 100, EAST: 75, 27545141: 150, 27545154: 200}
ASPHALT, PAD, APRON, TRACE, TAXI, CAP, CONCRETE, LONG, SHORT, ROOF, RESERVED = range(
    1, 12
)
LABELS = (
    "",
    "asphalt_apron",
    "concrete_pad",
    "apron",
    "existing_taxi",
    "measured_taxi",
    "old_cap",
    "concrete_runway",
    "west_runway",
    "east_runway",
    "roof",
)
# Literal BSN1 day words. The outer brush also encodes roads, guide paint,
# service lanes and parked detail in class 1. Preserve unrelated finishes.
RAMP_INK = (
    0xA3908A,
    0x9C8D86,
    0xA1948D,
    0xAA978F,
    0xA6958B,
    0xA59693,
    0xAD9E99,
    0xB29D90,
    0xB19E9A,
    0xB8AA9E,
    0xB9A597,
    0x9C8A83,
    0xB6A194,
    0xAB9A95,
    0xC1ACA0,
    0xB6A098,
)
TAXI_INK = (0x877B7D, 0x8D7D7B, 0x84787C, 0x887876, 0x857572, 0x8D8182)
STRIP_INK = (0x483C3D, 0x4F4142, 0x41383E, 0x4C434A, 0x4F4445)
FADED_INK = (
    0x6E6567,
    0x74656A,
    0x756D6E,
    0x958D90,
    0x989396,
    0x9D8E8E,
    0x95898A,
    0xC0B0A9,
    0x989688,
)
EDGE_INK = (0x6E5E5D, 0x6F6060, 0x574D50, 0x5D4F52, 0x746764, 0x7E756E, 0x826F68)
# Generic BSN1 light markings replaced only on the civil pavement.
CIVIL_INK = (
    0xA4A590,
    0x928278,
    0xC1B5B5,
    0xAAA3A2,
    0xAD9E99,
    0xC4BDBA,
    0xAB9F9F,
    0xD3CCC5,
    0xECE2D9,
    0xC9BEB6,
    0xA1948D,
    0xF3E8D9,
    0xA09596,
    0xCAB9B2,
    0x958584,
)


def _ways(root):
    with gzip.open(root / "airways.jsonl.gz", "rb") as f:
        raw = f.read(404411)
    if hashlib.sha256(raw).hexdigest() != AIRWAYS:
        raise ValueError("Changed Nevada airfield geometry")
    rows = {}
    for line in raw.splitlines():
        uid, _, tags, points = json.loads(line)
        if len(points) < 2:
            continue
        g = sh.transform(sh.LineString(points), XY, interleaved=False)
        if g.is_closed and len(points) >= 4:
            g = sh.Polygon(g)
        rows[uid] = tags, g
    return rows


def _field(rows, name):
    boundary, window, _ = FIELDS[name]
    area = rows[boundary][1]
    left, top, width, height = window
    if not sh.box(left, top, left + width, top + height).contains(project(area)):
        raise ValueError("Airfield moved outside survey")
    keep = {"taxiway", "apron", "runway", "hangar", "helipad"}
    selected = {
        uid: (t, g)
        for uid, (t, g) in rows.items()
        if t.get("aeroway") in keep and area.covers(g)
    }
    if len(selected) != (46 if name == "HND" else 110):
        raise ValueError("Incomplete airfield survey")
    return selected


def _light(survey, name):
    _, (left, top, width, height), pin = FIELDS[name]
    path = Path(survey.rim.filename).with_name("ridge.bin")
    if path.stat().st_size != 352548900:
        raise ValueError("Wrong regional terrain edition")
    knots = np.memmap(path, "<u4", "r", shape=(10755, 8195))
    i, j = 1 + (left - LEFT) // 4, 1 + (top - TOP) // 2
    raw = knots[j : j + height // 2, i : i + width // 4].copy()
    if hashlib.sha256(raw).hexdigest() != pin:
        raise ValueError("Wrong airfield reflectance window")
    # Require a spectral red/green sample (bits 20..24). Exclude
    # vegetation even inside broad apron outlines.
    valid = (((raw >> 20) & 31) > 0) & (((raw >> 25) & 15) <= 4)
    return np.where(valid, raw >> 29, np.nan).astype("f4")


def _taxi(uid, tags, line, west):
    """Group only the measured parts. The search tube on other lines
    selects the existing BSN1 taxi ink without changing its extent."""
    ref = tags.get("ref", "")
    if west is not None:
        if ref in ("C", "D", "E", "F", "H"):
            # Exact common OSM vertex. Some ways were digitised east to west.
            shared = set(line.coords).intersection(west.coords)
            if len(shared) != 1:
                raise ValueError("Taxiway split is no longer registered")
            coords = list(line.coords)
            if coords[0][0] > coords[-1][0]:
                coords.reverse()
            i = coords.index(shared.pop())
            yield sh.LineString(coords[: i + 1]), (62.5 if ref == "H" else 75) * FT
            yield sh.LineString(coords[i:]), 35 * FT
            return
        if ref == "A" and uid != 501870573:
            yield line, 50 * FT
            return
        if ref in ("A", "B", "G"):
            yield line, 62.5 * FT
            return
    yield line, None


def _axis(uid, line):
    axis = sh.transform(sh.LineString(ENDPOINTS[uid]), XY, interleaved=False)
    # One mapped line extends almost 20 m beyond the published end.
    if axis.hausdorff_distance(line) > (2 if uid in CIVIL else 21):
        raise ValueError("Unmatched pavement axis")
    return axis


def _plan(field, survey, window):
    west = field[WEST][1] if WEST in field else None
    layers = []
    heights = {}
    for uid, (tags, g) in field.items():
        kind = tags["aeroway"]
        if not g.is_valid or tags.get("disused") or tags.get("abandoned"):
            raise ValueError("Unexpected field geometry")
        if kind == "runway":
            code = {WEST: LONG, EAST: SHORT}.get(uid, CONCRETE)
            axis = _axis(uid, g)
            half = WIDTH[uid] * FT / 2
            # The old line brush leaves semicircles past the square ends.
            # Return the old ink to the existing shoulder tone.
            # Include the antialias fringe, bounded by planes perpendicular
            # to the axis. Exclude even the offset sides of the old brush.
            ends = g.buffer(half + 7).difference(
                axis.buffer(half + 32, cap_style="flat")
            )
            layers.append((project(ends), CAP))
            g = axis.buffer(half, cap_style="flat")
        elif kind == "taxiway":
            for axis, width in _taxi(uid, tags, g, west):
                tube = axis.buffer(width / 2 if width else 12.5)
                layers.append((project(tube), TAXI if width else TRACE))
            continue
        elif kind == "apron":
            code = {"asphalt": ASPHALT, "concrete": PAD}.get(tags.get("surface"), APRON)
        elif kind == "hangar":
            # Use only a strongly supported existing height. Lift a mask
            # onto the visible face, never create a roof or a caster.
            footprint = project(g)
            x, y, taps = cells(footprint)
            h = survey.rise(x[taps >= 2], y[taps >= 2])
            if not len(h):
                continue
            high = int(np.bincount(h).argmax())
            if not 1 <= high <= 19 or (h == high).mean() < 0.75:
                continue
            code = RESERVED + high
            heights[code] = high
            layers.append((translate(footprint, yoff=-high / 2), code))
            continue
        else:
            # HND's asphalt pads are embedded in the asphalt apron. Allow
            # just the same background finish. Leave unknown pads alone.
            if tags.get("surface") == "asphalt":
                continue
            code = RESERVED
        layers.append((project(g), code))

    left, top, width, height = window
    # Four quarter taps, one writer per native sample. Unrelated aircraft
    # and later motion never become part of the material record.
    taps = rasterize(
        sorted(layers, key=lambda pair: pair[1]),
        (height * 2, width * 2),
        dtype="uint8",
        transform=Affine(0.5, 0, left - 0.5, 0, 0.5, top - 0.5),
    )
    taps = taps.reshape(height, 2, width, 2)
    owner = taps.max(axis=(1, 3))
    j, i = np.nonzero((owner != 0) & (owner != RESERVED))
    group = owner[j, i]
    cover = np.count_nonzero(taps[j, :, i, :] == group[:, None, None], axis=(1, 2))
    high = np.zeros_like(i)
    for code, h in heights.items():
        high[group == code] = h
    group[high > 0] = ROOF
    return left + i, top + j, group, cover, high


# Three by five masks, top row first. As in vgtfield.blood the numbers
# and the side letter occupy separate stretches of the approach.
GLYPHS = {
    "1": (2, 6, 2, 2, 7),
    "7": (7, 1, 1, 2, 2),
    "3": (7, 1, 7, 1, 7),
    "5": (7, 4, 7, 1, 7),
    "R": (6, 5, 6, 5, 5),
    "L": (4, 4, 4, 4, 7),
}


def _glyph(char, d, lateral):
    col = np.floor((lateral + 12) / 8).astype(int)
    row = 4 - np.floor(d / 14).astype(int)
    ink = np.array(GLYPHS[char])[row.clip(0, 4)]
    return (
        (col >= 0)
        & (col < 3)
        & (row >= 0)
        & (row < 5)
        & ((ink >> (2 - col.clip(0, 2))) & 1 != 0)
    )


def _marks(uid, s, cross):
    """Civil runway stationing in feet from the north, positive to pilot right."""
    length, width = CIVIL[uid]
    far = s > length / 2
    d = np.minimum(s, length - s)
    u = np.where(far, -cross, cross)
    side = abs(u)
    inside = (d >= 0) & (side <= width / 2)
    use = inside & (side >= width / 2 - 2.5)
    # Eight/six threshold stripes, the centre gap twice a stripe.
    use |= (
        (d >= 20) & (d < 170) & (side < (40 if uid == WEST else 30)) & (side % 10 >= 5)
    )
    for end, digits, letter in (
        (False, "17", "R" if uid == WEST else "L"),
        (True, "35", "L" if uid == WEST else "R"),
    ):
        pick = (far == end) & (d >= 205) & (d < 376) & inside
        along, right = d[pick], u[pick]
        use[pick] |= (
            _glyph(digits[0], along - 205, right + 15)
            | _glyph(digits[1], along - 205, right - 15)
            | _glyph(letter, along - 306, right)
        )
    use |= (d >= 420) & (side < 2.4) & ((d - 420) % 200 < 120)
    # One pair per end, no precision touchdown groups.
    use |= (
        (d >= 1000) & (d < 1150) & (side >= width * 16 / 75) & (side < width * 30 / 75)
    )
    return inside, use & inside


def _white(uid, line, x, y):
    # A way can be digitised from either end. Keep both surveyed endpoints
    # and distribute the sub-3 m chart/line discrepancy along the whole axis.
    a, b = sorted((line.coords[0], line.coords[-1]), key=lambda p: -p[1])
    v = np.subtract(b, a)
    length = np.linalg.norm(v)
    if abs(length - CIVIL[uid][0] * FT) > 3:
        raise ValueError("Unregistered Henderson runway")
    de, dn = v / length
    e, n = utm(x, y)
    along = ((e - a[0]) * de + (n - a[1]) * dn) * (CIVIL[uid][0] / length)
    across = ((e - a[0]) * dn - (n - a[1]) * de) / FT
    # Eight by eight only on these two strips. Use a local affine basis for
    # the subcell offsets to keep the stroke continuous over tile boundaries.
    u, j = np.mean(x), np.mean(y)
    east, north = utm(np.array([u, u + 1, u]), np.array([j, j, j + 1]))
    ex, ey = np.subtract(east[1:], east[0])
    nx, ny = np.subtract(north[1:], north[0])
    total = np.zeros(len(x), "i2")
    marked = total.copy()
    for i in (np.arange(8) - 3.5) / 8:
        for k in (np.arange(8) - 3.5) / 8:
            dx, dy = ex * i + ey * k, nx * i + ny * k
            inside, ink = _marks(
                uid,
                along + (dx * de + dy * dn) * CIVIL[uid][0] / length,
                across + (dx * dn - dy * de) / FT,
            )
            total += inside
            marked += ink
    return marked / np.maximum(total, 1)


def _claimed(layer, x, y):
    """Never supersede a pre-existing receiver, even a daylight-only one."""
    keys = (tile(x, y) * 65536 + (y % 256) * 256 + x % 256).astype("u4")
    order = keys.argsort()
    ordered = keys[order]
    held = np.zeros(len(x), bool)
    for part in layer.parts[1]:
        k = part["key"]
        keys_here = k[(k >= ordered[0]) & (k <= ordered[-1])]
        where = ordered.searchsorted(keys_here)
        held[order[where[ordered[where] == keys_here]]] = True
    return held


def _visible(survey, x, y, group, cover, high):
    kind, rgb = _finish(survey, x, y)
    day = paint(rgb)
    # Only old runway, taxiway and apron pixels. The measured width is a
    # limit, never a reason to spill onto surrounding soil or road.
    paving = (group <= APRON) & np.isin(day, RAMP_INK)
    paving |= np.isin(group, (TRACE, TAXI)) & np.isin(day, TAXI_INK)
    strip = STRIP_INK + FADED_INK
    paving |= (group == CONCRETE) & np.isin(day, strip)
    # Maproads.stripe extends the centre dash past the square end too.
    old_dash = (0xECE2D9, 0xC1B5B5, 0xC4BDBA, 0xD3CCC5)
    paving |= (group == CAP) & np.isin(day, strip + EDGE_INK + old_dash)
    paving |= np.isin(group, (LONG, SHORT)) & np.isin(day, strip + EDGE_INK + CIVIL_INK)
    paving &= (kind == 1) & (survey.rise(x, y) == 0)
    # Do not extend the footprint onto a wall or artificially raise a roof.
    roof = (kind == 3) & (group == ROOF) & (cover >= 3) & (rgb.min(axis=1) >= 140)
    u, v = x[roof], y[roof] + high[roof] // 2
    roof[roof] = (survey.rise(u, v) == high[roof]) | (
        survey.rise(u, v + high[roof] % 2) == high[roof]
    )
    return paving | roof, rgb


def _ranks(light, x, y, group):
    """Normalized broad tone on the native 4 by 2 survey knots.

    Estimate separately on each surface, dropping roofs and mixed vegetation.
    Limit dark/bright extremes before spatial averaging. This is deliberately
    too coarse to copy an aircraft, individual parking stripe or shadow.
    """
    classes = np.where(group == TRACE, TAXI, group)
    knots = ((x % 4) == 0) & ((y % 2) == 0)
    tone = np.zeros(len(x), "f4")
    for code in np.unique(classes):
        take = classes == code
        if code in (ROOF, CAP):
            continue
        m = take & knots
        keep = np.zeros(light.shape, bool)
        keep[y[m] // 2, x[m] // 4] = True
        keep &= np.isfinite(light)
        if not np.any(keep):
            raise ValueError("No registered pavement measurements")
        value = np.clip(light[keep], 1.5, 6.25)
        samples = np.zeros(light.shape, "f4")
        samples[keep] = value
        # About 16 m sigma, independent of display pixel aspect ratio.
        pos = np.stack((y[take] / 2, x[take] / 4))

        def smooth(data, pos=pos):
            field = nd.gaussian_filter(data.astype("f4"), (2.2, 1.55))
            return nd.map_coordinates(field, pos, order=1, prefilter=False)

        weight = smooth(keep)
        tone[take] = np.where(
            weight >= 0.035,
            smooth(samples) / np.maximum(weight, 0.001),
            np.median(value),
        )
    return tone


def _coats(name, field, x, y, group, rgb, tone):
    # Tone ranks control broad, relative reflectance. The ink is a restrained
    # local palette, not RGB sampled from a photograph. Damp the old repeated
    # apron's diagonal hatch while keeping a little of the registered grain.
    target = rgb.copy()
    for code, base, scale, balance in (
        (ASPHALT, 82, 12, (4, 2, 0)),
        (PAD, 125, 8, (6, 4, -2)),
        (APRON, 98, 12, (5, 3, -2)),
        (TAXI, 79, 8, (3, 2, 0)),
        (TRACE, 79 if name == "HND" else 97, 9, (3, 2, 0)),
        (LONG, 66, 5, (2, 1, 0)),
        (SHORT, 66, 5, (2, 1, 0)),
        (CONCRETE, 104, 9, (5, 3, -1)),
    ):
        m = group == code
        if not m.any():
            continue
        value = base + tone[m] * scale
        if code in (LONG, SHORT):
            uid = WEST if code == LONG else EAST
            amount = _white(uid, _axis(uid, field[uid][1]), x[m], y[m])
            value += (225 - value) * amount
        elif code == CONCRETE:
            # Preserve the partial coverage of existing light paint over
            # the old black base. Fully bright paint is already protected.
            amount = np.clip((rgb[m].mean(axis=1) - 73) / 154, 0, 1)
            value += (225 - value) * amount
        else:
            sample = rgb[m].mean(axis=1)
            value += np.clip(sample - np.median(sample), -12, 12) * 0.32
        target[m] = value[:, None] + balance
    target[group == CAP] = (146, 130, 120)
    # The existing high roofs have a strong orange bias even in the high
    # return class. Reduce only this cast, keeping their original contrasts.
    roof = group == ROOF
    target[roof] += 0.64 * (rgb[roof].mean(axis=1, keepdims=True) - rgb[roof])
    # VPR1 high bit selects a signed daylight tint. Underlying live exposure
    # remains visible and at night the renderer skips the record entirely.
    return paint(128 + np.clip(target - rgb, -120, 120))


def _draw(layer, survey, rows, name):
    field = _field(rows, name)
    window = FIELDS[name][1]
    light = _light(survey, name)
    x, y, group, cover, high = _plan(field, survey, window)
    if city(x, y).any():
        raise ValueError("Regional field overlaps the central terrain")
    visible, rgb = _visible(survey, x, y, group, cover, high)
    # A brush or a quarter tap can extend beyond the mapped site even
    # when its parent geometry is wholly contained. Check the centre too.
    boundary = project(rows[FIELDS[name][0]][1])
    sh.prepare(boundary)
    visible &= sh.contains_xy(boundary, x, y + high / 2)
    prior = _claimed(layer, x, y)
    foreground = _structures(survey, x, y)
    # Class medians are independent of the artwork loaded into the layer.
    x, y, group, cover, high, rgb = (
        a[visible] for a in (x, y, group, cover, high, rgb)
    )
    tone = _ranks(light, x - window[0], y - window[1], group)
    day = _coats(name, field, x, y, group, rgb, tone)
    selected = ~(prior | foreground)[visible] & (day != 0x808080)
    strength = np.where(np.isin(group, (LONG, SHORT, CAP)), 249, 220)
    alpha = (strength * cover + 2) // 4
    count = layer.add(
        x[selected],
        y[selected],
        day[selected],
        0,
        alpha[selected],
        128 + high[selected],
    )
    hits = np.bincount(group[selected], minlength=len(LABELS))
    return {
        "total": count,
        "prior": int(prior[visible].sum()),
        "foreground": int(foreground[visible].sum()),
        "materials": {name: int(n) for name, n in zip(LABELS, hits, strict=True) if n},
    }


def add(layer, survey, root):
    """Bake after existing art. Stage both windows before changing the layer."""
    from tools.terrain.premises.layers import Layer

    if (
        len(survey.rim) != 401313492
        or bytes(survey.rim[:4]) != b"BSN1"
        or int(survey.rim[4:8].view("<u4")[0]) != STAMP
    ):
        raise ValueError("Wrong regional surface edition")
    rows = _ways(root)
    pending = Layer()
    pending.parts[1] = layer.parts[1].copy()
    start = len(pending.parts[1])
    audit = {name: _draw(pending, survey, rows, name) for name in FIELDS}
    layer.parts[1].extend(pending.parts[1][start:])
    audit["total"] = sum(audit[name]["total"] for name in FIELDS)
    return audit
