"""Reproduce the dated Barcelona R6–256–G2 motion controls.

Source geometry © OpenStreetMap contributors, ODbL 1.0. No artwork.
See docs/BARCELONA-AIRPORT.md for sources and simulation limits.
"""
import argparse
from hashlib import sha256
import json
from math import hypot, pi, sin, cos, sqrt
from pathlib import Path

import numpy as np


# Ordered ways, first and last vertex inclusive.
IN = [(1217064595, 0, 12), (1217064596, 0, 1), (886161812, 0, 8),
      (1217064593, 2, 5), (308551877, 0, 4), (1217064599, 0, 4),
      (308551865, 0, 4), (205073725, 0, 12), (764530290, 5, 0),
      (764530289, 6, 0), (1217088503, 0, 10), (205061834, 0, 9)]
OUT = [(211424475, 25, 12), (211424468, 0, 3), (205061527, 9, 0),
       (205061506, 0, 13), (308550138, 4, 0), (308550139, 3, 0),
       (308550135, 5, 0), (308551842, 4, 0), (308551843, 3, 0),
       (308551844, 3, 0), (227956237, 6, 0), (205061513, 0, 26)]
WAYS = [199201663, 886176157, 308553232, *(i for i, _, _ in IN + OUT)]
STAMP = "2026-12-30T11:24:28Z"
QUERY = f'[out:json][date:"{STAMP}"];way(id:{",".join(map(str, WAYS))});out geom;'
PIN = "31ef2be295f39060762ad97588e78633d5eead2c0019748c31d0ebfa6e45700d"


def survey(file):
    rows = {r["id"]: r for r in json.loads(file.read_bytes())["elements"]
            if r["type"] == "way" and r["id"] in WAYS}
    ways = {key: row["geometry"] for key, row in rows.items()}
    raw = json.dumps(ways, sort_keys=True, separators=(",", ":")).encode()
    if sha256(raw).hexdigest() != PIN:
        raise ValueError("changed airfield " + sha256(raw).hexdigest())
    if (rows[308550138]["nodes"][2] != 11277319319 or
            rows[308550139]["nodes"][2] != 11277319339 or
            rows[205061513]["nodes"][4] != 2365869711):
        raise ValueError("review hold points")
    return {i: np.array([[(p["lon"]-2.17)*83641, (p["lat"]-41.387)*111061]
                         for p in seq]) for i, seq in ways.items()}


def unit(d):
    return d/hypot(*d)


def centre(w):
    # Meet the measured Q6 with a modeled turn of radius 27 m.
    # Use the quarter-metre endpoint and heading in prat_stands.
    end = np.array([-7438.75, -10703.75])
    fore = unit(end-[-7434.75, -10712.75])
    q = w[308553232]
    east = unit(q[6]-q[0])
    distance = np.linalg.solve(np.array([fore, east]).T, end-q[0])[0]
    base = end-distance*fore
    if hypot(*(end-w[886176157][1])) > .2 or hypot(*(base-w[886176157][0])) > 1.0:
        raise ValueError("review stand lead")
    arc = [base+27*((1-sin(t))*east+(1-cos(t))*fore) for t in np.linspace(0, pi/2, 8)]
    # Use the longer of the two airframes for the nominal station.
    return [base+39*east, *arc, end-45*fore, end-27.755*fore], fore


def join(w, rows):
    result = []
    for way, first, last in rows:
        samples = w[way][np.arange(first, last+1 if first<last else last-1, 1 if first<last else -1)]
        if result:
            if hypot(*(result[-1]-samples[0])) > .8:
                raise ValueError(f"gap at {way}")
            samples = samples[1:]
        result.extend(samples)
    return result


