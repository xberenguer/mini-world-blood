"""Use each source building once. A tenant never supplies a roof or a whole sign."""

import argparse
import csv
import json
from collections import Counter, defaultdict
from pathlib import Path

import numpy as np
import shapely as sh
from scipy.spatial import cKDTree

from ..south_district.grid import world
from .layers import Layer, Survey, cells, city, paint, project
from .material import read, shape

TRADE = {"business", "facility", "distribution", "industrial", "shipping", "warehouse"}
SCOPES = {
    "direct_business",
    "tenant",
    "shared_tenant",
    "facility",
    "use_only",
    "label_only",
}
CATEGORIES = {
    "retail",
    "fast_food",
    "restaurant",
    "industrial",
    "office",
    "warehouse",
    "shipping",
    "distribution",
    "cafe",
    "bar",
    "pharmacy",
    "storage",
    "market",
    "grocery",
    "fuel",
    "bank",
    "auto",
    "convenience",
    "supermarket",
    "financial",
}
RESIDENTIAL = {
    "apartments",
    "house",
    "residential",
    "detached",
    "hotel",
    "hospital",
    "church",
    "office_tower",
    "dormitory",
    "school",
    "civic",
    "stadium",
    "parking",
    "garage",
    "garages",
    "university",
    "roof",
    "train_station",
    "cathedral",
    "hangar",
}
CHAINS = {
    "mcdonalds",
    "starbucks",
    "home_depot",
    "target",
    "walmart",
    "best_buy",
    "costco",
    "albertsons",
    "vons",
    "smiths",
    "trader_joes",
    "whole_foods_market",
    "winco_foods",
}
# Nine dated manual checks. 'clay' and 'slate' are roof materials, not
# brand guesses. Never color an entire gas station after a fuel supplier.
HIPS = {
    "r19124496": (3, (89, 104, 115)),
    "r19289091": (3, (82, 94, 106)),
    "w1245643510": (3, (196, 126, 82)),
    "r19060429": (4, (91, 107, 118)),
    "r19113799": (2, (185, 118, 74)),
}
FASCIA = {
    "r19251852": (161, 54, 41),
    "w1267646510": (209, 152, 47),
    "n4805261126": (44, 101, 75),
}


def rows(path):
    with path.open(newline="", encoding="utf-8") as f:
        return list(csv.DictReader(f))


def write(path, records):
    with path.open("w", newline="") as o:
        writer = csv.DictWriter(o, list(records[0]))
        writer.writeheader()
        writer.writerows(records)


def register(survey, x, y):
    h = survey.rise(x, y)
    a = h[(h > 0) & (h <= 30)]
    if not len(a):
        return 0
    return int(np.floor(np.median(a) + 0.5))


def finish(points, values):
    pairs = [
        (p, v)
        for p, v in zip(points, values, strict=True)
        if v and v[2] + v[3] + v[4] > 108 and (v[5] - v[2]) / (v[5] + v[2] + 1) < 0.17
    ]
    if len(pairs) < 4:
        return None
    samples = np.array([v[2:5] for p, v in pairs], float)
    # Reject vegetation and wholly shadowed or mixed groups, retain a
    # different tone for every registered wing. Isolated dark returns
    # inform texture only at their surveyed position, never a sun shadow.
    base = np.median(samples, axis=0)
    diff = np.max(np.abs(samples - base), axis=1)
    valid = diff < 45
    if np.mean(valid) < 0.48 or base.mean() < 61:
        return None
    base = np.median(samples[valid], axis=0)
    pts = np.column_stack(world(*np.array([p for p, v in pairs]).T))
    dates = sorted({v[0][-8:] for p, v in pairs})
    return base, pts, samples, ",".join(dates)


def temper(c):
    # Reduce aerial clipping and blue cast against the nearby warm neutral plate.
    return np.clip(np.asarray(c) * [0.81, 0.785, 0.77] + [31, 26, 24], 49, 231)


