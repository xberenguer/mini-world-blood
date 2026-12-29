#!/usr/bin/env python3
"""Obtain the regional viewer's fixed public reporting network for replay."""
import argparse
from collections import Counter
from datetime import datetime, timedelta, timezone
from hashlib import sha256
import os
from pathlib import Path
import re
from tempfile import NamedTemporaryFile
import time
from urllib.parse import urlencode
from urllib.request import Request, urlopen

ROOT = Path(__file__).resolve().parents[2]
UTC = timezone.utc
ENDPOINT = "https://mesonet.agron.iastate.edu/cgi-bin/request/asos.py"
STATIONS = "LAX,SMO,CQT,VNY,BUR,LGB,HHR,FUL,SNA,ONT,POC,RAL,SBD,RIV,EMT,CNO,VCV,DAG,BYS,EDW,PMD,L35,TOA,AJO,CCB,WHP,SLI,HND,LAS,VGT,LSV,BVU"
FIELDS = "skyc1,skyc2,skyc3,skyc4,skyl1,skyl2,skyl3,skyl4,wxcodes,sknt,drct,gust,tmpf,vsby,p01i"
HEADER = ("station,valid,"+FIELDS+"\n").encode()
MAX_BYTES = 524288
# Four separate, bounded intervals. No observations are synthesized in the gaps.
INTERVALS = (
    ("2022-01-01T02:30Z", "2022-01-01T05:30Z", 11246,
     "8452ad5125f052183959bbd84356b4babcaf23c7454b36cec5938a93c6e8ed32"),
    ("2024-02-03T19:30Z", "2024-02-06T00:00Z", 236585,
     "9a93964c57180656d48f91eb9b91a2beeaa946f0da8bb6a799d6e722423932bf"),
    ("2024-02-09T15:00Z", "2024-02-09T23:00Z", 26801,
     "4bc86c20ccadd623141c39aa5128682425d9cd8b964dd8be33d122f280f15306"),
    ("2024-02-10T22:30Z", "2024-02-13T00:00Z", 138375,
     "46689463e538f7147a03e4f34582fb4655e0bc2ae0d9e12ec33ed539e81511d8"),
)
REPLAY = "f9708114739093268f19cda069b59f3392c41404cff426a701c8296f566afd07"


def endpoint(start, end):
    # Match the first capture's comma-delimited request exactly.
    if (start, end) == INTERVALS[0][:2]:
        return (f"{ENDPOINT}?station={STATIONS}&data={FIELDS}&sts={start}&ets={end}"
                "&tz=Etc%2FUTC&format=onlycomma&latlon=no&missing=M&trace=T&report_type=3,4")
    opts = dict(station=STATIONS, data=FIELDS.split(","), sts=start, ets=end, tz="Etc/UTC",
                format="onlycomma", latlon="no", elev="no", missing="M", trace="T",
                direct="no", report_type="3,4")
    return ENDPOINT+"?"+urlencode(opts, doseq=True)


def bounds(at):
    """UTC calendar day and previous 90 minutes, as in the browser."""
    midnight = datetime.fromtimestamp(at, UTC).replace(hour=0, minute=0, second=0, microsecond=0)
    return tuple(dt.strftime("%Y-%m-%dT%H:%MZ") for dt in
                 (midnight-timedelta(minutes=90), midnight+timedelta(days=1)))


def validate(raw, start, end):
    if not len(HEADER) < len(raw) <= MAX_BYTES or not raw.startswith(HEADER) or not raw.endswith(b"\n"):
        raise ValueError("Incomplete regional station table")
    stations = set(STATIONS.split(","))
    counts = Counter()
    for line in raw[len(HEADER):].decode("ascii").splitlines():
        keys = line.split(",")
        if len(keys) != 17 or keys[0] not in stations or not re.fullmatch(r"[A-Za-z0-9.,+ /:-]{20,256}", line):
            raise ValueError("Unexpected report or column")
        dt = datetime.strptime(keys[1], "%Y-%m-%d %H:%M")
        if not start <= dt.strftime("%Y-%m-%dT%H:%MZ") < end:
            raise ValueError("Outside the requested observation window")
        counts[keys[0]] += 1
    if not counts or max(counts.values()) > 384:
        raise ValueError("Invalid number of observations")
    return raw


def fetch(start, end):
    link = endpoint(start, end)
    request = Request(link, headers={"User-Agent":"Mini World regional observations/1.0",
                                     "Accept-Encoding":"identity"})
    with urlopen(request, timeout=35) as response:
        if response.status != 200 or response.geturl() != link:
            raise ValueError("Unexpected weather service response")
        return validate(response.read(MAX_BYTES+1), start, end)


def external(path):
    if path.is_symlink() or path.resolve().is_relative_to(ROOT):
        raise ValueError("Use a path outside the checkout")


def write(path, data):
    external(path)
    if path.exists():
        raise ValueError("Choose a fresh file")
    with NamedTemporaryFile(dir=path.parent) as part:
        part.write(data)
        part.flush()
        os.link(part.name, path)


def replay(cache=None, offline=False):
    if offline and not cache:
        raise ValueError("Offline replay needs the original cached inputs")
    if cache is not None:
        external(cache)
        if not offline:
            cache.mkdir(exist_ok=True, parents=True)
    joined = bytearray(HEADER)
    requested = False
    for start, end, size, sha in INTERVALS:
        entry = cache / (sha+".csv") if cache is not None else None
        if entry is not None and (entry.exists() or entry.is_symlink()):
            if not entry.is_file() or entry.is_symlink() or entry.stat().st_size != size:
                raise ValueError("Invalid cache entry")
            raw = validate(entry.read_bytes(), start, end)
        else:
            if offline:
                raise ValueError("Missing pinned observation file")
            if requested:
                time.sleep(2)
            requested = True
            raw = fetch(start, end)
        if len(raw) != size or sha256(raw).hexdigest() != sha:
            raise ValueError("IEM archive revision differs from the checked replay")
        if entry is not None and not entry.exists():
            write(entry, raw)
        joined.extend(raw[len(HEADER):])
    if len(joined) != 412707 or sha256(joined).hexdigest() != REPLAY:
        raise ValueError("Unexpected replay edition")
    return bytes(joined)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("output", type=Path)
    group = parser.add_mutually_exclusive_group(required=True)
    group.add_argument("--at", type=int, help="Select a UTC day by Unix seconds")
    group.add_argument("--now", action="store_true", help="Fetch current reports once")
    group.add_argument("--replay", action="store_true", help="Rebuild the checked bundled replay")
    parser.add_argument("--cache", type=Path, help="External directory for checked replay inputs")
    parser.add_argument("--offline", action="store_true", help="Rebuild only from cached inputs")
    args = parser.parse_args()
    external(args.output)
    if args.output.exists():
        parser.error("Choose a fresh destination")
    if args.replay:
        data = replay(args.cache, args.offline)
    else:
        if args.cache or args.offline:
            parser.error("Only the pinned replay can use a cache")
        stamp = int(time.time()) if args.now else args.at
        if stamp < 1577836800 or stamp > time.time():
            parser.error("Choose an observed time from 2020 to the present")
        data = fetch(*bounds(stamp))
    write(args.output, data)
    print(args.output.name, len(data.splitlines())-1, len(data), sha256(data).hexdigest())


if __name__ == "__main__":
    main()
