"""Prepare pool contours from pinned public maps, never from a yard quota.

Read-only local inputs from OpenStreetMap (ODbL), Overture Buildings and USDA
NAIP. Only geometry, a pigment class and provenance leave the segmentation
stage. EPSG:32611. Lower confidence contours are deliberately not extended
through trees, awnings or beyond the surveyed polygon.
"""

import argparse
import gzip
import hashlib
import json
from pathlib import Path

import numpy as np
import shapely as sh
from PIL import Image
from pyproj import Transformer
from rasterio.features import shapes
from rasterio.transform import Affine
from scipy import ndimage as nd

from . import districtsurvey as ds
from .westblocks import sheets

OSM_NV = "9c3bddcb5d2fcbc0c648e59301325a34def8986118c1943c26db9afa77ee3c25"
ZONE = Transformer.from_crs(4326, 32611, always_xy=True)
# The later, independently reviewed plans have absolute priority here.
MESA = sh.box(659222, 3995056, 659733, 3995571)


def outdoor(tags):
    return (
        tags.get("leisure") == "swimming_pool"
        and all(
            tags.get(key, "no") in ("no", "0")
            for key in (
                "building",
                "indoor",
                "disused",
                "abandoned",
                "covered",
                "layer",
            )
        )
        and tags.get("location", "outdoor")
        not in ("indoor", "underground", "roof", "rooftop")
    )


def mapped(path):
    """Read the exact closed ways. A point alone supplies no pool shape."""
    import osmium as o

    ds.checked(path, OSM_NV)
    data = (
        o.FileProcessor(path, o.osm.NODE | o.osm.WAY)
        .with_locations("flex_mem")
        .with_filter(o.filter.EntityFilter(o.osm.WAY))
        .with_filter(o.filter.TagFilter(("leisure", "swimming_pool")))
    )
    for way in data:
        if not (way.is_closed() and outdoor(way.tags) and len(way.nodes) >= 4):
            continue
        if any(not a.location.valid() for a in way.nodes):
            continue
        a = way.nodes[0]
        if not (-115.65 < a.lon < -114.78 and 35.73 < a.lat < 36.54):
            continue
        lon, lat = zip(*((a.lon, a.lat) for a in way.nodes), strict=True)
        p = sh.Polygon(np.column_stack(ZONE.transform(lon, lat)))
        if p.is_valid and 6 <= p.area <= 3000:
            yield f"way{way.id}v{way.version}", "teal", p


def classify(rgb, nir, step):
    """Return integer labels and high-confidence pixel counts.

    Require both green and blue reflectance above red, and low near-infrared
    return. Wet blue shade can support a pool boundary but cannot seed it.
    Keep isolated basins separate even on adjoining parcels.
    """
    if rgb.shape != nir.shape + (3,) or not (0.4 <= step <= 2.1):
        raise ValueError("Incompatible four-band pool survey")
    r, g, b = (v.astype("i2") for v in np.moveaxis(rgb, -1, 0))
    f = nir.astype("i2")
    core = (
        (b - r >= 33)
        & (g - r >= 20)
        & (g >= 78)
        & (b >= 87)
        & (f <= 85)
        & (g - f >= 32)
        & (b - f >= 35)
    )
    wet = (
        (g > r + 12)
        & (b > r + 16)
        & (g >= 43)
        & (b >= 54)
        & (g - f >= 18)
        & (b - f >= 21)
        & (f <= 91)
    )
    # No closing across the divider between two different basins.
    lab, _ = nd.label(wet)
    count = np.bincount(lab.ravel())
    support = np.bincount(lab[core], minlength=len(count))
    area = count * step**2
    take = (
        (area >= 8)
        & (area <= 550)
        & (support >= max(3, 4 / step**2))
        & (support >= 0.23 * count)
    )
    take[0] = False
    return np.where(take[lab], lab, 0).astype("i4"), support


