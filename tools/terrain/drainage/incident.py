"""Check the historical flood approaches against the registered Nevada packets.

Run as python -m tools.terrain.drainage.incident PACK_DIRECTORY [--pbf NEVADA_PBF].
The printed 50 m neighborhood is a candidate search, never a closure radius.
All geometry © OpenStreetMap contributors, ODbL 1.0. The December 2026 edition
is a replay substrate, not evidence of lane configuration three years earlier.

VEF highway department LSR at 16:06 UTC September 1, 2023, Cheyenne / LVB:
https://mesonet.agron.iastate.edu/request/gis/lsrs.phtml
RTC directional blocks, Saturday county list and Jean bulletin:
https://www.ktnv.com/news/flood-watch-stay-updated-as-las-vegas-could-experience-rain-gusty-winds
December 2026 stranding and cleanup only:
https://www.ktnv.com/news/cars-get-stuck-in-flooded-roads-as-rain-drenches-the-las-vegas-area
"""

import argparse
import os
import re
from hashlib import sha256
from pathlib import Path
from struct import unpack_from

import numpy as np

from ..roadgaps.queues import Flow, ground, speeds
from ..roadgaps.space import sources, supplements

SRC = Path(__file__).resolve().parents[3] / "src"
SITES = {
    "cheyenne": (36.21768, -115.09343),
    "blue": (36.02245, -115.24348),
    "puebla": (36.2328283, -115.0712442),
    "tropicana": (36.09973, -115.24309),
    "gunderson": (36.11043, -115.22493),
    "boulder": (36.11491, -115.06677),
}
# Anchor node, approach ways and crossing ways sharing that exact node.
NODES = {
    4812871063: (1025101703, 1025106758),
    4812871081: (1081341476, 1025101703),
    13130044235: (1025106757, 1025106756),
    4812871090: (1428177911, 1025106759),
    13387567198: (1417922811, 118034926),
    137481209: (14306075, 1083098179, 1043347758),
}


def verify_osm(path):
    """Use way references, not proximity, to verify intersection topology."""
    from ...valley_roads import SHA

    os.environ["OSMIUM_POOL_THREADS"] = "1"
    import osmium as osm

    digest = sha256()
    with path.open("rb") as f:
        for block in iter(lambda: f.read(1 << 20), b""):
            digest.update(block)
    if digest.hexdigest() != SHA:
        raise ValueError("Unregistered Nevada extract")
    names = (
        "East Cheyenne Avenue",
        "North Las Vegas Boulevard",
        "Blue Diamond Road",
        "South Rainbow Boulevard",
        "Puebla Street",
        "East Alexander Road",
    )
    keep = osm.filter.TagFilter(*[("name", name) for name in names])
    expected = {(node, way) for node, ways in NODES.items() for way in ways}
    wanted = {way for _, way in expected}
    for way in osm.FileProcessor(str(path), osm.osm.WAY).with_filter(keep):
        if way.id not in wanted:
            continue
        if (
            way.tags.get("layer", "0") != "0"
            or "bridge" in way.tags
            or "tunnel" in way.tags
            or way.tags.get("highway") not in ("primary", "trunk", "tertiary")
            or (way.id != 14306075 and way.tags.get("oneway") != "yes")
        ):
            raise ValueError(f"Review road {way.id}")
        expected.difference_update((n.ref, way.id) for n in way.nodes)
    if expected:
        raise ValueError(f"Unconfirmed junctions {sorted(expected)}")


def nearby(a, starts, y, x):
    """Q64 chord test in nominal local metres. Never join different records."""
    e, n = (x + 115.1728) * 90000, (y - 36.1142) * 111000
    u = (830.8245 + 0.277079 * e - 0.267761 * n) * 64
    v = (513.8031 - 0.186376 * e - 0.195327 * n) * 64
    found = {}
    for offset in range(0, len(a) - 1, 100000):
        xx, yy = a[offset : offset + 100001, :2].T
        # One metre projects to under 27 Q64 units on either axis.
        use = np.ones(len(xx) - 1, bool)
        for col, center in ((xx, u), (yy, v)):
            use &= np.minimum(col[:-1], col[1:]) <= center + 1350
            use &= np.maximum(col[:-1], col[1:]) >= center - 1350
        ix = np.flatnonzero(use) + offset
        owner = np.searchsorted(starts, ix, side="right") - 1
        for j, r in zip(ix, owner):
            if r + 1 < len(starts) and j + 1 == starts[r + 1]:
                continue
            p = ground(a[j, 0] - u, a[j, 1] - v)
            d = ground(*(a[j + 1, :2] - a[j, :2]))
            if not d:
                continue
            q = p + d * max(0, min(1, (-p / d).real))
            if abs(q) < found.get(r, (50,))[0]:
                found[int(r)] = abs(q), d / abs(d)
    return found


