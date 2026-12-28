"""Build VXD1, the optional numeric regional lighting and pavement supplement.

Pass a matching Nevada map, the verified eight regional packs with updated
buildings, an outer_survey.py folder and the pinned municipal observation
folder used by lamp_source.py. No network or personal data is involved.
Derived database © OpenStreetMap contributors, ODbL 1.0.
"""

import argparse
import hashlib
from pathlib import Path
from struct import Struct

from outer_joins import run
from outer_lights import select
from rim_lights import LEFT, SIDE, STAMP, TOP, UNIT, VRD, VST, Q, crc32c, require

COLS, ROWS = 128, 84
CELLS = COLS * ROWS
HEADER = Struct("<4s15I")
PAIR = Struct("<3H")
SHORT = Struct("<H")
WORD = Struct("<I")
POLES = (64 + 2 * (CELLS + 1) + 3) & ~3
NUM, MASTS, JOINS = 300, 213, 67
TABLE = POLES + 4 * NUM
END = (TABLE + 6 * JOINS + 3) & ~3
SIZE = END + 4
HEADER_ROW = (
    b"VXD1",
    STAMP,
    VRD,
    VST,
    0x13DC4133,
    0x768290AC,
    COLS,
    ROWS,
    SIDE,
    Q,
    NUM,
    MASTS,
    JOINS,
    POLES,
    TABLE,
    END,
)
SHA = "f87797b44e6cfedf0f73fb472ea114b23e31ba94f157a3e767196ffdf370db20"


def encode(points, joins):
    require(len(points) == NUM and len(joins) == JOINS, "Different survey counts")
    buckets = [[] for _ in range(CELLS)]
    for x, y, mast in points:
        i, dx = divmod(x - LEFT * Q, UNIT)
        j, dy = divmod(y - TOP * Q, UNIT)
        require(0 <= i < COLS and 0 <= j < ROWS and mast in (0, 1), "Invalid position")
        buckets[j * COLS + i].append((dx + dy * UNIT, mast))
    raw = bytearray(SIZE)
    HEADER.pack_into(raw, 0, *HEADER_ROW)
    n = 0
    for i, bucket in enumerate(buckets):
        SHORT.pack_into(raw, 64 + i * 2, n)
        for p, kind in sorted(bucket):
            WORD.pack_into(raw, POLES + 4 * n, p | (kind << 28))
            n += 1
    SHORT.pack_into(raw, 64 + 2 * CELLS, n)
    for i, entry in enumerate(joins):
        PAIR.pack_into(raw, TABLE + 6 * i, *entry)
    WORD.pack_into(raw, END, crc32c(raw[:END]))
    validate(raw)
    return bytes(raw)


def validate(raw):
    require(len(raw) == SIZE and HEADER.unpack_from(raw) == HEADER_ROW, "Invalid detail header")
    require(WORD.unpack_from(raw, END)[0] == crc32c(raw[:END]), "Invalid detail checksum")
    n = 0
    masts = 0
    require(
        SHORT.unpack_from(raw, 64)[0] == 0
        and not any(raw[POLES - 2 : POLES])
        and not any(raw[TABLE + JOINS * 6 : END]),
        "Invalid padding",
    )
    for i in range(CELLS):
        bound = SHORT.unpack_from(raw, 66 + 2 * i)[0]
        require(n <= bound <= NUM, "Invalid directory")
        prior = -1
        for j in range(n, bound):
            entry = WORD.unpack_from(raw, POLES + 4 * j)[0]
            location = entry & 0xFFFFFFF
            require(entry < 1 << 29 and location > prior, "Unknown or duplicate lamp")
            prior = location
            masts += entry >> 28
        n = bound
    require(n == NUM and masts == MASTS, "Inconsistent totals")
    last = (-1, -1)
    seen = set()
    for section, a, b in PAIR.iter_unpack(raw[TABLE : TABLE + JOINS * 6]):
        require(
            (section, a) > last and section < CELLS and max(a, b) < 1024 and a != b and a + 1 != b,
            "Unordered or invalid road references",
        )
        if section != last[0]:
            seen.clear()
        require(len(seen) < 4 and a not in seen and b not in seen, "Reused road")
        seen.update((a, b))
        last = (section, a)
    require(hashlib.sha256(raw).hexdigest() == SHA, "Unreviewed detail edition")


def build(pbf, region, survey, lights):
    joins, *_ = run(region, survey)
    points = select(pbf, region, survey, lights)
    return encode(points, joins)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    for name in ("pbf", "region", "survey", "lights", "out"):
        parser.add_argument(name, type=Path)
    parser.add_argument("--check", action="store_true", help="rebuild and compare without writing")
    args = parser.parse_args()
    data = build(args.pbf, args.region, args.survey, args.lights)
    if args.check:
        with args.out.open("rb") as stream:
            require(stream.read(SIZE + 1) == data, "Different output")
    else:
        with args.out.open("xb") as stream:
            stream.write(data)
    print(f"{NUM} lights including {MASTS} high masts, {JOINS} road pairs, {SIZE} bytes")
    print(f"CRC32C {crc32c(data[:END]):08x}, SHA-256 {hashlib.sha256(data).hexdigest()}")


if __name__ == "__main__":
    main()
