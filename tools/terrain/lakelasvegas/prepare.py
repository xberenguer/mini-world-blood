"""Make the private Lake Las Vegas VPR1 input and lake-only wave spans.

  python -B -m tools.terrain.lakelasvegas.prepare NEVADA_PBF FROZEN OUTPUT [--check]

No network or writes to maps. OUTPUT is a separate review folder. The first
run stores a pinned geometry-only crop there. Delete that crop to regenerate
it from the registered OSM survey. Ground coordinates are native signed
integer cells, never projected roof faces or FOV-specific screen pixels.
"""

import argparse
import json
import os
import resource
import tempfile
from hashlib import sha256
from io import BytesIO
from pathlib import Path

import numpy as np
import shapely as sh

from ..premises.layers import Layer
from ..south_district.grid import utm
from . import geometry, grid, ink, survey
from .survey import require

# Independent visual check sites. No artificial holes are cut at controls.
DRY = (
    (7206, -4034),
    (6995, -3315),
    (7138, -3681),
    (7449, -3822),
    (7147, -3251),
    (7350, -3939),
    (7466, -3798),
)
PONDS = ((7077, -3486), (6897, -3889))
CLEAR = (
    (7171, -3306),
    (7129, -3696),
    (7213, -3337),
    (7207, -3315),
    (7453, -3485),
    (7394, -3754),
    (6987, -3847),
)


def runs(water):
    # Half-open row runs, with both sides padded even for a full row.
    j, i = np.nonzero(np.diff(np.pad(water, ((0, 0), (1, 1))), axis=1))
    require(np.array_equal(j[::2], j[1::2]), "paired shoreline")
    return np.column_stack((j[::2] + grid.Y, i[::2] + grid.X, i[1::2] + grid.X))


def validate(rows, water, spans, layers):
    i, j, d, n, h = rows.T
    key = (j - grid.Y) * grid.W + i - grid.X
    require(
        (
            (i > grid.X)
            & (i < grid.X + grid.W - 1)
            & (j > grid.Y)
            & (j < grid.Y + grid.H - 1)
        ).all(),
        "clipped outline",
    )
    require((np.diff(key) > 0).all() and not h.any(), "order, overlap or rise")
    require(((d > 0) & (d <= 0xFFFFFF) & (n > 0) & (n <= 0xFFFFFF)).all(), "RGB24")
    read = np.zeros_like(water)
    for y, a, b in spans:
        require(grid.X <= a < b <= grid.X + grid.W, "wave extent")
        read[y - grid.Y, a - grid.X : b - grid.X] = True
    require(
        np.array_equal(read, water)
        and np.all(np.isin(np.flatnonzero(read), key, assume_unique=True)),
        "mask round trip",
    )
    # Check every recovered centre in the opposite direction, without
    # rasterization or assuming a uniform metres-per-pixel conversion.
    yy, xx = np.where(read)
    e, north = utm(xx + grid.X, yy + grid.Y)
    outline = layers["lake"][0]
    sh.prepare(outline)
    require(sh.contains_xy(outline, e, north).all(), "wave beyond reservoir")
    for p in (*layers["pond"], *layers["pier"]):
        require(not sh.contains_xy(p, e, north).any(), "wave on pond or pier")
    tests = {}
    for x, y in (*DRY, *PONDS, *CLEAR, (7210, -3677)):
        cell = (y - grid.Y) * grid.W + x - grid.X
        p = np.searchsorted(key, cell)
        present = p < len(rows) and key[p] == cell
        wet = bool(water[y - grid.Y, x - grid.X])
        require(present == ((x, y) not in CLEAR), f"terrain control {x} {y}")
        require(wet == ((x, y) == (7210, -3677)), f"wave control {x} {y}")
        if (x, y) in PONDS:
            require(d[p] == ink.PAINT["pond"][0], "pond identity")
        tests[f"{x} {y}"] = [int(d[p]), int(n[p]), wet] if present else None
    return tests


def encode(rows):
    stream = BytesIO()
    np.savetxt(stream, rows, fmt="%d", delimiter="\t")
    return stream.getvalue()


def publish(path, payload, check):
    require(not path.is_symlink(), "output symlink")
    if check:
        require(path.read_bytes() == payload, f"{path.name} reproduction")
        return
    with tempfile.NamedTemporaryFile(dir=path.parent, delete=False) as tmp:
        tmp.write(payload)
    Path(tmp.name).replace(path)


def read_back(path, rows):
    # Exercise the same registration and day/night packing as the actual
    # VPR1 writer. Do not emit a second binary or touch any existing pack.
    layer = Layer()
    require(layer.read(path, 255) == len(rows), "VPR1 admission")
    city, rim = layer.parts
    require(not city and len(rim) == 1, "rim ownership")
    packed = rim[0]
    key = packed["key"].astype("i8")
    x = grid.LEFT + (key // 65536 % 128) * 256 + key % 256
    y = grid.TOP + (key // 65536 // 128) * 256 + key // 256 % 256
    require(
        np.array_equal(x, rows[:, 0]) and np.array_equal(y, rows[:, 1]),
        "VPR1 signed locations",
    )
    require(
        np.array_equal(packed["day"] & 0xFFFFFF, rows[:, 2])
        and (packed["day"] >> 24 == 255).all()
        and np.array_equal(packed["night"], rows[:, 3]),
        "VPR1 endpoint bytes",
    )


def prepare(pbf, frozen, output, check):
    require(
        not output.resolve().is_relative_to(Path(__file__).resolve().parents[3]),
        "keep survey outside the checkout",
    )
    if not check:
        output.mkdir(mode=0o700, parents=True, exist_ok=True)
    layers, sources = geometry.resolve(*survey.survey(pbf, output, check))
    rows, water, counts = ink.finish(frozen, layers)
    spans = runs(water)
    review = {
        "rows": len(rows),
        "runs": len(spans),
        "features": dict(sources),
        "cells": counts,
        "tests": validate(rows, water, spans, layers),
        "sha256": {},
    }
    for name, values in (("lake.tsv", spans), ("terrain.tsv", rows)):
        encoded = encode(values)
        review["sha256"][name] = sha256(encoded).hexdigest()
        publish(output / name, encoded, check)
    publish(
        output / "review.json",
        (json.dumps(review, sort_keys=True, indent=2) + "\n").encode(),
        check,
    )
    if check:
        read_back(output / "terrain.tsv", rows)
    print(
        review["rows"],
        "terrain cells,",
        counts["wave"],
        "lake cells,",
        len(spans),
        "runs",
    )
    print(
        review["sha256"], "peak KiB", resource.getrusage(resource.RUSAGE_SELF).ru_maxrss
    )


if __name__ == "__main__":
    os.umask(0o077)
    parser = argparse.ArgumentParser(description=__doc__)
    for arg in ("pbf", "frozen", "output"):
        parser.add_argument(arg, type=Path)
    parser.add_argument("--check", action="store_true")
    prepare(**vars(parser.parse_args()))