def hosts(q, target, survey, all_scans, summary, caps):
    from .roofs import measure, source

    links = defaultdict(list)
    for site in read(q / "brands/sites.json.gz"):
        if not site["building_id"] or site["scope"] not in SCOPES or site["lifecycle"]:
            continue
        if site["role"] not in TRADE and site["category"] not in {
            "warehouse",
            "shipping",
            "industrial",
            "distribution",
        }:
            continue
        if (
            site["category"] in CATEGORIES
            or site["brand_key"] in CHAINS
            or site["building"] in ("warehouse", "industrial", "retail", "commercial")
        ):
            links[site["building_id"]].append(site)
    for b in read(q / "brands/buildings.json.gz"):
        bid = b["building_id"]
        if not b["site_ids"]:
            continue
        candidates = links.get(bid, [])
        labels = sorted({s["brand_key"] for s in candidates if s["brand_key"]})
        rec = {
            "id": bid,
            "camera_x": b["camera_x"],
            "camera_y": b["camera_y"],
            "region": b["sheet"],
            "identity": "|".join(labels),
            "name": b["name"],
            "scope": "|".join(b["scopes"]),
            "day_rgb": "",
            "dates": "",
            "clusters": "",
            "rise": 0,
            "painted": 0,
            "reason": "",
        }
        summary.append(rec)
        if not candidates or b["building"] in RESIDENTIAL:
            rec["reason"] = "non-commercial or contextual only"
            continue
        if bid not in all_scans:
            rec["reason"] = "no unobstructed samples"
            continue
        result = finish(*all_scans[bid])
        if not result:
            rec["reason"] = "inconclusive material"
            continue
        base, pts, samples, rec["dates"] = result
        outline = shape(b)
        geom = project(outline)
        if geom.is_empty or geom.area < 1 or geom.area > 22000:
            rec["reason"] = "scale or shared facility"
            continue
        x, y, a = cells(geom)
        rise = register(survey, x, y)
        if rise < 1 or rise > 12:
            rec["reason"] = "no registered low roof"
            continue
        rec["rise"] = rise
        raw_color = temper(base) * 0.967
        rec["day_rgb"] = "".join(f"{round(v):02x}" for v in raw_color)
        # RFS1 stores the actual four receiver heights, including step
        # backs, skylights and voids. The outer survey has a separate
        # building bit. Keep a tight plan intersection on the two MWLW sheets.
        py = y - round(rise / 2)
        face = survey.faces(x, py)
        towns = city(x, py)
        keep = np.where(
            towns,
            np.where(
                x >= -867,
                ((face > 0) & (face < 250)).sum(axis=1) >= 2,
                (survey.rise(x, y) > 0) & (a >= 3),
            ),
            survey.kind(x, py) == 3,
        )
        if np.sum(keep) < max(2, len(x) * 0.24):
            rec["reason"] = "roof mismatch"
            continue
        # Reflect the measured material. Small rooftop fittings are
        # suggested only near actual local departures from its median.
        xy = np.column_stack((x, y))
        distance, idx = cKDTree(pts).query(xy, k=1)
        relief = np.clip((samples[idx] - base).mean(axis=1), -57, 28) * np.maximum(
            0, 1 - distance / 1.17
        )
        rim = (
            (~sh.contains_xy(geom, x - 0.76, y))
            | (~sh.contains_xy(geom, x, y + 0.76))
            | (~sh.contains_xy(geom, x + 0.76, y))
            | (~sh.contains_xy(geom, x, y - 0.76))
        )
        edge = -19
        local = source(caps, bid, outline)
        if local:
            extra = measure(outline, *local, x, y)
            if extra:
                rec["clusters"], relief, edge = extra
        tone = relief + np.where(rim, edge, 0)
        # Keep the original receiver contrast, including the fine roof
        # texture. Store a bounded offset from the local palette midpoint.
        delta = np.clip((raw_color - [191, 177, 166]) * 0.38, -26, 14)
        if raw_color.min() > 192 and np.ptp(raw_color) < 25:
            # A bright membrane already in the palette has little
            # chroma to correct. Retain the base glyph thresholds.
            delta = np.zeros(3)
        d = 128 + delta + tone[:, None]
        c = np.where(keep, np.minimum(224, (((49 if local else 34) * a) + 12)), 0)
        c[np.all(np.abs(d - 128) < 0.5, axis=1)] = 0
        rec["painted"] = target.add(x, py, paint(d), 0, c, 128 + rise)
        rec["reason"] = "registered material"


