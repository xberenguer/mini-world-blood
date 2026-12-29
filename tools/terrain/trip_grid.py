"""Shared sparse extent for the I-15 street and terrain surveys. EPSG:32611."""
import hashlib

import numpy as np
from scipy.spatial import cKDTree

if __package__:
    from .check_la_buildings import crc32c
else:
    from check_la_buildings import crc32c

WEST, SOUTH, WIDTH, HEIGHT, STEP = 380928, 3763200, 576, 480, 512
ROUTE = "5d928252207f7e5a27746472d64eab631b180f9f068a5c2bd1bb03dfb12c75c6"
BASE = 64 + WIDTH * HEIGHT * 2
# The four corners of a tilted 1280x832 view at 1.5x are at most
# 1,535 m away. Allow an extra ground ring for normals and buildings.
REACH = 1760


def check(path, sha, size=None):
    if path.is_symlink() or not path.is_file() or (size and path.stat().st_size != size):
        raise ValueError(f"Missing or invalid {path.name}")
    digest = hashlib.sha256()
    with path.open("rb") as file:
        for b in iter(lambda: file.read(1048576), b""):
            digest.update(b)
    if digest.hexdigest() != sha:
        raise ValueError(f"Unexpected revision of {path.name}")


def centreline(path):
    check(path, ROUTE, 44224)
    points = np.frombuffer(path.read_bytes(), dtype="<u4", offset=64).reshape(-1, 3)
    s = (points[:, 0] & 0x1fffffff).astype(np.float64) / 100
    return s, points[:, 1:].astype(np.float64) / 100


def extent(path):
    s, points = centreline(path)
    # Sample the whole polyline, including the part between knots in
    # the open desert. A 32 m sample cannot miss a tile corner plus 16 m.
    stations = np.append(np.arange(0, s[-1], 32), s[-1])
    path = np.stack([np.interp(stations, s, a) for a in points.T], axis=1)
    xy = np.stack(np.meshgrid(WEST + np.arange(WIDTH)*STEP + STEP//2,
                              SOUTH + np.arange(HEIGHT)*STEP + STEP//2), axis=-1)
    distance, _ = cKDTree(path).query(xy, distance_upper_bound=REACH + 379)
    iy, ix = np.nonzero(np.isfinite(distance))
    if not 0 < len(ix) < 65536:
        raise ValueError("Invalid tile count")
    ids = np.zeros((HEIGHT, WIDTH), "<u2")
    ids[iy, ix] = np.arange(1, len(ix)+1)
    return ids, np.column_stack((WEST+ix*STEP, SOUTH+iy*STEP))


def finish(path, payload, expected):
    digest = hashlib.sha256(payload).hexdigest()
    revision = len(payload), digest, crc32c(payload)
    print(path.name, *revision[:2], f"{revision[2]:08x}", flush=True)
    if expected != revision:
        raise ValueError(f"Unregistered revision of {path.name}")
    with path.open("xb") as file:
        file.write(payload)
