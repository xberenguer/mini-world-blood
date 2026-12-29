"""Build the optional MJR1 daylight relief from pinned GLO-30 and MJV1 data."""
import argparse
from hashlib import sha256
from pathlib import Path
import re
import struct

import numpy as np
from PIL import Image
from pyproj import Transformer
from scipy.ndimage import distance_transform_edt, map_coordinates
from scipy.spatial import cKDTree

from pack_sphere import crc32c


TOOLS = Path(__file__).resolve().parent
SURVEY = "ddfd043542e19119b5ea3479d9e28307e28c530c2d6919344c4846f39e30334a"
RELEASE = "9f4d0730661a6664ed0a1d3c359fd167efe0e068b65de47db7a7b837a7727fb4"
HEADER = struct.Struct("<4s15I")
BASE = 64+2*240*200
GEO = Transformer.from_crs(32611, 4326, always_xy=True)


def checked(path, size, digest):
    if path.is_symlink() or not path.is_file() or path.stat().st_size != size:
        raise ValueError(f"expected a regular {size}-byte file at {path.name}")
    with path.open("rb") as f:
        h = sha256()
        for block in iter(lambda: f.read(1 << 20), b""):
            h.update(block)
    if h.hexdigest() != digest:
        raise ValueError(f"unexpected revision of {path.name}")


def coarse(path):
    checked(path, 73728068, SURVEY)
    raw = np.memmap(path, mode="r", offset=64, dtype="u1", shape=(25, 30, 64, 64, 24))
    z = raw[..., :2].transpose(0, 2, 1, 3, 4).copy().view("<u2").reshape(1600, 1920)
    return z.astype("i4")-512


def sheets(folder):
    result = {}
    # The drive inventory already pins the original nine GLO-30 files.
    for line in (TOOLS / "terrain/trip_inputs.txt").read_text().splitlines():
        if not line.startswith("Copernicus_DSM_COG_10_"):
            continue
        name, size, digest = line.split()
        m = re.fullmatch(r"Copernicus_DSM_COG_10_N(\d+)_00_W(\d+)_00_DEM.tif", name)
        if not m:
            raise ValueError("invalid sheet name")
        checked(folder / name, int(size), digest)
        result[-int(m[2]), int(m[1])+1] = folder / name
    if len(result) != 9:
        raise ValueError("incomplete GLO-30 inventory")
    return result


def knots():
    # Use the regional 432.981 km TIGER/Line itinerary, independent of
    # the southbound driving path. Retain the route's existing stationing.
    text = (TOOLS.parent / "src/mojaveroad.blood").read_text()
    table = text.split("const MOJAVE_ROAD_KNOTS:", 1)[1].split("]", 2)[1].replace("i32", "")
    p = np.array([list(map(int, k)) for k in re.findall(r"\((\d+),(\d+),(\d+)\)", table)])
    if p.shape != (397, 3) or p[0, 0] != 0 or p[-1, 0] != 432981 or np.any(np.diff(p[:, 0]) <= 0):
        raise ValueError("review the regional route")
    return p


def corridor():
    p = knots()
    s = np.append(np.arange(0, 432981, 80), 432981)
    line = np.stack([np.interp(s, p[:, 0], a) for a in p[:, 1:].T], axis=1)
    y, x = np.indices((200, 240))
    centres = np.stack([320800+1600*x, 4031200-1600*y], axis=2)
    distance, _ = cKDTree(line).query(centres, distance_upper_bound=21000)
    y, x = np.nonzero(distance < 21000)
    return x, y


