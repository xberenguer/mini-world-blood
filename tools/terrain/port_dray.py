"""Check the dated Terminal Island survey and regenerate the compact roadway references."""

import argparse
from collections import defaultdict
import hashlib
import json
import math
import struct
from pathlib import Path

import shapely as sh
from shapely.affinity import affine_transform
from shapely.ops import substring

if __package__:
    from . import harbor_osm, port_gate, port_rail, port_traffic
else:
    import harbor_osm
    import port_gate
    import port_rail
    import port_traffic


SOURCE = Path(__file__).resolve().parents[2] / "src/portdraymap.blood"
GEOMETRY = "405c3367b626496e1b04220f0ee0d009fc87edc49da9d60a4a67c13851a965a3"
CONTROLS = "e76b6ac537b393bd71e55ad2faf4d535283e1a853ab942f57830acbc29613f6d"

# All five routes follow OSM way order. The gate's 4,784 m journey
# fills the gap between the inbound truck and the returning tractor.
ENTRY = (818308225, 1179677031, 1179677033, 231037755, 397546648, 264272911,
         264272909, 397546646, 1289082828, 397546647, 1311137332)
EXIT = (458942802, 458942792, 458942793, 458942791, 458942790,
        1179677028, 1179677027, 1179677029)
AUTO = (63062959, 63062960, *ENTRY[4:-1], 397546649, 173685720, 173685717)
WEST = (818308225, 1179677030, 1179680772, 1179680771, 28063958, 1494488709,
        1494488711, 13384387, 1494488713, 458944230, 458944809, 1085044226,
        1085044227, 1085044228, 1085044230, 1085044229, 1085044232, 1073754470)
EAST = (1178105265, 1178105266, 458944341, 1178105263, 1178105261, 1178105260,
        1178105259, 1178105257, 1178105256, 458944235, 1494488710, 1494488708,
        458944237, 1179680774, 1179680775, 458944236, 1179677035, 1179677032,
        1179677027, 1179677029)
ROUTES = (ENTRY, EXIT, AUTO, WEST, EAST)
CROSSINGS = (669451401, 913845624, 913845625, 913845626)
RAIL = (1547784117, 1547784122, 1547784125, 1547784128, 1547784131, 79581541,
        79582369, 79582376, 79582381, 79582373, 79582378)


def check_sha(items, expected):
    raw = json.dumps(items, separators=(",", ":"), sort_keys=True).encode()
    if hashlib.sha256(raw).hexdigest() != expected:
        raise ValueError("Check the dated Terminal Island survey against PORTDRAY.md")


def inputs(survey, signals):
    ways = {v["id"]: v for v in json.loads(survey.read_bytes())["elements"] if v["type"] == "way"}
    controls = sorted(json.loads(signals.read_bytes())["elements"], key=lambda k: (k["type"], k["id"]))
    check_sha(controls, CONTROLS)
    nodes = {v["id"]: v["tags"] for v in controls if v["type"] == "node"}
    network = defaultdict(list)
    for key, row in ways.items():
        if row.get("tags", {}).get("railway") == "rail":
            for node in row["nodes"]:
                network[node].append(key)
    ids = {key for route in ROUTES for key in route}
    ids.update(CROSSINGS)
    links = []
    for key in RAIL:
        pair = []
        for i in (0, -1):
            node = ways[key]["nodes"][i]
            other, = [w for w in network[node] if w != key]
            pair.append(other)
        group = (pair[0], key, pair[1])
        ids.update(group)
        links.append(group)
    check_sha([ways[i] for i in sorted(ids)], GEOMETRY)
    for restriction in controls:
        if restriction["type"] != "relation":
            continue
        code = restriction["tags"].get("restriction", "")
        turn = tuple(m["ref"] for m in restriction["members"] if m["type"] == "way")
        if code.startswith("no_") and len(turn) > 1:
            for route in ROUTES:
                if any(route[i:i+len(turn)] == turn for i in range(len(route))):
                    raise ValueError(f"Forbidden turn {turn}")
    return ways, nodes, links


