"""Pack the surveyed towns, hotel towers and Los Angeles buildings along I-15."""
import argparse
from collections import Counter, defaultdict
from pathlib import Path
import struct

import numpy as np
import pyproj
import shapely as sh

if __package__:
    from . import (check_la_basin as basin, check_la_buildings as lab, check_la_roofs as roofs,
                   la_basin_stage as stage, la_buildings, outer_source, trip_building_lidar as lidar,
                   trip_building_sources as src)
else:
    import check_la_basin as basin
    import check_la_buildings as lab
    import check_la_roofs as roofs
    import la_basin_stage as stage
    import la_buildings
    import outer_source
    import trip_building_lidar as lidar
    import trip_building_sources as src

WEST, SOUTH, EAST, NORTH = 380000, 3760000, 670000, 4005000
NX, NY = (EAST-WEST)//250, (NORTH-SOUTH)//250
RADIUS = 800
STEP = 20
LA, SB, NV = 0, 1, 2
UTM = pyproj.Transformer.from_crs(4326, 32611, always_xy=True)


# Six-lane portions in I15B. Cover approach tapers, length rounding and
# the full endpoint segments. A smaller carriageway has at most five lanes.
SIX = ((1343.05, 3090), (9200, 11365), (72977, 73162), (374105, 376255),
       (393110, 397720), (420320, 422300.25))


class Corridor:
    """Select by exact midpoint distance and check the entire ground silhouette."""
    def __init__(self, xy, section):
        self.road = sh.STRtree(sh.linestrings(np.stack([xy[:-1], xy[1:]], axis=1)))
        self.gaps = np.array([4, 6, 10, 6, 10, 10, 6, 4])[section[:-1]]
        # 2.5 or 3.5 lane pitches of 3.66 m plus the 2.50 m outer shoulder.
        # The last urban inside edge is narrower. No through lane is inferred
        # for route use outside this fixed simulation.
        s = np.r_[0, np.linalg.norm(np.diff(xy, axis=0), axis=1).cumsum()]
        self.pavement = np.full(len(xy)-1, 12.)
        for start, stop in SIX:
            self.pavement[(s[:-1] <= stop+60) & (s[1:] >= start-60)] = 15.5

    def distance(self, x, y):
        sites = sh.points(x, y)
        return sh.distance(sites, self.road.geometries[self.road.nearest(sites)])

    def clear(self, shapes, shoulders=False):
        shapes = np.asarray(shapes)
        keep = np.ones(len(shapes), bool)
        limits = self.pavement if shoulders else self.gaps
        i, j = self.road.query(shapes, predicate="dwithin", distance=16)
        d = sh.distance(shapes[i], self.road.geometries[j])
        keep[i[d < limits[j]]] = False
        return keep


def key(east, north, source):
    if not WEST <= east < EAST or not SOUTH <= north < NORTH:
        raise ValueError("Tile outside the travel survey")
    cell = (east-WEST)//250 + NX*((north-SOUTH)//250)
    return cell*4 + source


