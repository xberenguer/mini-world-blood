"""Repack the pinned 200 m Mojave height, light, cover and reflectance for Earth."""
import argparse
import hashlib
import os
from pathlib import Path
import struct
import tempfile

import numpy as np

from pack_earth_mojave import MJV1
from pack_sphere import crc32c

WIDTH, HEIGHT = 1920, 1600
SIZE = 64 + WIDTH * HEIGHT * 4 + 4
HEADER = struct.pack("<4s15I", b"EMD1", 1, 64, 32611, 320000, 4032000,
                     WIDTH, HEIGHT, 200, 4, 0xA52CEEE4, 0x8087B49A, 2021, 2025, 0, 0)


def planes(sites):
    """Delta-code the unsigned height word from a fresh zero at each row."""
    level = sites[..., 0].astype(np.int32) + sites[..., 1].astype(np.int32) * 256
    if np.any((level < 112) | (level > 5512)) or np.any((sites[..., 2] & 15) > 10):
        raise ValueError("Invalid height or cover")
    delta = np.diff(level, axis=1, prepend=np.int32(0))
    code = (delta << 1) ^ (delta >> 31)
    return np.stack((code & 255, code >> 8, sites[..., 4],
                     (sites[..., 2] & 15) | (sites[..., 5] & 240))).astype(np.uint8)


def pack(source):
    if source.is_symlink() or not source.is_file() or source.stat().st_size != MJV1[0]:
        raise ValueError("Expected the regular MJV1 file")
    with source.open("rb") as stream:
        if hashlib.file_digest(stream, "sha256").hexdigest() != MJV1[1]:
            raise ValueError("Unexpected MJV1 revision")
        stream.seek(64)
        fields = np.empty((4, HEIGHT, WIDTH), dtype=np.uint8)
        for y in range(0, HEIGHT, 64):
            raw = np.fromfile(stream, dtype=np.uint8, count=64 * WIDTH * 24)
            sites = raw.reshape(WIDTH // 64, 64, 64, 24).transpose(1, 0, 2, 3)
            fields[:, y:y+64] = planes(sites.reshape(64, WIDTH, 24))
    body = HEADER + fields.tobytes()
    return body + struct.pack("<I", crc32c(body))


def build(source, target):
    if target.exists() or target.is_symlink():
        raise FileExistsError(target)
    if target.resolve().is_relative_to(Path(__file__).resolve().parents[1]):
        raise ValueError("Keep the Earth detail pack outside the source checkout")
    data = pack(source)
    with tempfile.TemporaryDirectory(dir=target.parent) as scratch:
        path = Path(scratch) / "detail"
        path.write_bytes(data)
        os.link(path, target)
    print("EMD1", len(data), hashlib.sha256(data).hexdigest())


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("mojave", type=Path)
    parser.add_argument("output", type=Path)
    args = parser.parse_args()
    build(args.mojave, args.output)
