#!/usr/bin/env python3
"""Build deuce.json locally from RTC Southern Nevada's August 2026_20261103 GTFS ZIP.

Obtain the archive from RTC under its terms. RTC's current ZIP can change.
https://hub-rtcsnv.opendata.arcgis.com/pages/gtfs
https://developer.rtcsnv.com/transitData/google_transit.zip

Run python3 make_deuce.py /path/to/google_transit.zip [deuce.json]
The script does no networking and refuses to replace an existing file.
"""
import argparse
import csv
import hashlib
import io
import zipfile
from collections import defaultdict
from datetime import datetime, timedelta
from pathlib import Path

ARCHIVE = "1448e595969c5a9ed834e0df434f9fd4f1e2b542edc15deec3f81d7b286afc5f"
OUTPUT = "27a9dff9511b168e3b19b031b7e1e7ff27112c11e3e7cb48b1ebc0e3d891e40a"
# Same two ordered anchor sets as rt_stop in src/rtfeed.blood.
STOPS = ((1371, 5485, 1366, 1332, 1356, 1377, 1353, 1395),
         (1360, 1354, 1403, 1376, 1339, 3590, 1378, 1351))


def records(feed, name):
    with feed.open(name) as raw, io.TextIOWrapper(raw, "utf-8-sig", newline="") as text:
        for row in csv.DictReader(text, skipinitialspace=True):
            yield {k: v.strip() for k, v in row.items() if k and v is not None}


def dates(feed, services):
    active = defaultdict(set)
    if "calendar.txt" in feed.namelist():
        for row in records(feed, "calendar.txt"):
            key = row["service_id"]
            if key not in services:
                continue
            day = datetime.strptime(row["start_date"], "%Y%m%d").date()
            end = datetime.strptime(row["end_date"], "%Y%m%d").date()
            week = "monday tuesday wednesday thursday friday saturday sunday".split()
            while day <= end:
                if row[week[day.weekday()]] == "1":
                    active[int(day.strftime("%Y%m%d"))].add(key)
                day += timedelta(days=1)
    if "calendar_dates.txt" in feed.namelist():
        for row in records(feed, "calendar_dates.txt"):
            key = row["service_id"]
            if key in services:
                date = active[int(row["date"])]
                if row["exception_type"] == "1":
                    date.add(key)
                elif row["exception_type"] == "2":
                    date.discard(key)
    # Preserve gaps and exceptions, including nonstandard holiday service.
    return [day * 10 + services[key] for day in sorted(active) for key in sorted(active[day])]


def extract(feed):
    trips = {r["trip_id"]: r for r in records(feed, "trips.txt")
             if r["route_id"] == "4778" and r["shape_id"] in {"15247", "15249"}}
    stops = defaultdict(list)
    for row in records(feed, "stop_times.txt"):
        trip = row["trip_id"]
        if trip in trips:
            stops[trip].append((int(row["stop_sequence"]), int(row["stop_id"]), row["arrival_time"]))
    times, services = [], {}
    for trip in sorted(trips, key=int):
        row = trips[trip]
        route = sorted(stops[trip])
        for direction, anchors in enumerate(STOPS):
            arrivals = [s for s in route if s[1] in anchors]
            if tuple(s[1] for s in arrivals) != anchors:
                continue
            # The pinned release groups regular trip IDs by weekday, Saturday, Sunday.
            code = services.setdefault(row["service_id"], len(services) + 1)
            times.extend((code, direction, int(trip), int(row["block_id"])))
            for _, _, arrival in arrivals:
                h, m, s = map(int, arrival.split(":"))
                times.append(3600 * h + 60 * m + s)  # Keep hours beyond midnight.
            break
    calendar = dates(feed, services)
    return ('{"calendar":[' + ','.join(map(str, calendar)) +
            '\n],"times":[' + ','.join(map(str, times)) + '\n]}\n').encode("ascii")


def main():
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("archive", type=Path)
    parser.add_argument("destination", type=Path, nargs="?", default=Path("deuce.json"))
    args = parser.parse_args()
    with args.archive.open("rb") as source:
        digest = hashlib.sha256()
        for chunk in iter(lambda: source.read(1048576), b""):
            digest.update(chunk)
        if digest.hexdigest() != ARCHIVE:
            parser.error("Expected RTC August 2026_20261103 ZIP with SHA-256 " + ARCHIVE)
        source.seek(0)
        with zipfile.ZipFile(source) as feed:
            data = extract(feed)
    if hashlib.sha256(data).hexdigest() != OUTPUT:
        parser.error("Timetable differs from the verified release. No file written.")
    with args.destination.open("xb") as output:
        output.write(data)
    print("Created", args.destination, "with 785 trip patterns and 355 service dates")


if __name__ == "__main__":
    main()
