"""Extract temporary road, control and restriction records for regional movement.

This is an offline preparation step. Use the exact VRD1 and VST1 source.
No IDs, names, counts or editable survey tables go into the application.
© OpenStreetMap contributors, ODbL 1.0.
"""
from argparse import ArgumentParser
from collections import Counter
from contextlib import ExitStack
import hashlib
import json
from pathlib import Path

import osmium
import valley_roads as road
import valley_streets as local

# Keep shared way ends well beyond the visible cut so a road does not change
# bearing at the boundary. The runtime still clips to its own coverage.
EDGE = 112
Q = road.Q
LIMITS = (road.LEFT, road.TOP, road.LEFT + road.COLS * road.SIDE, road.TOP + road.ROWS * road.SIDE)
CITY = (local.LEFT, local.TOP, local.RIGHT, local.BOTTOM)
HIGHWAYS = set(road.HIGHWAYS) | set(local.TYPES)
COPY = frozenset("""highway name ref destination destination:ref junction oneway lanes width
maxspeed maxspeed:forward maxspeed:backward maxspeed:type lanes:forward lanes:backward
lanes:both_ways turn turn:forward turn:backward turn:lanes turn:lanes:forward turn:lanes:backward
bridge layer lit surface service hgv motor_vehicle vehicle access motorcar route bus ford
bicycle sidewalk cycleway barrier railway entrance direction traffic_signals:direction
stop traffic_signals traffic_signals:countdown crossing crossing:signals traffic_sign
location road_marking overtaking smoothness cutting embankment lanes:bus bus:lanes
shoulder shoulder:both shoulder:left shoulder:right dual_carriageway centre_turn_lane
construction disused temporary covered tunnel winter_service opening_hours""".split())


def useful(tags):
    return {k: v for k, v in tags if k in COPY or k.split(':')[0] in (
        'turn', 'access', 'motor_vehicle', 'vehicle', 'motorcar', 'oneway',
        'lanes', 'bus', 'restriction', 'change') or 'conditional' in k}


def selected(way):
    """Use only ways present in the two pinned driving surfaces."""
    tags = way.tags
    h = tags.get("highway")
    if h not in HIGHWAYS:
        return 0
    if local.selected(way):
        return 1
    if h not in road.HIGHWAYS and tags.get("name") not in road.LOCAL.get(h, ()):
        harbor = (h == 'unclassified' and tags.get("name") in road.HARBOR) or way.id in road.PAVED_ENDS
        if not harbor or tags.get("surface") != "asphalt":
            return 0
    if any(tags.get(k, "no") not in ("no", "0", "false") for k in ('tunnel', 'indoor', 'covered', 'area')):
        return 0
    if tags.get("location") in ("underground", "indoor", "underwater"):
        return 0
    if any(tags.get(k) in local.EXCLUDE for k in ('vehicle', 'motor_vehicle', 'motorcar', 'access')):
        return 0
    return road.HIGHWAYS.get(h, 1)


def overlaps(x0, y0, x1, y1):
    l, t, r, b = LIMITS
    if (min(x0,x1) >= (r+EDGE)*Q or max(x0,x1) < (l-EDGE)*Q or
            min(y0,y1) >= (b+EDGE)*Q or max(y0,y1) < (t-EDGE)*Q):
        return False
    l, t, r, b = CITY
    return not (min(x0,x1) >= (l+EDGE)*Q and max(x0,x1) < (r-EDGE)*Q
                and min(y0,y1) >= (t+EDGE)*Q and max(y0,y1) < (b-EDGE)*Q)


def survey(pbf, directory):
    with pbf.open("rb") as source:
        if hashlib.file_digest(source, "sha256").hexdigest() != road.SHA:
            raise ValueError("Expected the pinned 2026-12-26 Nevada PBF")
    directory.mkdir(exist_ok=False, parents=True)
    reader = osmium.FileProcessor(pbf, osmium.osm.NODE | osmium.osm.WAY | osmium.osm.RELATION,
                                  thread_pool=osmium.io.ThreadPool(1))
    if reader.header.get("osmosis_replication_timestamp") != "2026-12-26T21:21:21Z":
        raise ValueError("Unexpected Nevada edition")
    reader.with_locations("sparse_mem_array").with_filter(
        osmium.filter.KeyFilter("highway", "barrier", "restriction", "restriction:motorcar",
                                "restriction:motor_vehicle", "crossing", "railway", "traffic_sign"))
    totals = Counter()
    def emit(fd, data):
        fd.write(json.dumps(data, sort_keys=True, separators=(',', ':'), allow_nan=False) + '\n')
    with ExitStack() as stack:
        def stream(name):
            return stack.enter_context((directory / name).open("x", encoding="utf-8"))
        ways, nodes, turns = map(stream, ('ways.jsonl', 'nodes.jsonl', 'turns.jsonl'))
        for obj in reader:
            tags = obj.tags
            if obj.is_node():
                if not obj.location.valid():
                    continue
                x, y = road.xy(obj)
                if overlaps(x, y, x, y):
                    emit(nodes, [obj.id, x, y, useful(tags)])
                    totals['tags'] += 1
                continue
            if obj.is_relation():
                if tags.get('type','').startswith('restriction'):
                    members = [[m.role,m.type,m.ref] for m in obj.members if m.role in ('from','via','to')]
                    emit(turns, [obj.id, useful(tags), members])
                    totals['restrictions'] += 1
                continue
            rank = selected(obj)
            if not rank or len(obj.nodes) < 2:
                continue
            # Keep complete intersecting ways. Never bridge an invalid location.
            track = []
            hit = False
            for n in obj.nodes:
                if not n.location.valid():
                    track = []
                    break
                x, y = road.xy(n)
                if track and not hit:
                    hit = overlaps(track[-1][1], track[-1][2], x, y)
                track.append([n.ref, x, y])
            if track and hit:
                emit(ways, [obj.id, rank, useful(tags), track])
                totals[tags['highway']] += 1
                totals['ways'] += 1
                totals['nodes'] += len(track)
    result = dict(sha256=road.SHA, clock=road.STAMP, totals=totals)
    (directory/'edition.json').write_text(json.dumps(result, indent=2, sort_keys=True)+'\n')
    print(json.dumps(totals, sort_keys=True))


if __name__ == '__main__':
    parser = ArgumentParser(description=__doc__)
    parser.add_argument('pbf',type=Path)
    parser.add_argument('temporary_directory',type=Path)
    args = parser.parse_args()
    survey(args.pbf, args.temporary_directory)