def rail_paths(ways, links):
    """Retain connecting rail lines on both banks of the channel."""
    paths = []
    for left, center, right in links:
        row = ways[center]
        if row["tags"].get("bridge") != "yes":
            raise ValueError("Missing rail bridge")
        a = port_traffic.line(ways[left])
        b = port_traffic.line(row)
        c = port_traffic.line(ways[right])
        if a.coords[-1] != b.coords[0]:
            a = a.reverse()
        if c.coords[0] != b.coords[-1]:
            c = c.reverse()
        if a.coords[-1] != b.coords[0] or c.coords[0] != b.coords[-1]:
            raise ValueError("Rail lead no longer continuous")
        if b.coords[0][1] < b.coords[-1][1]:
            a, b, c = c.reverse(), b.reverse(), a.reverse()
        path = sh.LineString([*a.coords, *b.coords[1:], *c.coords[1:]]).simplify(.32)
        paths.append((path, b))
    return paths


def registered(ways, nodes, route):
    pts, signals, crossings, bridges, widths = [], [], [], [], []
    for k in route:
        row = ways[k]
        tags = row["tags"]
        if (tags.get("oneway") != "yes" or tags.get("access") in ("no", "private") or
                tags.get("hgv") == "no" or tags.get("highway") in ("construction", "proposed")):
            raise ValueError(f"Review direction, access or use of {k}")
        positions = list(port_traffic.line(row).coords)
        keys = row["nodes"]
        if route == AUTO and k == AUTO[-1]:
            # Public cars leave the approach at the mapped service spur
            # before the following junction crosses the outgoing booth.
            end = keys.index(6639089262)+1
            positions = positions[:end]
            keys = keys[:end]
        if route == EXIT and k == EXIT[0]:
            # The linked customer's final point on Navy Way, also the
            # last node of port_gate.road's partial 458942802.
            positions = positions[31:]
            keys = keys[31:]
        if pts and pts[-1] != positions[0]:
            raise ValueError(f"Disconnected at {k}")
        if tags.get("bridge") == "yes":
            bridges.append((positions[0], positions[-1]))
        for n, p in zip(keys[:-1], positions[:-1]):
            flags = nodes.get(n, {})
            if flags.get("highway") == "traffic_signals":
                signals.append(p)
            if flags.get("railway") == "level_crossing":
                crossings.append(p)
        widths.append((positions[0], int(tags.get("lanes", 2))))
        pts.extend(positions[1:] if pts else positions)
    # Fitted corners stay within the broad painted intersections.
    path = port_gate.rounded(pts)
    if path.hausdorff_distance(sh.LineString(pts)) > 6.0:
        raise ValueError("Large turn displacement")
    return path, bridges, signals, crossings, widths


def point(p):
    x, y = p
    dx, dy = round((x+3500)*10), round((y+38000)*10)
    if not (0 <= dx <= 65535 and 0 <= dy <= 65535):
        raise ValueError("Map point out of range")
    return dx*65536 + dy


def emit_array(lines, name, fields):
    lines.extend(["", f"priv fn portdray_{name}()->[u32;{len(fields)}] {{", "    ["])
    for i in range(0, len(fields), 6):
        lines.append("        " + ",".join(f"0x{w:08x}" for w in fields[i:i+6]) + ",")
    lines.extend(["    ]", "}"])


def level_crossings(ways, roads):
    pairs = [sh.Point(xy) for road in roads for xy in road[3]]
    offsets, fields = [len(CROSSINGS)+1], []
    for i, key in enumerate(CROSSINGS):
        row = ways[key]
        if row["tags"]["railway"] != ("disused" if i else "rail"):
            raise ValueError("East San Pedro Lead or spur status changed")
        path = port_traffic.line(row)
        lo, hi = sorted(path.project(p) for p in pairs if path.distance(p) < .01)
        section = substring(path, max(0, lo-11), min(hi+11, path.length))
        fields.extend(point(p) for p in section.coords)
        offsets.append(len(CROSSINGS)+1+len(fields))
    return offsets+fields


