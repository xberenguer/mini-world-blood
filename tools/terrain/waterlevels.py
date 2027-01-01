"""Fetch provisional CCRFCD stage data outside the repository, using only the standard library.

Example:
  python3 -B tools/terrain/waterlevels.py /private/water/Basins-0.json /private/water/observed
  python3 -B tools/terrain/waterlevels.py /private/water/Basins-0.json /private/water/observed --offline

The default history is September through December 2026 at Tropicana North Branch,
plus a December event at the matched detention basins. Current stage is collected
at fetch time. Keep the cache for offline reproducibility. Use a new output directory
to take a fresh snapshot. Add --current-only to omit historical queries.
Do not use these provisional values for public safety.

IDs refer to OpenData/facilitiesOpenData/MapServer/4, not PlanningandZoning.
https://maps.clarkcountynv.gov/arcgis/rest/services/OpenData/facilitiesOpenData/MapServer/4
https://gustfront.ccrfcd.org/gaugeinfo/Help
"""

import argparse
import csv
import datetime as dt
import gzip
import json
import math
import os
import time
import urllib.error
import urllib.parse
import urllib.request
from pathlib import Path
from zoneinfo import ZoneInfo

PACIFIC = ZoneInfo("America/Los_Angeles")
UTC = dt.UTC
ROOT = "https://gustfront.ccrfcd.org"
DIRECTORY = ROOT + "/gaugeservices/allgauges"
STAGE = ROOT + "/getStageGraphData/default.aspx"
CHART = ROOT + "/gaugeservices/chart/"
LIMIT = 256 * 1024
FIELDS = ("site", "basin", "time_ms_utc", "feet", "quality", "source")


def url(endpoint, **params):
    return endpoint + "?" + urllib.parse.urlencode(params, safe=":-/")


def now():
    return dt.datetime.now(UTC).replace(microsecond=0)


class Collector:
    """Reuse successful responses across interrupted runs. No concurrent requests."""

    def __init__(self, output, offline=False):
        self.cache = output / "cache"
        self.cache.mkdir(mode=0o700, parents=True, exist_ok=True)
        self.offline = offline
        self.ready = 0

    def fetch(self, key, address):
        target = self.cache / (key + ".json.gz")
        if target.exists():
            with gzip.open(target, "rt", encoding="utf-8") as f:
                record = json.load(f)
            if address and record["url"] != address:
                raise ValueError(f"Cache key {key} already used by another query")
            return record
        if self.offline:
            raise FileNotFoundError(target)
        if not address or not address.startswith(ROOT + "/"):
            raise ValueError("Expected a district endpoint")
        for attempt in range(2):
            time.sleep(max(0, self.ready - time.monotonic()))
            try:
                req = urllib.request.Request(
                    address,
                    headers={
                        "Accept": "application/json",
                        "User-Agent": "WaterLevels/1.0 (research)",
                    },
                )
                with urllib.request.urlopen(req, timeout=8) as response:
                    payload = response.read(LIMIT + 1)
                self.ready = time.monotonic() + 2
                if len(payload) > LIMIT:
                    raise ValueError(f"Oversized response for {key}")
                result = json.loads(payload)
                if not isinstance(result, (list, dict)) or (
                    not result and not address.startswith(CHART)
                ):
                    raise ValueError(f"No data for {key}")
                record = {"url": address, "fetched": now().isoformat(), "data": result}
            except urllib.error.HTTPError as exc:
                if exc.code in (403, 429):
                    raise SystemExit(
                        f"Stopped on district HTTP {exc.code}. Reuse the cache later."
                    ) from exc
                if exc.code < 500 or attempt:
                    raise
            except (urllib.error.URLError, TimeoutError):
                if attempt:
                    raise
            else:
                temp = target.with_suffix(".part")
                with gzip.open(temp, "wt", encoding="utf-8") as out:
                    json.dump(record, out, separators=(",", ":"))
                temp.replace(target)
                return record
            self.ready = time.monotonic() + 8

    def current(self, sensor):
        wall = now().astimezone(PACIFIC).strftime("%m/%d/%Y %I:%M:%S %p")
        key = f"stage-{sensor}"
        address = (
            None
            if (self.cache / (key + ".json.gz")).exists()
            else url(STAGE, g=sensor, e=wall)
        )
        return self.fetch(key, address)


