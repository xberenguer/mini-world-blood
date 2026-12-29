"""Extract a small registered numerical background from the offline MJV1 survey."""
import argparse
import hashlib
from pathlib import Path
import struct
from pack_sphere import crc32c

MOJAVE = "ddfd043542e19119b5ea3479d9e28307e28c530c2d6919344c4846f39e30334a"


def pack(grid):
    if (len(grid) != 73728068 or grid[:4] != b"MJV1" or
            hashlib.sha256(grid).hexdigest() != MOJAVE):
        raise ValueError("Use the registered MJV1 survey")
    out = bytearray(struct.pack("<4s7I", b"LAG1", 1, 96, 96, 200, 278, 1267, 24))
    for y in range(1267, 1267 + 96):
        for x in range(278, 278 + 96):
            tile = (y // 64) * 30 + x // 64
            offset = 64 + (tile*4096 + y % 64*64 + x % 64) * 24
            out += grid[offset:offset+24]
    return bytes(out + struct.pack("<I", crc32c(out)))


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("source", type=Path)
    parser.add_argument("output", type=Path)
    args = parser.parse_args()
    data = pack(args.source.read_bytes())
    with args.output.open("xb") as out:
        out.write(data)
    print(len(data), hex(struct.unpack_from("<I", data, len(data)-4)[0]), hashlib.sha256(data).hexdigest())
