"""Build, validate or archive one MJF1 page from pinned USGS 3DEP data.

Only --download contacts the public archive. Keep all data outside Git.
"""
import argparse
from hashlib import sha256
import os
from pathlib import Path
import struct
import tempfile
from urllib.request import Request, urlopen


ROOT = Path(__file__).resolve().parents[1]
INPUTS = Path(__file__).with_name("mojave_fine_inputs.txt")
USGS = ("https://prd-tnm.s3.amazonaws.com/StagedProducts/Elevation/13/TIFF/"
        "historical/n37w117/USGS_13_n37w117_20260610")
SIZE = 991296
DIGEST = "a29a5798436503df98408d8e2e8ae52a51e47ebb128ab1ac053dd527b90feae5"
HEADER = struct.pack("<4s15I", b"MJF1", SIZE, 32611, 508800, 4030400, 640, 640,
                     25, 32, 4, 5703, 20260610, 300137, 0xa52ceee4, 0xb49e037c, 1)


def external(path):
    if path.resolve().is_relative_to(ROOT):
        raise ValueError("Keep survey data outside the checkout")
    return path


def write_new(path, raw):
    external(path)
    with tempfile.TemporaryDirectory(dir=path.parent) as temp:
        tmp = Path(temp) / "data"
        tmp.write_bytes(raw)
        os.link(tmp, path)


def inputs(cache, download):
    external(cache)
    cache.mkdir(exist_ok=True, parents=True)
    external(cache / "tiles").mkdir(exist_ok=True)
    blocks = []
    for row in INPUTS.read_text().splitlines():
        if row.startswith("#"):
            continue
        label, start, length, digest = row.split()
        start, length = int(start), int(length)
        if label.isdecimal():
            path = cache / "tiles" / f"tile-{label}-{start}-{length}.bin"
            blocks.append((int(label), start, length, path))
        else:
            path = cache / label
        if path.is_symlink():
            raise ValueError("Use regular files in the survey cache")
        if not path.exists() and download:
            suffix = {".xml": ".xml", ".gpkg": ".gpkg"}.get(path.suffix, ".tif")
            end = start + length - 1
            headers = {"Accept-Encoding": "identity"}
            if suffix == ".tif":
                headers["Range"] = f"bytes={start}-{end}"
            with urlopen(Request(USGS + suffix, headers=headers), timeout=60) as response:
                if suffix == ".tif" and (response.status != 206 or
                        response.headers.get("Content-Range") != f"bytes {start}-{end}/429973876"):
                    raise ValueError("Unexpected GeoTIFF range")
                data = response.read(length + 1)
            if len(data) != length or sha256(data).hexdigest() != digest:
                raise ValueError(f"Unexpected USGS revision at {label}")
            write_new(path, data)
        if (not path.is_file() or path.stat().st_size != length
                or sha256(path.read_bytes()).hexdigest() != digest):
            raise ValueError(f"Missing or changed USGS input {label}")
    return blocks


def check_source(path):
    import sqlite3
    from pyproj import Transformer
    import shapely

    with sqlite3.connect(path.resolve().as_uri() + "?mode=ro&immutable=1", uri=True) as db:
        geometry, method, start, end = db.execute(
            "SELECT geom,p_method,collect_start,collect_end FROM USGS_13_n37w117_20260610 "
            "WHERE workpackage_id=300137 AND workpackage='CA_FEMAR9Southeast_D24'"
        ).fetchone()
    if (method, start, end) != ("linear-mode lidar", "2024-04-06", "2025-09-06"):
        raise ValueError("Unexpected source dates")
    # GeoPackage binary header, variable envelope, then WKB.
    if geometry[:3] != b"GP\0" or struct.unpack_from("<I", geometry, 4)[0] != 4269:
        raise ValueError("Expected USGS source geometry in NAD83")
    offset = [8, 40, 56, 56, 72][(geometry[3] >> 1) & 7]
    project = Transformer.from_crs(4269, 32611, always_xy=True)
    outline = shapely.transform(shapely.from_wkb(geometry[offset:]), project.transform, interleaved=False)
    if not outline.covers(shapely.box(508000, 4013600, 525600, 4031200)):
        raise ValueError("The source must cover the entire page and its halo")


