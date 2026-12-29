"""TRV1 vegetation support and ground classes from NAIP and USGS ground relief."""
import argparse
from collections import defaultdict
import hashlib
import json
import os
from pathlib import Path
import re
import struct
import tempfile
import time
from urllib.parse import urlencode
from urllib.request import Request, urlopen

import numpy as np
from PIL import Image
from scipy.ndimage import uniform_filter
from scipy.spatial import cKDTree

if __package__:
    from . import trip_grid as grid, trip_land, trip_relief, check_trip_relief as relief
else:
    import trip_grid as grid
    import trip_land
    import trip_relief
    import check_trip_relief as relief


EDITION = (10322496, "aabad5077746f88bc1583add2caf547ea611c3c588c30f4775b89ecb306e67e2", 0x36712d3d)
INDEX = "18e1a310a984e014877b713ea309c8ca424cdaffa73150235a4f0612bef7a86b"
MANIFEST = Path(__file__).with_name("trip_plant_inputs.txt")
INVENTORY = "0d66174caf16c70d21c309c350bed9228a4bdfa3128296658782c9030fd384b8"
BASE = "e9e8c8f154f2b880324dffea95e76773304e0165b4c96882c93d885605afc986"
HEADER = struct.pack("<4s15I", b"TRV1", EDITION[0], 32611, 380928, 3763200, 576,
                     480, 512, 7020, 64, 36812, 898624, 256, 4, 2, 0xa7743ed1)


