"""County open drainage and staged detention floors for native WDR1 playback.

Every elevation is relative to a local surveyed floor. The approximation
is a visualization, not a flood forecast, depth product or road warning.
"""

import argparse
import csv
import heapq
import json
import sqlite3
import struct
from collections import Counter, defaultdict
from pathlib import Path

import google_crc32c
import numpy as np
import shapely as sh
from scipy import ndimage as nd

from ..premises.layers import (
    LEFT,
    NC,
    STAMP,
    TOP,
    Survey,
    cells,
    color,
    project,
    tile,
)
from ..south_district.grid import utm
from . import conveyance as flow
from . import flamingo, streamwindows
from . import wetlands as wet
from .discharge import Discharge
from .recorders import tipping
from .surfaces import INLAND, Cover

GRADES = {126: ("northbranch", 662175, 3995720), 71: ("lower", 660510, 3996324)}
REGION = INLAND
# Covered works are kept by network.py. Bridges and covered transitions
# are explicit cuts in the open parts. Exclude proposed or unknown works.
HIDDEN = {19, 20, 21, 22, 23, 24, 26, 27, 28, 29, 43}
OPEN = {1, 2, 3, 4, 5, 6, 7, 8}
DT = np.dtype(
    [
        ("key", "<u4"),
        ("zone", "<u2"),
        ("threshold", "<u2"),
        ("mat", "u1"),
        ("alpha", "u1"),
        ("along", "<u2"),
    ]
)


def features(folder, kind):
    for path in sorted(folder.glob(kind + "-[0-9]*.json")):
        for row in json.loads(path.read_bytes())["features"]:
            d = row["attributes"]
            if d["STATUS"] != "COM":
                continue
            g = row["geometry"]
            if "paths" in g:
                geom = sh.MultiLineString(g["paths"])
            else:
                geom = sh.Polygon()
                for r in g["rings"]:
                    if len(r) >= 4:
                        geom = geom.symmetric_difference(sh.Polygon(r).buffer(0))
            if geom.is_empty or not REGION.intersects(geom):
                continue
            yield d, geom


def stages(folder):
    """Use each timestamp once, retaining real gauge values, including negatives."""
    all_rows = defaultdict(dict)
    for name, seconds in [("hourly", 3600), ("current", 0), ("minute-4478", 60)]:
        with (folder / "observed" / (name + ".csv")).open(newline="") as f:
            for r in csv.DictReader(f):
                gauge = int(r["site"])
                all_rows[int(r["basin"]), gauge][int(r["time_ms_utc"]) // 1000] = (
                    round(float(r["feet"]) * 304.8),
                    seconds,
                )
    chosen = {}
    for (bid, site), rows in all_rows.items():
        # Never merge distinct instruments on either side of the same berm.
        # Tropicana 127 has separate north/south sectors without a verified divide.
        if bid == 127:
            continue
        assert bid not in chosen
        # Use an earlier reading only. A later low value must not affect
        # a previous storm. The other sites lack a common surveyed datum.
        baseline = rows[min(rows)][0] if bid != 126 else 0
        chosen[bid] = (site, baseline, [(t, *rows[t]) for t in sorted(rows)])
    return chosen


def connected(z, mask, seed=None):
    """Minimum stage required to reach each tap over a continuous path.

    Four neighbors prevent leakage over the corner of a retaining wall.
    The use of max(level, sill) also retains a depression behind a berm.
    """
    if z.shape != mask.shape or not mask.any():
        raise ValueError("missing floor")
    h, w = z.shape
    if seed is None:
        seed = np.unravel_index(np.argmin(np.where(mask, z, np.inf)), z.shape)
    y, x = seed
    if not mask[y, x]:
        raise ValueError("outlet outside floor")
    via = np.full(z.shape, np.inf)
    via[y, x] = float(z[y, x])
    todo = [(via[y, x], int(y), int(x))]
    while todo:
        spill, y, x = heapq.heappop(todo)
        for j, i in ((y - 1, x), (y + 1, x), (y, x - 1), (y, x + 1)):
            if 0 <= i < w and 0 <= j < h and mask[j, i] and via[j, i] == np.inf:
                via[j, i] = max(spill, float(z[j, i]))
                heapq.heappush(todo, (via[j, i], j, i))
    return via


