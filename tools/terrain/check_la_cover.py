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


def read(path):
    if (path.is_symlink() or not path.is_file()
            or path.stat().st_size not in (SIZE, GZIP_SIZE)):
        raise ValueError("Missing or unregistered cover pack")
    data = path.read_bytes()
    if len(data) == GZIP_SIZE:
        if hashlib.sha256(data).hexdigest() != GZIP_SHA:
            raise ValueError("Unexpected LAC1 transport")
        with gzip.GzipFile(fileobj=io.BytesIO(data)) as stream:
            data = stream.read(SIZE + 1)
    if (len(data) != SIZE or hashlib.sha256(data).hexdigest() != SHA
            or lab.crc32c(data) != 0xf333505b):
        raise ValueError("Unexpected LAC1 edition")
    return data


def rows():
    """Generate rows directly from the two 4 km squares."""
    for y in range(3125):
        west = 0 if y >= 1125 else 750
        east = 2750 if y < 2000 else 2000
        yield y, west, east


def check(data):
    if len(data) != SIZE or struct.unpack_from("<4s15I", data) != HEADER:
        raise ValueError("Unexpected LAC1 projection, size or date")
    offset = 64
    counts = Counter()
    # First and last positions around each cutout, City Hall, the
    # lake, a plant near shore and U.S. Bank Tower.
    controls = {(750, 0): 11, (2749, 1124): 4, (0, 1125): 1, (2749, 1999): 3,
                (0, 2000): 15, (1999, 3124): 2, (1750, 1000): 1,
                (950, 2100): 14, (1000, 2125): 13, (1218, 856): 1}
    for y, west, east in rows():
        end = offset + (east - west)//2
        counts.update(data[offset:end])
        for (x, row), code in controls.items():
            if row == y:
                b = data[offset + (x - west)//2]
                if (b >> (4 * (x % 2))) & 15 != code:
                    raise ValueError("Misplaced LAC1 control")
        offset = end
    samples = [0] * 16
    for pair, count in counts.items():
        samples[pair & 15] += count
        samples[pair >> 4] += count
    if offset != SIZE or tuple(samples) != COUNTS:
        raise ValueError("Missing or unexpected material")
    return samples


def grid(data):
    import numpy as np

    result = np.zeros((3125, 2750), np.uint8)
    offset = 64
    for y, west, east in rows():
        count = (east - west)//2
        row = np.frombuffer(data, dtype=np.uint8, count=count, offset=offset)
        result[y, west:east:2] = row & 15
        result[y, west+1:east:2] = row >> 4
        offset += count
    return result


def registration(codes, packs):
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
    for item, key in ((lab.CITY, "la-buildings.bin"), (lab.PARK, "la-echo-buildings.bin")):
        data = lab.verified(packs / key, item)
        for group in lab.decode(data, item):
            shape = floorplan(group[0][-1])
            west, south, east, north = shape.bounds
            x0 = max(0, int((west + 3500)//2))
            x1 = min(2750, int((east + 3500)//2) + 1)
            y0 = max(0, int((south + 2000)//2))
            y1 = min(3125, int((north + 2000)//2) + 1)
            if x1 <= x0 or y1 <= y0:
                continue
            y, x = np.ogrid[y0:y1, x0:x1]
            e, n = x*2 - 3499, y*2 - 1999
            inside = sh.contains_xy(shape, e, n)
            interior[y0:y1, x0:x1] |= inside
            edge[y0:y1, x0:x1] |= ~inside & sh.intersects_xy(shape, e, n)
    roof = codes == 1
    surveyed = codes > 0
    edge &= ~interior & surveyed
    if ((roof != interior) & ~edge & surveyed).any():
        raise ValueError("LAC1 and LAB1 footprint centers disagree")
    stats = int((interior & surveyed).sum()), int(edge.sum()), int((edge & roof).sum())
    if stats != (1893202, 746, 371):
        raise ValueError("Unexpected footprint or edge count")
    print("Interior, exact boundary, boundary kept", *stats)


def holdout(codes, folder, packs):
    import numpy as np
    from scipy.ndimage import binary_dilation
    if __package__:
        from . import la_cover_sources as source
    else:
        import la_cover_sources as source

    heights, water, low = source.terrain(folder)
    roof = source.roofs(packs)
    if not np.array_equal(roof & (codes != 0), codes == 1):
        raise ValueError("Coverage is inconsistent with the footprint mask")
    r, g, b, n = source.bands(folder).astype(np.int16).transpose(2, 0, 1)
    leaf = ((n - r)*100 >= 16*(n + r)) & (n >= 95) & (g + 5 >= r) & (g + 7 > b)
    y, x = np.ogrid[:3125, :2750]
    kept = ((137*x ^ 53*y) % 5 == 0) & ~binary_dilation(roof, iterations=2)
    high = (heights >= 250) & (heights <= 2750)
    short = ((heights < 100) & low) | ((heights > -50) & (heights < 90))
    for name, test, expected in (("Elevated", high, (33950, 19584, 3019, 11347)),
                                 ("Low", short, (14876, 4324, 5177, 5375))):
        sample = codes[kept & leaf & test]
        stats = len(sample), int((sample >= 12).sum()), int((sample <= 10).sum()), int((sample == 11).sum())
        if stats != expected or np.any((sample < 9) | (sample > 13)):
            raise ValueError("Unexpected withheld vegetation counts")
        print(name, "total, elevated, low, ambiguous", *stats)
    wet = codes[kept & water]
    if len(wet) != 368 or int((wet == 14).sum()) != 230:
        raise ValueError("Unexpected withheld water counts")
    print("Water matches", int((wet == 14).sum()), "of", len(wet))


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("pack", type=Path)
    parser.add_argument("--packs", type=Path, help="Check both LAB1 surveys against roof cells")
    parser.add_argument("--sources", type=Path, help="Also check held-out observations offline")
    args = parser.parse_args()
    if args.sources and not args.packs:
        parser.error("--sources requires --packs")
    raw = read(args.pack)
    print("Verified LAC1 samples", sum(check(raw)))
    if args.packs:
        codes = grid(raw)
        registration(codes, args.packs)
        if args.sources:
            holdout(codes, args.sources, args.packs)


if __name__ == "__main__":
    main()
