"""Verify a raw or compressed LAC1 release. Optional checks read offline survey inputs."""
import argparse
from collections import Counter
import gzip
import hashlib
import io
from pathlib import Path
import struct

if __package__:
    from . import check_la_buildings as lab
else:
    import check_la_buildings as lab

SIZE = 3453189
SHA = "1363095a59afa4181e988663d89b5b404c6ec37af64633971e9d19c43f15db54"
GZIP_SIZE = 1921099
GZIP_SHA = "0de0f699626ed5a11087d2f5a51629d73f404f7788a6876b5e579d225449fa23"
HEADER = (b"LAC1", SIZE, 32611, 385288, 3768814, 381788, 3766814, 2, 2750,
          3125, 750, 1125, 2000, 6906250, 20240506, 16)
COUNTS = (0, 1893573, 753850, 928779, 422297, 79709, 570566, 72324, 161386,
          98487, 94829, 373363, 237995, 179658, 14669, 1024765)


SOUTH_SIZE = 1804752
SOUTH_SHA = "d890e4a21955b2eefe741c4cc5a893252ae8964e5f8538a83b1004ec5f71c9d3"
SOUTH_GZIP_SIZE = 960539
SOUTH_GZIP_SHA = "b1e944c0e9a4d10eac4e8c14b7b6a5dced6c5672e4592bca8fb6c14d6551abe6"
SOUTH_HEADER = (b"LAC1", SOUTH_SIZE, 32611, 385288, 3768814, 380538, 3764064, 2,
                2000, 2000, 0, 0, 1375, 3609375, 20240506, 16)
SOUTH_COUNTS = (0, 1155185, 529745, 470940, 225719, 28762, 246999, 24531, 82821,
                40300, 28600, 100700, 124014, 44701, 0, 506358)


def read(path, south=False):
    if south:
        size, sha, gz, pin, crc = SOUTH_SIZE, SOUTH_SHA, SOUTH_GZIP_SIZE, SOUTH_GZIP_SHA, 0xce5c411d
    else:
        size, sha, gz, pin, crc = SIZE, SHA, GZIP_SIZE, GZIP_SHA, 0xf333505b
    if (path.is_symlink() or not path.is_file()
            or path.stat().st_size not in (size, gz)):
        raise ValueError("Missing or unregistered cover pack")
    data = path.read_bytes()
    if len(data) == gz:
        if hashlib.sha256(data).hexdigest() != pin:
            raise ValueError("Unexpected LAC1 transport")
        with gzip.GzipFile(fileobj=io.BytesIO(data)) as stream:
            data = stream.read(size + 1)
    if (len(data) != size or hashlib.sha256(data).hexdigest() != sha
            or lab.crc32c(data) != crc):
        raise ValueError("Unexpected LAC1 edition")
    return data


def rows(south=False):
    """Yield the row width and absolute starting sample from the district limits."""
    first = 0
    for y in range(2000 if south else 3125):
        if south:
            west, east = 0, 2000 if y < 1375 else 1375
        else:
            west, east = (0 if y >= 1125 else 750), (2750 if y < 2000 else 2000)
        yield y, west, east, first
        first += east - west


