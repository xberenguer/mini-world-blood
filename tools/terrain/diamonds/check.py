"""Read-only comparison of the packed Blood tables with the original maps.

Run with the same arguments as ground.py, omitting --check. No build needed.
"""
from ground import (PALETTE, PITCHES, bits, field, north_check, receivers,
                    sites, source, taps, tile_max)
import argparse
from pathlib import Path
import re

import numpy as np


# Changed cells, opened cells, changed caster tiles, empty caster tiles.
COUNTS = {
    "Chaparral": (1703, 1657, 336, 328),
    "Eldorado": (1874, 1819, 367, 364),
    "Rhodes": (2618, 2348, 593, 593),
    "Arbor": (2096, 1968, 413, 401),
    "Boyd": (921, 550, 198, 198),
}

# Pitch cells, original blocked cells, remaining cells with at least one
# structure quarter, remaining structure quarters inside the pitch.
CONTACTS = {
    1087634372: (180, 180, 0, 0),
    1013396328: (993, 993, 3, 0),
    1180138304: (359, 358, 20, 52),
    134611542: (80, 80, 0, 0),
    134611563: (83, 83, 5, 9),
    1173828000: (858, 858, 0, 0),
    133899838: (599, 599, 267, 926),
}


def array(text, name):
    match = re.search(r"const "+name+r":\[u(32|64);(\d+)\]=\[([^\]]+)\]", text)
    width, size, contents = match.groups()
    items = [int(s, 16) for s in contents.split(",")]
    assert len(items) == int(size) and max(items) < 1 << int(width)
    return np.array(items, dtype="<u"+str(int(width)//8))


def north(text, d, maps, ids, inks, restored, heights):
    before, after = north_check(d, maps)
    assert f"DIA_CHAPARRAL_STAMP:u64=0x{before:016x}" in text
    assert f"DIA_CHAPARRAL_REPLAY:u64=0x{after:016x}" in text
    assert (before, after) == (0x51f323d7bcdac579, 0xf41ccd625eadf4de)
    old = receivers(d["before"])
    plan = np.where(ids, array(text, "DIA_CHAPARRAL_FACES")[ids], old)
    assert np.array_equal(plan, receivers(d["after"]))
    assert np.array_equal(restored, bits(d["after"] > 0))
    assert np.count_nonzero(old) == 1311 and np.count_nonzero(plan) == 47
    assert np.count_nonzero((plan != 0) & (old == 0)) == 10
    # Verify the in-place compaction including rows where hidden roofs return.
    room = np.cumsum(np.count_nonzero(old, 1)-np.count_nonzero(plan, 1))
    assert room.min() == 3 and room[-1] == 1264
    assert inks[31, 17] == 0x201e2ca47658 and inks[13, 14] == 0x1c1b2a5b4b4a
    assert restored[21, 7] == 8 and plan[21, 7] == 0x05000000
    assert (heights[12, 4], heights[15, 23], heights[17, 2]) == (5, 3, 2)
    # Four receiver flags live next to, but independent of, each height.
    opened = d["open"].copy()
    for j, i in zip(*np.nonzero(ids)):
        bit = 1 << int(i%2+2*(j%2))
        if restored[j, i]:
            opened[j//2, i//2] &= 255 ^ bit
        else:
            opened[j//2, i//2] |= bit
    assert np.array_equal(opened, bits(restored == 0))


def check(text, ways, maps):
    for uid, d in sites(ways, maps):
        name, left, top, w, h, old = d["info"]
        prefix = "DIA_"+name.upper()
        ids = np.zeros((h, w), "u1")
        packed = np.zeros((h//2, w//2), "u1")
        # Sam Boyd stores only the opening. Include the untouched U in the comparison.
        cells = ids[8:56, 22:78] if name == "Boyd" else ids
        slab = packed[4:28, 11:39] if name == "Boyd" else packed
        cells[:] = array(text, prefix+"_CELLS").view("u1").reshape(cells.shape)
        inks = array(text, prefix+"_INK")[ids]
        halves = array(text, prefix+"_Z").view("u1")
        codes = np.column_stack((halves & 15, halves >> 4)).ravel()
        assert not codes[slab.size:].any()
        slab[:] = codes[:slab.size].reshape(slab.shape)
        heights = np.where(packed, packed.astype("i4")-1, d["heights"])
        assert np.array_equal(ids > 0, d["change"])
        assert np.array_equal(d["z0"], d["heights"])
        assert np.all(d["heights"][packed > 0] == old)
        assert np.array_equal(heights, d["z1"])
        y, x = np.ogrid[:2*h, :2*w]
        x, y = left+x*.5-.25, top+y*.5-.25
        if name == "Boyd":
            stand = field(ways[695591984][1], x, y)
            assert stand.sum() == 9305
            assert np.array_equal(heights == 19, tile_max(stand) > 0)
            assert np.count_nonzero(heights == 19) == 658
            assert np.count_nonzero(d["after"] == 19) == 9193
            assert np.all(d["before"][d["after"] == 19] == 19)
            assert np.count_nonzero((d["after"] == 2) & (d["before"] != 2)) == 31
            assert heights[19, 25] == 0 and heights[16, 35] == 19
            assert inks[38, 50] == 0x1ff71d and inks[21, 38] == 0x1feb04
        else:
            assert 19 not in heights
        assert np.array_equal(d["mask"] > 0, bits(d["before"] > 0) > 0)
        if name == "Chaparral":
            restored = np.where(ids, inks >> 48, d["mask"]).astype("u1")
            north(text, d, maps, ids, inks, restored, heights)
        else:
            a, b = {"Eldorado": (5167, 7727), "Rhodes": (6867, 11347),
                    "Arbor": (8159, 10860), "Boyd": (1364, 3422)}[name]
            slab = np.memmap(maps/"basin.bin", "u1", "r", offset=d["offset"]+3152, shape=16384)
            assert slab[a] == old and slab[b] == old
            assert np.all(d["words"][ids > 0] >> 20 == 3)
            assert set(inks[ids > 0] >> 20) == {1, 3}
            words = np.where(ids, inks, d["words"])
            restored = (words >> 20 == 3).astype("u1")
            assert np.array_equal(restored > 0, bits(d["after"] > 0) > 0)
            assert np.array_equal(words != d["words"], ids > 0)
        counts = (np.count_nonzero(ids), np.count_nonzero((ids > 0) & (restored == 0)),
                  np.count_nonzero(packed), np.count_nonzero(packed == 1))
        assert counts == COUNTS[name]
        for oid in PITCHES[uid]:
            q = field(ways[oid][1], x, y)
            casters = heights[tile_max(q) > 0]
            if oid == 1180138304:
                assert np.count_nonzero(casters) == 3 and np.count_nonzero(casters == 4) == 3
            else:
                assert not casters.any()
            if oid == 133899838:
                assert len(casters) == 169
            grade = bits(q) > 0
            assert (grade.sum(), (grade & (d["mask"] > 0)).sum(),
                    (grade & (restored > 0)).sum(), (q & (d["after"] > 0)).sum()) == CONTACTS[oid]
        # Asphalt samples are inside the displaced silhouette, outside play.
        if name not in ("Rhodes", "Boyd"):
            i, j = {"Chaparral": (14, 13), "Eldorado": (20, 10), "Arbor": (8, 7)}[name]
            assert taps(d["ink"] == list(PALETTE).index("road"))[j, i].all()
            assert ids[j, i] and not restored[j, i]
        print(name, "passed", *counts)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("pbf", type=Path)
    parser.add_argument("maps", type=Path)
    parser.add_argument("tables", type=Path)
    parser.add_argument("--cache", type=Path)
    args = parser.parse_args()
    if not __debug__:
        raise SystemExit("Checks require Python assertions")
    check(args.tables.read_text(), source(args.pbf, None, args.cache), args.maps)
