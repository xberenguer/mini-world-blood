"""Rebuild the LAX apron rings and possible lighting positions from public data.

Read the pinned OSM gate survey and Los Angeles B23 USGS lidar only.
No photographs, observations or runtime data files are needed by Blood.
The survey can locate a high return. It cannot identify a lamp or its aim.
"""
import argparse
import hashlib
import json
from pathlib import Path
import re

import laspy
import numpy as np
from pyproj import Transformer
from scipy.ndimage import binary_dilation, distance_transform_edt, label, uniform_filter
from scipy.spatial import cKDTree
import shapely as sh

if __package__:
    from . import la_basin_county, la_sources, lax_osm, lax_stands
else:
    import la_basin_county, la_sources, lax_osm, lax_stands


ROOT = Path(__file__).resolve().parents[2]
ORIGIN = np.array([la_sources.EAST, la_sources.NORTH])
CLOUD = "3cb4b499fdf4afc607d70f122686502f3a3da71a77bcc0a77e7b49d065679863"
GRID = Transformer.from_crs(4326, 32611, always_xy=True)
GRID_TO_WEB = Transformer.from_crs(32611, 3857, always_xy=True)
WEB_TO_GRID = Transformer.from_crs(3857, 32611, always_xy=True)


def xy(node):
    return GRID.transform(node["lon"], node["lat"]) - ORIGIN


def apron_rings(rows):
    for row in rows:
        if row["tags"].get("aeroway") != "apron":
            continue
        for part in row.get("members", [row]):
            vertices = np.array([xy(a) for a in part["geometry"]])
            if part.get("role", "outer") != "outer" or not np.array_equal(vertices[0], vertices[-1]):
                raise ValueError("Review changed apron topology")
            ring = sh.set_precision(sh.Polygon(vertices).simplify(0.35), 0.25)
            if not ring.is_valid or ring.geom_type != "Polygon" or ring.interiors:
                raise ValueError("Invalid apron")
            yield ring, row["tags"].get("surface") == "asphalt"


def lead_ins(stations, apron):
    # Use precisely the parking renderer’s quantized nose and inward axis.
    # Work lighting stays in place when a stand is empty.
    for station in stations:
        unit = np.array(station.direction)
        center = np.array(station.nose) - 18 * unit
        if not apron.contains(sh.Point(center)):
            raise ValueError(f"Stand {station.ref} outside apron")
        yield center, unit


def cached(folder, key, download):
    file = folder / key
    if file.is_symlink() or file.parent.is_symlink() or file.resolve().is_relative_to(ROOT):
        raise ValueError("Use a regular cache outside the source tree")
    if not file.exists() and download:
        raw = la_basin_county.retrieve(la_sources.USGS.removesuffix("ept-data/") + key, 2 << 20)
        file.parent.mkdir(parents=True, exist_ok=True)
        with file.open("xb") as stream:
            stream.write(raw)
    if not file.is_file() or file.stat().st_size > 2 << 20:
        raise ValueError("Unexpected point-cloud object")
    return file


def nodes(folder, sites, download):
    # B23 EPT bounds in Web Mercator. The 84-unit box covers a 67 m
    # UTM search radius at this latitude, including terminal roofs.
    extent = json.loads(cached(folder, "ept.json", download).read_bytes())["bounds"]
    if extent != [-13350801, 3910051, -125612, -13096209, 4164643, 128980]:
        raise ValueError("Changed USGS root bounds")
    gates = np.array(GRID_TO_WEB.transform(*(sites + ORIGIN).T)).T
    todo = ["0-0-0-0"]
    seen = set()
    keys = []
    while todo:
        key = todo.pop()
        if key in seen or len(seen) > 16:
            raise ValueError("Unexpected hierarchy")
        seen.add(key)
        page = cached(folder, f"ept-hierarchy/{key}.json", download)
        for k, count in json.loads(page.read_bytes()).items():
            if not re.fullmatch(r"\d+(-\d+){3}", k):
                raise ValueError("Invalid EPT key")
            depth, x, y, z = map(int, k.split("-"))
            span = (extent[3] - extent[0]) / (2 ** depth)
            lo = np.array(extent[:3]) + span * np.array([x, y, z])
            hi = lo + span
            if hi[2] < 18 or lo[2] > 93:
                continue
            if not np.any(np.all((gates > lo[:2] - 84) & (gates < hi[:2] + 84), axis=1)):
                continue
            if count == -1:
                todo.append(k)
            elif depth >= 6:
                keys.append(k)
    if len(keys) != 684:
        raise ValueError("Changed USGS node selection")
    digest = hashlib.sha256()
    files = []
    for k in sorted(keys, key=lambda key: tuple(map(int, key.split("-")))):
        file = cached(folder, f"ept-data/{k}.laz", download)
        raw = file.read_bytes()
        digest.update(f"{k} {len(raw)} {hashlib.sha256(raw).hexdigest()}\n".encode())
        files.append(file)
    if digest.hexdigest() != CLOUD:
        raise ValueError("Changed USGS point-cloud edition")
    return files


