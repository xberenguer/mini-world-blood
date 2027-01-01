"""Local controls for the seven open sports grounds in Nevada 1798320081.

Run from the project root with python -B -m tools.terrain.arenafield.prepare.
Use the public source edition, never a live endpoint, in a private scratch area.
"""

import os

for name in (
    "OSMIUM_POOL_THREADS",
    "OPENBLAS_NUM_THREADS",
    "OMP_NUM_THREADS",
    "NUMEXPR_NUM_THREADS",
    "VECLIB_MAXIMUM_THREADS",
    "GDAL_NUM_THREADS",
):
    os.environ[name] = "1"
os.environ["PROJ_NETWORK"] = "OFF"

import gzip
import hashlib
import json
import struct
import tempfile
from dataclasses import dataclass
from pathlib import Path

import numpy as np
import osmium as osm
import shapely as sh
from PIL import Image
from pyproj import Transformer
from shapely.geometry import LineString, Polygon, box, mapping, shape

from ..diamonds.ground import (
    STAMP,
    bits,
    field,
    project,
    project_height,
    receivers,
    taps,
    tile_max,
)


@dataclass(frozen=True)
class Site:
    name: str
    venue: int
    sheet: str
    x: int
    y: int
    w: int
    h: int
    old: int = 19


SITES = (
    Site("Veterans", 27631483, "summerlin", -3839, -28, 100, 84),
    Site("PaloVerde", 27574801, "summerlin", -4999, 1974, 104, 80),
    Site("Darling", 27546127, "summerlin", -3731, 806, 40, 40),
    Site("Cameron", 27960080, "west", -1909, 686, 72, 64),
    Site("SpringValley", 238463136, "west", -1499, 1824, 80, 82),
    Site("Cashman", 27146770, "north", -91, -1664, 88, 66),
    Site("Fertitta", 149071440, "basin", -1804, 3652, 76, 60, 2),
)
LEFT = {"summerlin": -6243, "west": -3555, "north": -867}
W = 2688
H = 4864
CAST = 32 + 6 * W * H
TO_UTM = Transformer.from_crs(4326, 32611, always_xy=True)
TO_LL = Transformer.from_crs(32611, 4326, always_xy=True)


def utm(x, y):
    """Inverse of strip_xy. All measurements are in UTM 11N."""
    a, b = x - 830.8245, 513.8031 - y
    determinant = 0.277079 * 0.195327 + 0.267761 * 0.186376
    lon = -115.1728 + (0.195327 * a + 0.267761 * b) / (determinant * 90000.0)
    lat = 36.1142 + (0.277079 * b - 0.186376 * a) / (determinant * 111000.0)
    return TO_UTM.transform(lon, lat)


def extract(pbf):
    """Use a sparse, temporary, single-worker node index. No network."""
    with osm.io.Reader(str(pbf), osm.osm.NOTHING) as f:
        if f.header().get("osmosis_replication_timestamp") != STAMP:
            raise ValueError("requires the Nevada 1798320081 extract")
    result = {}
    keep = (
        "building",
        "building:part",
        "man_made",
        "amenity",
        "leisure",
        "sport",
        "landuse",
        "surface",
        "highway",
        "barrier",
        "natural",
        "parking",
        "area",
        "roof:shape",
        "building:levels",
        "height",
        "name",
    )
    windows = sh.STRtree(
        [box(s.x - 3, s.y - 3, s.x + s.w + 3, s.y + s.h + 118) for s in SITES]
    )
    with tempfile.TemporaryDirectory() as tmp:
        idx = osm.index.create_map("sparse_file_array," + str(Path(tmp) / "nodes"))
        loc = osm.NodeLocationsForWays(idx)
        loc.ignore_errors()
        with osm.io.Reader(str(pbf), osm.osm.NODE) as f:
            osm.apply(f, loc)
        stream = osm.FileProcessor(str(pbf), osm.osm.WAY)
        for way in stream.with_filter(osm.filter.KeyFilter(*keep[:11])).with_filter(
            loc
        ):
            if len(way.nodes) < 2 or not way.nodes[0].location.valid():
                continue
            first = way.nodes[0]
            x, y = project(first.lon, first.lat)
            if len(way.nodes) < 48 and not any(
                abs(x - s.x) < 600 and abs(y - s.y) < 600 for s in SITES
            ):
                continue
            coords = [project(n.lon, n.lat) for n in way.nodes if n.location.valid()]
            if len(coords) != len(way.nodes):
                continue
            g = (
                Polygon(coords)
                if way.is_closed() and len(coords) >= 4
                else LineString(coords)
            )
            if not g.is_valid:
                g = sh.make_valid(g)
            if windows.query(g, predicate="intersects").size:
                result[way.id] = ({k: v for k, v in way.tags if k in keep}, mapping(g))
        del stream, loc, idx
    return result


