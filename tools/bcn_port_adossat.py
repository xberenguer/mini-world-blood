"""Recheck Moll Adossat controls and optionally the BCN1 navigable water mask."""
import argparse
from hashlib import sha256
import json
from math import hypot
from pathlib import Path
import struct

if __package__:
    from .bcn_port_survey import STAMP, WMS, axis, world
else:
    from bcn_port_survey import STAMP, WMS, axis, world

HALLS = [644545386, 644545441, 110220250, 110220241, 110220211, 644545444]
IDS = [4791315, *HALLS, 500594875, 1290316189, 231284634]
QUERY = f'[out:json][date:"{STAMP}"];way(id:{",".join(map(str, IDS))});out geom;'
PIN = "b1a64da0cc53d01db0bc8f9860108e7e74382af9b15d4b6574caa6eae51d8d01"
IMAGE = (WMS.split("BBOX=")[0] + "BBOX=41.346481726258546,2.17,41.36593049765444,"
         "2.1872164369149103&WIDTH=1280&HEIGHT=1920&FORMAT=image/jpeg")
DIGEST = "c5e6bcedf59b547b7d56d88d83c87b8a6608ec32d2e7db32af875805a1a2d289"


def shoreline(file):
    ways = {r["id"]: r["geometry"] for r in json.loads(file.read_bytes())["elements"]
            if r["type"] == "way" and r["id"] in IDS}
    raw = json.dumps(ways, sort_keys=True, separators=(",", ":")).encode()
    if sha256(raw).hexdigest() != PIN:
        raise ValueError("unexpected quay or terminal revision")
    length, project = axis(world(ways[4791315][6]), world(ways[4791315][5]))
    if abs(length - 1881.351) > .001:
        raise ValueError("moved quay")

    def local(pt):
        # Dry apron lies to the right of a heading toward the bridge.
        x, y = project(pt)
        return x, -y

    def pick(u, v):
        return local(((u+.5)*1.125, -2340-(v+.5)*1.125))

    print(f"quay {length:.3f} m")
    for key in HALLS:
        x, y = zip(*(local(world(p)) for p in ways[key]))
        print(f"hall {key}  {min(x):.2f}..{max(x):.2f} m  {min(y):.2f}..{max(y):.2f} m inland")
    # Pixel centres in the fixed 2025 ortho request. Preserve a small
    # uncertainty for high decks and parallax. These are not ship IDs.
    for gate, bow, stern, s, size in [
            ("D", (336, 1285), (445, 1051), 583.7, 290.4),
            ("E", (176, 1600), (312, 1325), 213.6, 345.1)]:
        a, b = pick(*bow), pick(*stern)
        if abs(a[0] - (s-size/2)) > .25 or abs(b[0] - (s+size/2)) > .25:
            raise ValueError(f"unregistered hull at {gate}")
        print(f"{gate}: {a[0]:.2f}..{b[0]:.2f} m on quay")
    x, y = pick(537, 625)
    if abs(y + 138.75) > .25 or not 70 < x < 1480:
        raise ValueError("launch control no longer on water line")
    print(f"small-craft wake at {x:.2f}, {y:.2f} m")
    return local


def clear(file, local):
    data = file.read_bytes()
    size, count, terrain, end = struct.unpack_from("<4I", data, 4)
    if (data[:4] != b"BCN1" or len(data) != size or count != 1752
            or end-terrain != 1953*2209*6 or end > size):
        raise ValueError("expected the BCN1 terrain survey")
    # Full swept disc of the pilot launch, including the rounded turns.
    # Radius also covers half a grid diagonal, for cells cut by an edge.
    bound = 28 + hypot(4, 4) + hypot(6.75, 2.3)
    clearance = 100.0
    for y in range(-4600, -2320, 8):
        for x in range(-264, 1152, 8):
            index = (9472-y)//8*1953 + (x+10240)//8
            if data[terrain+6*index+2] == 6:
                continue
            s, t = local((x, y))
            dist = hypot(s-max(70, min(s, 1480)), t+166.75)
            clearance = min(clearance, dist-bound)
    if clearance <= 14:
        raise ValueError(f"review pilot approach, clearance {clearance:.3f} m")
    print(f"minimum BCN1 dry-cell margin {clearance:.2f} m including beam, length and grid error")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("survey", type=Path, nargs="?")
    parser.add_argument("--ortho", type=Path)
    parser.add_argument("--city", type=Path)
    args = parser.parse_args()
    if not args.survey:
        print(QUERY)
        print(IMAGE)
        return
    local = shoreline(args.survey)
    if args.ortho and sha256(args.ortho.read_bytes()).hexdigest() != DIGEST:
        raise ValueError("different orthophoto, remeasure hulls before reuse")
    if args.city:
        clear(args.city, local)


if __name__ == "__main__":
    main()
