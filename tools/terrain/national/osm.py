"""Las Vegas National, from the registered Nevada OSM extract (ODbL).

Only OSM identifiers are fixed here. Resolve every ring, line and pin from
the local PBF. There is no image, inferred buffer or permanent node index.
"""

from pathlib import Path

from pyproj import Transformer
from shapely import LineString, MultiLineString, MultiPoint, MultiPolygon, Polygon

from ..east_mask import PBF
from ..lots import checked


COURSE = 1823532
# Relation IDs in hole order (2, 5, 6, 7, 9, 17). Each excludes one bunker.
FAIRWAY_RELATIONS = (19958299, 19958297, 19958300, 19958298, 19958302, 19958301)
FAIRWAYS = (
    135463968, 135464612, 135465945, 135466065, 135466109, 135466237,
    135467032, 135467047, 135467113, 135467169, 135467371,
)
BUNKERS = (
    135467401, 135468393, 135468395, 135468397, 135468400, 135468402, 135468403,
    135468406, 135468409, 135468883, *range(135469465, 135469471),
    *range(135469812, 135469819), 135469959, 135470265, 135470266,
    *range(135470571, 135470581), 135470692, 135470693, 135470694, 135470696,
    135470697, 135470700, *range(135471880, 135471888), 135471890, 135471892,
    135471894, 135471896, 135471898, *range(135472271, 135472277),
    *range(135472442, 135472448),
)
WATER = (135460324, 135460330, 135460334, 135460339, 135460343)
RANGE = 135459989
GRASS = (135464332, 135464333)  # Either side of the wash on 3. No fairway tag.
LOT = 135459857
BUILDINGS = (135460612, 1436602027)
TRACK_BRIDGES = (135460323, 135460328, 135460332, 135460346)
TRACKS = (
    *TRACK_BRIDGES, *range(135461454, 135461458), 135461558, 135462119, 135462120,
    135462121, 135462234, 135462235, 135462236, 135462517,
)
TIOGA = 135462988
WASH = 135462758  # Open drain only. The tunnel under Eastern is a separate way.
HOLES = (*range(1444050781, 1444050790), *range(1444051255, 1444051264))


def _require(ok, what):
    if not ok:
        raise ValueError(f"Unexpected Las Vegas National {what}")


