#!/usr/bin/env python3
"""Compare named historical playback times with local public IEM and NOAA extracts."""

import argparse
import csv
import re
from datetime import datetime, timedelta, timezone
from pathlib import Path
from urllib.parse import urlencode

# WBAN suffix and expected UTC report minute for the selected instants only.
STATIONS = {
    "LAX": ("23174", 53), "SMO": ("93197", 51), "CQT": ("93134", 47),
    "VNY": ("23130", 51), "BUR": ("23152", 53), "LGB": ("23129", 53),
    "LAS": ("23169", 56), "VGT": ("53123", 53), "HND": ("53127", 56),
}
WINDOWS = {"storm": ("2024-02-04", "2024-02-05", "2024-02-06"),
           "clear": ("2024-02-11", "2024-02-12", "2024-02-13")}


def sources():
    for label, (first, last, after) in WINDOWS.items():
        yield f"iem-{label}.csv", "https://mesonet.agron.iastate.edu/cgi-bin/request/asos.py?" + urlencode(
            dict(station=",".join(STATIONS), data="all", sts=first + "T08:00Z", ets=after + "T08:00Z",
                 tz="Etc/UTC", format="onlycomma", latlon="yes", missing="M", trace="T", report_type="3,4"))
        yield f"lcd-{label}.csv", "https://www.ncei.noaa.gov/access/services/data/v1?" + urlencode(
            dict(dataset="local-climatological-data-v2",
                 stations=",".join("USW000" + wban for wban, _ in STATIONS.values()),
                 startDate=first, endDate=last, includeStationName="true", units="standard", format="csv"))


# Small assertions for the sampler, never input to the world. Wind is the METAR
# group without KT. Sky bases in hundreds of feet AGL. Precipitation in inches.
#       ID     wind      F    SM    weather  cloud layers          IEM     LCD
CASES = {
    1707094560000: [
        ("BUR", "11021G38", 52, 2,    "RA BR",  "OVC013",                "0.09", "0.10"),
        ("SMO", "10011",    54, 1.25, "+RA BR", "OVC006",                "0.29", "0.32"),
        ("CQT", "09010G17", 54, 1.5,  "+RA BR", "FEW007 SCT011 OVC017", "0.20", "0.23"),
        ("LAX", "13014G22", 56, 1.75, "RA BR",  "BKN011 OVC017",        "0.20", "0.19"),
        ("LAS", "01007",    49, 10,   "", "FEW050 BKN065 BKN120 BKN180", "0.00", "0.00"),
    ],
    1707105360000: [
        ("CQT", "12006G15", 53, 1.75, "+RA BR", "BKN007 OVC012",        "0.56", "0.53"),
        ("LAS", "30003",    48, 10,   "",       "FEW065 SCT100 BKN150", "0.00", "0.00"),
    ],
    1707162960000: [
        ("SMO", "11007",    56, 2,    "+RA BR", "OVC006",               "0.17", "0.26"),
        ("LAX", "13008",    57, 6,    "-RA BR", "BKN007 BKN050 OVC070", "0.07", "0.07"),
        ("LAS", "00000",    47, 9,    "-RA",    "FEW010 BKN055 OVC100", "0.05", "0.04"),
        ("HND", None,       47, 10,   "",       "BKN008 OVC065",        "T",    "0.08"),
    ],
    1707170160000: [
        ("SMO", "00000",    54, 1.5,  "+RA BR", "BKN006 BKN020 OVC037", "0.22", "0.22"),
        ("VNY", "31004",    53, 7,    "-RA",    "FEW027 SCT048 OVC060", "0.19", "0.17"),
        ("LAX", "10003",    56, 4,    "-RA BR", "FEW007 SCT026 OVC050", "0.12", "0.10"),
        ("CQT", "10003",    57, 4,    "RA BR",  "FEW007 BKN060 OVC070", "0.14", "0.14"),
        ("BUR", "18005",    54, 3,    "RA BR",  "SCT003 BKN007 OVC039", "0.23", "0.21"),
        ("LGB", "00000",    59, 2,    "-RA BR", "OVC007",               "0.52", "0.12"),
        ("LAS", "01003",    48, 10,   "-RA",    "FEW012 BKN060 OVC075", "0.01", "0.01"),
        ("VGT", "34006",    50, 10,   "-RA",    "BKN060 OVC070",        "0.01", "0.01"),
        ("HND", "35003",    47, 10,   "",       "SCT011 OVC070",        "0.01", "T"),
    ],
    1707645360000: [
        (station, wind, temp, 10, "", "CLR", "0.00", "0.00")
        for station, wind, temp in [
            ("LAX", "00000", 49), ("SMO", "VRB04", 49), ("CQT", "00000", 49),
            ("VNY", "00000", 47), ("BUR", "33003", 43), ("LGB", "00000", 49),
            ("LAS", "34020G27", 42), ("VGT", "33014", 43), ("HND", "01006", 40),
        ]
    ],
    1707774960000: [
        (station, wind, temp, 10, "", "FEW250" if station == "LAS" else "CLR", "0.00", "0.00")
        for station, wind, temp in [
            ("LAX", "25009", 63), ("SMO", "22008", 63), ("CQT", "VRB03", 67),
            ("VNY", "00000", 66), ("BUR", "00000", 65), ("LGB", "19009", 67),
            ("LAS", "00000", 53), ("VGT", "05003", 56), ("HND", "03006", 54),
        ]
    ],
}


