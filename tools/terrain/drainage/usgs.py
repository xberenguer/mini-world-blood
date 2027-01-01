"""Optional private USGS Wash archive. No network without --fetch or --refresh.

python -B -m tools.terrain.drainage.usgs DIRECTORY --fetch
python -B -m tools.terrain.drainage.usgs DIRECTORY [--edition SHA256 | --check | --refresh]

Only compare observations at a single gauge. Stage is relative to that gauge.
Never infer depth, inundation, connected county assets or a rating curve.
"""

import argparse
import csv
import gzip
import hashlib
import json
import math
import os
import sqlite3
import tempfile
from collections import defaultdict
from pathlib import Path

from ..brands.source import inside, world
from . import network
from . import usgs_fetch as u
from .usgs_fetch import require

MAX_AGE = (
    2 * 3600000
)  # Local freshness policy in ms. Always recheck against the consuming clock.
DB = "usgs.sqlite"
REPORT = "report.json"
LAYERS = "flowlines.geojson.gz"
SCHEMA = """
PRAGMA foreign_keys=ON;
PRAGMA journal_mode=OFF;
PRAGMA temp_store=MEMORY;
PRAGMA cache_size=-8192;
PRAGMA user_version=1;
CREATE TABLE snapshot(edition TEXT PRIMARY KEY,as_of_ms INTEGER,start_ms INTEGER,
                      end_ms INTEGER,max_age_ms INTEGER);
CREATE TABLE sources(page INTEGER PRIMARY KEY,collection TEXT,url TEXT,sha256 TEXT,
                     retrieved_ms INTEGER,published_time TEXT,rows INTEGER);
CREATE TABLE flowlines(comid INTEGER PRIMARY KEY,main INTEGER,main_order INTEGER UNIQUE,
                       length_m REAL,xy_utm_json TEXT,world_json TEXT,page INTEGER REFERENCES sources);
CREATE TABLE endpoint_matches(end_comid INTEGER REFERENCES flowlines,
                              start_comid INTEGER REFERENCES flowlines,
                              PRIMARY KEY(end_comid,start_comid)) WITHOUT ROWID;
CREATE TABLE sites(site TEXT PRIMARY KEY,name TEXT,site_type TEXT,huc TEXT,in_wash INTEGER,
                   lon REAL,lat REAL,utm_e REAL,utm_n REAL,world_x REAL,world_y REAL,
                   in_ridge INTEGER,position_accuracy TEXT,site_altitude_ft REAL,
                   vertical_datum TEXT,comid INTEGER REFERENCES flowlines,reachcode TEXT,
                   measure REAL,nldi_offset_m REAL,url TEXT);
CREATE TABLE series(series_id TEXT PRIMARY KEY,site TEXT REFERENCES sites,code TEXT,
                    unit TEXT,data_type TEXT,statistic_id TEXT,computation TEXT,
                    primary_label TEXT,begin_text TEXT,end_text TEXT,gap_interval TEXT,
                    page INTEGER REFERENCES sources);
CREATE TABLE readings(batch TEXT,series_id TEXT REFERENCES series,t_ms INTEGER,
                      raw_value TEXT,reported REAL,approval TEXT,flags TEXT,hold TEXT,
                      observation_id TEXT,last_modified TEXT,method TEXT,
                      page INTEGER REFERENCES sources,PRIMARY KEY(batch,series_id,t_ms))
                      WITHOUT ROWID;
CREATE UNIQUE INDEX single_latest ON readings(series_id) WHERE batch='latest';
CREATE TABLE gaps(series_id TEXT REFERENCES series,before_ms INTEGER,after_ms INTEGER,
                  cadence_ms INTEGER,PRIMARY KEY(series_id,before_ms)) WITHOUT ROWID;
CREATE VIEW samples AS
 SELECT r.*,s.site,s.code,s.unit,CASE WHEN hold='' THEN reported END AS value
 FROM readings r JOIN series s USING(series_id);
CREATE VIEW latest AS
 SELECT a.*,b.as_of_ms-t_ms AS age_ms,t_ms+b.max_age_ms AS expires_ms
 FROM samples a CROSS JOIN snapshot b WHERE batch='latest';
CREATE VIEW stations AS
 SELECT s.*,count(*) AS catalog_rows,sum(data_type='Continuous values') AS continuous,
        (SELECT count(*) FROM latest l WHERE l.site=s.site AND l.hold='') AS fresh
 FROM sites s JOIN series USING(site) GROUP BY s.site;
"""


