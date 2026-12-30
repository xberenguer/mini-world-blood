"""Check public moving hulls against the same San Pedro Bay coastline.

Read the checked-in tangents and knots, without vessel tracks. Check full
rectangles on the approach, the slide and the in-place departure turn.
The reverse pass follows the same centre line with the heading reversed.
This is a graphics regression, not navigational guidance.
"""
import argparse
import math
from pathlib import Path
import re

import numpy as np
import shapely as sh

if __package__:
    from . import port_traffic
else:
    import port_traffic


MODEL = Path(__file__).resolve().parents[2] / "src/porttrafficmodel.blood"


def pose(slot):
    _, x, y, ex, ey, d, length, width, direction = slot
    u = (ex-x)/math.hypot(ex-x, ey-y)
    v = (ey-y)/math.hypot(ex-x, ey-y)
    center = np.round([x+u*d+v*(width/2+4), y+v*d-u*(width/2+4)], 2)
    return center, direction*np.round([u, v], 7), length, width


def hulls(xy, axes, length, width):
    a = axes * (length*.5)
    b = axes[..., ::-1] * [width*.5, -width*.5]
    return sh.polygons(np.stack([xy+a+b, xy+a-b, xy-a-b, xy-a+b], axis=-2))


def course(source, name, endpoint):
    path = source.split('const PORT_'+name+':')[1].split('=[')[1].split(']')[0]
    data = np.array([float(x) for x in re.findall(r'-?\d+\.\d+', path)]).reshape(-1, 3)
    times, xy = data[:, 0], data[:, 1:]
    slopes = np.empty_like(xy)
    slopes[0:2] = np.diff(xy[:3], axis=0)/np.diff(times[:3])[:, None]
    slopes[2:-1] = (xy[3:]-xy[1:-2])/(times[3:]-times[1:-2])[:, None]
    slopes[-1] = .30 * endpoint
    return times, xy, slopes


def positions(t, x, v, clock):
    i = (np.searchsorted(t, clock, side='right')-1).clip(0, len(t)-2)
    dt = (t[i+1]-t[i])[:, None]
    s = (clock-t[i])[:, None]/dt
    u, w = v[i]*dt, v[i+1]*dt
    delta = x[i+1]-x[i]
    c, d = 3*delta-2*u-w, u+w-2*delta
    dr = u+s*(2*c+3*s*d)
    return x[i]+s*(u+s*(c+s*d)), dr/np.linalg.norm(dr, axis=1)[:, None]


def verify(survey):
    sea = port_traffic.water(port_traffic.elements(survey))
    port_traffic.moorings(sea)
    sh.prepare(sea)
    berths = [pose(q) for q in port_traffic.QUAYS]
    source = MODEL.read_text()
    for label, slot, pivot in [('LA', 14, 1820), ('LB', 20, 2700)]:
        stop, direction, length, width = berths[slot]
        if label == 'LA':
            direction = -direction
        path = course(source, label, direction)
        start, end = path[0][0], path[0][-1]
        # Quarter-second increments, before the easing of the clock
        # near stops. Include both exact end positions explicitly.
        ts = np.arange(start, end+.25, .25)
        xy, heading = positions(*path, ts)
        p, v = positions(*path, np.array([pivot]))
        angle = np.linspace(0, np.pi, 1441)
        spin = np.stack([np.cos(angle), np.sin(angle)], axis=1)
        rotating = spin @ np.array([v[0], [v[0,1], -v[0,0]]])
        slide = np.linspace(path[1][-1], stop, 961)
        shapes = np.concatenate([
            hulls(xy, heading, length, width), hulls(p, rotating, length, width),
            hulls(slide, direction, length, width)])
        # Until the entire rectangle has entered the survey only check
        # its surveyed part, excluding the crop boundary itself.
        y0 = port_traffic.EXTENT[1]
        clipped = sh.bounds(shapes)[:, 1] <= y0+.01
        shapes[clipped] = sh.intersection(shapes[clipped], sh.box(-6200, y0+.01, 11100, -30000))
        dry = np.flatnonzero(~sh.contains(sea, shapes) & ~sh.is_empty(shapes))
        others = sh.union_all([hulls(*b) for k, b in enumerate(berths) if k != slot])
        sh.prepare(others)
        conflict = np.flatnonzero(sh.intersects(others, shapes))
        print(label, len(shapes), 'positions', len(dry), 'shore overlaps',
              len(conflict), 'other berth overlaps')
        if len(dry) or len(conflict):
            for indices in (dry, conflict):
                if len(indices):
                    for i in (indices[0], indices[-1]):
                        print(i, sh.bounds(shapes[i]))
            raise ValueError(f'Check {label} approach before publishing')


if __name__ == "__main__":
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("survey", type=Path)
    verify(ap.parse_args().survey)