def plan(route):
    """Number 64 m blocks inside their TRL1 tiles, southwest first."""
    ids, xy = grid.extent(route)
    if hashlib.sha256(ids.tobytes()).hexdigest() != trip_relief.INDEX:
        raise ValueError("Unexpected corridor index")
    chain, knots = grid.centreline(route)
    stations = np.append(np.arange(0, chain[-1], 12), chain[-1])
    line = np.column_stack([np.interp(stations, chain, component) for component in knots.T])
    e, n = np.meshgrid(np.arange(32, 512, 64), np.arange(32, 512, 64))
    sites = xy[:, None, :] + np.column_stack((e.ravel(), n.ravel()))
    # 120 m + the 45.26 m half-diagonal + at most 6 m to the next route sample.
    distance, nearest = cKDTree(line).query(sites, distance_upper_bound=176.)
    i, j = np.where(distance <= 176)
    centres = sites[i, j]
    table = np.zeros((7020, 64), "<u2")
    table[i, j] = np.arange(len(i))+1
    if len(i) != 36812 or hashlib.sha256(table.tobytes()).hexdigest() != INDEX:
        raise ValueError("Unexpected fine block extent")
    # The 16 km limits keep the very same locked raster IDs as the 8 m survey.
    # Eight metres of overlap support the 13 m local measurements.
    groups = defaultdict(list)
    for number, ((x, y), station) in enumerate(zip(centres, stations[nearest[i, j]])):
        groups[x//16000, y//16000, int(station//1536)].append(number)
    windows = {}
    for (a, b, _), blocks in sorted(groups.items()):
        corners = centres[blocks]
        x, y = np.maximum([a*16000, b*16000], corners.min(0)-40)
        w, h = np.minimum([(a+1)*16000, (b+1)*16000], corners.max(0)+40)-[x, y]
        name = f"IR-{x}-{y}-{w}-{h}.png"
        if name in windows or not 0 < w*h <= 2300000 or (x | y | w | h) & 7:
            raise ValueError("Invalid NAIP window")
        windows[name] = (int(x), int(y), int(w), int(h), blocks)
    if len(windows) != 315:
        raise ValueError("Unexpected NAIP window count")
    return ids, table, centres, windows


def pins(windows):
    grid.check(MANIFEST, INVENTORY)
    grid.check(trip_land.MANIFEST, BASE)
    original = trip_land.pins()
    result = {}
    for line in MANIFEST.read_text(encoding="ascii").splitlines():
        if not line or line.startswith("#"):
            continue
        name, length, sha = line.split()
        if name not in windows or name in result or not re.fullmatch("[0-9a-f]{64}", sha):
            raise ValueError("Unknown or duplicate infrared measurement")
        x, y, w, h, _ = windows[name]
        lock = original[f"T-{x//16000*16000}-{y//16000*16000}-16000-8.png"][2]
        if not lock or not 0 < int(length) < 3*w*h+65536:
            raise ValueError("Invalid locked source")
        result[name] = int(length), sha, lock
    if result.keys() != windows.keys():
        raise ValueError("Missing NAIP measurements")
    return result


def source_url(box, lock):
    x, y, w, h, _ = box
    rule = {"mosaicMethod": "esriMosaicLockRaster", "lockRasterIds": lock}
    params = dict(bbox=f"{x},{y},{x+w},{y+h}", bboxSR=32611, imageSR=32611,
                  size=f"{w},{h}", format="png24", bandIds="3,0,1",
                  mosaicRule=json.dumps(rule, separators=(",", ":")),
                  interpolation="RSP_BilinearInterpolation", adjustAspectRatio="false", f="image")
    return trip_land.basin.USDA + "?" + urlencode(params)


def load(path, box, pin, download):
    size, sha, lock = pin
    if download and not path.exists() and not path.is_symlink():
        trip_relief.outside(path.parent)
        path.parent.mkdir(exist_ok=True, parents=True)
        req = Request(source_url(box, lock), headers={"User-Agent": "Mini World land survey/1.0"})
        # Requests are serial. A failed request never changes any cached source.
        with tempfile.NamedTemporaryFile(dir=path.parent) as temp:
            with urlopen(req, timeout=80) as response:
                temp.write(response.read(size+1))
            temp.flush()
            grid.check(Path(temp.name), sha, size)
            os.link(temp.name, path)
        time.sleep(1)
    grid.check(path, sha, size)
    with Image.open(path) as im:
        if im.mode != "RGB" or im.size != box[2:4]:
            raise ValueError("Expected the registered NIR, red and green bands")
        return np.asarray(im)[::-1].astype(np.int32)


def heights(path):
    size, sha, _ = trip_relief.EDITION
    grid.check(path, sha, size)
    source = np.memmap(path, mode="r", dtype=np.uint8, offset=64, shape=(7020, 5120))
    out = np.empty((7020, 64, 64), np.int16)
    for i in range(0, 7020, 64):
        out[i:i+64] = relief.decode(source[i:i+64])
    return out


def group(data, side):
    """Group 1 m taps or 2 m quadrants in southwest, southeast, northwest, northeast order."""
    h, w = data.shape
    return data.reshape(h//side, side, w//side, side).transpose(0, 2, 1, 3).reshape(
        h//side, w//side, side*side)


def local(values):
    return np.rint(uniform_filter(values.astype(float), size=13, mode="reflect")).astype(np.int32)


def cover(a):
    """Record a 2 m plant only on a strong peak or at least two supporting 1 m taps."""
    nir, red, green = a.transpose(2, 0, 1)
    ratio = 1000*(nir-red)//np.maximum(nir+red, 1)
    shade = local(red)-red
    relative = ratio-local(ratio)
    clear = ((nir >= 76) & (nir <= 250) & (red >= 41) & (red <= 220)
             & (green >= 47) & (green <= 232))
    live = clear & (ratio >= 105) & (nir-green >= 16) & (green-red >= -14)
    rich = live & (ratio >= 210) & (nir >= 110)
    dry = (clear & (ratio >= -3) & (relative >= 31) & (shade >= 15) & (nir-green >= 6)
           & (green-red >= -19) & (green-red < 11) & (red <= 176))
    peak = dry & (shade*10+relative*4 > 700) & (ratio >= 24)
    plant = (group(peak | rich, 2).any(2) | (group(live, 2).sum(2) >= 2)
             | (group(dry, 2).sum(2) >= 2))
    return ratio, shade, live, rich, plant


def classify(a, slope, curve):
    """A supplementary class per 4 m site plus four 2 m occupancy flags."""
    nir, red, green = a.transpose(2, 0, 1)
    index, shade, live, rich, plant = cover(a)
    r, g, n, ratio, contrast = [(group(z, 4).sum(2)+8)//16
                               for z in (red, green, nir, index, shade)]
    warm = r-g
    varied = np.ptp(group(red, 4), axis=2)
    earth = ((ratio <= 40) & (ratio >= -112) & (warm >= 5) & (warm <= 34) & (r >= 83)
             & (g >= 68) & (r <= 222) & (varied < 75) & (n > g-16) & (n >= 86))
    code = np.zeros(r.shape, np.uint8)
    code[earth & (r < 134) & (warm >= 8)] = 8
    code[earth & (r >= 134) & (r < 170) & (warm >= 12)] = 9
    code[earth & (r >= 170) & (warm >= 10)] = 10
    code[earth & (warm < 11) & (r >= 150) & (contrast <= -3)] = 11
    rough = earth & (slope >= 10) & (varied >= 20)
    code[rough & (r < 145)] = 12
    code[rough & (r >= 145)] = 13
    low = earth & (curve >= 5) & (slope < 30)
    code[low & (r <= 148) & (contrast >= 3)] = 14
    code[low & (r >= 160) & (contrast <= -3)] = 15

    foliage = group(live, 4).sum(2)
    lush = group(rich, 4).sum(2)
    quadrants = group(plant, 2)
    count = quadrants.sum(2)
    flags = (quadrants*[16, 32, 64, 128]).sum(2).astype(np.uint8)
    code[count == 1] = 1
    code[count > 1] = 2
    code[(count > 0) & (foliage >= 3)] = 3
    code[(count > 1) & (foliage >= 7)] = 4
    code[(count >= 2) & (lush >= 7) & (r < 101) & (varied >= 18)] = 5
    code[(count >= 3) & (lush >= 9) & (r >= 88) & (varied <= 23)] = 6
    code |= flags
    dark = (red < 65) & (nir < 65) & (green < 65)
    code[(group(dark, 4).sum(2) > 3) | (varied > 118)] = 0
    return code


def relief_fields(ids, z, box):
    x0, y0, w, h, _ = box
    x, y = np.meshgrid(x0+np.arange(2, w, 4), y0+np.arange(2, h, 4))

    def tap(east, north):
        tile = ids[(north-grid.SOUTH)//512, (east-grid.WEST)//512].astype(int)-1
        if tile.min() < 0:
            raise ValueError("Missing ground sample")
        return z[tile, (north//8) & 63, (east//8) & 63]

    e, w = tap(x+8, y), tap(x-8, y)
    n, s = tap(x, y+8), tap(x, y-8)
    return np.maximum(abs(e-w), abs(n-s)), e+w+n+s-4*tap(x, y)


def main():
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument("route", type=Path)
    cli.add_argument("height", type=Path)
    cli.add_argument("sources", type=Path)
    cli.add_argument("output", type=Path)
    cli.add_argument("--download", action="store_true", help="Fetch only missing locked NAIP windows")
    args = cli.parse_args()
    trip_relief.outside(args.output)
    trip_relief.outside(args.sources)
    ids, table, centres, windows = plan(args.route)
    rows = pins(windows)
    z = heights(args.height)
    out = np.zeros((len(centres), 16, 16), np.uint8)
    for i, (name, box) in enumerate(windows.items()):
        a = load(args.sources/name, box, rows[name], args.download)
        code = classify(a, *relief_fields(ids, z, box))
        x, y, _, _, blocks = box
        offsets = (centres[blocks]-[x+32, y+32])//4
        u = offsets[:, 0, None, None]+np.arange(16)[None, None, :]
        v = offsets[:, 1, None, None]+np.arange(16)[None, :, None]
        out[blocks] = code[v, u]
        if i % 25 == 0:
            print("NAIP", i+1, len(windows), flush=True)
    print("classes", np.bincount((out & 15).ravel(), minlength=16))
    grid.finish(args.output, HEADER+table.tobytes()+out.tobytes(), EDITION)


if __name__ == "__main__":
    main()
