"""Rebuild the optional February 2024 I-15 snow replay. See docs/world/I15SNOW.md."""
import argparse
from gzip import open as gunzip
from hashlib import sha256
from pathlib import Path
import struct
import subprocess

import numpy as np
from PIL import Image
from pyproj import Transformer
from scipy.ndimage import convolve
from scipy.spatial import cKDTree

if __package__:
    from . import i15_crossings as crossing, i15_wash as wash
    from .check_la_buildings import crc32c
else:
    import i15_crossings as crossing, i15_wash as wash
    from check_la_buildings import crc32c


NSIDC = "https://noaadata.apps.nsidc.org/NOAA"
SCL = "https://sentinel-cogs.s3.us-west-2.amazonaws.com/sentinel-s2-l2a-cogs/11/S/PV/2024/2"
WINDOWS = [(628160, 3923440, 64, 32), (606400, 3915840, 32, 32)]
HEADER = struct.Struct("<4s15I")
START = 1707458400
END = 1707955200
CENSUS = [28816, 25068, 25068, 2539, 2539, 568]
RELEASE = "726cbbf911f94d3caec762eaf5d017ca8ade71e01500bcd87073a100ad423bff"
GEOGRAPHIC = Transformer.from_crs(32611, 4326, always_xy=True)
POLAR = Transformer.from_crs(32611, "+proj=stere +lat_0=90 +lat_ts=60 +lon_0=-80 "
                            "+ellps=WGS84 +x_0=0 +y_0=0 +units=m", always_xy=True)


def sources(folder, fetch):
    """Read pinned whole products or just the compressed 1036 members of daily tars."""
    pins = Path(__file__).with_name("trip_snow_inputs.txt")
    if fetch:
        folder.mkdir(exist_ok=True, parents=True)
    for line in pins.read_text().splitlines():
        if line.startswith("#"):
            continue
        pin, name, start, length = line.split()
        target = folder / name
        start, length = int(start), int(length)
        if fetch and not target.exists():
            if start:
                url = f"{NSIDC}/G02158/masked/2024/02_Feb/SNODAS_202402{name[:2]}.tar"
                extra = ["--range", f"{start}-{start+length-1}"]
            else:
                url = (f"{NSIDC}/G02156/1km/2024/{name}" if name.startswith("ims")
                       else f"{SCL}/{target.stem}/SCL.tif")
                extra = []
            data = subprocess.run(["curl", "-fsSL", "--max-time", "90", "--max-filesize", str(length),
                                   *extra, url], stdout=subprocess.PIPE, check=True).stdout
            target.write_bytes(crossing.verify(data, pin))
        crossing.verify(target.read_bytes(), pin)


def snodas(folder, day, points):
    with gunzip(folder / f"{day:02d}.txt.gz", "rt") as f:
        meta = {key: val.strip() for line in f if ":" in line for key, val in [line.split(":", 1)]}
    if any(meta[key] != val for key, val in {
        "Number of columns": "6935", "Number of rows": "3351", "Horizontal datum": "WGS84",
        "Data units": "Meters / 1000.000000", "Start hour": "6", "Start day": str(day),
        "Data file pathname": f"us_ssmv11036tS__T0001TTNATS202402{day:02d}05HP001.dat"
    }.items()):
        raise ValueError("SNODAS metadata changed")
    lon, lat = GEOGRAPHIC.transform(*points.T)
    x = np.floor((lon-float(meta["Minimum x-axis coordinate"]))*120).astype(int)
    y = np.floor((float(meta["Maximum y-axis coordinate"])-lat)*120).astype(int)
    low, high = int(y.min()), int(y.max()+1)
    if low < 0 or high > 3351 or x.min() < 0 or x.max() >= 6935:
        raise ValueError("outside SNODAS domain")
    with gunzip(folder / f"{day:02d}.dat.gz") as f:
        f.seek(6935*2*low)
        depth = np.frombuffer(f.read(6935*2*(high-low)), ">i2").reshape(-1, 6935)
    return depth[y-low, x]