def surface(cache, blocks):
    import numpy as np
    from pyproj import Transformer
    from scipy.ndimage import map_coordinates
    import tifffile

    check_source(cache / "source.gpkg")
    inverse = Transformer.from_crs(32611, 4269, always_xy=True)
    # Only six by four native-resolution tiles intersect this page.
    z = np.full((2048, 3072), np.nan, "f4")
    with tifffile.TiffFile(cache / "head.tif") as source:
        page = source.pages[0]
        if (page.shape != (10812, 10812) or page.tilewidth != 512 or page.tilelength != 512
                or page.tags[42113].value != "-999999"):
            raise ValueError("Unexpected USGS raster geometry")
        west, north = page.tags[33922].value[3:5]
        dx, dy = page.tags[33550].value[:2]
        for index, start, length, path in blocks:
            if start != page.dataoffsets[index] or length != page.databytecounts[index]:
                raise ValueError("GeoTIFF directory disagrees with pinned ranges")
            x = (index % 22 - 1) * 512
            y = (index // 22 - 12) * 512
            z[y:y+512, x:x+512] = page.decode(path.read_bytes(), index)[0].reshape(512, 512)
    if not np.isfinite(z).all() or z.min() <= -999999:
        raise ValueError("Missing source heights")
    # Average four bilinear samples per 25 m site. The GeoTIFF is
    # PixelIsArea, with its tiepoint on the outer corner of the raster.
    east = 508000 + 6.25 + 12.5 * np.arange(1408)
    northing = 4031200 - 6.25 - 12.5 * np.arange(1408)
    out = np.empty((1408, 1408), "f4")
    for j in range(0, 1408, 128):
        lon, lat = inverse.transform(*np.meshgrid(east, northing[j:j+128]))
        x = (lon - west) / dx - 0.5 - 512
        y = (north - lat) / dy - 0.5 - 6144
        out[j:j+128] = map_coordinates(z, [y, x], order=1, cval=np.nan)
    return out.reshape(704, 2, 704, 2).mean(axis=(1, 3))


def encode(z):
    import numpy as np

    q = np.rint(z * 4)
    if (q.shape != (704, 704) or not np.isfinite(q).all()
            or q.min() < -32768 or q.max() > 32767):
        raise ValueError("Incomplete page or height outside signed quarter metres")
    return HEADER + q.astype("<i2").tobytes()


def verify(data):
    if len(data) != SIZE or data[:64] != HEADER:
        raise ValueError("Invalid MJF1 header or length")
    if sha256(data).hexdigest() != DIGEST:
        raise ValueError("Unexpected MJF1 revision")


def archive(output, raw):
    from io import BytesIO
    from zipfile import ZIP_DEFLATED, ZipFile, ZipInfo

    verify(raw)
    buffer = BytesIO()
    notice = (ROOT / "docs/world/MOJAVEFINE.md").read_bytes()
    with ZipFile(buffer, "w") as bundle:
        for name, data in (("mojave-fine.bin", raw), ("MOJAVEFINE.md", notice)):
            info = ZipInfo(name, (2026, 12, 30, 0, 0, 0))
            info.create_system = 3
            info.external_attr = 0o100644 << 16
            bundle.writestr(info, data, compress_type=ZIP_DEFLATED)
    write_new(output, buffer.getvalue())


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("file", type=Path)
    parser.add_argument("--build", type=Path, metavar="CACHE")
    parser.add_argument("--download", action="store_true")
    parser.add_argument("--archive", type=Path)
    args = parser.parse_args()
    if args.download and not args.build:
        parser.error("Use --download with --build CACHE")
    if args.build:
        external(args.file)
        result = encode(surface(args.build, inputs(args.build, args.download)))
        verify(result)
        write_new(args.file, result)
    if args.file.is_symlink() or not args.file.is_file() or args.file.stat().st_size != SIZE:
        parser.error("Expected a regular 991,296-byte file")
    result = args.file.read_bytes()
    verify(result)
    print("MJF1", len(result), DIGEST)
    if args.archive:
        archive(args.archive, result)