def detailed(w, bid, g, e, n):
    tag, e0, n0 = GRADES[bid]
    h = np.load(w / (tag + "-ground.npy"), allow_pickle=False)
    yy, xx = np.indices(h.shape)
    sh.prepare(g)
    inside = sh.contains_xy(g, e0 + 1.2 * (xx + 0.5), n0 + 1.2 * (yy + 0.5))
    floor = connected(h, inside)
    # The lowest half percentile suppresses isolated returns in the outlet.
    # Stage datum is NOT a surveyed NAVD88 tie. Record this assumption.
    ref = np.percentile(h[inside], 0.5)
    y, x = np.floor((n - n0) / 1.2).astype(int), np.floor((e - e0) / 1.2).astype(int)
    take = (x >= 0) & (x < h.shape[1]) & (y >= 0) & (y < h.shape[0])
    j, i = y.clip(0, h.shape[0] - 1), x.clip(0, h.shape[1] - 1)
    edge = np.hypot(*np.gradient(h, 1.2))[j, i]
    delta = np.where(take, floor[j, i] - ref, np.inf)
    print(
        "survey",
        bid,
        round(float(ref), 2),
        "m",
        round(np.isfinite(delta).mean(), 3),
        flush=True,
    )
    return delta, edge


def broad(grid, g, x, y, alpha):
    # Regional ridge cells are a coarser source. Never extend this model to a street.
    z = (
        nd.map_coordinates(
            grid, [(y - TOP) / 2 + 1, (x - LEFT) / 4 + 1], order=1, output=np.float32
        )
        * 0.1
    )
    a, b = np.min(x), np.min(y)
    h = np.full((np.ptp(y) + 1, np.ptp(x) + 1), np.inf, "f")
    h[y - b, x - a] = z
    wet = np.isfinite(h)
    spill = connected(h, wet)
    return spill[y - b, x - a] - np.percentile(z, 1)


def screen(s, x, y):
    # Decline to paint through buildings or guard tiles.
    face = s.faces(x, y)
    return (
        (s.rise(x, y) == 0)
        & ~np.any((face > 0) & (face < 250), axis=1)
        & ~np.isin(s.kind(x, y), [2, 3])
    )


