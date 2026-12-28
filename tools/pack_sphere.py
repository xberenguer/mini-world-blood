"""Pack reviewed 64 × 58 RGB8 data. No downloading or automatic approval."""
import argparse
import hashlib
import json
import os
from pathlib import Path
import struct
import tempfile

FRAME = 64 * 58 * 3
LIMIT = 32 * 1024 * 1024
MASK = [3 * (64 * y + x) for y in range(58) for x in range(64)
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


def pack(manifest):
    items = json.loads(manifest.read_text(encoding="utf-8"))
    if not 1 <= len(items) <= 512:
        raise ValueError("Expected 1–512 entries")
    directory = bytearray(struct.pack("<4sI", b"LED2", len(items)))
    data = bytearray()
    last = 0
    for item in sorted(items, key=lambda row: row["id"]):
        key = item["id"]
        if not (last < key <= 0xFFFFFFFF and item.get("verified") is True
                and item.get("source") and item.get("title")):
            raise ValueError(f"Missing verification, attribution or unique ID for {key}")
        last = key
        path = manifest.parent / item["file"]
        size = path.stat().st_size
        count, remainder = divmod(size, FRAME)
        if remainder or not 1 <= count <= 480 or item["fps"] != (8 if count > 1 else 0):
            raise ValueError(f"Invalid frame count or rate for {key}")
        if 12 + 8 * len(items) + len(data) + count * (FRAME + 3) > LIMIT:
            raise ValueError("Pack exceeds 32 MiB")
        raw = path.read_bytes()
        if len(raw) != size or hashlib.sha256(raw).hexdigest() != item["sha256"]:
            raise ValueError(f"Unreviewed pixels for {key}")
        directory += struct.pack("<II", key, count)
        for start in range(0, size, FRAME):
            frame = raw[start:start + FRAME]
            data.extend(sum(frame[i + c] for i in MASK) // len(MASK) for c in range(3))
            data.extend(frame)
    directory.extend(data)
    directory.extend(struct.pack("<I", crc32c(directory)))
    return directory


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("manifest", type=Path)
    parser.add_argument("output", type=Path)
    args = parser.parse_args()
    payload = pack(args.manifest)
    with tempfile.NamedTemporaryFile(dir=args.output.parent, delete=False) as stream:
        temp = Path(stream.name)
        stream.write(payload)
    try:
        os.replace(temp, args.output)
    finally:
        temp.unlink(missing_ok=True)
    print(len(payload), "bytes", hashlib.sha256(payload).hexdigest())


if __name__ == "__main__":
    main()
