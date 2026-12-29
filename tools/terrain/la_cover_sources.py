"""Check pinned 2 m LA land-cover windows and elevation tiles in an external cache.

Only --download requests missing inputs. No imagery leaves this preparation step.
"""
import argparse
from dataclasses import dataclass
import hashlib
import io
import json
import os
from pathlib import Path
import tempfile
import urllib.parse
import urllib.request

if __package__:
    from . import la_sources
else:
    import la_sources

NAIP = ("https://apps.geo.fpac.usda.gov/geo-imagery/rest/services/"
        "naip/conus_naip/ImageServer/exportImage")
WINDOWS = "5c1bb0f4510a856768fe9ceed96bc917864189ac40f5fb004f2216374d2eeef7"
LIDAR = "2cdc89727d5b9dcd8771212f7ed2f3cd0a9a40cbb1eb06635daa2ec7603c2a02"
SOUTH_WINDOWS = "3e0831bedcce7134b0224710560729df22a4e6353e7f0f7a5defd00cb6c76d25"


@dataclass(frozen=True)
class Sheet:
    west: int
    south: int
    width: int
    height: int
    skip: int
    full: int
    cut: int
    samples: int
    filename: str


CORE = Sheet(381788, 3766814, 2750, 3125, 750, 1125, 2000, 6906250, "la-cover.bin")
SOUTH = Sheet(380538, 3764064, 2000, 2000, 0, 0, 1375, 3609375, "la-south-cover.bin")


def records(name, digest):
    data = Path(__file__).with_name(f"la_{name}.txt").read_bytes()
    if hashlib.sha256(data).hexdigest() != digest:
        raise ValueError("Unexpected LA cover inventory")
    for line in data.decode("ascii").splitlines():
        if line and not line.startswith("#"):
            yield line.split()


def windows(sheet=CORE):
    name, pin = ("south_windows", SOUTH_WINDOWS) if sheet == SOUTH else ("cover_windows", WINDOWS)
    for fields in records(name, pin):
        raster, e, n, w, h, rgb, color, nir, infrared = fields
        spec = tuple(map(int, (raster, e, n, w, h)))
        yield spec, (int(rgb), color), (int(nir), infrared)


def lidar(sheet=CORE):
    if sheet == SOUTH:
        # Reuse all coarse levels from the additional building survey.
        for key, count, size, sha in la_sources.inventory(la_sources.SOUTH):
            if "-" in key and int(key.split("-")[0]) <= 9:
                yield key, count, size, sha
        return
    for key, count, size, sha in records("cover_lidar", LIDAR):
        yield key, int(count), int(size), sha


def query(spec, color):
    raster, e, n, w, h = spec
    box = f"{e:.2f},{n:.2f},{e + w*2:.2f},{n + h*2:.2f}"
    rule = dict(mosaicMethod="esriMosaicLockRaster", lockRasterIds=[raster])
    args = dict(bbox=box, bboxSR=32611, imageSR=32611, size=f"{w},{h}",
                format="png24" if color else "png", bandIds="0,1,2" if color else "3",
                mosaicRule=json.dumps(rule, separators=(",", ":")),
                interpolation="RSP_BilinearInterpolation", adjustAspectRatio="false", f="image")
    return NAIP + "?" + urllib.parse.urlencode(args)


def window(folder, spec, color, pin, download=False):
    size, sha = pin
    group = "rgb" if color else "nir"
    key = "-".join(map(str, spec))
    path = folder / "naip" / f"2-{key}-{group}.png"
    if path.is_symlink() or path.parent.is_symlink():
        raise ValueError("Regular survey files required")
    if path.exists() or not download:
        if not path.is_file() or path.stat().st_size != size:
            raise ValueError(f"Missing or incorrect survey window {path.name}")
        return la_sources.verified(path.read_bytes(), size, sha)
    request = urllib.request.Request(query(spec, color),
                                     headers={"User-Agent": "MiniWorldTerrain/1.0 (geographic analysis)"})
    with urllib.request.urlopen(request, timeout=40) as response:
        data = la_sources.verified(response.read(size + 1), size, sha)
    path.parent.mkdir(parents=True, exist_ok=True)
    with tempfile.NamedTemporaryFile(dir=path.parent, delete=False) as tmp:
        tmp.write(data)
    try:
        os.link(tmp.name, path)
    finally:
        Path(tmp.name).unlink()
    return data


def inside(x, y, sheet=CORE):
    return ((x >= 0) & (x < sheet.width) & (y >= 0) & (y < sheet.height)
            & ((x >= sheet.skip) | (y >= sheet.full)) & ((x < sheet.cut) | (y < sheet.cut)))


def observations(sheet):
    # A new square can use existing registered observations across the
    # join for neighborhood statistics. Only the new cells are stored.
    yield from windows(sheet)
    if sheet == SOUTH:
        for spec, rgb, nir in windows():
            _, e, n, w, h = spec
            if (e < sheet.west + 2*sheet.width and n < sheet.south + 2*sheet.height
                    and e + 2*w > sheet.west and n + 2*h > sheet.south):
                yield spec, rgb, nir