def expect(where, actual, expected):
    if actual != expected:
        raise ValueError(f"{where} expected {expected!r}, got {actual!r}")


def rows(path):
    with path.open(encoding="utf-8-sig", newline="") as stream:
        return list(csv.DictReader(stream))


def verify(directory):
    iem, lcd = [], {}
    for label in WINDOWS:
        iem.extend(rows(directory / f"iem-{label}.csv"))
        for row in rows(directory / f"lcd-{label}.csv"):
            key = (row["STATION"], row["DATE"], row["REPORT_TYPE"])
            lcd.setdefault(key, []).append(row)

    def noaa(station, local, kind):
        key = ("USW000" + STATIONS[station][0], local.isoformat(), kind)
        expect(f"NOAA {key} rows", len(lcd.get(key, [])), 1)
        return lcd[key][0]

    for ms, cases in CASES.items():
        play = datetime.fromtimestamp(ms / 1000, timezone.utc).replace(tzinfo=None)
        for st, wind, temp, visibility, weather, sky, p01i, amount in cases:
            when = play.replace(minute=STATIONS[st][1])
            where = f"{st} {when} UTC"
            available = [r for r in iem if r["station"] == st and r["valid"] <= play.isoformat(" ", "minutes")]
            latest = max((r["valid"] for r in available), default=None)
            expect(where + " latest IEM report", latest, when.isoformat(" ", "minutes"))
            matches = [r for r in available if r["valid"] == latest]
            expect(where + " IEM rows", len(matches), 1)
            r = matches[0]
            # NOAA LCD timestamps use local standard time. Both cities are UTC−8 in February.
            n = noaa(st, when - timedelta(hours=8), "FM-15")
            layers = []
            for i in range(1, 5):
                cover, height = r[f"skyc{i}"], r[f"skyl{i}"]
                if cover != "M":
                    layers.append(cover + ("" if height == "M" else f"{float(height) / 100:03.0f}"))
            wind_groups = re.findall(r"\b((?:\d{3}|VRB)\d{2}(?:G\d{2})?)KT\b", r["metar"].split(" RMK")[0])
            expect(where + " METAR wind", wind_groups, [wind] if wind else [])
            direction, speed, gust = (wind[:3], wind[3:5], wind[6:]) if wind else ("", "", "")
            expect(where + " IEM wind", [r["drct"], r["sknt"], r["gust"]],
                   [f"{int(v):.2f}" if v.isdigit() else "M" for v in (direction, speed, gust)])
            expect(where + " IEM", (float(r["tmpf"]), float(r["vsby"]), r["wxcodes"], " ".join(layers), r["p01i"]),
                   (temp, visibility, weather or "M", sky, p01i))
            mph = [str(round(int(k) * 1.15078)) if k else "" for k in (speed, gust)]
            if st == "CQT" and ms == 1707094560000:
                mph[0] = "11"  # LCD gives 11 mph for this 10 kt report.
            expect(where + " NOAA wind", [n["HourlyWindDirection"], n["HourlyWindSpeed"], n["HourlyWindGustSpeed"]],
                   [direction, *mph])
            wx = [w.partition(":")[0] for w in n["HourlyPresentWeatherType"].split("|")[0].split()]
            clouds = re.findall(r"([A-Z]{3}):\d+(?: (\d+))?", n["HourlySkyConditions"])
            bases = [cover + (height.zfill(3) if height else "") for cover, height in clouds]
            # LCD carries at most three layers for the selected cases.
            expect(where + " NOAA", (float(n["HourlyDryBulbTemperature"]), float(n["HourlyVisibility"]),
                                     wx, bases, n["HourlyPrecipitation"]),
                   (temp, visibility, weather.split(), sky.split()[:3], amount))
        print(f"{ms}  {play} UTC  {len(cases)} paired checks passed")

    for station, totals in [("CQT", ("4.10", "2.93")), ("LAS", ("0.07", "0.37"))]:
        for day, amount in zip((4, 5, 11, 12), (*totals, "0.00", "0.00")):
            row = noaa(station, datetime(2024, 2, day), "SOD")
            expect(f"{station} {row['DATE']} daily inches", row["DailyPrecipitation"], amount)
    print("8 NOAA daily totals passed")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    group = parser.add_mutually_exclusive_group(required=True)
    group.add_argument("--sources", action="store_true", help="print public filenames and URLs")
    group.add_argument("--verify", type=Path, metavar="DIR", help="read four CSV files in DIR")
    args = parser.parse_args()
    if args.sources:
        for name, url in sources():
            print(name, url)
    else:
        try:
            verify(args.verify)
        except (OSError, KeyError, ValueError, csv.Error) as error:
            parser.error(str(error))
