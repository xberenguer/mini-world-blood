"""Build the metropolitan extension in small projected strips outside the inner sheet."""
from collections import Counter
import gzip
import struct

import numpy as np
import shapely as sg

import bcn_west as west
import bcn_west_geometry as geo
from bcn_metro import FIRST, HIGH, LOW
from bcn_metro_source import BOUNDS, PARTITIONS, parents, verify

# Coordinates are decimetres, matching the existing BCN1 tile codec.
STEP = 5120
CANDIDATE = struct.Struct('<IHHHH')
# Checked against the source at import. These bounds allow a small active
# frontier instead of one in-memory spatial index for a million outlines.
SPAN = (11000, 6000)


def ownership(start, stop):
    """Use the same bounding-box centre and half-open owner grid as span."""
    center = (start+stop)//2
    in_area = np.all((center >= LOW) & (center < HIGH), axis=1)
    extension = np.any((start < geo.LOW) | (stop > geo.HIGH), axis=1)
    return in_area & extension


def stage(folder, scratch):
    """Partition the original WKB into latitude bands, joining only numeric attributes."""
    import pyarrow.parquet as pq
    lookup = parents(folder/'metro')
    cols = ['municipality_code', 'local_id', 'floors_above_ground', 'geometry']
    touch = []
    counts = Counter()
    for i, expected in sorted(PARTITIONS.items()):
        path = folder/'building_parts'/f'part-{i:05d}.parquet'
        verify(path, expected)
        with pq.ParquetFile(path) as table:
            for batch in table.iter_batches(batch_size=16384, columns=cols+BOUNDS, use_threads=False):
                f = batch.column('floors_above_ground').to_numpy(zero_copy_only=False)
                a, c, b, d = [batch.column(k).to_numpy() for k in BOUNDS]
                lo = geo.projection(np.column_stack((a, b))).astype(np.int32)
                hi = geo.projection(np.column_stack((c, d))).astype(np.int32)
                keep = ownership(lo, hi) & (f >= 1) & (f <= 46)
                if not np.any(keep):
                    continue
                if np.any((hi-lo)[keep] > SPAN):
                    raise ValueError("unexpected source span")
                lo, hi = lo[keep], hi[keep]
                overlap = np.all((lo < geo.HIGH) & (hi > geo.LOW), axis=1)
                if np.any(overlap):
                    touch.append(np.column_stack((lo[overlap], hi[overlap])))
                p = batch.filter(keep)
                bands = (lo[:, 1]+hi[:, 1])//(STEP*2)
                groups = {}
                fields = [p.column(k).to_pylist() for k in cols]
                for band, city, key, floors, raw in zip(bands.tolist(), *fields):
                    name = (city + ' ' + key.split('_', 1)[0]).encode('ascii')
                    parent = lookup.get(name)
                    if parent is None or parent & 2:
                        counts['unmatched' if parent is None else 'ruin'] += 1
                        continue
                    if band not in groups:
                        groups[band] = bytearray()
                    groups[band].extend(CANDIDATE.pack(len(raw), int(city), floors,
                                                       parent >> 2, parent & 1))
                    groups[band].extend(raw)
                for band, data in groups.items():
                    with (scratch/f'{band}.wkb').open('ab') as out:
                        out.write(data)
    return np.concatenate(touch), counts


def band_input(path):
    rows, info = [], []
    with path.open('rb') as stream:
        while head := stream.read(CANDIDATE.size):
            size, town, floors, year, retail = CANDIDATE.unpack(head)
            if not 0 < size < 4*1024*1024:
                raise ValueError("invalid part length")
            raw = stream.read(size)
            if len(raw) != size:
                raise ValueError("incomplete part")
            rows.append(raw)
            info.append((geo.height_dm(floors, year), year, retail, town))
    p = sg.from_wkb(rows)
    if not np.all(sg.get_type_id(p) == 3):
        raise ValueError("unexpected part geometry")
    p = sg.transform(p, geo.projection)
    complex_ = sg.get_num_coordinates(p) > 238
    p[complex_] = sg.simplify(p[complex_], 5., preserve_topology=True)
    picked = sg.is_valid(p) & (sg.area(p) >= geo.MIN_DM2)
    return sg.remove_repeated_points(p[picked]), np.array(info, np.int32)[picked]


