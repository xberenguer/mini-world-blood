"""Keep original city lighting identical before and after loading the regional atlas.

Only byte four of each 24-byte seasonal record drives house lighting.
Retain the last interpolation neighbor on each edge. Ground spans up to
48 samples outside the original city can still cast a shadow inside it.
Store their positions, widths and heights in a separate shadow-only index.
"""
from argparse import ArgumentParser
from hashlib import sha256
from pathlib import Path
from struct import pack, unpack_from

if __package__:
    from .export import HOMES, INFILL
else:
    from export import HOMES, INFILL

ORIGINAL = "a1f275092d81eeba4eaebae8394063639a2d0042b56cfaab8c1658aa6d467e84"
SEASON = "0a6172df74983a69ff90f17c754d03903e6d4cb19c19f2f4e1f0433745dce321"
LEFT, TOP, WIDTH, HEIGHT = 198, 142, 176, 77
COUNT = WIDTH * HEIGHT
X0, Y0, X1, Y1 = -6243, -1664, 4893, 3200
REACH = 48
START = 43044


def night_samples(season):
    if len(season) != 24 * 513 * 337 or sha256(season).hexdigest() != SEASON:
        raise ValueError("Use the matching season.bin")
    return bytes(season[4 + 24 * (513 * y + x)]
                 for y in range(TOP, TOP + HEIGHT)
                 for x in range(LEFT, LEFT + WIDTH))


def reaches(x, y, w):
    inside = x < X1 and x + w > X0 and Y0 <= y < Y1
    return (not inside and x + w > X0 - REACH and x < X1 + REACH and
            Y0 - REACH <= y < Y1 + REACH)


def shadow_rows(lots, infill):
    sources = []
    for binary, (name, size, digest) in ((lots, HOMES), (infill, INFILL)):
        if len(binary) != size or sha256(binary).hexdigest() != digest:
            raise ValueError(f"Use the matching {name}")
        sources.append((binary, unpack_from("<10753I", binary, 32)))
    directory = [0]
    body = bytearray()
    samples = 0
    for i in range(128 * 84):
        px, py = 256 * (i % 128) - 18944, 256 * (i // 128) - 10752
        spans = []
        # A source span can extend 199 samples beyond its origin tile.
        if (px + 455 > X0 - REACH and px < X1 + REACH and
                py + 256 > Y0 - REACH and py < Y1 + REACH):
            for binary, offsets in sources:
                for j in range(offsets[i], offsets[i + 1]):
                    u, v, w, _, h = unpack_from("<5B", binary, START + 8 * j)
                    if reaches(px + u, py + v, w):
                        spans.append((v, u, w, h))
        for v, u, w, h in sorted(spans):
            samples += w
            body.extend((u, v, w, 0, h, 0, 0, 1))
        directory.append(len(body) // 8)
    header = pack("<4s7I", b"VSC1", 128, 84, 0, directory[-1], samples, 256, 8)
    return header + pack("<10753I", *directory) + body


def bundle(inside, season, lots, infill):
    if len(inside) < START or unpack_from("<4sII", inside) != (b"VIB1", 128, 84):
        raise ValueError("Expected the verified VIB1 survey")
    if len(inside) != START + 8 * unpack_from("<I", inside, 16)[0]:
        raise ValueError("Unexpected VIB1 length")
    if sha256(inside).hexdigest() != ORIGINAL:
        raise ValueError("Use the checked original building edition")
    return inside + night_samples(season) + shadow_rows(lots, infill)


if __name__ == "__main__":
    parser = ArgumentParser(description=__doc__)
    parser.add_argument("inside", type=Path)
    parser.add_argument("season", type=Path)
    parser.add_argument("output", type=Path)
    parser.add_argument("--lots", type=Path, required=True)
    parser.add_argument("--infill", type=Path, required=True)
    args = parser.parse_args()
    if args.output.resolve().is_relative_to(Path(__file__).resolve().parents[2]):
        parser.error("Choose a new output outside the checkout")
    raw = bundle(args.inside.read_bytes(), args.season.read_bytes(),
                 args.lots.read_bytes(), args.infill.read_bytes())
    with args.output.open("xb") as out:
        out.write(raw)
    print(len(raw), sha256(raw).hexdigest())
