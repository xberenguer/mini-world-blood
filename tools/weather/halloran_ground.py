"""Reproduce the Halloran ground estimate from two NOAA GRIB2 messages per hour."""
import argparse
from email.utils import parsedate_to_datetime
import hashlib
from pathlib import Path
import re
from urllib.request import Request, urlopen

import numpy as np
from pyproj import Transformer
import rasterio

if __package__:
    from . import noaa_sources as noaa
else:
    import noaa_sources as noaa


MIDNIGHT = 1707350400
CONUS = "https://noaa-hrrr-bdp-pds.s3.amazonaws.com/hrrr.20240208/conus/"
# UTC cycle, inclusive bytes (SNOWC through SNOD), Last-Modified seconds from
# midnight, sha256 of these two complete messages. See docs/world/HALLORANGROUND.md.
PINS = (
    (7, 37779778, 38515721, 28158, "713731adaf7e1fa9790371c2190e0e96f0a5142ca716f25aa3aeb2916d565e0c"),
    (8, 37434562, 38171415, 31743, "aec7ccfd8c7c99d404b9abe6cd3dfe821bee756ae8ed8118cdd072238607b334"),
    (9, 37507210, 38246040, 35320, "d74054b23e1b1118d1d45fec2f046ef88ba86e63abad97dfb118b1e8a6b892c5"),
    (10, 37356921, 38098594, 39035, "3ec3727cf8030e63f5d648172c2aaf25348e8a827296e404efee23b1d209589f"),
    (11, 37595935, 38339427, 42533, "4f1f3a447c22c020bcc555b6cf252532fdd48064a63559a0e61f0622b55f3980"),
    (12, 37461776, 38206731, 46191, "99b05f5eb85d05a6d191d8aa2852336c754918030e4da881a5970e965ba98875"),
    (13, 37582357, 38328736, 49739, "0b9868547e30ebeed4acc033db805963e5625f2bd55ad90093702f24fc7e60af"),
    (14, 37426108, 38176803, 53341, "910e8d516cc44c6b5085d5e600abe1eed58306e31c5db0b40f989099ff6b8622"),
    (15, 37376996, 38127763, 56944, "eb813c298f3081f2ffcc852874f2643fe283ffb71a19374df3e07cfa4621267a"),
)


def obtain(cache, pin, fetch):
    hour, a, b, posted, digest = pin
    stem = f"hrrr.t{hour:02d}z"
    dst = cache / f"{stem}.snow.grib2"
    noaa.outside(dst)
    size = b-a+1
    stored = dst.exists()
    if stored:
        if not dst.is_file() or dst.stat().st_size != size:
            raise ValueError(f"Wrong file for {stem}")
        raw = dst.read_bytes()
    elif fetch:
        url = CONUS + stem + ".wrfsfcf00.grib2"
        headers = {"Range": f"bytes={a}-{b}", "Accept-Encoding": "identity"}
        with urlopen(Request(url, headers=headers), timeout=35) as response:
            if response.status != 206 or not response.headers.get("Content-Range", "").startswith(f"bytes {a}-{b}/"):
                raise ValueError(f"Expected a bounded byte range from {url}")
            if parsedate_to_datetime(response.headers["Last-Modified"]).timestamp() != MIDNIGHT+posted:
                raise ValueError(f"Changed publication time for {stem}")
            raw = response.read(size+1)
    else:
        raise FileNotFoundError(f"Missing {dst}, use --fetch to populate the cache")
    if len(raw) != size or hashlib.sha256(raw).hexdigest() != digest:
        raise ValueError(f"Wrong HRRR byte range for {stem}")
    if not stored:
        cache.mkdir(parents=True, exist_ok=True)
        with dst.open("xb") as f:
            f.write(raw)
    return raw


def check_projection(ds):
    # Check the local Lambert approximation along every 8 m column and row.
    e, n = np.meshgrid(np.arange(-1300, 1301, 8), np.arange(-1300, 1301, 8))
    inside = e*e+n*n <= 1300**2
    e, n = e[inside], n[inside]
    transform = Transformer.from_crs(32611, ds.crs, always_xy=True)
    col, row = (~ds.transform) * transform.transform(609877.2+e, 3918075.2+n)
    x = 1.399944+(0.977319*e+0.210170*n)/3000
    y = 1.053161+(0.209335*e-0.981712*n)/3000
    error = np.hypot(col-348.5-x, row-588.5-y).max()*3000
    if not (0 < x.min() < x.max() < 2 and 0 < y.min() < y.max() < 2 and error < 1):
        raise ValueError("Interpolation exceeded the 3 by 3 window or drifted by a metre")
    return error


