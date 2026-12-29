"""Losslessly transpose the pinned 3DEP survey for a smaller Pages download.

The native file and the existing release stay byte-for-byte identical.
Use only in the private staging directory after gallery generation.
"""

import argparse
import gzip
import hashlib
import os
from pathlib import Path
import re
import tempfile

from export import SURVEY
from stage import regular, site_revision

NAME, SIZE, DIGEST = next(item for item in SURVEY if item[0] == "ridge.bin")
WIDTH = 8195
BLOCK = WIDTH * 24 * 4
ARCHIVE = "ridge-d2.bin.gz"
FLAG = 'data-relief="d2"'


def encode(raw):
    """The first row starts each plane. Following rows predict from the north.

    The lower height byte also differences adjacent residuals so a constant
    slope leaves zeros. Every operation wraps around in one byte.
    """
    if not raw or len(raw) % 4 or len(raw) > BLOCK:
        raise ValueError("Bad relief block")
    out = bytearray()
    for axis in range(4):
        lane = raw[axis::4]
        vertical = bytes((v - u) & 255 for v, u in zip(lane[WIDTH:], lane))
        first = lane[:WIDTH]
        if axis == 0:
            first += vertical
        out.extend((v - u) & 255 for v, u in zip(first, b"\0" + first))
        if axis != 0:
            out.extend(vertical)
    return out


def decode(packed):
    if not packed or len(packed) % 4 or len(packed) > BLOCK:
        raise ValueError("Bad packed block")
    n = len(packed) // 4
    raw = bytearray(len(packed))
    for axis in range(4):
        value = 0
        lane = bytearray(n)
        for i, delta in enumerate(packed[n*axis:n*(axis+1)]):
            if i < WIDTH:
                value = (value + delta) & 255
                lane[i] = value
            else:
                value = (value + delta) & 255 if axis == 0 else delta
                lane[i] = (lane[i-WIDTH] + value) & 255
        raw[axis::4] = lane
    return raw


def transcode(src, dst, change, size, digest):
    remaining = size
    result = hashlib.sha256()
    while remaining:
        n = min(BLOCK, remaining)
        block = src.read(n)
        if len(block) != n:
            raise ValueError("Short relief file")
        value = change(block)
        result.update(block if dst else value)
        if dst:
            dst.write(value)
        remaining -= n
    # Force EOF and gzip trailer validation, including concatenated members.
    if src.read(1) or result.hexdigest() != digest:
        raise ValueError("Unregistered relief bytes")


def rewrite(html, old_bytes, new_bytes):
    pattern = r'(<p id="region-size">[^<]*<strong>)(\d+)( MB</strong>)'
    match = re.search(pattern, html)
    if not match or len(re.findall(pattern, html)) != 1 or new_bytes >= old_bytes:
        raise ValueError("Unexpected size statement or no reduction")
    # Round the upper bound up. The original statement rounds up too.
    mb = (int(match[2]) * 1000000 - old_bytes + new_bytes + 999999) // 1000000
    if mb <= 0 or 'data-relief=' in html or html.count('data-region="20261228c"') != 1:
        raise ValueError("Need an unpacked regional release")
    html = html[:match.start(2)] + str(mb) + html[match.end(2):]
    return html.replace('data-region="20261228c"', 'data-region="20261228c" ' + FLAG)


def repack(folder):
    old = regular(folder / (NAME + ".gz"))
    new = folder / ARCHIVE
    index = regular(folder / "index.html")
    doc = index.read_text()
    if (f"build={site_revision(folder)}" not in doc or
            ARCHIVE[:-3] not in regular(folder / "worker.js").read_text() or
            "dataset.relief" not in regular(folder / "view.js").read_text()):
        raise ValueError("Rebuild the matching worker and viewer before packing")
    if new.exists() or new.is_symlink():
        raise FileExistsError(new)
    with tempfile.TemporaryDirectory(dir=folder) as root:
        data = Path(root) / "encoded.gz"
        with gzip.open(old, "rb") as src, data.open("xb") as out:
            with gzip.GzipFile(fileobj=out, mode="wb", filename="", mtime=0,
                               compresslevel=6) as dst:
                transcode(src, dst, encode, SIZE, DIGEST)
        with gzip.open(data, "rb") as src:
            transcode(src, None, decode, SIZE, DIGEST)
        a, b = old.stat().st_size, data.stat().st_size
        page = Path(root) / "page"
        page.write_text(rewrite(doc, a, b))
        os.link(data, new)
        os.replace(page, index)
        old.unlink()
        print(f"Verified {SIZE:,} decoded bytes. Saved {a-b:,} bytes on the wire.")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("site", type=Path)
    repack(parser.parse_args().site)
