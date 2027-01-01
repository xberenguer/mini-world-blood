"""Build the optional VPS1 pool index from the local surveyed water layers.

Only water-coloured zero-rise taps in the final material plates are eligible.
No geometry, ownership estimate or daytime hue expands at runtime.
"""

import argparse
import struct
from itertools import islice
from pathlib import Path

import google_crc32c
import numpy as np
import shapely as sh

from . import backyards, blocks, layers, mesapools, poolfill
from . import districtsurvey as ds

TAP = np.dtype([("address", "<u2"), ("opacity", "u1"), ("size", "u1"), ("site", "<u4")])


def candidates(root):
    for name, pin in [("catchments", backyards.PIN), ("infill-pools", poolfill.PIN)]:
        for _, _, shape in backyards.validated(ds.read(root, name, pin)):
            yield shape
    yield from (shape for _, _, shape in mesapools.shapes(root)[:-1])


def lookup(parts, x, y):
    keys = (layers.tile(x, y) * 65536 + (y % 256) * 256 + x % 256).astype("u4")
    day = np.zeros(len(keys), "u4")
    flags = np.zeros(len(keys), "u4")
    for (part,) in parts:
        if not len(part):
            continue
        idx = np.minimum(np.searchsorted(part["key"], keys), len(part) - 1)
        matched = part["key"][idx] == keys
        day[matched] = part["day"][idx[matched]]
        flags[matched] = part["night"][idx[matched]] >> 24
    return keys, day, flags


def receivers(shapes, parts):
    # Local projection determinant at the valley. Exclude fountains, spas and
    # large resort / commercial water features from household assumptions.
    area = sh.area(shapes) / 0.1041
    shapes = np.asarray(shapes)[(area >= 8) & (area <= 96)]
    if len(shapes) == 0:
        return None
    size = (sh.area(shapes) / 0.1041).round().astype("u1")
    p = sh.centroid(shapes)
    site = (
        (sh.get_y(p).round() - layers.TOP) * layers.WIDTH
        + sh.get_x(p).round()
        - layers.LEFT
    ).astype("u4")
    points = [mesapools.samples(g) for g in shapes]
    x, y, f = (np.concatenate(z) for z in zip(*points, strict=True))
    ids = np.repeat(np.arange(len(points)), [len(z[0]) for z in points])
    keys, day, flags = lookup(parts, x, y)
    red, green, blue = layers.color(day & 0xFFFFFF).astype("i4").T
    alpha = np.minimum(day >> 24, np.round(np.sqrt(f) * 253)).astype("i4")
    ok = (
        (flags == 0)
        & (alpha > 26)
        & (green - red >= 19)
        & (blue - red >= 24)
        & (blue >= green - 25)
    )
    return keys[ok], alpha[ok], size[ids[ok]], site[ids[ok]]


def encode(rows, city, rim):
    key, weight, size, site = (np.concatenate(x) for x in zip(*rows, strict=True))
    if not len(key):
        raise ValueError("No samples")
    # Adjacent shapes can share one sample, which receives the stronger state.
    order = np.lexsort((site, -weight, key))
    unique = order[np.r_[True, np.diff(key[order]) != 0]]
    tile = key >> 16
    order = unique[np.lexsort((key[unique], site[unique], tile[unique]))]
    table = np.zeros(len(order), TAP)
    table["address"] = key[order] & 65535
    table["opacity"] = weight[order]
    table["size"] = size[order]
    table["site"] = site[order]
    offsets = np.r_[0, np.bincount(tile[order], minlength=layers.NC).cumsum()].astype(
        "<u4"
    )
    if len(offsets) != layers.NC + 1:
        raise ValueError("Bad receiver index")
    buf = bytearray(
        struct.pack(
            "<4s7I", b"VPS1", layers.STAMP, city, rim, layers.NC, len(table), 8, 0
        )
    )
    buf += offsets.tobytes() + table.tobytes()
    buf += struct.pack("<I", google_crc32c.value(bytes(buf)))
    return buf, table


def signature(source, plate):
    with (source / f"premises-{plate}.bin").open("rb") as f:
        f.seek(-4, 2)
        return struct.unpack("<I", f.read())[0]


def bake(root, source, out):
    parts = blocks.prior(source).parts
    rows = []
    plans = iter(candidates(root))
    while batch := list(islice(plans, 4096)):
        row = receivers(batch, parts)
        if row is not None:
            rows.append(row)
    data, taps = encode(rows, signature(source, "city"), signature(source, "rim"))
    if len(data) > 12 * 1024 * 1024:
        raise ValueError("VPS1 size limit")
    tmp = out.with_suffix(".pending")
    tmp.write_bytes(data)
    tmp.replace(out)
    print(
        "registered pools",
        len(np.unique(taps["site"])),
        "receivers",
        len(taps),
        "bytes",
        len(data),
    )


if __name__ == "__main__":
    p = argparse.ArgumentParser(description=__doc__)
    for field in ("root", "source", "out"):
        p.add_argument(field, type=Path)
    args = p.parse_args()
    bake(args.root, args.source, args.out)
