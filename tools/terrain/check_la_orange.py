"""Check delivered LAH1 Orange geometry, seams, street crossings and edge samples."""
import argparse
from collections import Counter
from pathlib import Path

import numpy as np
import shapely as sh

if __package__:
    from . import (check_la_basin as wire, check_la_basin_color as reader,
                   la_orange_buildings as orange)
else:
    import check_la_basin as wire
    import check_la_basin_color as reader
    import la_orange_buildings as orange


def bands(raw, edition):
    west, south = edition.extent[:2]
    cols, rows = edition.header()[10:12]
    for y in range(rows):
        out = []
        for x in range(cols):
            out.extend(reader.colored(raw, y*cols+x, west+250*x, south+250*y,
                                      observed_only=False))
        yield out


def check_neighbours(previous, current):
    """An interior/interior hit rejects both crossing edges and containment."""
    all_shapes = np.concatenate([*previous, current])
    offset = len(all_shapes)-len(current)
    i, j = sh.STRtree(all_shapes).query(current)
    keep = j < i+offset
    if sh.relate_pattern(current[i[keep]], all_shapes[j[keep]], "T********").any():
        raise ValueError("Overlapping Orange County buildings")


def built_posts(world, shapes):
    """Count native ESA 10 m built pixels centred strictly inside each outline."""
    import pyproj
    import rasterio
    from rasterio.windows import Window

    sources = reader.la_basin_sources
    sources.verify(world, sources.pins()[sources.WORLD])
    inverse = pyproj.Transformer.from_crs(32611, 4326, always_xy=True)
    project = pyproj.Transformer.from_crs(4326, 32611, always_xy=True)
    with rasterio.open(world) as raster:
        for shape in shapes:
            p = shape.representative_point()
            lon, lat = inverse.transform(p.x/2, p.y/2)
            cx, cy = raster.index(lon, lat)[::-1]
            a, b, c, d = shape.bounds
            radius = int(max(c-a, d-b)/12)+2
            size = radius*2+1
            x, y = cx-radius, cy-radius
            land = raster.read(1, window=Window(x, y, size, size))
            row, col = np.where(land == 50)
            if not len(row):
                yield 0
                continue
            lon, lat = raster.xy(y+row, x+col)
            east, north = project.transform(lon, lat)
            yield int(sh.contains_xy(shape, np.asarray(east)*2, np.asarray(north)*2).sum())


def review(raw, survey, earlier, atlas, world=None):
    county = orange.county_border(survey)
    sh.prepare(county)
    prior = orange.existing(earlier, county)
    roads = orange.streets(atlas / "la-regional-roads.bin")
    classes, neighbours = orange.ground(atlas / "la-basin.bin")
    previous = []
    coast = []
    isolated = []
    totals = Counter()
    for row in bands(raw, wire.ORANGE):
        shapes = np.array([r[0] for r in row], dtype=object)
        if row:
            if (not sh.is_valid(shapes).all() or not sh.covers(county, shapes).all() or
                    (sh.area(shapes) < 52).any()):
                raise ValueError("Damaged outline or territory mismatch")
            if len(prior.query(shapes, predicate="dwithin", distance=4.)[0]):
                raise ValueError("Los Angeles overlap")
            check_neighbours(previous, shapes)
            if len(orange.road_conflicts(roads, shapes)):
                raise ValueError("Deep regional street crossing")
            a, _ = roads.query(shapes, predicate="intersects")
            totals["street contact"] += len(np.unique(a))
            point = sh.point_on_surface(shapes)
            x = np.floor((sh.get_x(point)/2-320000)/32).astype(int)
            y = np.floor((3808000-sh.get_y(point)/2)/32).astype(int)
            kind = classes[y, x]
            near = neighbours[y, x]
            water = kind == 8
            has_both = np.array([bool(dm and rgb and not single) for _, dm, single, rgb in row])
            if (water & ~near).any() or ((water | ~near) & ~has_both).any():
                raise ValueError("Missing corroboration at mixed cell")
            totals["water"] += int(water.sum())
            totals["no built neighbour"] += int((~near).sum())
            coast.extend(shapes[water])
            isolated.extend(shapes[~near])
            totals["direct built"] += int((kind == 5).sum())
            totals["records"] += len(shapes)
            totals["tall"] += sum(dm >= 500 for _, dm, *_ in row)
        # The wire caps overhangs at 500 m beyond each 250 m tile.
        # Two such shapes can share interior area at most four rows apart.
        previous = previous[-3:] + [shapes]
    if totals["records"] != wire.ORANGE.buildings:
        raise ValueError("Orange County records omitted")
    if world:
        for group, shapes in (("water", coast), ("isolated", isolated)):
            counts = list(built_posts(world, shapes))
            totals[group+" direct ESA support"] = sum(v > 0 for v in counts)
            totals[group+" direct ESA cells"] = sum(counts)
            totals[group+" minimum ESA cells"] = min(counts, default=0)
    return totals


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("path", type=Path, help="Orange County LAH1 or its gzip transport")
    parser.add_argument("survey", type=Path, help="Verified OC source directory")
    parser.add_argument("prior", type=Path, help="Verified raw LA core and ring editions")
    parser.add_argument("atlas", type=Path, help="Verified raw LAG1 and LRS1 editions")
    parser.add_argument("--world", type=Path, help="Optional verified 10 m WorldCover tile")
    args = parser.parse_args()
    data = wire.verified(args.path, wire.ORANGE)
    wire.audit(data, wire.ORANGE)
    print(args.path.name, review(data, args.survey, args.prior, args.atlas, args.world))


if __name__ == "__main__":
    main()
