"""Prepare the optional Cajon Wash replay. See docs/world/CAJONWASH.md."""
import argparse
import csv
from datetime import datetime, timezone
from decimal import Decimal
from hashlib import sha256
import json
from pathlib import Path
import struct

import numpy as np
import shapely as sh
from shapely.ops import substring

if __package__:
    from . import i15_crossings as crossing
else:
    import i15_crossings as crossing

ORIGIN = np.array([457000., 3786000.])
SURVEY = "d7dcdccc6f50f00fa512422a6ef5e6435a7ad1fe09ded4cdc5f439b411c20d75"
LAND = "55423c63a2a5460b969c1a73b426a80feed603bcebf47778253532d4c7cfd227"
HEIGHT = "f9920c639946470033f7c6a5779e54856a5fb73ca16fbe290268f3b0277cf3f7"
RELEASE = "37a59528aa1c4f881cb5c4b8d09d7dc61f97f1f4b16f3e8007567d369cadab32"
START = 1707004800
STEP = 900


def weather(source, report):
    records = {}
    for item in json.loads(source.read_bytes())["features"]:
        r = item["properties"]
        when = datetime.fromisoformat(r["time"])
        if (r["monitoring_location_id"] != "USGS-11063510" or r["parameter_code"] != "00060" or
                r["unit_of_measure"] != "ft^3/s" or r["approval_status"] != "Approved" or
                when.tzinfo is None or when in records):
            raise ValueError("unexpected USGS station, unit, duplicate or unapproved observation")
        records[when] = int(100 * Decimal(r["value"]))
    if [when.timestamp() for when in sorted(records)] != [START+i*STEP for i in range(385)]:
        raise ValueError("expected complete quarter-hour USGS series")
    with report.open() as f:
        hits = [r for r in csv.DictReader(f) if r["WFO"] == "SGX" and r["TYPETEXT"] == "FLOOD"
                and "Keenbrook Rd" in r["REMARK"] and "Cajon Wash" in r["REMARK"]]
    if len(hits) != 1:
        raise ValueError("missing Keenbrook storm report")
    when = datetime.strptime(hits[0]["VALID"], "%Y%m%d%H%M").replace(tzinfo=timezone.utc)
    return struct.pack("<385H", *(records[k] for k in sorted(records))), int(when.timestamp())


def terrain(atlas):
    d = np.frombuffer(crossing.verify((atlas/"i15-land.bin").read_bytes(), LAND), "u1")
    h = np.frombuffer(crossing.verify((atlas/"i15-height.bin").read_bytes(), HEIGHT), "u1")

    def cell(i, j):
        table = 64 + 2*((j >> 6)*576+(i >> 6))
        tile = d[table].astype(int) + 256*d[table+1].astype(int)
        if np.any(tile == 0):
            raise ValueError("water outside TRH1 footprint")
        x, y = i & 63, j & 63
        data = 64 + (tile-1)*5120
        k = data + 2*((y >> 2)*32+(x >> 1))
        anchor = h[k].astype(int) + 256*h[k+1].astype(int)
        return (anchor + h[data+1024+64*y+x].view("i1"))*.25

    def sample(points):
        x, y = ((points-[380928, 3763200])/8-.5).T
        i, j = np.floor([x, y]).astype(int)
        dx, dy = x-i, y-j
        a = cell(i, j)*(1-dx)+cell(i+1, j)*dx
        b = cell(i, j+1)*(1-dx)+cell(i+1, j+1)*dx
        return a*(1-dy)+b*dy
    return sample


