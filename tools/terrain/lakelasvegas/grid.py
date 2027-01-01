"""Read just the Lake Las Vegas window of the original signed Valley grid."""

import struct
from hashlib import sha256

import numpy as np
import shapely as sh
from rasterio.features import rasterize
from rasterio.transform import Affine

from .. import lots
from ..premises.layers import LEFT, NC, STAMP, TOP
from .survey import require

X, Y, W, H = 6656, -4352, 1280, 1280
SHAPE = H, W
PINS = {
    "lots.bin": "77d78aeaddbc95ff33a7f6bc6965db311f7bed5b311ea8c671e2c20ac1a55eef",
    "mountain-infill.bin": "b60b37a0d99c10368983c01e4e17bf82f52b7ced43c56bb47927dbc52aa1bb2e",
    "mountain-roads.bin": "3cdbf2b86f988a9e30b528a4347b888cd71f42b2cfd50ff228a46a1288ab0a13",
    "mountain-streets.bin": "c2b1a870b511854a6db22d2f5992c605574e41a2e5a7f30263f375bd64fe8b1f",
}


def scan(shapes, scale=1, touch=False):
    return rasterize(
        shapes,
        out_shape=(H * scale, W * scale),
        dtype="uint8",
        transform=Affine(1 / scale, 0, X - 0.5, 0, 1 / scale, Y - 0.5),
        all_touched=touch,
    )


def packets(folder):
    # The grid contains 25 actual tiles. Only pin the bytes we consume in
    # the large files, including the BSN1 palette and absolute directory.
    kind = np.full(SHAPE, -1, "i1")
    guard = np.zeros(SHAPE, bool)
    sig = sha256()
    path = folder / "basin.bin"
    require(path.stat().st_size == 401313492, "BSN1 size")
    with path.open("rb") as src:
        head = src.read(8256 + NC * 4)
        sig.update(head)
        require(struct.unpack_from("<4sI", head) == (b"BSN1", STAMP), "BSN1 stamp")
        night = np.frombuffer(head, "<u4", 1024, 4160)
        for y in range(Y, Y + H, 256):
            for x in range(X, X + W, 256):
                key = (y - TOP) // 256 * 128 + (x - LEFT) // 256
                (off,) = struct.unpack_from("<I", head, 8256 + 4 * key)
                if not off:
                    continue
                src.seek(off)
                header = src.read(3152)
                high, count = struct.unpack_from("<2H", header)
                require(0 < count <= 1024 and high <= 19, "BSN1 tile")
                ids = np.frombuffer(header, "<u2", 1024, 8).reshape(32, 32)
                sig.update(header)
                s = np.s_[y - Y : y - Y + 256, x - X : x - X + 256]
                if high:
                    planes = src.read(16384)
                    sig.update(planes)
                    h = np.frombuffer(planes, "u1").reshape(128, 128)
                    guard[s] = h.repeat(2, 0).repeat(2, 1) > 0
                data = src.read(count * 192)
                sig.update(data)
                p = np.frombuffer(data, "u1").reshape(-1, 8, 8, 3).astype("u4")
                word = p[..., 0] | p[..., 1] << 8 | p[..., 2] << 16
                z = np.zeros((1, 8, 8), "u4")
                q = (
                    np.concatenate([z, word])[ids]
                    .transpose(0, 2, 1, 3)
                    .reshape(256, 256)
                )
                ok = ids.repeat(8, 0).repeat(8, 1) > 0
                kind[s][ok] = (q[ok] >> 20).astype("i1")
                ink = night[(q >> 10) & 1023]
                # Protect bright evening features, tree crowns and facades.
                guard[s] |= ok & (((ink >> 16) & 255) > 24)
                guard[s] |= ok & ((((ink >> 8) & 255) > 25) | ((ink & 255) > 32))
    require(
        sig.hexdigest()
        == "4afb634ec3586730b7212349b79d01be8d4d48c4e9d3012bad39f0306c3d9e28",
        "BSN1 crop",
    )
    return kind, guard | (kind == 3) | (kind == 11)


def land(folder):
    # Orthogonal height differences never become ink. Use only the signed
    # lattice's WorldCover, mineral, leaf and albedo fields for dry banks.
    path = folder / "ridge.bin"
    require(path.stat().st_size == 4 * 8195 * 10755, "ridge size")
    u, v = (X - LEFT) // 4 + 1, (Y - TOP) // 2 + 1
    with path.open("rb") as f:
        a = np.empty((H // 2 + 1, W // 4 + 1), "<u4")
        for row in range(len(a)):
            f.seek(((v + row) * 8195 + u) * 4)
            a[row] = np.frombuffer(f.read(a.shape[1] * 4), "<u4")
    require(
        sha256(a.tobytes()).hexdigest()
        == "9b781043ee20722260f994e39b7c7957927ac008f8c6d4a9909ed43d3472acc9",
        "ridge crop",
    )
    return a


def spans(folder, name, skip, size):
    path = folder / name
    require(path.stat().st_size < 10 << 20, name)
    raw = path.read_bytes()
    require(sha256(raw).hexdigest() == PINS[name], name)
    start = skip + 32
    idx = np.frombuffer(raw, "<u4", NC + 1, start)
    for y in range(Y, Y + H + 256, 256):
        for x in range(X - 256, X + W, 256):
            key = (y - TOP) // 256 * 128 + (x - LEFT) // 256
            i, j = map(int, idx[key : key + 2])
            if j > i:
                yield (
                    x,
                    y,
                    raw[
                        start + 4 * (NC + 1) + size * i : start
                        + 4 * (NC + 1)
                        + size * j
                    ],
                )


def registered(folder):
    # Reserve the full projected VLT1 and VLB1 columns, including spans
    # beginning in the left neighbour and the row below this study area.
    buildings = np.zeros(SHAPE, bool)
    for name in ("lots.bin", "mountain-infill.bin"):
        for x, y, raw in spans(folder, name, 0, 8):
            for u, v, width, _, height, *_ in struct.iter_unpack("8B", raw):
                i, j = x + u - X, y + v - Y
                if i + width <= 0 or j - (height + 1) // 3 >= H:
                    continue
                buildings[
                    max(0, j - (height + 1) // 3) : j + 1, max(0, i) : i + width
                ] = True

    # Same projected metre metric and decoded half-width as valleyroadink.
    # Include the 1.5 m shoulder and subcell antialiasing support.
    roads = []
    matrix = np.array([[0.277079, -0.186376], [-0.267761, -0.195327]])
    for name, skip in (("mountain-roads.bin", 0), ("mountain-streets.bin", 16)):
        for x, y, raw in spans(folder, name, skip, 12):
            pieces = np.frombuffer(raw, "<i2").reshape(-1, 6)
            pos = pieces[:, :4].reshape(-1, 2, 2) / 64 + [x, y]
            lines = sh.linestrings(lots.ground(pos))
            shapes = sh.buffer(lines, pieces[:, 4] / 20 + 2.35, quad_segs=5)
            roads.extend(sh.transform(shapes, lambda a: a @ matrix))
    return buildings, scan([(g, 1) for g in roads]).astype(bool)
