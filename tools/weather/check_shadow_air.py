"""Check the small USDA SCAN air temperature lookup. No downloads unless requested."""
import argparse
import datetime as dt
from decimal import Decimal
import hashlib
import http.client
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
HOST = "wcc.sc.egov.usda.gov"
API = "/awdbRestApi/services/v1/"
SITE = "2186:CA:SCAN"
LOCAL = dt.timezone(dt.timedelta(hours=-8))
LIMIT = 16384
# Calendar day, first and last observation hours (local STANDARD time), response SHA-256.
WINDOWS = (
    ("2023-08-28", 9, 11, "d10231c8b60eccc9142ea2a4759ecf2762172a2cae5f40a09702ab1cb9a74e6c"),
    ("2023-09-07", 9, 11, "ae2feb8c5d0e71d27a4474f06264b8989de9c66eb0ec2e983230166ab36a9e50"),
    ("2024-02-08", 4, 8, "8714e17f6758c6a777fe60f97e5993656545046dd8ebfb7f29f294fd964ae718"),
    ("2024-02-09", 9, 11, "aa854d171b508291a2c2584cc25e501d9bb219b9dff10aa4e5f7d5506ea5b865"),
    ("2024-02-12", 9, 11, "303dda9c71595c0007a45c85884d20d3af5b2dbecdfb47e98bb92e5a40e26b5b"),
)
META = "c6eb9fee191df6a2e4ad80ffa183237b316710d57be88ea65861847501da7157"


def source(path, endpoint, digest, download):
    cached = path.exists()
    if cached:
        with path.open("rb") as stream:
            raw = stream.read(LIMIT+1)
    elif download:
        conn = http.client.HTTPSConnection(HOST, timeout=25)
        try:
            conn.request("GET", API+endpoint)
            response = conn.getresponse()
            if response.status != 200:
                raise ValueError(f"USDA HTTP status {response.status}")
            raw = response.read(LIMIT+1)
        finally:
            conn.close()
    else:
        raise FileNotFoundError(f"{path} is missing. Use --download to fetch the public sample.")
    if len(raw) > LIMIT or hashlib.sha256(raw).hexdigest() != digest:
        raise ValueError(f"{path.name} has changed. Review the source before updating the replay.")
    row, = json.loads(raw, parse_float=Decimal)
    if row["stationTriplet"] != SITE:
        raise ValueError("Unexpected station")
    if not cached:
        path.parent.mkdir(parents=True, exist_ok=True)
        with path.open("xb") as stream:
            stream.write(raw)
    return row


def samples(row, day, start, end):
    series, = row["data"]
    e = series["stationElement"]
    if (e["elementCode"], e["durationName"], e["ordinal"], e["storedUnitCode"],
            e["originalUnitCode"], e["dataPrecision"], e["derivedData"]) != (
            "TOBS", "HOURLY", 1, "degF", "degF", 1, False):
        raise ValueError("Expected observed hourly air temperature in tenths of a degree F")
    if len(series["values"]) != end-start+1:
        raise ValueError("Incomplete hourly window")
    for hour, sample in enumerate(series["values"], start):
        stamp = f"{day} {hour:02d}:00"
        value = sample["value"]
        if (sample["date"] != stamp or sample["qcFlag"] != "V" or sample["origQcFlag"] != "V"
                or value is None or value != sample["origValue"] or value*10 != int(value*10)):
            raise ValueError(f"Invalid hourly record for {stamp}")
        observed = dt.datetime.fromisoformat(stamp).replace(tzinfo=LOCAL)
        yield int(observed.timestamp())*1000, int(value*10)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("cache", type=Path)
    parser.add_argument("--download", action="store_true")
    args = parser.parse_args()
    cache = args.cache.resolve()
    if cache == ROOT or ROOT in cache.parents:
        parser.error("Use a cache outside the checkout")
    station = source(cache/"station.json", f"stations?stationTriplets={SITE}", META, args.download)
    if (station["operator"], station["name"], station["shefId"], station["dataTimeZone"],
            station["elevation"], station["latitude"], station["longitude"]) != (
            "NRCS", "Shadow Mtns", "DWMC1", -8, 3580, Decimal("35.46607"), Decimal("-115.71510")):
        raise ValueError("Station registration changed")
    expected = []
    for day, start, end, digest in WINDOWS:
        query = (f"data?stationTriplets={SITE}&elements=TOBS&duration=HOURLY&periodRef=END"
                 f"&returnFlags=true&returnOriginalValues=true"
                 f"&beginDate={day}%20{start:02d}:00&endDate={day}%20{end:02d}:00")
        row = source(cache/f"{day}.json", query, digest, args.download)
        expected.extend(samples(row, day, start, end))
    lines = [f"        {at}=>.Some({value})," for at, value in expected]
    table = "\n".join(["    match at {", *lines, "        _=>.None", "    }"])
    print(table)
    if table not in (ROOT/"src/tripshadow.blood").read_text():
        raise ValueError("Blood hourly lookup differs from the registered observations")
    print(f"{SITE} UTC-08:00 fixed, {len(expected)} hourly observations verified")


if __name__ == "__main__":
    main()
