"""Daylight material accents for three surveyed freight courts at Craig and Losee.

The private trace holds UTM 11N outlines, compact two-band roof measurements,
apron boundaries and exclusions. © OpenStreetMap contributors, ODbL 1.0.
"""

import hashlib
import json

import numpy as np
import shapely as sh
from scipy.spatial import cKDTree
from shapely.affinity import translate

from ..south_district.grid import utm
from .layers import NC, cells, color, paint, project, tile

TRACE = "18715e9c97a112543628ded1cd256df159e46279f61f97d0953ecd32a1ca692b"

# Signed VPR1 deltas leave the actual texture, exposure and lighting in place.
PAVING = {
    "asphalt": (-20, -12, -8),
    "worn": (-6, 5, 11),
    "pale": (2, 12, 18),
    "pad": (8, 16, 20),
}


def _finish(survey, x, y):
    """Read both BSN1 class and day palette, including a signed missing class."""
    raw = survey.rim
    off = raw[8256 : 8256 + 4 * NC].view("<u4")[tile(x, y)].astype("i8")
    pos = off + 8 + 2 * (32 * (y % 256 // 8) + x % 256 // 8)
    packet = raw[pos].astype("i8") + 256 * raw[pos + 1].astype("i8")
    valid = (off > 0) & (packet > 0)
    block = off + 3152 + np.where(raw[off] > 0, 16384, 0) + 192 * (packet - 1)
    at = np.where(valid, block + 3 * (8 * (y % 8) + x % 8), 0)
    kind = np.where(valid, raw[at + 2].astype("i4") >> 4, -1)
    idx = raw[at].astype("i4") + 256 * (raw[at + 1].astype("i4") & 3)
    return kind, color(raw[64:4160].view("<u4")[idx]).astype(float)


def _roof(survey, part, x, y, taps):
    # Project the measured outline at its half-cell lift. Check the footprint
    # at ground level and the actual destination independently on odd rises.
    h = part["rise"]
    base = y + h // 2
    same = survey.rise(x, base) == h
    if h % 2:
        same |= survey.rise(x, base + 1) == h
    kind, rgb = _finish(survey, x, y)
    keep = same & (kind == 3) & (taps >= 2)
    if np.count_nonzero(keep) < len(x) * 0.85:
        raise ValueError(f"Craig roof registration changed at way {part['way']}")

    # These six membranes are near neutral in the survey. Correct only a
    # fraction of the stock palette bias. Keep dark facade returns untouched.
    stock = np.median(rgb[keep], axis=0)
    keep &= rgb.mean(axis=1) >= 0.84 * stock.mean()
    tone = np.clip(0.47 * (200 - stock.mean()), -4, 9)
    # Neutralise excess colour only where present. A tan roof can already
    # have grey trim that would turn blue under a single site-wide tint.
    cast = rgb - rgb.mean(axis=1, keepdims=True)
    excess = np.maximum(0, 1 - 18 / np.maximum(1, np.ptp(rgb, axis=1)))
    bias = np.clip(tone - 0.76 * cast * excess[:, None], -14, [14, 14, 22])

    # A spot is a measured contrast centre, never a repeated equipment grid.
    # Compress its strength and use an isotropic falloff with no cast shadow.
    points = np.asarray(part["marks"])
    receivers = np.column_stack(utm(x, y + h / 2))
    distance, near = cKDTree(points[:, :2]).query(receivers)
    strength = np.clip(10 + 0.28 * points[near, 2], 0, 21)
    weight = np.maximum(0, 1 - (distance / 3.5) ** 2) ** 2
    return bias - (strength * weight)[:, None], keep


def _apron(survey, part, polygon, x, y, taps):
    kind, rgb = _finish(survey, x, y)
    keep = (kind == 0) & (survey.rise(x, y) == 0) & (taps >= 2)
    keep &= (rgb.min(axis=1) >= 78) & (rgb[:, 0] >= rgb[:, 1])
    delta = np.array(PAVING[part["ground"]], dtype=float)
    if not part["pads"]:
        return np.broadcast_to(delta, rgb.shape), keep

    # Resolve individual slab ends against the asphalt at the same four
    # quarter taps as layers.cells, never filling a gap with a guessed bay.
    pads = sh.union_all([project(sh.Polygon(p)) for p in part["pads"]])
    pads = pads.intersection(polygon)
    sh.prepare(pads)
    count = np.zeros_like(taps)
    for i in (-0.25, 0.25):
        for j in (-0.25, 0.25):
            count += sh.contains_xy(pads, x + i, y + j)
    return delta + (PAVING["pad"] - delta) * (count / taps)[:, None], keep


def _samples(survey, part):
    h = part.get("rise", 0)
    polygon = translate(project(sh.Polygon(part["edge"])), yoff=-h / 2)
    x, y, taps = cells(polygon)
    if h:
        delta, keep = _roof(survey, part, x, y, taps)
    else:
        delta, keep = _apron(survey, part, polygon, x, y, taps)
    day = paint(128 + delta)
    keep &= day != 0x808080
    x, y = x[keep], y[keep]
    key = tile(x, y) * 65536 + (y % 256) * 256 + x % 256
    return key, x, y, day[keep], taps[keep] * (46 if h else 44)


def add(layer, survey, root):
    """Append only unclaimed rim receivers. Return per-court and per-way counts."""
    raw = (root / "courts.json").read_bytes()
    if hashlib.sha256(raw).hexdigest() != TRACE:
        raise ValueError("Unregistered Craig freight trace")
    data = json.loads(raw)
    # Validate all six roofs before modifying the shared layer.
    pending = [
        (court["name"], part, _samples(survey, part))
        for court in data["courts"]
        for part in court["roofs"] + court["aprons"]
    ]
    # The ordinary VPR1 merge gives precedence to the last writer. Respect
    # the private road guards and any earlier artist on the same receiver.
    keys = np.concatenate([samples[0] for _, _, samples in pending])
    low, high = keys.min(), keys.max()
    occupied = set(data["guard"])
    for records in layer.parts[1]:
        k = records["key"]
        occupied.update(k[(k >= low) & (k <= high)].tolist())

    result = {"painted": 0, "protected": 0, "courts": {}}
    for name, part, (key, x, y, day, alpha) in pending:
        stats = result["courts"].setdefault(name, {"roofs": {}, "paving": 0})
        take = np.fromiter((k not in occupied for k in key), bool, count=len(key))
        occupied.update(key[take].tolist())
        h = part.get("rise", 0)
        count = layer.add(x[take], y[take], day[take], 0, alpha[take], 128 + h)
        if h:
            stats["roofs"][str(part["way"])] = count
        else:
            stats["paving"] += count
        result["painted"] += count
        result["protected"] += len(key) - count
    return result