def depths(raw, hour):
    with rasterio.io.MemoryFile(raw) as mem, mem.open() as ds:
        if ds.driver != "GRIB" or ds.shape != (1059, 1799) or ds.count != 2:
            raise ValueError("Unexpected HRRR product")
        epoch = str(MIDNIGHT+hour*3600)
        for i, (element, unit) in enumerate((("SNOWC", "[%]"), ("SNOD", "[m]")), 1):
            tags = dict(GRIB_ELEMENT=element, GRIB_UNIT=unit, GRIB_SHORT_NAME="0-SFC",
                        GRIB_REF_TIME=epoch, GRIB_VALID_TIME=epoch, GRIB_FORECAST_SECONDS="0")
            if not tags.items() <= ds.tags(i).items():
                raise ValueError(f"Expected {element} surface analysis at {epoch}")
        error = check_projection(ds)
        cover, depth = ds.read(window=rasterio.windows.Window(348, 588, 3, 3))
        if not np.isin(cover, [0, 100]).all() or not ((0 <= depth) & (depth <= 0.255)).all():
            raise ValueError("Unknown or unrepresentable snow value")
        return error, np.where(cover == 100, np.rint(depth*1000), 0).astype(int).ravel().tolist()


def check_ground(folder):
    """Independently count eligible TRL1 and TRH1 sites in the illustrated area."""
    def mapped(filename, size, digest):
        path = folder / filename
        if path.is_symlink() or not path.is_file() or path.stat().st_size != size:
            raise ValueError(f"Expected the release version of {filename}")
        data = np.memmap(path, mode="r", dtype=np.uint8)
        if hashlib.sha256(data).hexdigest() != digest:
            raise ValueError(f"Survey mismatch for {filename}")
        return data

    land = mapped("i15-land.bin", 19198144, "55423c63a2a5460b969c1a73b426a80feed603bcebf47778253532d4c7cfd227")
    height = mapped("i15-height.bin", 35942464, "f9920c639946470033f7c6a5779e54856a5fb73ca16fbe290268f3b0277cf3f7")
    offsets = np.arange(-164, 165)
    x, y = np.meshgrid(int((609877.2-380928)/8)+offsets, int((3918075.2-3763200)/8)+offsets)
    inside = np.hypot(380932+8*x-609877.2, 3763204+8*y-3918075.2) < 1300
    tile = np.frombuffer(land, "<u2", 576*480, 64)[(y >> 6)*576+(x >> 6)].astype(int)-1
    keep = inside & (tile >= 0)
    t, i, j = tile[keep], x[keep] % 64, y[keep] % 64
    packed = land[553024+t*2656+j*32+i//2]
    kind = (packed >> ((i % 2)*4)) & 15
    mask = ~np.isin(kind, [0, 6, 7, 8])
    base = 64+t*5120
    anchor = base+2*((j//4)*32+i//2)
    z = height[anchor].astype(int) + 256*height[anchor+1].astype(int)
    z += height[base+1024+j*64+i].view(np.int8)
    low, high = np.percentile(z[mask]*0.25, [5, 95])
    if (len(t), mask.sum(), low, high) != (82966, 80860, 1232.25, 1274.5):
        raise ValueError("Local material or elevation mismatch")
    print(f"Verified {mask.sum()} of {len(t)} sites and {low} to {high} m elevation percentiles")


def reproduce(cache, fetch):
    noaa.outside(cache)
    posts, values = [], []
    with rasterio.Env(GDAL_PAM_ENABLED="NO", GDAL_CACHEMAX=8 << 20):
        for pin in PINS:
            hour, _, _, posted, _ = pin
            error, mm = depths(obtain(cache, pin, fetch), hour)
            print(f"{hour:02d} UTC, published +{posted} s, grid error {error:.3f} m, mm", *mm)
            if hour == 7:
                if any(mm):
                    raise ValueError("The previous analysis was not bare")
            else:
                posts.append(posted)
                values.extend(mm)
    source = (noaa.ROOT / "src/triphalloranground.blood").read_text()
    for name, expected in (("posts", posts), ("depth", values)):
        body = re.search(r"let\s+"+name+r"\s*=\s*\[([^\]]+)\]", source)
        if not body or [int(s) for s in re.sub(r"i32|u8", "", body[1]).split(",")] != expected:
            raise ValueError(f"Blood {name} array disagrees with the survey")
    print("Verified eight release times and 72 depth estimates")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("cache", type=Path)
    parser.add_argument("--fetch", action="store_true", help="Fetch missing ranges from NOAA")
    parser.add_argument("--maps", type=Path, help="Also verify the 8 m drive surveys in this directory")
    args = parser.parse_args()
    if args.maps:
        check_ground(args.maps)
    reproduce(args.cache, args.fetch)
