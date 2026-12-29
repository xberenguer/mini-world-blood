"""Reproduce the Victorville replay constants, with USGS inputs outside the checkout."""
import argparse
from datetime import datetime
import json
from pathlib import Path
import re
from urllib.request import urlopen

import numpy as np
from pyproj import Transformer
import shapely as sh

if __package__:
    from . import i15_wash as wash
else:
    import i15_wash as wash


ROOT = Path(__file__).resolve().parents[2]
SITE = "USGS-10261500"
API = "https://api.waterdata.usgs.gov/ogcapi/v0/collections/"
EVENT = "datetime=2024-02-04T00:00:00Z/2024-02-09T00:00:00Z"
VISIT = "datetime=2024-02-04T00:00:00Z/2024-02-10T00:00:00Z"
FILTER = f"/items?f=json&monitoring_location_id={SITE}&"
URLS = {
    "q10261500": API+"continuous"+FILTER+"parameter_code=00060&"+EVENT+"&limit=750",
    "field": API+"field-measurements"+FILTER+VISIT+"&limit=20",
    "channel": API+"channel-measurements"+FILTER+VISIT+"&limit=50",
    "UM": f"https://api.water.usgs.gov/nldi/linked-data/nwissite/{SITE}/navigation/UM/flowlines?distance=10",
}
NORTH = "bf4fc5c39a4e35ded75446a3869057083ddb85ada461d170ef7b6009b472e832"
UTM = Transformer.from_crs(4326, 32611, always_xy=True)
ORIGIN = np.array([472000., 3822000.])


def obtain(cache, key, fetch):
    path = cache/(key+".json")
    if path.is_symlink() or path.resolve().is_relative_to(ROOT):
        raise ValueError("Keep the USGS inputs outside the checkout")
    if path.exists():
        if not path.is_file() or path.stat().st_size > 500000:
            raise ValueError(f"Invalid cached USGS input for {key}")
        raw = path.read_bytes()
    elif fetch:
        with urlopen(URLS[key], timeout=35) as f:
            raw = f.read(500001)
        if len(raw) > 500000:
            raise ValueError(f"Unbounded response from {URLS[key]}")
        cache.mkdir(parents=True, exist_ok=True)
        with path.open("xb") as f:
            f.write(raw)
    else:
        raise FileNotFoundError(f"Missing {path}, use --fetch to retrieve the USGS inputs")
    return json.loads(raw)["features"]


def movement(rows, visits, channels):
    # Retain an illustrative motion scale. The supplied cross sections are downstream of I-15.
    field = {(f["properties"]["field_visit_id"], f["properties"]["time"]): f["properties"] for f in visits
             if f["properties"]["parameter_code"] == "00060"}
    measured = []
    for item in channels:
        r = item["properties"]
        m = field.get((r["field_visit_id"], r["time"]))
        if not m:
            raise ValueError("Missing field visit or different sample time")
        if (r["monitoring_location_id"] != SITE or m["monitoring_location_id"] != SITE
                or m["measurement_rated"] != "Poor" or m["approval_status"] != "Approved"
                or float(m["value"]) != float(r["channel_flow"]) or not r["time"].startswith("2024-02-07T17:")
                or r["channel_width_unit"] != "ft" or r["channel_velocity_unit"] != "ft/s"
                or r["channel_flow_unit"] != "ft^3/s" or m["unit_of_measure"] != "ft^3/s"
                or r["channel_material"] != "Sand"):
            raise ValueError("Unexpected field measurement")
        measured.append((float(r["channel_flow"]), float(r["channel_width"]), float(r["channel_velocity"])))
    if sorted(measured) != [(944., 110., 3.94), (1010., 110., 3.63)]:
        raise ValueError("Unexpected Lower Narrows field scale")
    if len(rows) != 481:
        raise ValueError("Expected 481 readings")
    series = []
    for item in rows:
        r = item["properties"]
        if (r["monitoring_location_id"] != SITE or r["parameter_code"] != "00060"
                or r["unit_of_measure"] != "ft^3/s" or r["approval_status"] != "Approved"
                or r["qualifier"] is not None or not r["time"].endswith(("+00:00", "Z"))
                or item["geometry"] != rows[0]["geometry"]):
            raise ValueError("Unverified Lower Narrows discharge")
        series.append((datetime.fromisoformat(r["time"]).timestamp(), float(r["value"])))
    t, q = np.array(sorted(series)).T
    if not np.array_equal(t, 1707004800+np.arange(481)*900) or not ((q > 0) & (q < 10000)).all():
        raise ValueError("Discharge must cover every quarter hour exactly once")
    print(f"481 approved readings, peak {q.max():.0f} ft³/s at UTC {int(t[q.argmax()])}")
    return np.rint(1150*np.cbrt(q/1000)).astype(int)


