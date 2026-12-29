"""Build the private CNP1 shadow companion from the two controlled survey bakes.

Only the instrumented brush can supply casters. The neutral bake supplies
the matching visibility bits and the six checksums for native registration.
Ground coordinates are source samples before the shared ASCII projection.
© OpenStreetMap contributors, ODbL 1.0. See DATA.md.
"""
import argparse
import hashlib
import os
from pathlib import Path
import stat
import struct
import tempfile

import numpy as np

STAMP = 1798320081
PACK_SIZE = 9443098
PACK_SHA256 = "92f98bf6379fccff43d02a7777cbc3d236bea6e3e474549cb6a61933e52987c5"
LEFT, TOP, WIDTH, HEIGHT = -6243, -1664, 11136, 4864
BLOCK_W, BLOCK_H = 16, 8
BLOCKS = (WIDTH // BLOCK_W) * (HEIGHT // BLOCK_H)
HEADER = struct.Struct("<4s3I2i10I")
INDEX_END = HEADER.size + 4 * (BLOCKS + 1)
# south, north, valley, west, summerlin, SUN1. South keeps its CRC at +24.
NAMES = ("south", "north", "valley", "west", "summerlin", "sun")
CHECKSUMS = (557152606, 3635120216, 1956967931, 2186164117, 2338484650, 2745241252)
# Signed x, y, width, height in day-raster order. No padding between bands.
BANDS = {
    "south": ((-99, 0, 3456, 1536),),
    "north": ((-867, -1664, 4224, 1664), (-867, 0, 768, 1536)),
    "valley": ((3357, -1664, 1536, 3200), (-867, 1536, 5760, 1664)),
    "west": ((-3555, -1664, 2688, 4864),),
    "summerlin": ((-6243, -1664, 2688, 4864),),
}
# Length and SHA-256 of entire files, including nights and the unused channels.
# Ink, then neutral. Marker-coloured overlays with an invalid nibble are
# excluded as a whole. Pin their counts as well as all non-marker pixels.
PINS = {
    "south": (42467360, "ebffb9afdd397b83b5bc72429cce321f288489c0ed51d100842565fc93a44a1d",
              "2252f0a94d3d844aafe24ea0a8e00d451679caa0c2e57d9bca5fcc198047a3fe", 8984, 33),
    "north": (65667108, "98680104cac35c5ed2d201b9cb6bed4285429803667af92b469ef19f9d7d5c29",
              "dcb5806ba0e097acd6179ef9e17db59042e0a8e335dd707600251d3419750475", 1912, 11),
    "valley": (87012388, "82e1aa3a47db4c0950ff340aa8458034f9ba2e08240207b1586e35b7d4edc36f",
               "07ac8f5d989feca25e8a6fc43927bc200f47a8c67a430fa2e1e85fe5f4bff05c", 0, 0),
    "west": (84983844, "74d1092d7cf79ead9c534d6f823c7db846b407a6be015682b7123e36bc79a922",
             "55f5355a308f06505396a07a1c67e112dd40131f145a46c2bf6847bd5ec26c45", 0, 0),
    "summerlin": (84983844, "0c97f16d2517d61808c6f8f66cb0e4a0cfcfd3c075959028438b2ca264f735f2",
                  "4ae734720989b9e2aedc1d2be56ffade7add7180c197f154cfbc223c54e0d280", 0, 0),
    "sun": (21286668, None, "f20f3d95814a825a1114339e27ed5f7f9ca82f6e1fa15fcaab0ead93f0054fdf", 0, 0),
}


def require(condition, reason):
    if not condition:
        raise ValueError(reason)


def pinned(path, size, digest):
    fd = os.open(path, os.O_RDONLY | os.O_NONBLOCK | os.O_NOFOLLOW)
    with os.fdopen(fd, "rb") as f:
        info = os.fstat(fd)
        require(stat.S_ISREG(info.st_mode) and info.st_size == size, f"{path} size/type")
        data = f.read(size + 1)
    require(len(data) == size and hashlib.sha256(data).hexdigest() == digest, f"{path} SHA-256")
    return data


def survey(folder, name, ink=False):
    size, marker, neutral, _, _ = PINS[name]
    raw = pinned(folder / (name + ".bin"), size, marker if ink else neutral)
    if name == "sun":
        require(struct.unpack_from("<4s4I", raw) == (b"SUN1", STAMP, *CHECKSUMS[:3]), "SUN1 header")
    else:
        require(struct.unpack_from("<Q", raw, 16 if name == "south" else 24)[0] == STAMP, name)
    if not ink:
        crc = struct.unpack_from("<I", raw, 24 if name == "south" else size - 4)[0]
        require(crc == CHECKSUMS[NAMES.index(name)], f"{name} registration")
    return raw


def visibility(raw, offset, width):
    return np.frombuffer(raw, "u1", width * HEIGHT // 2, offset).reshape(HEIGHT // 2, width)[:, 1::2]


def unpack(dst, rgb, tiles):
    """Select only visible ground. A nonzero roof elsewhere in a tile is OK."""
    flags = rgb[:, :, 0].astype(np.uint16) | (rgb[:, :, 1].astype(np.uint16) << 8)
    missing = rgb[:, :, 2] != 0xdc
    flags[missing] = 0
    bad = np.zeros(flags.shape, bool)
    for shift in (0, 4, 8, 12):
        bad |= ((flags >> shift) & 15) > 4
    flags[bad] = 0
    for bit in range(4):
        flags[bit // 2::2, bit % 2::2][(tiles & (1 << bit)) == 0] = 0
    dst[:] = flags
    return np.count_nonzero(missing), np.count_nonzero(bad)


def add_sheet(atlas, ink, neutral, east, name):
    base = survey(neutral, name)
    if name in ("west", "summerlin"):
        tiles = visibility(base, 32 + 6 * 2688 * HEIGHT, 2688)
        origin = BANDS[name][0][0]
    else:
        tiles, origin = east, -867
    del base
    data = survey(ink, name, True)
    step = 4 if name in ("north", "south") else 3
    pos, missing, bad = 32, 0, 0
    counts = np.zeros(5, np.int64)
    for x, y, w, h in BANDS[name]:
        for row in range(0, h, 128):
            rows = min(h - row, 128)
            size = rows * w * step
            rgb = np.frombuffer(data, "u1", size, pos).reshape(rows, w, step)
            pos += size
            i, j, k = x - LEFT, y - TOP + row, (x - origin) // 2
            dst = atlas[j:j+rows, i:i+w]
            a, b = unpack(dst, rgb, tiles[j//2:(j+rows)//2, k:k+w//2])
            missing += a
            bad += b
            for shift in (0, 4, 8, 12):
                counts += np.bincount(((dst >> shift) & 15).ravel(), minlength=5)
    require((missing, bad) == PINS[name][3:], f"{name} overlay counts")
    print(name, "half samples by class", *counts[1:], "excluded markers", missing, bad)


def read_atlas(ink, neutral):
    east = visibility(survey(neutral, "sun"), 32, 5760)
    atlas = np.zeros((HEIGHT, WIDTH), dtype=np.uint16)
    for name in BANDS:
        add_sheet(atlas, ink, neutral, east, name)
    return atlas


def encode(rows):
    """Each 16 × 8 block has 16 half-rows of four horizontal 8-bit lanes."""
    h, w = rows.shape
    require(h % BLOCK_H == 0 and w % BLOCK_W == 0, "unaligned block")
    pixels = rows.reshape(h // 8, 8, w // 16, 4, 4).transpose(0, 2, 1, 3, 4)
    # Unpack only nonempty groups of four adjacent ground samples.
    lanes = pixels.reshape(-1, 4)
    active = np.flatnonzero(lanes.any(axis=1))
    source = lanes[active]
    records = np.zeros((len(lanes) // 4, 2, 4, 4), "u1")
    for half in (0, 1):
        a = (source >> (8 * half)) & 255
        for kind in range(1, 5):
            bits = ((a & 15) == kind).astype("u1") | (((a >> 4) == kind).astype("u1") << 1)
            records[active // 4, half, active % 4, kind - 1] = bits @ np.array([1, 4, 16, 64], "u1")
    block, key = np.nonzero(records.reshape(-1, 256))
    values = records.reshape(-1, 256)[block, key]
    counts = np.bincount(block, minlength=records.size // 256)
    return counts, (key.astype("<u2") * 256 + values).astype("<u2")


def crc32c(data):
    table = []
    for i in range(256):
        for _ in range(8):
            i = (i >> 1) ^ (0x82f63b78 if i & 1 else 0)
        table.append(i)
    value = 0xffffffff
    for b in data:
        value = table[(value ^ b) & 255] ^ (value >> 8)
    return value ^ 0xffffffff


def header(count):
    return HEADER.pack(b"CNP1", STAMP, WIDTH, HEIGHT, LEFT, TOP, BLOCK_W, BLOCK_H,
                       count, *CHECKSUMS, 0)


def build(atlas):
    require(atlas.shape == (HEIGHT, WIDTH), "atlas dimensions")
    counts = []
    payload = bytearray()
    for j in range(0, HEIGHT, 64):
        n, records = encode(atlas[j:j+64])
        counts.append(n)
        payload.extend(records.tobytes())
    ends = np.cumsum(np.concatenate(counts), dtype="<u4")
    require(len(ends) == BLOCKS and 2 * int(ends[-1]) == len(payload), "directory")
    raw = bytearray(header(int(ends[-1])))
    raw.extend(bytes(4))
    raw.extend(ends.tobytes())
    raw.extend(payload)
    raw.extend(struct.pack("<I", crc32c(raw)))
    return raw


def validate(raw):
    require(len(raw) >= INDEX_END + 4, "truncated CNP1")
    count = struct.unpack_from("<I", raw, 32)[0]
    require(raw[:HEADER.size] == header(count), "CNP1 registration")
    require(0 < count <= BLOCKS * 256 and len(raw) == INDEX_END + 2 * count + 4, "length")
    offsets = np.frombuffer(raw, "<u4", BLOCKS + 1, HEADER.size)
    require(offsets[0] == 0 and offsets[-1] == count and np.all(np.diff(offsets) <= 256), "offsets")
    records = np.frombuffer(raw, "<u2", count, INDEX_END)
    for start in range(0, BLOCKS, 4096):
        span = offsets[start:start+4097]
        r = records[span[0]:span[-1]]
        group = np.repeat(np.arange(len(span) - 1), np.diff(span).astype(np.intp))
        key = (group << 8) | (r >> 8)
        require(np.all(key[1:] > key[:-1]) and np.all(r & 255), "record order or empty lane")
        for gap in (1, 2, 3):
            require(not np.any(((key[gap:] >> 2) == (key[:-gap] >> 2)) &
                               ((r[gap:] & r[:-gap] & 255) != 0)), "overlapping classes")
    require(crc32c(memoryview(raw)[:-4]) == struct.unpack_from("<I", raw, len(raw)-4)[0], "CRC32C")
    return count


def publish(path, data):
    # Make a complete, private file visible in one step. Never replace a pack.
    with tempfile.NamedTemporaryFile(dir=path.parent, delete=False) as f:
        try:
            f.write(data)
            f.flush()
            os.fsync(f.fileno())
            os.link(f.name, path)
        finally:
            os.unlink(f.name)


def main():
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("ink", type=Path)
    ap.add_argument("neutral", type=Path)
    ap.add_argument("output", type=Path)
    args = ap.parse_args()
    raw = build(read_atlas(args.ink, args.neutral))
    count = validate(raw)
    print(count, "records", len(raw), "bytes", "CRC32C", hex(int.from_bytes(raw[-4:], "little")))
    digest = hashlib.sha256(raw).hexdigest()
    print("SHA-256", digest)
    require(len(raw) == PACK_SIZE and digest == PACK_SHA256, "unexpected companion edition")
    publish(args.output, raw)


if __name__ == "__main__":
    main()