def ways(pbf, cache=None):
    if cache is not None and cache.exists():
        with gzip.open(cache, "rt") as f:
            obj = json.load(f)
        assert obj["stamp"] == STAMP
        data = obj["ways"]
    else:
        data = extract(pbf)
        if cache is not None:
            with gzip.open(cache, "wt", compresslevel=2) as f:
                json.dump({"stamp": STAMP, "ways": data}, f, separators=(",", ":"))
    result = {int(k): (t, shape(g)) for k, (t, g) in data.items()}
    assert all(s.venue in result for s in SITES)
    return result


# Registration is deliberately independent of paths and file dates. The
# image service uses a UTM bounding box with its first pixel at the north.
def digest(path):
    with path.open("rb") as stream:
        return hashlib.file_digest(stream, "sha256").hexdigest()


class Aerial:
    def __init__(self, site, inputs, cashman):
        self.site = site
        table = Path(__file__).with_name("windows.txt").read_text().splitlines()
        (row,) = [line.split() for line in table if line.startswith(site.name + " ")]
        self.e, self.n, self.w, self.h = map(int, row[1:5])
        self.west = self.top = 0
        self.lidar = None
        is_cashman = site.name == "Cashman"
        if is_cashman:
            self.west, self.top = 700, 550
            z = cashman / "c-z.npy"
            if (
                digest(z)
                != "1d3cb4ed2b3c344c6d2af1805ef29f89c8e69b8fb37f4b898405b8b471ddd5cb"
            ):
                raise ValueError("unexpected Cashman relief")
            # The B22 ground-relative decimetre grid was saved south up.
            self.lidar = np.load(z, mmap_mode="r", allow_pickle=False)[::-1]
            assert self.lidar.shape == (self.h, self.w)
        else:
            spec = json.loads((inputs / "regions.json").read_text())[site.name]
            assert spec["region"] == [self.e, self.n, self.w, self.h, 0.6]
            assert list(spec["sources"]) == row[5].split(",")
            assert all(k.endswith("_060_20240516") for k in spec["sources"].values())
        root, key = (cashman, "c") if is_cashman else (inputs, site.name)
        layers = []
        for band, checksum in zip(("rgb", "nir"), row[6:]):
            path = root / (key + "-" + band + ".png")
            if digest(path) != checksum:
                raise ValueError(f"unexpected 2024 orthoimage window {key} {band}")
            with Image.open(path) as photo:
                assert photo.size == (self.w, self.h)
                layers.append(np.array(photo))
        self.rgb, self.nir = layers
        assert self.rgb.shape == (self.h, self.w, 3) and self.nir.shape == (
            self.h,
            self.w,
        )

    def uv(self, x, y):
        e, n = utm(x, y)
        return (e - self.e) / 0.6 - self.west, self.h - (n - self.n) / 0.6 - self.top

    def sample(self, u, v):
        i = np.floor(u).astype("i4") + self.west
        j = np.floor(v).astype("i4") + self.top
        if i.min() < 0 or j.min() < 0 or i.max() >= self.w or j.max() >= self.h:
            raise ValueError("outside the source window")
        r, g, b = np.moveaxis(self.rgb[j, i].astype("i2"), -1, 0)
        return r, g, b, self.nir[j, i].astype("i2")


def height(oid, tag):
    # Retain other mapped buildings at the original layer_height values.
    # Nothing intersecting these seven edits has a measured OSM height.
    assert not tag.get("height") and not tag.get("building:part")
    levels = int(tag.get("building:levels", 0))
    metres = (levels * 35 + 5) // 10 if levels else 4 + oid % 6
    return (metres * 55 + 50) // 100