def color_sample(measurement, fallback):
    if measurement.get("status") == "hold":
        return fallback
    key = "inset" if measurement.get("status") == "center-confirmed" else "sample"
    return (measurement.get(key) or [None])[0] or fallback


def canopies(q, inventory, target, survey, summary):
    colors = json.loads((q / "fuel-colors.json").read_text())
    pilot = {row["roof_osm"]: row for row in rows(inventory / "canopy_pilots.csv")}
    for row in rows(inventory / "canopies.csv"):
        site = row["station"]
        comp = site + "/" + row["component"]
        roof = row["roof_osm"]
        top = colors["components"].get(comp, {})
        details = colors["stations"][site]
        rec = {
            "id": site,
            "component": row["component"],
            "roof": roof,
            "name": details["name"],
            "camera_x": row["camera_x"],
            "camera_y": row["camera_y"],
            "day_rgb": "",
            "rise": 0,
            "painted": 0,
            "reason": "",
        }
        summary.append(rec)
        if site == "n4805261126":
            rec["reason"] = "Trop Stop independent pair"
            continue
        if (
            not top
            or top.get("roof") != roof
            or top.get("footprint_review")
            and site not in HIPS
        ):
            rec["reason"] = "verify footprint"
            continue
        g = sh.from_wkt(row["world_wkt"])
        x, y, a = cells(g)
        if len(x) < 4:
            rec["reason"] = "subpixel"
            continue
        rise = register(survey, x, y)
        observed = pilot.get(roof)
        if observed and observed["height_m"]:
            rise = round(float(observed["height_m"]) * 0.55)
        if rise > 9:
            rec["reason"] = "adjoining taller structure"
            continue
        if rise < 1:
            rec["reason"] = "no measured or registered height"
            continue
        rec["rise"] = rise
        special = HIPS.get(site)
        source = color_sample(top, None)
        if special and source is None:
            source = special[1]
        if site == "r19251852":
            source = (223, 219, 209)
        if site == "w1162174260":
            source = (148, 148, 147)
        if source is None:
            rec["reason"] = "color inconclusive"
            continue
        base = temper(source)
        rec["day_rgb"] = "".join(f"{round(v):02x}" for v in base)
        m = np.asarray(g.minimum_rotated_rectangle.exterior.coords)[:3]
        ends = m[1:] - m[:-1]
        w = ends[np.argmax(np.linalg.norm(ends, axis=1))]
        length = np.linalg.norm(w)
        t = ((x - g.centroid.x) * w[0] + (y - g.centroid.y) * w[1]) / length
        e = ~sh.contains_xy(g, x, y + 1)
        edge = (
            e
            | (~sh.contains_xy(g, x, y - 1))
            | (~sh.contains_xy(g, x + 1, y))
            | (~sh.contains_xy(g, x - 1, y))
        )
        h = 0.0
        if special:
            count = (
                special[0]
                if sum(1 for k in colors["components"] if k.startswith(site + "/")) == 1
                else 1
            )
            period = length / count
            h = (0.5 - np.abs((t / period + 0.5) % 1 - 0.5)) * 32 - 9
        elif site == "w1236459463":
            h = np.where(t % 2.7 < 0.66, -16, 5)
        day = base + (np.where(edge, -17, 2) + h)[:, None]
        if site in FASCIA:
            day[e] = FASCIA[site]
        night = day * [0.22, 0.23, 0.24] + [16, 15, 16]
        py = y - round(rise / 2)
        # The open underside occupies only the near lip. Preserve the
        # road, guard tiles and any separately mapped pump equipment.
        for d in range(1, max(2, round(rise / 2) + 1)):
            shade = (
                np.asarray([67, 60, 56])
                if d > 1
                else np.maximum(base * 0.37, [61, 59, 58])
            )
            target.add(
                x[e],
                py[e] + d,
                paint(shade),
                paint([129, 119, 99]) if d == 1 else paint([63, 59, 53]),
                a[e] * 49,
                0,
            )
        rec["painted"] = target.add(x, py, paint(day), paint(night), a * 61, rise)
        rec["reason"] = "measured canopy" if observed else "registered canopy"


