"""Site-specific USGS discharge evidence. Never move gauge datum between sites."""

import csv
import math
from pathlib import Path

import shapely as sh

# County OBJECTID -> USGS, expected facility label, maximum offset in metres.
# The instrument often sits under the crossing, outside the open section.
# Deliberately do not extend an observation through confluences or between
# adjacent sections. Coverage here is local, not the whole named wash.
LINKS = {
    1740: ("09419665", "RANGE WASH - SLOAN", 20),
    1288: ("094196781", "FLAMINGO WASH", 95),
    2831: ("094196783", "LAS VEGAS WASH - MIDDLE", 40),
    2833: ("094196784", "LAS VEGAS WASH - MIDDLE", 35),
    3936: ("09419679", "LAS VEGAS WASH - MIDDLE", 20),
    4041: ("09419696", "DUCK CREEK WASH", 115),
    2210: ("09419740", "C-1 CHANNEL", 40),
    2217: ("09419745", "C-1 CHANNEL", 10),
}


def table(folder, name):
    with (Path(folder) / name).open(newline="") as source:
        yield from csv.DictReader(source)


def observation(row):
    """Return seconds and litres/second. Missing, held and zero are distinct."""
    if row["flow_hold"] or row["flow_approval"] not in ("Approved", "Provisional"):
        return None
    if row["flow_cfs"] == "":
        return None
    stamp = int(row["t_ms"])
    rate = float(row["flow_cfs"])
    if not 1577836800000 <= stamp <= 4102444800000 or stamp % 1000:
        raise ValueError("invalid sample clock")
    if not math.isfinite(rate) or not 0 <= rate < 2e6:
        return None
    return stamp // 1000, round(rate * 28.316846592)


class Discharge:
    def __init__(self, folder):
        self.stations = {}
        self.rows = {}
        self.periods = {}
        if folder is None:
            return
        for site in table(folder, "stations.csv"):
            if site["in_wash"] == "1" and site["in_ridge"] == "1":
                self.stations[site["site"]] = sh.Point(
                    float(site["utm_e"]), float(site["utm_n"])
                )
        for peak in table(folder, "peaks.csv"):
            if peak["code"] == "00060" and peak["unit"] == "ft^3/s":
                cadence = int(peak["cadence_ms"])
                if cadence in (300000, 900000):
                    self.periods[peak["site"]] = cadence // 1000
        for record in table(folder, "history.csv"):
            sample = observation(record)
            if sample is None:
                continue
            series = self.rows.setdefault(record["site"], [])
            if series and sample[0] <= series[-1][0]:
                raise ValueError("overlap in discharge series")
            series.append((*sample, None))

    def section(self, oid, shape, name):
        if oid not in LINKS or not self.stations:
            return 0, 0, []
        short, label, offset = LINKS[oid]
        key = "USGS-" + short
        if (
            key not in self.stations
            or not self.rows.get(key)
            or key not in self.periods
        ):
            return 0, 0, []
        if name != label or shape.distance(self.stations[key]) > offset:
            raise ValueError(f"recheck station at {oid}")
        return int(short), self.periods[key], self.rows[key]
