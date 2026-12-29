"""Verify LAF1 from the original TRL1 and TRV1 indices and LAG1 season data."""
import argparse
from collections import Counter
from pathlib import Path
import struct

if __package__:
    from . import la_freeway_plants as laf
else:
    import la_freeway_plants as laf

BASIN = (58372868, "6c2a34c7708be956132daeac0200a31249ce3a7603b6d7b9bf8c877c64f57baa")


def check(data, land, plants, basin):
    if (struct.unpack_from("<4s15I", data) !=
            (b"LAF1", 1303372, 32611, 400000, 3769344, 750, 45, 64, 4291, 67564,
             1166060, 4, 8, 2, 0xa7743ed1, 0x36712d3d) or laf.crc32c(data) != laf.CRC):
        raise ValueError("Incorrect LAF1 registration")
    index = struct.unpack_from("<33750H", data, 64)
    if [v for v in index if v] != list(range(1, 4292)):
        raise ValueError("Non-monotone or incomplete LAF1 index")
    # Scan the original road survey outwards. Check both missing and
    # occupied LAF1 blocks against all the original TRV1 addresses.
    seasons = set()
    counts = Counter()
    for slot, (tile,) in enumerate(struct.iter_unpack("<H", land[64:553024])):
        if not tile:
            continue
        row, col = divmod(slot, 576)
        x0, y0 = 380928 + 512 * col, 3763200 + 512 * row
        if x0 + 512 <= 400000 or x0 >= 448000 or y0 >= 3808000:
            continue
        at = 553024 + 2656 * (tile - 1)
        directory = struct.unpack_from("<64H", plants, 64 + 128 * (tile - 1))
        for pos, original in enumerate(directory):
            if not original:
                continue
            r, c = divmod(pos, 8)
            x, y = x0 + 64 * c, y0 + 64 * r
            if not (400000 <= x < 448000 and 3712000 <= y < 3808000):
                continue
            if not 3769344 <= y < 3772224:
                raise ValueError("Road survey outside published LAF1 bounds")
            block = index[((y - 3769344) // 64) * 750 + (x - 400000) // 64]
            if not block:
                raise ValueError("Missing road survey block")
            counts["blocks"] += 1
            # TRL1 carries four MJV1 samples per 512 m tile. Verify all
            # 24 bytes against LAG1 before using its seasons as a substitute.
            sx, sy = x0 + 128 + 256 * (c // 4), y0 + 128 + 256 * (r // 4)
            k = at + 2560 + 24 * (2 * (r // 4) + c // 4)
            l = 51000064 + 24 * ((3808000 - sy) // 200 * 640 + (sx - 320000) // 200)
            if land[k:k + 24] != basin[l:l + 24]:
                raise ValueError("Misaligned MJV1 sample")
            seasons.add(k)
            j = 898624 + (original - 1) * 256
            p = 67564 + (block - 1) * 256
            flags = data[p:p + 256]
            if plants[j:j + 256] != flags:
                raise ValueError("Incorrect 4 m classes or 2 m occupancy")
            for i in range(64):
                dy, dx = divmod(i, 8)
                shift = (dx & 1) * 4
                kind = (land[at + (8 * r + dy) * 32 + 4 * c + dx // 2] >> shift) & 15
                if (data[1166060 + 32 * (block - 1) + i // 2] >> shift) & 15 != kind:
                    raise ValueError("Incorrect 8 m material")
                if not kind:
                    counts["water"] += 1
                    continue
                a = 32 * dy + 2 * dx
                for q in (a, a + 1, a + 16, a + 17):
                    cover = flags[q] & 15
                    if 1 <= cover <= 5 and flags[q] >= 16:
                        counts["vegetated"] += 1
                        counts["votes"] += bin(flags[q] >> 4).count("1")
                        if kind == 1:
                            counts["canopy"] += 1
                    if cover == 6:
                        counts["turf"] += 1
    if counts["blocks"] != 4291:
        raise ValueError("Incorrect block count")
    counts["seasons"] = len(seasons)
    return counts


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    for name in ("land", "plants", "basin", "extract"):
        parser.add_argument(name, type=Path)
    args = parser.parse_args()
    counts = check(laf.verified(args.extract, laf.EDITION), laf.verified(args.land, laf.LAND),
                   laf.verified(args.plants, laf.PLANTS), laf.verified(args.basin, BASIN))
    print("LAF1", dict(counts))


if __name__ == "__main__":
    main()
