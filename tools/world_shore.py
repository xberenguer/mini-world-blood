"""Build a row-major, unstyled 2-arcminute land fraction from Natural Earth.

Use --fetch once to populate a private local cache. Subsequent builds are
offline. The only non-standard import is NumPy. See docs/world/SHORE.md.
"""
import argparse
import hashlib
import io
import os
from pathlib import Path
import struct
import tempfile
from urllib.request import Request, urlopen
from zipfile import ZipFile

import numpy as np


ROOT = "https://naturalearth.s3.amazonaws.com/10m_physical/ne_10m_"
SOURCES = {
    "land": "e547d749445eaa0964aba76738090ec88f5e63c4585122170f98c67a7ea922dc",
    "antarctic_ice_shelves_polys": "1d421d2487e2721a6e0aee8187e008c9bd8f0adbf4a5297b8503f7bf3c30b04d",
    "lakes": "0803a06f9c3cb4671d89b68c48b142aad9366ba40f665245e12a913fbc61722a",
    "lakes_europe": "c0b1f0da4dce6af3b27c49b3ed11a664d801ff3d140ca5b9814e7e85a35c1de1",
    "lakes_north_america": "96c824a2f2646ea8b16fe6711f7906ba690788a547f51e391654c8e94271ffba",
    "lakes_australia": "44c604c90ae459947b41f082973d58a7f0a1da61e9928ee89464ba7a8b00e00e",
}
# Source-specific records. The pinned land archive already includes the
# small islands. Drop its coordinate sentinel and avoid counting ten lake
# polygons twice. These are four named bays/channels, four repeats,
# a smaller polygon within Lake Chany and the overlapping 42.6N site
# covered by the European supplement. Record order is archive-pinned.
SKIP = {"land": {11}, "lakes": {274, 275, 276, 469, 470, 471, 472, 749, 934, 1007}}
WIDTH = 10800
HEIGHT = 5400
UNIT = 32768
FULL = 2*UNIT**2
MAX_ZIP = 6_200_000
SHORE_SHA = "ce5bbad7c145bce3ccf2a22c191b87182a093cb0300f1d2c19ee0b24a51b9011"


def _source(folder, key, fetch):
    path = Path(folder) / (key + ".zip")
    if path.is_symlink():
        raise ValueError(f"linked coastline source {key}")
    if path.exists():
        if not path.is_file() or path.stat().st_size > MAX_ZIP:
            raise ValueError(f"oversize coastline source {key}")
        raw = path.read_bytes()
    elif fetch:
        url = ROOT + key + ".zip"
        req = Request(url, headers={"User-Agent": "MiniWorldBlood/1 (Natural Earth geographic conversion)"})
        with urlopen(req, timeout=60) as response:
            raw = response.read(MAX_ZIP+1)
    else:
        raise FileNotFoundError(f"missing {path}, use --fetch for the public Natural Earth archives")
    if len(raw) > MAX_ZIP or hashlib.sha256(raw).hexdigest() != SOURCES[key]:
        raise ValueError(f"unexpected Natural Earth archive {key}")
    if not path.exists():
        path.parent.mkdir(parents=True, exist_ok=True)
        with path.open("xb") as target:
            target.write(raw)
    with ZipFile(io.BytesIO(raw)) as archive:
        info = archive.getinfo(f"ne_10m_{key}.shp")
        if not 100 <= info.file_size < 8_000_000:
            raise ValueError("unexpected polygon layer size")
        return archive.read(info)


def _rings(data, skip=()):
    """Read only closed 2D Polygon rings from pinned ESRI shapefiles."""
    if (len(data) < 100 or struct.unpack_from(">i", data)[0] != 9994 or
            2*struct.unpack_from(">i", data, 24)[0] != len(data) or
            struct.unpack_from("<ii", data, 28) != (1000, 5)):
        raise ValueError("invalid polygon file header")
    pos = 100
    while pos < len(data):
        if pos+52 > len(data):
            raise ValueError("truncated polygon record")
        record, words = struct.unpack_from(">ii", data, pos)
        length = 2*words
        pos += 8
        count, n = struct.unpack_from("<ii", data, pos+36)
        # Natural Earth's North America supplement has an additional
        # zero word after the coordinate array in some polygon records.
        expected = 44 + 4*count + 16*n
        padded = length == expected+4 and data[pos+expected:pos+length] == bytes(4)
        if (count <= 0 or n < 4*count or (length != expected and not padded) or
                pos+length > len(data) or struct.unpack_from("<i", data, pos)[0] != 5):
            raise ValueError("invalid polygon record")
        starts = np.frombuffer(data, "<i4", count, pos+44)
        coords = np.frombuffer(data, "<f8", 2*n, pos+44+4*count).reshape(n, 2)
        stop = np.empty(count, dtype=np.int32)
        stop[:-1], stop[-1] = starts[1:], n
        if starts[0] != 0 or (starts < 0).any() or (stop - starts < 4).any():
            raise ValueError("invalid ring offsets")
        if not np.array_equal(coords[starts], coords[stop-1]):
            raise ValueError("unclosed ring")
        if record not in skip:
            for a, b in zip(starts, stop):
                yield coords[a:b]
        pos += length


