"""Routing support for a visual reconstruction of county stormwater.

The original county graph is undirected. Walk only shared survey nodes and
stop at ambiguous junctions. Follow fitted fall over a reach, not digitizing
order. A culvert can contribute delay but has no paint. Tributary areas in
Clark master-plan tables use square miles, converted to hectares here.
"""

import math
import re
import sqlite3
import struct
from collections import Counter, defaultdict

import numpy as np
from scipy.ndimage import map_coordinates

from ..premises.layers import LEFT, TOP
from ..south_district.grid import world

# Approximate Manning roughness, not a county rating curve. Earth/wash,
# riprap and turf have more drag than finished concrete. Canonical reach
# dimensions come from the county record rather than the artwork.
ROUGH = {1: 40, 2: 30, 3: 15, 4: 39, 5: 28, 6: 35, 7: 35, 8: 21}
DATA = struct.Struct("<IIIHHHHHHHHIIIIi")
assert DATA.size == 48
# Positive east-going direction checked from inlet and outlet evidence.
WINNICK = {1331, 1332, 1333, 1334, 1357, 1367, 1365, 1383, 1311}


def ground(grid, e, n):
    x, y = world(np.array(e), np.array(n))
    return 0.1 * map_coordinates(
        grid,
        [(y - TOP) / 2 + 1, (x - LEFT) / 4 + 1],
        order=1,
        output=np.float32,
        cval=np.nan,
        mode="constant",
    )


def banks(d):
    side = d.get("SS_H_V")
    if not side:
        found = re.search(r"(\d+(?:\.\d+)?)\s*:\s*1\s*SS", d["FAC_DESC"] or "")
        side = found.group(1) if found else None
    try:
        return min(
            12,
            max(
                0, float(side if side is not None else (0 if d["FACTYPE"] == 3 else 2))
            ),
        )
    except (ValueError, TypeError):
        return 0.0


def depth(d):
    return round(min(30, max(0, float(d.get("D_H_FT") or 0) * 0.3048)) * 1000)


def connection(db, grid):
    """Orient only real connected paths. Retain unresolved systems separately."""
    c = sqlite3.connect("file:" + str(db) + "?mode=ro", uri=True)
    nodes = {i: (e, n) for i, e, n in c.execute("select id,utm_e,utm_n from nodes")}
    keys = list(nodes)
    e, n = np.array(list(nodes.values())).T
    # Coarse relief is for a fall check over long distances only.
    levels = np.stack(
        [
            ground(grid, e + a, n + b)
            for a, b in ((0, 0), (-14, 0), (14, 0), (0, -14), (0, 14))
        ]
    )
    heights = dict(zip(keys, np.median(levels, axis=0)))
    rows = c.execute("""select f.object_id,e.a,e.b,e.length_m,
           f.visibility,coalesce(json_extract(f.raw_json,'$.TRIB_AREA'),0),
           f.kind,f.system,coalesce(f.slope_ftft,0)
        from edges e join parts p using(pid) join facilities f on p.facility_key=f.key
        where f.layer='Channels' and f.network_type=1 order by e.id""").fetchall()
    c.close()
    neighbors = defaultdict(set)
    records = {}
    freq = Counter(r[0] for r in rows)
    for k, a, b, length, vis, area, kind, sys, slope in rows:
        if freq[k] != 1 or a == b or length <= 0 or vis == "context":
            continue
        records[k] = (a, b, length, vis, area, kind, sys, slope)
        neighbors[a].add(k)
        neighbors[b].add(k)
    links = {}
    for key in sorted(records):
        a, b, _, _, area, _, sys, _ = records[key]
        if key in WINNICK:
            links[key] = (a, b) if nodes[a][0] < nodes[b][0] else (b, a)
            continue

        # Inspect the continuation on either end where exactly one
        # link continues, including buried boxes below street crossings.
        def follow(origin, key=key, sys=sys):
            i = origin
            prior = key
            dist = 0
            for step in range(20):
                pair = neighbors[i] - {prior}
                if len(pair) != 1 or dist >= 300:
                    break
                j = next(iter(pair))
                v, w, l, _, _, _, system, _ = records[j]
                if sys != system:
                    break
                i = v if i == w else w
                dist += l
                prior = j
            return i

        s, t = follow(a), follow(b)
        if s == t:
            continue
        drop = heights[s] - heights[t]
        if not math.isfinite(drop) or abs(drop) < 1.65:
            continue
        if drop < 0:
            a, b = b, a
        if heights[b] - heights[a] > 2.1:
            continue

        # Reject physically increasing tributary area upstream on a
        # like-for-like, single-stem connection.
        def disagree(i, up, key=key, sys=sys, area=area):
            pair = neighbors[i] - {key}
            if len(pair) != 1:
                return False
            other = records[next(iter(pair))]
            if other[6] != sys or not other[4] or not area:
                return False
            return other[4] > area * 1.25 if up else other[4] * 1.25 < area

        if not disagree(a, True) and not disagree(b, False):
            links[key] = (a, b)
    parents = defaultdict(list)
    for k, (a, b) in links.items():
        parents[b].append(k)
    result = {}
    for k, (a, b) in links.items():
        # Travel without adding two areas from the same catchment. Use
        # only the principal upstream branch as a rain sampling point.
        origin = a
        seen = {k}
        hidden = 0
        length = records[k][2] * 0.5
        donor = 0
        while length < 5000:
            found = [
                j
                for j in parents[origin]
                if j not in seen and records[j][6] == records[k][6]
            ]
            if not found:
                break
            found.sort(key=lambda j: (-records[j][4], j))
            if len(found) > 1 and records[found[0]][4] <= records[found[1]][4]:
                break
            donor = found[0]
            seen.add(donor)
            origin = links[donor][0]
            length += records[donor][2]
            if records[donor][3] == "underground":
                hidden += records[donor][2]
        result[k] = (nodes[a], nodes[origin], length, hidden, donor)
    return result


