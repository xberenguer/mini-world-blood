"""Pack the dated TMB 24 departures that actually use Passeig de Gràcia.

Font: TMB, dades actualitzades el 23/11/2026
Source tables: public/data/transit/ in https://github.com/jcllobet/volta
revision d78d07af602aa2295417fef90162f32a3bea2702. Read only numeric
schedule and survey fields, without an account or network connection.
"""

from collections import defaultdict
from datetime import date
from hashlib import sha256
from itertools import accumulate
import json
from pathlib import Path
import struct


PINS = {
    "net.json": (536769, "2626a23a1498386e1f72f308861f24663f0b8d8b33d9ead645837fd2de3ad068"),
    "bus.json": (2258613, "76cc170366b1db0d8be6cd369a00dc16520c264996c749fa3507acda4203a81e"),
    "buspath.json": (960204, "268770235b02861ab99de2bf352b708e0d1d5e05a1942d5dfad48a857222202c"),
}


def _read(directory, name):
    path = Path(directory) / "transit" / name
    size, pin = PINS[name]
    if path.is_symlink() or path.stat().st_size != size:
        raise ValueError(f"wrong file for TMB schedule: {name}")
    data = path.read_bytes()
    if sha256(data).hexdigest() != pin:
        raise ValueError(f"unrecognized TMB release: {name}")
    return json.loads(data)


def _check_pattern(net, bus, paths, i):
    line, direction, shape, _, steps, lengths = bus["patterns"][i]
    route = net["lines"][line]
    if (route["op"], route["id"], direction, route["length"]) != ("tmb", "24", 0, 12):
        raise ValueError("route or vehicle changed")
    # Half-metre second differences, east and south from Plaça Catalunya.
    x, z = (list(accumulate(accumulate(seq))) for seq in paths[shape])
    if (list(accumulate(steps[:5])) != [488, 220, 221, 222, 223] or
            list(accumulate(lengths[:5])) != [0, 462, 715, 976, 1374] or
            (x[0], z[0], x[14], z[14]) != (-194, -124, -1564, -1924)):
        raise ValueError("recheck the measured bus path")
    return list(zip(x[:15], z[:15]))


def transit(data_dir):
    """Return a 950-byte BC24 table, including the complete service calendar."""
    net, bus, paths = (_read(data_dir, name) for name in PINS)
    if _check_pattern(net, bus, paths, 25) != _check_pattern(net, bus, paths, 27):
        raise ValueError("the two approaches no longer coincide")

    # Unlike those two patterns, 29 misses the central stops via Llúria.
    # Do not turn the four diverted dates into ordinary weekday service.
    runs = defaultdict(list)
    for profile, service, deltas in bus["trips"]:
        pattern, times = bus["profiles"][profile]
        if pattern not in (25, 27):
            continue
        # Pg de Gràcia–Diagonal is the next actual timepoint. The
        # intervening -1 fields have no timetable precision to preserve.
        if times[:8] != [0, 0, -1, 0, -1, 0, -1, 0] or times[8] % 60:
            raise ValueError("review intermediate timing")
        duration = times[8] // 60
        for sec in accumulate(deltas):
            if sec % 60 or not 0 <= sec < 86400 or not 5 <= duration <= 15:
                raise ValueError("unsupported bus time")
            runs[service].append((sec // 60, duration))

    days = bus["days"]["tmb"]
    keys = (27, 1, 19)
    calendar = bytearray()
    for i in days["day"]:
        match = set(days["sets"][i]) & {27, 1, 19, 28}
        if len(match) != 1:
            raise ValueError("ambiguous TMB calendar")
        service = match.pop()
        calendar.append(0 if service == 28 else keys.index(service) + 1)

    counts = [len(runs[key]) for key in keys]
    start = date(2026, 11, 23)
    epoch = (start - date(1970, 1, 1)).days
    if (days["first"] != start.strftime("%Y%m%d") or len(calendar) != 240 or
            calendar.count(0) != 4 or counts != [134, 106, 99]):
        raise ValueError("unsupported BC24 calendar")
    table = bytearray(struct.pack("<4s7I", b"BC24", 1, epoch, len(calendar), *counts, 1374))
    table.extend(calendar)
    for key in keys:
        trips = sorted(runs[key])
        for (a, ha), (b, hb) in zip(trips, trips[1:]):
            if b - a < 6 or b + hb - a - ha < 2:
                raise ValueError("insufficient stop separation")
        for minutes, duration in trips:
            table.extend(struct.pack("<H", minutes | duration << 11))
    return bytes(table)
