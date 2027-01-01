"""Compile registration-checked, sparse Vegas material cells. No runtime networking."""

import struct
from pathlib import Path

import google_crc32c
import numpy as np
import shapely as sh

from tools.terrain.south_district.grid import world

LEFT, TOP, WIDTH, HEIGHT = -18944, -10752, 32768, 21504
NC = WIDTH // 256 * (HEIGHT // 256)
STAMP = 1798320081
# Keep in sync with src/premises.blood. Only present records occupy memory.
MAX_PLATE = 384 * 1024**2
RECORD = np.dtype([("key", "<u4"), ("day", "<u4"), ("night", "<u4")])


def project(geom):
    return sh.transform(geom, lambda a: np.column_stack(world(a[:, 0], a[:, 1])))


def paint(rgb):
    c = np.clip(np.rint(rgb), 0, 255).astype(np.uint32)
    return c[..., 0] * 65536 + c[..., 1] * 256 + c[..., 2]


def color(packed):
    v = np.asarray(packed, dtype=np.uint32)
    return np.stack([v >> 16, (v >> 8) & 255, v & 255], -1)


def cells(g):
    """Rasterize the actual exterior and holes at the four native receiver taps."""
    x0, y0, x1, y1 = g.bounds
    x0, y0 = int(np.floor(x0)), int(np.floor(y0))
    y, x = np.mgrid[y0 : int(np.ceil(y1) + 1), x0 : int(np.ceil(x1) + 1)]
    sh.prepare(g)
    coverage = np.zeros(x.shape, dtype=np.int32)
    for a in (-0.25, 0.25):
        for b in (-0.25, 0.25):
            coverage += sh.contains_xy(g, x + a, y + b)
    mask = coverage > 0
    return x[mask], y[mask], coverage[mask]


