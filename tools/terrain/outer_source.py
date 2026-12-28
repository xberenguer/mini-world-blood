"""Read the Nevada subset of Overture Buildings, December 2026.

No region-wide cloud credentials, names, addresses or id columns. Verify
every public range before exposing numerical attributes to the converter.
The source index and data remain outside the checkout.
"""
import argparse
import hashlib
import io
import os
from pathlib import Path
import struct
import tempfile
import urllib.request

import pyarrow as pa
import pyarrow.parquet as pq

RELEASE = "2026-12-16.0"
BASE = ("https://overturemaps-us-west-2.s3.us-west-2.amazonaws.com/release/"
        + RELEASE + "/theme=buildings/type=building/part-")
PARTS = {
    "00036": ("1f99e543-4bb3-586e-905b-905924ccacc8", 631303903, (223, 245)),
    "00038": ("7a445638-d2fc-5f80-b95e-0a3551124762", 707150498, tuple(range(40))),
}
COLUMNS = ["geometry", "sources", "height", "min_height", "num_floors",
           "has_parts", "is_underground", "subtype", "class", "roof_shape", "roof_color"]


def regions():
    """Pinned range directory, including each file's complete Parquet metadata."""
    pins = {}
    for line in Path(__file__).with_name("outer_buildings.txt").read_text().splitlines():
        if line.startswith("#") or not line:
            continue
        part, index, start, length, digest = line.split()
        key = (part, index)
        at, n = int(start), int(length)
        if (part not in PARTS or key in pins or not 0 < n <= 6 << 20
                or at < 4 or at+n > PARTS[part][1] or len(digest) != 64):
            raise ValueError(f"Invalid row in building inventory: {key}")
        pins[key] = at, n, digest
    expected = {(part, str(i)) for part, (_, _, ids) in PARTS.items()
                for i in ("tail", "meta", *ids)}
    if set(pins) != expected:
        raise ValueError("Incomplete Overture inventory")
    return pins


def verified(buf, spec):
    if len(buf) != spec[1] or hashlib.sha256(buf).hexdigest() != spec[2]:
        raise ValueError("Unexpected Overture block")
    return buf


def block(folder, part, spec, fetch=False):
    start, n, _ = spec
    suffix, size, _ = PARTS[part]
    path = folder/f"{part}-{start}+{n}"
    if path.is_symlink():
        raise ValueError("Expected regular byte ranges")
    if path.exists() or not fetch:
        if not path.is_file() or path.stat().st_size != n:
            raise ValueError(f"Check {path.name}. Run outer_source.py to prepare this edition.")
        return verified(path.read_bytes(), spec)
    url = f"{BASE}{part}-{suffix}-c000.zstd.parquet"
    req = urllib.request.Request(url, headers={
        "User-Agent": "LiveVegasMap/1.0 (numeric GIS validation)",
        "Range": f"bytes={start}-{start+n-1}"})
    with urllib.request.urlopen(req, timeout=35) as res:
        if res.status != 206 or res.headers.get("Content-Range") != f"bytes {start}-{start+n-1}/{size}":
            raise ValueError("Expected an exact partial Overture response")
        data = verified(res.read(n+1), spec)
    with tempfile.NamedTemporaryFile(dir=folder, delete=False) as tmp:
        tmp.write(data)
    try:
        os.link(tmp.name, path)
    finally:
        Path(tmp.name).unlink()
    return data


class Section(io.RawIOBase):
    """A seekable view of exactly one set of Parquet column chunks."""

    def __init__(self, size, start, payload):
        self.size = size
        self.start = start
        self.data = payload
        self.position = 0

    def seekable(self):
        return True

    def readable(self):
        return True

    def seek(self, pos, whence=0):
        self.position = {0: 0, 1: self.position, 2: self.size}[whence]+pos
        return self.position

    def tell(self):
        return self.position

    def read(self, length=-1):
        i = self.position-self.start
        if i < 0 or length < 0 or i+length > len(self.data):
            raise OSError("Read outside the verified Overture columns")
        self.position += length
        return self.data[i:i+length]


def groups(folder):
    pins = regions()
    for part, (_, size, selected) in PARTS.items():
        tail = block(folder, part, pins[part, "tail"])
        header = block(folder, part, pins[part, "meta"])
        if tail != struct.pack("<I4s", len(header), b"PAR1"):
            raise ValueError("Bad Overture footer")
        metadata = pq.read_metadata(pa.BufferReader(b"PAR1"+header+tail))
        for i in selected:
            spec = pins[part, str(i)]
            with Section(size, spec[0], block(folder, part, spec)) as reader:
                table = pq.ParquetFile(reader, metadata=metadata, pre_buffer=False)
                yield table.read_row_group(i, columns=COLUMNS, use_threads=False)


def fetch(folder):
    if folder.resolve().is_relative_to(Path(__file__).resolve().parents[2]):
        raise ValueError("Keep the data cache outside this checkout")
    folder.mkdir(exist_ok=True, parents=True)
    count = 0
    for (part, _), spec in regions().items():
        count += len(block(folder, part, spec, fetch=True))
    print(f"{count:,} bytes verified for {RELEASE}")


if __name__ == "__main__":
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("folder", type=Path, help="Private cache directory outside this checkout")
    fetch(p.parse_args().folder)
