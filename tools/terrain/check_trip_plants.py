"""Read TRV1 directly, verify its 120 m envelope and audit sampled source taps."""
import argparse
from pathlib import Path
import struct

import numpy as np
from scipy.spatial import cKDTree

if __package__:
    from . import trip_grid as grid, trip_plants as plants, trip_relief
else:
    import trip_grid as grid
    import trip_plants as plants
    import trip_relief


def decode(path, route):
    size, digest, crc = plants.EDITION
    grid.check(path, digest, size)
    raw = path.read_bytes()
    header = struct.unpack_from("<4s15I", raw)
    if (header != (b"TRV1", 10322496, 32611, 380928, 3763200, 576, 480, 512, 7020,
                   64, 36812, 898624, 256, 4, 2, 0xa7743ed1) or grid.crc32c(raw) != crc):
        raise ValueError("Incorrect TRV1 header or checksum")
    table = np.frombuffer(raw, "<u2", count=7020*64, offset=64).reshape(7020, 8, 8)
    values = np.frombuffer(raw, "u1", offset=898624).reshape(36812, 16, 16)
    if not np.array_equal(table[table != 0], np.arange(1, 36813)):
        raise ValueError("TRV1 directory must be dense, unique and in tile order")
    ids, xy = grid.extent(route)
    rows, cols = np.indices((8, 8))
    points = xy[:, None, None, :] + np.stack((64*cols+32, 64*rows+32), axis=-1)
    s, line = grid.centreline(route)
    stations = np.append(np.arange(0, s[-1], 12), s[-1])
    samples = np.column_stack([np.interp(stations, s, u) for u in line.T])
    distance, near = cKDTree(samples).query(points)
    if not np.array_equal(distance < 176, table != 0):
        raise ValueError("Missing or extraneous 64 m coverage")
    # Every point in a skipped square lies at least this far from the continuous line.
    gap = distance[table == 0].min()-np.hypot(32, 32)-6
    if gap < 120:
        raise ValueError("Gap in the 120 m corridor")
    print("populated blocks", len(values), "guaranteed radius within TRL1", round(gap, 2))
    return ids, points[table != 0], stations[near[table != 0]], values


def structure(values):
    code = values & 15
    flags = values >> 4
    occupied = ((flags & 1) + ((flags >> 1) & 1) + ((flags >> 2) & 1) + (flags >> 3))
    plant = (code >= 1) & (code <= 6)
    if ((code == 7).any() or not np.array_equal(plant, flags != 0)
            or (occupied[code == 1] != 1).any()
            or (occupied[np.isin(code, [2, 4, 5])] < 2).any() or (occupied[code == 6] < 3).any()):
        raise ValueError("Unexpected TRV1 class or quadrant")
    print("classes", np.bincount(code.ravel(), minlength=16))
    print("supported quadrants", occupied.sum(), "of", 4*code.size)
    return occupied


def terrain(path, ids, centres, values):
    size, digest, _ = trip_relief.EDITION
    grid.check(path, digest, size)
    raw = np.frombuffer(path.read_bytes(), "u1")

    def tap(x, y):
        i, j = (x-380928)//8, (y-3763200)//8
        tile = ids[j >> 6, i >> 6].astype(int)-1
        if tile.min() < 0:
            raise ValueError("Missing TRH1 tap")
        u, v = i & 63, j & 63
        offset = 64+5120*tile
        p = offset+2*((v >> 2)*32+(u >> 1))
        return raw[p].astype(int)+raw[p+1].astype(int)*256+raw[offset+1024+v*64+u].view("i1")

    index, y, x = np.nonzero((values & 15) >= 12)
    code = values[index, y, x]
    e, n = (centres[index]-30+np.column_stack((x, y))*4).T
    hi, lo = tap(e+8, n), tap(e-8, n)
    up, down = tap(e, n+8), tap(e, n-8)
    steep = np.maximum(abs(hi-lo), abs(up-down))
    low = hi+lo+up+down-4*tap(e, n)
    if ((steep[code < 14] < 10).any() or (low[code >= 14] < 5).any()
            or (steep[code >= 14] >= 30).any()):
        raise ValueError("Unsupported slope or low-ground indication")
    print("slope sites", (code < 14).sum(), "depression sites", (code >= 14).sum())