def body_shape(owner, rings, count, body):
    sizes = np.frombuffer(body, 'u1', rings, offset=22)
    xy = np.frombuffer(body, '<u2', 2*count, offset=22+rings).reshape(-1, 2)
    xy = xy.astype(np.int32)+(np.array(owner)-32768)
    lines = sg.linearrings(xy, indices=np.repeat(np.arange(rings), sizes))
    return sg.Polygon(lines[0], lines[1:])


def protected(data_dir, frontier):
    """Original and western outlines close enough to touch a crossing."""
    reach = sg.box(*((frontier+[-2, -2, 2, 2]).T))
    original = geo.core(data_dir)
    selected = original.geometries[np.unique(original.query(reach)[1])].tolist()
    del original
    boundary = sg.STRtree(reach)
    folder = data_dir.parent.parent/'west'
    with gzip.open(folder/'blocks.gz', 'rb') as stream:
        data = west.checked(stream.read(west.SIZE+1))
    for owner, bounds, rings, count, body in west.rows(data):
        a, b, c, d = bounds
        if (a > geo.LOW[0]+SPAN[0] and c < geo.HIGH[0]-SPAN[0] and
                b > geo.LOW[1]+SPAN[1] and d < geo.HIGH[1]-SPAN[1]):
            continue
        if len(boundary.query(sg.box(*bounds))):
            selected.append(body_shape(owner, rings, count, body))
    return sg.STRtree(selected)


def reconcile(p, info, protected_tree, previous):
    # Preserve older roofs and resolve quantized contacts with the preceding
    # strip before checking new ones. Bands only limit memory, never clip walls.
    box = sg.bounds(p)
    crosses = np.all((box[:, :2] < geo.HIGH) & (box[:, 2:] > geo.LOW), axis=1)
    keep = np.ones(len(p), bool)
    keep[crosses] = geo.outside_core(p[crosses], protected_tree)
    p, info = p[keep], info[keep]
    order = np.lexsort((np.arange(len(info)), -sg.area(p), -info[:, 0]))
    p, info = p[order], info[order]
    near = sg.STRtree(previous)
    if len(previous):
        a, b = near.query(p, predicate='intersects')
        contact = sg.relate_pattern(p[a], previous[b], 'T********')
        for src, dst in geo.batches(a[contact], b[contact]):
            wall = sg.snap(p[src], previous[dst], 0.99)
            ok = sg.is_valid(wall)
            p[src[ok]] = wall[ok]
    geo.agree_walls(p)
    a, b = geo.collisions(p)
    for lo, hi in geo.batches(b, a):
        clip = sg.buffer(p[hi], 1., join_style='mitre')
        p[lo] = sg.set_precision(sg.difference(p[lo], clip), 1.)
    p, ids = sg.get_parts(p, return_index=True)
    p = sg.set_precision(p, 0.)
    box = sg.bounds(p)
    valid = ((sg.get_type_id(p) == 3) & sg.is_valid(p) & (sg.area(p) >= geo.MIN_DM2)
             & ownership(box[:, :2], box[:, 2:]))
    p, info = p[valid], info[ids[valid]]
    # Recheck the encoded lattice, after all snaps, before assigning IDs.
    keep = geo.outside_core(p, protected_tree)
    if len(previous):
        keep &= geo.outside_core(p, near)
    _, conflict = geo.collisions(p)
    keep[conflict] = False
    return p[keep], info[keep]


def reindex(raw, first):
    """Use the existing whole-part encoding with the next metro identifier."""
    offset = 0
    while offset < len(raw):
        struct.pack_into('<I', raw, offset+24, first)
        first += 1
        offset += west.HEADER.size + raw[offset+28] + raw[offset+29]*4
    if offset != len(raw):
        raise ValueError("invalid strip length")
    return raw


def compile_strips(data_dir, scratch, frontier):
    protected_tree = protected(data_dir, frontier)
    previous = np.array([], dtype=object)
    gid = FIRST
    for band in range(LOW[1]//STEP, HIGH[1]//STEP):
        path = scratch/f'{band}.wkb'
        if not path.exists():
            continue
        p, info = band_input(path)
        p, info = reconcile(p, info, protected_tree, previous)
        if len(p):
            raw, counts = geo.encode_parts(p, info)
            yield reindex(raw, gid), counts
            gid += counts['parts']
        # Any source in a later band has centre >= next and height <= SPAN.
        # Retain every possible neighbor, including the rounding tolerance.
        next_n = (band+1)*STEP - SPAN[1]//2 - 2
        previous = np.concatenate((p[sg.bounds(p)[:, 3] >= next_n],
                                   previous[sg.bounds(previous)[:, 3] >= next_n]))
