"""Verify full footprints, local road context and visible housing depth."""
from collections import defaultdict

import numpy as np
import shapely as sh

from . import east_clearance as clear, inner_clearance as survey, lots

SOURCE_COUNT = 313137


def edge_conflicts(shapes, field):
    """Test even small intersections with street, sidewalk, solar and protected squares.

    The foreground pass already tests every sample center. Any further
    square touching the outline must contain an edge or part of a corner.
    Each such center is one of the four neighbors of a densified vertex.
    """
    perimeter = sh.segmentize(sh.get_exterior_ring(shapes), .9)
    points, owners = sh.get_coordinates(perimeter, return_index=True)
    u, v = np.floor(points).astype("i4").T
    veto = np.zeros(len(shapes), bool)
    for dx, dy in ((0, 0), (1, 0), (0, 1), (1, 1)):
        x, y = u + dx, v + dy
        near = (survey.sample(field, x, y) & 143) != 0
        i = owners[near]
        a, b = x[near], y[near]
        boxes = sh.box(a - .5, b - .5, a + .5, b + .5)
        veto[i[sh.intersects(shapes[i], boxes)]] = True
    return veto


def frontage(centers, lines):
    """Closest named way, with catalog order breaking a tie at a junction."""
    pairs, distances = sh.STRtree(lines).query_nearest(centers, return_distance=True)
    which = np.lexsort((pairs[1], pairs[0]))
    i = which[np.r_[True, np.diff(pairs[0, which]) != 0]]
    if not np.array_equal(pairs[0, i], np.arange(len(centers))):
        raise ValueError("Incomplete street survey")
    return np.where((distances[i] >= 6) & (distances[i] <= 45), pairs[1, i], -1)


def context(pbf, shapes):
    """Separate absent residential land tags from explicit land-use conflicts."""
    from . import circuits
    streets = circuits.streets
    homes, other, local, named = [], [], [], []
    for way in streets.ways(pbf, circuits.HOME + circuits.VETO + survey.EXTRA):
        tags = way.tags
        if tags.get("highway") is None:
            polygon = circuits.ring(way)
            if polygon is not None:
                veto = any(tags.get(k) == v for k, v in circuits.VETO + survey.EXTRA)
                (other if veto else homes).append(polygon)
        elif survey.local_street(tags) and len(way.nodes) >= 2 and all(n.location.valid() for n in way.nodes):
            xy = np.array([streets.base.xy(n) for n in way.nodes]) / streets.Q - [lots.LEFT, lots.TOP]
            l, t, r, b = lots.OLD
            x, y = xy.T
            if x.max() < l - 64 or x.min() > r + 64 or y.max() < t - 64 or y.min() > b + 64:
                continue
            line = sh.LineString(lots.ground(xy))
            local.append(line)
            if (tags["highway"] in ("living_street", "residential") and tags.get("name", "").strip()
                    and streets.selected(way)):
                named.append(line)
    scale = sh.transform(shapes, lots.ground)
    centers = sh.centroid(scale)
    veto = np.zeros(len(shapes), bool)
    veto[sh.STRtree(other).query(scale, predicate="intersects")[0]] = True
    home = np.zeros(len(shapes), bool)
    home[sh.STRtree(homes).query(centers, predicate="within")[0]] = True
    near = np.zeros(len(shapes), bool)
    near[sh.STRtree(local).query(centers, predicate="dwithin", distance=60)[0]] = True
    return veto, home, near, frontage(centers, named)


def neighborhoods(centers, ways, support):
    """Require at least two other roofs on the same way and five within 100 m."""
    peers = support & (ways >= 0)
    ids = np.flatnonzero(peers)
    neighbors = sh.STRtree(centers[ids]).query(centers, predicate="dwithin", distance=100)
    i, j = neighbors[0], ids[neighbors[1]]
    close = i != j
    same = close & (ways[i] == ways[j])
    return (peers & (np.bincount(i[close], minlength=len(ways)) >= 5) &
            (np.bincount(i[same], minlength=len(ways)) >= 2))


