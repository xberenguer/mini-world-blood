"""Verify the two dated Ivanpah playa observations. See docs/world/IVANPAH.md."""
import argparse
from hashlib import sha256
from pathlib import Path
import struct
import sys

import numpy as np
from scipy.ndimage import label

if __package__:
    from . import trip_grid as grid
else:
    import trip_grid as grid

ROOT = Path(__file__).resolve().parents[2]
BASE = "https://e84-earth-search-sentinel-data.s3.us-west-2.amazonaws.com/sentinel-2-c1-l2a/11/S/PV/2023"
BOUNDS = 642000, 3935000, 648000, 3943000
WEST, SOUTH = 643904, 3935744
NX, NY = 216, 736
# Scene classification at 20 m, green and red at 10 m, narrow NIR and SWIR at 20 m.
BANDS = "scl", "green", "red", "nir08", "swir16"
FILES = "SCL", "B03", "B04", "B8A", "B11"
# SHA-256 of little endian arrays in the UTM window, before reflectance conversion.
SCENES = (
    (8, "S2A_T11SPV_20230828T182431_L2A", (
        "33c3fa95b373cf750bb0bbb6d523a951b6b126384c9dbe720010a5358dc2fa2d",
        "8f7e65a35b5b7c1bf29d3aa0d941074e45107b71ab35243e0b7832b20cc83fb6",
        "26508c54a82c8906ab1577f41b0bbb8235d223bf9d6ec89b3d0b8126ad39561c",
        "0101cc433f7c9cf950a99e34875c51957723a44a1f7ab2d10bf80513d66bcc3d",
        "2ebfd7329205788d25559c4aa3e868297d217ccdc50e03c61c4691b11fdd576b",
    )),
    (9, "S2B_T11SPV_20230902T182553_L2A", (
        "348b4d107ec92f2a91013e1f9259c7913a990a234b060ec8d2f58fbb14bec95f",
    )),
    (9, "S2A_T11SPV_20230907T182253_L2A", (
        "6449edf61bb389035712f337bac1c162375ed34ada38aad4d5bf99e7b476941d",
        "46ecafca084d55ee8bf98e2928516c7b6e7dee2950d29266eada5639ac3d3cd6",
        "add87ecc07b8c0c09370cb85a76b7553fe4d154fa0585d85f456788c506b77b1",
        "663b9267486e9154b2bbaa7868e9589b7dfb4589323a84f7e6e99b691af0fad0",
        "a0be3288acadd009be3ec212e128f0089c07047a4ad43acf7c36b58c9069615a",
    )),
    (9, "S2B_T11SPV_20230912T182849_L2A", (
        "2e92c7b0feca8cc3eb0abb1192539f50ee913ebf101982bb99a9699863fc5f2a",
    )),
)


def fetch(month, scene, band):
    import rasterio
    from rasterio.windows import from_bounds

    with rasterio.Env(GDAL_DISABLE_READDIR_ON_OPEN="EMPTY_DIR",
                      CPL_VSIL_CURL_ALLOWED_EXTENSIONS=".tif", GDAL_HTTP_TIMEOUT=20,
                      GDAL_HTTP_MAX_RETRY=1, GDAL_HTTP_RETRY_DELAY=3):
        with rasterio.open(f"/vsicurl/{BASE}/{month}/{scene}/{band}.tif") as src:
            step = 10 if band in ("B03", "B04") else 20
            if (src.crs.to_epsg() != 32611 or src.count != 1 or
                    tuple(src.transform)[:6] != (step, 0, 600000, 0, -step, 4000020)):
                raise ValueError(f"Unregistered grid {scene} {band}")
            return src.read(1, window=from_bounds(*BOUNDS, src.transform))


