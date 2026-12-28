"""Tiny synthetic pack test or bounded comparison of two external VFO1 files."""
import argparse
import io
from pathlib import Path
import struct
from types import SimpleNamespace

from check_outer_pack import trailer
import outer_decks as decks
import outer_pack as pack
from valley_roads import crc32c


def require(ok, message):
    if not ok:
        raise ValueError(message)


def header(f):
    f.seek(0)
    h = struct.unpack("<24I", f.read(96))
    require(h[0] == int.from_bytes(b"VFO1","little") and h[7] == f.seek(0,2), "bad VFO1 size")
    off = 96
    for i in range(7):
        require(h[9+i] == off, "non-contiguous table")
        off += h[16+i]
    require(off + h[23] == h[7] and h[19] % 16 == 0, "bad trailer location")
    f.seek(96)
    chunks = iter(lambda: f.read(65536), b"")
    require(crc32c(b for chunk in chunks for b in chunk) == h[8], "payload CRC32C")
    return h


def compare(old, new):
    a,b = header(old),header(new)
    require(a[23] == 0 and b[23] <= 1048576, "expected baseline then deck pack")
    require(a[:7] == b[:7] and a[9:23] == b[9:23], "table layout drift")
    new.seek(a[7])
    groups = trailer(new.read(b[23]))
    changed = 0
    for i in range(7):
        old.seek(a[9+i])
        new.seek(b[9+i])
        for pos in range(0,a[16+i],65536):
            size = min(65536,a[16+i]-pos)
            x,y = old.read(size),new.read(size)
            if i != 3:
                require(x == y, "non-point table drift")
                continue
            for j in range(0,size,16):
                require(x[j:j+14] == y[j:j+14], "position, time or lane drift")
                code, = struct.unpack_from("<H", y, j+14)
                prior, = struct.unpack_from("<H", x, j+14)
                require(prior == code & 3 and code//4 < groups, "invalid point flags")
                require(code < 4 or not code & 1, "clip on held chord")
                changed += int(code >= 4)
    require(changed, "no references to bridge geometry")
    print("Verified points with clip IDs", changed, "groups", groups, "tail bytes", b[23])
    print("Header", b)


def synthetic():
    # A finite bridge crosses a lower route well outside the inner city.
    def row(w, z, start, end):
        tags = {"highway":"primary"}
        if z:
            tags.update(bridge="yes", layer=str(z))
        return w,5,tags,[[2*w,64*(6000+start[0]),64*start[1]],
                         [2*w+1,64*(6000+end[0]),64*end[1]]]
    top = row(1,2,(-30,0),(30,0))
    low = row(2,1,(0,-18),(0,18))
    side = row(3,0,(-20,1),(20,1))
    beyond = row(4,0,(32,-5),(32,5))
    same = row(5,2,(1,-5),(1,5))
    touch = row(6,0,(1,0),(1,5))
    shallow = row(7,0,(-20,-1),(20,1))
    joined = row(8,0,(0,-5),(0,5))
    joined[3].append(top[3][-1])
    bins = decks.index([top], lambda tags,rank:(120,"tagged lanes"))
    hits = decks.find(bins,[low,top,side,beyond,same,touch,shallow,joined])
    require(set(hits) == {2}, "incorrect topology")
    table = decks.Groups(hits)
    pts = [tuple(p[1:]) for p in low[3]]
    leg = SimpleNamespace(way=2, entry=4, d=1, speed=140, end="", offsets=(-18,18),
                          road=SimpleNamespace(rank=5,tags=low[2]),path=lambda:iter(pts))
    require(table.flags(3,2,*pts,1.8) == 3, "owner guard")
    require(table.flags(0,2,*[p[1:] for p in side[3]],1.8) == 0, "parallel return")
    clip = decks.group(hits,2,*pts,1.8)
    require(decks.exposure(clip,6000,0) == 0 and decks.exposure(clip,6000,3) == 256,
            "shadow or body clip")
    require(0 < decks.exposure(clip,6000,2) < 256 and decks.exposure(clip,6040,0)==256,
            "fringe or end cap")

    def trial(groups):
        profiles = SimpleNamespace(blocks=bytes(pack.ROW.size),
                                   select=lambda *args:(1.,0,2,0,""))
        store = pack.Store(profiles,groups)
        data = pack.linework([leg],SimpleNamespace(edges={}),{},groups)
        store.add([leg],False,data)
        return io.BytesIO(store.bytes())
    compare(trial(None),trial(table))
    data = table.payload()
    for bad in (data[:-1],data[:12],data[:-4]+bytes(4)):
        try:
            trailer(bad)
        except ValueError:
            continue
        raise AssertionError("accepted malformed trailer")


if __name__ == "__main__":
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument("packs", nargs="*", type=Path)
    args = cli.parse_args()
    if not args.packs:
        synthetic()
    elif len(args.packs) == 2:
        with args.packs[0].open("rb") as old, args.packs[1].open("rb") as new:
            compare(old,new)
    else:
        cli.error("pass either no files or the baseline and deck packs")