def cashman_press(aerial, stand, u, v, keep):
    """Refine only the high, continuous corner of the existing stand.

    Leave both measured seating wings registered, even on ground-classified
    slope returns. Isolated high returns from poles cannot create a tower.
    """
    inside = stand & (u >= 253) & (u < 349) & (v >= 387) & (v < 482)
    j, i = np.nonzero(inside)
    xx = np.floor(u[j, i]).astype("i4") + aerial.west
    yy = np.floor(v[j, i]).astype("i4") + aerial.top
    dy, dx = np.mgrid[-3:4, -3:4]
    z = aerial.lidar[yy[:, None] + dy.ravel(), xx[:, None] + dx.ravel()]
    high = (z >= 90) & (z <= 172)
    # At least eight corroborating 60 cm samples per patch. Ignore outliers
    # and incomplete cells. B22 is a height control, never a colour source.
    use = (high.sum(1) >= 8) & (high.sum(1) * 2 >= (z > -100).sum(1))
    med = np.nanmedian(np.where(high[use], z[use], np.nan), axis=1)
    rise = np.floor(med * 0.055 + 0.5).astype("u1")
    assert len(rise) > 30 and rise.min() >= 5 and rise.max() <= 9
    keep[j[use], i[use]] = rise


def visible_source(z, source):
    """Trace ownership of the foreground top and its exposed wall taps.

    On two schools and the grandstand, a tall wall obscured a shorter
    wall at the same address. Both encode as 255 even though the old
    paint came from the removed structure. Ignore unrelated foreground.
    """
    owner = np.zeros_like(z, dtype=bool)
    end = np.full(z.shape[1], len(z), "i4")
    for j in range(len(z) - 1, -1, -1):
        top = j - z[j].astype("i4")
        for i in np.flatnonzero((top < end) & source[j]):
            owner[max(0, top[i]) : end[i], i] = True
        end = np.minimum(end, top)
    return owner


def geometry(site, objects, aerial):
    """Four surveyed rays per native cell. Keep foreground columns."""
    s = site
    tag, g = objects[s.venue]
    assert tag["leisure"] == "stadium"
    assert (tag.get("building") == "yes") == (s.name == "Fertitta")
    assert s.x < g.bounds[0] and g.bounds[2] < s.x + s.w
    assert s.y < g.bounds[1] and g.bounds[3] < s.y + s.h
    h, w = s.h, s.w
    x = s.x + np.arange(2 * w) * 0.5 - 0.25
    y = s.y + np.arange(2 * h + 40)[:, None] * 0.5 - 0.25
    grade = field(g, x, y)
    keep = np.zeros(grade.shape, "u1")
    view = box(s.x - 0.5, s.y - 0.5, s.x + w, s.y + h + 20)
    for oid, (t, p) in objects.items():
        if oid == s.venue or not p.area or not p.intersects(view):
            continue
        if t.get("building", "no") == "no":
            continue
        z = height(oid, t)
        assert 0 < z < 16
        inside = field(p, x, y)
        keep[inside] = np.maximum(keep[inside], z)
    prior = np.maximum(keep, grade.astype("u1") * s.old)
    if s.name == "Cashman":
        stand = field(objects[149071439][1], x, y)
        assert objects[149071439][0]["building:levels"] == "2"
        assert objects[646582045][0]["sport"] == "soccer"
        u, v = aerial.uv(x, y)
        cashman_press(aerial, stand & grade, u, v, keep)
    if s.name == "Fertitta":
        # The same building=yes outline continues around two stands and
        # the real southern building. Cut only the open central rectangle.
        u, v = aerial.uv(x, y)
        lane = (u >= 612) & (u < 713) & (v >= 501) & (v < 701)
        keep[grade & ~lane] = prior[grade & ~lane]
    before = project_height(prior)[: 2 * h]
    after = project_height(keep)[: 2 * h]
    mask0, mask1 = bits(before > 0), bits(after > 0)
    change = (taps(before) != taps(after)).any(axis=2)
    owned = visible_source(prior, prior != keep)[: 2 * h]
    paint = bits(owned) > 0
    assert np.all(mask0[paint] > 0) and np.all(paint[change])
    assert np.all(before[owned & (before == after)] == 255)
    z0, z1 = tile_max(prior[: 2 * h]), tile_max(keep[: 2 * h])
    assert np.all(z0[z0 != z1] == s.old)
    assert not (z1 == 19).any()
    return {
        "site": s,
        "grade": grade[: 2 * h],
        "before": before,
        "after": after,
        "z0": z0,
        "z1": z1,
        "mask0": mask0,
        "mask1": mask1,
        "change": change,
        "owned": owned,
        "paint": paint,
    }


