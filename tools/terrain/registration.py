"""Shared ValleyTiles grid, cache checks and no-replace publication."""
from contextlib import contextmanager
import hashlib
import math
import os
from pathlib import Path
import tempfile

import numpy as np
from pyproj import Transformer

from pins import OUTPUTS

LEFT, TOP, RIGHT, BOTTOM = -18944, -10752, 13824, 10752
RELIEF = ((BOTTOM - TOP) // 2 + 3, (RIGHT - LEFT) // 4 + 3)
CLIMATE = ((BOTTOM - TOP) // 64 + 1, (RIGHT - LEFT) // 64 + 1)
UTM = Transformer.from_crs(4326, 32611, always_xy=True)


def lon_lat(x, y):
    """Inverse of strip_xy in src/mapdata.blood, without rounding."""
    a, b = np.asarray(x) - 830.8245, np.asarray(y) - 513.8031
    det = -.277079 * .195327 - .267761 * .186376
    return ((-.195327 * a + .267761 * b) / det / 90000 - 115.1728,
            (.186376 * a + .277079 * b) / det / 111000 + 36.1142)


def sites(rows):
    return lon_lat(*np.meshgrid(np.arange(LEFT - 4, RIGHT + 5, 4), TOP + 2 * (rows - 1)))


def nodes():
    return lon_lat(*np.meshgrid(np.arange(LEFT, RIGHT + 1, 64), np.arange(TOP, BOTTOM + 1, 64)))


def require(condition, message):
    if not condition:
        raise ValueError(message)


def folder(path, create=False):
    if create:
        path.mkdir(mode=0o700, exist_ok=True)
    require(not path.is_symlink() and path.is_dir(), f"Expected an ordinary directory for {path.name}")
    return path


def regular(path, limit):
    require(not path.is_symlink() and path.is_file() and path.stat().st_size <= limit,
            f"Missing, linked or oversized input {path.name}")


def verify(path, spec=None, *, label=None):
    label = label or path.name
    size, expected = OUTPUTS[path.name] if spec is None else spec
    regular(path, size)
    with path.open("rb") as source:
        actual = hashlib.file_digest(source, "sha256").hexdigest()
    require(path.stat().st_size == size and actual == expected, f"Different edition of {label}")
    print(label, size, actual, flush=True)


@contextmanager
def staged(target):
    """Publish only a complete checked file, even if someone else finishes first."""
    require(not target.exists() and not target.is_symlink(), f"Already exists: {target.name}")
    with tempfile.NamedTemporaryFile(dir=target.parent, prefix=".terrain-", delete=False) as tmp:
        path = Path(tmp.name)
    try:
        yield path
        os.link(path, target)
    finally:
        path.unlink(missing_ok=True)


def read_array(path, shape, dtype, expected, *, label=None):
    size = math.prod(shape) * np.dtype(dtype).itemsize
    regular(path, size + 4096)
    a = np.load(path, mmap_mode="r", allow_pickle=False)
    require(isinstance(a, np.memmap) and a.shape == shape and a.dtype == np.dtype(dtype)
            and a.flags.c_contiguous and a.offset + size == path.stat().st_size
            and hashlib.sha256(a).hexdigest() == expected, f"Unexpected measurements in {label or path.name}")
    return a


def cache_array(path, shape, dtype, expected, produce):
    if path.exists():
        read_array(path, shape, dtype, expected)
        return
    with staged(path) as tmp:
        with tmp.open("wb") as out:
            np.save(out, produce(), allow_pickle=False)
        read_array(tmp, shape, dtype, expected, label=path.name)
    print("Checked", path.name, flush=True)