def build(roads, rails, ways):
    metadata, vertices, spans, crossings = [], [], [], []
    for route, (p, bridges, lights, rail, widths) in enumerate(roads):
        def at(pt):
            return p.project(sh.Point(pt))

        first = len(vertices)
        segments = [(at(pt), n) for pt, n in widths]
        distance = 0.
        for i, pt in enumerate(p.coords):
            if i:
                distance += math.dist(pt, p.coords[i-1])
            n = max((s, n) for s, n in segments if s <= distance+1)[1]
            if not 1 <= n <= 6:
                raise ValueError("Unrecognized lane count")
            vertices.extend((point(pt), n*0x1000000+round(distance*100)))
        stops = [at(pt) for pt in lights]
        if len(stops) != (1, 1, 0, 2, 2)[route]:
            raise ValueError("Signal position changed")
        stops += [0.]*(2-len(stops))
        metadata.append(f"        PortDrayLine{{id:{route},first:{first},end:{len(vertices)},"
                        f"length:{p.length:.2f},stop:{stops[0]:.2f},last:{stops[1]:.2f}}},")
        for a, b in bridges:
            spans.append(f"        PortDraySpan{{id:{route},start:{at(a):.2f},end:{at(b):.2f}}},")
        crossings.extend((route*0x1000000 + round(at(pt)*100)) for pt in rail)
    lines = ["namespace projector", "",
             "// Terminal Island © OpenStreetMap contributors, ODbL 1.0.",
             "// Generated with tools/terrain/port_dray.py. See PORTDRAY.md.", "",
             f"priv fn portdray_lines()->[PortDrayLine;{len(metadata)}] {{",
             "    [", *metadata, "    ]", "}", "",
             f"priv fn portdray_spans()->[PortDraySpan;{len(spans)}] {{",
             "    [", *spans, "    ]", "}"]
    emit_array(lines, "roads", vertices)
    emit_array(lines, "crossings", crossings)
    emit_array(lines, "cross_rails", level_crossings(ways, roads))
    tracks, data, bridges = [len(rails)+1], [], []
    for rail, span in rails:
        data.extend(point(pt) for pt in rail.coords)
        bridges.extend((point(span.coords[0]), point(span.coords[-1])))
        tracks.append(len(rails)+1+len(data))
    emit_array(lines, "tracks", tracks+data)
    emit_array(lines, "rail_decks", bridges)
    return "\n".join(lines)+"\n"


def regional_overlap(roads, rails, maps):
    """Guard the exact displaced LRS1 lines and preserve all LRT1 routes."""
    data = (maps / "la-regional-roads.bin").read_bytes()
    traffic = (maps / "la-regional-traffic.bin").read_bytes()
    if (hashlib.sha256(data).hexdigest() != "1737d176752c3f37b7a3ea4947d5d44d993255d6c5e6f4fb016a769f2ede11b7" or
            hashlib.sha256(traffic).hexdigest() != "43aa93f9563d23cb532a41b8ee84deafdb3e579c7c653282fa41773297799bcb"):
        raise ValueError("Recheck the Terminal Island overlaps against the new edition")
    protected = {struct.unpack_from("<I", traffic, 1024+8*i)[0] & 0xfffff for i in range(4954)}
    starts = struct.unpack_from("<II", data, 64+4*(176*6+5))
    blocked = (122793, 122836, 122837, 122841, 122844, 122845, 122847, 122854, 122868, 122895)
    pavement = sh.union_all([line.buffer(12) for line, *_ in roads])
    track = sh.union_all([line.buffer(3.15) for line, _ in rails])
    for i, key in enumerate(blocked):
        if key in protected or not starts[0] <= key < starts[1]:
            raise ValueError("Displaced line is a traffic route or in the wrong tile")
        low, high = struct.unpack_from("<IH", data, 18500+6*key)
        a = (-1288+2*(low & 2047), -36814+2*((low >> 11) & 2047))
        b = (-1288+2*((low >> 22) | ((high & 1) << 10)), -36814+2*((high >> 1) & 2047))
        line = sh.LineString((a, b))
        cover = line.intersection(pavement if i < 4 else track).length/line.length
        if cover < (.95 if i < 4 else .68):
            raise ValueError(f"Check the replacement footprint of {key}")
    print(f"LRS1 tier five tile 176, {len(blocked)} of {starts[1]-starts[0]} records replaced, zero traffic links")