def surface(files, x, y):
    z = np.full((len(x), 32, 32), np.nan, "f4")
    lon0, lat0 = GEO.transform(320800+1600*x, 4031200-1600*y)
    ay, ax = np.indices((32, 32))
    rim = {}
    # A GLO-30 sheet is point-registered. Its last centres are one
    # arc-second short of the eastern and southern degree seams. Retain
    # those neighbours' first column/row for interpolation across seams.
    for west, north in sorted(files, key=lambda p: (p[1], -p[0])):
        with Image.open(files[west, north]) as im:
            if (im.mode != "F" or im.size != (3600, 3600) or
                    im.tag_v2[33922][3:5] != (west, north) or im.tag_v2[33550][:2] != (1/3600,)*2):
                raise ValueError("check point registration")
            plane = np.pad(np.asarray(im), ((0, 1), (0, 1)), mode="edge")
        rim[west, north] = plane[0, :3600].copy(), plane[:3600, 0].copy()
        if (west+1, north) in rim:
            plane[:3600, 3600] = rim[west+1, north][1]
        if (west, north-1) in rim:
            plane[3600, :3600] = rim[west, north-1][0]
        if (west+1, north-1) in rim:
            plane[3600, 3600] = rim[west+1, north-1][0][0]
        near = np.flatnonzero((lon0 >= west-.03) & (lon0 < west+1.03) &
                              (lat0 > north-1.03) & (lat0 <= north+.03))
        for start in range(0, len(near), 128):
            t = near[start:start+128]
            lon, lat = GEO.transform(320025+1600*x[t, None, None]+50*ax,
                                     4031975-1600*y[t, None, None]-50*ay)
            u, v = (lon-west)*3600, (north-lat)*3600
            ok = (u >= 0) & (u < 3600) & (v >= 0) & (v < 3600)
            a, b, c = np.nonzero(ok)
            z[t[a], b, c] = map_coordinates(plane, [v[ok], u[ok]], order=1)
        del plane
    return z


def residual(z, ground, x, y):
    # Taper detail within four km of the outer limit or a missing sheet.
    # Only complete 200 m squares enter the distance transform.
    support = np.zeros((200, 240, 8, 8), bool)
    support[y, x] = np.isfinite(z).reshape(-1, 8, 4, 8, 4).all(axis=(2, 4))
    dist = distance_transform_edt(support.transpose(0, 2, 1, 3).reshape(1600, 1920))
    out = np.empty_like(z, dtype="i1")
    ay, ax = np.indices((32, 32))
    for start in range(0, len(x), 128):
        t = slice(start, start+128)
        u = x[t, None, None]*8+(ax+.5)*.25-.5
        v = y[t, None, None]*8+(ay+.5)*.25-.5
        base = map_coordinates(ground, [v, u], order=1, mode="nearest", output="f4")
        depth = map_coordinates(dist, [v, u], order=1, mode="nearest", output="f4")
        f = np.clip((depth-.75)/20., 0., 1.)
        dh = np.where(np.isfinite(z[t]), z[t]-base, 0.)
        q = np.rint(dh*(f*f*(3-2*f)))
        if np.abs(q).max() > 127:
            raise ValueError("height difference outside signed metre range")
        out[t] = q
    return out


def header(n):
    return HEADER.pack(b"MJR1", BASE+1024*n, 32611, 320000, 4032000, 240, 200,
                       50, 32, n, BASE, 200, 1, 21000, 4000, 0xa52ceee4)


def pack(x, y, values):
    active = np.abs(values).max(axis=(1, 2)) >= 2
    n = int(active.sum())
    directory = np.zeros((200, 240), "<u2")
    directory[y[active], x[active]] = np.arange(1, n+1)
    return header(n)+directory.tobytes()+values[active].tobytes()


def verify(data):
    n = HEADER.unpack_from(data)[9]
    ids = np.frombuffer(data, "<u2", 240*200, 64)
    if data[:64] != header(n) or len(data) != BASE+1024*n or not np.array_equal(
            ids[ids > 0], 1+np.arange(n)):
        raise ValueError("invalid sparse MJR1 structure")
    codes = np.frombuffer(data, "i1", offset=BASE).reshape(n, 1024)
    if codes.min() < -127 or np.any(np.abs(codes).max(axis=1) < 2):
        raise ValueError("check height residuals")
    digest = sha256(data).hexdigest()
    print(n, "tiles", len(data), "bytes", digest, hex(crc32c(data)))
    if digest != RELEASE:
        raise ValueError("MJR1 has changed, review survey and runtime pins")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("output", type=Path)
    parser.add_argument("--build", type=Path, nargs=2, metavar=("MJV1", "GLO30_DIRECTORY"))
    args = parser.parse_args()
    if args.build:
        atlas, folder = args.build
        ground = coarse(atlas)
        x, y = corridor()
        z = surface(sheets(folder), x, y)
        data = pack(x, y, residual(z, ground, x, y))
        verify(data)
        with args.output.open("xb") as f:
            f.write(data)
    else:
        verify(args.output.read_bytes())


if __name__ == "__main__":
    main()
