"""Intersect registered pavement, independent of vehicle access or tile duplicates.

© OpenStreetMap contributors, ODbL 1.0. The common projection and subdivision
were applied in the original VRD1/VST1 surveys. Keep their actual Q64 endpoints.
"""
from collections import defaultdict
from hashlib import sha256
from pathlib import Path
from typing import NamedTuple

import numpy as np
import shapely as sh


PINS = {
    "mountain-roads": "3cdbf2b86f988a9e30b528a4347b888cd71f42b2cfd50ff228a46a1288ab0a13",
    "mountain-streets": "c2b1a870b511854a6db22d2f5992c605574e41a2e5a7f30263f375bd64fe8b1f",
    "mountain-traffic": "bad85f46c30b1cdb1744694df1aff9b9a09f38477a6394017e10e279f3c9c004",
    "valley-flow": "ffe62eccc8fc619d46d635f2805c8d318a47ce81301da8e1f1bcb35f6151cacf",
    "city-traffic": "ef65531bd7ab5f3e82076a0c96ebc55434e39dc20eafebf6581b79c519eef6af",
    "district-traffic": "3909626a204ccb634daabd8177196a49866df28e97902e09915ceea244d430f2",
    "freeway-interior": "5fcb67d9983e29d24202d950702aa824480684de45917369d0528303a815af3a",
}
Q = 64


def checked(root: Path, name: str) -> bytes:
    with (root / (name + ".bin")).open("rb") as stream:
        data = stream.read(48 << 20)
        if stream.read(1) or sha256(data).hexdigest() != PINS[name]:
            raise ValueError(f"Unregistered {name} edition")
    return data


def ground(x, y):
    """Difference of two Q64 positions in ground metres."""
    return complex(.195327*x - .267761*y, -.186376*x - .277079*y) / (.104025233969*Q)


def vector(s):
    return ground(s[2]-s[0], s[3]-s[1])


def crossing(a, b, ends=False):
    """Allow endpoints on a split lane only after proving an interior road crossing."""
    x, y, u, v = a[:4]
    p, q, r, s = b[:4]
    u, v, r, s = u-x, v-y, r-p, s-q
    den = u*s - v*r
    if not den:
        return None
    t, f = ((p-x)*s-(q-y)*r)/den, ((p-x)*v-(q-y)*u)/den
    if not (0 <= t <= 1 and 0 <= f <= 1) or (not ends and min(t, f, 1-t, 1-f) <= 0):
        return None
    ratio = vector(a)/vector(b)
    return (x+t*u, y+t*v), abs(ratio.imag)/abs(ratio)


def road_rows(root, local):
    data = checked(root, "mountain-streets" if local else "mountain-roads")
    start = 16 if local else 0
    offset = np.frombuffer(data, "<u4", 10753, start+32)
    tile = np.repeat(np.arange(10752, dtype="i4"), np.diff(offset).astype("i4"))
    raw = np.frombuffer(data, "<i2,<i2,<i2,<i2,<u2,u1,u1", len(tile), start+43044)
    out = np.empty((len(tile), 7), dtype="i4")
    for j in range(7):
        out[:, j] = raw["f"+str(j)]
    for j in (0, 2):
        out[:, j] += (tile % 128*256-18944)*Q
        out[:, j+1] += (tile//128*256-10752)*Q
    return out


def continuations(decks):
    """Walk through same-level, same-class seams, including width changes.

    Never choose between two outgoing arms. Two incoming ramp decks may
    each continue into one shared same-level span at an exact merge.
    """
    ends = defaultdict(list)
    for i, r in enumerate(decks):
        ends[r[:2]].append(i)
        ends[r[2:4]].append(i)
    edges = defaultdict(set)
    for point, group in ends.items():
        for i in group:
            a = decks[i]
            next_ids = []
            for j in group:
                b = decks[j]
                if i == j or a[5:] != b[5:]:
                    continue
                ratio = vector(a)/vector(b)
                if (a[:2] == point) == (b[:2] == point):
                    ratio = -ratio
                if ratio.real > .90*abs(ratio):
                    next_ids.append(j)
            if len(next_ids) == 1:
                edges[i].add(next_ids[0])
    # Looking back from a shared span, both merging arms have physical
    # end caps. Include the touching piece of each as a receiver mask
    # only. Do not follow an ambiguous fork or use it to assign a lane.
    caps = defaultdict(set)
    for i, row in edges.items():
        for j in row:
            if i not in edges.get(j, ()):
                caps[j].add(i)
    return edges, caps


class Crossing(NamedTuple):
    point: tuple
    sine: float
    lower: tuple
    top: tuple
    caps: tuple


def survey(root):
    rows = np.concatenate([road_rows(root, False), road_rows(root, True)])
    decks = sorted({tuple(map(int, r)) for r in rows[(rows[:, 6] >= 16) & ((rows[:, 6] & 15) > 8)]})
    links, caps = continuations(decks)
    tree = sh.STRtree([sh.LineString([r[:2], r[2:4]]) for r in decks])
    seen, hits = set(), []
    for k in range(0, len(rows), 32768):
        lines = sh.linestrings(rows[k:k+32768, :4].reshape(-1, 2, 2))
        low, high = tree.query(lines, predicate="crosses")
        for i, j in zip(low, high):
            road, upper = tuple(map(int, rows[k+i])), decks[j]
            if (road[6] & 15) >= (upper[6] & 15) or (road, j) in seen:
                continue
            seen.add((road, j))
            hit = crossing(road, upper)
            if hit is None or hit[1] < .20:
                continue
            pt, sine = hit
            # A divided deck is two independent footprints. Follow only the
            # arm which crossed, through as many short pieces as are in reach.
            reach = (road[4]/20 + 26 + 20)/sine
            todo, selected, visited, ends = [j], [], set(), set()
            while todo:
                ix = todo.pop()
                if ix in visited:
                    continue
                visited.add(ix)
                r = decks[ix]
                if ix != j and min(abs(ground(pt[0]-r[m], pt[1]-r[m+1])) for m in (0, 2)) > reach:
                    continue
                selected.append(r[:5])
                ends.update(decks[k][:5] for k in caps.get(ix, ()))
                todo.extend(links.get(ix, ()))
            hits.append(Crossing(pt, sine, road, tuple(sorted(selected)),
                                 tuple(sorted(ends.difference(selected)))))
    return sorted(hits)