def ims(folder, day, points):
    x, y = POLAR.transform(*points.T)
    col = np.floor(x/1000+12288).astype(int)
    row = np.floor(y/1000+12288).astype(int)
    low, high = int(row.min()), int(row.max()+1)
    # ASCII row 0 is south. Never unpack the entire 604 MB grid onto disk.
    with gunzip(folder / f"ims2024{31+day:03d}_00UTC_1km_v1.3.asc.gz") as f:
        header = b"".join(f.readline() for _ in range(30))
        if b"lower left corner" not in header or b"24576 x 24576" not in header:
            raise ValueError("unexpected IMS grid")
        f.seek(f.tell()+24577*low)
        values = np.frombuffer(f.read(24577*(high-low)), "u1").reshape(-1, 24577)
        if not np.all(values[:, -1] == 10):
            raise ValueError("unexpected IMS row stride")
    return values[row-low, col] == ord("4")


def scene(folder, date):
    with Image.open(folder / f"{date}_0_L2A.tif") as im:
        if (im.size != (5490, 5490) or im.mode != "L" or
                im.tag_v2[33922][3:5] != (600000., 4000020.) or im.tag_v2[33550][:2] != (20., 20.)):
            raise ValueError("SCL grid changed")
        # Keep one extra pixel for the 3x3 support test at the edge.
        return np.asarray(im.crop((99, 3250, 1951, 4502))) == 11


def study(folder, atlas):
    raw = crossing.verify((atlas / "i15-route.bin").read_bytes(), crossing.OUTBOUND)
    p = np.frombuffer(raw, "<u4", offset=64).reshape(-1, 3)
    m = (p[:, 0] & ((1 << 29)-1))*.01
    line = np.stack([np.interp(np.arange(0, m.max(), 10), m, v*.01) for v in p[:, 1:].T], axis=1)
    scl = scene(folder, "S2B_11SPV_20240209")
    count = convolve(scl.astype("u1"), np.ones((3, 3), "u1"), mode="constant")
    row, col = np.where(scl & (count >= 4))
    xy = np.column_stack((600010+(col+99)*20, 4000010-(row+3250)*20))
    dist, idx = cKDTree(line).query(xy, distance_upper_bound=1650.)
    near = ((dist < 1650) & (xy[:, 0] >= 602000) & (xy[:, 0] <= 639000) &
            (xy[:, 1] >= 3910000) & (xy[:, 1] <= 3935000))
    xy = xy[near]
    last = scene(folder, "S2A_11SPV_20240214")[row[near], col[near]]
    history = []
    for day in range(9, 15):
        depth = snodas(folder, day, xy)
        ok = ims(folder, day, xy) & (depth > 0)
        if day == 14:
            ok &= last
        history.append(np.where(ok, depth, 0))
    depth = np.stack(history, axis=1)
    if (depth.max() > 255 or (depth > 0).sum(0).tolist() != CENSUS or
            np.any((depth[:, :-1] == 0) & (depth[:, 1:] > 0))):
        raise ValueError("check depth coding, daily census or new cover")
    use = depth[:, 0] > 0
    xy, depth, station = xy[use], depth[use], 10*idx[near][use]
    h = wash.terrain(atlas)(xy)
    for window in (xy[:, 0] >= 620000, xy[:, 0] < 620000):
        for day, d in enumerate(depth.T, start=9):
            a = window & (d > 0)
            if a.any():
                print(day, a.sum(), "sites m", station[a].min(), station[a].max(),
                      "elevation m", np.round(np.percentile(h[a], [0, 5, 50, 95, 100]), 1),
                      "peak mm", d[a].max())
    return xy, depth


