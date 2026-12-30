"""Build an optional local PAI1 pack from NOAA daily records or a decoded snapshot.

No network access. Receiver keys are discarded before serialization. See PORTTRAFFIC.md.
"""
import argparse
import csv
import datetime as dt
import io
import math
import os
import struct
import sys
from collections import defaultdict
from dataclasses import dataclass, replace
from statistics import median
from pathlib import Path

import shapely as sh

if __package__:
    from .port_traffic import EXTENT, elements, point, projected, water
else:
    from port_traffic import EXTENT, elements, point, projected, water


HEADER = struct.Struct("<4sIIII")
RECORD = struct.Struct("<BBIIHHHHBBBBBB")
MIN_TIME = 1577836800
MAX_TIME = 4102444800


@dataclass(frozen=True)
class Sample:
    time: int
    east: float
    north: float
    angle: float
    course: float
    speed: float
    size: float
    beam: float
    kind: int
    state: int


def utc(text):
    stamp = dt.datetime.fromisoformat(text)
    if stamp.tzinfo is None:
        stamp = stamp.replace(tzinfo=dt.timezone.utc)
    return int(stamp.timestamp())


# PAI1 keeps the original five classes. A 7x message alone says
# cargo, not what is on deck. Only a positive local type match can
# select container (1) or bulk (10) instead of general cargo (11).
TYPES = ("", "container", "tanker", "passenger", "tow", "pilot", "fishing",
         "sail", "pleasure", "service", "bulk", "cargo", "other")


def category(code, hull=""):
    if 70 <= code <= 79:
        return {"container": 1, "bulk": 10}.get(hull, 11)
    if 80 <= code <= 89:
        return 2
    if 60 <= code <= 69 or 40 <= code <= 49:
        return 3
    if code in (31, 32, 52):
        return 4
    if code in (33, 34, 51, 53, 54, 55, 58, 59):
        return 9
    if 90 <= code <= 99 or code == 35:
        return 12
    return {50: 5, 30: 6, 36: 7, 37: 8}.get(code, 0)


def sample(row):
    # Never guess unknown dimensions, a missing direction or a mixed
    # position and timestamp. Treat unverified cargo as general cargo.
    kind = category(int(row["vessel_type"]), row.get("hull", ""))
    if not kind:
        return None
    length, beam = float(row["length"]), float(row["width"])
    lon, lat = float(row["longitude"]), float(row["latitude"])
    speed = float(row["sog"]) * 1852 / 3600
    small = kind in (6, 7, 8, 9, 12)
    if not ((4 if small else 10) <= length <= 430 and
            (1.2 if small else 3) <= beam <= min(75, length * 0.6)
            and -118.3 <= lon <= -118.111 and 33.605 <= lat <= 33.812 and 0 <= speed <= 24):
        return None
    if kind in (1, 2, 10, 11) and (length < 75 or beam < 12 or speed > 13):
        return None
    e, n = projected(lon, lat)
    if not (EXTENT[0] < e < EXTENT[2] and EXTENT[1] < n < EXTENT[3]):
        return None
    # Grid north in the same UTM projection as the map.
    a, b = projected(lon, lat + 0.0001)
    rotation = math.degrees(math.atan2(a-e, b-n))
    heading, course = (float(row[k]) if row[k] not in ("", None) else -1
                       for k in ("heading", "cog"))
    if not 0 <= heading < 360:
        if not (0 <= course < 360 and speed > 0.5):
            return None
        heading = course
    if not 0 <= course < 360:
        course = heading
    status = str(row["status"])
    state = (1 if status == "5" else 2 if status == "1" else 0) if speed < 0.4 else 0
    return Sample(utc(row["base_date_time"]), e, n, (heading+rotation) % 360,
                  (course+rotation) % 360, speed, length, beam, kind, state)


def ingest(rows, key):
    tracks = defaultdict(list)
    for row in rows:
        try:
            if not row.get(key):
                continue
            v = sample(row)
        except (ValueError, TypeError, KeyError, OverflowError):
            continue
        if v and MIN_TIME <= v.time < MAX_TIME:
            tracks[row[key]].append(v)
    return list(tracks.values())