def contours(rgb, nir, step, transform):
    labels, _ = classify(rgb, nir, step)
    bounds = nd.find_objects(labels)
    h, w = labels.shape
    for geo, k in shapes(labels, mask=labels != 0, transform=transform, connectivity=4):
        j, i = bounds[int(k) - 1]
        if min(j.start, i.start, h - j.stop, w - i.stop) < 1:
            continue
        p = sh.geometry.shape(geo).simplify(0.42 * abs(transform.a))
        if not p.is_valid or p.is_empty or p.geom_type != "Polygon":
            continue
        # Reject linear streaks, confetti and court-sized painted surfaces.
        box = p.minimum_rotated_rectangle
        a, b = (
            np.linalg.norm(np.diff(sh.get_coordinates(box)[:3], axis=0), axis=1)
            * step
            / abs(transform.a)
        )
        if (
            min(a, b) < 2.0
            or max(a, b) > 42
            or max(a, b) > min(a, b) * 5.5
            or p.area < 0.40 * box.area
        ):
            continue
        selected = labels[j, i] == int(k)
        r, g, b = np.median(rgb[j, i][selected], axis=0)
        f = np.median(nir[j, i][selected])
        if (
            g - f < 23
            or g - r < 16
            or b - r < 23
            or b - f < 28
            or (
                p.area * (step / abs(transform.a)) ** 2 > 165
                and (b - r < 56 or g - f < 51)
            )
        ):
            continue
        pigment = (
            "dark"
            if max(g, b) < 107
            else "blue"
            if b > g + 6
            else "aqua"
            if min(g, b) > 178
            else "teal"
        )
        yield int(k), pigment, p


def roofs(plans, buildings):
    """A pool must be near a real structure but outside its footprint."""
    if not plans or not len(buildings):
        return
    geoms = sh.make_valid(np.asarray(buildings, dtype=object))
    tree = sh.STRtree(geoms[sh.area(geoms) >= 12])
    for key, tone, p in plans:
        hits = tree.query(p, predicate="dwithin", distance=25)
        if not len(hits):
            continue
        touch = tree.query(p, predicate="intersects")
        if len(touch):
            clipped = p.difference(sh.union_all(tree.geometries[touch]))
            if clipped.area < 0.91 * p.area or clipped.geom_type != "Polygon":
                continue
            p = clipped
        yield key, tone, p


def panel(root, name, spec):
    x, y, w, h, s = spec["region"]
    bands = []
    for band, mode in (("rgb", "RGB"), ("nir", "L")):
        with Image.open(
            ds.checked(root / (name + "-" + band + ".png"), spec[band])
        ) as image:
            if image.size != (w, h) or image.mode != mode:
                raise ValueError(name)
            bands.append(np.asarray(image))
    plans = list(contours(*bands, s, Affine(s, 0, x, 0, -s, y + h * s)))
    buildings = [
        row[-1] for row in ds.read(root, name + "-overture", spec.get("overture"))
    ]
    for k, tone, p in roofs(plans, sh.from_wkb(buildings)):
        yield name + "#" + str(k), tone, p


def batch(root):
    old = root / "older"
    west, _ = sheets()
    for folder, specs in ((old, ds.panels(old)), (root, west)):
        for name, spec in sorted(specs.items(), key=lambda item: item[1]["region"][-1]):
            yield from panel(folder, name, spec)


def unique(records, exclude=MESA):
    """Highest quality observation first, including across tile boundaries."""
    bins = {}
    for key, tone, p in records:
        if exclude is not None and exclude.intersects(p):
            continue
        x0, y0, x1, y1 = np.floor(np.asarray(p.bounds) / 16).astype(int)
        ids = [(x, y) for x in range(x0, x1 + 1) for y in range(y0, y1 + 1)]
        if any(
            p.intersection(q).area > min(p.area, q.area) * 0.15
            or (p.centroid.distance(q.centroid) < 2.5 and p.intersects(q))
            for cell in ids
            for q in bins.get(cell, ())
        ):
            continue
        for cell in ids:
            bins.setdefault(cell, []).append(p)
        yield key, tone, p


def store(path, records):
    digest = hashlib.sha256()
    counts = {}
    with gzip.open(path, "xb", compresslevel=4) as fp:
        for key, tone, p in records:
            line = (
                json.dumps(
                    [key, tone, sh.to_wkt(p, rounding_precision=3)],
                    separators=(",", ":"),
                )
                + "\n"
            ).encode()
            fp.write(line)
            digest.update(line)
            group = key.split("#")[0] if "#" in key else "mapped"
            counts[group] = counts.get(group, 0) + 1
    return digest.hexdigest(), counts


def main():
    arg = argparse.ArgumentParser(description=__doc__)
    arg.add_argument("root", type=Path)
    arg.add_argument("pbf", type=Path)
    arg.add_argument("out", type=Path)
    args = arg.parse_args()
    import itertools

    digest, counts = store(
        args.out, unique(itertools.chain(batch(args.root), mapped(args.pbf)))
    )
    print(
        json.dumps(
            {"sha256": digest, "sites": sum(counts.values()), "by_source": counts},
            indent=2,
        )
    )


if __name__ == "__main__":
    main()