def arrival(w, lead, fore):
    main = join(w, IN)
    # Start at interval 14 on R6. Reuse the airport painter's two knots.
    u = np.array([0.9094517046, 0.4135152090])
    right = np.array([-u[1], u[0]])
    src = np.array([-8592.022, -10412.586])+3352*u
    first = src-2473.6*u-158.4*right
    second = src-2504.9*u-176.5*right
    if hypot(*(main[0]-w[199201663][-1])) > .8:
        raise ValueError("review R6 to ES")
    main[0] = w[199201663][-1]
    pts = [first, second, *main, *lead]
    return pts, {"r6": 2}, (len(main)-8, len(main)+2), (-unit(u*31.3+right*18.1), fore)


def departure(w, lead, fore):
    main = join(w, OUT)
    # Stop 24 m ahead of K7 and G2 so the longest nose remains clear.
    def prior(p):
        i = next(i for i, a in enumerate(main) if np.array_equal(p, a))
        return i, p-24*unit(p-main[i-1])

    gi, hold = prior(w[205061513][4])
    main.insert(gi, hold)
    ki, hold = prior(w[308550138][2])
    # The previous vertex is just 21 m from the K7 marking.
    main[ki-1] = hold
    u = np.array([0.9096919538, 0.4136952663])
    target = np.array([-8000.959, -11626.853])+(2660-48)*u
    pts = [*lead[::-1], *main, target]
    stops = {"tug": len(lead)-1, "k7": len(lead)+ki-1,
             "g2": len(lead)+gi, "roll": len(pts)-1}
    return pts, stops, (len(lead), len(lead)+13), (-fore, -unit(u))


def movement(w, depart):
    lead, fore = centre(w)
    a, stops, blend, ends = (departure if depart else arrival)(w, lead, fore)
    # Split straights so the profile can brake ahead of bends.
    data, remap = [], {}
    for i, p in enumerate(a):
        if i:
            steps = max(1, int(hypot(*(p-a[i-1]))/25))
            data.extend(a[i-1]+(p-a[i-1])*j/steps for j in range(1, steps))
        remap[i] = len(data)
        data.append(p)
    p = np.array(data)
    n = len(p)
    stops = {key: remap[i] for key, i in stops.items()}
    blend = [remap[i] for i in blend]

    # The survey mixes long straights with closely spaced points on
    # turns. Smooth small tracing deviations, not the large-radius
    # geometry. Preserve every hold bar, stand and takeoff marker.
    fixed = {0, 1, n-2, n-1, *stops.values()}
    if depart:
        fixed.update(range(len(lead)))
    else:
        fixed.update(range(n-len(lead), n))
    raw = p.copy()
    for _ in range(3):
        lengths = np.linalg.norm(np.diff(p, axis=0), axis=1)
        for i in range(1, n-1):
            if i in fixed:
                continue
            a, b = lengths[i-1], lengths[i]
            delta = (p[i-1]*b+p[i+1]*a)/(a+b)-p[i]
            offset = p[i]+delta*.36-raw[i]
            p[i] = raw[i]+offset*min(1., .54/max(1e-8, hypot(*offset)))
    p = np.rint(16*p)/16
    lengths = np.linalg.norm(np.diff(p, axis=0), axis=1)
    u = np.diff(p, axis=0)/lengths[:, None]
    tangent = np.array([ends[0], *(unit(a*min(lb, 12.)+b*min(la, 12.))
        for a, b, la, lb in zip(u, u[1:], lengths, lengths[1:])), ends[1]])
    speed = np.full(n, 12.0 if depart else 8.9)
    for i in range(1, n-1):
        change = hypot(*(u[i]-u[i-1]))
        if change > .001:
            radius = (lengths[i-1]+lengths[i])/(2*change)
            speed[i] = min(speed[i], sqrt(.86*radius))
    for i in stops.values():
        speed[i] = 0
    if depart:
        end = stops["tug"]
        speed[:end] = 1.83
        speed[0] = 11/18.5
        speed[stops["g2"]+1:-1] = 4.62
        speed[end:blend[1]+1] = np.minimum(4.24, speed[end:blend[1]+1])
        tangent[end] = unit(p[end]-p[end-1])
    else:
        speed[0] = 12.0
        speed[1] = 12.0/sqrt(2)
        speed[blend[0]:] = np.minimum(4.7, speed[blend[0]:])
        speed[-len(lead):] = 2.9
        speed[-2:] = [1.52, 11/18.5]
    # A speed average at two endpoints can hide a sharp bend in
    # between. Bound turn rates on the actual cubic, including G2.
    for i, length in enumerate(lengths):
        if i < 2 or (depart and i < stops["tug"]):
            continue
        a = tangent[i]*(-length if depart and i == stops["tug"] else length)
        b = tangent[i+1]*length
        k = 3*(p[i+1]-p[i])-2*a-b
        h = a+b-2*(p[i+1]-p[i])
        for s in np.linspace(0., 1., 13):
            r = a+s*(2*k+3*s*h)
            d = 2*k+6*s*h
            angle = abs(r[0]*d[1]-r[1]*d[0])/(r@r)
            cap = min(.221, sqrt(1.0*angle/length))*length/max(angle, .00001)
            if angle > .00001:
                speed[i:i+2] = np.minimum(speed[i:i+2], cap)
    for i in range(1, n):
        speed[i] = min(speed[i], sqrt(speed[i-1]**2+1.32*lengths[i-1]))
    for i in range(n-2, 1, -1):
        speed[i] = min(speed[i], sqrt(speed[i+1]**2+1.61*lengths[i]))
    times = np.r_[0, np.cumsum(2*lengths/(speed[1:]+speed[:-1]))]
    return p, tangent, speed, times, stops, blend, np.r_[0, np.cumsum(lengths)]