def paired(name, source, predicate, extra=""):
    # Keep unmatched timestamps. NULLs distinguish no sample, held samples and actual zero.
    return f"""CREATE VIEW {name} AS SELECT site,t_ms,
      max(CASE code WHEN '00065' THEN value END) AS stage_ft,
      max(CASE code WHEN '00060' THEN value END) AS flow_cfs,
      max(CASE code WHEN '00065' THEN reported END) AS reported_ft,
      max(CASE code WHEN '00060' THEN reported END) AS reported_cfs,
      max(CASE code WHEN '00065' THEN approval END) AS stage_approval,
      max(CASE code WHEN '00060' THEN approval END) AS flow_approval,
      max(CASE code WHEN '00065' THEN hold END) AS stage_hold,
      max(CASE code WHEN '00060' THEN hold END) AS flow_hold{extra}
      FROM {source} WHERE {predicate} GROUP BY site,t_ms;"""


def compact(x):
    return json.dumps(x, separators=(",", ":"), allow_nan=False)


def coordinates(f, kind):
    geo = f["geometry"]
    require(geo["type"] == kind, "wrong geometry")
    xy = geo["coordinates"]
    points = [xy] if kind == "Point" else xy
    require(
        len(points) >= (1 if kind == "Point" else 2)
        and all(-117 < lon < -114 and 35 < lat < 38 for lon, lat in points),
        "invalid regional coordinates",
    )
    return xy


def xy(project, lon, lat):
    return [round(x, 3) for x in project(lon, lat)]


def river(db, folder, ed, out, project):
    from shapely.geometry import LineString

    main = {f["id"]: f for _, f in u.rows(folder, ed, "main")}
    rank = {k: i for i, k in enumerate(main)}
    reaches, lines, starts = {}, {}, defaultdict(list)
    for page, f in u.rows(folder, ed, "tributaries"):
        key = f["properties"]["nhdplus_comid"]
        require(f["id"] == key and key not in reaches, "non-unique flowline")
        require(key not in main or main[key] == f, "mainline geometry mismatch")
        path = coordinates(f, "LineString")
        starts[tuple(path[0])].append(key)
        pts = [xy(project, *pt) for pt in path]
        lines[key] = LineString(pts)
        db.execute(
            "INSERT INTO flowlines VALUES(?,?,?,?,?,?,?)",
            (
                key,
                int(key in main),
                rank.get(key),
                round(lines[key].length, 3),
                compact(pts),
                compact([xy(world, *pt) for pt in path]),
                page["number"],
            ),
        )
        f["properties"]["main"] = key in main
        f["properties"]["main_order"] = rank.get(key)
        reaches[key] = f
    require(main and main.keys() <= reaches.keys(), "incomplete NLDI mainline")
    # Pure geometric incidence in the source precision, no tolerance or routing decisions.
    chain = list(main)
    for key, f in reaches.items():
        ends = starts[tuple(f["geometry"]["coordinates"][-1])]
        if rank.get(key):
            require(chain[rank[key] - 1] in ends, "mainline order changed")
        db.executemany(
            "INSERT INTO endpoint_matches VALUES(?,?)",
            ((key, k) for k in ends if k != key),
        )
    links = {}
    for _, f in u.rows(folder, ed, "index"):
        p = f["properties"]
        key = p["identifier"]
        require(
            p["source"] == "nwissite"
            and key == f["id"]
            and key not in links
            and p["comid"] in reaches,
            "ambiguous NLDI link",
        )
        links[key] = p["comid"], p["reachcode"], p["measure"]
    require(links[u.OUTLET][0] == chain[0], "unexpected outlet")
    data = {
        "type": "FeatureCollection",
        "features": [reaches[k] for k in sorted(reaches)],
    }
    (out / LAYERS).write_bytes(gzip.compress(compact(data).encode(), mtime=0))
    return links, lines


