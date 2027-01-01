"""Sparse daylight-only turf on surveyed baseball/softball pitches.

© OpenStreetMap contributors (ODbL), Overture Buildings and USDA NAIP 2024.
Use the gridyards root. Optional westblocks/ holds the pinned finer panels.
"""

import gzip
import hashlib
import json
from collections import Counter, defaultdict
from pathlib import Path
from types import SimpleNamespace

import numpy as np
import rasterio
import shapely as sh

from tools.terrain.premises import ballfields, districts, fieldnotes, layers, yardlinks
from tools.terrain.premises import districtsurvey as ds
from tools.terrain.premises import gridyards as gy
from tools.terrain.premises.freight import _finish
from tools.terrain.premises.spectrum import spectrum
from tools.terrain.premises.stallion import _lots

SPORT = {"baseball", "softball"}
MOJAVE = {134611556, 134611570}  # within school w130771388, separate survey
# Existing custom field geometry, seasonal registrations and reviewed VPR1 art.
PROTECTED = set().union(
    *ballfields.FIELDS.values(),
    {
        64128582,
        238463154,
        464455358,
        464455359,
        493959451,  # west parks
        991821557,
        *range(1103703067, 1103703071),
        *range(468563729, 468563733),
        484155312,  # growingpitches
        238471943,
        238471944,
        238471955,
        27737740,
        27737742,
        27737744,
        27737749,
        27737759,
        27737763,
        27737766,
        27737772,  # Sunset
        1087634372,
        1013396328,
        1180138304,
        134611542,
        134611563,
        134611577,
        1064917315,
        1064917322,
        134658206,
        134658219,  # school registrations
        228889695,
        549851676,
        691484487,  # UNLV and Las Vegas Ballpark
    },
)


def _inventory(folder, specs):
    # The 180 m collars contain repeats of complete ways. Keep one copy and
    # choose a clip with room for all guards, even across a 2 km core seam.
    ways, owners = {}, {}
    for name, spec in sorted(specs.items()):
        gy._origin(name, spec)
        box = sh.box(*spec["bounds"]).buffer(-20)
        sha = hashlib.sha256()
        with gzip.open(folder / (name + "-osm.jsonl.gz")) as stream:
            for line in stream:
                sha.update(line)
                if b"baseball" not in line and b"softball" not in line:
                    continue
                key, version, tags, pts = json.loads(line)
                if SPORT.isdisjoint(tags.get("sport", "").split(";")):
                    continue
                if len(pts) < 4 or pts[0] != pts[-1]:
                    raise ValueError(f"Open field in pinned survey {key}")
                entry = version, tags, sh.Polygon(pts)
                if ways.setdefault(key, entry) != entry:
                    raise ValueError(f"Conflicting field {key}")
                if box.contains(entry[2]):
                    owners.setdefault(key, name)
        if sha.hexdigest() != spec["osm"]:
            raise ValueError(f"Different grid geometry {name}")
    return ways, owners


def _skip(key, tags, g):
    if tags.get("leisure") != "pitch" or tags["sport"] not in SPORT:
        return "not_single_pitch"
    if key in MOJAVE:
        return "mojave"
    if key in PROTECTED:
        return "reserved"
    if tags.get("surface", "grass") != "grass" or tags.get("covered", "no") != "no":
        return "surface"
    if not g.is_valid or not 1200 <= g.area <= 18000 or g.length > 900:
        return "outline"
    return None


def _fine(root, westblocks=None):
    panels = [(root / "older", ds.panels(root / "older"))]
    west = root / "westblocks" if westblocks is None else Path(westblocks)
    if westblocks is not None or west.exists():
        if not west.is_dir():
            raise ValueError("Missing westblocks survey")
        ds.checked(Path(gy.westblocks.__file__).with_suffix(".txt"), gy.WEST)
        panels.append((west, gy.westblocks.sheets()[0]))
    fine = []
    for folder, specs in panels:
        for name, spec in specs.items():
            x, y, w, h, step = spec["region"]
            # Prevent spectrum's edge clamping from supplying any observation.
            box = sh.box(x + 4, y + 4, x + w * step - 4, y + h * step - 4)
            fine.append((folder, name, spec, box))
    return sorted(fine, key=lambda r: (r[2]["region"][4], r[1]))