def nearest(stations, e, n):
    if not stations:
        return 0, 0
    d, i = min(
        (math.hypot(e - x, n - y), j + 1) for j, (_, x, y, _) in enumerate(stations)
    )
    if d > 8500:
        return 0, 0
    return i, round(d)


def pack(gauges, routes, d, e, n, oid, kind):
    if kind > 0:
        local = nearest(gauges, e, n)
        return DATA.pack(0, 0, 0, 0, 0, 0, 0, *local, 0, 0, 0, 0, 0, 0, 0)
    width = round(min(600, max(0, float(d.get("W_FT") or 0) * 0.3048)) * 1000)
    slope = round(min(0.5, max(0, float(d.get("SLOPE_FTFT") or 0))) * 1e6)
    area = round(min(1e6, max(0, float(d.get("TRIB_AREA") or 0) * 258.99881)))
    side = round(banks(d) * 100)
    rough = ROUGH.get(d["FACTYPE"], 30)
    # Only estimate flow velocity with a resolved geometry and grade.
    flags = 1 if oid in routes or d.get("cambridge") else 0
    if oid in WINNICK:
        flags |= 2
    if width and area and slope and depth(d):
        flags |= 4
    if d.get("portal"):
        # Exposed concrete opening. The adjoining box grade and
        # contributing area are proxies, not a surveyed velocity.
        flags |= 8
        side = 0
        rough = 15
    _, (up_e, up_n), dist, buried, parent = routes.get(oid, ((e, n), (e, n), 0, 0, 0))
    if d.get("portal"):
        dist = buried = 0
        up_e, up_n = e, n
        parent = 0
    # Estimated time of travel for runoff arriving from the sampled
    # upstream reach. Actual displayed speed is solved from the section.
    nominal = min(7, max(1.2, 0.22 ** (2 / 3) * math.sqrt(slope * 1e-6) * 1000 / rough))
    lag = min(5400, round(dist / nominal))
    return DATA.pack(
        width,
        slope,
        area,
        rough,
        side,
        flags,
        lag,
        *nearest(gauges, e, n),
        *nearest(gauges, up_e, up_n),
        round(up_e),
        round(up_n),
        round(dist),
        round(buried),
        parent,
    )


def recording(gauges):
    directory = bytearray()
    events = bytearray()
    for site, e, n, rows in gauges:
        directory.extend(struct.pack("<5I", site, e, n, len(events) // 8, len(rows)))
        for s, q in rows:
            events.extend(struct.pack("<II", s, q))
    return directory + events
