"""Prepare one broad GFS Earth grid, optionally paired with the GOES scan already used in MWX1."""
import argparse
from datetime import datetime
import hashlib
from pathlib import Path
import re
import struct
import time
import warnings

import numpy as np
from pyproj import Transformer
import rasterio
from rasterio.io import MemoryFile

if __package__:
    from . import check_mojave_observation as check, cloud_model, mojave_observation as mwx
    from . import noaa_sources as noaa
else:
    import check_mojave_observation as check
    import cloud_model
    import mojave_observation as mwx
    import noaa_sources as noaa


def packet(magic, cloud, when, mode, begin, end, reference, arrival):
    height, width = cloud.shape
    model = magic == b"ECL1"
    if (magic not in (b"ECL1", b"ECM1") or cloud.dtype != np.uint8
            or (width, height) != ((1440, 721) if model else (384, 160))
            or mode not in (0, 1) or not begin <= when < end or not reference <= arrival <= when
            or not (cloud <= 100).any() or ((cloud > 100) & (cloud < 255)).any()):
        raise ValueError("Invalid Earth cloud grid")
    source, x, y = (1, 0, 0) if model else (18, 1420, 144)
    header = struct.pack("<4s15I", magic, 68+cloud.size, 4326, width, height, 4, 1, source,
                         when, begin, end, reference, arrival, mode, x, y)
    body = header+cloud.tobytes()
    return body+struct.pack("<I", mwx.crc32c(body))


def forecast(when, mode, cache=None, offline=False):
    run, arrival, cloud = cloud_model.prepare(when, cache, offline)
    return packet(b"ECL1", cloud, when, mode, run.valid, run.valid+3600, run.cycle, arrival)


def read_mask(header, folder):
    """Use the exact cached scene. No satellite query or raw data copy is necessary."""
    when, observed, arrived = header[9], header[18], header[23]
    if not header[10] & 4:
        raise ValueError("MWX1 has no valid GOES field")
    stamp = datetime.fromtimestamp(observed, noaa.UTC).strftime("%Y%j%H%M%S")
    selected = [s for s in noaa.pinned(when, header[11]) if s.slot == 2]
    if selected:
        item, = selected
        raw = noaa.obtain(item, folder, True)
    else:
        matches = list(folder.glob(f"OR_ABI-L2-ACMC-M6_G18_s*_e{stamp}?_c*.nc"))
        if len(matches) != 1 or matches[0].is_symlink() or not matches[0].is_file():
            raise ValueError("Need one cached GOES scene matching MWX1")
        path = matches[0]
        start = re.search(r"_s([0-9]{4})([0-9]{3})([0-9]{2})", path.name)
        if not start:
            raise ValueError("Unknown GOES scene name")
        key = "ABI-L2-ACMC/"+"/".join(start.groups())+"/"+path.name
        item = noaa.parse(key, path.stat().st_size, arrived)
        raw = path.read_bytes()
    if item.observed != observed or item.arrival != arrived or not item.available(when, True):
        raise ValueError("Satellite product unavailable by the MWX1 request time")
    return item, raw


