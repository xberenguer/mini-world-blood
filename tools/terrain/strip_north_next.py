"""Offline SRF1 supplement. Rebuild with python -m tools.terrain.strip_north_next.

Requires the previous reviewed packet, its inventory, the northern audit and
pinned local observations. No network reads, no deployment, no renderer edits.
"""
from __future__ import annotations

import argparse
from collections import Counter, defaultdict
import csv
import hashlib
import io
import json
import os
from pathlib import Path
import re
import struct

import numpy as np
from scipy import ndimage
import shapely as sh

from tools.terrain import east_naip as en, roof_tones as rt, strip_ground as sg
from tools.terrain import strip_roofs as sr, strip_roofs_recovery as rc


PINS = {
    "north-final.csv": "a9933293ceb8de1b14ea04c5313422b50485b040994e1bc4a62b659973579c64",
    "roof2/strip-roofs.csv": "a8c8a9a211244c5dc36426e2e6f327a88ca159be286e4593af02571ba24bc888",
    "bld.json": "a02c33b35a6adb7b0ac054bbf2856923f4a621b25d05c1f59e03a7969f55d135",
    "geo/xyz.npz": "0449b4d65620da87b6c7c0babdc4299a198a445067ef910161ee3289bbe059cb",
    "geo/ground.npy": "2ee5908a947a515d52a1e153b4bf299318c99b4a57a1f6512537dccb50cc5707",
    "north-lots.bin": "6b0301d29b30442d8977d8bd7bffbfffedf26ff88f061bde29bf21fd0fd87f15",
    "strip-roofs.bin": sr.RECOVERY_SHA256,
    "geo/north-paired.npy": "8ab70051c854385ac8b2e2df53df5702810115307f41860380158cad7cf6fe9b",
    "data/control/probe-frames.bin": "31b38705d7ff9a30fb79d3a71c4b2e710410621d18abf06e291e5d314073efab",
}
BASE = "base receiver"
OLD = "measured pigment"
STEP = sr.STEP


def checked(folder, name):
    path = folder / name
    with path.open("rb") as f:
        digest = hashlib.file_digest(f, "sha256").hexdigest()
    if path.is_symlink() or digest != PINS[name]:
        raise ValueError(f"Unmatched input {name}")
    return path


def inventory(folder, name):
    with checked(folder, name).open(newline="", encoding="utf-8") as f:
        items = list(csv.DictReader(f))
    out = {int(r["way"]): r for r in items}
    if len(out) != len(items):
        raise ValueError(f"Repeated way in {name}")
    return out


def read_sources(folder):
    """Read only two pinned Overture 2026-12-16.0 row groups, without fetching."""
    from tools.terrain import outer_source as o
    part = "00038"
    pins = o.regions()
    size = o.PARTS[part][1]
    header = o.block(folder, part, pins[part, "meta"])
    tail = o.block(folder, part, pins[part, "tail"])
    if tail != struct.pack("<I4s", len(header), b"PAR1"):
        raise ValueError("Overture metadata mismatch")
    meta = o.pq.read_metadata(o.pa.BufferReader(b"PAR1" + header + tail))
    scope = sr.FRAME.buffer(8)
    for group in (12, 13):
        spec = pins[part, str(group)]
        with o.Section(size, spec[0], o.block(folder, part, spec)) as reader:
            tab = o.pq.ParquetFile(reader, metadata=meta, pre_buffer=False)
            table = tab.read_row_group(group, columns=o.COLUMNS, use_threads=False)
        geo = sh.from_wkb(table["geometry"].to_numpy())
        geo = sh.transform(geo, lambda p: np.column_stack(sr.native(*p.T)))
        ids = np.flatnonzero(sh.is_valid(geo) & sh.intersects(geo, scope))
        subset = table.take(o.pa.array(ids))
        for i, sources, height, color in zip(ids, subset["sources"].to_pylist(),
                                             subset["height"].to_pylist(),
                                             subset["roof_color"].to_pylist()):
            root = next((s for s in sources if not s["property"]), None)
            if not root:
                continue
            height_src = next((s["dataset"] for s in sources
                               if s["property"] == "/properties/height"), "")
            yield (geo[i], root["dataset"], root["record_id"] or "",
                   height if height is not None else "", height_src, color or "",
                   f"{part}/{group}/{i}")


def alternative(folder, targets):
    """Report OSM lineage separately from independent Microsoft geometry."""
    data = list(read_sources(folder))
    tree = sh.STRtree([d[0] for d in data])
    result = {}
    for way, ring in targets.items():
        best = {}
        for i in tree.query(ring, predicate="intersects"):
            geom, dataset, record, h, hsrc, color, ref = data[i]
            common = ring.intersection(geom).area
            if common <= 0:
                continue
            iou = common / (ring.area + geom.area - common)
            group = "ms" if dataset == "Microsoft ML Buildings" else "ov"
            if iou <= best.get(group, (0,))[0]:
                continue
            best[group] = (iou, ref, dataset, bool(re.fullmatch(f"w{way}@[0-9]+", record)),
                           h, hsrc, color)
        info = {}
        for k, (iou, ref, dataset, same, h, hsrc, color) in best.items():
            info.update({k + "_iou": round(iou, 4), k + "_row": ref, k + "_origin": dataset,
                         k + "_same_way": int(same), k + "_h_m": h, k + "_h_origin": hsrc,
                         k + "_roof_tag": color})
        result[way] = info
    return result

def artwork():
    """Enclose the full grade-to-crown sweep of each current source drawing."""
    source = (sr.east_mask.ROOT / "src" / "striprisefields.blood").read_bytes()
    text = source.decode("utf-8")
    pattern = r"rise_draw\(mut p,Rise\{kind:\.(\w+),high:(\d+)([^}]*)\},\[(.*?)\]\)"
    fields = []
    for name, high, _, points in re.findall(pattern, text, re.S):
        coords = [int(s) for s in re.findall(r"-?\d+", points.replace("i32", ""))]
        g = sh.Polygon(np.array(coords).reshape(-1, 2)/10)
        if not g.is_valid:
            raise ValueError(f"Unrecognized drawing {name}")
        roof = sh.transform(g, lambda p: p - [0, int(high)/2])
        fields.append(sh.union_all([g, roof]).convex_hull.buffer(1.3))
    if not fields or len(fields) != text.count("rise_draw("):
        raise ValueError("Incomplete architectural protection")
    return sh.union_all(fields), len(fields), hashlib.sha256(source).hexdigest()


def reservation(b, record):
    """Same protected structures as the released survey, including cut rings."""
    if record["status"] != BASE:
        return "retain " + record["status"]
    if record["category"] != "building" or b is None:
        return "part or absent building"
    if record["source"] or record["verified_label"] or record["overlap_only"]:
        return "source or artwork overlap"
    if not b.ring.is_valid or record["valid"] != "1":
        return "invalid geometry"
    t = b.tags
    z, source = sr.rise(b)
    if (t["building"] in sr.EXCLUDE or t.get("building:part") or t.get("roof:colour")
            or t.get("roof:color") or t.get("parking") == "multi-storey"
            or t.get("tourism") in ("hotel", "resort") or t.get("layer", "0") != "0"
            or t.get("location") == "underground" or t.get("min_height") or t.get("highway")
            or sr.SPECIAL.search(t.get("name", "")) or z > 16):
        return "reserved use, height or tag"
    lifted = sh.transform(b.ring, lambda p: p - [0, z/2])
    if sr.SITES.intersects(b.ring) or sr.SITES.intersects(lifted):
        return "protected site"
    if "check low model" in record["gaps"]:
        return "unresolved taller structure"
    return ""


def receivers(scene, grid, inv, prior, art):
    """Permit an incomplete silhouette only where grade and roof both fit."""
    buildings, obstacles, owners, roads = scene
    lookup = {b.way: b for b in buildings}
    controls, samples, audit = sr.candidates(scene, grid)
    road_tree = sh.STRtree(roads[0])
    radius = np.asarray(roads[1])
    if set(prior) != set(audit):
        raise ValueError("Wrong control geometry")
    table, eligible = {}, {}
    for way, rec in inv.items():
        b = lookup.get(way)
        stop = reservation(b, rec)
        item = dict(reason=stop)
        table[way] = item
        if b is not None:
            item.update(area_m2=round(sh.transform(b.ring, sr.metric).area, 2),
                        club=int(rc.CLUB.covers(b.ring)))
        if stop:
            continue
        z, source = sr.rise(b)
        xy, n = sr.visible_centers(b, z, grid, obstacles, owners)
        if way in samples and not np.array_equal(samples[way], xy):
            raise ValueError("Changed center selection")
        if way in prior and rec["roof_status"] != "cut roof" and (int(prior[way]["clear"]) != len(xy)
                             or int(prior[way]["rise"]) != z):
            raise ValueError("Changed baseline survey")
        valid = (xy[:, 1] + z/2 <= sr.Y1)
        protected = np.zeros(len(xy), bool)
        for y in (xy[:, 1], xy[:, 1] + z/2):
            x = xy[:, 0]
            full = sh.box(x-.5, y-.5, x+.5, y+.5)
            protected |= sh.intersects(art, full)
            idx, hits = road_tree.query(full, predicate="dwithin", distance=radius.max())
            bad = sh.distance(full[idx], road_tree.geometries[hits]) <= radius[hits]
            valid[idx[bad]] = False
        item.update(projected=n, clear=len(xy), road_safe=int(valid.sum()),
                    rise=z, rise_source=source, art_hits=int((protected & valid).sum()))
        valid &= ~protected
        item["available"] = int(valid.sum())
        if not valid.any():
            item["reason"] = "no exclusive street-safe tap at both levels"
            continue
        if rec["roof_status"] in ("protected site", "reserved", "street or overlap"):
            raise ValueError("Unexpected protected receiver")
        eligible[way] = xy[valid]
    return controls, lookup, table, eligible