def check(data, south=False):
    header = SOUTH_HEADER if south else HEADER
    if len(data) != header[1] or struct.unpack_from("<4s15I", data) != header:
        raise ValueError("Unexpected LAC1 projection, size or date")
    # Check both ends of the odd-width transition and landmarks
    # including City Hall, the lake, the Convention Center and Coliseum.
    if south:
        controls = {(0, 0): 15, (1999, 0): 5, (1999, 1374): 1, (0, 1375): 1,
                    (1374, 1375): 12, (0, 1376): 15, (1374, 1999): 1,
                    (270, 198): 4, (1098, 1630): 1, (1257, 1797): 1}
    else:
        controls = {(750, 0): 11, (2749, 1124): 4, (0, 1125): 1, (2749, 1999): 3,
                    (0, 2000): 15, (1999, 3124): 2, (1750, 1000): 1,
                    (950, 2100): 14, (1000, 2125): 13, (1218, 856): 1}
    end = 0
    for y, west, east, first in rows(south):
        for (x, row), code in controls.items():
            if row == y:
                index = first + x - west
                b = data[64 + index//2]
                if (b >> (4 * (index % 2))) & 15 != code:
                    raise ValueError("Misplaced LAC1 control")
        end = first + east - west
    samples = [0] * 16
    for pair, count in Counter(data[64:]).items():
        samples[pair & 15] += count
        samples[pair >> 4] += count
    if end % 2:
        if data[-1] >> 4:
            raise ValueError("Unexpected trailing material")
        samples[0] -= 1
    if end != header[13] or tuple(samples) != (SOUTH_COUNTS if south else COUNTS):
        raise ValueError("Missing or unexpected material")
    return samples


def grid(data, south=False):
    import numpy as np

    result = np.zeros((2000, 2000) if south else (3125, 2750), np.uint8)
    packed = np.frombuffer(data, dtype=np.uint8, offset=64)
    cells = np.column_stack((packed & 15, packed >> 4)).ravel()
    for y, west, east, first in rows(south):
        result[y, west:east] = cells[first:first+east-west]
    return result


def registration(codes, packs, extension=False):
    """Test the center of every covered cell against the actual Q4 outlines.

    GEOS contains/intersects provides an independent check on the GDAL
    scan conversion. An exact boundary contact permits either side.
    """
    import numpy as np
    import shapely as sh
    if __package__:
        from .la_registration import floorplan
    else:
        from la_registration import floorplan

    interior = np.zeros(codes.shape, bool)
    edge = np.zeros_like(interior)
    extra = (lab.SOUTH, "la-south-buildings.bin") if extension else (lab.PARK, "la-echo-buildings.bin")
    offset_e, offset_n = (4750, 4750) if extension else (3500, 2000)
    for item, key in ((lab.CITY, "la-buildings.bin"), extra):
        data = lab.verified(packs / key, item)
        for group in lab.decode(data, item):
            shape = floorplan(group[0][-1])
            west, south, east, north = shape.bounds
            x0 = max(0, int((west + offset_e)//2))
            x1 = min(codes.shape[1], int((east + offset_e)//2) + 1)
            y0 = max(0, int((south + offset_n)//2))
            y1 = min(codes.shape[0], int((north + offset_n)//2) + 1)
            if x1 <= x0 or y1 <= y0:
                continue
            y, x = np.ogrid[y0:y1, x0:x1]
            e, n = x*2 + 1 - offset_e, y*2 + 1 - offset_n
            inside = sh.contains_xy(shape, e, n)
            interior[y0:y1, x0:x1] |= inside
            edge[y0:y1, x0:x1] |= ~inside & sh.intersects_xy(shape, e, n)
    roof = codes == 1
    surveyed = codes > 0
    edge &= ~interior & surveyed
    if ((roof != interior) & ~edge & surveyed).any():
        raise ValueError("LAC1 and LAB1 footprint centers disagree")
    stats = int((interior & surveyed).sum()), int(edge.sum()), int((edge & roof).sum())
    if stats != ((1154628, 1111, 557) if extension else (1893202, 746, 371)):
        raise ValueError("Unexpected footprint or edge count")
    print("Interior, exact boundary, boundary kept", *stats)


def holdout(codes, folder, packs, extension=False):
    import numpy as np
    from scipy.ndimage import binary_dilation
    if __package__:
        from . import la_cover_sources as source
    else:
        import la_cover_sources as source

    sheet = source.SOUTH if extension else source.CORE
    heights, water, low = source.terrain(folder, sheet)
    roof = source.roofs(packs, sheet)
    if not np.array_equal(roof & (codes != 0), codes == 1):
        raise ValueError("Coverage is inconsistent with the footprint mask")
    r, g, b, n = source.bands(folder, sheet).astype(np.int16).transpose(2, 0, 1)
    leaf = ((n - r)*100 >= 16*(n + r)) & (n >= 95) & (g + 5 >= r) & (g + 7 > b)
    y, x = np.ogrid[:codes.shape[0], :codes.shape[1]]
    kept = (codes != 0) & ((137*x ^ 53*y) % 5 == 0) & ~binary_dilation(roof, iterations=2)
    high = (heights >= 250) & (heights <= 2750)
    short = ((heights < 100) & low) | ((heights > -50) & (heights < 90))
    canopy = (15402, 11012, 1044, 3346) if extension else (33950, 19584, 3019, 11347)
    ground = (5731, 1840, 2351, 1540) if extension else (14876, 4324, 5177, 5375)
    for name, test, expected in (("Elevated", high, canopy), ("Low", short, ground)):
        sample = codes[kept & leaf & test]
        stats = len(sample), int((sample >= 12).sum()), int((sample <= 10).sum()), int((sample == 11).sum())
        if stats != expected or np.any((sample < 9) | (sample > 13)):
            raise ValueError("Unexpected withheld vegetation counts")
        print(name, "total, elevated, low, ambiguous", *stats)
    wet = codes[kept & water]
    if (len(wet), int((wet == 14).sum())) != ((0, 0) if extension else (368, 230)):
        raise ValueError("Unexpected withheld water counts")
    print("Water matches", int((wet == 14).sum()), "of", len(wet))


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("pack", type=Path)
    parser.add_argument("--packs", type=Path, help="Check both LAB1 surveys against roof cells")
    parser.add_argument("--sources", type=Path, help="Also check held-out observations offline")
    parser.add_argument("--south", action="store_true")
    args = parser.parse_args()
    if args.sources and not args.packs:
        parser.error("--sources requires --packs")
    raw = read(args.pack, args.south)
    print("Verified LAC1 samples", sum(check(raw, args.south)))
    if args.packs:
        codes = grid(raw, args.south)
        registration(codes, args.packs, args.south)
        if args.sources:
            holdout(codes, args.sources, args.packs, args.south)


if __name__ == "__main__":
    main()
