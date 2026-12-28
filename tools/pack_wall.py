"""Pack one reviewed, registered RGB24 tower recording as a motion-only RWM1 file."""
import argparse
import hashlib
import json
import os
from pathlib import Path
import re
import struct
import tempfile
from urllib.parse import urlsplit

from pack_sphere import HZ, crc32c, period

FACES = {"west": (1, 23), "east": (2, 2)}
HEADER = struct.Struct("<4sIII")
LIMIT = 32 * 1024 * 1024
WEST_VISIBLE = tuple(3 * (23 * row + col) for row in range(25) for col in range(23)
                     if not (col % 4 < 2 and row % 3 == 1))


def pack(manifest):
    item = json.loads(manifest.read_text(encoding="utf-8"))
    if not isinstance(item, dict) or item.get("face") not in ("west", "east"):
        raise ValueError("Expected one west or east recording")
    if not all(item.get(k) is True for k in ("verified", "motion_reviewed", "complete")):
        raise ValueError("Expected a complete, verified, motion-reviewed recording")
    for field in ("title", "source", "file", "sha256"):
        if not isinstance(item.get(field), str) or not item[field].strip():
            raise ValueError(f"Missing or invalid {field}")
    source = urlsplit(item["source"])
    if source.scheme not in ("http", "https") or not source.hostname or re.search(r"\s", item["source"]):
        raise ValueError("Expected an HTTP(S) source URL")
    if not re.fullmatch(r"[0-9a-fA-F]{64}", item["sha256"]):
        raise ValueError("Expected a SHA-256 hex digest")
    rate = item.get("fps")
    if isinstance(rate, str) and not re.fullmatch(r"[0-9]+(?:/[0-9]+)?", rate):
        raise ValueError("Expected integer or exact fractional fps")
    ticks = period(rate)

    relative = Path(item["file"])
    root = manifest.parent.resolve()
    if relative.is_absolute() or ".." in relative.parts:
        raise ValueError("Expected a relative recording path under the manifest directory")
    path = (root / relative).resolve()
    if not path.is_relative_to(root) or not path.is_file():
        raise ValueError("Expected a local recording under the manifest directory")
    face_id, width = FACES[item["face"]]
    stride = width * 25 * 3
    size = path.stat().st_size
    if HEADER.size + size + 4 > LIMIT:
        raise ValueError("Pack exceeds 32 MiB")
    count, remainder = divmod(size, stride)
    if remainder or count * ticks < HZ:
        raise ValueError("Expected at least one second of complete RGB24 frames")

    data = bytearray(HEADER.pack(b"RWM1", face_id, count, ticks))
    digest = hashlib.sha256()
    prior = None
    held = 0
    with path.open("rb") as stream:
        for i in range(count):
            frame = stream.read(stride)
            if len(frame) != stride:
                raise ValueError("Truncated recording")
            digest.update(frame)
            changed = frame != prior
            if changed and prior is not None and face_id == 1:
                changed = any(frame[p:p+3] != prior[p:p+3] for p in WEST_VISIBLE)
            held = ticks if changed else held + ticks
            if held >= HZ:
                raise ValueError(f"Frozen visible pixels at frame {i}")
            data.extend(frame)
            prior = frame
        if stream.read(1) or digest.hexdigest() != item["sha256"].lower():
            raise ValueError("Recording differs from reviewed SHA-256")
    data.extend(struct.pack("<I", crc32c(data)))
    return data


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("manifest", type=Path)
    parser.add_argument("output", type=Path)
    args = parser.parse_args()
    try:
        payload = pack(args.manifest)
        stream = tempfile.NamedTemporaryFile(dir=args.output.parent, delete=False)
        temp = Path(stream.name)
        try:
            with stream:
                stream.write(payload)
            os.replace(temp, args.output)
        finally:
            temp.unlink(missing_ok=True)
    except (OSError, ValueError) as exc:
        parser.error(str(exc))
    print(len(payload), "bytes", hashlib.sha256(payload).hexdigest())


if __name__ == "__main__":
    main()
