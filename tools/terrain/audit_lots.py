"""Recheck every VLT1 ground sample against the published road and basin layers."""
from pathlib import Path

import numpy as np
import shapely

if __package__:
    from .export import FOOTPRINT_SURVEY, HOMES, LOT_INFILL, STREETS, SURVEY
    from .lots import OLD, WIDTH, checked, ground, surfaces, unpack
else:
    from export import FOOTPRINT_SURVEY, HOMES, LOT_INFILL, STREETS, SURVEY
    from lots import OLD, WIDTH, checked, ground, surfaces, unpack


# Intermediate survey for offline comparisons only. The shipping street
# file has its own independent pin in export.py.
SUBDIVISIONS = ("mountain-streets.bin", 2536052,
                "8a6103bc85beb4ef3dd4d5d706aa43beda20bb1e96dca80f181ecfbafb0773a7")


def road_segments(path, skip):
    data = path.read_bytes()
    index = np.frombuffer(data, '<u4', 10753, skip+32)
    pieces = np.frombuffer(data, '<i2', int(index[-1])*6, skip+32+4*10753)
    return index, pieces.reshape(-1,6)


def editions(folder):
    # The street and building updates can be installed independently.
    # File size chooses a pin. Only the full digest admits a layer.
    for original in SURVEY:
        name = original[0]
        for update in (HOMES, LOT_INFILL, STREETS, SUBDIVISIONS, FOOTPRINT_SURVEY[2]):
            if name == update[0] and (folder/name).stat().st_size == update[1]:
                yield update
                break
        else:
            yield original


def audit(folder):
    for name, size, digest in editions(folder):
        checked(folder/name, size, digest)
    data = (folder/'lots.bin').read_bytes()
    starts = np.frombuffer(data, '<u4', 10753, 32)
    origin = np.repeat(np.arange(10752, dtype='i4'), np.diff(starts).astype('i4'))
    spans = np.frombuffer(data, 'u1', offset=32+4*10753).reshape(-1,8)
    left = origin % 128 * 256 + spans[:,0]
    top = origin // 128 * 256 + spans[:,1]
    lift = (spans[:,4]+1)//3
    rows, x, y = unpack(top, left, left+spans[:,2])
    low, high, right, bottom = OLD
    if np.any((x >= low) & (x < right) & (y >= high) & (y-lift[rows] < bottom)):
        raise ValueError("A wall or roof intrudes into the original city")
    if len(np.unique(y*WIDTH+x)) != len(x):
        raise ValueError("Duplicate footprint samples")
    print(f"{len(x):,} unique samples. {np.sum(left%256+spans[:,2]>256):,} horizontal "
          f"crossings, {np.sum(top%256<lift):,} lifted crossings.")
    raw = np.memmap(folder/'basin.bin', dtype='u1', mode='r')
    relief = np.memmap(folder/'ridge.bin', dtype='u1', mode='r').reshape(-1,4)
    for start in range(0,len(x),200000):
        part = slice(start,start+200000)
        kind, land = surfaces(raw, relief, x[part], y[part])
        if np.any((kind == 2) | (kind == 3) | (land == 7)):
            raise ValueError("A footprint reused water or existing roof samples")
    # Check the decoded positions using the strokes in each receiving
    # section, including spans whose origin lies across the boundary.
    roads = [road_segments(folder/'mountain-roads.bin',0),
             road_segments(folder/'mountain-streets.bin',16)]
    tiles = (y//256)*128 + x//256
    order = np.argsort(tiles, kind='stable')
    ends = np.cumsum(np.bincount(tiles, minlength=10752))
    start = 0
    for tile, end in enumerate(ends):
        if start == end:
            continue
        at = order[start:end]
        start = end
        local = np.stack((x[at]%256,y[at]%256),axis=1)
        tree = shapely.STRtree(shapely.points(ground(local)))
        for index, segments in roads:
            batch = segments[index[tile]:index[tile+1]]
            if not len(batch):
                continue
            lines = ground(batch[:,:4].reshape(-1,2,2)/64.0)
            _, hits = tree.query(shapely.linestrings(lines), predicate='dwithin',
                                 distance=batch[:,4]/20.0)
            if len(hits):
                raise ValueError(f"Road core conflict in section {tile}")
    print("No sampled conflicts with road cores, mapped water, existing roofs or the original city.")


if __name__ == '__main__':
    import argparse
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('directory', type=Path)
    audit(parser.parse_args().directory)