def chargers(q, target, survey, summary, where="vegas"):
    components = rows(q / "refuel/components.csv")
    for row in rows(q / "refuel/stations.csv"):
        if row["city"] != where or row["kind"] != "charging_station":
            continue
        rec = {
            "id": row["station_id"],
            "name": row["name"],
            "camera_x": row["camera_x"],
            "camera_y": row["camera_y"],
            "painted": 0,
            "reason": "",
        }
        summary.append(rec)
        if (
            row["status"] != "mapped"
            or row["level"] not in ("", "0")
            or row["layer"] not in ("", "0")
            or row["covered"] == "yes"
        ):
            rec["reason"] = "access or deck review"
            continue
        children = [
            p
            for p in components
            if p["city"] == where
            and p["station_id"] == row["station_id"]
            and p["kind"] == "charge_point"
        ]
        if not children and row["geometry"] != "point":
            rec["reason"] = "area without verified pedestal coordinates"
            continue
        for p in children or [row]:
            x = np.array([round(float(p["world_x"]))])
            y = np.array([round(float(p["world_y"]))])
            if (
                survey.rise(x, y)[0]
                or survey.faces(x, y).any()
                or survey.kind(x, y)[0] in (2, 3)
            ):
                rec["reason"] = "occluded or pavement conflict"
                continue
            # A point describes a site, not a count of plugs. At native
            # scale the enclosure is a fraction of a single sample.
            rec["painted"] += target.add(x, y, 0xB4B6AC, 0x555655, 162, 0)
            rec["reason"] = "station point" if not children else "mapped equipment"


def run(q, inventory, base, out, output, extras, shore=None):
    survey = Survey(base)
    layer = Layer()
    if shore is not None:
        print("Lake Las Vegas", layer.read(shore, 255))
    for path in extras:
        print("context", path.name, layer.read(path, 211))
    scans = {}
    for file in sorted((q / "looks").glob("scan-*.json.gz")):
        batch = read(file)
        assert scans.keys().isdisjoint(batch)
        scans.update(batch)
    output.mkdir(parents=True, exist_ok=True)
    for name, source in [
        (
            "hosts",
            lambda a: hosts(q, layer, survey, scans, a, output.parent / "housetops"),
        ),
        ("canopies", lambda a: canopies(q, inventory, layer, survey, a)),
        ("charge", lambda a: chargers(q, layer, survey, a)),
    ]:
        audit = []
        source(audit)
        write(output / (name + ".csv"), audit)
        print(name, len(audit), Counter(t["reason"] for t in audit), flush=True)
    from .ikea import install

    print("6500 IKEA Way", install(q, layer, survey, output.parent / "housetops"))
    from . import pylons

    print("signs", pylons.install(layer))
    print(layer.finish(out))


if __name__ == "__main__":
    p = argparse.ArgumentParser(description=__doc__)
    for name in ("evidence", "inventory", "survey", "destination", "audit"):
        p.add_argument(name, type=Path)
    p.add_argument("--context", action="append", type=Path, default=[])
    p.add_argument("--shore", type=Path, help="Lake Las Vegas terrain.tsv")
    a = p.parse_args()
    run(a.evidence, a.inventory, a.survey, a.destination, a.audit, a.context, a.shore)
