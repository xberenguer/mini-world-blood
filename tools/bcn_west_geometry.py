"""Prepare the optional Barcelona municipal building extension, off the rendering path.

Only the first generation needs the geographic dependencies. All geometric
decisions are made in the same decimetre lattice used by the Blood renderer.
"""
from collections import Counter
import hashlib
import re
import struct

import numpy as np
import shapely as sg

from bcn_pack import read_ldn
from bcn_west_source import PARTS, parents, parts

# The projected position is (83641*(lon-2.170), 111061*(lat-41.387)) metres.
LOW = (-102400, -81920)
HIGH = (53760, 94720)
CORE_SHA = "db62995680c1800318bdb90fab70aef50f64c626fd4976919af83dfb7244e9b2"
MIN_DM2 = 200


def projection(lonlat):
    return np.rint((lonlat-[2.170, 41.387])*[836410., 1110610.])


def height_dm(floors, year):
    # Match the public Volta survey outside Ciutat Vella, including its
    # float32-to-decimetre quantization. No invented survey year is stored.
    if not 1 <= floors <= 46:
        raise ValueError("unsupported floors")
    if floors == 1:
        return 45
    upper_cm = 335 - 4*min(10, max(0, year-1940))
    return round(float(np.float32((560 + upper_cm*(floors-1))/100))*10)


def core(data_dir):
    # Only own records; every tile has neighbor duplicates for local drawing.
    digest = hashlib.sha256()
    owners, sections = [], []
    for path in sorted((data_dir / 'cells').iterdir()):
        if not re.fullmatch(r'-?\d+_-?\d+\.json', path.name):
            continue
        h, a = read_ldn(path)
        digest.update(path.name.encode("ascii") + b"\0" + hashlib.sha256(path.read_bytes()).digest())
        n = h['own']
        if n:
            owners.extend(a['gid'][:n])
            p = a['rings'][:n+1]
            at = a['ring.at'][:p[-1]+1]
            xy = np.rint(a['ring.xy'][:at[-1]*2].reshape(-1, 2)*[10., -10.])
            rings = sg.linearrings(xy, indices=np.repeat(np.arange(len(at)-1), np.diff(at)))
            sections.append(sg.polygons(rings, indices=np.repeat(np.arange(n), np.diff(p))))
    if digest.hexdigest() != CORE_SHA or sorted(owners) != list(range(131672)):
        raise ValueError("unregistered BCN1 source")
    geometry = np.concatenate(sections)
    # Correct collapsed edges only on a temporary exclusion mask. No original
    # footprint, part ID, hole, height or roof material is ever re-encoded.
    bad = ~sg.is_valid(geometry)
    geometry[bad] = sg.make_valid(geometry[bad], method="structure", keep_collapsed=False)
    return sg.STRtree(geometry)


def outside_core(geometry, tree):
    """Touching an existing wall is allowed. Positive area is not."""
    keep = np.ones(len(geometry), dtype=bool)
    # Reject the large set of ordinary duplicates without running expensive
    # polygon predicates on every floor in the city centre.
    seen, _ = tree.query(sg.point_on_surface(geometry), predicate="within")
    keep[seen] = False
    left = np.flatnonzero(keep)
    idx, near = tree.query(geometry[left], predicate="intersects")
    hit = sg.relate_pattern(geometry[left[idx]], tree.geometries[near], "T********")
    keep[left[idx[hit]]] = False
    return keep


def in_sheet(polygons):
    b = sg.bounds(polygons)
    return (np.all(b[:, :2] >= LOW, axis=1) & np.all(b[:, 2:] <= HIGH, axis=1)
            & (sg.area(polygons) >= MIN_DM2) & sg.is_valid(polygons))


def supplement(folder, source, lookup, tree):
    town, ref, floors, wkb = parts(folder, source)
    picked = (floors >= 1) & (floors <= 46)
    polys = sg.from_wkb(wkb[picked])
    if not np.all(sg.get_type_id(polys) == 3):
        raise ValueError("unexpected cadastral geometry")
    polys = sg.transform(polys, projection)
    # Hold complex outlines unless their simplified walls stay within half a
    # metre of the survey. The final size check uses the complete hole count.
    big = sg.get_num_coordinates(polys) > 238
    polys[big] = sg.simplify(polys[big], 5.0, preserve_topology=True)
    valid = np.flatnonzero(in_sheet(polys))
    chosen = valid[outside_core(polys[valid], tree)]
    positions, info = [], []
    for ix, original in zip(chosen, np.flatnonzero(picked)[chosen]):
        code = town[original]
        key = (code, ref[original].split('_', 1)[0])
        if key not in lookup:
            continue
        year, ruin, retail = lookup[key]
        if ruin:
            continue
        positions.append(ix)
        info.append((height_dm(int(floors[original]), year), year, retail, int(code)))
    return sg.remove_repeated_points(polys[positions]), np.array(info, np.int32).reshape(-1, 4)