class Returns:
    """Local USGS NV_ClarkCo_2_B22 returns and the survey's ground datum."""
    def __init__(self, folder, rings):
        with np.load(checked(folder, "geo/xyz.npz"), allow_pickle=False) as src:
            xyz = src["a"]
        ground = np.load(checked(folder, "geo/ground.npy"), allow_pickle=False)
        if xyz.shape != (14534117, 4) or ground.shape != (223, 320):
            raise ValueError("USGS sample layout changed")
        use = np.zeros(130 * 70, bool)
        for ring in rings:
            use[self.buckets(ring)] = True
        subset, bucket = [], []
        for start in range(0, len(xyz), 300000):
            block = xyz[start:start+300000]
            x, y, z, c = block.T
            # Classes 1 and 2 only. Ground returns are part of the denominator.
            tags = ((x+54)/10).astype(int) + 130*((y+571)/10).astype(int)
            ok = ((c == 1) | (c == 2)) & use[tags]
            subset.append(block[ok, :3])
            bucket.append(tags[ok])
        del xyz, block
        pts, keys = np.concatenate(subset), np.concatenate(bucket)
        order = np.argsort(keys, kind="stable")
        self.points = pts[order]
        self.starts = np.searchsorted(keys[order], np.arange(len(use)+1))
        self.ground = ground

    @staticmethod
    def buckets(ring):
        x0, y0, x1, y1 = np.floor((np.array(ring.bounds)+[51,568,57,574])/10).astype(int)
        return (np.arange(max(y0, 0), min(70, y1+1))[:, None]*130
                + np.arange(max(x0, 0), min(130, x1+1))).ravel()

    def points_for(self, ring):
        keys = self.buckets(ring)
        pts = np.concatenate([self.points[self.starts[i]:self.starts[i+1]] for i in keys])
        a, b, c, d = ring.bounds
        x, y = pts[:, :2].T
        x, y, z = pts[(x >= a-2.1) & (x <= c+2.1) & (y >= b-2.1) & (y <= d+2.1)].T
        i = np.clip(((x+54)*2).astype(int), 0, 2553)
        j = np.clip(((y+571)*2).astype(int), 0, 1333)
        datum = ndimage.map_coordinates(self.ground, [j/6-.5, i/8-.5], order=1, mode="nearest")
        return sr.metric(np.column_stack((x, y)).astype(float)), z - datum


def pct(mask):
    return round(100 * float(np.mean(mask)), 1) if len(mask) else 0.


def rounded(value):
    return round(float(value), 2)


def sectors(xy, center):
    return (xy[:, 0] >= center[0]).astype(int) + 2*(xy[:, 1] >= center[1])


def structure(lidar, ring, grade=None):
    """Independent fit, never interpret the map's fallback rise as LiDAR."""
    from scipy.spatial import cKDTree
    xy, z = lidar.points_for(ring)
    g = sh.transform(ring, sr.metric)
    center = np.asarray(g.centroid.coords[0])
    inside = sh.contains_xy(g.buffer(-1.15), *xy.T)
    near = sh.contains_xy(g.buffer(4), *xy.T) & ~sh.intersects_xy(g.buffer(1.8), *xy.T)
    level = z[inside]
    h = level[level >= 2.3]
    stats = dict(returns=len(level), raised_n=len(h), raised_pct=pct(level >= 2.3),
                 outside_n=int(near.sum()))
    if len(h) == 0:
        return stats, None, None
    p10, q1, med, q3, p90 = np.percentile(h, [10, 25, 50, 75, 90])
    same = (z >= 2.3) & (np.abs(z-med) <= max(2.4, .22*med))
    lower = z < max(1.8, .55*med)
    sec = sectors(xy, center)
    supported = np.bincount(sec[inside & same], minlength=4) >= 3
    drop = np.bincount(sec[near & lower], minlength=4) >= 4
    stats.update(laser_p10=rounded(p10), laser_m=rounded(med), laser_p90=rounded(p90),
                 laser_iqr=rounded(q3-q1), aligned_pct=pct(same[inside]),
                 lower_pct=pct(lower[near]), raised_quads=int(supported.sum()),
                 drop_quads=int(drop.sum()))
    tree = cKDTree(xy)
    high = cKDTree(xy[same])

    def mask(points):
        n = tree.query_ball_point(points, 1.55, return_length=True)
        m = high.query_ball_point(points, 1.55, return_length=True)
        return (m >= 3) & (10*m >= 7*n)

    fit = None
    if grade is not None and len(grade):
        planes = fit_planes(xy, z, grade)
        kept = np.flatnonzero(np.isfinite(planes[:, 0]))
        stats.update(plane_taps=len(kept))
        if len(kept):
            local = planes[kept]
            stats.update(plane_min_n=int(local[:, 4].min()), plane_max_rms=rounded(local[:, 3].max()),
                         plane_lo_m=rounded(local[:, 2].min()), plane_hi_m=rounded(local[:, 2].max()))
            fit = (kept, local, plane_mask(xy, z, grade[kept], local))
    return stats, mask, fit

def fit_planes(xy, z, centers):
    """Fit low local roof planes from raw returns, independent of all imagery."""
    from scipy.spatial import cKDTree
    groups = cKDTree(xy).query_ball_point(centers, 2.6)
    result = np.full((len(centers), 6), np.nan)
    for j, group in enumerate(groups):
        values = z[group]
        if len(values) < 10 or np.count_nonzero(values >= 2.3) < 9:
            continue
        local = xy[group] - centers[j]
        a = np.column_stack([local, np.ones(len(group))])
        keep = np.abs(values-np.median(values[values >= 2.3])) <= 2.2
        for cutoff in (1., .55, .32):
            if keep.sum() < 8:
                break
            plane = np.linalg.lstsq(a[keep], values[keep], rcond=None)[0]
            keep = np.abs(a @ plane - values) <= cutoff
        if keep.sum() < 9 or keep.mean() < .78:
            continue
        plane = np.linalg.lstsq(a[keep], values[keep], rcond=None)[0]
        slope = np.linalg.norm(plane[:2])
        rms = np.sqrt(np.mean((a[keep] @ plane - values[keep])**2))
        spread = np.sqrt(np.linalg.eigvalsh(np.cov(local[keep].T)).min())
        sides = len(np.unique(sectors(local[keep], np.zeros(2))))
        if 2.6 <= plane[2] <= 26 and slope <= .75 and rms <= .18 and spread >= .55 and sides >= 3:
            result[j] = [*plane, rms, keep.sum(), keep.mean()]
    return result


def plane_mask(xy, z, centers, fits):
    """Carry only spatially observed parts of each fit, never extrapolate across a roof."""
    from scipy.spatial import cKDTree
    tree = cKDTree(centers)
    cloud = cKDTree(xy)

    def mask(points):
        dist, idx = tree.query(points)
        active = np.flatnonzero(dist <= 2.55)
        out = np.zeros(len(points), bool)
        if not len(active):
            return out
        hit = cloud.query_ball_point(points[active], 1.55)
        n = np.array([len(h) for h in hit])
        who = np.repeat(np.arange(len(active)), n)
        sample = np.concatenate(hit).astype(int)
        near = idx[active[who]]
        p = fits[near]
        pred = p[:, 2] + ((xy[sample]-centers[near])*p[:, :2]).sum(axis=1)
        agree = np.abs(z[sample]-pred) <= .45
        m = np.bincount(who[agree], minlength=len(active))
        out[active] = (m >= 3) & (m*10 >= 7*n)
        return out
    return mask

def laser_gate(s):
    if s.get("returns", 0) < 15 or s["raised_n"] < 12:
        return "insufficient interior LiDAR"
    if s["raised_pct"] < 70 or s["aligned_pct"] < 65:
        return "insufficient coherent height"
    if not 2.65 <= s["laser_m"] <= 27 or s["laser_p90"] > 31:
        return "height outside low-rise scope"
    if s["laser_iqr"] > max(2.6, .18*s["laser_m"]):
        return "mixed or stepped height"
    if s["raised_quads"] < 2 or s["drop_quads"] < 2 or s["lower_pct"] < 25:
        return "weak independent height edge"
    if s["laser_taps"] == 0:
        return "no tap on measured height"
    return ""


def examine_laser(folder, rings, table, eligible):
    lidar = Returns(folder, rings.values())
    taps, masks, fits = {}, {}, {}
    for way, ring in rings.items():
        item = table[way]
        xy = eligible.get(way)
        grade = sr.metric(xy + [0, item["rise"]/2]) if xy is not None else None
        stats, mask, fit = structure(lidar, ring, grade)
        item.update(stats)
        if xy is None:
            continue
        if fit is not None:
            fits[way] = fit
        inside = mask(grade) if mask else np.zeros(len(xy), bool)
        item.update(laser_taps=int(inside.sum()))
        item["laser_hold"] = laser_gate(item)
        if mask and len(xy):
            masks[way], taps[way] = mask, xy[inside]
    return taps, masks, fits


def windows(folder, controls, lookup, ways, auxiliary=(), partial=False):
    """Two disjoint fits. Never choose a registration from the target's colour."""
    if not len(ways):
        return
    ref = sh.transform(np.array([b.ring for b in controls]), sr.metric)
    bounds = sh.bounds(ref)
    ways = list(ways)
    rings = sh.transform(np.asarray([lookup[i].ring for i in ways]), sr.metric)
    obs = list(sr.WINDOWS.items())
    if auxiliary and not partial:
        obs.extend(sg.WINDOWS.items())
    for w, (key, pins) in enumerate(obs):
        if w == len(sr.WINDOWS):
            controls = auxiliary
            ref = sh.transform(np.array([b.ring for b in controls]), sr.metric)
            bounds = sh.bounds(ref)
        extra = w >= len(sr.WINDOWS)
        if extra and not en.contained(sh.bounds(rings), key).any():
            continue
        ids = np.flatnonzero(en.contained(bounds, key))
        outlines = rt.position(ref[ids], key, STEP)
        image = en.observation(folder, key, pins)
        offsets = rt.alignment(image, outlines, STEP)
        if offsets is None:
            raise ValueError(f"Window {w} registration failed")
        held_out = {controls[i].way: offset for i, offset in zip(ids, offsets)}
        clear = rt.unobstructed(image)
        local = rt.position(rings, key, STEP)
        allowed = en.contained(sh.bounds(rings), key) if extra else np.ones(len(ways), bool)
        for way, ring, use in zip(ways, local, allowed):
            # At most 8 px displacement and 2.5 m normal distance, rounded.
            # Crop only the observation window, never the target outline.
            x, y, a, b = ring.bounds
            fits = [(x+dx >= 11 and y+dy >= 11 and a+dx < key[3]-11 and b+dy < key[4]-11)
                    for dx, dy in offsets[:2]]
            if not use:
                continue
            if not all(fits):
                if not partial or min(a, b, key[3]-x, key[4]-y) < 27:
                    continue
            elif partial:
                continue
            if way in held_out:
                votes = [held_out[way]]
            else:
                votes = np.unique(offsets[:2], axis=0)
            for offset in votes:
                yield way, (w, key, image, clear, ring, offset, len(ids), offsets[:2])


