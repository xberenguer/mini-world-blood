"""Verify the independent VRC1 and its two span editions with Python alone."""
import argparse
import gzip
import hashlib
from pathlib import Path
import struct


HEADER = struct.Struct("<4s15I")
SHAPES = (214334, 10906)
SPANS = (1139714, 61623)
PREFIX = (b"VRC1", 128, 84, 64, 15, 4, 0x768290ac, 0xf8ddebc7, *SPANS)
VLT = (9160756, "77d78aeaddbc95ff33a7f6bc6965db311f7bed5b311ea8c671e2c20ac1a55eef")
VLB = (536028, "b60b37a0d99c10368983c01e4e17bf82f52b7ced43c56bb47927dbc52aa1bb2e")
VRC = (600733, "5b6dca9cb5c23d0ff99592dd7fdc901d65bc0a861ad191d6e121e21660b3ee65")
PAINTED_SPANS = (580453, 50988)
PAINTED_SHAPES = (106353, 8917)
CRC = 0x57a1acb2


def crc32c(data):
    """The same Castagnoli polynomial used by the Blood loader."""
    table = []
    for value in range(256):
        for _ in range(8):
            value = (value >> 1) ^ (0x82f63b78 if value & 1 else 0)
        table.append(value)
    crc = 0xffffffff
    for octet in data:
        crc = table[(crc ^ octet) & 255] ^ (crc >> 8)
    return crc ^ 0xffffffff


def read(path, edition):
    """Accept raw packs and gzip containers, bounding the decoded length."""
    size, digest = edition
    if path.is_symlink() or not path.is_file() or path.stat().st_size > size * 2:
        raise ValueError(f"Expected a bounded file for {path.name}")
    with path.open("rb") as stream:
        compressed = stream.read(2) == b"\x1f\x8b"
        stream.seek(0)
        if compressed:
            with gzip.GzipFile(fileobj=stream) as src:
                data = src.read(size + 1)
        else:
            data = stream.read(size + 1)
    if len(data) != size or hashlib.sha256(data).hexdigest() != digest:
        raise ValueError(f"Unexpected edition of {path.name}")
    return data


def classes(data, spans):
    """Each array starts on an even nibble. An odd final span has no peer."""
    if len(data) != (spans + 1) // 2 or (spans % 2 and data[-1] & 240):
        raise ValueError("Invalid class length or padding")
    counts = [0] * 16
    for byte in data:
        counts[byte & 15] += 1
        counts[byte >> 4] += 1
    counts[0] -= spans % 2
    return counts


def inspect(data, painted_spans, painted_shapes):
    expected = (*PREFIX, *painted_spans, *SHAPES, *painted_shapes)
    if len(data) != VRC[0] or HEADER.unpack_from(data) != expected:
        raise ValueError("Unexpected VRC1 header or length")
    cursor = HEADER.size
    for label, n, count in zip(("VLT1", "VLB1"), SPANS, painted_spans):
        end = cursor + (n + 1) // 2
        histogram = classes(data[cursor:end], n)
        if n - histogram[0] != count:
            raise ValueError(f"Inconsistent {label} coverage")
        print(f"{label} per-span counts for codes 0 through 15", *histogram)
        cursor = end
    if cursor != len(data):
        raise ValueError("Unclaimed bytes after final class")


def check(lots, infill, colors):
    if crc32c(read(lots, VLT)) != PREFIX[6] or crc32c(read(infill, VLB)) != PREFIX[7]:
        raise ValueError("Unexpected input CRC32C")
    raw = read(colors, VRC)
    inspect(raw, PAINTED_SPANS, PAINTED_SHAPES)
    if crc32c(raw) != CRC:
        raise ValueError("Unexpected VRC1 CRC32C")
    print("Verified VRC1", *VRC, f"{CRC:08x}")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    for arg in ("lots", "infill", "colors"):
        parser.add_argument(arg, type=Path)
    check(**vars(parser.parse_args()))
