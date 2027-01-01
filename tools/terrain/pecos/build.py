"""Construct a signed-world half-sample plan. All inputs and outputs stay outside Git."""

import argparse
import hashlib
import struct
from pathlib import Path

import google_crc32c
import numpy as np
from scipy import ndimage as nd

from ..south_district.grid import BAY, STAMP
from . import delsol, edges, french, grade, paragon, retail, roofs, turns
from .grid import Grid
from .sources import BLOCK

SOUTH = "b1b0f05bd60e95bbc9eabd8b4c6d34479b48784cd7bb0dc7bc99112915a80cc4"
ROOT = Path(__file__).resolve().parents[3]


def reserve(data, path):
    # The preceding western survey also covers part of Russell near
    # Davis. Retain its columns, shared sun cells and 4x4 overview texels.
    with path.open("rb") as f:
        if hashlib.file_digest(f, "sha256").hexdigest() != SOUTH:
            raise ValueError("Expected the matching SDT1")
    bx, by, bw, bh = BAY
    x, y, w, h = BLOCK
    bay = np.memmap(path, mode="r", dtype="u1", offset=64, shape=(2 * bh, 2 * bw, 4))
    left = 2 * (x - bx)
    top = 2 * (by - y)
    overlap = bay[: 2 * h - top, left:, :]
    active = overlap[..., 0] != 0
    if overlap[..., 1].max() > 24:
        raise ValueError("Recheck the projection margin")
    border = np.zeros(data.shape[:2], bool)
    border[top:, : active.shape[1]] = active
    texels = border.reshape(h // 4, 8, w // 4, 8).any(axis=(1, 3))
    pad = nd.maximum_filter(texels, size=(9, 3))
    data[np.repeat(np.repeat(pad, 8, axis=0), 8, axis=1)] = 0
    print("preserved Bay plan taps", int(active.sum()), flush=True)


def encode(data):
    payload = data.tobytes()
    crc = google_crc32c.value(payload)
    x, y, w, h = BLOCK
    head = struct.pack(
        "<16I",
        0x31534350,
        STAMP,
        0xA3A10EA4,
        crc,
        x,
        y & 0xFFFFFFFF,
        w,
        h,
        0xF009E1DC,
        0x2135795E,
        0xD8AB8858,
        0x74A4F5FB,
        len(payload),
        0,
        0,
        0,
    )
    return head + payload, crc


def build(folder, ranges, south, out):
    if any(
        p.is_symlink() or p.resolve().is_relative_to(ROOT)
        for p in (folder, ranges, south, out)
    ):
        raise ValueError("Use a private measurement and staging directory")
    report = out.with_suffix(".csv")
    if out == report or out.exists() or report.is_symlink() or report.exists():
        raise ValueError("Choose new output and report paths")
    grid = Grid(folder)
    data = np.zeros((*grid.shape, 4), "u1")
    roads = grid.roads()
    heads = turns.finish(grid, data, folder)
    print(
        "turning heads", heads, "Del Sol", delsol.finish(grid, data, roads), flush=True
    )
    survey = roofs.paint(grid, data, roads, ranges)
    print(
        "retail",
        retail.finish(grid, data, roads),
        "Doris French",
        french.finish(grid, data, roads),
        flush=True,
    )
    grade.main(grid, data, roads)
    print("Paragon Crest", paragon.finish(grid, data, roads), flush=True)
    data[~grid.valid] = 0
    grade.join(grid.valid, data)
    print("Braewood and Russell", edges.finish(grid, data, roads), flush=True)
    reserve(data, south)
    types, counts = np.unique(data[..., 0], return_counts=True)
    print("types", list(zip(types.tolist(), counts.tolist())))
    if (
        len(survey) < 4000
        or heads < 9000
        or data[..., 1].max() > 24
        or (data[..., 1][roads] > 0).any()
    ):
        raise ValueError("Review the current matches, clearance and projection margin")
    raw, crc = encode(data)
    with report.open("x", encoding="ascii") as stream:
        stream.write(
            "key,kind,east,north,height,coverage\n"
            + "".join(",".join(map(str, row)) + "\n" for row in survey)
        )
    with out.open("xb") as f:
        f.write(raw)
    print("PCS1", len(raw), f"{crc:08x}", hashlib.sha256(raw).hexdigest())


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    for name in ("folder", "ranges", "south", "out"):
        parser.add_argument(name, type=Path)
    build(**vars(parser.parse_args()))