class Map:
    def __init__(self, root, w, cover=None, observed=None, usgs=None, relief=None):
        self.w = w
        self.relief = relief or w
        self.rivers = Discharge(usgs)
        self.survey = Survey(root)
        self.plate = np.memmap(
            root / "south.bin", mode="r", offset=32, dtype="<u4", shape=(1536, 3456)
        )
        self.grid = np.memmap(
            root / "ridge.bin", mode="r", dtype="<u4", shape=(10755, 8195)
        ).view("<u2")[:, ::2]
        self.zones = []
        self.cells = []
        self.records = []
        self.stage = stages(w)
        self.audit = []
        self.cover = Cover(cover) if cover else None
        self.gauges = tipping(observed) if observed else []
        self.network = w / "network.sqlite"
        self.routes = (
            flow.connection(self.network, self.grid) if self.network.exists() else {}
        )
        self.meta = []
        self.journal = []

    def zone(self, g, oid, kind, cap, d=None):
        e, n = g.centroid.coords[0]
        site, base, data = (
            self.stage.get(oid, (0, 0, []))
            if kind > 0
            else self.rivers.section(oid, g, d["FACNAME"])
        )
        val = len(self.zones)
        self.zones.append(
            (
                round(e),
                round(n),
                len(self.records),
                len(data),
                site,
                base,
                cap,
                kind,
                oid,
            )
        )
        self.meta.append(flow.pack(self.gauges, self.routes, d, e, n, oid, kind))
        self.records.extend(data)
        return val

    def add(self, x, y, i, depth, mat, cov, along=0):
        x, y, d, m, a = np.broadcast_arrays(x, y, depth, mat, cov)
        keep = (
            (x >= LEFT)
            & (x < LEFT + 32768)
            & (y >= TOP)
            & (y < TOP + 21504)
            & (a > 0)
            & np.isfinite(d)
            & (d < 65000)
        )
        if not keep.any():
            return 0
        chain = np.broadcast_to(along, x.shape)[keep]
        x, y = x[keep], y[keep]
        p = np.empty(len(x), dtype=DT)
        p["key"] = tile(x, y) * 65536 + (y % 256) * 256 + x % 256
        p["zone"] = i
        p["threshold"] = np.rint(d[keep]).clip(10, 64000)
        p["mat"] = m[keep]
        p["alpha"] = a[keep].clip(1, 255)
        p["along"] = np.rint(chain * 4).clip(0, 65535)
        self.cells.append(p)
        return len(p)

    def basins(self, quick):
        for d, g in features(self.w, "Basins"):
            oid = int(d["OBJECTID"])
            if d["FACTYPE"] not in (34, 35) or (quick and oid not in GRADES):
                continue
            geo = project(g)
            if geo.area < 12 or geo.area > 420000:
                continue
            x, y, a = cells(geo)
            e, n = utm(x, y)
            good = screen(self.survey, x, y) & (a >= 2)
            blocked = (
                self.cover.protected(g, e, n) if self.cover else np.zeros(len(x), bool)
            )
            good &= ~blocked
            if len(x) < 6 or not good.any():
                continue
            # Never replace an arbitrary permanent pond, road or park by dirt.
            # The verified wedge at 126 was encoded in MWLW as standing water.
            style = np.zeros(len(x), dtype=int) + 2
            if oid in GRADES:
                delta, slope = detailed(self.relief, oid, g, e, n)
                if oid == 126:
                    rgb = color(self.plate[y, x + 99] & 0xFFFFFF).astype(int)
                    formerly = (
                        (rgb[:, 0] < 38)
                        & (rgb[:, 1] - rgb[:, 0] > 18)
                        & (rgb[:, 2] - rgb[:, 0] > 13)
                    )
                    style[formerly] = np.where(slope[formerly] > 0.22, 5, 4)
                    # Former permanent water belongs to this surveyed
                    # dry floor. Keep protection for the adjacent rail line.
                    good |= (
                        formerly
                        & screen(self.survey, x, y)
                        & (~self.cover.protected(g, e, n, True) if self.cover else True)
                    )
                    delta = np.where(formerly & ~np.isfinite(delta), 9, delta)
                cap = 5608 if oid == 126 else 5000
            else:
                if np.sum(good) < 80:
                    continue
                delta = broad(self.grid, geo, x, y, a)
                # Only signal surface wetting below relatively low banks on
                # the 10 m survey. A flat or badly clipped floor cannot resolve
                # a shoreline. Keep raw data for later higher-resolution review.
                valid = good & np.isfinite(delta)
                if valid.sum() < 40:
                    continue
                if np.percentile(delta[valid], 70) < 0.55:
                    # A nearly level floor can collect a thin sheet, but
                    # cannot support arbitrary detail from a coarse model.
                    delta = np.where(valid, delta + 0.075, np.inf)
                cap = 400 if d["FACTYPE"] == 35 else 2400
            zone = self.zone(g, oid, 2 if oid in GRADES else 1, cap)
            num = self.add(x, y, zone, delta * 1000, style, np.where(good, 60 * a, 0))
            self.audit.append(
                (oid, d["FACNAME"], self.zones[zone][4], num, int((style >= 4).sum()))
            )

    def reaches(self):
        # County inventory includes open works and covered conduits. Only
        # classified open portions get cells. The graph retains the rest.
        with sqlite3.connect("file:" + str(self.network) + "?mode=ro", uri=True) as c:
            accepted = dict(
                c.execute(
                    "select object_id,visibility from facilities where layer='Channels'"
                )
            )
        cuts = []
        items = []
        for d, line in features(self.w, "Channels"):
            t, oid = d["FACTYPE"], int(d["OBJECTID"])
            w = float(d["W_FT"] or 0) * 0.3048
            if t in HIDDEN:
                cuts.append(line.buffer(min(16, max(3, w / 2))))
            elif accepted.get(oid) == "open" and t in OPEN and 0.6 < w < 600:
                items.append((d, line, w))
        # Only the documented exposed beds change. Covered paths remain
        # in the network. Their surfaces and crossing decks stay dry.
        items, flamingo_beds = flamingo.register(self.w, accepted, items)
        tree = sh.STRtree(cuts)
        for d, multi, width in items:
            oid = int(d["OBJECTID"])
            patch = flamingo_beds.get(oid)
            manual = d.get("portal", False)
            for line in sh.get_parts(multi):
                if not line.length:
                    continue
                if oid in self.routes:
                    start = self.routes[oid][0]
                    if np.linalg.norm(
                        np.subtract(line.coords[0], start)
                    ) > np.linalg.norm(np.subtract(line.coords[-1], start)):
                        line = sh.reverse(line)
                side = 0 if manual else flow.banks(d)
                nominal = flow.depth(d)
                cap = nominal or 900
                reach = width / 2
                # The surveyed wall is an upper bound on the visible
                # section. Preserve a downstream portal clearance.
                if patch is not None:
                    g = patch.shape
                else:
                    g = sh.intersection(
                        line.buffer(min(64, reach), cap_style="flat"), INLAND
                    )
                    for j in tree.query(g, predicate="intersects"):
                        g = sh.difference(g, cuts[j])
                if g.is_empty or g.area < 4:
                    continue
                pg = project(g)
                if pg.area > 250000:
                    continue
                x, y, a = (
                    cells(pg) if patch is None else patch.receivers(pg, self.cover)
                )
                if not len(x):
                    continue
                e, n = utm(x, y)
                good = screen(self.survey, x, y) & (a >= 1)
                before = int(good.sum())
                if self.cover is not None:
                    # The exposed portion of the inlet and channel has an
                    # independent survey. Road and roof masks remain binding.
                    good &= ~self.cover.protected(g, e, n, True)
                taps = sh.points(e, n)
                if patch is None:
                    along = sh.line_locate_point(line, taps)
                    cross = sh.distance(taps, line)
                else:
                    along, cross, reach = patch.profile(taps)
                ratio = np.clip(cross / np.maximum(0.3, reach), 0, 1)
                material = 6 if d["FACTYPE"] == 3 or manual else 3
                # Sloping banks confine the initial runoff to the centre.
                # At the Cambridge flare the radius changes along the axis.
                foot = np.maximum(0.16 * reach, reach - side * 0.001 * cap)
                bank = cap * np.clip(
                    (cross - foot) / np.maximum(0.25, reach - foot), 0, 1
                )
                bed = 10 + ratio**2 * (32 if material == 6 else 115)
                floor = bed + bank
                if material != 6 and not side:
                    floor = 12 + cap * ratio**2
                i = self.zone(line, oid, 0, cap, d)
                num = self.add(
                    x,
                    y,
                    i,
                    floor,
                    9 if d.get("cambridge") else material,
                    np.where(good, a * (52 if material == 6 else 42), 0),
                    along,
                )
                if not num:
                    self.zones.pop()
                    self.meta.pop()
                info = flow.DATA.unpack(
                    flow.pack(
                        self.gauges, self.routes, d, *line.centroid.coords[0], oid, 0
                    )
                )
                self.journal.append((oid, d["FACNAME"], num, before, len(x), *info))
                if oid in (1357, 1365, 1383):
                    print("LINQ", oid, before, num, info, flush=True)

    def reservoir(self, path):
        # The lake extent comes from shoreline, island, pier and
        # over-water building masks. No relation to transient city runoff.
        spans = np.loadtxt(path, delimiter="\t", dtype=int, ndmin=2)
        if len(spans) != 1425 or (spans[:, 2] - spans[:, 1]).sum() != 125719:
            raise ValueError("lake edition")
        x = np.concatenate([np.arange(a, b) for y, a, b in spans])
        y = np.repeat(spans[:, 0], spans[:, 2] - spans[:, 1])
        e, n = utm(x, y)
        i = self.zone(sh.Point(e.mean(), n.mean()), 109629546, 3, 0)
        self.add(x, y, i, 10, 7, 182)

    def write(self, file):
        z, n = len(self.zones), len(self.records)
        if not z or z > 4096:
            raise ValueError(z)
        data = np.concatenate(self.cells)
        _, idx = np.unique(data["key"][::-1], return_index=True)
        src = data[::-1][idx]
        # A higher-priority floor can completely hide a short run.
        # Do not count its zone, route or old observations once it has
        # no visible samples. Renumber all retained references together.
        use, remap = np.unique(src["zone"], return_inverse=True)
        if len(use) < z:
            src["zone"] = remap
            old_zones, old_records = self.zones, self.records
            self.zones, self.records = [], []
            self.meta = [self.meta[i] for i in use]
            for i in use:
                e, north, at, size, *params = old_zones[i]
                self.zones.append((e, north, len(self.records), size, *params))
                self.records.extend(old_records[at : at + size])
            z, n = len(self.zones), len(self.records)
        counts = np.bincount(src["key"] >> 16, minlength=NC)
        assert len(counts) == NC
        start = 64 + 4 * (NC + 1)
        rec = start + 32 * z
        points = rec + 8 * n
        extra = points + 8 * len(src)
        chain = extra + 48 * z
        tips = chain + 2 * len(src)
        buf = bytearray(
            struct.pack(
                "<4s15I",
                b"WDR1",
                STAMP,
                NC,
                z,
                n,
                len(src),
                start,
                rec,
                points,
                8,
                32,
                8,
                extra,
                chain,
                tips,
                len(self.gauges),
            )
        )
        buf += np.r_[0, counts.cumsum()].astype("<u4").tobytes()
        for row in self.zones:
            buf += struct.pack("<IIIIihHII", *row)
        for t, m, k in self.records:
            # An open reach holds discharge (L/s), never feet above a
            # gauge datum. Other zones store signed stage and duration.
            if k is None:
                buf += struct.pack("<II", t, m)
            else:
                buf += struct.pack("<IhH", t, min(32767, max(-32768, m)), k)
        assert len(buf) == points
        result = np.empty(
            len(src),
            dtype=[
                ("xy", "<u2"),
                ("zone", "<u2"),
                ("threshold", "<u2"),
                ("mat", "u1"),
                ("alpha", "u1"),
            ],
        )
        result["xy"] = src["key"] & 65535
        for name in result.dtype.names[1:]:
            result[name] = src[name]
        buf += result.tobytes()
        assert len(buf) == extra and len(self.meta) == z
        buf += b"".join(self.meta)
        assert len(buf) == chain
        buf += src["along"].astype("<u2").tobytes()
        assert len(buf) == tips
        buf += flow.recording(self.gauges)
        buf += struct.pack("<I", google_crc32c.value(bytes(buf)))
        tmp = file.with_suffix(".pending")
        tmp.write_bytes(buf)
        tmp.replace(file)
        print(
            "zones",
            Counter(r[7] for r in self.zones),
            "stage",
            n,
            "taps",
            len(result),
            "bytes",
            len(buf),
            flush=True,
        )