def collisions(polygons):
    first, second = sg.STRtree(polygons).query(polygons, predicate="intersects")
    pair = first < second
    a, b = first[pair], second[pair]
    shared = sg.relate_pattern(polygons[a], polygons[b], "T********")
    idx = np.flatnonzero(shared)
    order = idx[np.lexsort((b[idx], a[idx]))]
    return a[order], b[order]


def batches(a, b):
    """Resolve one neighbor per source at each pass, in stable source order."""
    if not len(a):
        return
    sequence = np.lexsort((b, a))
    a, b = a[sequence], b[sequence]
    rank = np.arange(len(a)) - np.searchsorted(a, a)
    for j in range(rank.max()+1):
        group = rank == j
        yield a[group], b[group]


def agree_walls(polygons):
    # Intermediate vertices on opposite sides of a wall can differ after
    # quantization. A strictly sub-grid snap adds the neighbor's surveyed
    # vertex, and cannot shift two distinct existing integer vertices together.
    a, b = collisions(polygons)
    for src, dst in batches(np.r_[a, b], np.r_[b, a]):
        shared = sg.snap(polygons[src], polygons[dst], 0.99)
        ok = sg.is_valid(shared)
        polygons[src[ok]] = shared[ok]


def reconcile(polygons, info, tree):
    # Higher roof wins within actual intersecting units. At equal height use
    # the larger part first. Preserve source order as the final tie breaker.
    order = np.lexsort((np.arange(len(info)), -sg.area(polygons), -info[:, 0]))
    p, data = polygons[order], info[order]
    agree_walls(p)
    a, b = collisions(p)
    # Ambiguous residual crossings get a one-decimetre setback on the lower
    # surface only. Re-snap the result to the exact integer codec lattice.
    for lo, hi in batches(b, a):
        clip = sg.buffer(p[hi], 1., join_style='mitre')
        p[lo] = sg.set_precision(sg.difference(p[lo], clip), 1.)
    p, ids = sg.get_parts(p, return_index=True)
    p = sg.set_precision(p, 0.)
    keep = np.flatnonzero((sg.get_type_id(p) == 3) & in_sheet(p))
    p, data = p[keep], data[ids[keep]]
    # A fresh verification after lattice conversion also catches any new
    # contact created by a shared-wall adjustment at the old city boundary.
    keep = outside_core(p, tree)
    _, conflict = collisions(p)
    keep[conflict] = False
    return p[keep], data[keep]


def encode_parts(p, data):
    rings, owner = sg.get_rings(p, return_index=True)
    nr = np.bincount(owner)
    sizes = sg.get_num_coordinates(rings) - 1
    nv = np.bincount(owner, weights=sizes).astype(np.int32)
    if np.min(sizes) < 3:
        raise ValueError("degenerate wall")
    xy = sg.get_coordinates(rings)
    if not np.all(xy == np.rint(xy)):
        raise ValueError("unregistered coordinates")
    ends = np.cumsum(sizes+1) - 1
    xy = np.delete(xy, ends, axis=0).astype(np.int32)
    bounds = sg.bounds(p).astype(np.int32)
    tile = ((bounds[:, :2] + bounds[:, 2:]) // 5120)*2560
    rel = xy - np.repeat(tile, nv, axis=0) + 32768
    if rel.min() < 0 or rel.max() > 65535:
        raise ValueError("building exceeds its owner tile")
    raw = memoryview(rel.astype('<u2')).cast('B')
    stream, stats = bytearray(), Counter()
    start, offset = 0, 0
    header = struct.Struct('<ii4H4HIBB')
    for k, (r, v) in enumerate(zip(nr.tolist(), nv.tolist())):
        # The base reader shares a fixed scan budget for holes and edges.
        if r <= 31 and v <= 238:
            e, n = tile[k]
            a, b, c, d = bounds[k]
            h, year, use, code = data[k]
            key = 131672 + stats['parts']
            stream.extend(header.pack(e, n, a-e+32768, b-n+32768, c-e+32768, d-n+32768,
                                      h, 0, year, use, key, r, v))
            stream.extend(sizes[start:start+r].astype('u1').tobytes())
            stream.extend(raw[offset:offset+4*v])
            stats['parts'] += 1
            stats[int(code)] += 1
            stats['rings'] += r
            stats['points'] += v
        else:
            stats['oversize'] += 1
        start += r
        offset += 4*v
    return stream, stats


def build(data_dir):
    folder = data_dir.parent.parent/'west'
    lookup = parents(folder)
    tree = core(data_dir)
    groups = [supplement(folder, i, lookup, tree) for i in PARTS]
    p, info = (np.concatenate(xs) for xs in zip(*groups))
    del groups
    p, info = reconcile(p, info, tree)
    return encode_parts(p, info)