def local_mean(field, x, y):
    """Direct integral over the 13 by 13 neighbourhood with symmetric edge extension."""
    padded = np.pad(field, 6, mode="symmetric")
    p = np.pad(padded.cumsum(0).cumsum(1), ((1, 0), (1, 0)))
    return (p[y+13, x+13]-p[y+13, x]-p[y, x+13]+p[y, x]+84)//169


def support(bands, x, y):
    """Independent reference for four two-metre occupancy decisions per site."""
    row, col = np.indices((4, 4))
    u, v = x[:, None, None]+col, y[:, None, None]+row
    red = bands[:, :, 1]
    nir = bands[:, :, 0]
    ratio = (nir-red)*1000//np.maximum(nir+red, 1)
    n, r, g = bands[v, u].transpose(3, 0, 1, 2)
    nd = ratio[v, u]
    d = local_mean(red, u, v)-r
    rise = nd-local_mean(ratio, u, v)
    good = (n >= 76) & (n <= 250) & (r >= 41) & (r <= 220) & (g >= 47) & (g <= 232)
    green = good & (nd >= 105) & (n >= g+16) & (g >= r-14)
    dry = (good & (nd >= -3) & (rise >= 31) & (d >= 15) & (n >= g+6)
           & (g >= r-19) & (g < r+11) & (r <= 176))
    peak = (dry & (5*d+2*rise > 350) & (nd >= 24)) | (green & (nd >= 210) & (n >= 110))
    bits = np.zeros(len(x), np.uint8)
    for k in range(4):
        ix = (slice(None), slice((k >> 1)*2, (k >> 1)*2+2), slice(k % 2*2, k % 2*2+2))
        take = peak[ix].any((1, 2)) | (green[ix].sum((1, 2)) >= 2) | (dry[ix].sum((1, 2)) >= 2)
        bits |= take.astype("u1") << k
    dark = (n < 65) & (r < 65) & (g < 65)
    bits[(dark.sum((1, 2)) > 3) | (np.ptp(r, axis=(1, 2)) > 118)] = 0
    return bits


def survey(folder, route, centres, values):
    _, _, xy, windows = plants.plan(route)
    pins = plants.pins(windows)
    if not np.array_equal(xy, centres):
        raise ValueError("TRV1 address mismatch")
    row, col = np.indices((4, 4)).reshape(2, -1)*5
    total = 0
    for name, box in windows.items():
        x0, y0, _, _, blocks = box
        taps = plants.load(folder/name, box, pins[name], False)
        x, y = (centres[blocks]-[x0+32, y0+32]).T
        u = (x[:, None]+4*col).ravel()
        v = (y[:, None]+4*row).ravel()
        bits = support(taps, u, v)
        expected = values[blocks][:, row, col].ravel() >> 4
        if not np.array_equal(bits, expected):
            raise ValueError(f"Incorrect infrared support in {name}")
        total += bits.size*4
    print("verified quadrant decisions", total)


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("route", type=Path)
    p.add_argument("plants", type=Path)
    p.add_argument("--height", type=Path, help="Recheck slopes and low-lying sites against TRH1")
    p.add_argument("--sources", type=Path, help="Audit infrared support on a 4 by 4 grid in every block")
    args = p.parse_args()
    ids, centres, station, data = decode(args.plants, args.route)
    occupied = structure(data)
    for m in [4000, 49300, 72000, 115000, 134000, 168000, 220000, 243700, 295000,
              326650, 381000, 425000]:
        take = abs(station-m) <= 256
        z = data[take] & 15
        print(f"km {m/1000:7.2f} sites {z.size:5} vegetation {occupied[take].mean()*25:5.1f}% "
              f"mineral {(z >= 8).mean()*100:5.1f}%")
    if args.height:
        terrain(args.height, ids, centres, data)
    if args.sources:
        survey(args.sources, args.route, centres, data)


if __name__ == "__main__":
    main()