def archive_rows(stream):
    import zstandard
    with io.BufferedReader(zstandard.ZstdDecompressor().stream_reader(stream)) as data:
        # Limit CSV parsing to the two-port window. The current NOAA
        # daily files have unquoted decimal longitude and latitude.
        header = next(data)
        if not header.startswith(b"mmsi,base_date_time,longitude,latitude,sog,"):
            raise ValueError("Unknown NOAA daily format")
        yield header.decode("ascii")
        for line in data:
            if b",-118." in line and b",33." in line:
                yield line.decode("utf-8", errors="replace")


def rectangle(x, y, angle, length, beam):
    dx, dy = math.sin(math.radians(angle)), math.cos(math.radians(angle))
    return sh.Polygon([(x+dx*f*length+dy*r*beam, y+dy*f*length-dx*r*beam)
                       for f, r in ((0.5, 0.5), (0.5, -0.5), (-0.5, -0.5), (-0.5, 0.5))])


def stable_quay(episode, sea):
    """Suppress radio jitter while moored, keeping the antenna inside the hull."""
    a = episode[0]
    east = median(v.east for v in episode)
    north = median(v.north for v in episode)
    angle = a.angle + median((v.angle-a.angle+180) % 360-180 for v in episode)
    u, v = math.sin(math.radians(angle)), math.cos(math.radians(angle))
    # Prefer the median as center. Try bounded transverse offsets if a
    # receiver lies close to the wharf. A tie goes to the smallest shift.
    for offset in range(math.floor(a.beam * 0.45)+1):
        for k in ((0,) if offset == 0 else (-offset, offset)):
            x, y = east+k*v, north-k*u
            if sea.contains(rectangle(x, y, angle, a.size+2, a.beam+2)):
                return [replace(q, east=x, north=y, angle=angle % 360, speed=0) for q in episode]
    return episode


def aligned(samples, sea):
    out = []
    i = 0
    while i < len(samples):
        a = samples[i]
        j = i+1
        if a.state == 1 and a.kind in (1, 2, 10, 11):
            while j < len(samples):
                q = samples[j]
                if (q.state != 1 or q.kind != a.kind or q.size != a.size or q.beam != a.beam
                        or q.time-samples[j-1].time > 390 or math.hypot(q.east-a.east, q.north-a.north) > 21
                        or abs((q.angle-a.angle+180) % 360-180) > 3):
                    break
                j += 1
            out.extend(stable_quay(samples[i:j], sea))
        else:
            out.append(a)
        i = j
    return out


def segment(bins, sea, start, a, b, palette):
    gap = b.time-a.time
    if gap < 1 or gap > (390 if a.state and a.state == b.state else 120):
        return
    if a.kind != b.kind or a.size != b.size or a.beam != b.beam:
        return
    dist = math.hypot(b.east-a.east, b.north-a.north)
    if dist > 25 + gap*(max(a.speed, b.speed)+1.7):
        return
    turn = (b.angle-a.angle+180) % 360-180
    if abs(turn) > 105:
        return

    def pose(t):
        u = (t-a.time) / gap
        return (a.east+(b.east-a.east)*u, a.north+(b.north-a.north)*u,
                (a.angle+turn*u) % 360, round(10*(a.speed+(b.speed-a.speed)*u)))

    # The radio location can be far from the geometric center. NOAA's
    # product has no antenna offsets. Omit unsupported hulls on dry land.
    hulls = [rectangle(*pose(t)[:3], a.size+1, a.beam+1)
             for t in (a.time, (a.time+b.time)*0.5, b.time)]
    if not sea.contains(sh.convex_hull(sh.GeometryCollection(hulls))):
        return
    t = max(start, a.time)
    while t < min(start+60*len(bins), b.time):
        minute, second = divmod(t-start, 60)
        end = min(b.time, t+60-second)
        x0, y0, h0, v0 = pose(t)
        x1, y1, h1, v1 = pose(end)
        bins[minute].append(RECORD.pack(second, second+end-t, point(x0, y0), point(x1, y1),
            round(h0*10) % 3600, round(h1*10) % 3600, round(a.size*10), round(a.beam*10),
            a.kind, a.state, v0, v1, palette, 0))
        t = end


def plausible(a, b, sea):
    """Use the same dimensions, speed, time and hull sweep checks as the archive."""
    trial = [[]]
    segment(trial, sea, a.time, a, b, 0)
    return bool(trial[0])


