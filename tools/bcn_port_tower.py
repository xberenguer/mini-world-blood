"""Check the Barcelona control tower, launch berths and generic building guard."""
import argparse
from hashlib import sha256
import json
from math import hypot
from pathlib import Path
import struct

if __package__:
    from .bcn_port_survey import STAMP, WMS, world, axis
else:
    from bcn_port_survey import STAMP, WMS, world, axis


IDS = [1022350928, 1022350929, 1022350930, 1022350931, 185724656]
QUERY = f'[out:json][date:"{STAMP}"];way(id:{",".join(map(str, IDS))});out geom;'
PIN = "515ccab1dc7b5cccbca048e7448131cfc27de9f24163564a3813c82d969fdbe3"
IMAGE = (WMS.split("BBOX=")[0] + "BBOX=41.33972868063497,2.162730837747038,"
         "41.3424298988844,2.1663175954376443&WIDTH=1200&HEIGHT=1200&FORMAT=image/jpeg")
IMAGE_PIN = "b91397ef24999c014e95ae6de0e3cc1a5a03123f451c4768e0e8290ba08a88bd"

# Bow/stern pixel centres in the 25 cm ortho. No operator, call or hull IDs.
PICKS = [
    ((862, 823), (849, 866), 22.70, 2.48, 11.2),
    ((846, 874), (834, 919), 9.14, 2.79, 11.6),
    ((960, 803), (950, 849), 35.36, -2.68, 11.8),
    ((940, 883), (932, 928), 14.93, -3.2, 11.4),
]


def check(file):
    records = {r["id"]: r for r in json.loads(file.read_bytes())["elements"]
               if r["type"] == "way" and r["id"] in IDS}
    ways = {key: r["geometry"] for key, r in records.items()}
    raw = json.dumps(ways, sort_keys=True, separators=(",", ":")).encode()
    if sha256(raw).hexdigest() != PIN or records[IDS[0]]["tags"].get("height") != "45":
        raise ValueError("survey geometry or height changed")
    tower, annex, _, pier, shore = [[world(p) for p in ways[key]] for key in IDS]
    if not any(shore[i:i+2] == pier[11:13] for i in range(len(shore)-1)):
        raise ValueError("pier no longer registered with shoreline")
    pivot = tuple((a+b)/2 for a, b in zip(tower[0], tower[2]))
    length, _ = axis(tower[0], tower[1])
    e, n = [(b-a)/length for a, b in zip(tower[0], tower[1])]
    if hypot(pivot[0]+454.98613, pivot[1]+5134.63879) > .001:
        raise ValueError("tower moved")
    print("torre", pivot, "bearing", e, n)
    _, local = axis(pivot, (pivot[0]+e, pivot[1]+n))
    print("annex", [(round(x, 2), round(-y, 2)) for x, y in map(local, annex[:-1])])
    print("pier", [(round(x, 2), round(y, 2)) for x, y in pier[:-1]])

    def ortho(uv):
        return -608+(uv[0]+.5)*.25, -4950-(uv[1]+.5)*.25

    for i, (first, last, x, y, span) in enumerate(PICKS):
        a, b = map(ortho, (first, last))
        finger, project = axis(pier[2], pier[1]) if i < 2 else axis(pier[3], pier[4])
        along, left = project(((a[0]+b[0])*.5, (a[1]+b[1])*.5))
        measured = hypot(b[0]-a[0], b[1]-a[1])
        if abs(along-x) > .02 or abs(left+y) > .2 or abs(span-measured) > .08:
            raise ValueError("review launch fit")
        print(f"launch {i}  {along:.2f} of {finger:.2f} m, {-left:.2f} m across, "
              f"length {measured:.2f} m")


def city(file):
    raw = file.read_bytes()
    size, tiles = struct.unpack_from("<II", raw, 4)
    if raw[:4] != b"BCN1" or size != len(raw) or tiles != 1752:
        raise ValueError("need BCN1 city")
    # Confirm that all three tower parts and only one residence lie
    # within their respective bounds. The separate pilot shed stays.
    expected = {113013: 450, 113014: 450, 113015: 204, 113018: 86, 127818: 62}
    actual = {}
    for k in range(tiles):
        e, n, _, _, _, _, at, end = struct.unpack_from("<6i2I", raw, 64+k*40)
        while at < end:
            x, y, u, v, h, _, _, _, gid, rings, pts = struct.unpack_from("<8HIBB", raw, at)
            at += 22+rings+4*pts
            if gid not in expected:
                continue
            cx = (e+(x+u)/2-32768)*.1
            cy = (n+(y+v)/2-32768)*.1
            target = {113018: (-474, -5161), 127818: (-425, -5158)}.get(gid, (-455, -5135))
            if hypot(cx-target[0], cy-target[1]) > 7 or gid in actual:
                raise ValueError(f"unexpected structure {gid}")
            actual[gid] = h
    if actual != expected:
        raise ValueError(f"review BCN1 replacement IDs {actual}")
    print("verified three tower parts, one annex and the untouched pilot shed")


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
    check(args.survey)
    if args.ortho and sha256(args.ortho.read_bytes()).hexdigest() != IMAGE_PIN:
        raise ValueError("review picks against the new ortho")
    if args.city:
        city(args.city)


if __name__ == "__main__":
    main()
