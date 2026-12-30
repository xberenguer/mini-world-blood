"""Build the pinned Las Vegas OSM highway census. Offline use only.

© OpenStreetMap contributors, ODbL 1.0. Retain source attribution.
"""
from argparse import ArgumentParser
from array import array
from bisect import bisect_left
from collections import Counter
from contextlib import closing
import hashlib
import json
import os
from pathlib import Path
import sqlite3
from tempfile import TemporaryDirectory

import osmium
import osmium.version

from .. import valley_roads as roads
from .. import valley_streets as streets
from ..outer_curves import ground
from .rules import LOCAL, LIFECYCLE, classify, node_passage, road_class

STAMP = "2026-12-26T21:21:21Z"
Q = roads.Q
OUTER = (roads.LEFT, roads.TOP, roads.LEFT + roads.COLS*roads.SIDE, roads.TOP + roads.ROWS*roads.SIDE)
INNER = (streets.LEFT, streets.TOP, streets.RIGHT, streets.BOTTOM)
VALLEY = tuple(n*Q for n in OUTER)
CITY = tuple(n*Q for n in INNER)
NODE_KEYS = """highway barrier traffic_sign traffic_sign:forward traffic_sign:backward
traffic_signals traffic_signals:direction traffic_calming stop give_way crossing crossing:signals
railway noexit access vehicle motor_vehicle motorcar ford locked opening_hours entrance junction
access:conditional vehicle:conditional motor_vehicle:conditional motorcar:conditional
access:forward vehicle:forward motor_vehicle:forward motorcar:forward
access:backward vehicle:backward motor_vehicle:backward motorcar:backward
maxspeed impassable smoothness""".split()


def compact(data):
    return json.dumps(data, ensure_ascii=False, separators=(",", ":"), sort_keys=True)


def clip(x, y, u, v, box):
    """Closed boundary. Return None for no contact, zero for point contact."""
    left, top, right, bottom = box
    if ((x < left and u < left) or (x > right and u > right) or
            (y < top and v < top) or (y > bottom and v > bottom)):
        return None
    if (left <= x <= right and top <= y <= bottom and
            left <= u <= right and top <= v <= bottom):
        return 1.
    lo, hi = 0., 1.
    for p, q, a, b in ((x, u, left, right), (y, v, top, bottom)):
        if p == q:
            continue
        if p > q:
            a, b = b, a
        lo, hi = max(lo, (a-p)/(q-p)), min(hi, (b-p)/(q-p))
    return hi-lo if hi >= lo else None


def metrics(path):
    # Include complete original ways, counting each centreline once.
    mask, total, valley, city = 0, 0., 0., 0.
    for (_, x, y), (_, u, v) in zip(path, path[1:]):
        frac = clip(x, y, u, v, VALLEY)
        d = abs(ground(((u-x)/Q, (v-y)/Q)))
        total += d
        if frac is None:
            continue
        inner = clip(x, y, u, v, CITY)
        if inner is not None:
            mask |= 1
            city += d*inner
        if inner is None or frac > inner:
            mask |= 2
        valley += d*frac
    return mask, total, valley, city


def schema(db):
    sql = Path(__file__).with_name("census.sql").read_text(encoding="utf-8")
    tables, indexes = sql.split("-- Build after ingest", 1)
    db.executescript(tables)
    return indexes


def source(pbf):
    with pbf.open("rb") as f:
        if hashlib.file_digest(f, "sha256").hexdigest() != roads.SHA:
            raise ValueError("expected the pinned Nevada PBF")
    fp = osmium.FileProcessor(pbf, thread_pool=osmium.io.ThreadPool(1))
    if fp.header.get("osmosis_replication_timestamp") != STAMP:
        raise ValueError("unexpected Nevada replication time")
    return fp


def ingest(db, fp):
    # Nevada exceeds the 16M-node vector growth point of sparse_mem_array.
    # Ordered, packed columns keep an exact Q64 index without a second copy.
    ids, xs, ys = array("Q"), array("i"), array("i")
    wanted = set(NODE_KEYS)
    fp.with_filter(osmium.filter.KeyFilter("highway", *LIFECYCLE).enable_for(osmium.osm.WAY))
    counts = Counter()
    db.execute("BEGIN")
    for obj in fp:
        if obj.is_node():
            nid = obj.id
            if ids and nid <= ids[-1]:
                raise ValueError("expected sorted Nevada source")
            x, y = roads.xy(obj)
            ids.append(nid)
            xs.append(x)
            ys.append(y)
            if len(obj.tags) == 0:
                continue
            tags = dict(obj.tags)
            if wanted.isdisjoint(tags):
                continue
            db.execute("INSERT INTO nodes VALUES(?,?,?,?)", (nid, x, y, compact(tags)))
            counts["tagged_source"] += 1
        elif obj.is_way():
            if "highway" in obj.tags:
                counts["state_highway"] += 1
            else:
                counts["state_lifecycle"] += 1
            if len(obj.nodes) < 2:
                counts["short"] += 1
                continue
            path = []
            for n in obj.nodes:
                nid = n.ref
                i = bisect_left(ids, nid)
                if i == len(ids) or ids[i] != nid:
                    raise ValueError(f"unlocated way {obj.id} at node {nid}")
                path.append((nid, xs[i], ys[i]))
            if not any(clip(x, y, u, v, VALLEY) is not None
                       for (_, x, y), (_, u, v) in zip(path, path[1:])):
                continue
            mask, length, valley, city = metrics(path)
            tags = dict(obj.tags)
            h = road_class(tags)
            rank = roads.HIGHWAYS.get(h, int(h in LOCAL))
            access, dirs, reason = classify(tags)
            if not valley:
                access, dirs, reason = "review", 0, "zero mapped length"
            db.execute("INSERT INTO ways VALUES(?,?,?,?,?,?,?,?,?,?,?,?)",
                       (obj.id, h, compact(tags), mask, rank, access, dirs, reason,
                        len(path), length, valley, city))
            db.executemany("INSERT OR IGNORE INTO nodes(id,x64,y64) VALUES(?,?,?)", path)
            db.executemany("INSERT INTO way_nodes VALUES(?,?,?)",
                           ((obj.id, i, p[0]) for i, p in enumerate(path)))
            counts["ways"] += 1
            counts["vertices"] += len(path)
        elif obj.is_relation():
            if not obj.tags.get("type", "").startswith("restriction"):
                continue
            counts["state_turns"] += 1
            members = [(m.role, m.type, m.ref) for m in obj.members]
            if any(k == "w" and db.execute("SELECT 1 FROM ways WHERE id=?", (n,)).fetchone()
                   for _, k, n in members):
                db.execute("INSERT INTO turns VALUES(?,?,?)", (obj.id, compact(dict(obj.tags)), compact(members)))
                counts["turns"] += 1
    db.commit()
    counts["state_nodes"] = len(ids)
    return counts