def crc32c(data):
    crc = 0xffffffff
    table = []
    for byte in range(256):
        x = byte
        for _ in range(8):
            x = (x >> 1) ^ (0x82f63b78 if x & 1 else 0)
        table.append(x)
    for byte in data:
        crc = table[(crc ^ byte) & 255] ^ (crc >> 8)
    return crc ^ 0xffffffff


def pack(tracks, sea, start, live, *, verbose=True):
    if not (MIN_TIME <= start < MAX_TIME):
        raise ValueError("Outside the replay clock")
    sh.prepare(sea)
    bins = [[] for _ in range(1 if live else 1440)]
    coverage = defaultdict(int)
    for i, samples in enumerate(tracks):
        if not samples:
            continue
        if live:
            # A reversed wall-clock stream must never be sorted into a
            # plausible trajectory. NOAA daily files may arrive out of order.
            if any(a.time >= b.time for a, b in zip(samples, samples[1:])):
                continue
            if len(samples) >= 2 and not plausible(samples[-2], samples[-1], sea):
                continue
            samples = samples[-1:]
        else:
            samples = sorted(samples, key=lambda v: v.time)
        samples = aligned(samples, sea)
        before = sum(map(len, bins))
        if live:
            a = samples[-1]
            age = start-a.time
            if not 0 <= age <= 20:
                continue
            # Use a short, local dead-reckoning window, never an old report
            # extended until the next startup. Refuse the entire segment
            # if its path leaves the represented water.
            dt_s = 30
            travel = a.speed*dt_s if a.state == 0 else 0
            angle = math.radians(a.course)
            b = Sample(a.time+dt_s, a.east+travel*math.sin(angle), a.north+travel*math.cos(angle),
                       a.angle, a.course, a.speed, a.size, a.beam, a.kind, a.state)
            segment(bins, sea, start, a, b, i % 12)
        else:
            for a, b in zip(samples, samples[1:]):
                segment(bins, sea, start, a, b, i % 12)
        if sum(map(len, bins)) > before:
            coverage[samples[0].kind] += 1
    cursor = HEADER.size + 4*(len(bins)+1)
    offsets = [cursor]
    for bucket in bins:
        if len(bucket) > 768:
            raise ValueError("Minute too dense")
        cursor += RECORD.size*len(bucket)
        offsets.append(cursor)
    if offsets[-1] == offsets[0]:
        raise ValueError("No fresh, supported segments in the harbor")
    out = HEADER.pack(b"PAI1", cursor+4, start, len(bins), 2 if live else 1)
    out += struct.pack(f"<{len(offsets)}I", *offsets)
    out += b"".join(b"".join(sorted(bucket)) for bucket in bins)
    if verbose:
        print(f"Tracks by class {dict(sorted(coverage.items()))}, minute segments {sum(map(len, bins))}")
    return out + struct.pack("<I", crc32c(out))


if __name__ == "__main__":
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("mode", choices=["archive", "snapshot"])
    ap.add_argument("survey", type=Path)
    ap.add_argument("output", type=Path)
    ap.add_argument("--input", type=Path, help="NOAA .csv.zst, or decoded CSV (snapshot defaults to stdin)")
    ap.add_argument("--utc", type=utc, required=True)
    args = ap.parse_args()
    if args.output.resolve().is_relative_to(Path(__file__).resolve().parents[2]):
        ap.error("Store observations outside the checkout")
    live = args.mode == "snapshot"
    if live:
        if args.input:
            with args.input.open() as source:
                tracks = ingest(csv.DictReader(source), "key")
        else:
            tracks = ingest(csv.DictReader(sys.stdin), "key")
    else:
        if args.utc % 86400 or not args.input:
            ap.error("Supply one NOAA time series and its UTC midnight")
        with args.input.open("rb") as source:
            tracks = ingest(csv.DictReader(archive_rows(source)), "mmsi")
    result = pack(tracks, water(elements(args.survey)), args.utc, live)
    with os.fdopen(os.open(args.output, os.O_WRONLY | os.O_CREAT | os.O_EXCL, 0o600), "wb") as handle:
        handle.write(result)
    print(len(result), "bytes")
