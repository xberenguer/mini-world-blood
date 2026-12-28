"""Build a private, motion-only Sphere pack from reviewed 64 × 58 RGB8 recordings."""
import argparse
from fractions import Fraction
import hashlib
import json
import os
from pathlib import Path
import struct
import tempfile

FRAME = 64 * 58 * 3
LIMIT = 64 * 1024 * 1024
HZ = 120000
MASK = [3 * (64 * y + x) for y in range(2, 56) for x in range(4, 61)
        if (x - 32) ** 2 + (y - 30) ** 2 < 29 ** 2]


def crc32c(data):
    table = []
    for i in range(256):
        for _ in range(8):
            i = (i >> 1) ^ (0x82F63B78 if i & 1 else 0)
        table.append(i)
    crc = 0xFFFFFFFF
    for byte in data:
        crc = table[(crc ^ byte) & 255] ^ (crc >> 8)
    return crc ^ 0xFFFFFFFF


def period(rate):
    if type(rate) not in (int, str):
        raise ValueError("Use a positive integer or exact source rate such as 24000/1001")
    try:
        ticks = HZ / Fraction(rate)
    except (ValueError, ZeroDivisionError) as exc:
        raise ValueError("Invalid recording rate") from exc
    if ticks.denominator != 1 or not 2000 <= ticks <= 15000:
        raise ValueError("Rate must be exact on the 120 kHz clock and within 8–60 fps")
    return int(ticks)


def pack(manifest):
    items = json.loads(manifest.read_text(encoding="utf-8"))
    if not isinstance(items, list) or not 1 <= len(items) <= 512:
        raise ValueError("Expected 1–512 recordings")
    if any(not isinstance(item, dict) or type(item.get("id")) is not int for item in items):
        raise ValueError("Each recording requires an integer ID")
    header = 8 + 12 * len(items)
    data = bytearray(header)
    struct.pack_into("<4sI", data, 0, b"LED3", len(items))
    last = 0
    for i, item in enumerate(sorted(items, key=lambda row: row["id"])):
        key = item["id"]
        if not (last < key <= 0xFFFFFFFF and item.get("verified") is True
                and item.get("motion_reviewed") is True and item.get("source")
                and item.get("title") and item.get("file")):
            raise ValueError(f"Missing motion review, attribution or unique ID for {key}")
        last = key
        path = (manifest.parent / item["file"]).resolve()
        if not path.is_relative_to(manifest.parent.resolve()) or not path.is_file():
            raise ValueError(f"Expected a local recording under the manifest directory for {key}")
        ticks = period(item.get("fps"))
        size = path.stat().st_size
        count, remainder = divmod(size, FRAME)
        if remainder or count * ticks < HZ:
            raise ValueError(f"Expected at least one second of complete video frames for {key}")
        if len(data) + count * (FRAME + 3) + 4 > LIMIT:
            raise ValueError("Pack exceeds 64 MiB")
        struct.pack_into("<III", data, 8 + 12 * i, key, count, ticks)
        digest = hashlib.sha256()
        prior = None
        held = 0
        with path.open("rb") as stream:
            for frame_no in range(count):
                frame = stream.read(FRAME)
                if len(frame) != FRAME:
                    raise ValueError(f"Truncated recording {key}")
                digest.update(frame)
                changed = prior is None or any(
                    frame[p:p+3] != prior[p:p+3] for p in MASK
                )
                held = ticks if changed else held + ticks
                if held >= HZ:
                    raise ValueError(f"Frozen screen in {key} at frame {frame_no}")
                prior = frame
                data.extend(sum(frame[p + c] for p in MASK) // len(MASK) for c in range(3))
                data.extend(frame)
            if stream.read(1) or digest.hexdigest() != item.get("sha256"):
                raise ValueError(f"Unreviewed pixels for {key}")
    data.extend(struct.pack("<I", crc32c(data)))
    return data


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("manifest", type=Path)
    parser.add_argument("output", type=Path)
    args = parser.parse_args()
    payload = pack(args.manifest)
    stream = tempfile.NamedTemporaryFile(dir=args.output.parent, delete=False)
    temp = Path(stream.name)
    try:
        with stream:
            stream.write(payload)
        os.replace(temp, args.output)
    finally:
        temp.unlink(missing_ok=True)
    print(len(payload), "bytes", hashlib.sha256(payload).hexdigest())


if __name__ == "__main__":
    main()