def regional(path):
    """Pin both the route header and incoming control used in Blood."""
    b = path.read_bytes()  # hash already checked by sources()
    source = (SRC / "stormtraffic.blood").read_text()
    result = {}
    for row in (29216, 33614, 34005, 37261, 33968):
        _, first, _, _, key, _, count, _, streams = unpack_from(
            "<5I3HB", b, 978556 + 32 * row
        )
        for j in range(first, first + count):
            at = 10449996 + j * 12
            clock, signal, _, kind, _ = unpack_from("<IIHBB", b, at)
            guard = f"at=={at} && r.key=={key} && key=={signal} && mark=={clock} && r.count=={streams}"
            if guard in source and kind == 1:
                result[row] = (key, signal, clock, streams)
    if len(result) != 5:
        raise ValueError("Changed regional control")
    return result


def arms():
    text = (SRC / "stormtrafficflow.blood").read_text()
    rows = re.findall(
        r"(\d+)=>StormArm\{event:(\w+),first:(\d+),gate:(\d+),cut:(\d+),"
        r"spread:(\d+),count:(\d+)\}",
        text,
    )
    if len(rows) != 18 or len({r[0] for r in rows}) != 18:
        raise ValueError("Review event directory")
    for lane, event, *values in rows:
        yield int(lane), event, *map(int, values)


def validate(f):
    """Lower bound on additional compression, measured before any braking."""

    def indices(filename, shift):
        text = (SRC / filename).read_text()
        return {int(x, 16) >> shift for x in re.findall(r"0x[0-9a-f]+", text)}

    changed = indices("roadgapslots.blood", 40)
    response = indices("responsetrafficintervals.blood", 46)
    for lane, event, first, gate, cut, spread, count in arms():
        end_run = int(np.flatnonzero(f.r["f6"] == lane)[-1])
        rows = f.r[first : end_run + 1]
        if (
            not first <= gate <= end_run
            or np.any(rows["f6"] != lane)
            or np.any(rows["f3"] != count)
            or cut >= f.span[gate]
            or (not spread and not int(rows[0]["f8"]) & 1)
        ):
            raise ValueError(f"Unmatched reservation {lane}")
        if cut and any(slot[2] for slot in f.lane(gate)[2]):
            raise ValueError(f"Nonlinear gate {lane}")
        for i in range(first, gate + 1):
            base = int(f.r["f5"][i])
            if i in response or not changed.isdisjoint(range(base, base + count)):
                raise ValueError(f"Review additional motion on run {i}")
        for i in range(first, end_run):
            p, _, left = f.lane(i)
            q, _, right = f.lane(i + 1)
            a, b = map(int, f.r["f7"][i : i + 2])
            if p[-1] != q[0] or any(
                a + x[0] + x[1] != b + y[0] for x, y in zip(left, right)
            ):
                raise ValueError(f"Non-contiguous clock {lane}")
        if not spread:
            continue
        p, t, slots = f.lane(first)
        rate, _ = speeds(p, t)
        gap = min(np.diff([v[0] for v in slots] + [120000 + slots[0][0]]))
        width = spread - 800
        pitch = rate * (gap * width / (width + 60000) - 2)
        end = int(t[-1]) - max(b + min(b, 1300) for _, _, b in slots)
        if min(pitch, rate * 800, rate * (end - spread)) < 5.6 or (
            cut and first == gate and cut <= spread
        ):
            raise ValueError(f"Insufficient approach room {lane}")
        print(event, lane, "spread floor m", round(pitch, 2))


def survey(root):
    for name, a, starts, _ in sources(root):
        for site, xy in SITES.items():
            hits = nearby(a, starts, *xy)
            if hits:
                print(site, name, sorted(hits))
    del a, starts
    a, starts = supplements()
    for site, xy in SITES.items():
        hits = nearby(a, starts, *xy)
        if hits:
            print(site, "supplement", sorted(hits))
    print("regional", regional(root / "mountain-traffic.bin"))
    f = Flow(root)
    validate(f)
    target = {
        "cheyenne": "STORM_CHEYENNE",
        "blue": "STORM_RAINBOW",
        "puebla": "PUEBLA_START",
    }
    for site, xy in SITES.items():
        hits = nearby(f.p, f.r["f1"], *xy)
        keys = {
            int(f.r["f6"][i])
            for i, (_, heading) in hits.items()
            if f.r["f4"][i] >= 2
            and (site not in ("blue", "tropicana") or abs(heading.imag) > 0.8)
        }
        print(site, "dense candidates", sorted(keys))
        if site not in target:
            continue
        if site == "blue":
            # SB arrival north of Blue Diamond. Exclude the independent
            # southbound origin beyond the intersection, as well as NB.
            north = (
                ground(830.8245 * 64, 513.8031 * 64).imag + (xy[0] - 36.1142) * 111000
            )
            keys = {
                int(f.r["f6"][i])
                for i, (_, h) in hits.items()
                if h.imag < -0.8 and f.r["f4"][i] >= 2 and f.lane(i)[0][0].imag > north
            }
        expected = {lane for lane, event, *_ in arms() if event == target[site]}
        if keys != expected:
            raise ValueError(f"Review {site} approach keys {sorted(keys ^ expected)}")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("root", type=Path)
    parser.add_argument("--pbf", type=Path)
    args = parser.parse_args()
    if args.pbf:
        verify_osm(args.pbf)
    survey(args.root)
