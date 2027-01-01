"""Build per-site measurements of contrast, edge trim and equipment groups.

Run only for opted-in private surveys. The ortho and the timestamp stay in
the review directory. The exporter uses only ground-projected measurements.
"""

import argparse
import hashlib
import math
import os
import time
from collections import Counter
from io import BytesIO
from pathlib import Path
from urllib.request import Request, urlopen

import numpy as np
import shapely as sh
from PIL import Image
from scipy import ndimage as nd

from ..east_naip import url
from ..south_district.grid import utm
from .stores import CHAINS, read, rows, shape

STEP = 0.75


def spec(g, raster):
    a, b, c, d = g.bounds
    u, v = math.floor(a) - 3, math.floor(b) - 3
    return (
        int(raster),
        u,
        v,
        math.ceil((c + 3 - u) / STEP),
        math.ceil((d + 3 - v) / STEP),
    )


def targets(q, audit):
    scans = {}
    for file in sorted((q / "looks").glob("scan-*.gz")):
        scans.update(read(file))
    menu = {b["id"]: b for b in rows(audit / "hosts.csv")}
    priority = {
        x["building_id"]
        for x in read(q / "brands/sites.json.gz")
        if x["brand_key"] in CHAINS and x["role"] == "business"
    }

    def rank(b):
        m = menu[b["building_id"]]
        return (b["building_id"] not in priority, -int(m["painted"]), b["building_id"])

    for b in sorted(
        (b for b in read(q / "brands/buildings.json.gz") if b["building_id"] in menu),
        key=rank,
    ):
        tag = b["building_id"]
        if not int(menu[tag]["painted"]) and tag not in priority:
            continue
        if tag not in scans:
            continue
        counts = Counter(r[1] for r in scans[tag][1] if r is not None)
        if not counts:
            continue
        key = spec(shape(b), counts.most_common(1)[0][0])
        if max(key[3:]) > 800:
            continue
        yield tag, key


def measure(g, key, rgb, x, y):
    # Use a local median for each independently measured roof. Count
    # short bright and dark fixtures as small *objects*, not pixels to
    # texture-map. Do not copy long gradients or lighting direction.
    _, e, n, w, h = key
    luma = rgb.astype("f") @ np.array([0.25, 0.60, 0.15], dtype="f")
    yy, xx = np.indices((h, w))
    inc = sh.contains_xy(g, e + (xx + 0.5) * STEP, n + (h - yy - 0.5) * STEP) & (
        luma > 45
    )
    inset = nd.distance_transform_edt(inc)
    center = inset > 2.4
    if center.sum() < 25:
        return None
    median = float(np.median(luma[center]))
    strength = max(18, min(35, 0.15 * median))
    if median < 75:
        return None
    mask = (np.abs(luma - median) > strength) & center
    label, _count = nd.label(
        nd.binary_opening(mask, structure=nd.generate_binary_structure(2, 1))
    )
    ink = np.zeros((h, w), dtype="f")
    groups = 0
    # Accept compact clusters only. A fitted rectangle depicts an
    # equipment bank or a raised cap without painting a fixed shadow.
    for i, (v, u) in enumerate(nd.find_objects(label), 1):
        group = label[v, u] == i
        a = group.sum()
        height, width = group.shape
        if not 5 <= a <= 290 or a < height * width * 0.28 or max(height, width) > 36:
            continue
        if a > int(inc.sum() * 0.18):
            continue
        delta = float(np.median(luma[v, u][group])) - median
        cy, cx = nd.center_of_mass(group)
        rx = max(1.2, width * 0.44)
        ry = max(1.2, height * 0.44)
        a1 = max(0, int(v.start + cy - ry - 1))
        b1 = min(h, math.ceil(v.start + cy + ry + 1))
        a2 = max(0, int(u.start + cx - rx - 1))
        b2 = min(w, math.ceil(u.start + cx + rx + 1))
        t = ink[a1:b1, a2:b2]
        dist = np.maximum(
            abs(xx[a1:b1, a2:b2] - cx - u.start) / rx,
            abs(yy[a1:b1, a2:b2] - cy - v.start) / ry,
        )
        t[dist < 1.16] = -min(65, abs(delta) * 0.82)
        t[dist < 0.58] = -min(28, abs(delta) * 0.29) if delta < 0 else 16
        groups += 1
    blurred = nd.gaussian_filter(ink, 1.15)
    taps = []
    for a, b in ((-0.24, -0.24), (0.24, -0.24), (-0.24, 0.24), (0.24, 0.24)):
        east, north = utm(x + a, y + b)
        taps.append(
            nd.map_coordinates(
                blurred,
                [h - (north - n) / STEP - 0.5, (east - e) / STEP - 0.5],
                order=1,
            )
        )
    # Parapet luminance follows the entire inside boundary. Leave the
    # rest of the unbroken roof clear. No isolated random windows.
    lip = float(np.median(luma[(inset > 0) & (inset <= 2.4)])) - median
    return groups, np.mean(taps, axis=0), np.clip(lip, -41, -7)


def source(folder, tag, geom):
    path = folder / (tag + ".npz")
    if not path.exists():
        return None
    with np.load(path, allow_pickle=False) as a:
        arr = a["image"]
        key = tuple(a["key"])
        if tuple(spec(geom, key[0])) != key or arr.shape != (key[4], key[3], 3):
            return None
        return key, arr


def run(q, audit, folder, count, include=()):
    folder.mkdir(exist_ok=True)
    failures = 0
    files = (
        (tag, key) for tag, key in targets(q, audit) if not include or tag in include
    )
    for i, (tag, key) in enumerate(files):
        if i >= count:
            break
        path = folder / (tag + ".npz")
        if path.exists():
            continue
        if (
            os.statvfs(folder).f_bavail * os.statvfs(folder).f_frsize
            < 8700 * 1024 * 1024
        ):
            break
        req = Request(
            url(key, True, step=STEP),
            headers={"User-Agent": "MiniWorldTerrain/1.0 (roof measurements)"},
        )
        try:
            with urlopen(req, timeout=32) as f:
                raw = f.read(3 << 20)
            with Image.open(BytesIO(raw)) as im:
                if im.size != key[3:]:
                    raise ValueError("image size")
                pixels = np.asarray(im.convert("RGB"))
                if not np.any(pixels):
                    raise ValueError("empty")
                with path.with_suffix(".part").open("wb") as out:
                    np.savez_compressed(
                        out, image=pixels, key=key, sha=hashlib.sha256(raw).hexdigest()
                    )
                path.with_suffix(".part").replace(path)
                print(i, tag, *key, flush=True)
            failures = 0
        except (ValueError, OSError) as exc:
            print("hold", tag, str(exc), flush=True)
            failures += 1
            if failures >= 4:
                break
            time.sleep(3)
        time.sleep(0.92)


if __name__ == "__main__":
    p = argparse.ArgumentParser(description=__doc__)
    for k in ("evidence", "audit", "out"):
        p.add_argument(k, type=Path)
    p.add_argument("--fetch", action="store_true", required=True)
    p.add_argument("--count", type=int, default=420)
    p.add_argument("--site", action="append", default=[])
    a = p.parse_args()
    run(a.evidence, a.audit, a.out, a.count, a.site)