# Counterfactual alignments, in observation pixels. No search for a better fit.
MOVES = np.array([(0, 0), (5, 0), (-5, 0), (0, 5), (0, -5), (5, 5), (5, -5),
                  (-5, 5), (-5, -5), (8, 0), (-8, 0), (0, 8), (0, -8)], "i4")


def rim(image, ring, offset):
    """Split all walls into roughly metre-long spans, compare RGB and NIR."""
    xy = np.asarray(ring.exterior.coords)
    delta = np.diff(xy, axis=0)
    length = np.hypot(*delta.T)
    count = np.where(length*STEP >= 1.5, np.ceil(length*STEP/1.1), 0).astype(int)
    seg = np.repeat(np.arange(len(count)), count)
    frac = (np.arange(len(seg)) - (np.cumsum(count)-count)[seg] + .5) / count[seg]
    edge = xy[seg] + delta[seg] * frac[:, None] + offset
    sign = 1 if ring.exterior.is_ccw else -1
    normal = delta[seg, ::-1] * [-sign, sign] / length[seg, None]
    # For a transect at the image edge keep true wall spans only. Never create
    # an artificial perimeter along the cropped tile or the screenshot seam.
    if (edge.min(axis=0) < 3).any() or (edge.max(axis=0) >= np.array(image.shape[1::-1])-3).any():
        safe = ((edge >= 11) & (edge < np.array(image.shape[1::-1])-11)).all(axis=1)
        edge, normal = edge[safe], normal[safe]
    if not len(edge):
        raise ValueError("No real boundary observations")
    pos = edge[None, :, :] + MOVES[:, None, :]
    # An outward negative control can lose outer comparison positions at a tile edge.
    # A real placement has the entire stencil. Never pad or wrap the observation.
    margin = 2.5/STEP
    ok = ((pos >= margin) & (pos < np.array(image.shape[1::-1]) - margin - .5)).all(axis=(1, 2))
    if not ok[0] or ok.sum() < 5:
        raise ValueError("Insufficient edge-control margin")
    pos = pos[ok]

    def sample(distance):
        u, v = np.rint(pos + normal * (distance/STEP)).astype(int).transpose(2, 0, 1)
        if u.min() < 0 or v.min() < 0 or u.max() >= image.shape[1] or v.max() >= image.shape[0]:
            raise ValueError("Truncated edge probe")
        return image[v, u].astype("i4")

    inner, outer = sample(1.35), sample(-1.35)
    a, b = sample(2.5), sample(-2.5)
    # Cap the impact of very high contrast, particularly a single shadow edge.
    response = np.minimum(90, np.abs(inner-outer).mean(axis=2))
    score = response.mean(axis=1)
    return inner, outer, a, b, normal, score


def edges(rim_data, rgb):
    inner, outer, a, b, normal, score = rim_data
    def match(left, right):
        li = np.abs(left[:, :, :3]-rgb).max(axis=2)
        ri = np.abs(right[:, :, :3]-rgb).max(axis=2)
        return (li <= 26) & (ri >= 30) & (ri-li >= 18)
    close, far = match(inner, outer), match(a, b)
    any_edge = close | far
    both = (close.astype(float) + far)*50
    support = both.mean(axis=1)
    imbalance = np.linalg.norm(any_edge[0].astype(float) @ normal)/max(1, any_edge[0].sum())
    return dict(spans=len(normal), comparisons=len(score)-1, edge_near=pct(close[0]), edge_far=pct(far[0]),
                edge_score=rounded(support[0]), edge_off_max=rounded(support[1:].max()),
                edge_lead=rounded(support[0] - support[1:].max()),
                edge_bias=rounded(imbalance), contrast=rounded(score[0]),
                contrast_med=rounded(np.median(score[1:])),
                contrast_lead=rounded(score[0] - score[1:].max()))

def clipped_mask(mask, obs):
    """Fixed all-trials domain for a real roof cut by the stored image."""
    _, key, _, _, _, offset, *_ = obs
    origin = np.array([key[1], key[2]+key[4]*STEP])
    def interior(points):
        pixel = (points-origin)/[STEP, -STEP]-.5+offset
        available = ((pixel >= 6) & (pixel < np.array(key[3:])-6)).all(axis=1)
        return mask(points) & available
    return interior