def basin_tiles(raw, ed, road):
    nx, ny = ed.header()[10:12]
    table = np.frombuffer(raw, count=8*nx*ny, offset=64, dtype="<u2").reshape(-1, 8)
    ids = np.flatnonzero(table[:, 2])
    x, y = ed.extent[0]+250*(ids % nx), ed.extent[1]+250*(ids//nx)
    # Farthest corner of a 250 m tile lies less than 177 m from its centre.
    for i in np.flatnonzero(road.distance(x+125, y+125) <= RADIUS+177):
        yield int(ids[i]), int(x[i]), int(y[i])


def decode(raw, start, x, y):
    span, n, bits, dx, dy, color = basin.BUILDING.unpack_from(raw, start)
    p = start+10
    lengths = (n,)
    if not n:
        count, = struct.unpack_from("<H", raw, p)
        lengths = struct.unpack_from(f"<{count}H", raw, p+2)
        p += 2+count*2
    stride = basin.WIDE if bits & 32768 else basin.NARROW
    paths = []
    for length in lengths:
        end = p+stride.size*length
        ring = [(x+(dx+u)*.5, y+(dy+v)*.5) for u, v in stride.iter_unpack(raw[p:end])]
        paths.append(ring + ring[:1])
        p = end
    shape = sh.Polygon(paths[0]) if len(paths) == 1 else sh.build_area(sh.MultiLineString(paths))
    return p, shape, bits & 4095


def atlas_rows(folder, road):
    """Keep registered LAH1 bytes, heights, holes and RGB565 exactly."""
    for name, ed in (("buildings", basin.CORE), ("ring", basin.RING)):
        raw = basin.verified(folder/f"la-basin-{name}.bin", ed)
        for cell, x, y in basin_tiles(raw, ed, road):
            pos, count, *_ = basin.TILE.unpack_from(raw, 64+16*cell)
            for _ in range(count):
                start = pos
                pos, shape, dm = decode(raw, start, x, y)
                if dm:
                    yield shape, key(x, y, LA), raw[start:pos]


def outline(shape, dm, source):
    """Honor topology, height and survey area after half-metre registration."""
    if not 20 <= dm <= 4000 or shape.area < 15 or not shape.is_valid:
        return None
    parts = list(sh.get_parts(sh.orient_polygons(shape, exterior_cw=True)))
    if not parts or any(p.geom_type != "Polygon" for p in parts):
        return None
    loops = []
    for p in parts:
        for ring in [p.exterior, *p.interiors]:
            path = stage.quantize(list(ring.coords))
            if len(path) < 3:
                return None
            loops.append(path)
    flat = [p for ring in loops for p in ring]
    if len(flat) > 640:
        return None
    ends = [ring+[ring[0]] for ring in loops]
    simple = len(loops) == 1
    plan = sh.Polygon(ends[0]) if simple else sh.build_area(sh.MultiLineString(ends))
    if not plan.is_valid or plan.is_empty or len(sh.get_rings(sh.get_parts(plan))) != len(loops):
        return None
    plan = sh.transform(plan, lambda xy: xy*.5)
    if abs(plan.area-shape.area) > max(3, .13*shape.area):
        return None
    x, y = zip(*flat)
    lo, hi = min(x), min(y)
    w, h = max(x)-lo, max(y)-hi
    e, n = (lo*2+w)//1000*250, (hi*2+h)//1000*250
    if (min(lo-2*e, hi-2*n) < -1000 or max(lo+w-2*e, hi+h-2*n) > 1500):
        return None
    span = min(255, max((max(w, h)+1)//2, (dm+9)//10))
    count = len(flat) if simple and len(flat) <= 255 else 0
    wide = max(w, h) > 255
    data = basin.BUILDING.pack(span, count, dm | (32768 if wide else 0), lo-2*e, hi-2*n, 0)
    if not count:
        data += struct.pack(f"<{1+len(loops)}H", len(loops), *map(len, loops))
    pair = basin.WIDE if wide else basin.NARROW
    data += b"".join(pair.pack(a-lo, b-hi) for a, b in flat)
    return plan, key(e, n, source), data


def county_shapes(folder):
    """Retain numeric county outlines, excluding addresses and ownership fields."""
    for f in src.pages(folder):
        a = f["attributes"]
        paths = f["geometry"]["rings"]
        shape = (sh.Polygon(paths[0]) if len(paths) == 1 else
                 sh.build_area(sh.MultiLineString(paths)))
        area = a["Area"]*.3048**2
        if abs(area-shape.area) > max(2, .025*area):
            continue
        yield shape, a["Height"]*.3048, a["Elevation"]*.3048


def county_rows(folder):
    data = list(county_shapes(folder))
    shapes = np.asarray([row[0] for row in data])
    measured = lidar.measure(shapes, folder, "qa")
    ok = measured[:, 0] > 0
    if ok.sum() < 40:
        raise ValueError("Insufficient independent support for the survey units")
    observed = np.array([row[1] for row in data])[ok]
    difference = np.abs(observed-measured[ok, 0]*.1)
    print("Height check n and median, P90 error", len(difference), np.quantile(difference, [.5, .9]))
    if np.median(difference) > 1.25:
        raise ValueError("Unexpected county height units or registration")
    for shape, h, _ in data:
        row = outline(shape, round(h*10), SB)
        if row is not None:
            yield row


def mapped(folder, road):
    for table in outer_source.groups(folder):
        shapes = sh.from_wkb(table["geometry"].to_numpy(zero_copy_only=False))
        xy = sh.get_coordinates(sh.centroid(shapes))
        # This cut lies in the empty space between Baker and the county survey.
        candidates = np.flatnonzero((xy[:, 0] < -115.14) & (xy[:, 0] > -116.50) & (xy[:, 1] < 36.14))
        if not len(candidates):
            continue
        ids = candidates[road.distance(*UTM.transform(*xy[candidates].T)) <= RADIUS+250]
        if not len(ids):
            continue
        items = table.take(ids).drop(["geometry"]).to_pylist()
        for g, row in zip(sh.transform(shapes[ids], UTM.transform, interleaved=False), items):
            origin = row["sources"]
            if not origin or origin[0]["property"] or any(
                    s["dataset"] not in ("OpenStreetMap", "Microsoft ML Buildings") or
                    s["license"] != "ODbL-1.0" for s in origin):
                raise ValueError("Unreviewed building provenance")
            osm = origin[0]["dataset"] == "OpenStreetMap"
            if (not g.is_valid or g.area < 15 or row["is_underground"] or
                    (row["min_height"] or 0) > 0 or row["class"] in
                    ("construction", "demolished", "proposed", "roof", "shelter", "ruins") or
                    not osm and (origin[0]["confidence"] or 0) < .90):
                continue
            # Only an explicit map tag can substitute for missing lidar.
            direct = osm and not any(s["property"] == "/properties/height" for s in origin)
            dm = round((row["height"] or 0)*10) if direct else 0
            yield g, dm, bool(row["has_parts"]), osm


def northern_rows(folder, ranges, road):
    """Keep registered higher towers inside their lower podiums, never partial duplicates."""
    data = list(mapped(ranges, road))
    shapes = np.asarray([q[0] for q in data])
    bounds = sh.bounds(shapes)
    dist = road.distance(*((bounds[:, 2:]+bounds[:, :2])*.5).T)
    use = np.flatnonzero((dist <= RADIUS+1) & road.clear(shapes))
    shapes = shapes[use]
    data = [data[k] for k in use]
    elevations = {}
    for project in ("baker", "pass", "clark"):
        elevations.update(lidar.measure_levels(shapes, folder, project))
    stacks = []
    for k, (g, dm, parts, osm) in enumerate(data):
        layers = elevations.get(k, [])
        explicit = bool(dm and not parts)
        if explicit and len(layers) < 2:
            layers = [(dm, g)]
        elif parts and len(layers) < 2:
            continue
        if not layers:
            continue
        solids = []
        for height, shape in layers:
            row = outline(shape, height, NV)
            if solids and (not row or not solids[-1][0].covers(row[0])):
                # A clipped half-metre grid vertex can round outward by
                # sqrt(.25**2 + .25**2). Leave room for that displacement.
                margin = sh.buffer(solids[-1][0], -.5, join_style="mitre")
                piece = sh.intersection(margin, shape)
                if piece.area < .65*shape.area:
                    break
                row = outline(piece, height, NV)
                if not row or not solids[-1][0].covers(row[0]):
                    break
            if not row:
                break
            solids.append(row)
        if not solids or len(layers) > 1 and len(solids) < 2:
            if not explicit:
                continue
            row = outline(g, dm, NV)
            if not row:
                continue
            solids = [row]
        stacks.append((solids, explicit and len(solids) == 1, osm))
    stacks.sort(key=lambda row: (-row[0][0][0].area, not row[1], not row[2]))
    bases = np.array([stack[0][0] for stack, _, _ in stacks])
    tree = sh.STRtree(bases)
    accepted = {}
    stats = Counter()
    for k, (solids, direct, osm) in enumerate(stacks):
        site = bases[k]
        height = basin.BUILDING.unpack_from(solids[0][2])[2] & 4095
        for other in tree.query(site):
            if other not in accepted:
                continue
            common = site.intersection(bases[other]).area
            if common > 0 and (common < .98*site.area or height < accepted[other]+20):
                stats["intersecting sites"] += 1
                break
        else:
            accepted[k] = height
            stats["mapped" if direct else "lidar"] += 1
            stats["additional tiers"] += len(solids)-1
            yield from solids
    print("Northern height sources", stats)


def select(rows, road, prior=None):
    shapes = np.array([r[0] for r in rows])
    bounds = sh.bounds(shapes)
    x, y = ((bounds[:, 2:] + bounds[:, :2])*.5).T
    close = road.distance(x, y) <= RADIUS
    safe = road.clear(shapes, shoulders=True)
    keep = close & safe
    print("Candidates, within 800 m, pavement conflicts", len(rows), close.sum(), (close & ~safe).sum())
    if prior is not None:
        index = sh.STRtree(prior)
        left, right = index.query(shapes, predicate="intersects")
        hits = sh.area(sh.intersection(shapes[left], prior[right])) > 0
        keep[left[hits]] = False
        print("Earlier footprints", len(set(left[hits])))
    return [rows[k] for k in np.flatnonzero(keep)]


def pack(rows, city, colors):
    groups = defaultdict(list)
    for g, index, body in rows:
        groups[index].append((g, body))
    offsets = bytearray()
    blocks = bytearray()
    first = 64+STEP*len(groups)
    for index in sorted(groups):
        cell = index//4
        x, y = WEST+250*(cell % NX), SOUTH+250*(cell//NX)
        current = sorted(groups[index], key=lambda r: (-r[1][0], r[1]))
        peak = max(basin.BUILDING.unpack_from(blob)[2] & 4095 for g, blob in current)
        boxes = np.array([g.bounds for g, blob in current])
        bounds = np.r_[boxes[:, :2].min(axis=0), boxes[:, 2:].max(axis=0)]
        box = np.rint(2*(bounds-[x, y, x, y])).astype(int)
        offsets += struct.pack("<IIHH4h", index, first+len(blocks), len(current), peak, *box)
        blocks += b"".join(blob for g, blob in current)
    start = first+len(blocks)
    header = basin.HEADER.pack(b"TRB1", start+len(city)+len(colors), 32611, WEST, SOUTH,
                               EAST, NORTH, 250, NX, NY, 2, RADIUS, len(rows), len(groups),
                               start, start+len(city))
    print("TRB1 header", basin.HEADER.unpack(header))
    return header+offsets+blocks+city+colors


def main():
    p = argparse.ArgumentParser(description=__doc__)
    for arg in ("route", "atlas", "source", "ranges", "output"):
        p.add_argument(arg, type=Path)
    args = p.parse_args()
    if args.output.resolve().is_relative_to(Path(__file__).resolve().parents[2]):
        raise ValueError("Keep numeric packs outside the checkout")
    road = Corridor(*src.alignment(args.route))
    city = lab.verified(args.atlas/"la-buildings.bin", lab.CITY)
    colors = roofs.verified(args.atlas/"la-roofs.bin")
    la = select(list(atlas_rows(args.atlas, road)), road)
    sb = select(list(county_rows(args.source)), road, np.asarray([r[0] for r in la]))
    nv = select(list(northern_rows(args.source, args.ranges, road)), road)
    print("Accepted before Civic", len(la), len(sb), len(nv))
    data = pack(la+sb+nv, city, colors)
    args.output.mkdir(exist_ok=True, parents=True)
    la_buildings.write_pack(args.output/"trip-buildings.bin", data)


if __name__ == "__main__":
    main()
