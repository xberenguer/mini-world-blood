"""Optional offline USGS 00060 windows for the registered WDR1 sections.

python -B -m tools.terrain.drainage.streamwindows BASE DIRECTORY [--detail]

The edition clock answers "published by when?". Samples retain their own
observation clocks for retrospective playback. There is no live lookup.
"""

import argparse
import datetime as dt
import gzip
import hashlib
import json
import time
from collections import Counter, defaultdict
from itertools import pairwise
from pathlib import Path
from typing import NamedTuple
from urllib.parse import parse_qs, urlsplit

from .discharge import LINKS, Discharge, observation, table
from .usgs import assess
from .usgs_fetch import OGC, iso, midnight, require, stamp
from .wetlands import PINS

# Pins identify the reviewed public-data editions. No station files in Git.
BASE = "7076558a0caf4017694223cc72364871c1a55da8fc233456e8f5d2796ee8cdfc"
EDITION = "7bafee3455422c1ecd4162660a0f36879801ea1763a95a4f6561082ccbdb796a"
SITES = {"USGS-" + s for s, _, _ in (*LINKS.values(), *PINS)}
# Half-open bounds. Use both Pacific offsets. The last day is partial.
WINDOWS = {
    "sep23": (midnight("2023-09-01"), midnight("2023-09-03")),
    "oct26": (midnight("2026-10-11"), midnight("2026-10-12")),
    "dec26": (midnight("2026-12-26"), stamp("2027-01-01T13:40:00Z")),
}
MIB = 1024 * 1024


class Summary(NamedTuple):
    reported: int
    added: int
    approval: Counter
    intervals_s: Counter
    held: Counter


def _pinned(path, digest):
    with path.open("rb") as f:
        raw = f.read(65537)
    require(
        len(raw) <= 65536 and hashlib.sha256(raw).hexdigest() == digest,
        "unreviewed USGS edition",
    )
    return json.loads(raw)


def _register(base, rivers, manifest):
    report = _pinned(base / "report.json", BASE)
    require(report["edition"] == manifest["base"], "different baseline")
    for name in ("stations.csv", "peaks.csv", "history.csv"):
        with (base / name).open("rb") as f:
            actual = hashlib.file_digest(f, "sha256").hexdigest()
        require(actual == report["sha256"][name], "unregistered baseline " + name)
    points = {}
    for row in table(base, "stations.csv"):
        key = row["site"]
        if key not in SITES:
            continue
        pin = rivers.stations.get(key)
        require(
            row["in_wash"] == row["in_ridge"] == "1"
            and pin is not None
            and (pin.x, pin.y) == (float(row["utm_e"]), float(row["utm_n"])),
            "wrong station pin " + key,
        )
        points[key] = [float(row["lon"]), float(row["lat"])]
    series = {}
    for row in table(base, "peaks.csv"):
        key = row["site"]
        if key not in SITES or row["code"] != "00060":
            continue
        period = rivers.periods.get(key)
        require(
            key in points
            and key not in series
            and row["unit"] == "ft^3/s"
            and period in (300, 900)
            and int(row["cadence_ms"]) == period * 1000,
            "wrong USGS registration " + key,
        )
        series[key] = row["series_id"], points[key], period
    require(len(series) == len(SITES) == 13, "missing local discharge series")
    return series


def _page(folder, entry, seen, as_of_ms):
    label = entry["window"]
    start, end = WINDOWS[label]
    url = entry["url"]
    query = parse_qs(urlsplit(url).query, strict_parsing=True)
    require(
        url.partition("?")[0] == OGC + "continuous/items"
        and query["parameter_code"] == ["00060"]
        and query["datetime"] == [iso(start) + "/" + iso(end - 1000)],
        "wrong historical query",
    )
    sites = set(query["monitoring_location_id"][0].split(","))
    require(sites <= SITES and not sites & seen[label], "unmatched or repeated sites")
    seen[label].update(sites)
    # The response timestamp is not a per-sample first publication time.
    # Require evidence of receipt before admitting this page to the edition.
    fetched = entry["retrieved_ms"]
    published = stamp(entry["timeStamp"])
    require(
        end <= published <= fetched <= as_of_ms, "page unavailable at edition cutoff"
    )
    require(entry["raw_bytes"] <= 5 * MIB, "oversized page")
    with gzip.open(folder / entry["file"], "rb") as f:
        raw = f.read(entry["raw_bytes"] + 1)
    require(
        len(raw) == entry["raw_bytes"]
        and hashlib.sha256(raw).hexdigest() == entry["sha256"],
        "changed USGS response",
    )
    page = json.loads(raw)
    require(
        page["type"] == "FeatureCollection"
        and page["timeStamp"] == entry["timeStamp"]
        and len(page["features"]) == page["numberReturned"] == entry["rows"]
        and not any(link["rel"] == "next" for link in page["links"]),
        "incomplete USGS response",
    )
    return page["features"], sites, published