def finish(db, indexes, counts):
    db.executescript(indexes)
    # Keep referenced nodes over the edge. Standalone control and barrier
    # points stay as context in the valley, never snapped to a nearby way.
    left, top, right, bottom = VALLEY
    db.execute("""DELETE FROM nodes WHERE tags <> '{}' AND
      (x64 NOT BETWEEN ? AND ? OR y64 NOT BETWEEN ? AND ? OR
       (json_type(tags,'$.highway') IS NULL AND json_type(tags,'$.barrier') IS NULL
        AND json_type(tags,'$.traffic_sign') IS NULL AND json_type(tags,'$.crossing') IS NULL
        AND json_type(tags,'$.traffic_calming') IS NULL AND json_type(tags,'$.stop') IS NULL
        AND json_type(tags,'$.give_way') IS NULL))
      AND NOT EXISTS(SELECT 1 FROM way_nodes WHERE node_id=nodes.id)""", (left, right, top, bottom))
    items = db.execute("SELECT id,tags FROM tagged_nodes")
    db.executemany("INSERT INTO passage VALUES(?,?)",
                   ((n, flag) for n, t in items if (flag := node_passage(json.loads(t)))))
    for k, v in {"sha256": roads.SHA, "stamp": STAMP, "valley": compact(OUTER),
                 "city": compact(INNER), "q": str(Q), "source_counts": compact(counts),
                 "lengths": "outer_curves.ground projected metres on Q64 chords",
                 "osmium": osmium.version.pyosmium_release, "sqlite": sqlite3.sqlite_version}.items():
        db.execute("INSERT INTO meta VALUES(?,?)", (k, v))
    db.commit()
    validate(db)
    db.execute("INSERT INTO meta VALUES('verified','1')")
    db.commit()


def validate(db):
    if db.execute("PRAGMA quick_check").fetchall() != [("ok",)]:
        raise ValueError("SQLite check failed")
    if db.execute("PRAGMA foreign_key_check").fetchone():
        raise ValueError("reference check failed")
    if db.execute("""SELECT id FROM ways WHERE mask NOT IN (1,2,3)
         OR city_m > valley_m + 1e-6 OR valley_m > length_m + 1e-6
         OR node_count <> (SELECT count(*) FROM way_nodes WHERE way_id=ways.id)
         OR (SELECT min(seq) FROM way_nodes WHERE way_id=ways.id) <> 0
         OR (SELECT max(seq) FROM way_nodes WHERE way_id=ways.id) <> node_count-1
         OR NOT json_valid(tags) LIMIT 1""").fetchone():
        raise ValueError("coverage or topology check failed")


def build(pbf, output):
    """Install the completed census without overwriting an existing path."""
    if os.path.lexists(output):
        raise FileExistsError(output)
    # The directory is on the target filesystem. link() cannot replace a
    # destination created by another writer during the survey.
    with TemporaryDirectory(dir=output.parent) as folder:
        staged = Path(folder) / output.name
        with closing(sqlite3.connect(staged)) as db:
            indexes = schema(db)
            counts = ingest(db, source(pbf))
            if counts["state_highway"] != 510281 or not counts["turns"] or not counts["tagged_source"]:
                raise ValueError("source census differs from the pinned edition")
            finish(db, indexes, counts)
        os.link(staged, output)
    return counts


def main():
    parser = ArgumentParser(description=__doc__)
    parser.add_argument("--osm", required=True, type=Path, help="pinned Nevada .osm.pbf")
    parser.add_argument("--output", required=True, type=Path, help="new SQLite path")
    args = parser.parse_args()
    try:
        print(compact(build(args.osm, args.output)))
    except (OSError, ValueError, sqlite3.Error, RuntimeError) as exc:
        parser.error(str(exc))


if __name__ == "__main__":
    main()