def _sample(x, y, fine, imagery):
    e, n = ds.utm(x, y)
    out = np.zeros((9, len(x)), "i2")
    used = np.zeros(len(x), bool)
    for folder, name, spec, extent in fine:
        i = ~used & sh.contains_xy(extent, e, n)
        if i.any():
            geo = SimpleNamespace(x=x[i], y=y[i], e=e[i], n=n[i], name=name, spec=spec)
            out[:, i] = spectrum(geo, folder)
            used |= i
    i = ~used
    if i.any():
        geo = SimpleNamespace(x=x[i], y=y[i], e=e[i], n=n[i])
        out[:, i] = gy._measure(geo, imagery)
    return out, used


def _guards(folder, name, spec, plans):
    # Work in projected receiver units, like districtsurvey.Geometry.layout.
    extent = sh.union_all([p.envelope for p in plans.values()]).buffer(18)
    sh.prepare(extent)
    shapes = []
    for key, _, tags, pts in ds.read(folder, name + "-osm", spec["osm"]):
        if key in plans:
            continue
        if "highway" in tags or "railway" in tags:
            geom = sh.LineString(pts)
            margin = ds.pavement(tags) + 0.35
        elif (
            len(pts) >= 4
            and pts[0] == pts[-1]
            and (
                "building" in tags
                or "building:part" in tags
                or "area:highway" in tags
                or tags.get("amenity") == "parking"
                or "water" in tags
                or tags.get("leisure")
                in ("pitch", "track", "swimming_pool", "playground")
            )
        ):
            geom = sh.Polygon(pts)
            margin = 0.65
        elif "barrier" in tags:
            geom, margin = sh.LineString(pts), 0.65
        else:
            continue
        if extent.intersects(geom):
            shapes.append(layers.project(sh.make_valid(geom)).buffer(margin))
    for _, _, _, wkb in ds.read(folder, name + "-overture", spec["overture"]):
        geom = sh.from_wkb(wkb)
        if extent.intersects(geom):
            shapes.append(layers.project(sh.make_valid(geom)).buffer(0.7))
    guard = sh.union_all(shapes)
    sh.prepare(guard)
    return guard


def _city_rgb(survey, x, y):
    """Read registered substrate at pitch samples only. Never select sites by RGB."""
    base = Path(survey.sun.filename).parent
    out = np.zeros((len(x), 3), "u1")
    east = (x >= -867) & ((x >= 3357) | (y >= 1536))
    north = ~east & (x >= -867) & ((x < -99) | (y < 0))
    south = ~east & (x >= -99) & (y >= 0)
    for mask, stem, magic, header, stride in (
        (north, "north", b"MWLN", (2, 4224, 1664, 768, 1536, layers.STAMP), 4),
        (south, "south", b"MWLV", (1, 3456, 1536, layers.STAMP), 4),
        (east, "valley", b"MWLE", (2, 1536, 3200, 5760, 1664, layers.STAMP), 3),
    ):
        if not mask.any():
            continue
        raw = np.memmap(base / (stem + ".bin"), "u1", "r")
        if (
            bytes(raw[:4]) != magic
            or tuple(raw[4 : 4 + 4 * len(header)].view("<u4")) != header
        ):
            raise ValueError(f"Unexpected {stem} registration")
        u, v = x[mask], y[mask]
        if stem == "north":
            i = np.where(v < 0, (v + 1664) * 4224, 1664 * 4224 + v * 768) + u + 867
        elif stem == "south":
            i = v * 3456 + u + 99
        else:
            i = np.where(
                v < 1536,
                (v + 1664) * 1536 + u - 3357,
                1536 * 3200 + (v - 1536) * 5760 + u + 867,
            )
        out[mask] = raw[32 + stride * i[:, None] + [2, 1, 0]]
    for data, left in zip(survey.west, (-3555, -6243), strict=True):
        mask = (x >= left) & (x < left + 2688)
        if not mask.any():
            continue
        if bytes(data[:4]) != b"MWLW" or tuple(data[4:28].view("<u4")) != (
            2,
            2688,
            4864,
            -left,
            1664,
            layers.STAMP,
        ):
            raise ValueError("Unexpected west registration")
        i = (y[mask] + 1664) * 2688 + x[mask] - left
        out[mask] = data[32 + 3 * i[:, None] + [2, 1, 0]]
    return out


