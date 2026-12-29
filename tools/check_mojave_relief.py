"""Compare the decoded regional elevation and grade to interior TRH1 sites."""
import argparse
from pathlib import Path
import re

import numpy as np
from scipy.ndimage import map_coordinates

import pack_mojave_relief as mjr


def references(folder):
    """Independent 32 m square means and grades 96 m apart, entirely inside a TRH1 tile."""
    land, height = folder / "i15-land.bin", folder / "i15-height.bin"
    mjr.checked(land, 19198144, "55423c63a2a5460b969c1a73b426a80feed603bcebf47778253532d4c7cfd227")
    mjr.checked(height, 35942464, "f9920c639946470033f7c6a5779e54856a5fb73ca16fbe290268f3b0277cf3f7")
    table = np.memmap(land, mode="r", offset=64, dtype="<u2", shape=(480, 576))
    y, x = np.nonzero(table)
    records = np.memmap(height, offset=64, dtype="u1", mode="r", shape=(7020, 5120))
    v, u = np.indices((12, 12))*4+8
    for start in range(0, len(x), 96):
        t = slice(start, start+96)
        tile = records[table[y[t], x[t]]-1]
        anchors = tile[:, :1024].view("<u2").reshape(-1, 16, 32).astype("i4")
        z = np.repeat(np.repeat(anchors, 4, 1), 2, 2)+tile[:, 1024:].view("i1").reshape(-1, 64, 64)

        def mean(i, j):
            return sum(z[:, v+j+r, u+i+c] for r in range(4) for c in range(4))/64.

        east = 380928+x[t, None, None]*512+8*u+16
        north = 3763200+y[t, None, None]*512+8*v+16
        yield (east, north, mean(0, 0), (mean(6, 0)-mean(-6, 0))/96,
               (mean(0, 6)-mean(0, -6))/96)


