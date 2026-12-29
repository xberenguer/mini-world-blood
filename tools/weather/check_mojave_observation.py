"""Independently validate complete MWX1 files using only Python's standard library."""
import argparse
import hashlib
from pathlib import Path
import struct


PIN = {
    (1707170160, 0): "ae378bba50225903b2ead6be1edb2888a95b58495dbe2d34e33874e0e1815bb1",
    (1707774960, 0): "c02ed613d8ccda1326fd8b574157f3c7bf60dd270e4c148ebc355658399b8f31",
    (1798543282, 1): "88f98e43e440b981c76aa1b8f718ee0f374523f24714cc8a97bd2387a6aee9a6",
}
# Enumerate all possible 3x3 results given the central cloud decision.
FRACTIONS = [{(100*k+n//2)//n for n in range(1, 10) for k in range(c, n+c)}
             for c in (0, 1)]


def checksum(data):
    """CRC-32C via four-bit lookup, independent of the writer."""
    table = []
    for n in range(16):
        for _ in range(4):
            n = n >> 1 ^ (0x82F63B78 if n & 1 else 0)
        table.append(n)
    crc = 0xffffffff
    for b in data:
        crc ^= b
        crc = crc >> 4 ^ table[crc & 15]
        crc = crc >> 4 ^ table[crc & 15]
    return crc ^ 0xffffffff


def verify(data):
    if len(data) != 983172 or checksum(data[:-4]) != int.from_bytes(data[-4:], "little"):
        raise ValueError("Bad MWX1 size or CRC32C")
    header = struct.unpack_from("<4s31I", data)
    at, mask, mode = header[9:12]
    if (header[:9] != (b"MWX1", 983172, 32611, 320000, 4032000, 384, 320, 1000, 8)
            or not at or not 0 < mask < 32 or mode > 1 or header[12:16] != (600, 1200, 18, 0)
            or header[31] != 0):
        raise ValueError("Unexpected MWX1 registration")
    counts = [0]*5
    for row in struct.iter_unpack("<HBBHBB", memoryview(data)[128:-4]):
        rain, echo, fraction, depth, height, flags = row
        valid = (rain != 65535, echo != 255, fraction != 255, depth != 65535, height != 255)
        center = flags >> 5
        if (flags & 128 or (not valid[2] and center)
                or (valid[2] and fraction not in FRACTIONS[center >= 2])
                or ((valid[3] or valid[4]) and center < 2)
                or (valid[3] and not 50 <= depth <= 5000) or (valid[4] and height > 200)):
            raise ValueError("Invalid MWX1 cloud observation")
        for i, present in enumerate(valid):
            if bool(flags & (1 << i)) != present:
                raise ValueError("MWX1 value disagrees with its validity flag")
            counts[i] += present
    for i, count in enumerate(counts):
        observed, arrival = header[16+i], header[21+i]
        if bool(mask & (1 << i)) != bool(count) or count != header[26+i]:
            raise ValueError("Incorrect MWX1 coverage")
        if not count and (observed or arrival):
            raise ValueError("Times for missing MWX1 product")
        if count and (not 0 < observed <= arrival or (mode and arrival > at)
                      or not 0 <= at-observed <= (600 if i < 2 else 1200)
                      or (i > 2 and observed != header[18])):
            raise ValueError("MWX1 product outside its time window")
    digest = hashlib.sha256(data).hexdigest()
    if digest != PIN.get((at, mode), digest):
        raise ValueError("MWX1 replay differs from the pinned event")
    return at, counts, digest


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("files", nargs="+", type=Path)
    for path in parser.parse_args().files:
        with path.open("rb") as file:
            data = file.read(983173)
        print(path.name, *verify(data))


if __name__ == "__main__":
    main()