def catalog(db, folder, ed, project, links, lines):
    from shapely.geometry import Point

    series, sites, continuous = {}, {}, {}
    for group in ("watershed", "valley"):
        for page, f in u.rows(folder, ed, group):
            p = f["properties"]
            k, site, code = p["id"], p["monitoring_location_id"], p["parameter_code"]
            require(
                k == f["id"] and p["agency_code"] == "USGS" and code in u.CODES,
                "unexpected series",
            )
            if k in series:
                require(f == series[k], "conflicting metadata across queries")
                continue
            lon, lat = coordinates(f, "Point")
            huc = p["hydrologic_unit_code"] or ""
            in_wash = huc.startswith(u.HUC)
            require(group != "watershed" or in_wash, "wrong watershed")
            wx, wy = world(lon, lat)
            point = xy(project, lon, lat)
            link = links.get(site, (None, None, None))
            offset = (
                round(lines[link[0]].distance(Point(point)), 2)
                if link[0] is not None
                else None
            )
            row = (
                site,
                p["monitoring_location_name"],
                p["site_type_code"],
                huc,
                in_wash,
                lon,
                lat,
                *point,
                wx,
                wy,
                inside(wx, wy),
                p["horizontal_positional_accuracy"],
                p["altitude"],
                p["vertical_datum"],
                *link,
                offset,
                "https://waterdata.usgs.gov/monitoring-location/" + site + "/",
            )
            if site not in sites:
                db.execute(
                    "INSERT INTO sites VALUES(?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?)",
                    row,
                )
                sites[site] = row
            require(sites[site] == row, "station metadata conflict")
            if p["data_type"] == "Continuous values":
                require(
                    p["unit_of_measure"] == u.CODES[code]
                    and p["statistic_id"] == "00011"
                    and p["primary"] == "Primary"
                    and p["computation_identifier"] == "Instantaneous"
                    and (site, code) not in continuous,
                    "review changed continuous series",
                )
                continuous[site, code] = k
            db.execute(
                "INSERT INTO series VALUES(?,?,?,?,?,?,?,?,?,?,?,?)",
                (
                    k,
                    site,
                    code,
                    p["unit_of_measure"],
                    p["data_type"],
                    p["statistic_id"],
                    p["computation_identifier"],
                    p["primary"],
                    p["begin"],
                    p["end"],
                    p["data_gap_interval"],
                    page["number"],
                ),
            )
            series[k] = f
    require(u.OUTLET in sites, "no outlet")
    return {key: series[key] for key in continuous.values()}


def assess(raw, approval, qualifiers, age=None):
    require(
        qualifiers is None or isinstance(qualifiers, list),
        "unexpected qualifier encoding",
    )
    try:
        v = float(raw)
        if not math.isfinite(v):
            v = None
    except (TypeError, ValueError):
        v = None
    holds = list(qualifiers or [])
    if v is None:
        holds.append("missing")
    if approval not in ("Provisional", "Approved"):
        holds.append("unverified")
    if age is not None:
        if age < 0:
            holds.append("future")
        if age >= MAX_AGE:
            holds.append("expired")
    return v, "|".join(holds)


def observe(f, batch, page, ed, continuous):
    p = f["properties"]
    key = p["time_series_id"]
    require(key in continuous, "unknown continuous series, refresh catalog")
    m = continuous[key]
    require(
        f["geometry"] == m["geometry"]
        and all(
            p[k] == m["properties"][k]
            for k in (
                "monitoring_location_id",
                "parameter_code",
                "statistic_id",
                "unit_of_measure",
            )
        ),
        "reading differs from registered series",
    )
    t = u.stamp(p["time"])
    require(
        batch == "latest" or ed["start_ms"] <= t < ed["end_ms"],
        "outside history window",
    )
    age = ed["as_of_ms"] - t if batch == "latest" else None
    v, hold = assess(p["value"], p["approval_status"], p["qualifier"], age)
    return (
        batch,
        key,
        t,
        p["value"],
        v,
        p["approval_status"],
        "|".join(p["qualifier"] or []),
        hold,
        f["id"],
        p["last_modified"],
        p["method_category"],
        page["number"],
    )


def summarize(db):
    # Detect irregular internal intervals. A change in telemetry rate can also cause these.
    db.executescript("""
    CREATE TEMP TABLE intervals AS
      SELECT series_id,t_ms,lag(t_ms) OVER(PARTITION BY series_id ORDER BY t_ms) AS prev
      FROM readings WHERE batch='history';
    CREATE TEMP TABLE cadence AS
      WITH counts AS (SELECT series_id,t_ms-prev AS dt,count(*) AS n
                      FROM intervals WHERE prev IS NOT NULL GROUP BY series_id,dt)
      SELECT series_id,dt FROM
        (SELECT *,row_number() OVER(PARTITION BY series_id ORDER BY n DESC,dt) AS rank
         FROM counts) WHERE rank=1;
    INSERT INTO gaps SELECT series_id,prev,t_ms,dt FROM intervals JOIN cadence USING(series_id)
      WHERE 2*(t_ms-prev)>3*dt ORDER BY series_id,t_ms;
    CREATE TABLE peaks AS
      WITH ranked AS (
        SELECT *,row_number() OVER(PARTITION BY series_id ORDER BY reported DESC,t_ms) AS a,
                 row_number() OVER(PARTITION BY series_id ORDER BY value DESC,t_ms) AS b
        FROM samples WHERE batch='history')
      SELECT series_id,site,code,unit,count(*) AS records,count(value) AS usable,
        min(t_ms) AS first_ms,max(t_ms) AS last_ms,
        max(reported) AS reported_max,
        max(CASE WHEN a=1 AND reported IS NOT NULL THEN t_ms END) AS reported_ms,
        max(CASE WHEN a=1 AND reported IS NOT NULL THEN hold END) AS reported_hold,
        max(value) AS usable_max,
        max(CASE WHEN b=1 AND value IS NOT NULL THEN t_ms END) AS usable_ms,
        (SELECT dt FROM cadence c WHERE c.series_id=r.series_id) AS cadence_ms,
        (SELECT count(*) FROM gaps g WHERE g.series_id=r.series_id) AS gaps
      FROM ranked r GROUP BY series_id ORDER BY site,code;
    """)