def emit(w):
    print("""namespace projector

// Measured positions and modeled times. Rebuild with tools/bcn_airport_taxi.py.
// © OpenStreetMap contributors, ODbL 1.0. See docs/BARCELONA-AIRPORT.md.
// Record triples are local XY in sixteenths of a metre, signed-heading
// components biased by 32768, and centimetres/second above a 20-bit
// elapsed millisecond field. Elapsed time excludes the clearance holds.""")
    for depart in (False, True):
        p, tangent, speed, times, stops, blend, _ = movement(w, depart)
        name = "out" if depart else "in"
        data = []
        for xy, vector, rate, stamp in zip(p, tangent, speed, times):
            x, y = (int(round(v)) for v in (xy+[8000, 11500])*16)
            u, v = (int(round(z)) for z in vector*32767+32768)
            t, s = round(stamp*1000), round(rate*100)
            if (not all(0 <= word < 65536 for word in (x, y, u, v))
                    or t >= 2**20 or s >= 2**12):
                raise ValueError("out of range")
            data.extend([x | y << 16, u | v << 16, int(t) | int(s) << 20])
        print()
        for key, i in stops.items():
            print(f"const PRAT_256_{key.upper()}:i64={round(times[i]*1000)}")
        if depart:
            j = np.argmin(np.linalg.norm(p-w[308550139][2], axis=1))
            if hypot(*(p[j]-w[308550139][2])) > .68:
                raise ValueError("K6 clearance station moved")
            print(f"const PRAT_256_K6:i64={round(times[j]*1000)}")
        else:
            print(f"const PRAT_256_DOCK:i64={round(times[-1]*1000)}")
        print(f"const PRAT_256_{name.upper()}_FADE:i64={round(times[blend[0]]*1000)}")
        print(f"const PRAT_256_{name.upper()}_SPAN:i64={round((times[blend[1]]-times[blend[0]])*1000)}")
        print(f"priv fn prat_256_{name}()->[u32;{len(data)}] {{\n    [")
        for j in range(0, len(data), 9):
            print("        " + "".join(f"0x{v:08x}," for v in data[j:j+9]))
        print("    ]\n}")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("file", nargs="?", type=Path)
    args = parser.parse_args()
    if args.file:
        emit(survey(args.file))
    else:
        print(QUERY)