def water_sensors(entries):
    result = {}
    for line in entries:
        code, sep, name = line.partition(" ? ")
        if sep and code.isdigit() and name.endswith(" WL"):
            if int(code) in result:
                raise ValueError(f"Duplicate sensor {code}")
            result[int(code)] = name
    return result


# Water-level sensor -> (county layer 4 OBJECTID, district station label, FACNAME).
# Match all three. Host station IDs often point to a rain sensor. Never join by
# proximity, and never collapse the two separate Tropicana bay sensors.
SITES = {
    2673: (5, "Pulsipher Wash DB WL", "PULSIPHER WASH DETENTION BASIN"),
    2683: (6, "Abbott Wash DB WL", "ABBOTT WASH DETENTION BASIN"),
    2783: (2, "Windmill Wash DB WL", "WINDMILL WASH DETENTION BASIN"),
    3228: (171, "Coyote Springs DB WL", "COYOTE SPRINGS SOUTH DETENTION BASIN"),
    3618: (169, "Indian Springs DB WL", "INDIAN SPRINGS DETENTION BASIN"),
    4008: (128, "Floyd Lamb North EEA WL", "NORTH ENVIRONMENTAL ENHANCEMENT AREA"),
    4018: (54, "Floyd Lamb South EEA WL", "SOUTH ENVIRONMENTAL ENHANCEMENT AREA"),
    4023: (49, "Upper Las Vegas Wash DB WL", "UPPER LAS VEGAS WASH DETENTION BASIN"),
    4028: (77, "Kyle Canyon DB WL", "KYLE CANYON DETENTION BASIN"),
    4063: (63, "Lower Las Vegas Wash DB WL", "LOWER LAS VEGAS DETENTION BASIN"),
    4118: (109, "Vandenberg DB WL", "VANDENBERG DETENTION BASIN"),
    4153: (106, "Confluence DB WL", "CONFLUENCE DETENTION BASIN"),
    4178: (110, "Orchard DB WL", "ORCHARD DETENTION BASIN"),
    4218: (56, "Angel Park DB WL", "ANGEL PARK DETENTION BASIN"),
    4238: (118, "Carey/Lake Mead DB WL", "CAREY-LAKE MEAD DETENTION BASIN"),
    4248: (160, "Oakey DB WL", "OAKEY DETENTION BASIN"),
    4253: (101, "Lower Gowan North DB WL", "GOWAN NORTH DETENTION BASIN"),
    4258: (82, "Gowan South DB WL", "GOWAN SOUTH DETENTION BASIN"),
    4263: (58, "Beltway at Lone Mtn DB WL", "LONE MOUNTAIN-BELTWAY DETENTION BASIN"),
    4268: (102, "Lone Mountain DB WL", "LONE MOUNTAIN DETENTION BASIN"),
    4293: (147, "Meadows DB WL", "LAS VEGAS CREEK - MEADOWS DETENTION BASIN"),
    4298: (119, "Rainbow Curve DB WL", "RAINBOW DETENTION BASIN"),
    4308: (161, "Desert Inn DB WL", "DESERT INN DETENTION BASIN"),
    4343: (122, "Red Rock DB Basin WL", "RED ROCK DETENTION BASIN"),
    4348: (52, "Upper Flamingo DB WL", "FLAMINGO DETENTION BASIN"),
    4358: (60, "The Lakes DB WL", "LAKES DETENTION BASIN"),
    4368: (71, "Lower Flamingo DB WL", "LOWER FLAMINGO DETENTION BASIN"),
    4403: (40, "F-1 Debris Basin WL", "F1 DEBRIS BASIN"),
    4408: (93, "F-2 Debris Basin WL", "F2 DEBRIS BASIN"),
    4413: (113, "Blue Diamond DB WL", "UPPER BLUE DIAMOND DETENTION BASIN"),
    4418: (47, "F-4 Debris Basin WL", "F4 DEBRIS BASIN"),
    4443: (125, "R-4 DB WL", "R4 DETENTION BASIN"),
    4458: (72, "Lower Blue Diamond DB WL", "LOWER BLUE DIAMOND DETENTION BASIN"),
    4463: (133, "Hualapai at Maule (F-3) DB WL", "F3 DETENTION BASIN"),
    4472: (127, "Tropicana DB South Bay WL", "TROPICANA DETENTION BASIN"),
    4473: (127, "Tropicana DB North Bay WL", "TROPICANA DETENTION BASIN"),
    4478: (
        126,
        "Tropicana North Branch DB WL",
        "TROPICANA NORTH BRANCH DETENTION BASIN",
    ),
    4508: (104, "Fort Apache DB WL", "FORT APACHE DETENTION BASIN"),
    4518: (123, "Rancho DB WL", "RANCHO ROAD DETENTION BASIN"),
    4523: (120, "Cheyenne PB WL", "CHEYENNE PEAKING BASIN"),
    4548: (50, "NE C-1 DB WL", "NORTHEAST C-1 DETENTION BASIN"),
    4618: (94, "Lower Duck Creek DB WL", "LOWER DUCK CREEK DETENTION BASIN"),
    4638: (92, "Upper Duck Creek DB WL", "UPPER DUCK CREEK DETENTION BASIN"),
    4648: (114, "Duck Creek Railroad DB WL", "DUCK CREEK RAILROAD DETENTION BASIN"),
    4668: (53, "Central Duck Creek DB WL", "CENTRAL DUCK CREEK DETENTION BASIN"),
    4708: (57, "Headworks DB WL", "HEADWORKS DETENTION BASIN"),
    4718: (43, "Pittman East DB WL", "PITTMAN EAST DETENTION BASIN"),
    4723: (65, "Anthem DB WL", "PITTMAN ANTHEM DETENTION BASIN"),
    4728: (74, "McCullough Hills DB WL", "MCCULLOUGH DETENTION BASIN"),
    4751: (136, "Horizon Ridge DB WL", "HORIZON RIDGE DETENTION BASIN"),
    4753: (84, "Equestrian DB WL", "EQUESTRIAN DETENTION BASIN"),
    4758: (73, "Pittman Park DB WL", "PITTMAN PARK PEAKING BASIN"),
    4763: (100, "Mission Hills DB WL", "MISSION HILLS DETENTION BASIN"),
    4768: (59, "Pioneer DB WL", "PIONEER DETENTION BASIN"),
    4798: (97, "East C-1 DB WL", "EAST C-1 DETENTION BASIN"),
    4843: (17, "Bootleg Canyon DB WL", "BOOTLEG CANYON DETENTION BASIN"),
    5273: (165, "Hiko Springs DB WL", "HIKO SPRINGS WASH DETENTION BASIN"),
    5633: (44, "Black Mountain DB WL", "BLACK MOUNTAIN DETENTION BASIN"),
    3005707: (138, "Speedway #2 DB WL", "SPEEDWAY #2 DETENTION BASIN"),
    3006307: (99, "North Las Vegas DB WL", "NORTH LAS VEGAS DETENTION BASIN"),
    3007207: (148, "Park Highlands West DB WL", "PARK HIGHLANDS WEST DETENTION BASIN"),
    3016907: (149, "Pittman North DB WL", "PITTMAN NORTH DETENTION BASIN"),
}


