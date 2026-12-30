"""Verify numerical references for the Moll Sud scene. No downloaded maps in Git.

Use a dated public Overpass response and optional local ICGC 2025 WMS control.
See docs/BARCELONA-PORT.md for sources, reproduction and attributions.
"""
import argparse
from hashlib import sha256
import json
from math import hypot
from pathlib import Path
import re


IDS = [618624031, 924562397, 924562398, 924562399, 924562400, 951916296, 951916297]
STAMP = "2026-12-30T10:52:53Z"
QUERY = f'[out:json][date:"{STAMP}"];way(id:{",".join(map(str, IDS))});out geom;'
PIN = "9a17caeaf9b8c5e20c925e8b352d97a3fa7ca0e8e380a0851155634f604e9c6d"
WMS = ("https://geoserveis.icgc.cat/servei/catalunya/orto-territorial/wms?"
       "SERVICE=WMS&VERSION=1.3.0&REQUEST=GetMap&LAYERS=ortofoto_25cm_color_2025"
       "&STYLES=&CRS=EPSG:4326&BBOX=41.34603152321697,2.157446348082878,"
       "41.359537614464124,2.1741845506390405&WIDTH=1867&HEIGHT=2000&FORMAT=image/jpeg")
IMAGE_PIN = "ef72c5123711246b1aa80f414e8b80c0907bcf3736330e762f510a6afb42e1ad"

# Manual along-rail controls, estimated within several metres, not
# reusable imagery. Use pixel centres in the specified WMS request.
PICKS = [(1150, 1590), (1175, 1535), (1198, 1475), (1235, 1390), (1330, 1208),
         (1348, 1168), (1377, 1107), (1430, 1012), (1455, 965), (1587, 707),
         (1603, 668), (1624, 631), (1538, 290), (1390, 162)]


def world(p):
    return (p["lon"] - 2.17) * 83641, (p["lat"] - 41.387) * 111061


def axis(a, b):
    de, dn = b[0] - a[0], b[1] - a[1]
    size = hypot(de, dn)

    def project(pt):
        x, y = pt[0] - a[0], pt[1] - a[1]
        return (de*x + dn*y) / size, (de*y - dn*x) / size

    return size, project


def controls(file):
    rows = json.loads(file.read_bytes())["elements"]
    points = {str(o["id"]): o["geometry"] for o in rows
              if o["type"] == "way" and o["id"] in IDS}
    digest = sha256(json.dumps(points, sort_keys=True, separators=(",", ":")).encode())
    if digest.hexdigest() != PIN:
        raise ValueError("terminal boundary or rail survey changed")
    terminal, *tracks = [[world(q) for q in points[str(key)]] for key in IDS]
    long, main = axis(terminal[9], terminal[8])
    side, wing = axis(terminal[5], terminal[4])
    if abs(long - 1159.199) > 0.01 or abs(side - 352.065) > 0.01:
        raise ValueError("quay projection mismatch")
    print(f"Quays {long:.2f} m, {side:.2f} m")
    for key, track in zip(IDS[1:], tracks):
        local = wing if key in IDS[3:5] else main
        print(key, [tuple(round(n, 2) for n in local(q)) for q in track])
    # Only the longitudinal component of each pick is used. Rail centre
    # and gauge come from the vector survey, avoiding tower parallax.
    along = []
    for k, (u, v) in enumerate(PICKS):
        p = -1050 + (u + .5) * 1400 / 1867, -3050 - (v + .5) * 1500 / 2000
        along.append((wing if k >= 12 else main)(p)[0])
    code = (Path(__file__).resolve().parents[1] / "src/bcnport.blood").read_text()
    block = code.split("fn bcn_crane_slot", 1)[1].split("]", 1)[0]
    slots = list(map(float, re.findall(r"\d+\.\d+", block)))
    if len(slots) != len(along) or any(abs(a-b) > 0.0051 for a, b in zip(along, slots)):
        raise ValueError("crane abscissae differ from 2025 image controls")
    print("STS metres", " ".join(f"{a:.2f}" for a in along))


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("survey", nargs="?", type=Path)
    parser.add_argument("--ortho", type=Path)
    args = parser.parse_args()
    if args.survey is None:
        print(QUERY)
        print(WMS)
    else:
        if args.ortho and sha256(args.ortho.read_bytes()).hexdigest() != IMAGE_PIN:
            raise SystemExit("WMS rendering changed. Review controls before updating.")
        controls(args.survey)