def observation(cache, index, download):
    month, scene, hashes = SCENES[index]
    result = []
    for i, digest in enumerate(hashes):
        name, band = BANDS[i], FILES[i]
        path = cache / f"{scene}-{name}.npy"
        fresh = not path.exists() and download
        if fresh:
            raw = fetch(month, scene, band)
        else:
            if path.is_symlink() or not path.is_file() or path.stat().st_size > 1000000:
                raise ValueError(f"Missing or invalid subset {path.name}, see --download")
            raw = np.load(path, allow_pickle=False)
        shape = (800, 600) if band in ("B03", "B04") else (400, 300)
        dtype = "u1" if band == "SCL" else "<u2"
        if (raw.shape != shape or raw.dtype != dtype or
                sha256(raw.tobytes()).hexdigest() != digest):
            raise ValueError(f"Changed Sentinel-2 subset {scene} {band}")
        if fresh:
            with path.open("xb") as output:
                np.save(output, raw, allow_pickle=False)
        if band == "SCL":
            result.append(raw)
            continue
        # Collection 1 uses BOA scale 0.0001 and offset -0.1. Sum in
        # int32 before flooring each 2 by 2 visible-band mean.
        dn = raw.astype("i4")
        if shape[0] == 800:
            dn = dn.reshape(400, 2, 300, 2).sum((1, 3)) // 4
        result.append(dn - 1000)
    return result


def neighbors(test):
    rows, cols = test.shape
    halo = np.pad(test.astype("i4"), 1)
    return sum(halo[j:j+rows, i:i+cols] for i in range(3) for j in range(3))


def spectral(before, after):
    base, g0, r0, n0, s0 = before
    now, g, r, nir, swir = after
    bare = (base == 5) & (s0 > 3000) & (n0 > 2800) & (r0 > 2500) & (5*s0 > 6*g0)
    pond = bare & (now == 6) & (swir > 100) & (swir < 650) & (g > 4*swir) & (4*nir < 3*n0)
    soil = (bare & (now == 5) & (g > 1000) & (swir > 100) & (swir < 1600)
            & (10*g > 19*swir) & (5*r <= 4*r0) & (10*nir < 9*n0))
    clear = ((neighbors(pond | soil) >= 6) & (neighbors((now == 5) | (now == 6)) == 9)
             & (neighbors(base == 5) == 9))
    return clear & pond & (neighbors(pond) >= 3), clear & soil & (neighbors(soil) >= 3)


def candidates(pool, soil):
    e, n = np.meshgrid(WEST + 8*np.arange(NX) + 4, SOUTH + 8*np.arange(NY) + 4)
    # Use the containing 20 m cell. Points exactly on edges fall north/east.
    ij = (BOUNDS[3]-1-n)//20, (e-BOUNDS[0])//20
    keep = (pool | soil)[ij]
    sites = tuple(axis[keep] for axis in ij)
    return np.column_stack((e[keep], n[keep])), sites, pool[sites]


