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
# Local, pinned replay tables may span several distinct storms. The network
# and single-day imports keep their separate 512 KiB limit.
ARCHIVE_BYTES = 611729
# Separate, bounded UTC intervals. No observations are synthesized in the gaps.
INTERVALS = (
    ("2022-01-01T02:30Z", "2022-01-01T05:30Z", 11246,
     "8452ad5125f052183959bbd84356b4babcaf23c7454b36cec5938a93c6e8ed32"),
    ("2023-02-15T07:30Z", "2023-02-15T09:30Z", 5958,
     "196bbb9aed8c65110ba40dba0a6742d913103675ca7a957eb154858f2c12e736"),
    ("2023-02-22T04:00Z", "2023-02-22T14:00Z", 42396,
     "f090126586f4c68546a926f253fa5cc3692c46a0b3361a9bc7f815363143afad"),
    ("2023-03-08T07:30Z", "2023-03-08T09:30Z", 5621,
     "90254ad2a1fc023ff8751dfd9b32a8659ea093a1414733311d69850f44e127d9"),
    ("2023-08-26T22:00Z", "2023-08-27T00:00Z", 6120,
     "7ccf1e65f72e83908fe72bb22cf2df3f99eb5bb31f8d168df3ce0ccfb1baf01c"),
    ("2023-08-28T17:00Z", "2023-08-28T19:00Z", 5645,
     "618f1cf57781bf90f7960d01b4c56910a3700176399db4f9073bcda9991752af"),
    ("2023-09-01T22:00Z", "2023-09-02T03:00Z", 25148,
     "f38277d84638ead5a36c9e8eb74feb3b664f9cb173e904d51c396d1b18613a49"),
    ("2023-09-02T22:00Z", "2023-09-03T00:00Z", 8042,
     "aa86b373d7d1c34afd17855fa89eeaff008cdd7ec0021facf544c16bf37214ee"),
    ("2023-09-03T00:00Z", "2023-09-03T03:00Z", 10721,
     "13c75e909e5b9c01ad44f3aa212b4398b09e5eb5847c392d507f00754e7041da"),
    ("2023-09-07T17:00Z", "2023-09-07T19:00Z", 5242,
     "058d16d16ecb16c56846cf02ae32974a133883f0556224cefa916ec0abd92692"),
    ("2023-09-08T23:00Z", "2023-09-09T01:30Z", 5818,
     "ac8b876fa9ff7a5466a4ac5721cf976e2917de74c83a1f1bd0e5393d91795026"),
    ("2023-09-09T22:00Z", "2023-09-10T00:00Z", 5942,
     "7b0ae53ac142d7b2b8394504388f232372b8796f25b03e6337343e1b4bade1b5"),
    ("2024-01-30T16:30Z", "2024-01-30T18:30Z", 5765,
     "e8b8e626b666ada58fa9515504ffdf2ea61de6441565202259bdfc57e365d284"),
    ("2024-02-03T19:30Z", "2024-02-06T00:00Z", 236585,
     "9a93964c57180656d48f91eb9b91a2beeaa946f0da8bb6a799d6e722423932bf"),
    ("2024-02-06T15:30Z", "2024-02-06T21:00Z", 30339,
     "5cb761e6bbe9c71d7fc372410827a55f16d2ac88f33c12938bec66e7c50d42cf"),
    ("2024-02-09T15:00Z", "2024-02-09T23:00Z", 26801,
     "4bc86c20ccadd623141c39aa5128682425d9cd8b964dd8be33d122f280f15306"),
    ("2024-02-10T22:30Z", "2024-02-13T00:00Z", 138375,
     "46689463e538f7147a03e4f34582fb4655e0bc2ae0d9e12ec33ed539e81511d8"),
    ("2024-02-13T16:30Z", "2024-02-13T18:30Z", 5833,
     "04d189c39058e75e5d7c6fd6a709deaa1605dac115a397d5121a9313f53eedc4"),
    ("2024-03-03T16:30Z", "2024-03-03T19:30Z", 14104,
     "3ef98eb031ae0280818604d4c89c5d8910d1ef8f973a80d1e18ac01f267bc060"),
    ("2026-03-12T20:30Z", "2026-03-12T22:30Z", 5914,
     "9f6f0c8d0b1739d387a6d0f1dc5b76a0039ea02f9ac6dfde2bb03b4f8b89ef6f"),
    ("2026-03-16T20:30Z", "2026-03-16T22:30Z", 6558,
     "b30a2110f84a2e55c5ce50d22ad04571195fb12f7bbe2dbd7f5e8734b63d5b46"),
    ("2026-03-20T20:30Z", "2026-03-20T22:30Z", 5656,
     "0d3d9256a20772e8be31ebd8557649e578a4d4ec5adcd54a9119e423655df155"),
)
REPLAY = "0162347e823f3ac9bcd420def5eb9b8286bf120751186eb0c6b216d746b48541"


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


def validate(raw, start, end, *, archive=False):
    limit = ARCHIVE_BYTES if archive else MAX_BYTES
    if not len(HEADER) < len(raw) <= limit or not raw.startswith(HEADER) or not raw.endswith(b"\n"):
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
    if not counts or max(counts.values()) > (512 if archive else 448):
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
    if len(joined) != ARCHIVE_BYTES or sha256(joined).hexdigest() != REPLAY:
        raise ValueError("Unexpected replay edition")
    return validate(bytes(joined), INTERVALS[0][0], INTERVALS[-1][1], archive=True)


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
