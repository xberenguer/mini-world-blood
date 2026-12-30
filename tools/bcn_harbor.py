"""Port Vell and Marina Vela mooring geometry for the PMB1 table.

Public measurements in jcllobet/volta d78d07af, public/data/port and cells.
ICGC 2025 (25 cm) and 2020 (10 cm) orthophoto measurements, CC BY 4.0.
Quay edges (c) OpenStreetMap contributors, ODbL. See BARCELONA-HARBOR.md.
Names, fleet identities, artwork, models and hand-placed boats are excluded.
"""
import hashlib
import json
import math
from pathlib import Path
import struct

from bcn_pack import read_ldn


BERTH_SHA = "15831ccb0519fa570f16c428e5335a7f58b089ab40f90d5c99518d74af25bb83"
FINGER_SHA = "21d2a39394ca5c844d53a8bba707dfadee84c014dcd6b3ccd135647729b8a34b"
PMB_SHA = "0462193496ee290e385b44674ea3498e0eea2daafcac8b16f9269173ffe104ec"
TYPES = ("vacant", "motor", "sail", "catamaran", "fishing", "tender")
MARINAS = ("port-vell", "vela", "reial-club-maritim", "reial-club-nautic",
           "pescadors", "golondrines", "moll-bosch-i-alsina")
# Smallest decimetre offsets keeping the tapered hulls within marine
# polygons and off their neighbours after quantising the source axes.
FIT = {"port-vell-K-01": (-13, -4), "port-vell-K-02": (-15, -6),
       "golondrines-b-01": (6, 4), "reial-club-nautic-B-03": (4, 1),
       "reial-club-nautic-B-12": (-1, 0), "reial-club-maritim-E-26": (-2, 1)}


def _load(path, digest):
    if path.is_symlink() or not path.is_file() or not 64 <= path.stat().st_size < 200_000:
        raise ValueError("invalid marina survey")
    data = path.read_bytes()
    if hashlib.sha256(data).hexdigest() != digest:
        raise ValueError("unrecognised marina survey")
    return json.loads(data)


def _slot(point):
    e, n = point["x"], -point["z"]
    angle = math.radians(point["bearing"])
    de, dn = math.sin(angle), math.cos(angle)
    seen = point["seen"]
    measure = seen or point
    length, beam = measure["length"], measure["beam"]
    if point["mooring"] == "alongside":
        side = {"port": 1, "starboard": -1}[point["side"]]
        space = side*(0.5*beam + 0.62)
        x, y = e + space*dn, n - space*de
    elif point["mooring"] in ("finger", "stern-to"):
        space = 0.5*length + point.get("gap", 0) + 0.25
        x, y = e + space*de, n + space*dn
    else:
        raise ValueError("unknown berth geometry")
    if point.get("bowIn"):
        de, dn = -de, -dn
    code = TYPES.index(seen["type"]) if seen else 0
    code += 8*MARINAS.index(point["marina"])
    a, b = FIT.get(point["id"], (0, 0))
    return (round(10*x)+a, round(10*y)+b, round(32767*de), round(32767*dn),
            round(length*10), round(beam*10), code, round(e*10), round(n*10))


def _quays(data_dir):
    # Keep the directed hard edge only. Seawater is to the right, consistent
    # with the open-coast table. Do not reach into the industrial terminals.
    lines = set()
    for cx in (1, 2, 3):
        for cz in range(1, 6):
            path = data_dir / "cells" / f"{cx}_{cz}.json"
            _, a = read_ldn(path)
            points = a["bank.xy"].reshape(-1, 2)
            for j, kind in enumerate(a["bankkind"]):
                if kind:
                    continue
                start, stop = a["bank.at"][j:j+2]
                pts = points[start:stop].tolist()
                for (e, z), (x, y) in zip(pts, pts[1:]):
                    mid, south = (e+x)*0.5, (z+y)*0.5
                    if not 620 <= mid <= (1630 if south > 2150 else 1490) or not 670 <= south <= 2610:
                        continue
                    edge = tuple(round(k*10) for k in (e, -z, x, -y))
                    if edge[:2] != edge[2:]:
                        lines.add(edge)
    return sorted(lines)


def harbor(data_dir):
    """Little-endian PMB1. Positions are east and north in decimetres."""
    path = Path(data_dir) / "port"
    points = _load(path / "berths.json", BERTH_SHA)["berths"]
    fingers = _load(path / "quay-fingers.json", FINGER_SHA)
    slots = sorted(map(_slot, points), key=lambda v: -(v[0]+v[1]))
    occupied = sum((v[6] & 7) != 0 for v in slots)
    if (len(slots), occupied, len(fingers)) != (572, 476, 88):
        raise ValueError("incomplete marina observations")
    table = bytearray()
    for row in slots:
        table += struct.pack("<hhhhHBBhh", *row)
    for x, z, bearing, length in fingers:
        angle = math.radians(bearing)
        end = (x+length*math.sin(angle), -z+length*math.cos(angle))
        table += struct.pack("<4h", *(round(v*10) for v in (x, -z, *end)))
    quays = _quays(Path(data_dir))
    for edge in quays:
        table += struct.pack("<4h", *edge)
    header = struct.pack("<4s4HI", b"PMB1", len(slots), occupied, len(fingers), len(quays), 16+len(table))
    raw = header + table
    if len(raw) != 11616 or hashlib.sha256(raw).hexdigest() != PMB_SHA:
        raise ValueError("unexpected PMB1 geometry or shoreline")
    return raw