def disjoint(shapes, body, priority):
    """Permit no polygon overlap and no repeated ground coordinates."""
    foot = body.foot
    ground = clear.Body(body.owner[foot], body.x[foot], body.y[foot], np.ones(foot.sum(), bool))
    return clear.distinct(shapes, ground, np.ones(len(shapes), bool), priority)


def receivers(body):
    """Find the front sample per building and identify shared receivers."""
    foot = np.flatnonzero(body.foot)
    key = body.keys()
    if len(np.unique(key[foot])) != len(foot):
        raise ValueError("Ground footprints intersect")
    level = body.y[foot[np.cumsum(body.foot, dtype="i4") - 1]] - body.y
    roof = np.r_[body.foot[1:], True]
    # lot_finish chooses the greatest ground row minus receiver row.
    # Adjacent rows from the same outline can project on the same receiver.
    order = np.lexsort((-level, body.owner, key))
    same = (np.diff(key[order]) == 0) & (np.diff(body.owner[order]) == 0)
    best = order[np.r_[True, ~same]]
    count = np.bincount(body.owner[best])
    tops = np.bincount(body.owner[best[roof[best]]], minlength=len(count))
    if not np.array_equal(tops, np.bincount(body.owner[foot])):
        raise ValueError("Inconsistent roof height")
    shared = np.diff(key[best]) == 0
    overlaps = defaultdict(list)
    for i in best[np.r_[False, shared] | np.r_[shared, False]]:
        overlaps[int(body.owner[i])].append((int(key[i]), int(level[i]), int(roof[i])))
    return count, tops, overlaps


def visible(body, earlier, priority):
    """Require 90% of every earlier roof, 80% of each new roof and 75% of each body.

    Each decision includes cumulative losses to other accepted buildings.
    Equal depth for distinct owners would require an identical ground tap.
    """
    count, tops, overlaps = receivers(body)
    n = len(count)
    if earlier + len(priority) != n:
        raise ValueError("Missing building")
    body_limit = count // 4
    top_limit = tops // 5
    top_limit[:earlier] = tops[:earlier] // 10
    lost = np.zeros(n, dtype="i4")
    hidden = np.zeros(n, dtype="i4")
    front = {}
    keep = np.ones(n, bool)
    for i in np.r_[np.arange(earlier), earlier + np.argsort(-priority, kind="stable")]:
        if i not in overlaps:
            continue
        changes = []
        for key, level, roof in overlaps[i]:
            prev = front.get(key)
            if prev is None:
                changes.append((key, level, roof))
                continue
            if i < earlier or prev[0] == level:
                raise ValueError("Unexpected prior overlap or depth tie")
            if level > prev[0]:
                loser, missed = prev[1:]
                changes.append((key, level, roof))
            else:
                loser, missed = i, roof
            lost[loser] += 1
            hidden[loser] += missed
            if lost[loser] > body_limit[loser] or hidden[loser] > top_limit[loser]:
                keep[i] = False
        if keep[i]:
            for key, level, roof in changes:
                front[key] = level, i, roof
        else:
            for key, _, _ in changes:
                if key in front:
                    _, owner, missed = front[key]
                    lost[owner] -= 1
                    hidden[owner] -= missed
    return keep[earlier:]


def survey_conflicts(shapes, ranges):
    """Require exactly one matching geometry in the complete Overture layer.

    Include multipart, tiny, low-confidence and non-residential structures
    omitted by the house selector. Even slight positive overlap is a veto.
    """
    from . import ground_land
    index = sh.STRtree(shapes)
    matched = np.zeros(len(shapes), "i4")
    conflict = np.zeros(len(shapes), bool)
    count = 0
    for batch in ground_land.buildings(ranges):
        count += len(batch)
        i, j = index.query(batch, predicate="intersects")
        same = sh.equals(batch[i], shapes[j])
        np.add.at(matched, j[same], 1)
        i, j = i[~same], j[~same]
        overlap = sh.area(sh.intersection(batch[i], shapes[j])) > 0
        conflict[j[overlap]] = True
    if count != SOURCE_COUNT or np.any(matched == 0):
        raise ValueError("Incomplete ground survey")
    return conflict | (matched > 1)
