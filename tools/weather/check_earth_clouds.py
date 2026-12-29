"""Check Earth cloud registration, timestamps, codes and pinned replays without network access."""
import argparse
import hashlib
from pathlib import Path
import struct

if __package__:
    from .check_mojave_observation import checksum
else:
    from check_mojave_observation import checksum


PINS = {
    (1707170160, 0): ("ba00188e93f7dde36a55f734ba90d846f046474872821177a551c7c98904f120",
                      "9ddc49b6225d2c3767bc76cadbacff64fda14645f27bcff8d740503a929c481b"),
    (1707774960, 0): ("d5265553ea6e3b50901d6e1f94818b49cd64203c8e0d2ba1a932d86164109791",
                      "698c71b9107a1f050e94df0ec15e97b6f80f0354d61c4d3c46993f7c49730deb"),
    (1798543282, 1): ("c5d37d8bc567ce278647c486acdb5a969df1ae876be3d630c03a7165bb639d4d",
                      "13aae852889d64e627f469092f08c6c202228d2864523d59449b19523c3e5ce7"),
}


def verify(data):
    if len(data) not in (1038308, 61508) or checksum(data[:-4]) != int.from_bytes(data[-4:], "little"):
        raise ValueError("Bad Earth cloud size or CRC32C")
    header = struct.unpack_from("<4s15I", data)
    when, begin, end, ref, arrived, mode = header[8:14]
    if mode > 1 or not begin <= when < end or not 0 < ref <= arrived <= when:
        raise ValueError("Bad Earth cloud interval or publication time")
    body = data[64:-4]
    model = header[0] == b"ECL1"
    if model:
        if (header[:8] != (b"ECL1", len(data), 4326, 1440, 721, 4, 1, 1) or header[14:] != (0, 0)
                or len(body) != 1440*721 or max(body) > 100
                or len(set(body[:1440])) != 1 or len(set(body[-1440:])) != 1
                or ref % 21600 or begin % 3600 or not 0 <= begin-ref <= 11*3600 or end-begin != 3600):
            raise ValueError("Inconsistent model registration, cycle or pole")
    else:
        if (header[:8] != (b"ECM1", len(data), 4326, 384, 160, 4, 1, 18) or header[14:] != (1420, 144)
                or len(body) != 384*160 or min(body) > 100 or any(100 < x < 255 for x in body)
                or not 0 < begin-ref <= 300 or arrived < begin or end-begin != 1201):
            raise ValueError("Inconsistent satellite grid, values or scan")
    digest = hashlib.sha256(data).hexdigest()
    if (when, mode) in PINS and digest != PINS[when, mode][int(not model)]:
        raise ValueError("Unexpected Earth cloud replay")
    return header[0], when, mode, len(body)-body.count(255), digest


def check_pair(model, mask=None):
    first = verify(model)
    if first[0] != b"ECL1":
        raise ValueError("Expected ECL1 first")
    if mask is None:
        return first,
    second = verify(mask)
    if second[0] != b"ECM1" or second[1:3] != first[1:3]:
        raise ValueError("ECM1 and ECL1 must share a request and mode")
    return first, second


def read(path):
    with path.open("rb") as file:
        return file.read(1038309)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("model", type=Path)
    parser.add_argument("mask", nargs="?", type=Path)
    args = parser.parse_args()
    for result in check_pair(read(args.model), read(args.mask) if args.mask else None):
        print(*result)
