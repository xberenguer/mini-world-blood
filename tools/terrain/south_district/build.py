"""Produce a checked, local-only numerical asset. See SOUTH-DISTRICT.md."""

import argparse
import hashlib
import json
import struct
from pathlib import Path

import google_crc32c
import numpy as np
from PIL import Image
from scipy import ndimage as nd

from . import (
    airfield,
    approach,
    dewey,
    grounds,
    paradise,
    podium,
    recent,
    reno,
    roofs,
    rvpark,
    storefront,
)
from .grid import AIRFIELD, BAY, SILVER, STAMP, Grid, read_ways, verified


def observations(root, grid):
    name = grid.name
    height = np.load(verified(root / f"{name}-z.npy"), allow_pickle=False)
    height = roofs.fill(height, height > -100)
    # 1.8 m median. Heights are decimetres above a local ground fit.
    h = nd.median_filter(height, 3)[grid.j, grid.i].astype("f") * 0.1
    channels = []
    for band in ("rgb", "nir"):
        with Image.open(verified(root / f"{name}-{band}.png")) as image:
            a = np.asarray(image)[::-1]
            if a.ndim == 2:
                a = a[..., None]
            for c in np.moveaxis(a, -1, 0):
                channels.append(nd.uniform_filter(c.astype("f"), 3)[grid.j, grid.i])
    return roofs.Surface(h, *channels)


def panel(root, block, names, ways, stats):
    data = np.zeros((2 * block[3], 2 * block[2], 4), dtype="u1")
    campus = airfield.Campus(ways) if block == BAY else None
    for name in names:
        grid = Grid(name, block, data, ways)
        field = observations(root, grid)
        if campus is not None:
            campus.take(grid, field)
        if name in AIRFIELD:
            footprints = grid.mask(
                p.buffer(1.3)
                for key, (t, p) in grid.ways.items()
                if "building" in t or key in roofs.FAMILY
            )
            raised = np.zeros((*grid.shape, 4), "u1")
        else:
            raised, footprints = roofs.buildings(
                grid, field, stats, campus.ways if campus else {}
            )
        base = grounds.classify(grid, field, footprints)
        take = raised[..., 0] != 0
        base[take] = raised[take]
        if name == "bay":
            podium.courtyard(grid, base, field)
        if name == "forecourt":
            paradise.extend(grid, base, field, grounds.controls(grid)[0])
        dewey.campus(grid, base)
        if name == "delta":
            approach.clear(grid, base, grounds.controls(grid)[0])
        if name == "silver":
            recent.veil(grid, base, field)
            rvpark.apply(grid, base, field)
            storefront.finish(grid, base, field, grounds.controls(grid)[0])
        if name in ("hangar", "corridor"):
            reno.extend(grid, base, field, grounds.controls(grid)[0])
        grid.data[grid.inside] = base[grid.inside]
        print(
            name,
            np.count_nonzero(grid.inside & (base[..., 0] > 0)),
            "samples",
            flush=True,
        )
        del grid, field, raised, footprints, base, take
    if campus is not None:
        campus.finish(data, stats)
    return data


def encode(blocks):
    data = b"".join(block.tobytes() for block in blocks)
    header = struct.pack(
        "<16I",
        0x31544453,
        STAMP,
        0xA3A10EA4,
        google_crc32c.value(data),
        *BAY,
        *SILVER,
        len(data),
        0x2135795E,
        0xD8AB8858,
        0x74A4F5FB,
    )
    return header + data


def survey(root, destination):
    project = Path(__file__).resolve().parents[3]
    if any(
        p.is_symlink() or p.resolve().is_relative_to(project)
        for p in (root, destination)
    ):
        raise ValueError(
            "Keep local materials and measured geometry outside the checkout"
        )
    ways = read_ways(root)
    stats = []
    bay = panel(
        root, BAY, ("bay", "corridor", "north", "hangar", *AIRFIELD), ways, stats
    )
    silver = panel(root, SILVER, ("silver",), ways, stats)
    approach.extend(root, ways, bay, silver, stats, observations)
    data = encode([bay, silver])
    counts = np.bincount(bay[..., 0].ravel(), minlength=256) + np.bincount(
        silver[..., 0].ravel(), minlength=256
    )
    distinct = len({v["key"] for v in stats})
    print("buildings", distinct, "kinds", counts[:72])
    if distinct < 2000 or sum(v["sheet"] == "las" for v in stats) < 680:
        raise ValueError("Incomplete building fit")
    for c, m in [
        (roofs.STORE, 8),
        (roofs.RESIDENTIAL, 20),
        (roofs.RESIDENTIAL, 21),
        (roofs.CONVENTION, 4),
        (roofs.CONVENTION, 5),
        (roofs.BAY, 0),
        (roofs.W, 0),
        (roofs.BERKLEY, 0),
        (roofs.HYATT, 1),
    ]:
        block = silver if c in (roofs.STORE, roofs.BERKLEY, roofs.HYATT) else bay
        count = np.count_nonzero((block[..., 0] == c) & (block[..., 2] == m))
        print("material", c, m, count)
        if count < 50:
            raise ValueError("Missing landmark material")
    # The Element basin introduces kind 6 in this edition. Tallies are
    # validation floors, never substitutes for the individual plan masks.
    missing = [k for k in range(1, 72) if k != 67 and counts[k] < 8]
    if missing or counts[67] or np.any(counts[72:]):
        raise ValueError(f"Incorrect district materials, missing {missing}")
    for k, minimum in {
        41: 20000,
        42: 16000,
        43: 17900,
        44: 23000,
        47: 130,
        54: 420,
        57: 160,
        58: 20000,
        59: 7000,
        60: 9400,
        61: 23000,
        62: 800,
        63: 470,
        64: 950,
        65: 2200,
        66: 5400,
        68: 2300,
        69: 3000,
        70: 240,
        71: 190,
    }.items():
        if counts[k] < minimum:
            raise ValueError(f"District family {k} truncated to {counts[k]}")
    print(
        "SDT1",
        len(data),
        hex(struct.unpack_from("<I", data, 12)[0]),
        hashlib.sha256(data).hexdigest(),
    )
    with destination.open("xb") as output:
        output.write(data)
    (root / "district-audit.json").write_text(json.dumps(stats, indent=2) + "\n")


if __name__ == "__main__":
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("directory", type=Path)
    p.add_argument("output", type=Path)
    args = p.parse_args()
    survey(args.directory, args.output)