def controls(folder, atlas):
    """Test Feb 4-6 on every 32 m TRL1 site, including the lower approaches."""
    raw = crossing.verify((atlas / "i15-land.bin").read_bytes(), wash.LAND)
    table = np.frombuffer(raw, "<u2", 576*480, 64).reshape(480, 576)
    y, x = np.where(table != 0)
    i = np.arange(256)
    east = 380944+x[:, None]*512+(i % 16)*32
    north = 3763216+y[:, None]*512+(i // 16)*32
    points = np.column_stack((east.ravel(), north.ravel()))
    for day in range(4, 7):
        d = snodas(folder, day, points)
        if len(points) != 1797120 or np.any(d != 0):
            raise ValueError("audit historical control snow or missing sites")
        print(day, len(points), "sites with zero modeled depth")


def pack(xy, depth):
    # One byte per 20 m site indexes a lexicographically sorted six-day history.
    codes, ids = np.unique(depth.astype("u1"), axis=0, return_inverse=True)
    if len(codes) >= 256 or np.any(codes[:, 0] == 0):
        raise ValueError("invalid history table")
    tiles = []
    for west, south, width, height in WINDOWS:
        i, j = ((xy-[west, south])//20).T
        selected = (i >= 0) & (i < width*8) & (j >= 0) & (j < height*8)
        grid = np.zeros((height*8, width*8), "u1")
        grid[j[selected], i[selected]] = ids[selected]+1
        tiles.append(grid.reshape(height, 8, width, 8).transpose(0, 2, 1, 3).reshape(-1, 64))
    tiles = np.vstack(tiles)
    if np.count_nonzero(tiles) != len(xy):
        raise ValueError("a site missed the grid or was duplicated")
    full = np.any(tiles, axis=1)
    directory = np.where(full, np.cumsum(full), 0).astype("<u2")
    header = HEADER.pack(b"TSN1", 32611, START, END, 20, 8, *WINDOWS[0], *WINDOWS[1],
                         full.sum(), len(codes))
    return header+directory.tobytes()+codes.tobytes()+tiles[full].tobytes()


def verify(data, source=None):
    tag, epsg, start, end, step, block, *geometry, n, k = HEADER.unpack_from(data)
    table = np.frombuffer(data, "<u2", 3072, HEADER.size)
    codes = np.frombuffer(data, "u1", k*6, 6208).reshape(k, 6)
    tiles = np.frombuffer(data, "u1", offset=6208+6*k).reshape(n, 64)
    if ((tag, epsg, start, end, step, block) != (b"TSN1", 32611, START, END, 20, 8)
            or geometry != [*WINDOWS[0], *WINDOWS[1]]
            or not np.array_equal(table[table > 0], 1+np.arange(n))
            or not np.all(tiles.any(1)) or tiles.max() > k or np.any(codes[:, 0] == 0)
            or (codes[tiles[tiles != 0]-1] > 0).sum(0).tolist() != CENSUS):
        raise ValueError("invalid TSN1 structure")
    if source is not None:
        # Decode the sparse grid independently. The physical positions and
        # their complete time histories must survive both window boundaries.
        seen = []
        for key, tile in enumerate(table.tolist()):
            if not tile:
                continue
            west, south, width, _ = WINDOWS[int(key >= 2048)]
            row, col = divmod(key % 2048, width)
            for index, code in enumerate(tiles[tile-1]):
                if code:
                    i, j = index % 8, index // 8
                    seen.append((west+160*col+20*i+10, south+160*row+20*j+10, *codes[code-1]))
        if sorted(seen) != sorted(map(tuple, np.column_stack(source))):
            raise ValueError("TSN1 coordinate or daily history drift")
    print(n, "tiles", k, "histories", len(data), "bytes", sha256(data).hexdigest(), hex(crc32c(data)))
    crossing.verify(data, RELEASE)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("output", type=Path)
    parser.add_argument("--build", nargs=2, type=Path, metavar=("SOURCES", "ATLAS"))
    parser.add_argument("--fetch", action="store_true")
    args = parser.parse_args()
    if args.build:
        folder, atlas = args.build
        sources(folder, args.fetch)
        controls(folder, atlas)
        sites = study(folder, atlas)
        data = pack(*sites)
        verify(data, sites)
        args.output.write_bytes(data)
    elif args.fetch:
        parser.error("--fetch requires --build")
    else:
        verify(args.output.read_bytes())


if __name__ == "__main__":
    main()
