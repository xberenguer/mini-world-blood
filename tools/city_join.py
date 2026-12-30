"""Reproduce the optional ULJ1 survey-light deltas within the four Strip joins.

Uses the same controlled pair of Blood emissions as city_night.py. No
source illustration, exposure from a desktop or camera-specific input.
"""

from argparse import ArgumentParser
from hashlib import sha256
from pathlib import Path
import struct
import subprocess
from tempfile import TemporaryDirectory

import numpy as np

from canopy import STAMP, crc32c, pinned, publish, require, survey
from city_night import ANCHORS, DECK, POLES, deck_mask, reserve, sheet_mask

EMISSION = "7343378c2abde198edb994e5eaf119c0a21accbc0433c8c418884567bc3b7ff2"
DIGEST = "59b320f6779916378decc20498119dda9c8e385594e140676dc53baa60b4009d"
ROWS, COLS, PITCH = 832, 1479, 3456


def overlap(held):
    """Union of possible join_band footprints, excluding protected survey taps."""
    y, x = np.ogrid[:ROWS, :COLS]
    rim = (np.minimum(x, COLS - 1 - x) < 74) | (y < 17) | (y >= ROWS - 31)
    return rim & ~held[:ROWS, :COLS]


def encode(original, emitted, held):
    changed = original[:ROWS, :COLS] != emitted[:ROWS, :COLS]
    y, x = np.nonzero(overlap(held) & changed)
    a, b = original[y, x], emitted[y, x]
    require(np.all((a | b) < 1 << 24), "metadata in night exposure")
    records = np.stack((y * PITCH + x, a, b), axis=1).astype("<u4")
    data = struct.pack("<4s7I", b"ULJ1", STAMP, 0xa5177bc4, PITCH, COLS, ROWS, len(y), 12)
    data += records.tobytes()
    return data + struct.pack("<I", crc32c(data))


def build(neutral, deck, anchors, emission):
    south = survey(neutral, "south")
    before = np.frombuffer(south, "<u4", PITCH * 1536, 32 + 4 * PITCH * 1536)
    after = np.frombuffer(pinned(emission, before.nbytes, EMISSION), "<u4")
    mask = deck_mask(pinned(deck, 193984, DECK))
    reserve(mask, pinned(anchors, 48960, ANCHORS), keep_plate=False)
    return encode(before.reshape(-1, PITCH), after.reshape(-1, PITCH),
                  sheet_mask(mask, "south").reshape(-1, PITCH))


def main():
    parser = ArgumentParser(description=__doc__)
    for name in ("neutral", "deck", "poles", "baker", "output"):
        parser.add_argument(name, type=Path)
    args = parser.parse_args()
    require(not args.output.exists(), "refusing to replace a companion")
    pinned(args.poles, 134728, POLES)
    with TemporaryDirectory() as folder:
        work = Path(folder)
        for params in (["anchors"], ["south", "control"], ["south", args.poles.resolve()]):
            subprocess.run([args.baker.resolve(), *params], cwd=work, check=True)
        data = build(args.neutral, args.deck, work/"anchors.u32", work/"emitted.rgb")
    digest = sha256(data).hexdigest()
    require(digest == DIGEST, "unexpected ULJ1 edition")
    print("ULJ1", len(data), "CRC32C", data[-4:][::-1].hex(), "SHA256", digest)
    publish(args.output, data)


if __name__ == "__main__":
    main()