# Endpoints are Pacific wall times. The service limits each response to 200 rows.
# Use a week per hourly request and 3 h per minute request. Both stay below
# that limit, including the November repeated hour in the weekly series.
def windows(site):
    if site == 4478:
        yield from chunks(60, "2026-12-01T18:00", "2026-12-03T00:00", 180)
        yield from chunks(3600, "2026-08-31T23:00", "2027-01-01T02:00", 168)
        # Independent check for ambiguous fall labels. Never use this for gap fill.
        yield 1800, dt.datetime(2026, 11, 1), dt.datetime(2026, 11, 1, 4)
    else:
        yield from chunks(3600, "2026-11-30T00:00", "2026-12-07T00:00", 168)


def chunks(step, start, stop, count):
    start = dt.datetime.fromisoformat(start)
    stop = dt.datetime.fromisoformat(stop)
    while start < stop:
        end = min(stop, start + dt.timedelta(seconds=step * count))
        yield step, start, end
        start = end


def chart(collector, site, step, start, end):
    key = f"chart-{site}-{step}-{start:%Y%m%d%H%M}-{end:%Y%m%d%H%M}"
    address = url(
        CHART + str(site),
        start=start.isoformat(timespec="minutes"),
        end=end.isoformat(timespec="minutes"),
        interval=step,
    )
    return collector.fetch(key, address)


