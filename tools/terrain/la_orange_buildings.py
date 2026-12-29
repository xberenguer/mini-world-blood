"""Prepare the optional LAH1 Orange County district from public numeric data."""
import argparse
from collections import Counter, defaultdict
import hashlib
import json
from pathlib import Path

import numpy as np
import shapely as sh

if __package__:
    from . import (check_la_basin as wire, check_la_basin_color as reader,
                   la_basin_buildings as model, la_basin_heights as heights,
                   la_basin_stage as stage, la_buildings, la_orange_sources as sources)
else:
    import check_la_basin as wire
    import check_la_basin_color as reader
    import la_basin_buildings as model
    import la_basin_heights as heights
    import la_basin_stage as stage
    import la_buildings
    import la_orange_sources as sources

GROUND = "6c2a34c7708be956132daeac0200a31249ce3a7603b6d7b9bf8c877c64f57baa"
STREETS = "1737d176752c3f37b7a3ea4947d5d44d993255d6c5e6f4fb016a769f2ede11b7"


def pinned(path, size, sha):
    if path.is_symlink() or path.stat().st_size != size:
        raise ValueError(f"Wrong input size for {path.name}")
    raw = path.read_bytes()
    if hashlib.sha256(raw).hexdigest() != sha:
        raise ValueError(f"Unexpected regional edition {path.name}")
    return raw


def convert(item):
    # LAH1 staging expects international feet, OC uses US survey feet.
    scale = 1200 / (3937*.3048)
    fields = item["attributes"]
    attrs = dict(OBJECTID=fields["OBJECTID"], DATE_="2011",
                 HEIGHT=(fields["Height"] or 0)*scale, AREA=fields["Shape__Area"]*scale*scale)
    return dict(attributes=attrs, geometry=item["geometry"])


def cells(folder):
    bins = defaultdict(bytearray)
    reserved = set()
    stats = Counter()
    for page in sources.pages(folder):
        for source in json.loads(page):
            entry = stage.feature(convert(source), reserved)
            if isinstance(entry, str):
                stats[entry] += 1
                continue
            sector, body = entry
            if sector % 32 < 18 or sector // 32 >= 12:
                stats["outside Orange grid"] += 1
                continue
            bins[sector].extend(body)
            stats["staged"] += 1
    print("Early decisions", sorted(stats.items()), flush=True)
    return bins


def county_border(folder):
    shape = sh.build_area(sh.MultiLineString(sources.boundary(folder)))
    if not shape.is_valid or shape.is_empty:
        raise ValueError("Invalid Orange County boundary")
    return sh.transform(shape, lambda xy: xy*2)