def edges(folder, fetch=False):
    """Collect signed nonhorizontal edges, with a common north-up datum."""
    chunks = []
    for key in SOURCES:
        rings = list(_rings(_source(folder, key, fetch), SKIP.get(key, ())))
        points = np.concatenate(rings)
        if not np.isfinite(points).all() or (np.abs(points) > [180.000001, 90.000001]).any():
            raise ValueError("invalid longitude or latitude")
        xy = np.rint((points + [180.0, -90.0])*[30*UNIT, -30*UNIT]).astype(np.int64)
        xy = np.clip(xy, 0, [WIDTH*UNIT, HEIGHT*UNIT])
        keep = xy[1:, 1] != xy[:-1, 1]
        keep[np.cumsum([len(x) for x in rings])[:-1]-1] = False
        a, b = xy[:-1][keep], xy[1:][keep]
        if (np.abs(a[:, 0] - b[:, 0]) > WIDTH*UNIT//2).any():
            raise ValueError("a polygon has an unsplit antimeridian edge")
        down = b[:, 1] > a[:, 1]
        # Polygon exteriors are clockwise in longitude and latitude.
        # On the north-first grid a downward edge subtracts at the right.
        sign = np.where(down, -1, 1)
        if key.startswith("lakes"):
            sign = -sign
        near = np.where(down[:, None], a, b)
        far = np.where(down[:, None], b, a)
        chunks.append(np.column_stack([near, far, sign]))
    return np.concatenate(chunks)


def _split(a, b, u, v):
    """Split [a,b] at each pixel boundary, carrying its other coordinate.

    Integer division is rounded after putting the split axis in ascending
    order. Shared boundaries give identical fragments in either direction.
    For a constant axis keep the entire original span in a single pixel.
    """
    first = a//UNIT
    count = np.maximum(1, (b-1)//UNIT - first + 1)
    ix = np.repeat(np.arange(len(a)), count)
    axis = first[ix] + np.arange(len(ix)) - np.repeat(np.cumsum(count)-count, count)
    low = np.maximum(a[ix], axis*UNIT)
    high = np.minimum(b[ix], (axis+1)*UNIT)
    total = np.maximum(1, b[ix]-a[ix])
    slope = v[ix]-u[ix]
    left = u[ix] + ((low-a[ix])*slope + total//2)//total
    right = v[ix] - ((b[ix]-high)*slope + (total-1)//2)//total
    return ix, axis, low, high, left, right


def coverage(lines, width, height, rows=96):
    """Integrate signed pixel area, keeping only one horizontal band live.

    A fragment contributes a trapezoid to its own cell and a full strip
    to every cell to its right. Two differences per fragment and a row
    prefix sum handle holes, multipart edges and tiny islands exactly on
    the fixed-point lattice. No binary mask or image resize is involved.
    """
    if rows < 1:
        raise ValueError("empty horizontal band")
    raster = np.empty((height, width), np.uint8)
    for top in range(0, height, rows):
        stop = min(top + rows, height)
        selected = (lines[:, 1] < stop*UNIT) & (lines[:, 3] > top*UNIT)
        x, y, u, v, sign = lines[selected].T
        i, row, y, v, x, u = _split(y, v, x, u)
        take = (top <= row) & (row < stop)
        row, x, y, u, v = row[take], x[take], y[take], u[take], v[take]
        sign = sign[i[take]]
        reverse = x > u
        a, b = np.where(reverse, v, y), np.where(reverse, y, v)
        j, col, left, right, start, end = _split(np.minimum(x, u), np.maximum(x, u), a, b)
        dy = (end-start)*np.where(reverse, -sign, sign)[j]
        local = left+right - 2*UNIT*col
        buf = np.zeros((stop-top, width+2), np.int64)
        at = (row[j]-top)*(width+2) + col
        np.add.at(buf.ravel(), at, dy*(2*UNIT-local))
        np.add.at(buf.ravel(), at+1, dy*local)
        np.cumsum(buf, axis=1, out=buf)
        if buf[:, -1].any():
            raise ValueError("unbalanced shoreline")
        # Intersections between independent surveys saturate at full
        # land or full water. Quantise only after all layers integrate.
        cells = buf[:, :width]
        np.clip(cells, 0, FULL, out=cells)
        cells *= 255
        cells += FULL//2
        cells //= FULL
        raster[top:stop] = cells
    return raster


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--source", type=Path, required=True)
    p.add_argument("--output", type=Path, required=True)
    p.add_argument("--fetch", action="store_true")
    args = p.parse_args()
    land = coverage(edges(args.source, args.fetch), WIDTH, HEIGHT)
    digest = hashlib.sha256(land).hexdigest()
    if digest != SHORE_SHA:
        raise ValueError(f"unexpected world shoreline {digest}")
    args.output.parent.mkdir(parents=True, exist_ok=True)
    with tempfile.TemporaryDirectory(dir=args.output.parent) as temp:
        tmp = Path(temp) / "shore.u8"
        tmp.write_bytes(memoryview(land))
        os.replace(tmp, args.output)
    print(f"{args.output} {land.size} bytes sha256 {digest}")


if __name__ == "__main__":
    main()