def daylight(rgb, method):
    """A whole-core median or an upper-middle consensus on multi-slope roofs."""
    if method == "median":
        return rc.median(rgb)
    light = rgb @ [1, 2, 1]
    order = light.argsort(kind="stable")
    # A fixed rank interval, with neither the brightest tail nor a darkest face.
    return rc.median(rgb[order[len(rgb)//2:(4*len(rgb)+4)//5]])


def measure(obs, mask, way, item):
    w, key, image, clear, ring, offset, controls, split = obs
    tiny = item["area_m2"] < 90
    inset = 1.2 if tiny else 1.65
    xy = rc.interior(ring, inset)
    origin = np.array([key[1], key[2]+key[4]*STEP])
    real = origin + (xy+.5)*[STEP, -STEP]
    core = mask(real) if len(real) else np.empty(0, bool)
    inner = sh.contains_xy(ring.buffer(-(1.6 if tiny else 2.1)/STEP), *xy.T)
    # The independent height mask remains fixed in world coordinates at every offset.
    xy, inner = xy[core], inner[core]
    info = dict(way=way, window=w, raster=key[0], dx=offset[0], dy=offset[1],
                fit_a=",".join(map(str, split[0])), fit_b=",".join(map(str, split[1])),
                controls=controls, inset_m=inset, inset_pixels=len(core), lidar_pixels=len(xy),
                lidar_pct=pct(core), deep_pixels=int(inner.sum()))
    if len(xy) < 8:
        yield dict(info, method="none", hold="fewer than eight raised pixels")
        return
    if ((xy+offset < 1) | (xy+offset >= np.array(key[3:])-1)).any():
        yield dict(info, method="none", hold="incomplete interior neighbourhood")
        return
    u, v = (xy[None, :, :] + offset + rc.SHIFTS[:, None, :]).transpose(2, 0, 1)
    clean = clear[v, u]
    info.update(clean_pct=pct(clean[0]), worst_clean=round(float(clean.mean(axis=1).min()*100), 1))
    if clean.sum(axis=1).min() < 6 or (clean[0] & inner).sum() < 4:
        yield dict(info, method="none", hold="too few clear or deep pixels")
        return
    sample = image[v, u, :3].astype("i4")
    rgb = [a[b] for a, b in zip(sample, clean)]
    deeper = sample[0, clean[0] & inner]
    info.update(deep_clean=len(deeper), clean_pixels=len(rgb[0]))
    rim_data = rim(image, ring, offset)
    center = np.asarray(ring.centroid.coords[0])
    quad = sectors(xy[clean[0]], center)
    base = rgb[0]
    q = np.percentile(base, [25, 75], axis=0)
    info.update(all_iqr=rounded((q[1]-q[0]).max()))
    for method in ("median", "upper"):
        colors = np.array([daylight(part, method) for part in rgb])
        ref = colors[0]
        diff = base - ref
        good = np.abs(diff).max(axis=1) <= 22
        if not good.any():
            yield dict(info, method=method, hold="no measured neighbours for median")
            continue
        members = np.bincount(quad[good], minlength=4)
        err = np.abs(sample - ref).max(axis=2)
        aligned = (err <= 22) & clean
        light = diff @ [1, 2, 1]
        q1, q3 = np.percentile(base[good], [25, 75], axis=0)
        # Hue differences using G as the reference, separate from exposure.
        chroma = np.abs(diff[:, [0, 2]] - diff[:, [1]]).max(axis=1)
        stats = dict(info, method=method, r=ref[0], g=ref[1], b=ref[2],
                     daylight_y=rounded((ref @ [1, 2, 1])/4),
                     palette=int(rt.closest(ref[None])[1][0]),
                     shift=int(np.abs(colors - ref).max()),
                     deep_shift=int(np.abs(daylight(deeper, method)-ref).max()),
                     agreeing=int(good.sum()), share=pct(good), support=pct(aligned[0]),
                     worst_support=rounded(aligned.mean(axis=1).min()*100),
                     chroma_pct=pct(chroma <= 13), brighter=pct(light > 100),
                     darker=pct(light < -100), group_iqr=rounded((q3-q1).max()),
                     quads=int((members >= (1 if tiny else 3)).sum()),
                     **edges(rim_data, ref))
        yield stats

def decision(d, item):
    """Each diagnostic gate has one primary failure reason in the vote log."""
    if "hold" in d:
        return d["hold"]
    tiny = item["area_m2"] < 90
    upper = d["method"] == "upper"
    if d["lidar_pct"] < 50 or d["clean_pixels"] < (10 if tiny else 20):
        return "insufficient clear height-matched area"
    if d["clean_pct"] < 60 or d["worst_clean"] < 50:
        return "obscured, shaded or clipped"
    if d["palette"] > 27 or not 95 <= d["daylight_y"] <= 253:
        return "outside conservative daylight range"
    if d["shift"] > 8 or d["deep_shift"] > 8:
        return "position or inset changes RGB"
    if d["quads"] < 3 or d["brighter"] > 15 or d["group_iqr"] > 20:
        return "fragmented, darker face or dispersed"
    if d["edge_bias"] > .65:
        return "one-sided colour boundary"
    if tiny:
        if (d["share"] < 72 or d["support"] < 65 or d["worst_support"] < 50
                or d["chroma_pct"] < 76 or d["deep_clean"] < 6):
            return "small core lacks dominance"
        if d["clean_pixels"] < 15 and (d["support"] < 88 or d["quads"] < 4):
            return "very small core lacks agreement"
        if min(d["edge_near"], d["edge_far"]) < 30 or d["edge_lead"] < 10:
            return "small roof lacks distinct boundary"
    else:
        if d["agreeing"] < 16 or d["chroma_pct"] < 65:
            return "weak chromatic agreement"
        if upper:
            if d["share"] < 35 or d["support"] < 33 or d["worst_support"] < 30:
                return "insufficient sunlit consensus"
        elif d["share"] < 55 or d["support"] < 45 or d["worst_support"] < 38:
            return "weak median support"
        if d["edge_score"] < 25 or d["edge_lead"] < 6:
            return "offset perimeter fits too well"
        if d["share"] < 50 and (d["edge_lead"] < 10 or d["contrast_lead"] < 0):
            return "mixed roof lacks separate edge evidence"
    return ""

def local_sample(obs, mask, xy, rise):
    """For each exported address, return the actual 4.5 m neighbourhood at grade."""
    w, key, image, clear, ring, offset, *_ = obs
    origin = np.array([key[1], key[2]+key[4]*STEP])
    uv = rc.interior(ring, 1.15)
    world = origin + (uv+.5)*[STEP, -STEP]
    inside = mask(world)
    uv = uv[inside]
    measured = sr.metric(xy + [0, rise/2])
    pos = np.rint((measured-origin)/[STEP, -STEP] - .5).astype(int)
    d = np.mgrid[-2:3, -2:3].reshape(2, -1).T
    near = pos[:, None, :] + d
    # Neighbour indexes are geometric. Offsets move the observation alone.
    cell = np.isin(near @ [1, key[3]], uv @ [1, key[3]], kind="sort")
    u, v = (near[None, :, :, :] + offset + rc.SHIFTS[:, None, None, :]).transpose(3, 0, 1, 2)
    if u.min() < 0 or v.min() < 0 or u.max() >= key[3] or v.max() >= key[4]:
        raise ValueError("Incomplete patch")
    clean = clear[v, u] & cell[None]
    rgb = image[v, u, :3].astype("i4")
    ordered = np.sort(np.where(clean[..., None], rgb, 256), axis=2)
    n = clean.sum(axis=2)
    i, j = np.indices(n.shape)
    med = (ordered[i, j, n//2] + ordered[i, j, np.maximum(0, (n-1)//2)] + 1)//2
    iqr = (ordered[i, j, (3*n)//4]-ordered[i, j, n//4]).max(axis=2)
    drift = np.abs(med - med[0]).max(axis=(0, 2))
    if ((uv+offset < 0) | (uv+offset >= np.array(key[3:]))).any():
        raise ValueError("Cropped laser sample")
    x, y = (uv+offset).T
    lower = clear[y, x]
    full = image[y, x, :3].astype("i4")
    # White near-clipped pixels can corroborate an edge but never supply pigment.
    white = (full.min(axis=1) >= 236) & (np.ptp(full, axis=1) <= 15)
    return dict(mask=cell, center=np.abs(d).max(axis=1) <= 1, rgb=rgb,
                clean=clean, n=n, med=med[0], iqr=iqr[0], drift=drift, uv=uv,
                full=full, usable=lower, white=white, near=near, pos=pos)


def witnesses(p, ref):
    """No projected sample inherits a colour without local optical support."""
    err = np.abs(p["rgb"][0] - ref).max(axis=2)
    match = p["clean"][0] & (err <= 24)
    total = match.sum(axis=1)
    inner = match[:, p["center"]].sum(axis=1)
    approved = ((inner >= 2) & (total >= 5) & (2*total >= p["n"][0])
                & (np.abs(p["med"]-ref).max(axis=1) <= 20))
    return approved, total, inner


def patches(obs, p, info, item):
    """Independent local estimator for a supported face of a mixed or narrow roof."""
    w, key, image, clear, ring, offset, *_ = obs
    stats = {k:info[k] for k in ("way", "window", "raster", "dx", "dy", "fit_a", "fit_b", "controls")}
    stats.update(method="patch", inset_m=1.15, lidar_pixels=len(p["uv"]),
                 clean_pixels=int(p["usable"].sum()), clean_pct=pct(p["usable"]),
                 bright_clip=pct(~p["usable"] & p["white"]))
    good = ((p["n"][0] >= 10) & (p["n"].min(axis=0) >= 8) & (p["iqr"] <= 18)
            & (p["drift"] <= 8) & (p["clean"][0, :, p["center"]].sum(axis=0) >= 4))
    stats["stable_patches"] = int(good.sum())
    if not good.any():
        return dict(stats, hold="no stable local patch"), good
    raw = p["full"][p["usable"]]
    # Choose one coherent material. Never copy a brightness field or dark plane.
    med = p["med"][good]
    agree = np.abs(med[:, None] - med[None, :]).max(axis=2) <= 14
    brighter = ((raw @ [1, 2, 1])[:, None] > med @ [1, 2, 1]+100).mean(axis=0)
    eligible = np.flatnonzero(brighter <= .15)
    if not len(eligible):
        return dict(stats, hold="local patches are a darker face"), good
    score = agree.sum(axis=1)*1024 + med @ [1, 2, 1]
    best = eligible[score[eligible].argmax()]
    ref = rc.median(med[agree[best]])
    keep = good & (np.abs(p["med"]-ref).max(axis=1) <= 14)
    ok, count, inner = witnesses(p, ref)
    keep &= ok
    err = np.abs(raw-ref).max(axis=1)
    light = (raw-ref) @ [1, 2, 1]
    selected = (p["near"][keep])[p["clean"][0, keep]]
    distinct = len(np.unique(selected, axis=0))
    stats.update(r=ref[0], g=ref[1], b=ref[2], daylight_y=rounded(ref @ [1, 2, 1]/4),
                 palette=int(rt.closest(ref[None])[1][0]), agreeing=int((err<=22).sum()),
                 support=round(100*float((err <= 22).sum())/len(p["uv"]), 1),
                 share=pct(err<=22), brighter=pct(light > 100),
                 darker=pct(light < -100), patches=int(keep.sum()), distinct=distinct,
                 shift=int(p["drift"][keep].max(initial=0)),
                 group_iqr=int(p["iqr"][keep].max(initial=0)),
                 **edges(rim(image, ring, offset), ref))
    return stats, keep

def patch_decision(d, item):
    if "hold" in d:
        return d["hold"]
    if not 95 <= d["daylight_y"] <= 253 or d["palette"] > 27:
        return "patch outside daylight range"
    if d["brighter"] > 15 or d["edge_bias"] > .65:
        return "darker patches or one-sided footprint"
    if item["area_m2"] < 90:
        if (d["distinct"] < 12 or d["agreeing"] < 14 or d["share"] < 78
                or d["support"] < 70 or d["shift"] > 6 or d["group_iqr"] > 14):
            return "single patch lacks corroboration"
        if min(d["edge_near"], d["edge_far"]) < 30 or d["edge_lead"] < 10:
            return "tiny patch has weak perimeter"
        return ""
    if d["patches"] < 2 or d["distinct"] < 20 or d["agreeing"] < 22:
        return "insufficient separate patches"
    if d["clean_pct"] < 60:
        if (d["clean_pct"] < 35 or d["bright_clip"]+d["clean_pct"] < 95
                or d["daylight_y"] < 239 or d["share"] < 75 or d["edge_lead"] < 10
                or d["edge_score"] < 45 or d["distinct"] < 24):
            return "too little unclipped evidence"
    if d["share"] < 25 or d["support"] < 22:
        return "unrepresentative material"
    gradient = d["contrast_lead"] >= 2 and d["contrast"] >= d["contrast_med"]*1.25
    if d["share"] < 40 and (d["patches"] < 3 or d["edge_score"] < 25 or not gradient):
        return "isolated bright patch"
    if d["edge_score"] < 12 or not (gradient or (d["edge_score"] >= 23 and d["edge_lead"] >= 6)):
        return "weak local edge and gradient"
    return ""


def assess(obs, mask, xy, item, way):
    c = local_sample(obs, mask, xy, item["rise"])
    for d in measure(obs, mask, way, item):
        reason = decision(d, item)
        keep = np.zeros(len(xy), bool)
        if not reason:
            keep = witnesses(c, np.array([d[k] for k in "rgb"]))[0]
            if not keep.any():
                reason = "no local colour witness"
        yield dict(d, hold=reason, witness_n=int(keep.sum())), keep
    patch, keep = patches(obs, c, d, item)
    reason = patch_decision(patch, item)
    yield dict(patch, hold=reason, witness_n=int(keep.sum()) if not reason else 0), keep

def plane_gate(item):
    if item.get("plane_taps", 0) < 1:
        return "no independently supported local plane"
    if (item.get("laser_p90", 100) > 27 or item["area_m2"] > 10000
            or item.get("lower_pct", 0) < 25 or item.get("raised_pct", 0) < 60
            or item["raised_n"] < 15 or item["drop_quads"] < 2):
        return "weak height perimeter or complex height"
    if item["area_m2"] >= 90 and item["plane_taps"] < 2:
        return "only one measured plane centre"
    return ""


def plane_vote(obs, mask, xy, way, item):
    w, key, image, clear, ring, offset, controls, split = obs
    c = local_sample(obs, mask, xy, item["rise"])
    info = dict(way=way, window=w, raster=key[0], dx=offset[0], dy=offset[1],
                fit_a=",".join(map(str, split[0])), fit_b=",".join(map(str, split[1])),
                controls=controls)
    patch, keep = patches(obs, c, info, item)
    reason = patch_decision(patch, item)
    if not reason:
        if patch["share"] < 55 or patch["edge_lead"] < 8 or patch["edge_score"] < 25:
            reason = "plane lacks dominant colour or unique edge"
        elif patch["shift"] > 6 or patch["group_iqr"] > 16:
            reason = "local plane chromatically unstable"
    if not reason:
        uv = rc.interior(ring, 1.65)
        x, y = (uv+offset).T
        use = clear[y, x]
        raw = image[y[use], x[use], :3].astype(int)
        ref = np.array([patch[k] for k in "rgb"])
        patch.update(full_n=len(raw), full_brighter=pct((raw-ref) @ [1, 2, 1] > 100))
        if len(raw) < 14 or patch["full_brighter"] > 15:
            reason = "local face could contain fixed shade"
    yield dict(patch, hold=reason, witness_n=int(keep.sum()) if not reason else 0), keep

def connected_vote(obs, mask, xy, way, item):
    """For small roofs require one contiguous, jitter-stable RGB and NIR region."""
    w, key, image, clear, ring, offset, controls, split = obs
    p = local_sample(obs, mask, xy, item["rise"])
    uv = p["uv"]
    d = dict(way=way, window=w, raster=key[0], dx=offset[0], dy=offset[1],
             fit_a=",".join(map(str, split[0])), fit_b=",".join(map(str, split[1])),
             controls=controls, method="region", inset_m=1.15, lidar_pixels=len(uv),
             clean_pixels=int(p["usable"].sum()), clean_pct=pct(p["usable"]))
    empty = np.zeros(len(xy), bool)

    def reject(why):
        return dict(d, hold=why, witness_n=0), empty

    small = item["area_m2"] < 90
    minimum = 12 if small else 24
    if d["clean_pixels"] < minimum or d["clean_pct"] < 75:
        return reject("insufficient clear contiguous area")
    samples = []
    for move in rc.SHIFTS:
        u, v = (uv+offset+move).T
        clean = clear[v, u]
        rgbn = image[v, u, :].astype(int)
        if clean.sum() < minimum or clean.mean() < .65:
            return reject("region loses clearance after shift")
        valid = rgbn[clean]
        # An upper-middle cluster must repeat in every shifted observation.
        rank = (valid[:, :3] @ [1, 2, 1]).argsort(kind="stable")
        seed = rc.median(valid[rank[len(rank)//2:(4*len(rank)+4)//5]])
        err = np.abs(rgbn-seed)
        agree = clean & (err[:, :3].max(axis=1) <= 18) & (err[:, 3] <= 24)
        if agree.sum() < minimum:
            return reject("insufficient spectral agreement")
        a, b = (uv - uv.min(axis=0)).T
        image_mask = np.zeros((b.max()+1, a.max()+1), bool)
        image_mask[b, a] = agree
        labels, _ = ndimage.label(image_mask, structure=np.ones((3, 3), bool))
        component = labels[b, a]
        best = 1 + np.argmax(np.bincount(component)[1:])
        used = component == best
        if used.sum() < minimum:
            return reject("fragmented spectral region")
        pixels = rgbn[used]
        q1, q3 = np.percentile(pixels, [25, 75], axis=0)
        samples.append((rc.median(pixels), used, q3-q1))
    ref = samples[0][0][:3]
    drift = np.abs(np.array([q[0] for q in samples])-samples[0][0])
    # Count the same image pixels retained across all jitter realisations.
    sets = [set((uv[m]+move) @ [1, key[3]]) for (_, m, _), move in zip(samples, rc.SHIFTS)]
    stable = set.intersection(*sets)
    primary = samples[0][1]
    full = p["full"][p["usable"]]
    d.update(r=ref[0], g=ref[1], b=ref[2], nir=samples[0][0][3],
             agreeing=int(primary.sum()), common=len(stable), share=pct(primary),
             worst_support=min(pct(m) for _, m, _ in samples),
             daylight_y=rounded(ref @ [1, 2, 1]/4), palette=int(rt.closest(ref[None])[1][0]),
             shift=int(drift[:, :3].max()), nir_shift=int(drift[:, 3].max()),
             group_iqr=rounded(samples[0][2][:3].max()), nir_iqr=rounded(samples[0][2][3]),
             brighter=pct((full-ref) @ [1, 2, 1] > 100),
             **edges(rim(image, ring, offset), ref))
    if d["shift"] > 6 or d["nir_shift"] > 8 or d["group_iqr"] > 15 or d["nir_iqr"] > 18:
        return reject("region spectrum unstable")
    if d["palette"] > 27 or not 95 <= d["daylight_y"] <= 253 or d["brighter"] > 12:
        return reject("region outside daylight range")
    if d["common"] < (6 if small else 12) or d["worst_support"] < (50 if small else 25):
        return reject("region insufficiently persistent")
    if (d["edge_score"] < 30 or d["edge_lead"] < 10 or d["edge_bias"] > .6
            or min(d["edge_near"], d["edge_far"]) < 20):
        return reject("region not tied to perimeter")
    approved, _, _ = witnesses(p, ref)
    ties = np.isin(p["near"] @ [1, key[3]], list(stable))
    approved &= (ties.sum(axis=1) >= 4) & (ties[:, p["center"]].sum(axis=1) >= 2)
    if not approved.any():
        return reject("no tap on persistent region")
    return dict(d, hold="", witness_n=int(approved.sum())), approved

def combine(records, xy):
    """Require every corresponding vote. The same NAIP day is never a repeat date."""
    count = sum(1 for d, _ in records if d["method"] in ("patch", "region"))
    if not count:
        return "no registered complete outline", None
    holds = []
    methods = (("region",) if records[0][0]["method"] == "region" else
               ("patch",) if records[0][0]["method"] == "patch" else ("median", "upper", "patch"))
    if min(d["window"] for d, _ in records) >= len(sr.WINDOWS):
        return "no primary north observation", None
    for method in methods:
        batch = [(d, a) for d, a in records if d["method"] == method]
        failures = [d["hold"] for d, _ in batch if d["hold"]]
        if len(batch) != count:
            holds.append(method + " core incomplete")
            continue
        if failures:
            holds.append(method + " " + failures[0])
            continue
        rgb = np.array([[d[k] for k in "rgb"] for d, _ in batch])
        spread = int(np.ptp(rgb, axis=0).max())
        if spread > 5:
            holds.append(method + " disagreeing windows or fits")
            continue
        sel = np.logical_and.reduce([a for _, a in batch])
        if not sel.any():
            holds.append(method + " no common address")
            continue
        primary = batch[0][0]
        return "", dict(method=method, votes=count, max_repeat=spread,
                        window=primary["window"], raster=primary["raster"],
                        dx=primary["dx"], dy=primary["dy"],
                        r=primary["r"], g=primary["g"], b=primary["b"],
                        min_edge=min(d["edge_score"] for d, _ in batch),
                        min_lead=min(d["edge_lead"] for d, _ in batch),
                        max_drift=max(d["shift"] for d, _ in batch),
                        min_clean=min(d["clean_pct"] for d, _ in batch),
                        indices=sel, xy=xy[sel])
    return " | ".join(holds), None


def survey(folder, controls, lookup, table, masks, taps, eligible, fits, auxiliary):
    """Run all full-window hypotheses and veto any wrongly located whole decision."""
    choices, evidence = {}, []
    for route in ("core", "plane", "region"):
        tests = defaultdict(lambda: defaultdict(list))
        active = {}
        for way, xy in eligible.items():
            item = table[way]
            if route == "core":
                if not item["laser_hold"]:
                    active[way] = (taps[way], masks[way])
                continue
            if way in choices or item.get("core_false", 0):
                continue
            if route == "region":
                if (not item.get("plane_false") and not item["laser_hold"]
                        and item["area_m2"] < 500 and item.get("registrations")):
                    active[way] = (taps[way], masks[way])
                continue
            item["plane_hold"] = plane_gate(item)
            if not item["plane_hold"]:
                kept, _, func = fits[way]
                active[way] = (xy[kept], func)
        for way, obs in windows(folder, controls, lookup, active, auxiliary):
            xy, func = active[way]
            item = table[way]
            for dx, dy in MOVES[:9]:
                shifted = (*obs[:5], obs[5]+[dx, dy], *obs[6:])
                if route == "core":
                    checks = list(assess(shifted, func, xy, item, way))
                elif route == "region":
                    checks = [connected_vote(shifted, func, xy, way, item)]
                else:
                    checks = list(plane_vote(shifted, func, xy, way, item))
                tests[way][int(dx), int(dy)].extend(checks)
                for d, _ in checks:
                    evidence.append(dict(d, route=route, test_dx=dx, test_dy=dy))
        for way, (xy, func) in active.items():
            item = table[way]
            primary = tests[way][0, 0]
            hold, choice = combine(primary, xy)
            item[route+"_result"] = hold or "supported at survey position"
            if not primary:
                continue
            item["registrations"] = sum(d["method"] in ("patch", "region") for d, _ in primary)
            wrong = []
            for dx, dy in MOVES[1:9]:
                _, false = combine(tests[way][int(dx), int(dy)], xy)
                if false:
                    wrong.append(f"{dx},{dy} {false['method']}")
            item[route+"_trials"] = 8
            item[route+"_false"] = len(wrong)
            item[route+"_offsets"] = " | ".join(wrong)
            if not hold and not wrong:
                choices[way] = dict(choice, route=route)
    # A clipped tile is an audit-only diagnostic. Never manufacture a fourth wall.
    partial = [i for i in masks if not table[i]["laser_hold"] and not table[i].get("registrations")]
    if partial:
        for way, obs in windows(folder, controls, lookup, partial, partial=True):
            xy, item = taps[way], table[way]
            func = clipped_mask(masks[way], obs)
            tests = list(assess(obs, func, xy, item, way))
            for d, _ in tests:
                evidence.append(dict(d, route="partial", test_dx=0, test_dy=0))
            item["partial_result"] = combine(tests, xy)[0] or "tile incomplete, diagnostic only"
    for way in eligible:
        item = table[way]
        if way in choices:
            continue
        if any(item.get(r+"_false") for r in ("core", "plane", "region")):
            item["reason"] = "ambiguous displaced alignment"
        elif item.get("laser_hold"):
            item["reason"] = item["laser_hold"]
        elif not item.get("registrations"):
            item["reason"] = "no complete registered acquisition"
        else:
            item["reason"] = "no consistent colour"
    return choices, evidence

def addresses(xy):
    return (xy[:, 1].astype("i8") + 1664)*4224 + xy[:, 0] + 867


def audit_packet(raw, grid, roads, art, inventory_rows, submitted, baseline, lots):
    """Validate SRF1 and each owner's old and new taps without changing release pins."""
    if len(raw) < 28:
        raise ValueError("Truncated candidate")
    magic, stamp, north, n = struct.unpack_from("<4sIII", raw)
    if ((magic, stamp, north) != (b"SRF1", sr.STAMP, sr.NORTH_CRC)
            or len(raw) != 20+8*n or n > grid.size
            or sr.crc32c(raw[:-4]) != struct.unpack_from("<I", raw, len(raw)-4)[0]):
        raise ValueError("Bad SRF1 fields or CRC32C")
    packet = rc.rows(raw)
    index, pigments = packet.T
    y, x = np.divmod(index.astype("i8"), 4224)
    y -= 1664
    x -= 867
    if (np.any(index[1:] <= index[:-1]) or np.any(pigments > 0xffffff)
            or np.any((x < sr.X0) | (x > sr.X1) | (y < sr.Y0) | (y > sr.Y1))):
        raise ValueError("Unordered or out-of-scope sample")
    rise = grid[y-sr.Y0, x-sr.X0]
    if np.any(rise == 0) or np.any(sh.intersects_xy(sr.SITES, x, y)):
        raise ValueError("Uncovered or protected sample")
    if np.intersect1d(index, rc.rows(lots)[:, 0]).size:
        raise ValueError("Ground packet collision")
    rc.unchanged(baseline, raw)
    sr.check_streets(raw, grid, roads)
    old = np.isin(index, rc.rows(baseline)[:, 0], assume_unique=True)
    for row in (y, y + rise/2):
        cells = sh.box(x[~old]-.5, row[~old]-.5, x[~old]+.5, row[~old]+.5)
        if np.any(sh.intersects(art, cells)) or np.any(sh.intersects(sr.SITES, cells)):
            raise ValueError("Projected art collision")
    claimed = np.zeros(len(index), "i4")
    for way, row in inventory_rows.items():
        if row["status"] != "accepted":
            if int(row["records"]):
                raise ValueError("Non-accepted way has samples")
            continue
        idx = addresses(submitted[way])
        loc = np.searchsorted(index, idx)
        if (len(idx) != int(row["records"]) or np.any(loc >= n) or not np.array_equal(idx, index[loc])
                or idx.min() != int(row["first_index"]) or idx.max() != int(row["last_index"])
                or np.any(rise[loc] != int(row["rise"]))):
            raise ValueError(f"Inventory mismatch at way {way}")
        np.add.at(claimed, loc, 1)
        rgb = pigments[loc, None].astype("i8") // [65536, 256, 1] % 256
        reference = np.array([int(row[k]) for k in "rgb"])
        varied = np.any(rgb != reference, axis=1)
        if (np.any((rgb-reference) @ [1, 2, 1]) or varied.sum() != int(row["varied"])
                or np.any(varied & ~old[loc])):
            raise ValueError(f"Directional or unmeasured colour at {way}")
    if not np.all(claimed == 1):
        raise ValueError("Every packet entry needs exactly one footprint")
    return n


def assemble(grid, scene, art, inv, prior, table, added, original, lots):
    _, previous, _ = sr.candidates(scene, grid)
    submitted = {i:previous[i] for i, item in prior.items() if item["status"] == "accepted"}
    if set(submitted) != {i for i, row in inv.items() if row["status"] == OLD}:
        raise ValueError("Base receiver list changed")
    audit_packet(original, grid, scene[3], art, prior, submitted, original, lots)
    audit = {i:dict(r) for i, r in prior.items()}
    colors = {}
    for i, choice in added.items():
        if inv[i]["status"] != BASE or i in submitted or int(inv[i]["packet_verified"]):
            raise ValueError("Attempt to replace an existing site")
        xy = choice["xy"]
        if len(xy) > int(inv[i]["rfs_single"]):
            raise ValueError("More submissions than unshared taps")
        row = table[i]
        submitted[i] = xy
        audit[i] = dict(way=i, building=inv[i]["building"], height_source=row["rise_source"],
                        rise=row["rise"], matched=row["projected"], clear=row["clear"],
                        status="accepted", **{k:choice[k] for k in ("window", "raster", "dx", "dy", "r", "g", "b")})
        colors[i] = np.tile([choice[k] for k in "rgb"], (len(xy), 1))
    extra = sr.encode(colors, submitted, audit, grid)
    pairs = np.concatenate([rc.rows(original), rc.rows(extra)])
    pairs = pairs[pairs[:, 0].argsort()]
    data = struct.pack("<4sIII", b"SRF1", sr.STAMP, sr.NORTH_CRC, len(pairs)) + pairs.astype("<u4").tobytes()
    raw = data + struct.pack("<I", sr.crc32c(data))
    audit_packet(raw, grid, scene[3], art, audit, submitted, original, lots)
    return raw, audit, submitted

def high_scan(extra, folder, rings, table):
    """The independent paired-source scan contains absolute elevations, not AGL."""
    a = np.load(checked(extra, "geo/north-paired.npy"), mmap_mode="r", allow_pickle=False)
    gnd = np.load(checked(folder, "geo/ground.npy"), mmap_mode="r", allow_pickle=False)
    if a.shape != (1452, 2624) or a.dtype != np.float32:
        raise ValueError("Changed elevation raster")
    row, col = np.nonzero(a > 0)
    x = -64+(col+.5)/2
    y = -630+(row+.5)/2
    # Transform the paired cell back to the original ground lattice at (-54,-571).
    terrain = ndimage.map_coordinates(gnd, [(row-118)/6-.5, (col-20)/8-.5],
                                    order=1, mode="nearest")
    agl = a[row, col] - terrain
    if not (130 < agl.min() and 345 < agl.max() < 355):
        raise ValueError("Unexpected high-scan datum")
    points = sh.STRtree(sh.points(x, y))
    for i, ring in rings.items():
        hits = points.query(ring, predicate="intersects")
        table[i].update(paired_cells=len(hits))
        if len(hits):
            table[i].update(paired_p90_m=rounded(np.percentile(agl[hits], 90)),
                            paired_max_m=rounded(agl[hits].max()),
                            paired_abs_max_m=rounded(a[row[hits], col[hits]].max()))
    return sh.STRtree(sh.box(x-.25, y-.25-.275*agl, x+.25, y+.25))


def probe_data(extra):
    raw = checked(extra, "data/control/probe-frames.bin")
    return np.memmap(raw, dtype="u1", mode="r").reshape(1500, 1600, 16)


def repaired_day(city, xy):
    """RFS1 restores daylight before the material loader. Match both address and old RGB."""
    raw = np.memmap(city/"roof-sun.bin", "<u4", "r")
    pairs = raw[8+2*int(raw[6]):-1].reshape(-1, 3)
    if len(pairs) != int(raw[7]):
        raise ValueError("Invalid RFS1 daylight repairs")
    data = np.memmap(city/"north.bin", "<u4", "r")[8:8+1664*4224]
    colors = (data[addresses(xy)] & 0xffffff).astype("i8")
    x, y = xy.astype("i8").T
    key = (y+1664)*5760 + x + 867
    # Work on the small subset of repairs relevant to this edition.
    order = key.argsort()
    if np.any(np.diff(key[order]) == 0):
        raise ValueError("Overlapping claims in preflight")
    pos = np.searchsorted(key[order], pairs[:, 0])
    sel = order[np.minimum(len(key)-1, pos)]
    found = (key[sel] == pairs[:, 0]) & (colors[sel] == pairs[:, 1])
    changed = np.zeros(len(xy), bool)
    changed[sel[found]] = True
    colors[sel[found]] = pairs[found, 2] & 0xffffff
    return colors, changed


def current_check(city, probe, sweep, grid, table, inv, choices, old):
    """Veto altered receivers. Compare the per-tap ground bit, not its neighbours."""
    held = []
    old_index, old_rgb = rc.rows(old).astype("i8").T
    y, x = np.divmod(old_index, 4224)
    original = np.column_stack((x-867, y-1664))
    ways = sorted(i for i in choices if inv[i]["status"] == BASE)
    ids = np.concatenate([np.full(len(choices[i]["xy"]), i, "i8") for i in ways])
    xy = np.concatenate([choices[i]["xy"] for i in ways])
    colors, repairs = repaired_day(city, np.vstack((original, xy)))
    ox, oy = original.T
    old_probe = probe[oy+600, ox+64]
    old_heights = grid[oy-sr.Y0, ox-sr.X0]
    _, _, expected = replay(old_rgb[:, None]//[65536, 256, 1] % 256, colors[:len(ox)])
    prior_rgb = old_probe[:, :3].astype(int) @ [1, 256, 65536]
    info = dict(old_probe_rfs_different=int((old_probe[:, 8:12] != old_heights[:, None]).any(axis=1).sum()),
                old_probe_day_different=int((expected != prior_rgb).sum()),
                old_probe_cover_different=int((old_probe[:, 12] != 15).sum()))
    x, y = xy.T
    z = grid[y-sr.Y0, x-sr.X0].astype(int)
    at = probe[y+600, x+64]
    daylight = at[:, :3].astype(int) @ [1, 256, 65536]
    bit = (x+867) % 2 + 2*((y+1664) % 2)
    if np.any(at[:, 15] != bit):
        raise ValueError("Installed probe stride or bit order changed")
    bad = {}
    bad["installed receiver"] = (at[:, 12] != 15) | (at[:, 8:12] != z[:, None]).any(axis=1)
    bad["installed day"] = daylight != colors[len(ox):]
    bad["ground bit"] = (at[:, 14] & (1 << bit)) != 0
    bad["paired high return"] = np.array([table[i]["paired_cells"] > 0 for i in ids])
    for ys in (y, y+z/2):
        hits = sweep.query(sh.box(x-.5, ys-.5, x+.5, ys+.5), predicate="intersects")[0]
        bad["paired high return"][hits] = True
    # Adjacent members of a SUN1 2x2 tile can be taller. Withhold such addresses
    # even though their own RFS1 height can be correct.
    lo = probe[y+z//2+600, x+64]
    hi = probe[y+(z+1)//2+600, x+64]
    bad["grade height"] = (lo[:, 13] != z) | (hi[:, 13] != z)
    keep = ~np.logical_or.reduce(list(bad.values()))
    for j in np.flatnonzero(~keep):
        held.append(dict(way=ids[j], address=addresses(xy[j:j+1])[0], x=x[j], y=y[j],
                         rise=z[j], sun_lo=lo[j, 13], sun_hi=hi[j, 13],
                         reason=" | ".join(k for k, failed in bad.items() if failed[j])))
    added = {}
    for i in ways:
        member = ids == i
        item = table[i]
        item.update(proposed=int(member.sum()), probe_held=int((member & ~keep).sum()),
                    repaired=int(repairs[len(ox):][member & keep].sum()))
        if (member & keep).any():
            added[i] = dict(choices[i], xy=xy[member & keep])
        else:
            item["reason"] = "installed probe conflict"
    info.update(proposed=len(xy), held=len(held), old_pairs=len(ox),
                proposed_repairs=int(repairs[len(ox):].sum()),
                **{k:int(v.sum()) for k, v in bad.items()})
    changes = {}
    mismatch = (expected != prior_rgb) | (old_probe[:, 8:12] != old_heights[:, None]).any(axis=1)
    for j in np.flatnonzero(mismatch):
        changes[int(old_index[j])] = dict(address=old_index[j], x=ox[j], y=oy[j],
                                         stored_rise=old_heights[j],
                                         actual_rfs=",".join(map(str, old_probe[j, 8:12])),
                                         expected_day=f"{expected[j]:06x}", actual_day=f"{prior_rgb[j]:06x}",
                                         action="preserve prior pair")
    return added, held, info, changes

def replay(rgb, prior):
    """Exact integer daytime material blend before time, weather and ASCII."""
    base = (prior[:, None].astype("i8") // [65536, 256, 1]) % 256
    before = base @ [54, 183, 19] // 256
    tone = np.clip(np.trunc((before-189)/4).astype(int), -16, 12)
    tint = np.clip(rgb+tone[:, None], 0, 255)
    after = (tint*192 + base*64 + 128) // 256
    return before, after @ [54, 183, 19] // 256, after @ [65536, 256, 1]


def projected_samples(probe, naip, table, added, eligible, fits, grid, masks, controls, lookup, auxiliary):
    """Recompute each local witness, project every tap and record its daylight effect."""
    data = {}
    for i, q in sorted(added.items()):
        color = np.array([q[k] for k in "rgb"])
        xy = q["xy"]
        z = table[i]["rise"]
        indices = addresses(xy)
        current = probe[xy[:, 1]+600, xy[:, 0]+64]
        day = current[:, :3].astype(int) @ [1, 256, 65536]
        night = current[:, 4:7].astype(int) @ [1, 256, 65536]
        before, after, next_rgb = replay(color, day)
        delta = after - before
        table[i].update(day_prior_median=rounded(np.median(before)),
                        day_pred_median=rounded(np.median(after)),
                        day_delta_p50=rounded(np.median(delta)),
                        day_max_abs_delta=int(np.abs(delta).max()),
                        day_changed=int(np.count_nonzero(next_rgb != day)),
                        coverage_pct=round(100*len(xy)/len(eligible[i]), 1))
        plane = {}
        if i in fits:
            kept, fit, _ = fits[i]
            plane = dict(zip(addresses(eligible[i][kept]), fit))
        for k, ((x, y), index) in enumerate(zip(xy, indices)):
            extra = {}
            if index in plane:
                a, b, height, error, n, frac = plane[index]
                extra.update(plane_m=rounded(height), slope=round(float(np.hypot(a, b)), 3),
                             rmse_m=round(float(error), 3), fit_returns=int(n),
                             inlier_pct=rounded(100*frac))
            data[index] = dict(way=i, address=index, x=x, y=y, grade_y=y+z/2,
                               rise=int(grid[y-sr.Y0, x-sr.X0]), route=q["route"],
                               method=q["method"], pigment=f"{color @ [65536,256,1]:06x}",
                               prior=f"{int(day[k]):06x}", night=f"{int(night[k]):06x}",
                               cover=current[k, 12], sun_xy=current[k, 13],
                               ground_mask=current[k, 14], bit=current[k, 15],
                               predicted=f"{next_rgb[k]:06x}", delta_y=delta[k], **extra)
    for i, obs in windows(naip, controls, lookup, added, auxiliary):
        q = added[i]
        w, key, _, _, _, offset, *_ = obs
        xy, z = q["xy"], table[i]["rise"]
        mask = masks[i] if q["route"] != "plane" else fits[i][2]
        if not mask(sr.metric(xy+[0, z/2])).all():
            raise ValueError(f"Missing local height support at {i}")
        color = np.array([q[k] for k in "rgb"])
        p = local_sample(obs, mask, xy, z)
        _, support, near = witnesses(p, color)
        # The primary RGB is a single measured reference. Repeat-window
        # decisions use their own RGB, which must agree to within five.
        for index, (u, v), n, m in zip(addresses(xy), p["pos"]+offset, support, near):
            row = data[index]
            row["observation_uv"] = (row.get("observation_uv", "") + f" {w}@{u},{v}").strip()
            row["rechecks"] = row.get("rechecks", 0)+1
            row["min_match5"] = min(row.get("min_match5", 25), int(n))
            row["min_match3"] = min(row.get("min_match3", 9), int(m))
    for row in data.values():
        if row.get("rechecks") != added[row["way"]]["votes"]:
            raise ValueError("A required spectral recheck was lost")
    return [data[i] for i in sorted(data)]

def csv_bytes(rows):
    fields = list(dict.fromkeys(k for row in rows for k in row))
    if not fields:
        raise ValueError("Empty audit")
    buf = io.StringIO()
    writer = csv.DictWriter(buf, fieldnames=fields, lineterminator="\n")
    writer.writeheader()
    writer.writerows(rows)
    return buf.getvalue().encode("utf-8")


def number(value):
    return int(value) if isinstance(value, np.integer) else float(value)


def reports(inv, table, prior, merged, submitted, choices, added, proof, metrics, controls,
            held, changes, info, raw, drawings, art_hash, alt):
    original = []
    for i, xy in submitted.items():
        if inv[i]["status"] != OLD:
            continue
        for index in addresses(xy):
            if index in changes:
                original.append(dict(way=i, **changes[index]))
    if len(original) != len(changes):
        raise ValueError("Unattributed installed difference")
    for row in metrics:
        if row["min_match3"] < 2 or row["min_match5"] < 5:
            raise ValueError("Repeat data do not confirm submitted pigment at this address")
        if 157 <= row["x"] <= 376 and -371 <= row["y"] <= -204:
            def red(rgb):
                return int(rgb[:2], 16) > int(rgb[2:4], 16)
            if red(row["prior"]) != red(row["predicted"]):
                raise ValueError("Would change festival ground classification")
    if len(metrics) != sum(len(v["xy"]) for v in added.values()):
        raise ValueError("Missing address ledger")
    differences = Counter(q["way"] for q in original)
    cross = []
    control_rows = []
    keep = ("way", "category", "status", "roof_status", "verified_label", "source",
            "overlap_only", "building", "building:part", "world_x", "world_y", "lat", "lon",
            "edge", "centroid_inside", "full_xyxy", "clip_xyxy", "clip_pct", "rfs_full",
            "rfs_single", "packet_verified", "lidar_state", "p90_m")
    for i, r in inv.items():
        row = {k:r[k] for k in keep}
        item = dict(table[i])
        action = "preserve" if r["status"] != BASE else "add" if i in added else "hold"
        if r["status"] != BASE:
            item["reason"] = "preserve " + r["status"]
        elif i in added:
            item["reason"] = "registered and supported"
        elif not item.get("reason"):
            raise ValueError(f"No recorded hold reason for {i}")
        row.update(action=action, reason=item.pop("reason"),
                   proposed_records=len(added[i]["xy"]) if i in added else 0,
                   edition_records=int(merged.get(i, {}).get("records", 0)),
                   prior_probe_changes=differences[i])
        if i in added:
            row.update({k:v for k, v in added[i].items() if k not in ("indices", "xy")})
        if i in controls:
            data = dict(way=i, old_r=prior[i]["r"], old_g=prior[i]["g"], old_b=prior[i]["b"],
                        supported=int(i in choices))
            if i in choices:
                q = choices[i]
                data.update(method=q["method"], route=q["route"], r=q["r"], g=q["g"], b=q["b"],
                            max_channel_difference=max(abs(q[k]-int(prior[i][k])) for k in "rgb"))
            control_rows.append(data)
        row.update(item)
        row.update(alt.get(i, {}))
        cross.append(row)
    new = [r for r in cross if r["action"] == "add"]
    old = [r for r in cross if r["status"] == OLD]
    base = [r for r in cross if r["status"] == BASE]
    if len(old) != 1041 or len(base) != 506 or len(cross) != 1654:
        raise ValueError("Unexpected survey denominators")
    if sum(r["edition_records"] for r in cross) != len(rc.rows(raw)):
        raise ValueError("Crosswalk count mismatch")
    displacement = {}
    for route in ("core", "plane", "region"):
        displacement[route] = dict(
            trials=sum(r.get(route+"_trials", 0) for r in base),
            false=sum(r.get(route+"_false", 0) for r in base),
            accepted_false=sum(r.get(route+"_false", 0) for r in new))
    if any(v["accepted_false"] for v in displacement.values()):
        raise ValueError("Ambiguous location admitted")
    def digest(blob):
        return hashlib.sha256(blob).hexdigest()
    outputs = {
        "strip-roofs.bin":raw,
        "strip-roofs.csv":sr.report(merged),
        "north-next.csv":csv_bytes(cross),
        "north-next-samples.csv":csv_bytes(metrics),
        "north-next-observations.csv":csv_bytes(proof),
        "north-next-controls.csv":csv_bytes(control_rows),
        "north-next-held.csv":csv_bytes(held),
        "north-next-existing.csv":csv_bytes(sorted(original, key=lambda r:r["address"])),
    }
    summary = dict(
        input_hashes=PINS, drawing_sha256=art_hash, drawings=drawings,
        baseline_ways=len(old), baseline_pairs=info["old_pairs"], base_receivers=len(base),
        added_ways=len(new), added_pairs=len(metrics), total_ways=len(submitted),
        total_pairs=len(rc.rows(raw)), crc32c=f"0x{sr.crc32c(raw[:-4]):08x}",
        packet_bytes=len(raw), structural_crossings=sum(r["edge"] == "1" and
                 r["category"] != "parking only" for r in cross),
        added_crossings=sum(r["edge"] == "1" for r in new),
        added_crossing_pairs=sum(r["proposed_records"] for r in new if r["edge"] == "1"),
        under_90_m2=sum(r["area_m2"] < 90 for r in new),
        house_tags=sum(r["building"] == "house" for r in new),
        remaining=Counter(r["reason"] for r in base if r["action"] == "hold"),
        recovered=Counter(r["roof_status"] for r in new), displacement=displacement,
        physical_checks=info, controls=len(control_rows),
        control_supported=sum(v["supported"] for v in control_rows),
        predicted_changed=sum(int(r["prior"] != r["predicted"]) for r in metrics),
        abs_delta_y_p50_p95_max=np.percentile(np.abs([r["delta_y"] for r in metrics]),
                                             [50,95,100]).tolist(),
        files={k:dict(bytes=len(v), sha256=digest(v)) for k,v in outputs.items()})
    outputs["north-next.json"] = (json.dumps(summary, sort_keys=True, indent=2, default=number)+"\n").encode()
    return outputs


def emit(folder, files, verify=False):
    """Never overwrite a differing file or write outputs to the source checkout."""
    if folder.is_symlink() or folder.resolve().is_relative_to(sr.east_mask.ROOT):
        raise ValueError("Private output directory required outside the checkout")
    pending = []
    for name, data in files.items():
        path = folder / name
        if path.is_symlink() or (path.exists() and path.read_bytes() != data):
            raise ValueError(f"Refusing to replace {name}")
        if not path.exists():
            pending.append((path, data))
    if verify and pending:
        raise ValueError("Missing candidate files")
    if pending:
        folder.mkdir(mode=0o700, parents=True, exist_ok=True)
        for path, data in pending:
            with path.open("xb") as f:
                f.write(data)
    for name, data in files.items():
        if (folder / name).read_bytes() != data:
            raise ValueError(f"Output mismatch {name}")

CANDIDATE = "4d67e7b578187fbc7492d2cbf158db9019b7dd1cf31676db81cf859341c23339"
MANIFEST = "76a257d15dedf1ecc8a9f53a1723f369940da1b78fb1115f7b4237fe11d71ae7"


def prepare(pbf, city, survey_dir, extra, ranges):
    inv = inventory(survey_dir, "north-final.csv")
    prior = inventory(survey_dir, "roof2/strip-roofs.csv")
    old = checked(city, "strip-roofs.bin").read_bytes()
    lots = checked(city, "north-lots.bin").read_bytes()
    grid = sr.surfaces(city)
    if sr.verify(old, grid) != 41323:
        raise ValueError("Expected the 1,041-roof recovery edition")
    data = json.loads(checked(survey_dir, "bld.json").read_bytes())
    catalog = {int(k):(v[0], sh.Polygon(v[1])) for k,v in data.items()}
    rings = {i:catalog[i][1] for i,r in inv.items() if r["category"] != "parking only"}
    auxiliary = [sr.Building(i, g, t) for i,(t, g) in catalog.items() if g.is_valid and "building" in t]
    art, drawings, art_hash = artwork()
    scene = sr.geometry(pbf)
    controls, lookup, table, eligible = receivers(scene, grid, inv, prior, art)
    # A deterministic subset of accepted ways tests repeatability only. No
    # measurement produced here can replace an old address or add to that way.
    checking = [i for i,r in inv.items() if r["status"] == OLD][::11]
    for i in checking:
        b = lookup[i]
        z = sr.rise(b)[0]
        table[i].update(area_m2=round(sh.transform(b.ring, sr.metric).area, 2),
                        rise=z, control=1)
        eligible[i] = sr.visible_centers(b, z, grid, scene[1], scene[2])[0]
    targets = {i:g for i,g in rings.items() if inv[i]["status"] == BASE or i in eligible
               or inv[i]["edge"] == "1"}
    taps, masks, fits = examine_laser(survey_dir, targets, table, eligible)
    naip = survey_dir/"naip"
    choices, proof = survey(naip, controls, lookup, table, masks, taps, eligible, fits, auxiliary)
    sweep = high_scan(extra, survey_dir, rings, table)
    probe = probe_data(extra)
    added, held, info, changes = current_check(city, probe, sweep, grid, table, inv, choices, old)
    raw, merged, submitted = assemble(grid, scene, art, inv, prior, table, added, old, lots)
    if hashlib.sha256(raw).hexdigest() != CANDIDATE:
        raise ValueError("New packet differs from the reviewed candidate")
    samples = projected_samples(probe, naip, table, added, eligible, fits, grid, masks,
                                controls, lookup, auxiliary)
    alt = alternative(ranges, rings)
    return reports(inv, table, prior, merged, submitted, choices, added, proof, samples,
                   checking, held, changes, info, raw, drawings, art_hash, alt)


def validate_files(folder):
    manifest = (folder/"north-next.json").read_bytes()
    if hashlib.sha256(manifest).hexdigest() != MANIFEST:
        raise ValueError("Unreviewed audit edition")
    for name, pin in json.loads(manifest)["files"].items():
        path = folder/name
        if path.is_symlink() or path.stat().st_size != pin["bytes"]:
            raise ValueError(f"Changed size or symlink {name}")
        with path.open("rb") as f:
            if hashlib.file_digest(f, "sha256").hexdigest() != pin["sha256"]:
                raise ValueError(f"Audit digest changed for {name}")
    return (folder/"strip-roofs.bin").read_bytes()


def verify(folder, city, extra):
    """Check private handoff against control files without redoing the survey."""
    raw = validate_files(folder)
    if hashlib.sha256(raw).hexdigest() != CANDIDATE:
        raise ValueError("Unexpected candidate packet")
    old = checked(city, "strip-roofs.bin").read_bytes()
    lots = checked(city, "north-lots.bin").read_bytes()
    grid = sr.surfaces(city)
    sr.verify(old, grid)
    rc.unchanged(old, raw)
    n = len(rc.rows(raw))
    if (struct.unpack_from("<4sIII", raw) != (b"SRF1", sr.STAMP, sr.NORTH_CRC, n)
            or len(raw) != 20+8*n or sr.crc32c(raw[:-4]) != int.from_bytes(raw[-4:], "little")):
        raise ValueError("Unexpected header or footer")
    pairs = rc.rows(raw)
    if (np.any(np.diff(pairs[:, 0].astype("i8")) <= 0) or np.any(pairs[:, 1] > 0xffffff)
            or np.intersect1d(pairs[:, 0], rc.rows(lots)[:, 0]).size):
        raise ValueError("Packet order, RGB or ground ownership conflict")
    extra_pairs = pairs[~np.isin(pairs[:, 0], rc.rows(old)[:, 0])]
    with (folder/"north-next-samples.csv").open(newline="") as f:
        samples = list(csv.DictReader(f))
    with (folder/"north-next.csv").open(newline="") as f:
        cross = list(csv.DictReader(f))
    new = {r["way"]:int(r["proposed_records"]) for r in cross if r["action"] == "add"}
    if (Counter(r["way"] for r in samples) != new or len(cross) != 1654
            or any(r["status"] != BASE for r in cross if r["action"] == "add")
            or not np.array_equal(extra_pairs, np.array(
                [[int(r["address"]), int(r["pigment"], 16)] for r in samples]))):
        raise ValueError("Candidate ledger mismatch")
    y, x = np.divmod(extra_pairs[:, 0].astype("i8"), 4224)
    y -= 1664
    x -= 867
    z = grid[y-sr.Y0, x-sr.X0].astype(int)
    probe = probe_data(extra)
    rows = probe[y+600, x+64]
    day = rows[:, :3].astype(int) @ [1, 256, 65536]
    expected, _ = repaired_day(city, np.column_stack((x, y)))
    if (not np.array_equal(expected, day) or np.any(rows[:, 8:12] != z[:, None])
            or np.any(rows[:, 12] != 15) or np.any(rows[:, 14] & (1 << rows[:, 15]))
            or np.any(probe[y+600+z//2, x+64, 13] != z)
            or np.any(probe[y+600+(z+1)//2, x+64, 13] != z)):
        raise ValueError("Installed address changed")
    checked(extra, "geo/north-paired.npy")
    print(f"Verified {len(new)} added ways, {len(extra_pairs)} added pairs, "
          f"{n} total pairs, CRC32C 0x{sr.crc32c(raw[:-4]):08x}")


def main():
    os.umask(0o077)
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("action", choices=("prepare", "compare", "verify"))
    for name in ("city", "extra", "out", "survey", "pbf", "ranges"):
        parser.add_argument("--"+name, type=Path, required=name in ("city", "extra", "out"))
    args = parser.parse_args()
    if args.action != "verify":
        if not (args.pbf and args.survey and args.ranges):
            parser.error("prepare and compare require --pbf, --survey and --ranges")
        if args.out.resolve() in (args.city.resolve(), args.survey.resolve(), args.extra.resolve()):
            parser.error("Use a separate private output directory")
        files = prepare(args.pbf, args.city, args.survey, args.extra, args.ranges)
        if hashlib.sha256(files["north-next.json"]).hexdigest() != MANIFEST:
            raise ValueError("Audit drift. No output written")
        emit(args.out, files, verify=args.action == "compare")
    verify(args.out, args.city, args.extra)


if __name__ == "__main__":
    main()