def neighborhood(file, tree):
    sample = laspy.read(file, laz_backend=laspy.LazBackend.Lazrs)
    points = np.array(WEB_TO_GRID.transform(np.asarray(sample.x), np.asarray(sample.y))).T - ORIGIN
    nearby = np.all((points >= [-17955, -12613]) & (points <= [-14032, -11507]), axis=1)
    nearby[nearby] = tree.query(points[nearby], distance_upper_bound=67.0)[0] < 67.0
    return np.column_stack([points[nearby], np.asarray(sample.z)[nearby],
                            np.asarray(sample.classification)[nearby]]).astype(np.float32)


def relative(points):
    # Ground elevation is the 3 x 3 neighborhood mean of 3 m cells
    # with at least five class-2 returns. Fill gaps by nearest cell.
    x, y, z, cls = points.T
    nx, ny = 1320, 384
    flat = np.floor((y + 12620) / 3).astype(int) * nx + np.floor((x + 17960) / 3).astype(int)
    ground = cls == 2
    total = np.bincount(flat[ground], z[ground], minlength=nx * ny).reshape(ny, nx)
    counts = np.bincount(flat[ground], minlength=nx * ny).reshape(ny, nx)
    elevation = total / np.maximum(1, counts)
    nearest = distance_transform_edt(counts < 5, return_distances=False, return_indices=True)
    level = uniform_filter(elevation[tuple(nearest)], size=3)
    return (z - level.ravel()[flat]).astype(np.float32)


def clusters(points, height, tree, cutoff):
    # Split compact groups above several heights to separate a possible
    # head from a nearby concourse. Fit the long axis of each top band.
    elevated = (height > cutoff) & (points[:, 3] == 1)
    x, y = points[elevated, :2].T
    above = height[elevated]
    u = np.floor(2 * (x + 17960)).astype(int)
    v = np.floor(2 * (y + 12620)).astype(int)
    cells = np.zeros((2260, 7954), bool)
    cells[v, u] = True
    neighbors = np.ones((3, 3), bool)
    components, _ = label(binary_dilation(cells, structure=neighbors), structure=neighbors)
    groups = components[v, u]
    counts = np.bincount(groups)
    start = np.r_[0, np.cumsum(counts)]
    order = groups.argsort()
    for i in np.flatnonzero((counts >= 15) & (counts <= 180)):
        group = order[start[i]:start[i+1]]
        crest = np.percentile(above[group], 90)
        top = group[above[group] > crest - 1.30]
        if len(top) < 15 or max(above[group]) > 26 or crest < cutoff + 0.32:
            continue
        cloud = np.column_stack((x[top], y[top])).astype(float)
        center = cloud.mean(0)
        if tree.query(center)[0] > 36:
            continue
        h = np.median(above[top])
        _, axes = np.linalg.eigh(np.cov(cloud.T))
        length, width = np.ptp(cloud @ axes[:, 1]), np.ptp(cloud @ axes[:, 0])
        if h >= 15.5 and 2.1 <= length < 5.8 and 0.3 < width <= min(2.15, 0.61 * length):
            axis = axes[:, 1] * (1 if axes[0, 1] >= 0 else -1)
            yield center, h, axis, length


def supports(points, tree):
    h = relative(points)
    selected = []
    for cutoff in (14, 16, 18, 20, 22):
        for candidate in clusters(points, h, tree, cutoff):
            if not any(np.linalg.norm(candidate[0] - q[0]) < 3 for q in selected):
                selected.append(candidate)
    return sorted(selected, key=lambda row: tuple(row[0]))