def _stock(rgb, rim=False):
    r, g, b = rgb.astype("i2").T
    if rim:
        # BSN1 compresses day colours to a 1024-entry palette.
        return (
            (g - r >= 35) & (g - r <= 48) & (g - b >= 73) & (g - b <= 84) & (g >= 109)
        )
    return ((g - r == 41) | (g - r == 42)) & (g - b == 79)


def _open(survey, runs, x, y):
    a, b = int(x.min()), int(y.min())
    win = SimpleNamespace(
        origin=(a, b), shape=(int(np.ptp(y)) + 15, int(np.ptp(x)) + 1)
    )
    keys = yardlinks._window(runs, win)
    ok = (survey.rise(x, y) == 0) & ~districts.taken(keys, x, y)
    core = layers.city(x, y)
    if core.any():
        u, v = x[core], y[core]
        ok[core] &= fieldnotes._city_free(survey, u, v) & _stock(
            _city_rgb(survey, u, v)
        )
    if (~core).any():
        kind, rgb = _finish(survey, x[~core], y[~core])
        ok[~core] &= np.isin(kind, (1, 4)) & _stock(rgb, rim=True)
    roof, base = _lots(survey, win, np.zeros(win.shape, "u1"))
    return ok & ~((roof != 0) | base)[y - b, x - a]


def _grass(band):
    # Nine field-local samples. A warm or water vote vetoes the entire cell.
    # Never copy brightness, shade, warning tracks, bases or foul lines.
    r, g, b, ir, live, water, grey, warm, clear = band.astype("i4")
    return (
        (live >= 7)
        & (clear >= 8)
        & (water == 0)
        & (warm == 0)
        & (grey == 0)
        & (g > r)
        & (g > b + 5)
        & (100 * (ir - r) > 26 * (ir + r))
    )


