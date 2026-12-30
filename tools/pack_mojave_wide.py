"""Pack the complete regional USGS terrain at 25 m, including the 800 m halo.

See docs/world/MOJAVE25.md. Numeric inputs, aligned sheets and release files
belong in a scratch directory outside the checkout. No network for the packer.
"""
import argparse
from hashlib import sha256
from pathlib import Path
import struct
from tempfile import TemporaryDirectory
from zipfile import ZipFile, ZipInfo, ZIP_DEFLATED

import numpy as np

from pack_mojave_fine import external, write_new
from pack_sphere import crc32c

W, H, BORDER = 15360, 12800, 32
NX, NY = (W + 2*BORDER)//8, (H + 2*BORDER)//8
SIZE = 176284256
DIGEST = "20bfd1f354f81c2dcbfc16fa2d1b04e0208d3a21d8758874a905b8ef0a6d8f10"
CRC = 0x9bcbb6c4
VOID = -32768


def header(length):
    return struct.pack("<4s15I", b"MJF2", length, 32611, 320000, 4032000, W, H,
                       25, BORDER, 4, 5703, 20261230, 8, 0xa52ceee4, 0xb49e037c, 1)


def encode(heights):
    """Store a minimum and an exact fixed width residual for each 8 x 8 block.

    A row of eight values occupies an integral number of bytes even at an
    odd bit width. Adjacent offsets imply the width. No predictor depends
    on its neighbour, including at discontinuities and below sea level.
    """
    if heights.ndim != 2 or any(n % 8 != 0 or n == 0 for n in heights.shape):
        raise ValueError("Expected complete 8 by 8 blocks")
    if heights.min() < -32768 or heights.max() > 32767:
        raise ValueError("Heights outside signed quarter metres")
    h, w = heights.shape
    blocks = heights.reshape(h//8, 8, w//8, 8).transpose(0, 2, 1, 3).reshape(-1, 64)
    floors = np.min(blocks, axis=1)
    delta = (blocks.astype(np.int32) - floors[:, None]).astype(np.uint16)
    bits = np.frexp(delta.max(axis=1).astype(np.float64))[1]
    offsets = np.zeros(len(bits) + 1, dtype="<u4")
    np.cumsum(2 + 8 * bits, out=offsets[1:], dtype=np.uint32)
    out = np.empty(offsets[-1], np.uint8)
    indices = offsets[:-1]
    out[indices] = floors & 255
    out[indices+1] = floors.astype(np.uint16) >> 8
    for width in range(1, 17):
        ix = np.flatnonzero(bits == width)
        if not len(ix):
            continue
        values = delta[ix, :, None] >> np.arange(width, dtype=np.uint16)
        packed = np.packbits((values & 1).reshape(len(ix), -1), axis=1, bitorder="little")
        out[indices[ix, None] + 2 + np.arange(8 * width)] = packed
    return offsets, out


def decode(offsets, buf, shape):
    """Independent round trip for every block, including flat and void rows."""
    h, w = shape
    if len(offsets) != h*w//64+1 or offsets[0] != 0 or offsets[-1] != len(buf):
        raise ValueError("Unexpected index span")
    steps = np.diff(offsets.astype(np.int64))
    if np.any((steps < 2) | (steps > 130) | ((steps-2) % 8 != 0)):
        raise ValueError("Invalid block length")
    floor = (buf[offsets[:-1]].astype(np.uint16) |
             (buf[offsets[:-1]+1].astype(np.uint16) << 8)).view(np.int16)
    blocks = np.broadcast_to(floor[:, None], (len(steps), 64)).copy()
    for width in range(1, 17):
        ix = np.flatnonzero(steps == 2 + width*8)
        if not len(ix):
            continue
        rows = buf[offsets[ix, None] + 2 + np.arange(width*8)]
        bits = np.unpackbits(rows, bitorder="little").reshape(len(ix), 64, width)
        value = (bits @ (1 << np.arange(width, dtype=np.int32))) + floor[ix, None]
        if np.max(value) > 32767:
            raise ValueError("Elevation overflow")
        blocks[ix] = value
    return blocks.reshape(h//8, w//8, 8, 8).transpose(0, 2, 1, 3).reshape(h, w)


def compress(grid, path):
    """Stream bounded stripes into a new file. Offsets are absolute."""
    if grid.shape != (NY*8, NX*8):
        raise ValueError("Wrong surface geometry")
    pointers = np.empty(NX * NY + 1, dtype="<u4")
    with path.open("x+b") as out:
        out.seek(64 + pointers.nbytes)
        for start in range(0, NY, 16):
            strip = grid[start*8:(start+16)*8]
            index, payload = encode(strip)
            if not np.array_equal(decode(index, payload, strip.shape), strip):
                raise ValueError(f"Round trip failed in strip {start}")
            i = start * NX
            pointers[i:i+len(index)] = index + out.tell()
            out.write(payload)
        # Four zero bytes allow the last unaligned 32-bit residual load.
        out.write(bytes(4))
        length = out.tell()
        out.seek(0)
        out.write(header(length))
        out.write(pointers)


def verify(raw):
    if (len(raw) != SIZE or raw[:64] != header(SIZE) or raw[-4:] != bytes(4)
            or sha256(raw).hexdigest() != DIGEST or crc32c(raw) != CRC):
        raise ValueError("Invalid 25 m survey")


def archive(output, raw):
    from io import BytesIO
    data = BytesIO()
    with ZipFile(data, "w") as z:
        info = ZipInfo("mojave-25m.bin", (2026, 12, 30, 0, 0, 0))
        info.external_attr = 0o100644 << 16
        z.writestr(info, raw, compress_type=ZIP_DEFLATED, compresslevel=6)
    with ZipFile(data) as z:
        if z.read(info.filename) != raw:
            raise ValueError("Archive did not round trip")
    write_new(output, data.getvalue())


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("source", type=Path, help="Aligned sheets directory, or the packed file with --check")
    parser.add_argument("--output", type=Path)
    parser.add_argument("--archive", type=Path)
    parser.add_argument("--check", action="store_true")
    config = parser.parse_args()
    source = external(config.source)
    if config.check:
        if config.output:
            parser.error("Use --check without --output")
        raw = source.read_bytes()
        verify(raw)
    else:
        if not config.output:
            parser.error("Provide --output for a new pack")
        from mojave_wide_sheets import combine
        target = external(config.output)
        with TemporaryDirectory(dir=target.parent) as name:
            grid = combine(source, Path(name))
            packed = Path(name) / "wide"
            compress(grid, packed)
            raw = packed.read_bytes()
            verify(raw)
            write_new(target, raw)
    if config.archive:
        archive(external(config.archive), raw)
    print("MJF2", len(raw), sha256(raw).hexdigest(), f"CRC32C {CRC:08x}")


if __name__ == "__main__":
    main()