def sample_mask(classes, quality, transform, crs):
    """Average a 9 by 9 quadrature within each quarter-degree cell."""
    lon, lat = np.meshgrid(-185+np.arange(384)*.25, 54-np.arange(160)*.25)
    project = Transformer.from_crs(4326, crs, always_xy=True)
    inverse = ~transform
    height, width = classes.shape
    whole = np.ones_like(lon, bool)
    usable = np.zeros_like(lon, np.uint16)
    votes = np.zeros_like(usable)

    def pixel(dx, dy):
        px, py = project.transform(lon+dx, lat+dy)
        u = inverse.a*px+inverse.b*py+inverse.c
        v = inverse.d*px+inverse.e*py+inverse.f
        return np.floor(u).astype(int), np.floor(v).astype(int)

    # Keep complete samples only. Outside the disk or swath, retain model coverage.
    for dx in (-.125, .125):
        for dy in (-.125, .125):
            x, y = pixel(dx, dy)
            whole &= (x >= 0) & (x < width) & (y >= 0) & (y < height)
    for dx in range(-4, 5):
        for dy in range(-4, 5):
            x, y = pixel(dx/36, dy/36)
            inside = (x >= 0) & (x < width) & (y >= 0) & (y < height)
            pos = np.clip(y, 0, height-1), np.clip(x, 0, width-1)
            valid = inside & (quality[pos] == 0) & (classes[pos] <= 3)
            if dx == dy == 0:
                whole &= valid
            usable += valid
            votes += valid & (classes[pos] >= 2)
    fraction = (100*votes+usable//2)//np.maximum(1, usable)
    return np.where(whole & (usable >= 73), fraction, 255).astype("u1")


def observation(regional, folder):
    check.verify(regional)
    header = mwx.HEADER.unpack_from(regional)
    item, raw = read_mask(header, folder)
    with rasterio.Env(GDAL_PAM_ENABLED="NO", GDAL_CACHEMAX=16 << 20), warnings.catch_warnings():
        warnings.simplefilter("ignore", rasterio.errors.NotGeoreferencedWarning)
        fraction, center = mwx.satellite(item, raw, None)
        sites = np.frombuffer(regional[128:-4], dtype=mwx.SITE).reshape(320, 384)
        if not (np.array_equal(fraction, sites["cloud"]) and np.array_equal(center, sites["flags"] >> 5)):
            raise ValueError("Cached GOES swath disagrees with MWX1")
        with MemoryFile(raw, ext=".nc") as file, file.open() as root:
            layers = {key.rsplit(":", 1)[1]: key for key in root.subdatasets}
            with rasterio.open(layers["ACM"]) as ds, rasterio.open(layers["DQF"]) as flags:
                cloud = sample_mask(ds.read(1), flags.read(1), ds.transform, ds.crs)
    print("direct", int((cloud <= 100).sum()), "of", cloud.size, item.name)
    start = datetime.strptime(item.scan[:13], "%Y%j%H%M%S").replace(tzinfo=noaa.UTC)
    return packet(b"ECM1", cloud, header[9], header[11], item.observed,
                  item.observed+1201, int(start.timestamp()), item.arrival)


def write(path, data):
    with path.open("xb") as file:
        file.write(data)
    print(path.name, struct.unpack_from("<4s15I", data), hashlib.sha256(data).hexdigest(),
          f"{int.from_bytes(data[-4:], 'little'):08x}")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("output", type=Path, help="New external ECL1 path")
    clock = parser.add_mutually_exclusive_group(required=True)
    clock.add_argument("--at", type=int, help="UTC epoch seconds")
    clock.add_argument("--now", action="store_true", help="Current UTC, once")
    clock.add_argument("--mwx", type=Path, help="Pair with an existing MWX1 snapshot")
    parser.add_argument("--goes-cache", type=Path, help="Directory of original GOES inputs for MWX1")
    parser.add_argument("--ecm", type=Path, help="New external ECM1 path")
    parser.add_argument("--cache", type=Path, help="Optional external GFS input directory")
    parser.add_argument("--offline", action="store_true", help="Require pinned local GFS records")
    args = parser.parse_args()
    if bool(args.mwx) != bool(args.ecm) or bool(args.mwx) != bool(args.goes_cache):
        parser.error("Use --mwx, --goes-cache and --ecm together")
    if args.ecm and args.ecm.resolve() == args.output.resolve():
        parser.error("Earth outputs must be distinct")
    if args.cache:
        noaa.outside(args.cache)
    for path in (args.output, args.ecm):
        if path:
            noaa.outside(path)
            if path.exists() or not path.parent.is_dir():
                parser.error("Choose a fresh file in an existing directory")
    when, mode = (int(time.time()), 1) if args.now else (args.at, 0)
    if args.mwx:
        with args.mwx.open("rb") as file:
            local = observation(file.read(mwx.SIZE+1), args.goes_cache)
        header = struct.unpack_from("<4s15I", local)
        when, mode = header[8], header[13]
    model = forecast(when, mode, args.cache, args.offline)
    write(args.output, model)
    if args.ecm:
        write(args.ecm, local)


if __name__ == "__main__":
    main()
