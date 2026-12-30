#!/usr/bin/env python3
"""Fit the B23 cross sections used by latidal.blood, with disjoint validation strips.

Pass an external 3DEP cache directory. Add --fetch to populate missing EPT
nodes and --write to regenerate the measured Blood constants. See TIDAL-PROFILES.md.
"""
import argparse
import hashlib
import io
import json
import math
import re
from dataclasses import dataclass
from pathlib import Path
from urllib.request import urlopen

import laspy
import numpy as np
from pyproj import Transformer
from shapely import prepare, union_all
from shapely.geometry import Polygon, box

BASE = "https://s3-us-west-2.amazonaws.com/usgs-lidar-public/CA_LosAngeles_1_B23/"
META = "191c6f88cb080fae59863aeca00f9da6805e8547ba76c5e43eb8833d0ffc7bbb"
INVENTORY = "4c3661a824b8cf0b74192ebaebdaa657c6151444a54ca00167af467da1232a5e"
ROOT = Path(__file__).resolve().parents[2]
OUTPUT = ROOT / "src" / "latidaldata.blood"


@dataclass(frozen=True)
class Beach:
    name: str
    e: int
    n: int
    bearing: float
    radius: int
    limit: int

    def sections(self):
        if self.name == "SANTA":
            yield "SANTA_N", -self.limit, -60
            yield "SANTA_S", 60, self.limit
        else:
            yield self.name, -self.limit, self.limit


SITES = (
    Beach("SANTA", -23596, -4697, .769, 367, 340),
    Beach("VENICE", -22020, -6665, .600, 275, 260),
    Beach("MANHATTAN", -15960, -18644, .405, 270, 260),
    Beach("HERMOSA", -15064, -21120, .257, 217, 200),
    Beach("ROSIE", 9020, -33234, 1.102, 156, 120),
)


def points(folder, fetch):
    folder = folder.resolve()
    if folder == ROOT or ROOT in folder.parents:
        raise ValueError("Keep the 3DEP cache outside the source tree")
    folder.mkdir(parents=True, exist_ok=True)

    def raw(path):
        local = folder / Path(path).name
        if not local.exists() and fetch:
            with urlopen(BASE + path, timeout=30) as response:
                data = response.read(4_000_000)
            if not 0 < len(data) < 4_000_000:
                raise ValueError("Unexpected 3DEP node size")
            local.write_bytes(data)
        return local.read_bytes()

    meta = raw("ept.json")
    if hashlib.sha256(meta).hexdigest() != META:
        raise ValueError("Review changed EPT metadata")
    bounds = json.loads(meta)["bounds"]
    project = Transformer.from_crs(32611, 3857, always_xy=True)
    back = Transformer.from_crs(3857, 32611, always_xy=True)

    def window(site):
        cos, sin = math.cos(site.bearing), math.sin(site.bearing)
        return Polygon([project.transform(385288 + site.e + s*sin + u*cos,
                                          3768814 + site.n - s*cos + u*sin)
                        for s in (-site.radius, site.radius)
                        for u in ((-67, 67) if s < 0 else (67, -67))])

    region = union_all([window(site) for site in SITES])
    prepare(region)
    nodes = {}

    def visit(key):
        for name, count in json.loads(raw(f"ept-hierarchy/{key}.json")).items():
            if not re.fullmatch(r"[0-9]{1,2}(-[0-9]{1,6}){3}", name):
                raise ValueError("Unknown EPT key")
            depth, i, j, k = map(int, name.split("-"))
            span = (bounds[3] - bounds[0]) / (2**depth)
            x, y, z = (bounds[m] + v*span for m, v in enumerate((i, j, k)))
            if z > 4 or z+span < 0 or not region.intersects(box(x, y, x+span, y+span)):
                continue
            if count == -1:
                if name == key:
                    raise ValueError("Recursive EPT key")
                visit(name)
            else:
                nodes[name] = count

    visit("0-0-0-0")
    if len(nodes) != 248 or sum(nodes.values()) != 8_017_105:
        raise ValueError("Review 3DEP hierarchy")
    manifest, blocks = {}, []
    for name, count in sorted(nodes.items()):
        data = raw(f"ept-data/{name}.laz")
        manifest[name] = [count, hashlib.sha256(data).hexdigest()]
        cloud = laspy.read(io.BytesIO(data), laz_backend=laspy.LazBackend.Lazrs)
        if len(cloud.points) != count:
            raise ValueError(f"Truncated 3DEP node {name}")
        z = np.asarray(cloud.z)
        keep = ((np.asarray(cloud.classification) == 2) & (np.asarray(cloud.withheld) == 0)
                & (z >= 0) & (z <= 4))
        x, y = back.transform(np.asarray(cloud.x)[keep], np.asarray(cloud.y)[keep])
        blocks.append(np.array([x - 385288, y - 3768814, z[keep]]))
    text = json.dumps(manifest, separators=(",", ":"), sort_keys=True)
    if hashlib.sha256(text.encode()).hexdigest() != INVENTORY:
        raise ValueError("Review 3DEP survey")
    return np.hstack(blocks)


