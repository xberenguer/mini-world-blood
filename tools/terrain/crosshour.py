"""Check or regenerate the dated directional requests for the illustrated arterials.

Use the six local TRINA PDFs and their pdftotext -layout companions as
described in docs/ARTERIALS.md. No network access, clock or game output is
involved in the transcription. Optional audit files are read only to verify
the observed columns. They never contribute to the generated code.
"""

import argparse
import csv
import json
import re
from datetime import date, timedelta
from hashlib import sha256
from pathlib import Path

OUTPUT = Path(__file__).resolve().parents[2] / "src" / "crosshourdata.blood"

# Printed directions may have a different order from the simulation lanes.
# File stems without a prefix identify the 2023 *archive*, not a survey year.
STATIONS = {
    "0037064": (6, "WE", "EW", "270ft E of Procyon St"),
    "0030576": (8, "WE", "EW", "425ft E of Koval Ln"),
    "0030835": (10, "SN", "SN", "135ft S of Tony Bennett Way"),
}
PINS = {
    "0037064": (
        "ff217c92bd4fbccca729b3df0f5d09c0d50c815ed6d40b4c29500b07835bc6ac",
        "87c5057ee71b8714e57932f0dd5564eef39dcea3d10a70b6c44efbcc662c706f",
    ),
    "0030576": (
        "7de51ce728f2d8b1ae79f19643360f0193971bd04f6a4605349d236a7a0cbdc5",
        "74ae12372777c187dac5ba308acc44b0996dac281696e13290933e9127d1bf47",
    ),
    "0030835": (
        "d958d43aca444ce40e9d0098f8eec6c02ae5bd52faa4fa92f787e866dbcd8521",
        "0eab4991b72c54aba8d3dc28eb86d9d7aff854717ad69f474337450cd864be09",
    ),
    "2022-0037064": (
        "7434888ed48b7f83d6e19d7a91c64b6c632e113ebdf22bc1c9dfb4e365a6739f",
        "4be5676a5f69a25d340b44a6e2fa64b59edbd51039c8935b2e8ba6d4f057c1d0",
    ),
    "2022-0030576": (
        "b9d79d0723d25e15e4947979fd5031c5cf6adf05f30cf36bba1c422b8ed795a9",
        "00a0cea9ce831c2a94858026ba6bcc01852a8ccae55876ab70d45b61c6c8219c",
    ),
    "2022-0030835": (
        "dd5e6a7face899d15b981a7f9b22f09e686e89ec187ede24f3ec079e9c89f1aa",
        "91c8e26072e62b92438ab6d3670c65d27a8da654e6fd5e967439acfc67cc7729",
    ),
}
MONTH = [
    "Jan",
    "Feb",
    "Mar",
    "Apr",
    "May",
    "Jun",
    "Jul",
    "Aug",
    "Sep",
    "Oct",
    "Nov",
    "Dec",
]
DAY = ["Sun", "Mon", "Tue", "Wed", "Thu", "Fri", "Sat"]


def require(condition, what):
    if not condition:
        raise ValueError(f"Invalid arterial survey ({what})")


def page(lines, printed):
    labels = re.findall(
        r"([A-Z][a-z]{2}),\s+([A-Z][a-z]{2}) (\d{1,2}), (20\d\d)", lines[0]
    )
    days = [date(int(y), MONTH.index(m) + 1, int(d)) for _, m, d, y in labels]
    require([a[0] for a in labels] == DAY and days[0].weekday() == 6, "calendar")
    require(
        all(d == days[0] + timedelta(i) for i, d in enumerate(days)), "date sequence"
    )
    require(lines[1].split() == ["Road", *printed] * 7, "direction headings")
    positions = [m.start() for m in re.finditer(rf"\b{printed[0]}\b", lines[1])]
    cells = [{} for _ in days]
    require(len(lines) == 27, "page length")
    for h, line in enumerate(lines[2:]):
        label = "Total" if h == 24 else f"{h:02}:00"
        require(line.split(maxsplit=1)[0] == label, "hour heading")
        values = list(re.finditer("[0-9][0-9,]*", line[9:]))
        require(len(values) % 3 == 0, f"incomplete triplet at {label}")
        for j in range(0, len(values), 3):
            # Anchor the first direction to its printed heading, so a blank
            # date cannot shift the next occupied column into its place.
            match = values[j + 1]
            x = 9 + (match.start() + match.end()) / 2
            cols = [i for i, pos in enumerate(positions) if abs(pos - x) <= 8]
            require(len(cols) == 1, f"ambiguous day at {label}")
            col = cells[cols[0]]
            total, a, b = [int(m[0].replace(",", "")) for m in values[j : j + 3]]
            require(a + b == total and h not in col, f"direction sum at {label}")
            col[h] = (a, b)
    for d, col in zip(days, cells, strict=True):
        if not col:
            continue
        printed_total = col.pop(24, None)
        require(
            printed_total == tuple(map(sum, zip(*col.values()))), f"daily total {d}"
        )
        if len(col) == 24:
            yield (
                d,
                {k: tuple(col[h][j] for h in range(24)) for j, k in enumerate(printed)},
            )


