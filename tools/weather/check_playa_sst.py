"""Recompute the twelve Playa comparison temperatures from a local NDBC archive."""
import argparse
from datetime import datetime, timezone
from decimal import Decimal
import gzip
import hashlib
from pathlib import Path
import re
import statistics

SOURCE = "https://www.ndbc.noaa.gov/data/historical/stdmet/46221h2024.txt.gz"
SHA256 = "6ffd5a2dc07ab5c937e1d07497510dfa734ad8755dd456a1c961c54dc9b31015"
BLOOD = Path(__file__).resolve().parents[2] / "src" / "labeachseason.blood"


def compare(path):
    if path.is_symlink() or not path.is_file() or not 18 <= path.stat().st_size <= 393216:
        raise ValueError(f"Expected a local copy of {SOURCE}")
    with gzip.open(path, "rb") as archive:
        body = archive.read(2400001)
    if len(body) != 1539700 or hashlib.sha256(body).hexdigest() != SHA256:
        raise ValueError("The NDBC data changed. Review the edition before updating the reference.")
    header, units, *rows = body.decode("ascii").splitlines()
    if header.split()[14] != "WTMP" or units.split()[14] != "degC":
        raise ValueError("Unexpected station temperature or units")
    months = [[] for _ in range(12)]
    previous = None
    for row in rows:
        fields = row.split()
        when = datetime(*map(int, fields[:5]), tzinfo=timezone.utc)
        value = Decimal(fields[14])
        if len(fields) != 18 or when.year != 2024 or (previous and when <= previous) or not 0 <= value <= 35:
            raise ValueError(f"Unexpected station reading at {when}")
        months[when.month - 1].append(value)
        previous = when
    table = re.search(r"const PLAYA_SST_2024:\[f64;12\]=\[([^]]+)\]", BLOOD.read_text())
    if not table or list(map(Decimal, table.group(1).split(","))) != list(map(statistics.median, months)):
        raise ValueError("The monthly medians do not match the Blood table")
    for month, values in enumerate(months, 1):
        print(f"{month:02}  {len(values):4} reports  median {statistics.median(values):.1f} C")
    print(f"{len(rows)} UTC reports verified against the 2024 NDBC 46221 reference")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("archive", type=Path, help=f"Local copy of {SOURCE}")
    compare(parser.parse_args().archive)