def match_basins(features, names):
    """Reject ambiguous IDs and stale name joins if either public directory changes."""
    by_id = {}
    for feature in features:
        attrs = feature["attributes"]
        oid = int(attrs["OBJECTID"])
        if oid in by_id:
            raise ValueError(f"Duplicate basin OBJECTID {oid}")
        by_id[oid] = attrs
    for site, (oid, sensor, name) in SITES.items():
        basin = by_id.get(oid, {})
        if names.get(site) != sensor or not sensor.endswith(" WL"):
            raise ValueError(f"Recheck district water sensor {site}")
        if basin.get("STATUS") != "COM" or basin.get("FACNAME") != name:
            raise ValueError(f"Recheck county OBJECTID {oid} for sensor {site}")


def epoch_ms(wall):
    """Convert a district wall clock only if it identifies a single Pacific instant."""
    if wall.tzinfo is not None:
        raise ValueError("Expected local district clock")
    times = set()
    for fold in (0, 1):
        utc = wall.replace(tzinfo=PACIFIC, fold=fold).astimezone(UTC)
        if utc.astimezone(PACIFIC).replace(tzinfo=None) == wall:
            times.add(int(utc.timestamp() * 1000))
    if len(times) != 1:
        raise ValueError("ambiguous DST label" if times else "nonexistent DST label")
    return times.pop()


def local_time(label):
    return dt.datetime.strptime(label.strip(), "%m/%d/%Y %I:%M:%S %p")


def observation(site, wall, raw, quality, record):
    stamp = epoch_ms(wall)
    if isinstance(raw, bool) or raw is None or not math.isfinite(float(raw)):
        raise ValueError("missing or invalid stage")
    if stamp > dt.datetime.fromisoformat(record["fetched"]).timestamp() * 1000:
        raise ValueError("report after retrieval")
    feet = float(raw)
    if feet < 0:
        quality += "_negative"
    return site, SITES[site][0], stamp, feet, quality, record["url"]


def snapshot(site, record):
    data = record["data"]
    if str(data["stn_id"]) != str(site) or data["stn_name"] != SITES[site][1]:
        raise ValueError(f"Stage response does not match sensor {site}")
    wall = local_time(data["lastreport"])
    # enddatevalue is for the selected graph endpoint, which can be a different time.
    return observation(site, wall, data["depth"], "provisional_report", record)


def interval_rows(site, record, step, start, end, issues):
    """Chart labels are interval endpoints. Never sort duplicate clocks into DST folds."""
    pending = {}
    excluded = set()
    for item in record["data"]:
        label = f"{item['date']} {item['time']}"
        try:
            wall = local_time(label)
            if not start < wall <= end or (wall - start).total_seconds() % step:
                raise ValueError("unexpected interval label")
            row = observation(
                site, wall, item["interval_data"], f"provisional_{step}s", record
            )
            if wall in pending or wall in excluded:
                pending.pop(wall, None)
                excluded.add(wall)
                raise ValueError("duplicate interval label")
            pending[wall] = row
        except (ValueError, TypeError) as exc:
            issues.append((site, step, label, str(exc), record["url"]))
    expected = (epoch_ms(end) - epoch_ms(start)) // (1000 * step)
    if len(record["data"]) != expected:
        issues.append(
            (
                site,
                step,
                start.isoformat(),
                f"received {len(record['data'])} of {expected} expected intervals",
                record["url"],
            )
        )
    return sorted(pending.values(), key=lambda row: row[2])


