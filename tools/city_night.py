"""Build a private night-only companion from paired native Blood emissions."""
import argparse
import hashlib
from pathlib import Path
import re
import struct
import subprocess
import tempfile

import numpy as np

from canopy import (BANDS, CHECKSUMS, HEIGHT, LEFT, NAMES, PACK_SHA256, PACK_SIZE,
                    STAMP, TOP, WIDTH, crc32c, pinned, publish, require, survey)

SRC = Path(__file__).resolve().parents[1] / "src"
POLES = "98706a4d2dadbef4f80a8630c65e4807f834f0c3351a62d95d60c2e7684eb3d2"
DECK = "751a142a0690824baa2aa2050c2022349c903d258d1a7e34fb32d3e800c623f3"
EDITION = "5b764fd84d93324296b4dafbc02f3480d8562e7c3aa77a45d4416ef94bb47896"
ANCHORS = "8832ffd7d7ed333904df1317473c8a73b70c90faa7c39be949599765728347e3"
HEADER = struct.Struct("<4s15I")
ENTRY = struct.Struct("<4IQ")
PALETTE = 16384
RGB = 0xffffff


def deck_mask(data):
    """Hold all four DKS1 classes on any half-sample and all proof taps."""
    mask = np.zeros((HEIGHT, WIDTH), dtype=bool)
    rows = np.frombuffer(data, "<u4", 9729, 64)
    runs = np.frombuffer(data, "<u4", (120620 - rows.nbytes)//4, 64 + rows.nbytes)
    require(rows[0] == 0 and rows[-1] == len(runs), "deck row count")
    for y, (a, b) in enumerate(zip(rows, rows[1:])):
        last = 0
        for word in runs[a:b].tolist():
            left, end = word & 32767, (word >> 15) & 32767
            require(last <= left < end <= WIDTH*2, "deck interval")
            mask[y//2, left//2:(end+1)//2] = True
            last = end
    points = np.frombuffer(data, "<u4", 2036*7, 64+120620).reshape(-1, 7)[:, 0]
    require(np.all(points[1:] > points[:-1]) and points[-1] < 5760*HEIGHT, "deck taps")
    mask[points//5760, points%5760 + (-867-LEFT)] = True
    return mask


def hold_pins(mask, source, count):
    # Sparse paired day/night registrations from the current renderer.
    text = (SRC / (source+".blood")).read_text()
    (pins,) = re.findall(r'let pins=\[([\s0-9,i-]+)\]', text)
    xy = np.array([int(c) for c in pins.replace("i32", "").split(",")])
    require(xy.size == 2*count, source)
    mask[xy[1::2]-TOP, xy[::2]-LEFT] = True


def reserve(mask, north, *, keep_plate=True):
    """Night owners and registrations in e96db55, before and after attachment."""
    if keep_plate:
        mask[-TOP:832-TOP, -99-LEFT:1380-LEFT] = True
    for x, y, w, h in [
            (1760, 202, 122, 80), (1700, 278, 67, 60), (1842, 278, 67, 60),  # Mack
            (491, 1268, 14, 20), (390, 1176, 109, 122),  # Orleans
            (1777, 1198, 69, 58), (329, 1359, 20, 17), (415, 1308, 20, 35),  # welcome, Decatur, pub
            (65, -700, 27, 45), (-112, -1488, 39, 35), (87, -1248, 20, 22),  # alley, boneyard, mantis
            (428, -228, 58, 42), (-344, -1070, 142, 105), (284, -502, 23, 20),  # oasis, symphony, gateway
            (524, -246, 206, 161), (-532, -1359, 48, 48)]:  # LVCC, Pearson
        mask[y-TOP:y-TOP+h, x-LEFT:x-LEFT+w] = True
    for x, y in [(384, -103), (466, -285), (279, -573), (362, -75), (429, -75)]:
        mask[y-TOP-1:y-TOP+2, x-LEFT-1:x-LEFT+2] = True
    for i in range(8):  # yard_registered
        y = 786+9*i if i < 4 else 834+8*(i-4)
        for x in ((1382, 1395, 1407) if i < 4 else (1312, 1334, 1356)):
            mask[y-TOP, x-LEFT] = True
    for name, count in (("fieldtray", 20), ("hacienda", 17), ("rtc202bridgepaint", 10), ("festival", 18)):
        hold_pins(mask, name, count)
    # Exact hotel silhouettes, glass and guideway support from Blood.
    taps = np.frombuffer(north, "<u4")
    require(taps[-1] < 4224*1664, "northern anchors")
    mask[taps//4224, taps%4224 + (-867-LEFT)] = True


def sheet_mask(mask, name):
    return np.concatenate([mask[y-TOP:y-TOP+h, x-LEFT:x-LEFT+w].ravel() for x, y, w, h in BANDS[name]])


def words(buf, start, area, pitch):
    p = np.frombuffer(buf, np.uint8, area*pitch, start).reshape(area, pitch)
    return (p[:, 2].astype("<u4") << 16) | (p[:, 1].astype("<u4") << 8) | p[:, 0]


def fingerprint(values):
    h = 14695981039346656037
    for i in range(0, len(values), 65536):
        for v in values[i:i+65536].tolist():
            h = ((h ^ v)*1099511628211) & 0xffffffffffffffff
    return h


def encode(old, new):
    # Addition modulo 2^24 is reversible even at channel saturation.
    # A sorted palette covers the frequent small differences. Rarer
    # differences carry all 24 bits. Every gap is explicit, including EOF.
    at = np.flatnonzero(old != new).astype(np.int32)
    delta = (new[at] - old[at]) & RGB
    keys, counts = np.unique(delta, return_counts=True)
    order = np.lexsort((keys, -counts))[:PALETTE]
    palette = np.zeros(PALETTE, "<u4")
    palette[:len(order)] = keys[order]
    lookup = np.full(len(keys), PALETTE, np.int32)
    lookup[order] = np.arange(len(order))
    code = lookup[np.searchsorted(keys, delta)]
    gaps = np.diff(at, prepend=-1, append=len(old)).astype(np.int32)-1
    pos = np.flatnonzero(gaps).astype(np.int32)
    jumps = gaps[pos]
    indexes = np.arange(len(at), dtype=np.int32)
    indexes += np.searchsorted(pos, indexes, side="right").astype(np.int32)
    # Emit variable-length codes without a Python loop over all samples.
    tokens = np.zeros((len(at)+len(pos), 5), np.uint8)
    sizes = np.ones(len(tokens), dtype=np.int32)
    small = code < 160
    mid = (code >= 160) & (code < PALETTE)
    literal = code == PALETTE
    tokens[indexes[small], 0] = code[small]
    tokens[indexes[mid], 0] = 160 + (code[mid] >> 8)
    tokens[indexes[mid], 1] = code[mid] & 255
    sizes[indexes[mid]] = 2
    tokens[indexes[literal], 0] = 255
    for j in range(3):
        tokens[indexes[literal], j+1] = (delta[literal] >> (8*j)) & 255
    sizes[indexes[literal]] = 4
    jump_at = pos + np.arange(len(pos), dtype=np.int32)
    tokens[jump_at, 0] = 223 + np.minimum(jumps, 31)
    long = jumps >= 31
    sizes[jump_at[long]] = 5
    tokens[jump_at[long], 1:] = jumps[long].astype("<u4").view("u1").reshape(-1, 4)
    block = palette.tobytes() + tokens[np.arange(5) < sizes[:, None]].tobytes()
    return block, len(at), fingerprint(old[at])


def append(pack, index, raw, emitted, mask):
    name = NAMES[index]
    pitch = 4 if index < 2 else 3
    held = sheet_mask(mask, name)
    area = len(held)
    require(len(emitted) == area*pitch, name+" emission size")
    old = words(raw, 32+area*pitch, area, pitch)
    new = words(emitted, 0, area, pitch)
    before = np.count_nonzero(new != old)
    new[held] = old[held]
    block, count, stamp = encode(old, new)
    pack.extend(block)
    ENTRY.pack_into(pack, HEADER.size+index*ENTRY.size, len(pack), area, count, 0, stamp)
    print(name, "proposed", before, "protected", before-count, "changed", count,
          "bytes", len(block), "source", hex(stamp), flush=True)


def begin():
    raw = bytearray(HEADER.pack(b"ULN1", STAMP, WIDTH, HEIGHT, -LEFT, -TOP, *CHECKSUMS,
                                0x380fb3c6, 0xa78a5705, 0x3008752a, 5))
    raw.extend(bytes(5*ENTRY.size))
    return raw


def finish(pack):
    pack.extend(struct.pack("<I", crc32c(pack)))
    digest = hashlib.sha256(pack).hexdigest()
    require(digest == EDITION, "unexpected ULN1 edition")
    print("ULN1", len(pack), "CRC32C", pack[-4:][::-1].hex(), "SHA256", digest)


def produce(args):
    require(not args.output.exists(), "refusing to replace a companion")
    survey(args.neutral, "sun")
    pinned(args.canopy, PACK_SIZE, PACK_SHA256)
    mask = deck_mask(pinned(args.deck, 193984, DECK))
    pinned(args.poles, 134728, POLES)
    pack = begin()
    with tempfile.TemporaryDirectory() as temp:
        def run(*options):
            subprocess.run([args.baker.resolve(), *options], cwd=temp, check=True)
        run("anchors")
        reserve(mask, pinned(Path(temp)/"anchors.u32", 48960, ANCHORS))
        emission = Path(temp)/"emitted.rgb"
        for index, name in enumerate(NAMES[:5]):
            run(name, "control")
            run(name, args.poles.resolve())
            append(pack, index, survey(args.neutral, name), emission.read_bytes(), mask)
            emission.unlink()
    finish(pack)
    publish(args.output, pack)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    for arg in ("neutral", "canopy", "deck", "poles", "baker", "output"):
        parser.add_argument(arg, type=Path)
    produce(parser.parse_args())