def _sample(feature, registered, start, end, published):
    p = feature["properties"]
    ident, point, period = registered
    require(
        feature["geometry"] == {"type": "Point", "coordinates": point}
        and p["time_series_id"] == ident
        and p["parameter_code"] == "00060"
        and p["statistic_id"] == "00011"
        and p["unit_of_measure"] == "ft^3/s",
        "wrong USGS channel, units or location",
    )
    t = stamp(p["time"])
    require(
        not dt.datetime.fromisoformat(p["time"]).microsecond
        and start <= t < end
        and t <= stamp(p["last_modified"]) <= published,
        "unverified observation or refresh clock",
    )
    # Keep actual whole seconds, including off-minute and one-minute reports.
    value, hold = assess(p["value"], p["approval_status"], p["qualifier"])
    if not hold and not 0 <= value < 2e6:
        hold = "range"
    # WDR1 has one expiry per site. Do not let an unfinished last interval
    # continue past the selected archive boundary.
    if not hold and t + period * 1000 > end:
        hold = "partial"
    if hold:
        return t // 1000, None, hold
    sample = observation(
        {
            "t_ms": t,
            "flow_cfs": value,
            "flow_approval": p["approval_status"],
            "flow_hold": "",
        }
    )
    require(sample is not None, "invalid discharge")
    return sample[0], sample[1], ""


def _select(rows, period):
    """Never carry an earlier reading across an intervening held sample."""
    rows.sort(key=lambda row: row[0])
    kept, intervals, held = [], Counter(), Counter()
    previous = None
    for t, flow, reason in rows:
        require(previous is None or t > previous, "duplicate stream timestamp")
        if previous is not None:
            intervals[t - previous] += 1
        previous = t
        if reason:
            held[reason] += 1
            while kept and t < kept[-1][0] + period:
                kept.pop()
                held["interrupted"] += 1
        else:
            kept.append((t, flow, None))
    return kept, intervals, held


def attach(rivers, base, folder, *, as_of_ms):
    """Validate the entire private edition before changing Discharge.rows.

    as_of_ms is an explicit knowledge cutoff in UTC milliseconds. This is
    retrospective archive playback, never an as-issued live feed.
    """
    folder = Path(folder)
    manifest = _pinned(folder / "manifest.json", EDITION)
    require(manifest["version"] == 1, "unsupported supplement")
    require(
        max(p["retrieved_ms"] for p in manifest["pages"]) <= as_of_ms,
        "supplement not yet observed at edition cutoff",
    )
    require(
        sum(p["raw_bytes"] for p in manifest["pages"]) < 20 * MIB,
        "oversized USGS supplement",
    )
    series = _register(Path(base), rivers, manifest)
    seen, extra, review = defaultdict(set), defaultdict(list), {}
    for entry in manifest["pages"]:
        label = entry["window"]
        begin, end = WINDOWS[label]
        batch, sites, published = _page(folder, entry, seen, as_of_ms)
        rows = defaultdict(list)
        approval = defaultdict(Counter)
        for feature in batch:
            key = feature["properties"]["monitoring_location_id"]
            require(key in sites, "site outside USGS request")
            rows[key].append(_sample(feature, series[key], begin, end, published))
            approval[key][feature["properties"]["approval_status"]] += 1
        del batch
        for key in sorted(sites):
            usable, intervals, held = _select(rows[key], series[key][2])
            extra[key].extend(usable)
            review[label, key] = Summary(
                len(rows[key]), len(usable), approval[key], intervals, held
            )
    require(all(seen[k] == SITES for k in WINDOWS), "incomplete station coverage")
    merged = {}
    for site, values in extra.items():
        joined = sorted(rivers.rows.get(site, []) + values, key=lambda row: row[0])
        require(
            all(a[0] < b[0] for a, b in pairwise(joined)),
            "duplicate or overlapping stream archive",
        )
        merged[site] = joined
    rivers.rows.update(merged)
    return review


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("base", type=Path)
    p.add_argument("directory", type=Path)
    p.add_argument("--as-of", type=stamp, help="edition cutoff in ISO 8601 with offset")
    p.add_argument("--detail", action="store_true")
    args = p.parse_args()
    cutoff = args.as_of if args.as_of is not None else time.time_ns() // 1000000
    rivers = Discharge(args.base)
    try:
        info = attach(rivers, args.base, args.directory, as_of_ms=cutoff)
    except (OSError, ValueError) as exc:
        p.error(str(exc))
    for label in WINDOWS:
        raw = kept = 0
        for site in sorted(SITES):
            n, k, approval, intervals, held = info[label, site]
            raw += n
            kept += k
            if args.detail:
                print(
                    label,
                    site,
                    k,
                    "/",
                    n,
                    "status",
                    dict(approval),
                    "intervals_s",
                    dict(intervals),
                    "held",
                    dict(held),
                )
        print(label, "rows", raw, "usable", kept, "held", raw - kept)


if __name__ == "__main__":
    main()