def associate(stands, heads):
    beams, matches = [], set()
    nominal = np.median([p[1] for p in heads])
    for at, direction in stands:
        opts = []
        for i, (head, h, axis, length) in enumerate(heads):
            delta = head - at
            forward = delta @ direction
            side = abs(delta @ [-direction[1], direction[0]])
            skew = abs(axis @ direction)
            if not 15 <= forward <= 75 or side > 46 or np.linalg.norm(delta) > 78 or skew > 0.74:
                continue
            cost = 0.45 * (forward - 42)**2 + side**2 + 500 * skew + 45 * abs(length - 4.2)
            opts.append((cost, i))
        if opts:
            _, i = min(opts)
            matches.add(i)
            head, h = heads[i][:2]
        else:
            head, h = at + direction * 44, nominal
        beams.append((at, head, h, bool(opts)))
    return beams, [heads[i] for i in sorted(matches)]


def pack(point):
    e, n = np.rint((point + [18000, 13600]) * 4).astype(int)
    if min(e, n) < 0 or max(e, n) > 65535:
        raise ValueError("Outside local apron grid")
    return int((n << 16) | e)


def table(name, words):
    lines = [f"priv fn lax_{name}_data()->[u32;{len(words)}] {{", "    ["]
    for i in range(0, len(words), 9):
        values = ",".join(f"0x{w:08x}" for w in words[i:i+9])
        lines.append("        " + values + ("," if i + 9 < len(words) else ""))
    return "\n".join([*lines, "    ]", "}"])


def render(rings, beams, heads):
    geometry = []
    for ring, asphalt in rings:
        coords = np.array(ring.exterior.coords)[:-1]
        if not 3 <= len(coords) <= 640:
            raise ValueError("Polygon exceeds LA column capacity")
        geometry.extend([len(coords) | (int(asphalt) << 16), pack(coords.min(0)), pack(coords.max(0))])
        geometry.extend(map(pack, coords))
    lights, bars = [], []
    for at, head, h, matched in beams:
        lights.extend([pack(at), pack(head), round(10 * h) | (int(matched) << 16)])
    for head, h, axis, length in heads:
        bars.extend([pack(head - axis * length / 2), pack(head + axis * length / 2), round(10 * h)])
    return "\n\n".join(["namespace projector",
        "// Generated by tools/terrain/lax_apron.py. See tools/terrain/LAX-APRON.md.\n"
        "// OpenStreetMap contributors, ODbL 1.0. USGS 3DEP CA Los Angeles 1 B23.",
        table("apron", geometry), table("beam", lights), table("head", bars)]) + "\n"


def generate(snapshot, folder, download=False):
    rows = lax_osm.elements(snapshot)
    rings = list(apron_rings(rows))
    area = sh.union_all([p for p, _ in rings])
    gates, ways = lax_stands.survey(snapshot)
    sites = np.array([pt.coords[0] for group in gates.values() for pt in group])
    tree = cKDTree(sites)
    data = np.vstack([neighborhood(p, tree) for p in nodes(folder, sites, download)])
    sources = supports(data, tree)
    stands = lead_ins(lax_stands.matches(gates, ways), area)
    beams, bars = associate(stands, sources)
    print(len(rings), "rings,", round(area.area), "square metres,", len(sites), "gate nodes")
    print(len(data), "returns,", len(sources), "candidates,", len(bars), "associated elevated bars")
    print(len(beams), "service areas,", sum(b[3] for b in beams), "with nearby candidates")
    return render(rings, beams, bars)


if __name__ == "__main__":
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("snapshot", type=Path)
    ap.add_argument("folder", type=Path)
    ap.add_argument("--download", action="store_true")
    ap.add_argument("--output", type=Path, help="Write a new source file instead of comparing")
    args = ap.parse_args()
    result = generate(args.snapshot, args.folder, args.download)
    if args.output:
        with args.output.open("x") as out:
            out.write(result)
    elif result != (ROOT / "src/laxapronsurvey.blood").read_text():
        raise SystemExit("The LAX apron survey has changed")