def shadow_probes(folder, fine):
    """Check three daytime sight lines against the separate USGS terrain."""
    table = np.memmap(folder / "i15-land.bin", mode="r", offset=64, dtype="<u2", shape=(480, 576))
    records = np.memmap(folder / "i15-height.bin", mode="r", offset=64, dtype="u1", shape=(7020, 5120))

    def ground(east, north):
        x, y = (east-380928)/8-.5, (north-3763200)/8-.5
        i, j = np.floor(x).astype(int), np.floor(y).astype(int)

        def at(x, y):
            keys = table[y//64, x//64]
            if not keys.all():
                raise ValueError("sight line outside the drive survey")
            tiles = records[keys-1]
            offsets = np.arange(len(x))
            anchors = tiles[:, :1024].copy().view("<u2")[offsets, (y%64//4)*32+x%64//2]
            delta = tiles[offsets, 1024+(y%64)*64+x%64].view("i1")
            return (anchors.astype("i4")+delta)/4

        a, b = x-i, y-j
        return ((1-a)*at(i, j)+a*at(i+1, j))*(1-b)+((1-a)*at(i, j+1)+a*at(i+1, j+1))*b

    # Site centre, local east/north/up solar vector in millionths at
    # 2026-12-28 16 UTC, expected obstruction in metres (MJR1, TRH1).
    for e, n, de, dn, up, expected, check in [
        (461075, 3790725, 775142, -604962, 182145, 29.35, 31.52),
        (631475, 3924375, 770290, -608734, 189993, 27.64, 29.48),
        (605875, 3917975, 771035, -608558, 187516, 24.72, 28.59),
    ]:
        def gap(step):
            t = np.arange(0, 401, step)/max(abs(de), abs(dn))
            x, y = e+t*de, n+t*dn
            z = ground(x, y) if step == 8 else fine((x-320000)/50-.5, (4032000-y)/50-.5)
            return (z-z[0]-up*t).max()
        a, b = gap(50), gap(8)
        if abs(a-expected) > .02 or abs(b-check) > .02:
            raise ValueError(f"review the sight line from {e} E, {n} N")
        print(f"{e} E {n} N, ridge above ray {a:.2f} m (regional) and {b:.2f} m (drive)")


def coverage(ids, delta, sources):
    """Check route registration, optional source support and sparse seams."""
    x, y = mjr.corridor()
    active = ids[y, x] > 0
    indices = np.full(ids.shape, -1, "i4")
    indices[y, x] = np.arange(len(x))
    p = mjr.knots()

    def blocks(distances):
        e, n = [np.interp(distances, p[:, 0], coord) for coord in p[:, 1:].T]
        return indices[((4032000-n)//1600).astype(int), ((e-320000)//1600).astype(int)]

    route = blocks(np.append(np.arange(0, p[-1, 0], 5), p[-1, 0]))
    html = (mjr.TOOLS.parent / "web/mojave/atlas.html").read_text()
    stops = blocks([int(s) for s in re.findall(r'<option value="(\d+)">', html)])
    if (active.sum() != len(delta) or len(stops) != 18 or (route < 0).any() or
            (stops < 0).any() or not active[stops].all()):
        raise ValueError("review the corridor and regional stops")
    print(f"Stored {active.sum()}/{len(x)} blocks, covering {active[route].sum()}/{len(route)} "
          f"route samples and {len(stops)} stops")
    if sources:
        finite = np.isfinite(mjr.surface(mjr.sheets(sources), x, y))
        complete = finite.all(axis=(1, 2))
        empty = ~finite.any(axis=(1, 2))
        if not complete[route].all() or np.any(empty & active):
            raise ValueError("check missing GLO-30 support")
        print(f"GLO-30 covers all route sites. {empty.sum()} empty and "
              f"{(~complete & ~empty).sum()} partial blocks off the route")

    # Compare neighbouring residuals, including entries lacking a tile.
    q = np.zeros((len(delta)+1, 32, 32), "i2")
    q[1:] = delta
    for name, grid, field in (("east", ids, q), ("south", ids.T, q.transpose(0, 2, 1))):
        left, right = grid[:, :-1], grid[:, 1:]
        jump = abs(field[:, :, -1][left]-field[:, :, 0][right])
        outside = jump[(left == 0) != (right == 0)].max()
        edge = np.percentile(jump[(left != 0) | (right != 0)], 95)
        inside = np.percentile(abs(np.diff(field[1:], axis=2)), 95)
        print(f"{name}: residual p95 within/across blocks {inside}/{edge} m, "
              f"maximum into an absent block {outside} m")
        if outside > 3 or edge > inside+1:
            raise ValueError("review seams")


def audit(older, detail, drive, sources=None):
    z = mjr.coarse(older)
    payload = detail.read_bytes()
    mjr.verify(payload)
    ids = np.frombuffer(payload, "<u2", 48000, 64).reshape(200, 240)
    delta = np.frombuffer(payload, "i1", offset=mjr.BASE).reshape(-1, 32, 32)
    coverage(ids, delta, sources)
    raw = np.memmap(older, mode="r", offset=64, dtype="u1", shape=(25, 30, 64, 64, 24))
    cover = raw[..., 2].transpose(0, 2, 1, 3).copy().reshape(1600, 1920) & 15
    conflicts = np.zeros_like(cover)
    count = np.zeros(4)
    sums = np.zeros((4, 4))

    def height(i, j):
        return map_coordinates(z, [j, i], order=1, output="f8")

    def fine(i, j):
        # Read the signed metre at each 50 m tap, including neighbours
        # across sparse block boundaries. Derive the 200 m centres anew.
        def at(x, y):
            index = ids[y//32, x//32].astype(int)
            extra = np.where(index, delta[index-1, y % 32, x % 32], 0)
            return height((x+.5)/4-.5, (y+.5)/4-.5)+extra
        u, v = np.floor(i).astype(int), np.floor(j).astype(int)
        a, b = i-u, j-v
        return ((1-a)*at(u, v)+a*at(u+1, v))*(1-b)+((1-a)*at(u, v+1)+a*at(u+1, v+1))*b

    for east, north, h, e, n in references(drive):
        x, y = (east-320000)/200-.5, (4032000-north)/200-.5
        u, v = (east-320000)/50-.5, (4032000-north)/50-.5
        old_e = (height(x+1, y)-height(x-1, y))/400
        old_n = (height(x, y-1)-height(x, y+1))/400
        new_e = (fine(u+1, v)-fine(u-1, v))/100
        new_n = (fine(u, v-1)-fine(u, v+1))/100
        errors = [np.abs(height(x, y)-h), np.abs(fine(u, v)-h),
                  np.hypot(e-old_e, n-old_n), np.hypot(e-new_e, n-new_n)]
        # Each reference is a disjoint 32 m mean. A single return,
        # bridge or localized height outlier cannot flag a whole site.
        i = (east-320000)//200
        j = (4032000-north)//200
        failed = (errors[1] > 25.00001) & (ids[j//8, i//8] > 0)
        np.add.at(conflicts, (j[failed], i[failed]), 1)
        for k, selected in enumerate([np.ones_like(h, bool), np.hypot(e, n) > .15,
                                      np.hypot(east-456287, north-3796833) <= 12000,
                                      np.hypot(east-609743, north-3918392) <= 12000]):
            count[k] += selected.sum()
            sums[k] += [error[selected].sum() for error in errors]
    # Urban, ice and water already exclude near-field shadows.
    blocked = np.flatnonzero((conflicts >= 4) & ~np.isin(cover, [4, 6, 7]))
    source = (mjr.TOOLS.parent / "src/mojaverelief.blood").read_text()
    table = source.split("const MJR_DISPUTED:", 1)[1].split("=[", 1)[1].split("]", 1)[0]
    if not len(blocked) or blocked.tolist() != [int(v) for v in table.split(",")]:
        raise ValueError(f"review repeated surface disagreement in cells {blocked.tolist()}")
    print(f"{len(blocked)} dry cells with four or more height differences over 25 m")
    shadow_probes(drive, fine)
    if count[0] != 1010880 or np.any(count == 0):
        raise ValueError("recheck reference sample locations")
    for name, size, values in zip(("All", "Grade > 15%", "Cajon", "Halloran"), count, sums):
        h0, h1, s0, s1 = values/size
        print(f"{name}: {int(size)} sites, height MAE {h0:.3f} -> {h1:.3f} m, "
              f"mean grade-vector error {s0:.4f} -> {s1:.4f}")
        if h1 >= .65*h0 or s1 >= .65*s0:
            raise ValueError("insufficient relief improvement")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    for arg in ("mojave", "relief", "drive"):
        parser.add_argument(arg, type=Path)
    parser.add_argument("--sources", metavar="GLO30_DIRECTORY", type=Path)
    opts = parser.parse_args()
    audit(opts.mojave, opts.relief, opts.drive, opts.sources)
