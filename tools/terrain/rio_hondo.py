"""Reproduce the El Monte sections and hourly flow table. See docs/world/RIOHONDO.md."""
import argparse
from datetime import datetime, timezone
from email.utils import parsedate_to_datetime
from hashlib import sha256
import io
import json
from pathlib import Path
import re
from urllib.request import Request, urlopen

import h5py
import laspy
import numpy as np
from pyproj import Transformer
from shapely.geometry import LineString, Point, Polygon
from shapely import contains_xy


ROOT = Path(__file__).resolve().parents[2]
LAZ = "https://s3-us-west-2.amazonaws.com/usgs-lidar-public/CA_LosAngeles_1_B23/ept-data/"
NWM = "https://storage.googleapis.com/national-water-model/"
NLDI = "https://api.water.usgs.gov/nldi/linked-data/nwissite/USGS-11101250/navigation/"
GAUGE = ("https://api.waterdata.usgs.gov/ogcapi/v0/collections/continuous/items?f=json"
         "&monitoring_location_id=USGS-11101250&parameter_code=00060"
         "&datetime=2024-02-04T00:00:00Z/2024-02-13T00:00:00Z&limit=1000")
PREFIX = 5_350_000
OFFSET = np.array([402000., 3770000.])
SITE = np.array([403146.516, 3770572.471])
TO_UTM = Transformer.from_crs(4326, 32611, always_xy=True)
LIDAR = Transformer.from_crs(3857, 32611, always_xy=True)
SOURCE = ROOT / "src/riohondo.blood"


def load(path, url, fetch, limit, digest=None, arrival=None):
    """Only the NWM NetCDF prefix is needed. Verify its length, release time and content."""
    if not path.is_file():
        if not fetch:
            raise FileNotFoundError(path)
        headers = {"Range": f"bytes=0-{PREFIX-1}"} if arrival else {}
        with urlopen(Request(url, headers=headers), timeout=30) as reply:
            if arrival:
                assert reply.status == 206
                assert reply.headers["Content-Range"] == f"bytes 0-{PREFIX-1}/{limit}"
                assert int(parsedate_to_datetime(reply.headers["Last-Modified"]).timestamp()) == arrival
            raw = reply.read((PREFIX if arrival else limit)+1)
        if digest:
            assert sha256(raw).hexdigest() == digest
        assert 0 < len(raw) <= limit
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_bytes(raw)
    assert path.stat().st_size <= limit
    raw = path.read_bytes()
    if digest:
        assert sha256(raw).hexdigest() == digest, path
        assert len(raw) == (PREFIX if arrival else limit)
    return raw


class Prefix(io.BytesIO):
    """HDF5 checks the declared file size. Reject any access outside the pinned bytes."""
    def __init__(self, raw, size):
        super().__init__(raw)
        self.size = size

    def seek(self, position, whence=0):
        if whence == 2:
            return super().seek(self.size + position)
        return super().seek(position, whence)

    def readinto(self, buf):
        if self.tell() + len(buf) > PREFIX:
            raise ValueError("HDF5 read outside the range")
        return super().readinto(buf)


def analysis(cache, fetch, date, size, arrival, digest):
    url = (NWM + f"nwm.{date[:8]}/analysis_assim/nwm.t{date[8:]}z."
           "analysis_assim.channel_rt.tm00.conus.nc")
    raw = load(cache / (date+".part"), url, fetch, size, digest, arrival)
    t = datetime.strptime(date, "%Y%m%d%H").replace(tzinfo=timezone.utc)
    assert 0 < arrival - int(t.timestamp()) < 3600
    with h5py.File(Prefix(raw, size), "r") as f:
        assert f.attrs["model_output_valid_time"] == t.strftime("%Y-%m-%d_%H:00:00").encode()
        assert f.attrs["model_configuration"] == b"analysis_and_assimilation"
        assert f.attrs["model_output_type"] == b"channel_rt" and f.attrs["NWM_version_number"] == b"v3.0"
        # ID order must match the same file. Never substitute the station's downstream reach.
        i = 2365011
        assert list(f["feature_id"][[i, i+1, i+63]]) == [22515012, 22515014, 22515826]
        result = []
        for key, units in (("streamflow", b"m3 s-1"), ("velocity", b"m s-1")):
            field = f[key]
            assert field.attrs["units"] == units and field.attrs["add_offset"][0] == 0
            assert abs(field.attrs["scale_factor"][0] - .01) < 1e-8
            n = int(field[i])
            a, b = field.attrs["valid_range"]
            assert a <= n <= b and n != field.attrs["_FillValue"][0]
            result.append(n)
        assert f["nudge"][i] == 0
    print(date, datetime.fromtimestamp(arrival, timezone.utc), result[0]/100, result[1]/100)
    return arrival * 1000, *result