def _broad(x, y, ok):
    # Discard small isolated islands, including turf surrounded by infield clay.
    i, j = x - x.min(), y - y.min()
    m = np.zeros((j.max() + 1, i.max() + 1), bool)
    m[j, i] = ok
    return districts.group(m, max(32, (len(x) * 12 + 99) // 100))[j, i]


def _tile(root, name, spec, plans, fine, imagery, survey, runs, staged, report):
    guards = _guards(root / "gridvectors", name, spec, plans)
    coords = {}
    for key, geom in plans.items():
        x, y, taps = layers.cells(layers.project(geom))
        whole = taps == 4
        if not whole.any():
            report[key]["status"] = "outline"
            continue
        coords[key] = (x[whole], y[whole])
    if not coords:
        return
    x, y = np.concatenate(list(coords.values()), axis=1)
    bands, detailed = _sample(x, y, fine, imagery)
    offset = 0
    for key, (x, y) in coords.items():
        row = report[key]
        sl = slice(offset, offset + len(x))
        offset = sl.stop
        band = bands[:, sl]
        row["samples"] = len(x)
        row["supported"] = int(np.count_nonzero(band[3]))
        row["fine"] = int(detailed[sl].sum())
        if row["supported"] != len(x):
            row["status"] = "short_aerial"
            continue
        turf = _broad(x, y, _grass(band))
        if not turf.any():
            row["status"] = "weak_turf"
            continue
        free = _open(survey, runs, x, y) & ~sh.intersects_xy(guards, x, y)
        keep = _broad(x, y, turf & free)
        if not keep.any():
            row["status"] = "protected_base"
            continue
        # One restrained material per field. Relative NIR response decides
        # the family, with no local aerial brightness or solar direction.
        r, ir = band[[0, 3]][:, turf].astype("i4")
        strong = np.median((ir - r) / (ir + r)) >= 0.45
        tone = (82, 111, 65) if strong else (99, 116, 73)
        u, v = x[keep], y[keep]
        rgb = np.array(tone) + np.rint(districts.grain(u, v)[:, None] / 3)
        count = staged.add(u, v, layers.paint(rgb), 0, 189, 0)
        city = int(layers.city(u, v).sum())
        row.update(
            status="corrected",
            city=city,
            rim=count - city,
            total=count,
            detailed=int(detailed[sl][keep].sum()),
        )


def _publish(layer, staged):
    for before, extra in zip(layer.parts, staged.parts, strict=True):
        if sum(map(len, before)) + sum(map(len, extra)) > gy.LIMIT:
            raise ValueError("Diamond grass exceeds the gridyards plate budget")
        if extra:
            keys = np.concatenate([part["key"] for part in extra])
            if len(np.unique(keys)) != len(keys):
                raise ValueError("Overlapping diamond corrections")
    for before, extra in zip(layer.parts, staged.parts, strict=True):
        before.extend(extra)


def add(layer, survey, root, *, westblocks=None):
    """Append only new VPR1 ground addresses after earlier detailed passes."""
    root = Path(root)
    for path, sha in gy.PINS.items():
        ds.checked(root / path, sha)
    specs = json.loads((root / "gridvectors/manifest.json").read_bytes())
    ways, owners = _inventory(root / "gridvectors", specs)
    if len(specs) != 401 or len(ways) != 372 or not MOJAVE <= ways.keys():
        raise ValueError("Recheck the diamond inventory")
    fine = _fine(root, westblocks)
    imagery = gy._sources(root)
    cover = sh.union_all([p[3] for p in fine] + [p[2] for p in imagery])
    sh.prepare(cover)
    report, tiles = {}, defaultdict(dict)
    for key, (_, tags, g) in sorted(ways.items()):
        reason = _skip(key, tags, g)
        if not reason and key not in owners:
            reason = "edge"
        if not reason and not cover.intersects(g):
            reason = "no_aerial"
        if not reason:
            tiles[owners[key]][key] = g
        report[key] = {"sport": tags["sport"], "status": reason}
    staged = layers.Layer()
    runs = yardlinks._index(layer)
    with rasterio.Env(GDAL_CACHEMAX=8 * 1024**2, GDAL_NUM_THREADS="1"):
        for name, plans in sorted(tiles.items()):
            _tile(
                root,
                name,
                specs[name],
                plans,
                fine,
                imagery,
                survey,
                runs,
                staged,
                report,
            )
    counts = Counter(r["status"] for r in report.values())
    city, rim = [sum(map(len, group)) for group in staged.parts]
    active = {owners[k] for k, row in report.items() if row["status"] == "corrected"}
    _publish(layer, staged)
    return {
        "status": dict(counts),
        "sections": len(specs),
        "active_sections": len(active),
        "single_pitches": len(ways) - counts["not_single_pitch"],
        "unresolved": sum(
            counts[s]
            for s in (
                "outline",
                "edge",
                "no_aerial",
                "short_aerial",
                "weak_turf",
                "protected_base",
            )
        ),
        "city": city,
        "rim": rim,
        "total": city + rim,
        "ways": report,
    }