def write_table(output, name, fields, rows):
    target = output / name
    partial = target.with_suffix(".part")
    with partial.open("w", encoding="utf-8", newline="") as f:
        writer = csv.writer(f, lineterminator="\n")
        writer.writerow(fields)
        writer.writerows(rows)
    partial.replace(target)


def export(output, collector, features, current_only=False):
    directory = collector.fetch("directory", DIRECTORY)
    match_basins(features, water_sensors(directory["data"]))
    snapshots, stations, hourly, minutes, issues = [], [], [], [], []
    for site in [4478] + sorted(SITES.keys() - {4478}):
        oid, gauge, name = SITES[site]
        stage = collector.current(site)
        data = stage["data"]
        fetched = dt.datetime.fromisoformat(stage["fetched"])
        local, age = "", ""
        try:
            if not data.get("lastreport"):
                raise ValueError("no lastreport, depth withheld")
            report = snapshot(site, stage)
        except ValueError as exc:
            issues.append((site, 0, data.get("lastreport", ""), str(exc), stage["url"]))
        else:
            snapshots.append(report)
            sample = dt.datetime.fromtimestamp(report[2] / 1000, UTC)
            age = int((fetched - sample).total_seconds())
            local = sample.astimezone(PACIFIC).isoformat()
        stations.append(
            (
                site,
                oid,
                name,
                gauge,
                local,
                stage["fetched"],
                age,
                data.get("notes") or "",
            )
        )
        if current_only or not local:
            continue
        for step, start, end in windows(site):
            record = chart(collector, site, step, start, end)
            rows = interval_rows(site, record, step, start, end, issues)
            if step == 60:
                minutes.extend(rows)
            elif step == 3600:
                hourly.extend(rows)
            # The 30-minute audit only records clock problems in issues.csv.
    for filename, rows in (
        ("current.csv", snapshots),
        ("hourly.csv", hourly),
        ("minute-4478.csv", minutes),
    ):
        if current_only and filename != "current.csv":
            continue
        if len({(r[0], r[2]) for r in rows}) != len(rows):
            raise ValueError(f"Duplicate UTC records in {filename}")
        write_table(output, filename, FIELDS, sorted(rows))
    write_table(
        output,
        "stations.csv",
        (
            "site",
            "basin",
            "FACNAME",
            "gauge",
            "report_pacific",
            "fetched_utc",
            "age_seconds",
            "gauge_notes",
        ),
        sorted(stations),
    )
    write_table(
        output,
        "issues.csv",
        ("site", "interval_seconds", "local_label", "reason", "source"),
        issues,
    )
    print(
        f"{len(snapshots)} latest reports, {len(hourly)} hourly, "
        f"{len(minutes)} minute values, {len(issues)} flags"
    )


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument(
        "basins", type=Path, help="County facilitiesOpenData layer 4 Esri JSON"
    )
    parser.add_argument(
        "output", type=Path, help="Private directory outside the checkout"
    )
    parser.add_argument(
        "--offline", action="store_true", help="Require existing cached responses"
    )
    parser.add_argument(
        "--current-only", action="store_true", help="Skip all historical requests"
    )
    args = parser.parse_args()
    output = args.output.resolve()
    checkout = Path(__file__).resolve().parents[2]
    if output == checkout or checkout in output.parents:
        parser.error("Keep district observations outside the checkout")
    os.umask(0o077)
    features = json.loads(args.basins.read_text(encoding="utf-8"))["features"]
    export(output, Collector(output, args.offline), features, args.current_only)


if __name__ == "__main__":
    main()
