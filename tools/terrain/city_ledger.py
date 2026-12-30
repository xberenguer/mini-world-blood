"""Rebuild just the historical Las Vegas arterial and overpass input rows.

Offline only, derived from the December 26 Nevada extract.
© OpenStreetMap contributors, ODbL 1.0. Keep OSM IDs and names outside Git.
Install pyosmium for the survey pass only. See docs/CITYLEDGER.md.
"""
import argparse
import hashlib
import json
import os
import sys
from pathlib import Path
from tempfile import TemporaryDirectory

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
import outer_decks as decks
import outer_network as net
import valley_roads as road


# The approved regional selection is checked during the same traversal. It
# exercises projected positions, tags, order, ranking and the outer fringe.
OUTER_WAYS = '8c48fb2faed91a86b0dffb7b13468d92ab86e5fa4e565f747bf72e69ea61618c'
OUTER_NODES = 'd4df1e4f9d05a1b862595ff07893927f85ecf075f94e3c86055a394e661599f6'
FILES = {
    'ways':  '55aedf970689f9d4aa05173cb94881ec3090829ca25c32db09a44e1c59af22fa',
    'nodes': 'a9fc6232f44958ae8da49970ccefc3230d0aaf27e6b857c95d77008bbf8bc9da',
    'turns': '4a80b480858a354a90e9eacbd9e559e1fbcb5ecfe4476c10232e097429d7a282',
}
DIGESTS = tuple(FILES.values())
TIME = '2026-12-26T21:21:21Z'
KEYS = ('highway', 'barrier', 'restriction', 'restriction:motorcar',
        'restriction:motor_vehicle', 'crossing', 'railway', 'traffic_sign')
CITY = tuple(v*net.Q for v in net.CITY)
VALLEY = tuple(v*net.Q for v in net.OUTER)


def encode(row):
    return (json.dumps(row, sort_keys=True, separators=(',', ':'), allow_nan=False)+'\n').encode()


def digest(path):
    with path.open('rb') as f:
        return hashlib.file_digest(f, 'sha256').hexdigest()


def verify(folder):
    """Require the complete reviewed compact edition, in order."""
    for stem, expected in FILES.items():
        name = folder / (stem+'.jsonl')
        if digest(name) != expected:
            raise ValueError(f'unrecognized city survey file {name.name}')


def source(path):
    if digest(path) != road.SHA:
        raise ValueError('expected the December 26 Nevada PBF')
    # Staging and rechecking a completed input folder require no native GIS dependencies.
    import osmium
    reader = osmium.FileProcessor(path, osmium.osm.NODE | osmium.osm.WAY | osmium.osm.RELATION,
                                  thread_pool=osmium.io.ThreadPool(1))
    if reader.header.get('osmosis_replication_timestamp') != TIME:
        raise ValueError('unexpected Nevada edition')
    reader.with_locations('sparse_mem_array').with_filter(osmium.filter.KeyFilter(*KEYS))
    import outer_survey as survey
    if (survey.Q, survey.CITY, survey.LIMITS) != (net.Q, net.CITY, net.OUTER):
        raise ValueError('regional and city registration disagree')
    return reader, survey


def inside(x, y, rect):
    l, t, r, b = rect
    return l <= x < r and t <= y < b


def touches(x, y, u, v):
    # Conservative selection. Retain a complete way if a segment envelope
    # touches the city. city_traffic.free makes the stricter final 42-sample cut.
    l, t, r, b = CITY
    return min(x, u) < r and max(x, u) >= l and min(y, v) < b and max(y, v) >= t


def way_record(obj, outer, survey):
    rank = survey.selected(obj)
    if not rank or len(obj.nodes) < 2:
        return None
    track = []
    interior = exterior = regional = False
    for node in obj.nodes:
        if not node.location.valid():
            return None
        x, y = road.xy(node)
        if track:
            _, a, b = track[-1]
            regional = regional or survey.overlaps(a, b, x, y)
            interior = interior or touches(a, b, x, y)
        exterior = exterior or not inside(x, y, CITY)
        track.append([node.ref, x, y])
    tags = survey.useful(obj.tags)
    if regional:
        outer.update(encode([obj.id, rank, tags, track]))
    if not interior:
        return None
    # The two lists consumed by city_traffic.city. Preserve each way once, in
    # survey order, including non-arterial bridges that can hide a car.
    if not decks.grade(tags) and not (rank in (3, 4, 5) and tags.get('name')):
        return None
    return [obj.id, 3 if exterior else 1, rank, tags, track]


def write(reader, folder, survey):
    outer_ways, outer_nodes = hashlib.sha256(), hashlib.sha256()
    tags_by_id, used = [], set()
    counts = dict.fromkeys(FILES, 0)
    with (folder/'ways.jsonl').open('xb') as ways, (folder/'turns.jsonl').open('xb') as turns:
        for obj in reader:
            if obj.is_node():
                if not obj.location.valid():
                    continue
                x, y = road.xy(obj)
                tagged = encode([obj.id, x, y, survey.useful(obj.tags)])
                if survey.overlaps(x, y, x, y):
                    outer_nodes.update(tagged)
                if inside(x, y, VALLEY):
                    tags_by_id.append((obj.id, tagged))
            elif obj.is_way():
                row = way_record(obj, outer_ways, survey)
                if row is not None:
                    ways.write(encode(row))
                    counts['ways'] += 1
                    used.update(n for n, _, _ in row[-1])
            elif obj.is_relation() and obj.tags.get('type', '').startswith('restriction'):
                members = [[m.role, m.type, m.ref] for m in obj.members if m.role in ('from', 'via', 'to')]
                turns.write(encode([obj.id, survey.useful(obj.tags), members]))
                counts['turns'] += 1
    with (folder/'nodes.jsonl').open('xb') as nodes:
        for n, tagged in tags_by_id:
            if n in used:
                nodes.write(tagged)
                counts['nodes'] += 1
    if outer_ways.hexdigest() != OUTER_WAYS or outer_nodes.hexdigest() != OUTER_NODES:
        raise ValueError('regional survey mismatch')
    verify(folder)
    return counts


def recover(pbf, folder):
    if os.path.lexists(folder):
        raise FileExistsError(folder)
    reader, survey = source(pbf)
    # No partial survey is ever used. The destination must be a fresh path.
    with TemporaryDirectory(dir=folder.parent) as tmp:
        staged = Path(tmp)/'survey'
        staged.mkdir(mode=0o700)
        counts = write(reader, staged, survey)
        if os.path.lexists(folder):
            raise FileExistsError(folder)
        staged.rename(folder)
    return counts


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('pbf', type=Path)
    parser.add_argument('new_folder', type=Path)
    args = parser.parse_args()
    print(json.dumps(recover(args.pbf, args.new_folder), sort_keys=True))
