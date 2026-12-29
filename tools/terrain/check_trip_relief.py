"""Independently check TRH1 against TRL1, 3DEP rasters and optional ground returns."""
import argparse
from pathlib import Path
import struct

import numpy as np
from pyproj import Transformer
from rasterio.windows import Window
from scipy.ndimage import map_coordinates

if __package__:
    from . import trip_grid as grid, trip_relief as prep
else:
    import trip_grid as grid
    import trip_relief as prep


LAND = (19198144, "55423c63a2a5460b969c1a73b426a80feed603bcebf47778253532d4c7cfd227")
SITE = struct.Struct("<4s15I")
CONTROLS = [
    (0, 642.25), (43818.50, 870.50), (62000, 797.50), (73345, 845.00),
    (86740, 1417.00), (142275.81, 283.25), (243698.85, 727.50), (292051.50, 824.50),
    (325265.30, 950.50), (359491.17, 317.75), (424916.95, 87.75), (427323.74, 91.00),
]

# Optional USGS source polygons alongside the six dated TIFFs.
PROJECTS = {
    "n35w117": "67f828c11b925d9aca747d490bdbab900c9193e6f0a39d09d2339be98bd353f8",
    "n35w118": "af028489fda8a801843335a0f522eddcf925374af2cacfbe3887b5b97219397c",
    "n35w119": "3fc156134a329fedd40e9e31bd044042e3ede03cbe6ade79f5e18784dd27fe79",
    "n36w116": "29acd3174fd89696b09c945acdbfd91d436244ddb5042fefed4adda253d34f66",
    "n36w117": "3e566d40e2d2dfbc79cc6403dd1a0509cf5438739ea5ce5e303559fc9c78b3cb",
    "n37w116": "f526bfaadc0fbf3424c51c578a6700be4f7aa39142b8818696d0a99e7ed39cae",
}


def decode(blocks):
    """Mirror the two direct lookups at a sample using independent byte arithmetic."""
    y, x = np.indices((64, 64))
    pos = ((y >> 2)*32+(x >> 1))*2
    anchors = blocks[:, pos].astype(np.int32) + 256*blocks[:, pos+1].astype(np.int32)
    delta = blocks[:, 1024:].view("i1").reshape(-1, 64, 64)
    heights = anchors+delta
    groups = delta.reshape(-1, 16, 4, 32, 2).astype(np.int16)
    span = groups.min((2, 4))+groups.max((2, 4))
    if span.min() < -1 or span.max() > 0 or heights.min() <= 0 or heights.max() >= 12000:
        raise ValueError("Unexpected TRH1 anchor or height")
    return heights.astype(np.int16)


def verified(path, land, route):
    grid.check(land, LAND[1], LAND[0])
    grid.check(path, prep.EDITION[1], prep.EDITION[0])
    packed = path.read_bytes()
    survey = land.read_bytes()
    header = SITE.unpack_from(packed)
    if (header != (b"TRH1", 35942464, 32611, 380928, 3763200, 576, 480, 512,
                   7020, 64, 5120, 8, 4, 2, 4, 0xa7743ed1)
            or header[2:9] != SITE.unpack_from(survey)[2:9]
            or grid.crc32c(survey) != header[-1] or grid.crc32c(packed) != prep.EDITION[2]):
        raise ValueError("Invalid TRH1 registration or checksum")
    ids, xy = grid.extent(route)
    if ids.tobytes() != survey[64:553024]:
        raise ValueError("TRH1 and TRL1 tile indices differ")
    coarse = np.frombuffer(survey, "<i2", offset=553024).reshape(7020, -1)[:, 1024:1280]
    blocks = np.frombuffer(packed, "u1", offset=64).reshape(7020, 5120)
    h = np.empty((7020, 64, 64), np.int16)
    for start in range(0, len(blocks), 64):
        h[start:start+64] = decode(blocks[start:start+64])
    d = blocks[:, 1024:].view("i1")
    if (h.min(), h.max(), d.min(), d.max()) != (250, 7292, -110, 109):
        raise ValueError("Unregistered elevation range")
    print("samples", h.size, "metres", h.min()*.25, h.max()*.25, "bytes", d.min(), d.max())
    return ids.astype(int), xy, h, coarse.reshape(7020, 16, 16)


def adjacent(ids, h):
    """Compare cardinal elevation changes at tile boundaries and within tiles."""
    for label, tiles, z in (("north", ids, h), ("east", ids.T, h.transpose(0, 2, 1))):
        a, b = tiles[:-1], tiles[1:]
        ok = (a != 0) & (b != 0)
        joins = abs(z[b[ok]-1, 0, :]-z[a[ok]-1, -1, :])
        counts = np.zeros(65536, np.int64)
        for start in range(0, len(z), 256):
            inside = abs(np.diff(z[start:start+256], axis=1))
            hist = np.bincount(inside.ravel())
            counts[:len(hist)] += hist
        pct = [50, 95, 99.9, 100]
        interior = np.searchsorted(counts.cumsum(), np.array(pct)*counts.sum()/100)
        print(label, "interior", interior*.25, "seam", joins.size,
              np.percentile(joins, pct)*.25)


