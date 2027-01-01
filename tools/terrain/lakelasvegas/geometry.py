"""Resolve course interiors, the reservoir and physical exclusions in UTM 11N."""

from collections import Counter, defaultdict

import shapely as sh

from .survey import DAM, LAKE, REFLECTION, SOUTH, geo, relation, require

# A golf hazard is only water if independently tagged as a water polygon.
PONDS = (
    672746196,
    673444293,
    673523533,
    673523535,
    1202586740,
    1456364954,
    1592899291,
    1592911516,
    1592925768,
    1592951038,
    1592951043,
    1592951044,
    1592951060,
)
GOLF = ("fairway", "rough", "green", "tee", "bunker")
SKIP = (14138884, 19958352, 19958355, 19958357, 19958359, 19958360, 19958361)


def resolve(ways, rels):
    # Relation references include untagged ring fragments.
    index = {i: geo(v) for i, (_, v) in ways.items()}

    def closed(i):
        require(index[i].is_ring, f"outline {i}")
        return sh.Polygon(index[i])

    lake = closed(LAKE)
    dam = closed(DAM)
    require(
        ways[LAKE][0].get("water") == "reservoir"
        and len(lake.exterior.coords) == 774
        and 1220197 < lake.area < 1220199,
        "reservoir",
    )
    require(
        ways[DAM][0].get("waterway") == "dam" and lake.intersection(dam).area == 0,
        "dam",
    )
    north, south = [relation(index, rels[i]) for i in (REFLECTION, SOUTH)]
    require(
        len(south.interiors) == 2 and 733103 < south.area < 733105, "residential cuts"
    )
    require(len(north.geoms) == 5, "Reflection Bay split exterior")
    course = sh.union_all([north, south])
    vicinity = sh.union_all([course, lake, dam]).buffer(65)
    sh.prepare(vicinity)
    sh.prepare(course)
    layers = defaultdict(list)
    layers["lake"].append(lake)
    layers["dam"].append(dam)
    counts = Counter()

    def golf(mark, poly):
        if not course.intersects(poly):
            return
        mark = {
            "rough;tee": "rough",
            "rough;tee;bunker": "rough",
            "tee;fairway": "fairway",
        }.get(mark, mark)
        if mark not in GOLF:
            return
        surface = poly.intersection(course)
        if surface.area > 1:
            layers[mark].append(surface)
            counts[mark] += 1

    skipped = []
    for i, item in rels.items():
        if "golf" not in item[0]:
            continue
        polygon = relation(index, item)
        if polygon is None:
            skipped.append(i)
        else:
            golf(item[0]["golf"], polygon)
    require(tuple(sorted(skipped)) == SKIP, "incomplete golf relations")

    for i in PONDS:
        tags = ways[i][0]
        pool = closed(i)
        require(
            tags.get("natural") == "water"
            and tags.get("intermittent") != "yes"
            and pool.intersection(lake).area == 0,
            f"water outline {i}",
        )
        layers["pond"].append(pool)
    for i, line in index.items():
        tags, _ = ways[i]
        if not vicinity.intersects(line):
            continue
        poly = sh.Polygon(line) if line.is_ring else None
        mark = tags.get("golf")
        highway = tags.get("highway")
        if mark in GOLF and poly is not None:
            golf(mark, poly)
        if i == 398026484 and tags.get("natural") == "beach":
            layers["beach"].append(poly)
        if i == 1442689784 and tags.get("leisure") == "marina":
            # A marina boundary does not identify individual berths.
            layers["protected"].append(poly)
        if (
            "building" in tags
            or "building:part" in tags
            or tags.get("man_made") == "bridge"
        ):
            layers["protected"].append(poly if poly is not None else line.buffer(1))
            continue
        if tags.get("amenity") == "parking" or "area:highway" in tags:
            if poly is not None:
                layers["protected"].append(poly)
            continue
        if tags.get("tunnel") == "yes" or tags.get("location") == "underground":
            continue
        if tags.get("man_made") == "pier":
            # A measured line is a centreline, the thin ink is cartographic.
            layers["pier"].append(poly if poly is not None else line.buffer(0.9))
            continue
        if tags.get("bridge") and tags["bridge"] != "no":
            layers["protected"].append(line.buffer(2 if highway == "path" else 4))
            continue
        if mark in ("path", "cartpath") and highway == "path":
            width = 0.92 if mark == "cartpath" else 0.64
            layers["path"].append(line.buffer(width).intersection(course))
        elif highway and highway not in ("construction", "proposed"):
            # Guard even access streets absent from the two binary registries.
            walk = highway in ("steps", "footway", "pedestrian", "path", "cycleway")
            layers["protected"].append(line.buffer(1.0 if walk else 4.0))
    require(len(layers["pier"]) == 5 and len(layers["beach"]) == 1, "shore landmarks")
    counts.update({"pond": len(PONDS), "omitted_relations": len(skipped)})
    return layers, counts