def run(
    source,
    folder,
    output,
    audit,
    quick=False,
    cover=None,
    observed=None,
    lake=None,
    usgs=None,
    relief=None,
    wetlands=None,
    stream_windows=None,
    published_through=None,
):
    if (stream_windows is None) != (published_through is None) or (
        stream_windows is not None and (usgs is None or quick)
    ):
        raise ValueError("stream windows require a dated, full USGS build")
    scene = Map(source, folder, cover, observed, usgs, relief)
    if stream_windows is not None:
        streamwindows.attach(
            scene.rivers,
            usgs,
            stream_windows,
            as_of_ms=streamwindows.stamp(published_through),
        )
    if not quick:
        scene.reaches()
    scene.basins(quick)
    if lake:
        scene.reservoir(lake)
    if wetlands is not None and not quick:
        print("Wetlands taps", wet.add(scene, wetlands, screen), flush=True)
    scene.write(output)
    with audit.with_name("reaches.csv").open("w") as f:
        w = csv.writer(f)
        w.writerow(
            [
                "oid",
                "name",
                "taps",
                "open",
                "all",
                "width_mm",
                "slope_ppm",
                "area_ha",
                "roughness",
                "side",
                "flags",
                "lag",
                "gauge",
                "distance",
                "feed_dist_index",
                "distance2",
                "east",
                "north",
                "path",
                "covered",
                "upstream",
            ]
        )
        w.writerows(scene.journal)
    with audit.open("w") as f:
        w = csv.writer(f)
        w.writerow(["id", "name", "site", "taps", "dry_fix"])
        w.writerows(scene.audit)


if __name__ == "__main__":
    p = argparse.ArgumentParser(description=__doc__)
    for k in ("source", "folder", "output", "audit"):
        p.add_argument(k, type=Path)
    p.add_argument("--quick", action="store_true")
    for arg in ("cover", "observed", "lake", "usgs", "relief", "wetlands"):
        p.add_argument("--" + arg, type=Path)
    p.add_argument("--stream-windows", type=Path)
    p.add_argument(
        "--published-through", help="USGS edition cutoff in ISO 8601 with offset"
    )
    a = p.parse_args()
    run(**vars(a))