def load(pbf: Path) -> dict:
    """Return absolute EPSG:32611 shapes. Pins follow holes 1–18.

    The lot abuts the outside of the course. Path includes all private track
    spans. Bridges includes those four spans and the separate Tioga road span.
    Rough is limited to tagged grass. Greens have no surveyed polygons.
    """
    checked(pbf, *PBF[1:])
    import osmium

    pool = osmium.io.ThreadPool(1)

    def read(kind, ids):
        stream = osmium.FileProcessor(str(pbf), kind, thread_pool=pool)
        return stream.with_filter(osmium.filter.IdFilter(sorted(ids)))

    # Read the actual membership before selecting ways. All seven relations
    # in this edition have a single closed outer and a single closed inner.
    relations = {COURSE, *FAIRWAY_RELATIONS}
    rings = {}
    refs = set()
    for rel in read(osmium.osm.RELATION, relations):
        members = {m.role: m.ref for m in rel.members if m.type == "w"}
        _require(rel.tags.get("type") == "multipolygon" and len(rel.members) == 2
                 and members.keys() == {"outer", "inner"}, f"relation {rel.id}")
        rings[rel.id] = (members["outer"], members["inner"])
        if rel.id == COURSE:
            _require(rings[COURSE] == (135459856, 129860670)
                     and rel.tags.get("leisure") == "golf_course", "boundary")
        else:
            _require(rel.tags.get("golf") == "fairway" and members["inner"] in BUNKERS,
                     f"fairway {rel.id}")
            refs.add(rel.tags.get("ref"))
    _require(rings.keys() == relations, "relation set")

    wanted = {i for pair in rings.values() for i in pair}
    wanted.update((*FAIRWAYS, *BUNKERS, *WATER, RANGE, *GRASS, LOT, *BUILDINGS,
                   *TRACKS, TIOGA, WASH, *HOLES))
    ways = {}
    evidence = {}
    for way in read(osmium.osm.WAY, wanted):
        key, tags = way.id, dict(way.tags)
        ways[key] = tuple(n.ref for n in way.nodes)
        evidence[key] = tags
        if key in FAIRWAYS:
            _require(tags.get("golf") == "fairway", f"fairway {key}")
            refs.add(tags.get("ref"))
        elif key in HOLES:
            _require(tags.get("golf") == "hole" and tags.get("ref") == str(HOLES.index(key) + 1),
                     f"hole {key}")
        elif key in TRACKS:
            _require(tags.get("highway") == "track" and tags.get("access") == "private"
                     and (tags.get("bridge") == "yes") == (key in TRACK_BRIDGES), f"track {key}")
    _require(ways.keys() == wanted and len(ways) == 133, "way set")
    _require(refs == {str(i) for i in range(1, 19) if i != 3}, "fairway numbers")
    for ids, tag, value in (
        (BUNKERS, "golf", "bunker"), (WATER, "natural", "water"),
        (GRASS, "landuse", "grass"), ((RANGE,), "golf", "driving_range"),
        ((LOT,), "amenity", "parking"), (BUILDINGS, "building", "yes"),
        ((WASH,), "waterway", "drain"), ((TIOGA,), "bridge", "yes"),
        ((rings[COURSE][1],), "landuse", "residential"),
    ):
        _require(all(evidence[k].get(tag) == value for k in ids), f"{tag}={value}")

    # Resolve only these vertices. Loading locations for all Nevada would
    # dominate memory even though just 18 terminal nodes are needed for pins.
    nodes = {n for way in ways.values() for n in way}
    xy = {}
    pins = set()
    project = Transformer.from_crs(4326, 32611, always_xy=True).transform
    for node in read(osmium.osm.NODE, nodes):
        xy[node.id] = project(node.lon, node.lat)
        if node.tags.get("golf") == "pin":
            pins.add(node.id)
    _require(xy.keys() == nodes and len(nodes) == 2545, "node set")
    _require(len(pins) == 18 and pins == {ways[k][-1] for k in HOLES}, "pin set")

    def coords(key):
        return [xy[n] for n in ways[key]]

    def ring(key):
        ids = ways[key]
        _require(len(ids) >= 4 and ids[0] == ids[-1], f"open ring {key}")
        return coords(key)

    def polygon(key):
        if key in rings:
            shell, cut = rings[key]
            return Polygon(ring(shell), [ring(cut)])
        return Polygon(ring(key))

    def polygons(keys):
        return MultiPolygon([polygon(k) for k in keys])

    course = polygon(COURSE)
    shapes = {
        "course": course,
        "fairway": polygons((*FAIRWAYS, *FAIRWAY_RELATIONS)),
        "bunkers": polygons(BUNKERS),
        "water": polygons(WATER),
        "range": polygon(RANGE),
        "rough": polygons(GRASS),
        "greens": Polygon(),
        "lot": polygon(LOT),
        "buildings": polygons(BUILDINGS),
        "path": MultiLineString([coords(k) for k in TRACKS]),
        "wash": LineString(coords(WASH)).intersection(course),
        "bridges": MultiLineString([coords(k) for k in (*TRACK_BRIDGES, TIOGA)]),
        "pins": MultiPoint([xy[ways[k][-1]] for k in HOLES]),
    }
    for name, shape in shapes.items():
        _require(shape.is_valid and shape.is_empty == (name == "greens"), name)
    _require(len(shapes["bunkers"].geoms) == 67 and len(shapes["water"].geoms) == 5
             and len(shapes["fairway"].geoms) == 17 and len(shapes["path"].geoms) == 16,
             "feature counts")
    return shapes