def observations(cache, fetch):
    rows = json.loads(load(cache / "11101250.json", GAUGE, fetch, 600000))["features"]
    series = {}
    for row in rows:
        r = row["properties"]
        assert r["monitoring_location_id"] == "USGS-11101250" and r["parameter_code"] == "00060"
        assert r["approval_status"] == "Approved" and r["unit_of_measure"] == "ft^3/s"
        series[int(datetime.fromisoformat(r["time"]).timestamp())] = float(r["value"])
    assert len(rows) == 865 and sorted(series) == list(range(1707004800, 1707782401, 900))
    assert [series[t] for t in (1707169500, 1707170400, 1707774300)] == [3280, 3390, 11.3]
    streams = {}
    for mode in ("UM", "UT"):
        raw = load(cache / f"r{mode}.json", NLDI+mode+"/flowlines?f=json&distance=5", fetch, 50000)
        streams[mode] = {f["properties"]["nhdplus_comid"]: LineString([
            TO_UTM.transform(*p) for p in f["geometry"]["coordinates"]])
            for f in json.loads(raw)["features"]}
    river = streams["UM"]
    branches = streams["UT"]
    for a, b in [(22515012, 22515014), (22515014, 22515826)]:
        assert river[a].coords[-1] == river[b].coords[0]
    for a, b in [(22515818, 22515014), (22515016, 22515826)]:
        assert branches[a].coords[-1] == river[b].coords[0]
    assert set(river) == {22515012, 22515014, 22515826}
    gauge = Point(TO_UTM.transform(*rows[0]["geometry"]["coordinates"]))
    flow = river[22515012]
    here = flow.project(Point(403178, 3770554))
    distance = flow.length-here+river[22515014].length+river[22515826].project(gauge)
    print(f"Approximately {distance:.0f} m by channel to the downstream gauge")
    return flow, here


def lidar(cache, fetch, name, size, count, digest):
    raw = load(cache / "lidar" / name, LAZ+name, fetch, size, digest)
    tile = laspy.read(io.BytesIO(raw))
    assert len(tile.points) == count
    x, y = LIDAR.transform(np.asarray(tile.x), np.asarray(tile.y))
    c, z = np.asarray(tile.classification), np.asarray(tile.z)
    mask = (402600 < x) & (x < 403660) & (3770200 < y) & (y < 3770900) & (z > 40) & (z < 142)
    return np.column_stack((x, y, z, c))[mask]


def section(xyz, flow, start, offset):
    along = start + offset
    point = np.array(flow.interpolate(along).coords[0])
    step = np.array(flow.interpolate(along+20).coords[0]) - flow.interpolate(along-20).coords[0]
    step /= np.linalg.norm(step)
    normal = np.array([-step[1], step[0]])
    local = xyz[np.square(xyz[:, :2]-point).sum(axis=1) < 70**2]
    p = local[(np.abs((local[:, :2]-point) @ step) < 9) & (local[:, 3] == 2)]
    t = (p[:, :2]-point) @ normal
    central = p[np.abs(t) <= 40, 2]
    if len(central) < 40:
        return None
    bed = np.percentile(central, 15)
    offsets = np.arange(-50, 51)
    profile = np.full(len(offsets), np.nan)
    for i, d in enumerate(offsets):
        samples = p[np.abs(t-d) < .9, 2]
        if len(samples) >= 2:
            profile[i] = np.median(samples)-bed
    ok = np.isfinite(profile)
    profile = np.interp(offsets, offsets[ok], profile[ok])
    flat = (np.abs(offsets) < 42) & (profile < .31)
    runs = np.flatnonzero(np.diff(np.r_[0, flat, 0])).reshape(-1, 2)
    if not len(runs):
        return None
    a, b = max(runs, key=lambda x: x[1]-x[0])
    right, left = offsets[a], offsets[b-1]
    if not (-40 <= right < 0 < left <= 40 and left-right >= 16):
        return None
    return np.r_[point + right*normal, point + left*normal, bed]