def existing(folder, county):
    """Load whole roofs, including unobserved ones, from both prior LAH1 files."""
    keep = []
    search = sh.buffer(county, 6)  # 3 m candidate search, exact 2 m test below.
    sh.prepare(search)
    for name, edition in (("la-basin-buildings.bin", wire.CORE), ("la-basin-ring.bin", wire.RING)):
        raw = pinned(folder / name, edition.size, edition.sha256)
        cols, rows = edition.header()[10:12]
        tiles = np.frombuffer(raw, dtype="<i2", count=rows*cols*8, offset=64).reshape(-1, 8)
        active = np.flatnonzero(tiles[:, 2] > 0)
        x = (active % cols)*250 + edition.extent[0]
        y = (active//cols)*250 + edition.extent[1]
        bounds = tiles[active, 4:8].astype("i8")
        bounds[:, [0, 2]] += x[:, None]*2
        bounds[:, [1, 3]] += y[:, None]*2
        for i in np.flatnonzero(sh.intersects(search, sh.box(*bounds.T))):
            records = reader.colored(raw, int(active[i]), int(x[i]), int(y[i]), observed_only=False)
            keep.extend(poly for poly, *_ in records if search.intersects(poly))
    return sh.STRtree(keep)


def streets(path, sectors=None):
    """Decode published LRS1 centerlines in the same half-metre grid."""
    raw = pinned(path, 5319704, STREETS)
    starts = np.frombuffer(raw, offset=64, count=768*6+1, dtype="<u4")
    records = np.frombuffer(raw, offset=18500, dtype=[("low", "<u4"), ("high", "<u2")])
    tiles = np.repeat(np.arange(len(starts)-1)//6, np.diff(starts).astype(int))
    # Include the neighbouring 4 km sectors for overhanging footprints.
    if sectors is None:
        keep = (tiles % 32 >= 17) & (tiles//32 <= 12)
    else:
        selected = {s+dx+32*dy for s in sectors for dx in (-1, 0, 1)
                    for dy in (-1, 0, 1) if 0 <= s % 32+dx < 32}
        keep = np.isin(tiles, sorted(selected))
    tiles, records = tiles[keep], records[keep]
    low, high = records["low"], records["high"].astype("u4")
    a, b = low & 2047, (low >> 11) & 2047
    c, d = (low >> 22) | ((high & 1) << 10), (high >> 1) & 2047
    e = 2*(320000+4000*(tiles % 32))
    n = 2*(3712000+4000*(tiles//32))
    xy = np.column_stack((e+4*a, n+4*b, e+4*c, n+4*d)).reshape(-1, 2, 2)
    return sh.STRtree(sh.linestrings(xy))


def road_conflicts(tree, world):
    """Test through crossings, allowing edge touches at regional precision."""
    left, right = tree.query(world, predicate="intersects")
    inset = sh.buffer(world[left], -2)  # move 1 m in from the footprint boundary
    length = sh.length(sh.intersection(inset, tree.geometries[right]))
    # Sum segments to make the rule independent of road splitting.
    return np.flatnonzero(np.bincount(left, weights=length, minlength=len(world)) > 4)


def ground(path):
    data = pinned(path, 58372868, GROUND)
    kind = np.frombuffer(data, dtype="<u2", offset=64, count=12000000).reshape(3000, 4000)
    kind = (kind >> 12).astype("u1")
    built = np.pad(kind == 5, 1)
    near = np.zeros_like(kind, bool)
    for y in range(3):
        for x in range(3):
            near |= built[y:y+3000, x:x+4000]
    return kind, near


def supported(kind, near, multiple, raised):
    """Mixed 32 m land cover needs additional evidence at water or isolated sites."""
    return np.where(kind == 8, near & multiple & raised, near | (multiple & raised))


def corroborated(cloud, shape, dm):
    """Reject rare spikes and high returns that continue across neighbouring lots.

    A 2011 flight contains a second elevated band approximately 200 m
    above a hillside. Compare the share of elevated returns within the
    outline with the share outside its bounding box in the same 20 m
    sample. This extra contrast test is limited to slender spires.
    """
    if not heights.supported(cloud, shape, dm):
        return False
    x, y, z, label = cloud.T
    a, b, c, d = shape.bounds
    local = (x >= a-40) & (x <= c+40) & (y >= b-40) & (y <= d+40)
    outside = local & ~((x > a) & (x < c) & (y > b) & (y < d))
    delta = z - np.median(z[outside & (label == 2)])
    returns = (label == 1) | (label == 6)
    inside = returns & sh.contains_xy(shape, x, y)
    high = (delta >= dm*5.5) & (delta < dm*14.5+1000)
    confirmed = int((high & inside).sum())
    count = int(inside.sum())
    if 10*confirmed < count:
        return False
    if dm <= 15*max(c-a, d-b):
        return True
    nearby = returns & outside
    return (nearby.any() and
            confirmed*int(nearby.sum()) > 2*int((high & nearby).sum())*count)


def without_collisions(rows, world, valid, colors, multiple):
    """Keep touching neighbours. Prioritize supported masses over small slivers."""
    ids = np.flatnonzero(valid)
    shapes = world[ids]
    a, b = sh.STRtree(shapes).query(shapes, predicate="intersects")
    match = a < b
    a, b = ids[a[match]], ids[b[match]]
    positive = sh.area(sh.intersection(world[a], world[b])) > 0
    contacts = defaultdict(set)
    for i, j in zip(a[positive], b[positive]):
        contacts[i].add(j)
        contacts[j].add(i)

    def confidence(i):
        return (bool(rows[i, 8] & 4095), bool(multiple[i]), bool(colors[i]),
                world[i].area, -int(rows[i, 0]))

    for i in sorted(contacts, key=confidence, reverse=True):
        if valid[i]:
            valid[list(contacts[i])] = False


class Borders:
    """Preserve the first sector's geometry across every 4 km boundary."""
    def __init__(self):
        self.stored = {}

    def reserve(self, sector, boxes, world, valid):
        neighbours = [self.stored[k] for k in (sector-1, sector-33, sector-32, sector-31)
                      if k in self.stored]
        # A 500 m per-tile projection margin is enforced by the wire reader.
        if np.nanmin(boxes[:, :2]) < -1000 or np.nanmax(boxes[:, 2:]) > 9000:
            raise ValueError("Sector overhang exceeds Orange County guard")
        edge = np.any(boxes[:, :2] <= 1000, axis=1) | np.any(boxes[:, 2:] >= 7000, axis=1)
        if neighbours:
            previous = sh.STRtree(np.concatenate(neighbours))
            ids = np.flatnonzero(valid & edge)
            a, b = previous.query(world[ids], predicate="intersects")
            conflict = sh.area(sh.intersection(world[ids[a]], previous.geometries[b])) > 0
            valid[ids[a[conflict]]] = False
        self.stored[sector] = world[valid & edge]
        self.stored.pop(sector-33, None)


class Orange:
    def __init__(self, survey, regional, atlas, prior):
        self.county = county_border(survey)
        sh.prepare(self.county)
        self.prior = existing(prior, self.county)
        self.kind, self.near = ground(atlas / "la-basin.bin")
        self.streets = streets(atlas / "la-regional-roads.bin")
        self.samples = model.Observations(regional)
        self.peaks = heights.PeakSurvey(survey, sources.peaks(), "point", corroborated)
        self.borders = Borders()
        self.bins = cells(survey)

    def records(self, sector, stats):
        if sector not in self.bins:
            return {}
        raw = self.bins.pop(sector)
        rows, shapes = model.parse(raw)
        valid = model.clean(rows, shapes, stats)
        bx, by = sector % 32, sector//32
        west, south = 320000+4000*bx, 3712000+4000*by
        world = sh.transform(shapes, lambda xy: xy+[2*west, 2*south])
        within = sh.covers(self.county, world)
        stats["outside county"] += int((valid & ~within).sum())
        valid &= within
        ids = np.flatnonzero(valid)
        left, _ = self.prior.query(world[ids], predicate="dwithin", distance=4.)
        stats["existing LA"] += len(np.unique(left))
        valid[ids[left]] = False

        boxes = sh.bounds(shapes)
        for i in np.flatnonzero(valid & ((rows[:, 8] & 4095) >= 200)):
            x, y, u, v = map(int, boxes[i])
            dm = int(rows[i, 8]) & 4095
            if dm >= 500 or heights.requires_check(dm, u-x, v-y):
                stats["height checked"] += 1
                if not self.peaks.check(int(rows[i, 0]), shapes[i], dm, west, south):
                    stats["height withheld"] += 1
                    rows[i, 8] &= 32768
                    rows[i, 6] = min(255, (max(u-x, v-y)+1)//2)
        image = self.samples.samples(bx//4, by//4)
        rgb, multi = model.color(rows, shapes, valid, sector, image, stats)
        raised = (rows[:, 8] & 4095) > 0
        stats["flat unknown"] += int((valid & ~raised & (rgb == 0)).sum())
        valid &= raised | (rgb != 0)
        ids = np.flatnonzero(valid)
        sample = sh.point_on_surface(world[ids])
        x = ((sh.get_x(sample)-640000)//64).astype(int)
        y = ((7616000-sh.get_y(sample))//64).astype(int)
        kind, near = self.kind[y, x], self.near[y, x]
        mask = supported(kind, near, multi[ids], raised[ids])
        stats["water candidates"] += int((kind == 8).sum())
        stats["water excluded"] += int(((kind == 8) & ~mask).sum())
        stats["land excluded"] += int(((kind != 8) & ~mask).sum())
        valid[ids[~mask]] = False
        ids = np.flatnonzero(valid)
        conflict = road_conflicts(self.streets, world[ids])
        stats["street"] += len(conflict)
        valid[ids[conflict]] = False

        before = int(valid.sum())
        without_collisions(rows, world, valid, rgb, multi)
        stats["same sector"] += before - int(valid.sum())
        before = int(valid.sum())
        self.borders.reserve(sector, boxes, world, valid)
        stats["other sectors"] += before - int(valid.sum())
        return model.encode(raw, rows, valid, boxes, rgb, multi, stats)

    def build(self):
        raw = model.pack(wire.ORANGE_EXTENT, 2, self.records)
        if self.bins or self.peaks.seen != set(self.peaks.sites):
            raise ValueError("Unchecked Orange County cells or heights")
        return raw


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("survey", type=Path, help="Verified OC inputs")
    parser.add_argument("regional", type=Path, help="Regional LA observation sources")
    parser.add_argument("atlas", type=Path, help="LAG1 ground and LRS1 streets")
    parser.add_argument("prior", type=Path, help="Existing raw Los Angeles LAH1 core and ring")
    parser.add_argument("destination", type=Path)
    args = parser.parse_args()
    if args.destination.resolve().is_relative_to(Path(__file__).resolve().parents[2]):
        parser.error("Keep Orange County files outside the checkout")
    args.destination.mkdir(parents=True, exist_ok=True)
    raw = Orange(args.survey, args.regional, args.atlas, args.prior).build()
    if len(raw) != wire.ORANGE.size or hashlib.sha256(raw).hexdigest() != wire.ORANGE.sha256:
        raise ValueError("Changed Orange County edition")
    la_buildings.write_pack(args.destination / "la-orange-buildings.bin", raw)


if __name__ == "__main__":
    main()