def extract(folder):
    days = {}
    for stem, (pdf, text) in PINS.items():
        site = stem[-7:]
        _, printed, _, location = STATIONS[site]
        raw = (folder / f"{stem}.txt").read_bytes()
        require(sha256((folder / f"{stem}.pdf").read_bytes()).hexdigest() == pdf, stem)
        require(sha256(raw).hexdigest() == text, f"{stem} layout")
        doc = raw.decode("utf-8")
        require(site + "," in doc and location in doc, f"{stem} location")
        lines = doc.splitlines()
        for i, line in enumerate(lines):
            if "Sun," not in line:
                continue
            for d, readings in page(lines[i : i + 27], printed):
                require((site, d) not in days, "duplicate day")
                days[site, d] = readings
    require(len(days) == 30, "station-day inventory")
    return days


def audit(folder, days):
    reference = {
        (s, d.isoformat(), h, k): n
        for (s, d), day in days.items()
        for k, row in day.items()
        for h, n in enumerate(row)
    }
    with (folder / "passages.csv").open(newline="") as stream:
        observations = [
            (
                r["ndot"],
                r["local_date"],
                int(r["local_hour_start"]),
                r["direction"],
                int(r["observed"]),
            )
            for r in csv.DictReader(stream)
        ]
    require(
        len(observations) == len(reference)
        and {r[:4]: r[4] for r in observations} == reference,
        "passage observations",
    )
    chart = json.loads((folder / "chart.json").read_text())
    seen = set()
    for record in chart:
        key = record["site"], date.fromisoformat(record["date"])
        require(key in days and key not in seen, "chart date")
        seen.add(key)
        actual = record["directions"]
        for k, row in days[key].items():
            require(tuple(actual[k][0]) == row, "directional observation")
        require(
            actual["Both"][0] == list(map(sum, zip(*days[key].values()))),
            "combined observation",
        )
    require(seen == days.keys(), "chart coverage")


def blood(days):
    years = [d.year for _, d in days]
    lines = [
        "namespace projector",
        "",
        "// Generated by tools/terrain/crosshour.py from six Nevada DOT TRINA",
        "// hourly reports. Pacific local date, then 24 counts per direction.",
        "// Missing observations use -1. Zero is a valid measured count.",
        "fn cross_observed(lane:i32,d:VegasTime)->i32 {",
        f"    if d.year<{min(years)} || d.year>{max(years)} || lane<6 || lane>11 ||",
        "            d.month<1 || d.month>12 || d.day<1 || d.day>31 || d.hour<0 || d.hour>=24 {return -1}",
        "    let index=(d.hour+24*(lane%2)).to_u64()",
        "    let date=d.year*10000+d.month*100+d.day",
        "    match lane/2 {",
    ]
    for site, (lane, _, order, _) in STATIONS.items():
        lines.append(f"        // {site} {order[0]} then {order[1]}")
        lines.append(f"        {lane // 2}=>match date {{")
        for (station, d), pair in sorted(days.items()):
            if station != site:
                continue
            rows = [list(map(str, pair[dr])) for dr in order]
            rows[0][0] += "i32"
            lines += [
                f"            {d:%Y%m%d}=>{{let counts=[",
                "                " + ",".join(rows[0]) + ",",
                "                " + ",".join(rows[1]) + "]",
                "                counts[index]},",
            ]
        lines += ["            _=> -1,", "        },"]
    lines += ["        _=> -1,", "    }", "}"]
    return "\n".join(lines) + "\n"


def main():
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument("folder", type=Path)
    cli.add_argument(
        "--audit",
        action="store_true",
        help="verify the two private observation exports",
    )
    cli.add_argument(
        "--write", action="store_true", help="replace only the generated Blood table"
    )
    args = cli.parse_args()
    days = extract(args.folder)
    text = blood(days)
    if args.audit:
        audit(args.folder, days)
    if args.write:
        OUTPUT.write_text(text, encoding="ascii")
    require(OUTPUT.read_bytes() == text.encode("ascii"), "generated source differs")
    print(
        f"{len(days)} complete station-days, {len(days) * 48} hourly direction counts"
    )
    for site in STATIONS:
        series = [day for (s, _), day in days.items() if site == s]
        print(
            site,
            len(series),
            "days,",
            sum(sum(x) for day in series for x in day.values()),
            "vehicles",
        )


if __name__ == "__main__":
    main()