def audit(roads, rails, survey, harbor, maps):
    regional_overlap(roads, rails, maps)
    sea = port_traffic.water(harbor_osm.elements(harbor))
    u, v, e, n = port_rail.U, port_rail.V, port_rail.E, port_rail.N
    walls = port_rail.roof_shapes(maps, window=(-3900, 700, -38000, -32600))
    world = (u, -v, v, u, e, n)
    roofs = sh.STRtree([affine_transform(r, world) for r in walls])
    track_clearance = []
    for i, (path, bridges, *_rest) in enumerate(roads):
        mask = sh.union_all([sh.LineString(b).buffer(12) for b in bridges])
        body = path.buffer(3.5)
        shore = body.difference(mask).distance(sea)
        roof = body.distance(roofs.geometries[roofs.nearest(body)])
        wet = path.intersection(sea).length
        if (wet > 1) != (i in (0, 1, 2)) or shore < 10 or roof < 4:
            raise ValueError(f"Review truck alignment on link {i}")
        print(f"link {i} {path.length:.2f} m, {shore:.2f} m to water outside bridge, "
              f"{roof:.2f} m to roof, {wet:.2f} m over water")
    for rail, bridge in rails:
        body = rail.buffer(2)
        shore = body.difference(bridge.buffer(9)).distance(sea)
        roof = body.distance(roofs.geometries[roofs.nearest(body)])
        if shore < 10 or roof < 2:
            raise ValueError("Review storage track projection")
        track_clearance.append((shore, roof))
    print("Storage track clearance", [round(min(r), 2) for r in zip(*track_clearance)])
    shapes, groups = port_gate.survey(survey)
    gate, _ = port_gate.road(shapes, groups)
    queues = affine_transform(sh.MultiLineString(port_gate.queuing(shapes, groups)), world)
    path = affine_transform(gate, world)
    for i, (route, *_rest) in enumerate(roads):
        if queues.distance(route) < 25:
            raise ValueError("Queue intrusion")
        if i == 0 and math.dist(route.coords[-1], path.coords[0]) > .11:
            raise ValueError("Detached entrance")
        if i == 1 and math.dist(route.coords[0], path.coords[-1]) > .11:
            raise ValueError("Detached departure")
        r = substring(route, 0, -35) if i == 0 else substring(route, 35, route.length) if i == 1 else route
        if r.distance(path) < 3:
            raise ValueError(f"Route {i} crosses a booked truck")
    print("Entry and exit verified against the connected gate path")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("survey", type=Path)
    parser.add_argument("controls", type=Path)
    parser.add_argument("--harbor", type=Path)
    parser.add_argument("--maps", type=Path)
    parser.add_argument("--write", action="store_true")
    args = parser.parse_args()
    ways, nodes, groups = inputs(args.survey, args.controls)
    roads = [registered(ways, nodes, seq) for seq in ROUTES]
    rails = rail_paths(ways, groups)
    if args.harbor or args.maps:
        if not (args.harbor and args.maps):
            parser.error("Supply --harbor and --maps together")
        audit(roads, rails, args.survey, args.harbor, args.maps)
    source = build(roads, rails, ways)
    if args.write:
        SOURCE.write_text(source)
    elif SOURCE.read_text() != source:
        raise SystemExit("Terminal Island map differs")
    print("Five directed routes and eleven storage tracks verified")
