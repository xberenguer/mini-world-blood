"""Extract LAF1, a lossless eastern LA subset of the public TRL1 and TRV1 layers."""
import argparse
import hashlib
from pathlib import Path
import struct

if __package__:
    from .check_la_buildings import crc32c
else:
    from check_la_buildings import crc32c

LAND = (19198144, "55423c63a2a5460b969c1a73b426a80feed603bcebf47778253532d4c7cfd227")
PLANTS = (10322496, "aabad5077746f88bc1583add2caf547ea611c3c588c30f4775b89ecb306e67e2")
WEST, SOUTH, COLS, ROWS = 400000, 3769344, 750, 45
BLOCKS = 4291
FLAGS = 64 + 2 * COLS * ROWS
KINDS = FLAGS + 256 * BLOCKS
SIZE = KINDS + 32 * BLOCKS
HEADER = struct.pack("<4s15I", b"LAF1", SIZE, 32611, WEST, SOUTH, COLS, ROWS,
                     64, BLOCKS, FLAGS, KINDS, 4, 8, 2, 0xa7743ed1, 0x36712d3d)
EDITION = (SIZE, "8a5054aa388a07fbba1b8a009357114fef0cfe587020ab6c8211b3bf608a911d")
CRC = 0xa005ce54


def verified(path, edition):
    size, digest = edition
    if path.is_symlink() or not path.is_file() or path.stat().st_size != size:
        raise ValueError(f"Missing or incorrectly sized survey {path.name}")
    data = path.read_bytes()
    if hashlib.sha256(data).hexdigest() != digest:
        raise ValueError(f"Incorrect revision of {path.name}")
    return data


def block(land, plants, east, north):
    """One 64 m square, UTM metres at the southwest corner."""
    col, x = divmod(east - 380928, 512)
    row, y = divmod(north - 3763200, 512)
    tile, = struct.unpack_from("<H", land, 64 + 2 * (row * 576 + col))
    if not tile:
        return None
    slot = (tile - 1) * 64 + (y // 64) * 8 + x // 64
    index, = struct.unpack_from("<H", plants, 64 + 2 * slot)
    if not index:
        return None
    start = 898624 + (index - 1) * 256
    # Every block starts on a whole byte. Two 8 m classes per TRL1 byte.
    k = 553024 + (tile - 1) * 2656 + (y // 8) * 32 + x // 16
    kinds = b"".join(land[k + j:k + j + 4] for j in range(0, 256, 32))
    return plants[start:start + 256], kinds


def extract(land, plants):
    index = bytearray(2 * COLS * ROWS)
    flags, kinds = bytearray(), bytearray()
    for j in range(ROWS):
        for i in range(COLS):
            pair = block(land, plants, WEST + i * 64, SOUTH + j * 64)
            if pair is not None:
                flags.extend(pair[0])
                kinds.extend(pair[1])
                struct.pack_into("<H", index, 2 * (j * COLS + i), len(flags) // 256)
    data = HEADER + index + flags + kinds
    if len(flags) != BLOCKS * 256 or len(data) != SIZE:
        raise ValueError("Unexpected coverage in the eastern LA survey")
    return data


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("land", type=Path, help="Verified i15-land.bin")
    parser.add_argument("plants", type=Path, help="Verified i15-plants.bin")
    parser.add_argument("output", type=Path, help="New la-freeway-plants.bin")
    args = parser.parse_args()
    data = extract(verified(args.land, LAND), verified(args.plants, PLANTS))
    digest = hashlib.sha256(data).hexdigest()
    crc = crc32c(data)
    print(args.output.name, len(data), digest, f"{crc:08x}")
    if (len(data), digest) != EDITION or crc != CRC:
        raise ValueError("Unknown eastern LA edition")
    with args.output.open("xb") as f:
        f.write(data)


if __name__ == "__main__":
    main()
