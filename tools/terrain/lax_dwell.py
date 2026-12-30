"""Reproduce LAX hourly domestic gate curves from a local, pinned BTS archive.

Compute adjacent arrival/departure pairs in memory. Print aggregates only.
No observations or individual identifiers are written to disk. See LAX-STANDS.md.
"""
import argparse
from collections import Counter, defaultdict
import csv
import hashlib
from itertools import accumulate
from pathlib import Path
import re
import statistics
import zipfile


DIGEST = "df860a15cf6fa004db86f9449bd17650492b10f0e3854a55acfcb517186f87b0"
DAY = 1440
SOURCE = Path(__file__).resolve().parents[2] / "src/laxvisits.blood"


def minutes(hhmm):
    h, m = divmod(int(hhmm), 100)
    if h < 0 or h > 24 or m > 59 or (h == 24 and m):
        raise ValueError("Invalid HHMM in BTS data")
    return h * 60 + m


def airport_lines(data):
    yield data.readline().decode()
    for line in data:
        if b'"LAX"' in line:
            yield line.decode()


def pairs(path):
    if hashlib.sha256(path.read_bytes()).hexdigest() != DIGEST:
        raise ValueError("Unexpected edition of the BTS reporting carrier archive")
    counts = Counter()
    visits = defaultdict(list)
    with zipfile.ZipFile(path) as archive:
        name, = [n for n in archive.namelist() if n.endswith(".csv")]
        with archive.open(name) as data:
            for row in csv.DictReader(airport_lines(data)):
                if (row["Dest"] == "LAX") == (row["Origin"] == "LAX"):
                    continue
                counts["flights"] += 1
                if float(row["Cancelled"]) or float(row["Diverted"]):
                    counts["cancelled or diverted"] += 1
                    continue
                identity = (row["Reporting_Airline"], row["Tail_Number"])
                if not all(identity):
                    raise ValueError("Missing pairing key in BTS data")
                # BTS dates identify the scheduled departure. Recover the
                # nominal arrival date closest to the elapsed time, allowing
                # the difference between local time zones. Apply the actual
                # delay, then verify against the reported local wall clock.
                stamp = (int(row["DayofMonth"]) - 1) * DAY + minutes(row["CRSDepTime"])
                arrival = row["Dest"] == "LAX"
                if arrival:
                    at = minutes(row["CRSArrTime"])
                    stamp = at + DAY * round((stamp + float(row["CRSElapsedTime"]) - at) / DAY)
                event = "Arr" if arrival else "Dep"
                stamp += round(float(row[event + "Delay"]))
                if (stamp - minutes(row[event + "Time"])) % DAY:
                    raise ValueError("Inconsistent local time in BTS data")
                visits[identity].append((stamp, arrival))

    stays = []
    for (carrier, _), events in visits.items():
        events.sort()
        for i, (start, arrival) in enumerate(events):
            # Sept 2 through 29. Both ends have an extra day of input.
            if not arrival or not DAY <= start < 29 * DAY:
                continue
            counts["eligible arrivals"] += 1
            if i + 1 == len(events) or events[i + 1][1]:
                counts["unpaired"] += 1
                continue
            end = events[i + 1][0]
            if not 10 <= end - start <= DAY:
                counts["outside duration limit"] += 1
                continue
            stays.append((carrier, start, end))
    print(dict(counts))
    return stays


def check(stays):
    arrivals = [0] * 24
    departures = [0] * 24
    overnight = 0
    for _, start, end in stays:
        arrivals[start // 60 % 24] += 1
        departures[end // 60 % 24] += 1
        overnight += end // DAY - start // DAY
    inbound = list(accumulate(arrivals, initial=0))
    outbound = list(accumulate(departures, initial=-overnight))
    totals = [a - b for a, b in zip(inbound, outbound)]
    operators = Counter(carrier for carrier, _, _ in stays)
    share = round(1000 * operators["WN"] / (operators["WN"] + operators["B6"]))
    text = SOURCE.read_text()
    for label, values in [("inbound", inbound), ("outbound", outbound)]:
        span = text.split(f"fn lax_{label}()", 1)[1].split("{", 1)[1].split("}", 1)[0]
        numbers = [int(x) for x in re.findall(r"-?\d+", span.replace("i64", ""))]
        if values != numbers:
            raise ValueError(f"Review {label} curve, observed {values}")
    if f"const LAX_TURNS:i64={len(stays)}" not in text or f"roll%1000<{share}" not in text:
        raise ValueError("Review LAX turn count or Terminal 1 mix")
    print("Paired", len(stays), "overnight", overnight,
          "median minutes", statistics.median(b - a for _, a, b in stays))
    print("Paired WN", operators["WN"], "B6", operators["B6"])
    for value in [max(totals), min(totals)]:
        print(f"Local hour {totals.index(value):02d}, average occupancy {value / 28:.2f}")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("archive", type=Path)
    check(pairs(parser.parse_args().archive))