def read_sheet(d, maps):
    s = d["site"]
    if s.sheet == "basin":
        return read_basin(d, maps)
    i, j = s.x - LEFT[s.sheet], s.y + 1664
    assert i % 2 == j % 2 == s.w % 2 == s.h % 2 == 0
    cells = np.s_[j : j + s.h, i : i + s.w]
    tiles = np.s_[j // 2 : (j + s.h) // 2, i // 2 : (i + s.w) // 2]
    if s.sheet == "north":
        image = np.memmap(maps / "north.bin", "<u4", "r", offset=32, shape=(1664, 4224))
        assert np.array_equal(image[cells] >> 24, d["mask0"])
        sun = np.memmap(maps / "sun.bin", "u1", "r", offset=32, shape=(H // 2, 2880, 2))
        verify_faces(d, maps)
    else:
        path = maps / (s.sheet + ".bin")
        with path.open("rb") as f:
            assert struct.unpack("<4s7I", f.read(32)) == (
                b"MWLW",
                2,
                W,
                H,
                -LEFT[s.sheet],
                1664,
                1798320081,
                0,
            )
            f.seek(-4, 2)
            assert struct.unpack("<I", f.read(4))[0] == (
                0x8B6271AA if s.sheet == "summerlin" else 0x824E3795
            )
        sun = np.memmap(path, "u1", "r", offset=CAST, shape=(H // 2, W // 2, 2))
    assert np.array_equal(sun[tiles][:, :, 0], d["z0"])
    assert np.array_equal(sun[tiles][:, :, 1], bits(d["mask0"] == 0))
    for side in ("0", "1"):
        d["pair" + side] = d["z" + side].astype("u2") | (
            bits(d["mask" + side] == 0).astype("u2") << 8
        )


def verify_faces(d, maps):
    s = d["site"]
    rfs = maps / "roof-sun.bin"
    with rfs.open("rb") as f:
        magic, stamp, _, north, _, sun, count, _ = struct.unpack("<4s7I", f.read(32))
        assert (magic, stamp, north, sun, count) == (
            b"RFS1",
            1798320081,
            0xD8AB8858,
            0xA3A10EA4,
            5487775,
        )
    # Cashman touches row zero. Test every relevant record and the missing
    # all-wall entries, independent of the actual order of sparse records.
    records = np.memmap(rfs, "<u4", "r", offset=32, shape=(count, 2))
    old = np.zeros((s.h, s.w), "<u4")
    for offset in range(0, count, 65536):
        group = records[offset : offset + 65536]
        v = group[group[:, 0] < s.h * 5760]
        x = (v[:, 0] % 5760).astype("i4") - (s.x + 867)
        ok = (x >= 0) & (x < s.w)
        old[v[ok, 0] // 5760, x[ok]] = v[ok, 1]
    assert np.array_equal(old, receivers(d["before"]))
    new = receivers(d["after"])
    margin = np.cumsum(np.count_nonzero(old, 1) - np.count_nonzero(new, 1))
    assert margin.min() >= 0 and margin[-1] > 0
    d["face0"], d["face1"] = old, new


def read_basin(d, maps):
    s = d["site"]
    words = np.zeros((s.h, s.w), "u4")
    z = np.zeros((s.h // 2, s.w // 2), "u1")
    with (maps / "basin.bin").open("rb") as f:
        assert f.read(8) == struct.pack("<4sI", b"BSN1", 1798320081)
        f.seek(64)
        raw = np.frombuffer(f.read(8192), "<u4")
        d["palette"] = np.column_stack((raw >> 16, (raw >> 8) & 255, raw & 255)).astype(
            "i4"
        )
        for col, anchor in [(66, 319763536), (67, 319979680)]:
            f.seek(8256 + 4 * (56 * 128 + col))
            (addr,) = struct.unpack("<I", f.read(4))
            assert addr == anchor
            f.seek(addr)
            head = f.read(3152)
            assert struct.unpack_from("<HH", head) == (6, 1024)
            assert np.array_equal(
                np.frombuffer(head, "<u2", 1024, 8), np.arange(1, 1025)
            )
            heights = np.frombuffer(f.read(16384), "u1").reshape(128, 128)
            colors = np.frombuffer(f.read(196608), "u1").reshape(32, 32, 8, 8, 3)
            data = colors.transpose(0, 2, 1, 3, 4).reshape(256, 256, 3)
            start = col * 256 - 18944
            x = max(s.x, start)
            w = min(s.x + s.w, start + 256) - x
            j, i, k = s.y - 3584, x - start, x - s.x
            words[:, k : k + w] = data[j : j + s.h, i : i + w].astype("u4") @ np.array(
                [1, 256, 65536], "u4"
            )
            z[:, k // 2 : (k + w) // 2] = heights[
                j // 2 : (j + s.h) // 2, i // 2 : (i + w) // 2
            ]
            assert heights.max() == 6
    assert np.array_equal(d["mask0"] > 0, words >> 20 == 3)
    assert np.array_equal(d["z0"], z)
    d["words"] = words