def road_segments(folder):
    west, south, east, north = BOUNDS
    for name in ("i15-route.bin", "i15-return.bin"):
        data = np.fromfile(folder / name, "<u4", offset=64).reshape(-1, 3)
        xy = data[:, 1:] / 100
        overlap = np.all(np.minimum(xy[:-1], xy[1:]) <= [east, north], axis=1)
        overlap &= np.all(np.maximum(xy[:-1], xy[1:]) >= [west, south], axis=1)
        yield np.stack([xy[:-1][overlap], xy[1:][overlap]], axis=1)
    path = folder / "i15-streets.bin"
    index = np.fromfile(path, "<u2", offset=64, count=grid.WIDTH*grid.HEIGHT)
    offsets = np.fromfile(path, "<u4", offset=grid.BASE, count=7021)
    data = np.fromfile(path, "<u2", offset=581108).reshape(-1, 4)
    data[:, 0] &= 8191
    segments = []
    for row in range((south-grid.SOUTH)//512-1, (north-grid.SOUTH)//512+2):
        for col in range((west-grid.WEST)//512-1, (east-grid.WEST)//512+2):
            tile = int(index[row*grid.WIDTH+col])
            if tile:
                origin = [grid.WEST+512*col, grid.SOUTH+512*row]
                lines = data[offsets[tile-1]:offsets[tile]].reshape(-1, 2, 2)
                segments.append(lines / 10 + origin)
    yield np.concatenate(segments)


def clearance(points, segments):
    best = np.full(len(points), np.inf)
    for a, b in segments:
        delta = b-a
        if delta @ delta == 0:
            continue
        offset = points-a
        t = np.clip((offset @ delta) / (delta @ delta), 0, 1)
        best = np.minimum(best, np.sum((offset-t[:, None]*delta)**2, axis=1))
    return np.sqrt(best)


def buildings(folder, xy):
    # TRB1 stores a conservative union of footprint bounds per tile.
    raw = (folder / "trip-buildings.bin").read_bytes()
    count, = struct.unpack_from("<I", raw, 52)
    distance = np.full(len(xy), np.inf)
    for i in range(count):
        key, x0, y0, x1, y1 = struct.unpack_from("<I8x4h", raw, 64+20*i)
        e = 380000+250*((key//4) % 1160)
        n = 3760000+250*((key//4)//1160)
        if not WEST-2000 < e < WEST+NX*8+2000 or not SOUTH-2000 < n < SOUTH+NY*8+2000:
            continue
        dx = np.maximum(e+x0/2-xy[:, 0], xy[:, 0]-e-x1/2)
        dy = np.maximum(n+y0/2-xy[:, 1], xy[:, 1]-n-y1/2)
        distance = np.minimum(distance, np.maximum(dx, dy))
    return distance


def terrain(folder, points):
    land, relief, plants = (np.memmap(folder / f"i15-{suffix}.bin", mode="r", dtype="u1")
                             for suffix in ("land", "height", "plants"))
    index = np.frombuffer(land, "<u2", grid.WIDTH*grid.HEIGHT, 64)
    cover = np.frombuffer(plants, "<u2", 7020*64, 64)
    ux, uy = (points - [grid.WEST, grid.SOUTH]).T // 8
    allow = np.ones(len(points), bool)
    heights = []
    for dy in (-1, 0, 1):
        for dx in (-1, 0, 1):
            x, y = ux+dx, uy+dy
            tile = index[(y//64)*grid.WIDTH+x//64].astype("i4")-1
            if np.any(tile < 0):
                raise ValueError("Incomplete material coverage")
            x, y = x % 64, y % 64
            kind = (land[grid.BASE+2656*tile+32*y+x//2] >> (4*(x % 2))) & 15
            block = cover[tile*64+8*(y//8)+x//8].astype("i4")-1
            pos = 898624+256*np.maximum(block, 0)+32*(y % 8)+2*(x % 8)
            for offset in (0, 1, 16, 17):
                code = plants[pos+offset] & 15
                allow &= (block < 0) | (code == 0) | (code >= 7)
            allow &= kind > 8
            anchor = 64+5120*tile
            at = anchor+2*(32*(y//4)+x//2)
            q = (relief[at].astype("i4")+256*relief[at+1].astype("i4")
                 + relief[anchor+1024+y*64+x].view("i1"))
            heights.append(q)
            if dx == dy == 0:
                allow &= (kind >= 14) & (block >= 0) & (q >= 3176) & (q <= 3180)
    return allow & (np.ptp(heights, axis=0) <= 2), heights[4]


def survey(folder, before, after):
    xy, sites, water = candidates(*spectral(before, after))
    roads = np.column_stack([clearance(xy, line) for line in road_segments(folder)])
    bounds = buildings(folder, xy)
    keep, height = terrain(folder, xy)
    keep &= np.all(roads >= 32, axis=1) & (bounds >= 32)
    cells = (xy[:, 1]-SOUTH)//8, (xy[:, 0]-WEST)//8
    support = np.zeros((NY, NX), dtype=bool)
    support[cells] = keep
    # Discard isolated fragments, then taper inwards over two 8 m rings.
    groups, _ = label(support, np.ones((3, 3)))
    support &= np.bincount(groups.ravel())[groups] >= 16
    keep = support[cells]
    weight = support.astype("i4")
    for _ in range(2):
        p = np.pad(weight, 1)
        nearest = np.minimum.reduce([p[:-2, 1:-1], p[2:, 1:-1], p[1:-1, :-2], p[1:-1, 2:]])
        weight = support * (nearest+1)
    # Four classes of change in green + red reflectance relative to the bare control.
    ratio = (after[1]+after[2])[sites]*20 // (before[1]+before[2])[sites]
    tone = np.clip(ratio-12, 0, 3)
    codes = np.zeros_like(weight)
    codes[cells] = keep * (water + 2*weight[cells] + 8*tone)
    print(f"{len(xy)} qualifying ground samples, {keep.sum()} after exclusions")
    print("Minimum road clearances (m)", roads[keep].min(axis=0).round(2),
          "building bound (m)", bounds[keep].min())
    print("Elevation range (m)", np.array([height[keep].min(), height[keep].max()])/4)
    unique = []
    for name, part in (("pool", water), ("bare", ~water)):
        active = keep & part
        indices = tuple(np.unique(np.column_stack(sites)[active], axis=0).T)
        unique.append(indices)
        medians = []
        for scene in (before, after):
            _, green, _, _, swir = scene
            g, s = green[indices], swir[indices]
            medians.append(np.median((g-s)/(g+s)))
        print(name, len(indices[0]), "source sites,", active.sum(), "ground samples,",
              "median MNDWI before/after", np.round(medians, 3))
    return codes, unique


def encode(codes):
    # North-going runs. Low 5 bits are tone, weight, pool. Follow with
    # 6 bits of length, 10 bits north, 8 bits east in the local grid.
    runs = []
    for col, line in enumerate(codes.T):
        row = 0
        while row < NY:
            value = int(line[row])
            end = row+1
            while end < NY and end-row < 64 and line[end] == value:
                end += 1
            if value:
                runs.append((col << 21) | (row << 11) | ((end-row-1) << 5) | value)
            row = end
    values = [f"0x{run:08x}" for run in runs]
    print(len(runs), "north-going runs on the TRL1 grid")
    body = ",\n".join("    "+",".join(values[i:i+8]) for i in range(0, len(values), 8))
    return ("namespace projector\n\n"
            "// Contains modified Copernicus Sentinel data 2023. See docs/world/IVANPAH.md.\n"
            "// Generated by tools/terrain/trip_ivanpah.py. Only verified material classes.\n"
            f"const IVANPAH_RUNS:[u32;{len(runs)}]=[\n{body}]\n")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("maps", type=Path, help="registered drive data folder")
    parser.add_argument("cache", type=Path, help="private scratch folder outside Git")
    parser.add_argument("--download", action="store_true", help="fetch missing public COG windows")
    parser.add_argument("--controls", action="store_true", help="also check surrounding September 2/12 scenes")
    parser.add_argument("--emit", type=Path, help="write a new Blood table for comparison")
    args = parser.parse_args()
    sys.path.insert(0, str(ROOT))
    from web.drive.assemble import PINS
    pins = {name: (size, digest) for name, size, digest in PINS}
    for name in ("i15-land.bin", "i15-height.bin", "i15-plants.bin", "trip-buildings.bin",
                 "i15-streets.bin", "i15-route.bin", "i15-return.bin"):
        size, digest = pins[name]
        grid.check(args.maps / name, digest, size)
    if args.download:
        if args.cache.resolve().is_relative_to(ROOT):
            parser.error("Choose an external cache for the source subsets")
        args.cache.mkdir(parents=True, exist_ok=True)
    before = observation(args.cache, 0, args.download)
    after = observation(args.cache, 2, args.download)
    codes, sites = survey(args.maps, before, after)
    if args.controls:
        for i in (1, 3):
            scl = observation(args.cache, i, args.download)[0]
            print(SCENES[i][1], [np.bincount(scl[at], minlength=12).tolist() for at in sites])
    text = encode(codes)
    if args.emit:
        with args.emit.open("x", encoding="ascii") as stream:
            stream.write(text)
    elif text != (ROOT / "src/tripivanpahdata.blood").read_text(encoding="ascii"):
        raise ValueError("Compiled material runs do not match the registered observations")


if __name__ == "__main__":
    main()