def tile(x, y):
    return ((y - TOP) // 256) * 128 + (x - LEFT) // 256


def city(x, y):
    return (x >= -6243) & (x < 4893) & (y >= -1664) & (y < 3200)


# Keep in sync with rwglass_crown() in src/rwglass.blood. The material
# layer is below the animated wall, whose half-step checks use all four
# source samples, including the guard just outside the actual silhouette.
RW_CROWN = (
    -81,
    -81,
    -81,
    -81,
    -81,
    -81,
    -80,
    -81,
    -82,
    -84,
    -85,
    -87,
    -88,
    -89,
    -90,
    -91,
    -92,
    -93,
    -94,
    -95,
    -96,
    -97,
    -97,
    -98,
    -99,
    -99,
    -100,
    -101,
    -101,
    -102,
    -102,
    -103,
    -103,
    -103,
    -103,
    -103,
    -102,
    -102,
    -102,
    -101,
    -101,
    -101,
    -101,
    -101,
    -100,
    -100,
    -100,
    -100,
    -100,
    -99,
    -99,
    -99,
    -99,
    -99,
    -99,
    -98,
    -98,
    -98,
    -98,
    -98,
    -98,
    -98,
    -98,
    -98,
    -98,
    -98,
    -97,
    -97,
    -98,
    -98,
    -98,
    -98,
    -98,
    -98,
    -98,
    -98,
    -98,
    -98,
    -98,
    -98,
    -98,
    -98,
    -99,
    -99,
    -99,
    -99,
    -99,
    -100,
)


def reserve_resorts_world(records):
    """Keep the registered LED and glass surfaces clear on every city bake."""
    if not len(records):
        return records
    # All 90 columns plus the single-cell perimeter fit in the same tile.
    index = tile(343, -81)
    lo, hi = np.searchsorted(records["key"], [index << 16, (index + 1) << 16])
    if lo == hi:
        return records
    mask = np.zeros((256, 256), dtype=bool)
    for x, y in enumerate(RW_CROWN, 343):
        a, b = x % 256, y % 256
        mask[b - 1 : b + 51, a - 1 : a + 2] = True
    keep = ~mask.ravel()[records["key"][lo:hi] & 65535]
    if keep.all():
        return records
    return np.concatenate((records[:lo], records[lo:hi][keep], records[hi:]))


def write_section(path, records):
    buf = bytearray(
        struct.pack(
            "<4s7I",
            b"VPR1",
            STAMP,
            int("rim" in path.name),
            NC,
            len(records),
            WIDTH,
            HEIGHT,
            12,
        )
    )
    counts = np.bincount(records["key"] >> 16, minlength=NC)
    assert len(counts) == NC
    buf += np.r_[0, counts.cumsum()].astype("<u4").tobytes()
    if len(buf) + len(records) * RECORD.itemsize + 4 > MAX_PLATE:
        raise ValueError("Material plate exceeds the native reader ceiling")
    tmp = path.with_suffix(".pending")
    with tmp.open("wb") as out:
        out.write(buf)
        crc = google_crc32c.value(bytes(buf))
        # Bound transient copies independently of the survey area.
        for i in range(0, len(records), 262144):
            p = records[i : i + 262144].copy()
            p["key"] = (
                (p["key"] & 65535)
                | ((p["day"] >> 24) << 16)
                | ((p["night"] >> 24) << 24)
            )
            p["day"] &= 0xFFFFFF
            p["night"] &= 0xFFFFFF
            payload = p.tobytes()
            out.write(payload)
            crc = google_crc32c.extend(crc, payload)
        out.write(struct.pack("<I", crc))
    tmp.replace(path)
    return len(records)


class Layer:
    def __init__(self):
        self.parts = [[], []]

    def add(self, x, y, day, night, coverage, rise):
        x, y, d, k, a, h = np.broadcast_arrays(x, y, day, night, coverage, rise)
        assert np.all((a >= 0) & (a <= 255)) and np.all((h >= 0) & (h <= 254))
        assert np.all((d >= 0) & (d <= 0xFFFFFF)) and np.all((k >= 0) & (k <= 0xFFFFFF))
        valid = (
            (x >= LEFT) & (x < LEFT + WIDTH) & (y >= TOP) & (y < TOP + HEIGHT) & (a > 0)
        )
        mask = city(x, y)
        for idx, test in enumerate((mask, ~mask)):
            take = test & valid
            if not take.any():
                continue
            out = np.empty(take.sum(), dtype=RECORD)
            out["key"] = (
                tile(x[take], y[take]) * 65536 + (y[take] % 256) * 256 + x[take] % 256
            )
            out["day"] = d[take].astype("u4") | (a[take].astype("u4") << 24)
            out["night"] = k[take].astype("u4") | (h[take].astype("u4") << 24)
            self.parts[idx].append(out)
        return int(valid.sum())

    def finish(self, root):
        result = {}
        for name, parts in zip(("city", "rim"), self.parts):
            p = np.concatenate(parts) if parts else np.empty(0, dtype=RECORD)
            # The last contributor has priority, including on shared property.
            order = np.argsort(p["key"], kind="stable")
            keys = p["key"][order]
            if len(keys) and np.any(keys[1:] == keys[:-1]):
                order = order[np.r_[keys[1:] != keys[:-1], True]]
            del keys
            records = p[order]
            del p, order
            if name == "city":
                records = reserve_resorts_world(records)
            result[name] = write_section(root / ("premises-" + name + ".bin"), records)
            del records
        return result

    def read(self, path, opacity):
        d = np.loadtxt(path, delimiter="\t", dtype=np.int64, ndmin=2)
        assert d.shape[1] == 5
        # Project the silhouette once. A full step of the solar height
        # represents one vertical display pixel or half a color sample.
        x, y, day, night, height = d.T
        assert (height >= 0).all() and (height <= 40).all()
        for k in range(int((height.max() + 1) // 2)):
            edge = (height > 2 * k) & ~np.isin(
                (y + 1) * WIDTH + x, y[height > 2 * k] * WIDTH + x[height > 2 * k]
            )
            self.add(
                x[edge],
                y[edge] - k,
                paint(color(day[edge]) * 0.72),
                paint(color(night[edge]) * 0.68),
                opacity,
                height[edge],
            )
        return self.add(x, y - (height + 1) // 2, day, night, opacity, height)


class Survey:
    """Original, independent caster and face words. Never modify edition files."""

    def __init__(self, root: Path):
        def mapped(name):
            return np.memmap(root / (name + ".bin"), dtype="u1", mode="r")

        self.sun = mapped("sun")
        self.west = [mapped("west"), mapped("summerlin")]
        self.rim = mapped("basin")
        roof = mapped("roof-sun")
        assert struct.unpack_from("<I", self.sun, 4) == (STAMP,)
        assert struct.unpack_from("<I", self.rim, 4) == (STAMP,)
        assert all(struct.unpack_from("<I", p, 24) == (STAMP,) for p in self.west)
        assert struct.unpack_from("<I", roof, 4) == (STAMP,)
        rows = np.frombuffer(
            roof,
            dtype="<u4",
            offset=32,
            count=struct.unpack_from("<I", roof, 24)[0] * 2,
        ).reshape(-1, 2)
        self.receivers = np.zeros(5760 * 4864, dtype="<u4")
        self.receivers[rows[:, 0]] = rows[:, 1]

    def rise(self, x, y):
        # Median over nonempty plate cells is used by the caller. Do
        # not transfer the height of one wing to an adjoining building.
        h = np.zeros_like(x, dtype="i4")
        core = city(x, y)
        for a, b, source, offset in [
            (-867, 4893, self.sun, 32),
            (-3555, -867, self.west[0], 32 + 6 * 2688 * 4864),
            (-6243, -3555, self.west[1], 32 + 6 * 2688 * 4864),
        ]:
            mask = core & (x >= a) & (x < b)
            if mask.any():
                i = (y[mask] + 1664) // 2 * ((b - a) // 2) + (x[mask] - a) // 2
                h[mask] = source[offset + 2 * i]
        out = (
            (~core) & (x >= LEFT) & (x < LEFT + WIDTH) & (y >= TOP) & (y < TOP + HEIGHT)
        )
        if out.any():
            u, v = x[out], y[out]
            off = self.rim[8256 : 8256 + NC * 4].view("<u4")[tile(u, v)].astype("i8")
            solid = (off > 0) & (self.rim[off] > 0)
            at = off + 3152 + (v % 256 // 2) * 128 + u % 256 // 2
            h[out] = np.where(solid, self.rim[np.where(solid, at, 0)], 0)
        return h

    def faces(self, x, y):
        out = np.zeros(x.shape, dtype="<u4")
        take = city(x, y) & (x >= -867)
        out[take] = self.receivers[(y[take] + 1664) * 5760 + x[take] + 867]
        return out.view("u1").reshape(-1, 4)

    def kind(self, x, y):
        """Return a BSN1 ground class where available. Core uses RFS1."""
        result = np.full_like(x, -1)
        take = (
            (~city(x, y))
            & (x >= LEFT)
            & (x < LEFT + WIDTH)
            & (y >= TOP)
            & (y < TOP + HEIGHT)
        )
        u, v = x[take], y[take]
        if not len(u):
            return result
        raw = self.rim
        off = raw[8256 : 8256 + NC * 4].view("<u4")[tile(u, v)].astype("i8")
        idx = off + 8 + 2 * ((v % 256 // 8) * 32 + u % 256 // 8)
        packet = raw[idx].astype("i8") + raw[idx + 1].astype("i8") * 256
        at = (
            off
            + 3152
            + np.where(raw[off] > 0, 16384, 0)
            + 192 * (packet - 1)
            + 3 * ((v % 8) * 8 + u % 8)
            + 2
        )
        valid = (packet > 0) & (off > 0)
        result[take] = np.where(valid, raw[np.where(valid, at, 0)] >> 4, -1)
        return result
