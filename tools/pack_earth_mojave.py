"""Build the optional regional Earth grid from the released MJV1 survey."""
import argparse
import hashlib
import os
from pathlib import Path
import struct
import tempfile

import numpy as np

from pack_sphere import crc32c

MJV1 = (73728068, "ddfd043542e19119b5ea3479d9e28307e28c530c2d6919344c4846f39e30334a")
WIDTH, HEIGHT, PLANES = 480, 400, 13
SIZE = 64 + WIDTH * HEIGHT * (PLANES + 4) + 4
# One-based months of the four vegetation samples.
HEADER = struct.pack("<4s15I", b"EMJ1", 1, 64, 32611, 320000, 4032000,
                     WIDTH, HEIGHT, 800, 200, PLANES, 2, 5, 8, 11, 0)


def mean(values, valid):
    """Arithmetic mean rounded to nearest, half upward. Missing groups stay zero."""
    count = valid.sum(axis=1, dtype=np.int32)
    total = np.where(valid, values, 0).sum(axis=1, dtype=np.int32)
    return (total + count // 2) // np.maximum(1, count)


def compress(block):
    """Convert N groups of sixteen row-major MJV1 entries into 13 byte planes."""
    result = np.empty((PLANES, len(block)), dtype=np.uint8)
    first = block[..., 2] & 15
    second = block[..., 2] >> 4
    primary = block[..., 3]
    height = block[..., 0].astype(np.int32) + 256 * block[..., 1].astype(np.int32)
    level = (height.sum(axis=1) + 8) // 16
    result[0] = level & 255
    result[1] = level >> 8

    # The two exceptions have their own full-resolution maps. Keep the two
    # leading remaining materials in code order for stable ties. Do not
    # invent a dry surface under a fully developed or submerged block.
    cover = np.zeros((len(block), 11), dtype=np.int32)
    rows = np.arange(len(block))[:, None]
    np.add.at(cover, (rows, first), primary)
    np.add.at(cover, (rows, second), 255 - primary)
    cover[:, (4, 7)] = 0
    rank = np.argsort(-cover, axis=1, kind="stable")[:, :2]
    a, b = np.take_along_axis(cover, rank, axis=1).T
    mix = (15 * a + (a + b) // 2) // np.maximum(1, a + b)
    result[2] = np.where(a == 0, 255, rank[:, 0] | (rank[:, 1] << 4))
    dry = first != 7
    red = block[..., 5] >> 4
    result[3] = mix | (mean(red, dry & (red > 0)) << 4)
    # The source already stores logarithmic night intensity, not watts.
    result[4] = (block[..., 4].sum(axis=1) + 8) // 16

    valid = dry & ((block[..., 5] & 15) != 0)
    for i, month in enumerate((1, 4, 7, 10)):
        v = mean(block[..., 6 + month], valid)
        # One unit = 0.05 NDVI. Zero means no evidence in any month.
        green = np.where(valid.any(axis=1), np.clip((v - 40 + 5) // 10, 1, 15), 0)
        if i % 2 == 0:
            result[5 + i // 2] = green
        else:
            result[5 + i // 2] |= (green << 4).astype(np.uint8)
    # Keep all twelve local snow frequencies. Four anchors would extend
    # winter patterns too far into the shoulder seasons.
    for i in range(6):
        pair = block[..., 18 + i]
        result[7 + i] = mean(pair & 15, dry) | (mean(pair >> 4, dry) << 4)
    return result


def pack(source):
    size, sha = MJV1
    if source.is_symlink() or not source.is_file() or source.stat().st_size != size:
        raise ValueError("Expected the complete MJV1 release")
    with source.open("rb") as stream:
        if hashlib.file_digest(stream, "sha256").hexdigest() != sha:
            raise ValueError("Unrecognized MJV1 release")
        stream.seek(64)
        fields = np.empty((PLANES, HEIGHT, WIDTH), dtype=np.uint8)
        masks = np.empty((2, 4 * HEIGHT, WIDTH // 2), dtype=np.uint8)
        for y in range(0, HEIGHT, 16):
            slab = np.fromfile(stream, dtype=np.uint8, count=30 * 64 * 64 * 24)
            strip = slab.reshape(30, 64, 64, 24).transpose(1, 0, 2, 3).reshape(64, 1920, 24)
            for i, cls in enumerate((7, 4)):
                mask = strip[..., 2] & 15 == cls
                masks[i, 4*y:4*y+64] = np.packbits(mask, axis=1, bitorder="little")
            blocks = strip.reshape(16, 4, WIDTH, 4, 24).transpose(0, 2, 1, 3, 4)
            fields[:, y:y+16] = compress(blocks.reshape(-1, 16, 24)).reshape(PLANES, 16, WIDTH)
    raw = HEADER + fields.tobytes() + masks.tobytes()
    return raw + struct.pack("<I", crc32c(raw))


def build(source, target):
    if target.exists() or target.is_symlink():
        raise FileExistsError(target)
    if target.resolve().is_relative_to(Path(__file__).resolve().parents[1]):
        raise ValueError("Keep the regional pack outside the source tree")
    data = pack(source)
    with tempfile.TemporaryDirectory(dir=target.parent) as scratch:
        path = Path(scratch) / "survey"
        path.write_bytes(data)
        os.link(path, target)
    print("EMJ1", len(data), hashlib.sha256(data).hexdigest())


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("mojave", type=Path)
    parser.add_argument("output", type=Path)
    args = parser.parse_args()
    build(args.mojave, args.output)
