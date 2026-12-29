"""Build the independent LA to Las Vegas return. See docs/world/I15RETURN.md."""
import argparse
import csv
import hashlib
import json
import math
from pathlib import Path
import struct

from pyproj import Transformer

# © OpenStreetMap contributors (ODbL 1.0). Query order is driving order.
SOURCE = "16b67bd68f3b2e74398ca714b82a9e8628129e2116a7cf2a5f3da0535d7e510a"
SHA256 = "bf4fc5c39a4e35ded75446a3869057083ddb85ada461d170ef7b6009b472e832"
UTM = Transformer.from_crs(4326, 32611, always_xy=True)
HEADER = struct.Struct("<4s15I")
RECORD = struct.Struct("<III")
STARTS = (398815190, 858902623, 866279995, 35737764, 156927268, 674641384, 14282644, 27831417)
# Explicit junctions. A geometric intersection or a nearby ramp is not a join.
SIGNS = {
    186076371: {"turn:lanes:forward": "||right"},
    858902623: {"destination:ref": "US 101 South;I 10 East;I 5 South"},
    120374579: {"junction:ref": "1D", "destination:ref": "I 10 East"},
    156927268: {"junction:ref": "58A", "destination:ref": "I 15 North"},
    14282644: {"junction:ref": "38", "destination": "Flamingo Road"},
    1436311006: {"junction:ref": "38", "destination": "Flamingo Road East"},
}


def survey(source):
    ids = Path(__file__).with_suffix(".ql").read_text().split("way(id:")[1].split(")->.r;")[0]
    order = [int(k) for k in ids.split(",")]
    items = sorted(json.loads(source.read_bytes())["elements"], key=lambda x: (x["type"], x["id"]))
    raw = json.dumps(items, sort_keys=True, separators=(",", ":")).encode()
    digest = hashlib.sha256(raw).hexdigest()
    if digest != SOURCE:
        raise ValueError(f"check the dated OSM survey: {digest}")
    ways = {w["id"]: w for w in items if w["type"] == "way"}
    if len(order) != len(set(order)) or not set(order) <= ways.keys():
        raise ValueError("missing or repeated way")
    nodes = {w["id"]: w["tags"] for w in items if w["type"] == "node"}
    turns = [w for w in items if w["type"] == "relation"]
    return [ways[k] for k in order], nodes, turns


def restrictions(ways, turns):
    """This dated extract contains only unconditional prohibitions."""
    ids = [w["id"] for w in ways]
    for rule in turns:
        first, *via, last = rule["members"]
        if (not rule["tags"]["restriction"].startswith("no_") or
                first["role"] != "from" or last["role"] != "to" or not via or
                any(m["role"] != "via" for m in via)):
            raise ValueError(f"review restriction {rule['id']}")
        if first["ref"] not in ids:
            continue
        i = ids.index(first["ref"])
        if len(via) == 1 and via[0]["type"] == "node":
            forbidden = (ways[i]["nodes"][-1] == via[0]["ref"] and
                         ids[i+1:i+2] == [last["ref"]])
        elif all(m["type"] == "way" for m in via):
            forbidden = ids[i+1:i+2+len(via)] == [m["ref"] for m in via + [last]]
        else:
            raise ValueError(f"review via members {rule['id']}")
        if forbidden:
            raise ValueError(f"prohibited turn {rule['id']}")


def direction(k, t, stage):
    if (t.get("toll") == "yes" or t.get("hov") == "designated" or
            any(key in t for key in ("access", "vehicle", "motor_vehicle", "motorcar"))):
        raise ValueError(f"check passenger access {k}")
    if any(t.get(key) != value for key, value in SIGNS.get(k, {}).items()):
        raise ValueError(f"wrong destination or turn {k}")
    broadway = t.get("name") == "North Broadway"
    if t["oneway"] != ("no" if broadway else "yes"):
        raise ValueError(f"wrong travel direction {k}")
    road = t["highway"]
    refs = t.get("ref", "").replace("I-", "I ").split(";")
    if stage == 0:
        ok = broadway or t.get("name") in ("West Aliso Street", "East Aliso Street")
    elif stage == 7:
        ok = t.get("name") == "West Flamingo Road"
    elif stage in (1, 4, 6) or k == 120374579:
        ok = road == "motorway_link"
    elif stage == 2:
        ok = road == "motorway" and ("US 101" in refs or refs == ["US 99 Hist"])
    else:
        ok = road == "motorway" and ("I 10" if stage == 3 else "I 15") in refs
    if not ok:
        raise ValueError(f"wrong carriageway {k}")