def route_control(route, ids, h, coarse):
    s, line = grid.centreline(route)
    station = np.array([row[0] for row in CONTROLS])
    chain = np.r_[station, np.arange(0, s[-1], 8), s[-1]]
    x = ((np.interp(chain, s, line[:, 0])-380928)//8).astype(int)
    y = ((np.interp(chain, s, line[:, 1])-3763200)//8).astype(int)
    t = ids[y >> 6, x >> 6]-1
    if t.min() < 0:
        raise ValueError("Missing on-route sample")
    fine = h[t, y & 63, x & 63]*.25
    old = coarse[t, (y & 63) >> 2, (x & 63) >> 2]*.25
    if not np.array_equal(fine[:len(station)], [row[1] for row in CONTROLS]):
        raise ValueError("Drive control height mismatch")
    for i, m in enumerate(station):
        print(f"km {m/1000:7.3f}  TRH1 {fine[i]:7.2f}  TRL1 {old[i]:7.2f}")
    delta = abs(fine-old)[len(station):]
    j = len(station)+delta.argmax()
    print("route sample differences", len(delta), np.percentile(delta, [50, 95, 99, 100]),
          "max at", chain[j])
    diff = abs(coarse-h.reshape(-1, 16, 4, 16, 4).mean((2, 4)))*.25
    print("32 m site vs 16-site mean", np.percentile(diff, [50, 90, 99, 100]))
    return (np.interp(chain[len(station):], s, line[:, 0]),
            np.interp(chain[len(station):], s, line[:, 1]), fine[len(station):])


def project_checks(folder, east, north, z):
    """Inspect only the official project polygons containing on-route controls."""
    import sqlite3
    import shapely

    lon, lat = Transformer.from_crs(32611, 4326, always_xy=True).transform(east, north)
    owners = np.full(len(z), -1, int)
    projects = {}
    for key, parts in prep.pins().items():
        file = folder/(key+".gpkg")
        grid.check(file, PROJECTS[key])
        w, n = -int(key[4:]), int(key[1:3])
        sites = np.flatnonzero((w <= lon) & (lon < w+1) & (n-1 < lat) & (lat <= n))
        table = f"USGS_13_{key}_{parts[0].date}"
        query = f'SELECT geom, workpackage, p_method, collect_start, collect_end FROM "{table}"'
        db = sqlite3.connect(file.resolve().as_uri()+"?mode=ro&immutable=1", uri=True)
        try:
            for blob, name, method, start, end in db.execute(query):
                # The GeoPackage header precedes the geometry by 8 bytes and an optional envelope.
                doubles = (0, 4, 6, 6, 8)[(blob[3] >> 1) & 7]
                polygon = shapely.from_wkb(blob[8+8*doubles:])
                match = sites[shapely.intersects_xy(polygon, lon[sites], lat[sites])]
                if not len(match):
                    continue
                if method != "linear-mode lidar" or (owners[match] >= 0).any():
                    raise ValueError("Unexpected or ambiguous elevation source")
                owners[match] = projects.setdefault((name, start, end), len(projects))
        finally:
            db.close()
    if owners.min() < 0:
        raise ValueError("Unidentified elevation source")
    changes = abs(np.diff(z))[owners[1:] != owners[:-1]]
    for detail, index in projects.items():
        print(*detail, (owners == index).sum())
    print("project transitions", len(changes), "largest step", changes.max())


def audit_sources(folder, xy, h):
    """Cross-check the quantized data and sample the overlap on both sides of sheet edges."""
    ll = Transformer.from_crs(32611, 4326, always_xy=True)
    lon, lat = ll.transform(xy[:, 0]+256, xy[:, 1]+256)
    y, x = np.indices((64, 64))
    seen = np.zeros(h.shape, bool)
    total = 0
    error = 0.
    margin = .0001
    border = {}
    overlaps = []
    for key, parts in prep.pins().items():
        w, n = -int(key[4:]), int(key[1:3])
        near = (abs(lon-w-.5) < .505) & (abs(lat-n+.5) < .505)
        count = 0
        with prep.raster(folder, parts) as ds:
            for i in np.flatnonzero(near):
                u, v = ll.transform(xy[i, 0]+4+8*x, xy[i, 1]+4+8*y)
                check = ((u > w-margin) & (u < w+1+margin)
                         & (v > n-1-margin) & (v < n+margin))
                if not check.any():
                    continue
                u, v = u[check], v[check]
                a, b = ~ds.transform * (u, v)
                a, b = a-.5, b-.5
                left, top = int(a.min()), int(b.min())
                width, height = int(a.max())+2-left, int(b.max())+2-top
                surface = ds.read(1, window=Window(left, top, width, height))
                z = map_coordinates(surface, [b-top, a-left], output=np.float64, order=1)
                if not np.isfinite(z).all() or z.min() <= 0 or z.max() >= 3000:
                    raise ValueError("Bad source height")
                rim = (abs(u-np.rint(u)) < margin) | (abs(v-np.rint(v)) < margin)
                for j, value in zip(np.flatnonzero(check)[rim], z[rim]):
                    address = i*4096+j
                    if address in border:
                        overlaps.append(abs(value-border[address]))
                    else:
                        border[address] = value
                owned = (w <= u) & (u < w+1) & (n-1 < v) & (v <= n)
                if not owned.any():
                    continue
                index = np.flatnonzero(check)[owned]
                targets = h[i].ravel()[index]
                if seen[i].ravel()[index].any() or not np.array_equal(np.rint(z[owned]*4), targets):
                    raise ValueError(f"Quantization or registration error at tile {i+1} on {key}")
                error = max(error, abs(z[owned]-.25*targets).max())
                seen[i].ravel()[index] = True
                count += len(index)
        total += count
        print(key, count, flush=True)
    if not seen.all() or total != h.size or error > .125 or len(overlaps) != 8957 or max(overlaps) > .001:
        raise ValueError("Missing source samples or excessive quantization error")
    print("source matches", total, "max residual", error)
    print("sheet overlaps", len(overlaps), np.percentile(overlaps, [50, 95, 99, 100]))


def nearest(records):
    """One return per sample, with lower elevation breaking exact distance ties."""
    ix = np.lexsort((records[:, 2], records[:, 1], records[:, 0]))
    return records[ix[np.r_[True, records[ix[1:], 0] != records[ix[:-1], 0]]]]


def ground_checks(folder, ids, xy, h, coarse):
    if __package__:
        from . import trip_building_lidar as lidar, trip_building_sources as sources
    else:
        import trip_building_lidar as lidar
        import trip_building_sources as sources

    files = sources.index()
    for project in ("baker", "pass", "qa", "clark"):
        pairs = []
        for key in sorted(files):
            if not key.startswith(project+"-"):
                continue
            points = lidar.points(folder, key, files[key])
            q = points[points[:, 3] == 2]
            lidar.points.cache_clear()
            ix, iy = (q[:, 0]-380928)//8, (q[:, 1]-3763200)//8
            d2 = (q[:, 0]-(ix*8+380932))**2 + (q[:, 1]-(iy*8+3763204))**2
            ok = ((d2 <= 4) & (ix >= 0) & (ix < 576*64) & (iy >= 0) & (iy < 480*64))
            x, y = ix[ok].astype(int), iy[ok].astype(int)
            t = ids[y >> 6, x >> 6]-1
            flat = t*4096+(y & 63)*64+(x & 63)
            valid = t >= 0
            if valid.any():
                pairs.append(nearest(np.column_stack((flat[valid], d2[ok][valid], q[ok, 2][valid]))))
        table = nearest(np.concatenate(pairs))
        cell = table[:, 0].astype(int)
        t, y, x = cell >> 12, (cell >> 6) & 63, cell & 63
        delta = abs(h[t, y, x]*.25-table[:, 2])
        old = abs(coarse[t, y >> 2, x >> 2]*.25-table[:, 2])
        i = delta.argmax()
        peak = xy[t[i]] + [8*x[i]+4, 8*y[i]+4]
        print(project, len(delta), np.percentile(delta, [50, 95, 99, 100]),
              "over 3 m", int((delta > 3).sum()), "worst at", peak, "old median", np.median(old))


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("route", type=Path)
    parser.add_argument("land", type=Path)
    parser.add_argument("height", type=Path)
    parser.add_argument("--sources", type=Path, help="Pinned TRH1 National Map range folder")
    parser.add_argument("--projects", type=Path, help="Optional USGS source GeoPackages")
    parser.add_argument("--lidar", type=Path, help="Optional TRB1 public lidar folder")
    args = parser.parse_args()
    ids, xy, h, coarse = verified(args.height, args.land, args.route)
    adjacent(ids, h)
    samples = route_control(args.route, ids, h, coarse)
    if args.projects:
        project_checks(args.projects, *samples)
    if args.sources:
        audit_sources(args.sources, xy, h)
    if args.lidar:
        ground_checks(args.lidar, ids, xy, h, coarse)


if __name__ == "__main__":
    main()