def profile(line, ground, branch):
    # Preserve every mapped knot and densify long reaches. No imagery.
    curve = line.segmentize(48.)
    xy = np.asarray(curve.coords)
    s = np.r_[0, np.hypot(*np.diff(xy, axis=0).T).cumsum()]
    if np.any(np.diff(np.rint(s*10)) <= 0) or s[-1] > 6553.5:
        raise ValueError("invalid run length")
    u = np.gradient(xy, s, axis=0)
    side = np.c_[-u[:, 1], u[:, 0]]/np.linalg.norm(u, axis=1)[:, None]
    bed = ground(xy)
    if bed[0] <= bed[-1]:
        raise ValueError("stream points uphill")
    banks = []
    for sign in (-1, 1):
        # An illustrative wet half-width constrained by local relief.
        # Limit lateral spread where the first bank rises above the bed.
        run = np.full(len(bed), 13.)
        for m in (12, 8, 4):
            z = ground(xy + sign*m*side)
            run = np.where(z-bed > .60, m-.5, run)
        width = .6*run+.2*np.r_[run[0], run[:-1]]+.2*np.r_[run[1:], run[-1]]
        banks.append(width*(.40 if branch else 1.))
    print(f"{len(xy)} points, {s[-1]:.1f} m, ground {bed[0]:.1f} to {bed[-1]:.1f} m")
    data = np.rint(np.c_[xy-ORIGIN, s, *banks]*10).astype(int)
    return b"".join(struct.pack("<HHHBB", *row) for row in data)


def low_crossing(grid, line, road, node):
    tree, lines, tags = grid
    ford = line.intersection(road)
    if not isinstance(ford, sh.Point) or ford.distance(node) > .1:
        raise ValueError("road no longer crosses at the observed ford")
    hits = [i for i in tree.query(ford, predicate="dwithin", distance=3) if tags[i] == 1
            and line.intersects(sh.LineString(lines[i]))]
    if len(hits) != 1:
        raise ValueError("ambiguous TRS1 road at ford")
    segment = sh.LineString(lines[hits[0]])
    p, s, u = crossing.station(line, segment)
    if p.distance(ford) > 1.5 or abs(np.dot(u, np.diff(lines[hits[0]], axis=0)[0])/segment.length) > .45:
        raise ValueError("ford registration changed")
    return s, struct.pack("<HHhh", *np.rint((p.coords[0]-ORIGIN)*10).astype(int),
                          *np.rint(u*10000).astype(int))


def build(osm, gauge, report, atlas):
    raw = sorted(json.loads(osm.read_bytes())["elements"], key=lambda v: v["id"])
    items = {w["id"]: w for w in crossing.verify(raw, SURVEY)}
    heights = terrain(atlas)
    grid = crossing.road_grid(crossing.verify((atlas/"i15-streets.bin").read_bytes(), crossing.STREETS))
    route = crossing.verify((atlas/"i15-route.bin").read_bytes(), crossing.OUTBOUND)
    south = sh.LineString(np.frombuffer(route, "<u4", offset=64).reshape(-1, 3)[:, 1:]/100)
    road = crossing.geometry(items[7457882])
    points = []
    fords = b""
    for key, node in [(165583509, 9622939996), (466422452, 54550686)]:
        v = items[node]
        if (v["tags"]["ford"] != "yes" or node not in items[key]["nodes"] or
                node not in items[7457882]["nodes"] or items[key]["tags"]["intermittent"] != "yes"):
            raise ValueError("check road, junction and intermittent water tags")
        line = crossing.geometry(items[key])
        p = sh.Point(crossing.profile.route.UTM.transform(v["lon"], v["lat"]))
        _, mark = low_crossing(grid, line, road, p)
        fords += mark
        if key == 165583509:
            s = line.project(p)
            line = substring(line, s-225, s+6280)
            crossing.station(south, line)
            bridges = [w for w in items.values() if w["tags"].get("bridge") == "yes"
                       and crossing.profile.layer(w) > 0 and crossing.geometry(w).intersects(line)]
            if len(bridges) < 3:
                raise ValueError("verify the freeway decks at Devore")
        points.append(profile(line, heights, key != 165583509))
    flow, when = weather(gauge, report)
    header = struct.pack("<4s11I", b"TCW1", 32611, *ORIGIN.astype(int), START, STEP, len(flow)//2,
                         when, len(points[0])//8, len(points[1])//8, 64, 64+sum(map(len, points)))
    return header+fords+b"".join(points)+flow


def main():
    ap = argparse.ArgumentParser(description=__doc__)
    for name in ("osm", "gauge", "report", "atlas", "output"):
        ap.add_argument(name, type=Path)
    args = ap.parse_args()
    data = build(args.osm, args.gauge, args.report, args.atlas)
    print(len(data), sha256(data).hexdigest())
    if sha256(data).hexdigest() != RELEASE:
        raise ValueError("changed TCW1 inputs, review and repin before publishing")
    args.output.write_bytes(data)


if __name__ == "__main__":
    main()