EXPORTS = {
    "stations": "SELECT * FROM stations ORDER BY site",
    "history": "SELECT * FROM history ORDER BY site,t_ms",
    "current": "SELECT * FROM current ORDER BY site,t_ms",
    "latest": "SELECT * FROM latest ORDER BY site,code",
    "peaks": "SELECT * FROM peaks ORDER BY site,code",
    "gaps": "SELECT site,code,g.* FROM gaps g JOIN series USING(series_id) ORDER BY site,code,before_ms",
}


def export(db, out):
    for name, query in EXPORTS.items():
        rows = db.execute(query)
        with (out / (name + ".csv")).open("w", encoding="utf-8", newline="") as dest:
            writer = csv.writer(dest, lineterminator="\n")
            writer.writerow([x[0] for x in rows.description])
            writer.writerows(rows)


def audit(db):
    require(
        db.execute("PRAGMA quick_check").fetchone() == ("ok",)
        and db.execute("PRAGMA foreign_key_check").fetchone() is None,
        "archive integrity error",
    )
    metrics = {
        "sites": "sites",
        "wash_sites": "sites WHERE in_wash",
        "stream_sites": "sites WHERE site_type='ST'",
        "linked_sites": "sites WHERE comid IS NOT NULL",
        "series": "series",
        "continuous_sites": "stations WHERE continuous>0",
        "continuous_series": "series WHERE data_type='Continuous values'",
        "flowlines": "flowlines",
        "main": "flowlines WHERE main",
        "endpoint_matches": "endpoint_matches",
        "multi_match": "(SELECT end_comid FROM endpoint_matches GROUP BY end_comid HAVING count(*)>1)",
        "history_records": "readings WHERE batch='history'",
        "history_held": "readings WHERE batch='history' AND hold<>''",
        "history_pairs": "history WHERE stage_ft IS NOT NULL AND flow_cfs IS NOT NULL",
        "history_sites": "(SELECT DISTINCT site FROM peaks)",
        "gaps": "gaps",
        "latest_records": "latest",
        "current_records": "latest WHERE hold=''",
        "current_sites": "stations WHERE fresh>0",
        "current_unlinked": "stations WHERE fresh>0 AND comid IS NULL",
    }
    counts = {
        k: db.execute("SELECT count(*) FROM " + q).fetchone()[0]
        for k, q in metrics.items()
    }
    for key in ("history", "latest"):
        expected = db.execute(
            "SELECT sum(rows) FROM sources WHERE collection=?", (key,)
        ).fetchone()[0]
        require(counts[key + "_records"] == expected, "observation count changed")
    counts["history_flags"] = dict(
        db.execute("""SELECT hold,count(*) FROM readings
                                  WHERE batch='history' AND hold<>'' GROUP BY hold""")
    )
    return counts


