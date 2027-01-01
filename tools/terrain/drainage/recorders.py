"""Private district tipping buckets. Retain explicit interval times and gaps.

The chart endpoint truncates at 200. Each request fits in one window even
at 5 minutes. Four-hour, missing and non-reporting readings are not zeroes.
"""

import argparse
import datetime as dt
import hashlib
import json
import time
from pathlib import Path
from urllib.request import urlopen
from zoneinfo import ZoneInfo

import shapely as sh

from ..south_district.grid import XY
from .surfaces import INLAND

BASE = "https://gustfront.ccrfcd.org/gaugeservices/"
TZ = ZoneInfo("America/Los_Angeles")
WINDOWS = {
    "dec": ("2026-12-01T16:00", "2026-12-02T08:00"),
    "morning": ("2026-12-02T08:00", "2026-12-03T00:00"),
    "sept1": ("2023-09-01T08:00", "2023-09-02T00:00"),
    "sept2": ("2023-09-02T08:00", "2023-09-03T00:00"),
    "oct": ("2026-10-11T00:00", "2026-10-11T16:00"),
    "feb": ("2024-02-05T00:00", "2024-02-05T16:00"),
}


def stamp(s):
    t = dt.datetime.fromisoformat(s).replace(tzinfo=TZ)
    return int(t.timestamp())


def window(f, key):
    start, stop = map(stamp, WINDOWS[key])
    rows = []
    for rec in json.loads(f.read_bytes()):
        if rec.get("interval_data") is None:
            continue
        t = dt.datetime.strptime(
            rec["date"] + " " + rec["time"], "%m/%d/%Y %I:%M:%S %p"
        ).replace(tzinfo=TZ)
        val = float(rec["interval_data"])
        sec = int(t.timestamp())
        if not start < sec <= stop or (sec - start) % 300 != 0 or not 0 <= val <= 8:
            raise ValueError("unexpected interval")
        if rows and sec <= rows[-1][0]:
            raise ValueError("unsorted chart")
        rows.append((sec, round(val * 25400)))
    if len(rows) != (stop - start) // 300:
        raise ValueError("incomplete chart")
    return rows


def stations(folder):
    ans = {}
    for k in json.loads((folder / "rain.json").read_bytes())["features"]:
        p = k["properties"]
        if p["in_service"] != 1:
            continue
        e, n = XY(*k["geometry"]["coordinates"])
        if not sh.contains_xy(INLAND, e, n):
            continue
        ans[int(p["numid"])] = [round(e), round(n), p["name"]]
    return ans


def grab(folder, keys, spacing=4000):
    folder.mkdir(parents=True, exist_ok=True)
    rain = folder / "rain.json"
    if not rain.exists():
        # The description belongs to the site. Gauge IDs distinguish
        # rain (4479) from the co-located water level (4478).
        with urlopen(BASE + "geojson?type=rain", timeout=25) as stream:
            data = stream.read(2500000)
        if not json.loads(data).get("features"):
            raise ValueError("missing district gauge list")
        with rain.open("xb") as out:
            out.write(data)
    sites = stations(folder)
    ids = [k for k in (4386, 4384, 4484, 4479, 4574, 4369, 4289) if k in sites]
    # Distribute gauges across the valley. Never extrapolate to another city.
    for i in sorted(sites):
        if all(
            sum((s - t) ** 2 for s, t in zip(sites[j][:2], sites[i][:2])) > spacing**2
            for j in ids
        ):
            ids.append(i)
    print(len(ids), "of", len(sites), "valley instruments", flush=True)
    for key in keys:
        ts, te = WINDOWS[key]
        rows = []
        for i in ids:
            f = folder / f"precip-{key}-{i}.json"
            url = BASE + f"chart/{i}?start={ts}&end={te}&interval=300"
            try:
                if not f.exists():
                    time.sleep(0.65)
                    with urlopen(url, timeout=13) as stream:
                        d = stream.read(150000)
                    if not isinstance(json.loads(d), list):
                        raise ValueError("chart response")
                    f.write_bytes(d)
                points = window(f, key)
                rows.append(
                    (
                        i,
                        len(points),
                        sum(p[1] for p in points),
                        hashlib.sha256(f.read_bytes()).hexdigest(),
                        url,
                    )
                )
            except (OSError, ValueError, KeyError) as ex:
                print(key, i, type(ex).__name__, flush=True)
        with (folder / f"sources-{key}.tsv").open("w") as dest:
            for rec in rows:
                print(*rec, sep="\t", file=dest)
        print(
            key,
            len(rows),
            sum(r[1] for r in rows),
            sum(r[2] > 0 for r in rows),
            flush=True,
        )


def tipping(folder):
    """All-zero station windows are ambiguous. Defer to other sources."""
    places = stations(folder)
    obs = {}
    for f in sorted(folder.glob("precip-*-*.json")):
        _, k, i = f.stem.split("-")
        if int(i) not in places:
            continue
        if k not in WINDOWS:
            continue
        try:
            readings = window(f, k)
        except (ValueError, KeyError, TypeError):
            continue
        if not any(v for _, v in readings):
            continue
        series = obs.setdefault(int(i), {})
        for t, q in readings:
            if t in series:
                raise ValueError("overlapping rainfall windows")
            series[t] = q
    return [
        (i, *places[i][:2], sorted(rows.items())) for i, rows in sorted(obs.items())
    ]


if __name__ == "__main__":
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("folder", type=Path)
    p.add_argument("keys", nargs="+", choices=WINDOWS)
    p.add_argument("--spacing", type=int, default=4000)
    a = p.parse_args()
    grab(a.folder, a.keys, a.spacing)
