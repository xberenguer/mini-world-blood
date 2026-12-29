"""Check LAM1 transport and per-district material order. GIS audit optional."""
import argparse
from collections import Counter, defaultdict
import gzip
import hashlib
import io
from pathlib import Path
import struct

if __package__:
    from . import check_la_buildings as lab
else:
    import check_la_buildings as lab

SIZE = 152248
SHA = "228116ecf5ccb895a1f7d9eb68669b73ca444b37517a7792c16f36a180fa8070"
GZIP_SIZE = 94894
GZIP_SHA = "d831d8644787c187f0520de403b33e257f92fef4c6084bf125191ce370bf647e"
CRC = 0x7a089e87
EDITION = (b"LAM1", SIZE, 32611, 385288, 3768814, 20240506, 38046, 3,
           9229, 14580, 14237, lab.CITY.crc, lab.PARK.crc, lab.SOUTH.crc, 4, 2)


def verified(path):
    if (path.is_symlink() or not path.is_file() or
            path.stat().st_size not in (SIZE, GZIP_SIZE)):
        raise ValueError("Expected a registered LAM1 file")
    data = path.read_bytes()
    if len(data) == GZIP_SIZE:
        if hashlib.sha256(data).hexdigest() != GZIP_SHA:
            raise ValueError("Unregistered LAM1 transport")
        with gzip.GzipFile(fileobj=io.BytesIO(data)) as stream:
            data = stream.read(SIZE+1)
    if len(data) != SIZE or hashlib.sha256(data).hexdigest() != SHA or lab.crc32c(data) != CRC:
        raise ValueError("Unexpected LAM1 data")
    return data


def decode(data):
    if len(data) != SIZE or struct.unpack_from("<4s15I", data) != EDITION:
        raise ValueError("Unregistered LAM1 zone, inputs, order or date")
    words = struct.unpack_from("<38046I", data, 64)
    if any(word != 0 and word >> 24 < 62 for word in words):
        raise ValueError("Invalid LAM1 confidence")
    offsets = (0, 9229, 23809, 38046)
    counts = tuple(sum(map(bool, words[a:b])) for a, b in zip(offsets, offsets[1:]))
    if counts != (5732, 7743, 9203):
        raise ValueError("Missing or misplaced LAM1 observations")
    return words


def audit(words, packs, survey):
    """Verify placement and compare color to withheld 4 m blocks."""
    import numpy as np
    import shapely as sh

    if __package__:
        from . import la_registration, la_roofs
    else:
        import la_registration
        import la_roofs

    layers, observations, offsets = la_roofs.interior(packs, la_roofs.bands(survey))
    totals = Counter()
    errors = defaultdict(Counter)
    i = 0
    for district, index, group in la_roofs.bodies(packs):
        have = False
        for j, solid in enumerate(group):
            layer = layers[i]
            samples = observations[offsets[i]:offsets[i+1]]
            code = words[i]
            i += 1
            if ((layer.district, layer.building, layer.ordinal) != (district, index, j)
                    or la_roofs.material(samples, layer)[0] != code):
                raise ValueError("Layer order or color changed")
            if j+1 == len(group) and solid[0] >= 1000:
                totals["tall"] += 1
                totals["tall observed"] += bool(code)
            if not code:
                continue
            have = True
            x, y, r, g, b, n = samples.astype("i4").T
            plan = la_registration.floorplan(solid[-1])
            u, v = (x-layer.dx)*2-4749, (y-layer.dy)*2-4749
            if not sh.contains_xy(sh.buffer(plan, -1.5), u, v).all():
                raise ValueError("Roof support reaches an edge")
            lum = (r+2*g+b)//4
            usable = ((lum >= 86) & (lum < 245) & (b < r+39) & (n >= 61)
                      & ~((lum < 117) & (b >= r+5) & (n < lum-3))
                      & ~((100*(n-r) > 11*(n+r)) & (g >= r-6) & (g > b-8)))
            held = ((x//2*137 ^ y//2*53) % 5) == 0
            _, trained = la_roofs.training(samples)
            if not np.array_equal(usable & ~held, trained) or trained.sum() < 3:
                raise ValueError("Occupied holdout block or insufficient observations")
            totals["training"] += int(trained.sum())
            test = samples[usable & held, 2:5]
            if not len(test):
                continue
            chosen = np.array([(code >> 16) & 255, (code >> 8) & 255, code & 255])
            # Same seeded surface fallback used before observations are mixed.
            palette = (0xc9c5bc, 0xc9b9a8, 0xe0d5c3, 0xb6b3aa, 0xc2c0ba,
                       0xd5c5b5, 0xc7b4a4, 0xb0aca8)
            seed = solid[3]
            base = palette[seed % 8]
            plain = np.array([base >> 16, (base >> 8) & 255, base & 255]) + (seed//8) % 23 - 11
            if solid[2] & 16:
                plain = np.array([230, 223, 210])
            for label in (district, "alpha >= 174" if code >> 24 >= 174 else "alpha < 174"):
                errors[label]["held"] += len(test)
                errors[label]["observed"] += int(abs(test-chosen).sum())
                errors[label]["fallback"] += int(abs(test-plain).sum())
        totals[district] += have
    if (i != len(words) or totals != Counter(county=5432, park=7711, south=9080, tall=50,
                                             training=1145029, **{"tall observed": 38})):
        raise ValueError("Unexpected LAM1 interior support")
    print("Verified", totals)
    for label, e in sorted(errors.items()):
        print(label, e["held"], "held pixels, mean channel error",
              round(e["observed"]/(3*e["held"]), 3),
              "fallback", round(e["fallback"]/(3*e["held"]), 3))


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("path", type=Path)
    parser.add_argument("--packs", type=Path)
    parser.add_argument("--sources", type=Path)
    args = parser.parse_args()
    if (args.packs is None) != (args.sources is None):
        parser.error("--packs and --sources must be supplied together")
    words = decode(verified(args.path))
    print(args.path.name, sum(map(bool, words)), "observed of", len(words))
    if args.packs:
        audit(words, args.packs, args.sources)


if __name__ == "__main__":
    main()