def frame(xyz, site):
    x, y, z = xyz
    cos, sin = math.cos(site.bearing), math.sin(site.bearing)
    s = (x-site.e)*sin - (y-site.n)*cos
    u = (x-site.e)*cos + (y-site.n)*sin
    # NOAA 9410840 and 9410678 MHW above NAVD88, metres.
    rosie = site.name == "ROSIE"
    dz = z - (1.338 if rosie else 1.371)
    keep = (abs(s) < site.radius) & (abs(u) < 67) & (abs(dz) < .375)
    if rosie:  # The Belmont strip renderer takes easting as its independent variable.
        s, u = x-site.e, y-site.n
    return s[keep], u[keep], dz[keep]


def fit(s, u, dz, low, high):
    rows = []
    total = 0
    for station in range(low, high+1, 20):
        # Retain alongshore tilt as a nuisance term. The intercept is the
        # crossing at the centre of the strip, even where flight density varies.
        take = abs(s-station) < 7.5
        count = int(take.sum())
        if count < 200 or np.ptp(dz[take]) < .55:
            raise ValueError(f"Unsupported cross section at {station}")
        a = np.c_[np.ones(count), s[take]-station, dz[take]]
        coeff, _, rank, _ = np.linalg.lstsq(a, u[take], rcond=None)
        middle, _, run = coeff
        if rank != 3 or not 6 <= run <= 21.5 or np.std(a @ coeff - u[take])/run > .065:
            raise ValueError(f"Review scatter or slope at {station}")
        rows.append((round(middle*10), round(run*10)))
        total += count

    # No point within 2 m of the midpoint entered either neighbouring fit.
    errors = []
    for j, between in enumerate(range(low+10, high, 20)):
        take = abs(s-between) < 2
        if take.sum() < 25:
            raise ValueError(f"Missing independent check at {between}")
        f = (s[take]-between+10)/20
        offset, run = [(a+(b-a)*f)/10 for a, b in zip(rows[j], rows[j+1])]
        errors.extend(abs(u[take] - (offset + dz[take]*run)))
    p95 = np.percentile(errors, 95)
    if p95 > 1.5:
        raise ValueError("Review interpolation on held-out returns")
    print(f"{low:4d}..{high:3d}   {total:5d} fit, {len(errors):4d} held out, p95 {p95:.2f} m")
    return rows


def generate(xyz):
    out = ["namespace projector", "",
           "// USGS 3DEP LA B23 class 2. Every 20 m, inland crossing at mean high",
           "// water (dm) and horizontal run (dm per metre rise). Rosie uses northing.",
           "// Regenerate with tools/terrain/la_tidal_profiles.py. See docs/la/TIDAL-PROFILES.md."]
    for site in SITES:
        sample = frame(xyz, site)
        for name, low, high in site.sections():
            print(f"{name:10s}", end=" ")
            rows = fit(*sample, low, high)
            out.extend(["", f"const TIDAL_{name}:[(i16,i16);{len(rows)}]=["])
            for j in range(0, len(rows), 5):
                line = ",".join(f"({m},{r})" for m, r in rows[j:j+5])
                out.append("    " + line + ("," if j+5 < len(rows) else ""))
            out.append("]")
    return "\n".join(out) + "\n"


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("cache", type=Path)
    parser.add_argument("--fetch", action="store_true")
    parser.add_argument("--write", action="store_true")
    args = parser.parse_args()
    text = generate(points(args.cache, args.fetch))
    if args.write:
        OUTPUT.write_text(text)
    elif text != OUTPUT.read_text():
        raise SystemExit("Shoreline mismatch")


if __name__ == "__main__":
    main()