def path(ways, nodes, turns):
    restrictions(ways, turns)
    stage = -1
    line = []
    for way in ways:
        k = way["id"]
        if k in STARTS:
            stage += 1
            if k != STARTS[stage]:
                raise ValueError(f"wrong stage {k}")
        direction(k, way["tags"], stage)
        part = []
        for node, p in zip(way["nodes"], way["geometry"], strict=True):
            t = nodes.get(node, {})
            if any(key in t for key in ("access", "motor_vehicle", "motorcar", "barrier")):
                raise ValueError(f"review access at node {node}")
            part.append((UTM.transform(p["lon"], p["lat"]), node, stage, k))
        if line:
            if line[-1][:2] != part[0][:2]:
                raise ValueError(f"disconnected at way {k}")
            line.pop()
        line.extend(part)
    if (stage != 7 or line[1][1] != 3698056031 or line[-2][1] != 13060798868 or
            len(set(row[1] for row in line)) != len(line)):
        raise ValueError("unexpected endpoint or repeated junction")
    return line[1:-1]


def along(p, q, d):
    length = math.dist(p, q)
    if not 0 < d < length:
        raise ValueError("short turn approach")
    return tuple(x + (y - x) * d / length for x, y in zip(p, q))


def rounded(line):
    # Begin clear of a crosswalk and stop before the Las Vegas Blvd signal.
    yield along(line[0][0], line[1][0], 12), line[0][2:]
    for i, (p, node, stage, k) in enumerate(line[1:-1], 1):
        a, b = line[i-1][0], line[i+1][0]
        d, e = math.dist(a, p), math.dist(p, b)
        if d > 5000:
            yield along(a, p, d/2), line[i-1][2:]
        cos = sum((y-x)*(z-y) for x, y, z in zip(a, p, b)) / (d*e)
        if cos >= math.cos(math.radians(12)):
            yield p, (stage, k)
            continue
        # The right turn from N Broadway onto W Aliso is the only square
        # corner. Split short ramp bends at the same half-turn convention.
        if node == 122909086:
            trim, steps = 8.0, 10
        elif cos >= math.cos(math.radians(26)):
            trim, steps = min(6.0, 0.39*d, 0.39*e), 2
        else:
            raise ValueError(f"unexpected sharp corner at {node}")
        start, end = along(p, a, trim), along(p, b, trim)
        for j in range(steps + 1):
            t = j / steps
            q = tuple((1-t)**2*x + 2*t*(1-t)*y + t*t*z for x, y, z in zip(start, p, end))
            yield q, (line[i-1][2:] if t < .5 else (stage, k))
    yield along(line[-1][0], line[-2][0], 8), line[-1][2:]


def vertices(line):
    rows = []
    metres = 0.0
    previous = None
    for p, (stage, k) in rounded(line):
        if previous is not None:
            metres += math.dist(previous, p)
        rows.append((round(metres*100), round(p[0]*100), round(p[1]*100), stage, k))
        previous = p
    return rows


def pack(rows):
    starts = [next(i for i, r in enumerate(rows) if r[3] == s) for s in range(8)]
    header = HEADER.pack(b"I15N", 32611, 2026, 100, RECORD.size, len(rows), rows[-1][0],
                         HEADER.size, *starts)
    return header + b"".join(RECORD.pack(m | (s << 29), e, n) for m, e, n, s, _ in rows)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("source", type=Path)
    parser.add_argument("output", type=Path)
    parser.add_argument("--csv", type=Path)
    args = parser.parse_args()
    rows = vertices(path(*survey(args.source)))
    data = pack(rows)
    digest = hashlib.sha256(data).hexdigest()
    if digest != SHA256:
        raise ValueError(f"check projection and route before publishing: {digest}")
    if args.csv and (args.csv.exists() or args.csv.resolve() == args.output.resolve()):
        raise FileExistsError(args.csv)
    with args.output.open("xb") as output:
        output.write(data)
    if args.csv:
        with args.csv.open("x", newline="") as f:
            writer = csv.writer(f)
            writer.writerow(("metre", "east", "north", "stage"))
            for m, e, n, s, _ in rows:
                writer.writerow((f"{m/100:.2f}", f"{e/100:.2f}", f"{n/100:.2f}", s))
    print(len(rows), len(data), digest)


if __name__ == "__main__":
    main()