def bed_geometry(xyz, flow, here):
    cols = np.arange(-240, 421, 20)
    sections = [section(xyz, flow, here, j) for j in cols]
    assert [k for k, p in zip(cols, sections) if p is None] == [0, 20, 40, 60]
    values = np.array([p if p is not None else [np.nan]*5 for p in sections])
    ok = np.isfinite(values[:, 0])
    for j in range(5):
        values[:, j] = np.interp(cols, cols[ok], values[ok, j])
    # Smooth the two outlines, excluding the ends. The extra 420 m
    # section is used only to smooth the final end of the visible reach.
    values[1:-1, :4] = (values[:-2, :4]+6*values[1:-1, :4]+values[2:, :4])/8
    a = values[:, 0:2]
    b = values[:, 2:4]
    delta = (b-a)/np.linalg.norm(b-a, axis=1)[:, None]
    a += delta*2
    b -= delta*2
    edges = np.round((values[:, :4].reshape(-1, 2, 2)-OFFSET)*10).astype(int)
    centres = edges.mean(axis=1)
    chain = np.rint(np.r_[0, np.cumsum(np.linalg.norm(np.diff(centres, axis=0), axis=1))])
    return np.c_[edges.reshape(len(edges), 4), chain].astype(int)[:-1], values[:-1, -1]


def audit(xyz, encoded, bed):
    ends = encoded[:, :4].reshape(-1, 2, 2)*.1+OFFSET
    datum = np.array([.5, .86602540378444])
    shots, decks = 0, 0
    for i, (a, b) in enumerate(zip(ends[:-1], ends[1:])):
        ring = Polygon([*a, *b[::-1]])
        assert ring.is_valid and ring.area > 300
        p = xyz[contains_xy(ring, xyz[:, 0], xyz[:, 1])]
        g = p[p[:, 3] == 2]
        shots += len(g)
        assert not np.any(g[:, 2] > max(bed[i], bed[i+1])+.5)
        bridge = p[p[:, 3] == 17, :2]
        decks += len(bridge)
        across = (bridge-SITE) @ datum
        assert np.all((across >= -50) & (across <= 12))
    assert shots > 7000 and decks > 1000
    print(f"{shots} ground points and {decks} deck points in {len(ends)-1} sections")
    print(f"Floor elevation {bed[0]:.2f} to {bed[-1]:.2f} m")
    width = np.linalg.norm(ends[:, 1]-ends[:, 0], axis=1)
    print(f"Inset widths {width.min():.1f} to {width.max():.1f} m")


def verify(name, rows):
    source = SOURCE.read_text()
    start = source.index("=[", source.index("const "+name+":"))
    actual = [tuple(map(int, r.split(","))) for r in re.findall(
        r"\(([\d,]+)\)", source[start:source.index("]", start)])]
    expected = [tuple(map(int, r)) for r in rows]
    if actual != expected:
        for want, got in zip(expected, actual):
            if want != got:
                print("Derived", want, "in source", got)
        raise ValueError(f"Mismatch in {name}")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("cache", type=Path, help="public input cache outside the checkout")
    parser.add_argument("--fetch", action="store_true", help="request missing public inputs once")
    args = parser.parse_args()
    if not __debug__:
        parser.error("Run without Python optimization so the verification checks are active")
    cache = args.cache.resolve()
    if cache.is_relative_to(ROOT):
        parser.error("Keep the input directory outside Git")
    pins = Path(__file__).with_name("rio_hondo_inputs.txt")
    flow, here = observations(cache, args.fetch)
    points, analysis_rows = [], {}
    for line in pins.read_text().splitlines():
        if not line or line.startswith("#"):
            continue
        key, limit, field, digest = line.split()
        values = (cache, args.fetch, key, int(limit), int(field), digest)
        if re.fullmatch(r"\d+-\d+-\d+-\d+\.laz", key):
            points.append(lidar(*values))
        elif re.fullmatch(r"202402\d{4}", key):
            analysis_rows[key] = analysis(*values)
        else:
            raise ValueError(key)
    assert len(points) == 26 and len(analysis_rows) == 11
    for date, row in (("2024020421", (168, 51)), ("2024021221", (792, 85))):
        assert analysis_rows.pop(date)[1:] == row
    verify("RIO_RELEASE", [analysis_rows[f"20240205{h}"] for h in range(14, 23)])
    xyz = np.vstack(points)
    encoded, bed = bed_geometry(xyz, flow, here)
    verify("RIO_BED", encoded)
    audit(xyz, encoded, bed)
    print("Rio Hondo geometry and flow match the shared Blood tables")


if __name__ == "__main__":
    main()