def bands(folder, sheet=CORE):
    import numpy as np
    from PIL import Image

    observed = np.zeros((sheet.height, sheet.width, 4), np.uint8)
    for spec, rgb, nir in observations(sheet):
        _, e, n, w, h = spec
        x = (e - sheet.west) // 2
        y = (n - sheet.south) // 2
        x0, y0 = max(0, x), max(0, y)
        x1, y1 = min(sheet.width, x+w), min(sheet.height, y+h)
        target = observed[y0:y1, x0:x1]
        if e % 2 or n % 2 or target.size == 0 or target.any():
            raise ValueError("Off-grid or overlapping land-cover window")
        for mode, pin, destination in (("RGB", rgb, target[:, :, :3]), ("L", nir, target[:, :, 3])):
            raw = window(folder, spec, mode == "RGB", pin)
            with Image.open(io.BytesIO(raw), formats=("PNG",)) as image:
                if image.size != (w, h) or image.mode != mode:
                    raise ValueError("Unexpected spectral band or sampling interval")
                # Rows run south to north.
                destination[:] = np.asarray(image)[::-1][y0-y:y1-y, x0-x:x1-x]
    y, x = np.ogrid[:sheet.height, :sheet.width]
    expected = inside(x, y, sheet) | (sheet == SOUTH)
    if not np.array_equal(observed[:, :, 3] > 0, expected):
        raise ValueError("Unexpected spectral extent")
    return observed


def terrain(folder, sheet=CORE):
    """Return relative height in cm, observed water and ground presence."""
    import laspy
    import numpy as np
    import pyproj
    from scipy.ndimage import distance_transform_edt

    project = pyproj.Transformer.from_crs(3857, 32611, always_xy=True)
    shape = (sheet.height, sheet.width)
    ground = np.zeros(shape, np.uint16)
    first = np.zeros(shape, np.uint16)
    water = np.zeros(shape, bool)
    for key, count, size, sha in lidar(sheet):
        raw = la_sources.source(folder, key, size, sha)
        tile = laspy.read(io.BytesIO(raw), laz_backend=laspy.LazBackend.Lazrs)
        if len(tile.points) != count:
            raise ValueError("Unexpected 3DEP elevation tile")
        e, n = project.transform(np.array(tile.x), np.array(tile.y))
        x = np.floor((e - sheet.west) / 2).astype(np.int32)
        y = np.floor((n - sheet.south) / 2).astype(np.int32)
        h = np.rint(np.array(tile.z) * 100)
        mask = inside(x, y, sheet)
        if sheet == SOUTH:
            mask |= (x >= 1375) & (x < sheet.width) & (y >= 1375) & (y < sheet.height)
        ok = mask & (h >= 4500) & (h <= 33000)
        x, y, z = x[ok], y[ok], h[ok].astype(np.uint16)
        c = np.asarray(tile.classification)[ok]
        low = c == 2
        high = (np.asarray(tile.return_number)[ok] == 1) & np.isin(c, [1, 6])
        np.maximum.at(ground, (y[low], x[low]), z[low])
        np.maximum.at(first, (y[high], x[high]), z[high])
        water[y[c == 9], x[c == 9]] = True
    measured = ground > 0
    distance, nearest = distance_transform_edt(~measured, return_indices=True)
    relative = first.astype(np.int32) - ground[tuple(nearest)]
    near = (distance < 4.5) & (first > 0)
    return np.where(near, np.clip(relative, -1000, 32000), -32768).astype(np.int16), water, measured


def roofs(packs, sheet=CORE):
    import numpy as np
    from affine import Affine
    from rasterio.features import rasterize
    if __package__:
        from . import check_la_buildings as lab
        from .la_registration import floorplan
    else:
        import check_la_buildings as lab
        from la_registration import floorplan

    shapes = []
    extra = (lab.SOUTH, "la-south-buildings.bin") if sheet == SOUTH else (lab.PARK, "la-echo-buildings.bin")
    for edition, key in ((lab.CITY, "la-buildings.bin"), extra):
        data = lab.verified(packs / key, edition)
        shapes.extend(floorplan(group[0][4]) for group in lab.decode(data, edition))
    mapping = Affine(2, 0, sheet.west - la_sources.EAST, 0, 2, sheet.south - la_sources.NORTH)
    return rasterize(shapes, out_shape=(sheet.height, sheet.width), transform=mapping,
                     dtype=np.uint8, default_value=1).astype(bool)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("folder", type=Path)
    parser.add_argument("--download", action="store_true")
    parser.add_argument("--south", action="store_true")
    args = parser.parse_args()
    sheet = SOUTH if args.south else CORE
    for spec, rgb, nir in observations(sheet):
        window(args.folder, spec, True, rgb, args.download)
        window(args.folder, spec, False, nir, args.download)
    print("Verified", len(list(observations(sheet))), "paired spectral windows")
    for key, count, size, sha in lidar(sheet):
        la_sources.source(args.folder, key, size, sha, args.download)
    print("Verified", len(list(lidar(sheet))), "USGS tiles")


if __name__ == "__main__":
    main()
