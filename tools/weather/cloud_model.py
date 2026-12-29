"""Read one instantaneous whole-atmosphere cloud field via two bounded NOAA S3 requests."""
from dataclasses import dataclass
from datetime import datetime, timezone
from email.utils import parsedate_to_datetime
import hashlib
from pathlib import Path
import re
from urllib.error import HTTPError
from urllib.request import Request, urlopen

import numpy as np
import rasterio
from rasterio.io import MemoryFile

SERVER = "https://noaa-gfs-bdp-pds.s3.amazonaws.com/"
PINS = Path(__file__).with_name("earth_cloud_inputs.txt")
INVENTORY = "e541025163fad88875ee570ed3faf3d65d439498bf98d358f38d144e77d9bff3"
UTC = timezone.utc


@dataclass(frozen=True)
class Run:
    cycle: int
    lead: int

    @property
    def date(self):
        return datetime.fromtimestamp(self.cycle, UTC).strftime("%Y%m%d%H")

    @property
    def valid(self):
        return self.cycle+3600*self.lead

    @property
    def key(self):
        day, hour = self.date[:8], self.date[8:]
        return f"gfs.{day}/{hour}/atmos/gfs.t{hour}z.pgrb2.0p25.f{self.lead:03d}"

    @property
    def name(self):
        return f"{self.date[:8]}-{self.date[8:]}-{self.lead:03d}"


def runs(when):
    """The newest cycle first, then one earlier cycle for this same valid hour."""
    if not 21600 < when < 2**32-3600:
        raise ValueError("Expected UTC epoch seconds in the GFS archive")
    cycle = when//21600*21600
    lead = (when-cycle)//3600
    return Run(cycle, lead), Run(cycle-21600, lead+6)


def pins():
    data = PINS.read_bytes()
    if hashlib.sha256(data).hexdigest() != INVENTORY:
        raise ValueError("Unexpected GFS inventory")
    result = {}
    for line in data.decode("ascii").splitlines():
        if not line or line.startswith("#"):
            continue
        date, lead, index, product, start, size, index_sha, msg_sha = line.split()
        ref = datetime.strptime(date, "%Y%m%d%H").replace(tzinfo=UTC)
        run = Run(int(ref.timestamp()), int(lead))
        result[run] = ((int(index), int(product)), (int(start), int(size)), (index_sha, msg_sha))
    return result


def locate(index, run):
    """Reject pressure-level and running-average TCDC products, even for the same hour."""
    step = f"{run.lead} hour fcst" if run.lead else "anl"
    target = [f"d={run.date}", "TCDC", "entire atmosphere", step]
    rows = [line.split(":") for line in index.decode("ascii").splitlines()]
    hits = [i for i, row in enumerate(rows) if row[2:6] == target]
    if len(hits) != 1 or hits[0]+1 == len(rows):
        raise ValueError("Missing or ambiguous GFS cloud field")
    current, following = rows[hits[0]:hits[0]+2]
    first = int(current[1])
    size = int(following[1])-first
    if (int(following[0]) != int(current[0])+1 or not 0 < first < 2**31
            or not 0 < size <= 2 << 20):
        raise ValueError("Bad GFS message bounds")
    return first, size


def fetch(key, bounds=None):
    headers = {"User-Agent": "Mini World cloud cover/1.0", "Accept-Encoding": "identity"}
    limit = 128 << 10
    if bounds:
        first, limit = bounds
        headers["Range"] = f"bytes={first}-{first+limit-1}"
    request = Request(SERVER+key, headers=headers)
    with urlopen(request, timeout=30) as response:
        if response.status != (206 if bounds else 200):
            raise ValueError("NOAA did not serve the requested GFS range")
        if bounds:
            expected = rf"bytes {first}-{first+limit-1}/([0-9]+)"
            match = re.fullmatch(expected, response.headers.get("Content-Range", ""))
            if not match or int(match[1]) < first+limit:
                raise ValueError("Wrong GFS Content-Range")
        stamp = int(parsedate_to_datetime(response.headers["Last-Modified"]).timestamp())
        body = response.read(limit+1)
        if not body or len(body) > limit or (bounds and len(body) != limit):
            raise ValueError("Incomplete or oversized GFS response")
        return body, stamp