def crossing(atlas, filename, digest, flow):
    raw = wash.crossing.verify((atlas/filename).read_bytes(), digest)
    words = np.frombuffer(raw, "<u4", offset=64).reshape(-1, 3)
    points = words/100
    points[:, 0] = (words[:, 0] & 0x1fffffff)/100
    road = sh.LineString(points[:, 1:])
    hit = road.intersection(flow)
    if not isinstance(hit, sh.Point):
        raise ValueError("Expected one river crossing per direction")
    s = np.r_[0, np.hypot(*np.diff(points[:, 1:], axis=0).T).cumsum()]
    station = np.interp(road.project(hit), s, points[:, 0])
    print(f"{filename} crosses at {station:.2f} m, {hit.x:.2f} E {hit.y:.2f} N")
    return flow.project(hit)


def banks(atlas, network, gauge):
    reaches = {}
    for feature in network:
        coords = feature["geometry"]["coordinates"]
        reaches[feature["properties"]["nhdplus_comid"]] = sh.LineString(
            np.column_stack(UTM.transform(*np.asarray(coords).T)))
    flow = sh.line_merge(sh.MultiLineString([reaches[k] for k in
                                           (22655435, 22655403, 22655395, 948090919)]), directed=True)
    if not isinstance(flow, sh.LineString):
        raise ValueError("Disconnected USGS mainstem")
    origin = crossing(atlas, "i15-route.bin", wash.crossing.OUTBOUND, flow)
    other = crossing(atlas, "i15-return.bin", NORTH, flow)
    site = sh.Point(UTM.transform(*gauge))
    reach = flow.project(site)-origin
    if abs(other-origin) > 50 or abs(reach-3994) > 1 or flow.distance(site) > 20:
        raise ValueError("Different mainstem registration or flow direction")
    print(f"Gauge projects {reach:.2f} m downstream, {flow.distance(site):.2f} m off the line")
    points = sh.get_coordinates(sh.line_interpolate_point(flow, origin+np.arange(-310, 311, 10)))
    xy = np.rint((points-ORIGIN)*10).astype(int)
    positions = ORIGIN+xy*.1
    normals = np.gradient(positions, axis=0)
    normals = np.c_[-normals[:, 1], normals[:, 0]]/np.linalg.norm(normals, axis=1)[:, None]
    ground = wash.terrain(atlas)
    bed = ground(positions)
    if bed[0] <= bed[-1]:
        raise ValueError("Mapped channel runs uphill")
    widths = []
    for sign in (1, -1):
        # Stay below the 110 ft reference width. Stop on the first local bank.
        span = np.full(len(xy), 167)
        for m in range(16, 0, -2):
            z = ground(positions+sign*m*normals)
            span = np.where(z > bed+.25, m*10-5, span)
        widths.append(span)
    left, right = widths
    outer = positions + normals*(left[:, None]*.1)
    inner = positions - normals*(right[:, None]*.1)
    boundary = sh.Polygon(np.vstack([outer, inner[::-1]]))
    sections = [sh.Polygon([outer[i], inner[i], inner[i+1], outer[i+1]]) for i in range(62)]
    if (not boundary.is_valid or not all(q.is_valid for q in sections)
            or abs(sum(q.area for q in sections)-boundary.area) > .001):
        raise ValueError("Overlapping or folded channel boundary")
    print(f"63 sections, {bed[0]:.2f} to {bed[-1]:.2f} m, widths {(left+right).min()/10}–{(left+right).max()/10} m")
    return np.c_[xy, left*256+right].ravel()


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("cache", type=Path)
    p.add_argument("atlas", type=Path)
    p.add_argument("--fetch", action="store_true")
    p.add_argument("--print-arrays", action="store_true")
    args = p.parse_args()
    if args.cache.is_symlink():
        raise ValueError("Use a regular directory")
    source = {k: obtain(args.cache, k, args.fetch) for k in URLS}
    rows = source["q10261500"]
    speed = movement(rows, source["field"], source["channel"])
    sites = banks(args.atlas, source["UM"], rows[0]["geometry"]["coordinates"])
    for name, values in (("VICTOR_SPEED", speed), ("VICTOR_BANKS", sites)):
        if args.print_arrays:
            print(f"const {name}:[u16;{len(values)}]=[")
            print(",\n".join("    "+",".join(map(str, values[i:i+15])) for i in range(0, len(values), 15))+"]")
        else:
            blood = (ROOT/"src/tripvictor.blood").read_text()
            actual = re.search(r"const "+name+r":\[u16;\d+\]=\[([^\]]+)\]", blood)
            if not actual or not np.array_equal(values, [int(x) for x in actual[1].split(",")]):
                raise ValueError(f"Unexpected {name} values")
            print(f"Verified {name} in Blood")


if __name__ == "__main__":
    main()