def compile_db(folder, out, ed, pin):
    from pyproj import Transformer

    point = Transformer.from_crs(4326, 32611, always_xy=True).transform
    db = sqlite3.connect(out / DB)
    try:
        db.executescript(
            SCHEMA
            + paired("history", "samples", "batch='history'")
            + paired("current", "latest", "hold='' ", ",age_ms,expires_ms")
        )
        db.execute(
            "INSERT INTO snapshot VALUES(?,?,?,?,?)",
            (pin, ed["as_of_ms"], ed["start_ms"], ed["end_ms"], MAX_AGE),
        )
        ed = dict(
            ed, pages=[dict(page, number=i) for i, page in enumerate(ed["pages"], 1)]
        )
        for page in ed["pages"]:
            db.execute(
                "INSERT INTO sources VALUES(?,?,?,?,?,?,?)",
                (
                    page["number"],
                    page["group"],
                    page["url"],
                    page["sha256"],
                    page["retrieved_ms"],
                    page["published_time"],
                    page["rows"],
                ),
            )
        links, lines = river(db, folder, ed, out, point)
        registered = catalog(db, folder, ed, point, links, lines)
        for label in ("history", "latest"):
            db.executemany(
                "INSERT INTO readings VALUES(?,?,?,?,?,?,?,?,?,?,?,?)",
                (
                    observe(f, label, page, ed, registered)
                    for page, f in u.rows(folder, ed, label)
                ),
            )
        summarize(db)
        db.commit()
        counts = audit(db)
        export(db, out)
        return counts
    finally:
        db.close()


def hashes(folder):
    files = [DB, LAYERS] + [name + ".csv" for name in EXPORTS]
    result = {}
    for name in files:
        with (folder / name).open("rb") as fh:
            result[name] = hashlib.file_digest(fh, "sha256").hexdigest()
    return result


def publish(folder, path):
    ed = u.load(path)
    # Validate in a private sibling first. Readers must check report.json for a complete generation.
    with tempfile.TemporaryDirectory(dir=folder) as tmp:
        out = Path(tmp)
        counts = compile_db(folder, out, ed, path.stem)
        report = {
            "version": 1,
            "edition": path.stem,
            "as_of_ms": ed["as_of_ms"],
            "as_of": u.iso(ed["as_of_ms"]),
            "start_ms": ed["start_ms"],
            "end_ms": ed["end_ms"],
            "max_age_ms": MAX_AGE,
            "counts": counts,
            "sha256": hashes(out),
        }
        (out / REPORT).write_bytes(u.encode(report))
        for name in [*report["sha256"], REPORT]:
            os.replace(out / name, folder / name)
    return report


def pin_path(folder, pin):
    u.location(folder, pin)  # Validate digest before forming a path.
    return folder / "editions" / (pin + ".json")


def verify(folder, report):
    pin = report["edition"]
    ed = u.load(pin_path(folder, pin))
    for page in ed["pages"]:
        u.read_page(folder, page)
    require(hashes(folder) == report["sha256"], "mixed or damaged archive outputs")
    db = sqlite3.connect((folder / DB).resolve().as_uri() + "?mode=ro", uri=True)
    try:
        snapshot = (pin, ed["as_of_ms"], ed["start_ms"], ed["end_ms"], MAX_AGE)
        require(
            db.execute("SELECT * FROM snapshot").fetchall() == [snapshot]
            and tuple(
                report[k]
                for k in ("edition", "as_of_ms", "start_ms", "end_ms", "max_age_ms")
            )
            == snapshot
            and report["as_of"] == u.iso(ed["as_of_ms"])
            and report["version"] == 1,
            "wrong snapshot or freshness policy",
        )
        require(audit(db) == report["counts"], "archive statistics changed")
    finally:
        db.close()


def main():
    network.limits()
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("directory", type=Path)
    mode = ap.add_mutually_exclusive_group()
    mode.add_argument(
        "--fetch",
        action="store_true",
        help="capture new survey and observations online",
    )
    mode.add_argument(
        "--refresh", action="store_true", help="online latest only, reuse pinned survey"
    )
    mode.add_argument(
        "--check", action="store_true", help="verify the published archive offline"
    )
    mode.add_argument("--edition", help="offline rebuild from this edition SHA256")
    ap.add_argument("--start", help="inclusive Pacific YYYY-MM-DD with --fetch")
    ap.add_argument("--end", help="exclusive Pacific YYYY-MM-DD with --fetch")
    args = ap.parse_args()
    if (args.start or args.end) and not args.fetch:
        ap.error("dates require --fetch")
    folder = args.directory
    if args.fetch:
        path = u.save(
            folder,
            u.survey(folder, args.start or "2026-11-30", args.end or "2026-12-07"),
        )
    elif args.edition:
        path = pin_path(folder, args.edition)
    else:
        report = json.loads((folder / REPORT).read_bytes())
        path = pin_path(folder, report["edition"])
        if args.check:
            verify(folder, report)
        elif args.refresh:
            path = u.save(folder, u.refresh(folder, u.load(path)))
    if not args.check:
        report = publish(folder, path)
    print(report["edition"], report["as_of"], report["counts"], "peak", network.peak())


if __name__ == "__main__":
    main()