def read_field(run, when, cache, offline, pin):
    # Both the range index and message must have existed by the snapshot time.
    if pin and max(pin[0]) > when:
        return None
    if offline and (pin is None or cache is None):
        return None
    bounds, results = None, []
    for i, suffix in enumerate((".idx", ".grib2")):
        path = cache/(run.name+suffix) if cache else None
        exists = path is not None and path.exists()
        limit = bounds[1] if bounds else 128 << 10
        if path and (path.is_symlink() or (exists and (not path.is_file() or path.stat().st_size > limit))):
            raise ValueError("Unexpected GFS cache entry")
        if pin and exists:
            data, arrival = path.read_bytes(), pin[0][i]
        else:
            if offline:
                raise ValueError(f"Missing pinned GFS input {run.name}{suffix}")
            data, arrival = fetch(run.key if i else run.key+".idx", bounds)
            if exists and path.read_bytes() != data:
                raise ValueError("Supplied GFS cache differs from NOAA")
        digest = hashlib.sha256(data).hexdigest()
        if pin and (pin[0][i] != arrival or pin[2][i] != digest):
            raise ValueError("GFS input differs from the pinned edition")
        if not run.cycle <= arrival <= when:
            return None
        if not i:
            bounds = locate(data, run)
            if pin and bounds != pin[1]:
                raise ValueError("Changed GFS inventory offsets")
        results.append((path, data, arrival, digest))
    for path, data, arrival, digest in results:
        if path and not path.exists():
            path.parent.mkdir(parents=True, exist_ok=True)
            with path.open("xb") as stream:
                stream.write(data)
        print(run.name, arrival, len(data), digest)
    print(run.key, "first byte", bounds[0], "length", bounds[1])
    return results[1][1], results[1][2]


def decode(raw, run):
    if (raw[:4] != b"GRIB" or raw[7:8] != b"\x02" or raw[-4:] != b"7777"
            or int.from_bytes(raw[8:16], "big") != len(raw)):
        raise ValueError("Expected a single GRIB2 message")
    # GDAL rotates the native longitudes from 0..359.75 to -180..179.75.
    with rasterio.Env(GDAL_PAM_ENABLED="NO", GRIB_ADJUST_LONGITUDE_RANGE="YES"), \
            MemoryFile(raw) as source, source.open() as ds:
        tags = ds.tags(1)
        required = {"GRIB_ELEMENT": "TCDC", "GRIB_SHORT_NAME": "0-EATM", "GRIB_UNIT": "[%]",
                    "GRIB_REF_TIME": str(run.cycle), "GRIB_FORECAST_SECONDS": str(3600*run.lead),
                    "GRIB_VALID_TIME": str(run.valid), "GRIB_PDS_PDTN": "0"}
        if (ds.driver != "GRIB" or ds.count != 1 or ds.shape != (721, 1440)
                or not ds.crs.is_geographic
                or tuple(ds.transform)[:6] != (.25, 0., -180.125, 0., -.25, 90.125)
                or any(tags.get(k) != v for k, v in required.items())):
            raise ValueError("Unexpected GFS clock, field or coordinates")
        values = ds.read(1)
    if not np.isfinite(values).all() or values.min() < -.001 or values.max() > 100.001:
        raise ValueError("Invalid global cloud percentage")
    cloud = np.rint(values).astype("u1")
    if any(np.ptp(row) for row in (cloud[0], cloud[-1])):
        raise ValueError("Inconsistent cloud cover at a pole")
    return cloud


def prepare(when, cache=None, offline=False):
    known = pins()
    for run in runs(when):
        try:
            record = read_field(run, when, cache, offline, known.get(run))
        except HTTPError as error:
            if error.code not in (403, 404) or run in known:
                raise
            continue
        if record:
            data, arrival = record
            return run, arrival, decode(data, run)
    raise ValueError("No eligible GFS cycle for this UTC hour")
