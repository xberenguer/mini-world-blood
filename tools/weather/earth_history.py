"""Build or check the 96 Earth history pairs offline, in pinned MWX1 order.

Build uses the same NumPy, rasterio and pyproj environment as earth_clouds.py.
Pass --cache again if the original eight GFS fields are in a separate directory.
Verification uses only Python's standard library and the published replay inputs.
"""
import argparse
from dataclasses import dataclass
from datetime import datetime
from hashlib import sha256
import os
from pathlib import Path
import struct
from tempfile import TemporaryDirectory
import warnings

if __package__:
    from . import check_earth_clouds as check, noaa_sources as noaa
else:
    import check_earth_clouds as check
    import noaa_sources as noaa


INPUTS = Path(__file__).with_name("earth_history_inputs.txt")
INVENTORY = "e4efbf2971dfa02431e6e949a22fb27913b2aac7f821a7dcbf5e1346ced287d8"
COUNT, REGIONAL_BYTES, MODEL_BYTES, WEST_BYTES = 96, 983172, 1038308, 61508
REGIONAL_SHA = "a2c743d4800ad20c7c9e79a97f87dd22c673fce5d9e6b6d72d2d3002004b58b6"
MODEL = "earth-history-ecl.bin"
WEST = "earth-history-west.bin"
PINS = (
    (MODEL, COUNT*MODEL_BYTES, "887f64662e76110852722a07eccc2f8f6895f70c9b4719b4927c9d3d1b9f9d33"),
    (WEST, COUNT*WEST_BYTES, "6e960524de62bddb901c62056554bc09546639c3a33b2bdda8541b5507558e94"),
)


def inventory():
    raw = INPUTS.read_bytes()
    if sha256(raw).hexdigest() != INVENTORY:
        raise ValueError("Unexpected Earth history inventory")
    fields, receipts = {}, {}
    for line in raw.decode("ascii").splitlines():
        if not line or line.startswith("#"):
            continue
        kind, *values = line.split()
        if kind == "GFS":
            date, lead, index, posted, first, size, index_sha, grib_sha = values
            cycle = datetime.strptime(date, "%Y%m%d%H").replace(tzinfo=noaa.UTC)
            fields[int(cycle.timestamp()), int(lead)] = (
                (int(index), int(posted)), (int(first), int(size)), (index_sha, grib_sha))
        elif kind == "ECW1":
            request, receipt = map(int, values)
            receipts[request] = receipt
        else:
            raise ValueError("Unknown Earth history source")
    if (len(fields), len(receipts)) != (49, 36):
        raise ValueError("Incomplete Earth history inventory")
    return fields, receipts


@dataclass(frozen=True)
class Scene:
    request: int
    source: noaa.Source
    receipt: int = 0

    def __post_init__(self):
        s = self.source
        if s.slot != 2 or not s.sha or not s.available(self.request, False):
            raise ValueError("Expected a pinned GOES mask observed before the request")
        if s.arrival <= self.request:
            if self.receipt:
                raise ValueError("An already published scan must remain ECM1")
        elif not s.arrival <= self.receipt < 4102444800:
            raise ValueError("Missing or invalid archive readback second")

    @property
    def start(self):
        start = datetime.strptime(self.source.scan[:13], "%Y%j%H%M%S")
        return int(start.replace(tzinfo=noaa.UTC).timestamp())


def scenes():
    _, receipts = inventory()
    times = noaa.replay_times()
    if len(times) != COUNT or not receipts.keys() <= set(times):
        raise ValueError("Unexpected regional request set")
    for t in times:
        source, = (s for s in noaa.pinned(t) if s.slot == 2)
        yield Scene(t, source, receipts.get(t, 0))


def checked_file(path, size, digest):
    noaa.outside(path)
    if not path.is_file() or path.stat().st_size != size:
        raise ValueError(f"Wrong size or missing {path.name}")
    h = sha256()
    with path.open("rb") as f:
        while block := f.read(1 << 20):
            h.update(block)
    if h.hexdigest() != digest:
        raise ValueError(f"Wrong digest for {path.name}")


def observations(replay):
    checked_file(replay, COUNT*REGIONAL_BYTES, REGIONAL_SHA)
    with replay.open("rb") as f:
        for scene in scenes():
            raw = f.read(REGIONAL_BYTES)
            header = struct.unpack_from("<4s31I", raw)
            s = scene.source
            if (header[0] != b"MWX1" or header[9] != scene.request or header[11] != 0
                    or not header[10] & 4 or header[18] != s.observed or header[23] != s.arrival):
                raise ValueError("Regional replay disagrees with the GOES inventory")
            yield scene, raw


def verify_west(west, scene):
    """Check registration, scan bounds and exact hindsight receipt independently."""
    if len(west) != WEST_BYTES:
        raise ValueError("Wrong western mask size")
    s = scene.source
    h = struct.unpack_from("<4s15I", west)
    if h[8:13] != (scene.request, s.observed, s.observed+1201, scene.start, s.arrival):
        raise ValueError("GOES scan or request differs from MWX1")
    if s.arrival <= scene.request:
        if check.verify(west)[:3] != (b"ECM1", scene.request, 0):
            raise ValueError("Expected a published replay mask")
        return
    if (h[:8] != (b"ECW1", WEST_BYTES, 4326, 384, 160, 4, 1, 18)
            or h[13:] != (2, scene.receipt, 0)
            or check.checksum(west[:-4]) != int.from_bytes(west[-4:], "little")):
        raise ValueError("Invalid retrospective mask or receipt")
    values = west[64:-4]
    if min(values) > 100 or any(100 < v < 255 for v in values):
        raise ValueError("Bad retrospective mask coverage")


def verify(folder, replay):
    noaa.outside(folder)
    for name, size, digest in PINS:
        checked_file(folder/name, size, digest)
    with (folder/MODEL).open("rb") as models, (folder/WEST).open("rb") as masks:
        for scene, _ in observations(replay):
            if check.verify(models.read(MODEL_BYTES))[:3] != (b"ECL1", scene.request, 0):
                raise ValueError("Model clock differs from MWX1")
            verify_west(masks.read(WEST_BYTES), scene)


def forecast_inputs(gfs, caches):
    """Pick the newest pinned cycle whose index and product both existed."""
    extra, _ = inventory()
    known = gfs.pins()
    for key, pin in extra.items():
        run = gfs.Run(*key)
        if run in known:
            raise ValueError("Duplicate GFS pin")
        known[run] = pin
    for t in noaa.replay_times():
        for run in gfs.runs(t):
            pin = known.get(run)
            if pin and max(pin[0]) <= t:
                break
        else:
            raise ValueError(f"No published GFS cycle for {t}")
        folder = next((p for p in caches if (p/(run.name+".idx")).is_file()), None)
        if folder is None:
            raise ValueError(f"Missing cached GFS field {run.name}")
        yield run, pin, folder


def western_mask(scene, raw, folder, earth):
    """Reproject the exact MWX1 mask even when publication lagged acquisition."""
    import numpy as np
    import rasterio
    from rasterio.io import MemoryFile

    s, t = scene.source, scene.request
    data = noaa.obtain(s, folder, offline=True)
    with rasterio.Env(GDAL_PAM_ENABLED="NO", GDAL_CACHEMAX=16 << 20), warnings.catch_warnings():
        warnings.simplefilter("ignore", rasterio.errors.NotGeoreferencedWarning)
        fraction, center = earth.mwx.satellite(s, data, None)
        sites = np.frombuffer(raw[128:-4], dtype=earth.mwx.SITE).reshape(320, 384)
        if not (np.array_equal(fraction, sites["cloud"]) and np.array_equal(center, sites["flags"] >> 5)):
            raise ValueError("GOES data disagree with regional cloud coverage or class")
        with MemoryFile(data, ext=".nc") as file, file.open() as root:
            layers = {key.rsplit(":", 1)[1]: key for key in root.subdatasets}
            with rasterio.open(layers["ACM"]) as ds, rasterio.open(layers["DQF"]) as flags:
                cloud = earth.sample_mask(ds.read(1), flags.read(1), ds.transform, ds.crs)
    if not scene.receipt:
        return earth.packet(b"ECM1", cloud, t, 0, s.observed, s.observed+1201, scene.start, s.arrival)
    # ECW1 records the first verified readback of this pinned historical scene.
    # Rebuilding later must never silently advance that clock or move the posting.
    body = struct.pack("<4s15I", b"ECW1", WEST_BYTES, 4326, 384, 160, 4, 1, 18, t,
                       s.observed, s.observed+1201, scene.start, s.arrival, 2, scene.receipt, 0)
    body += cloud.tobytes()
    return body+struct.pack("<I", earth.mwx.crc32c(body))


def build(folder, replay, goes_cache, caches):
    if __package__:
        from . import earth_clouds as earth
    else:
        import earth_clouds as earth

    for path in (folder, goes_cache, *caches):
        noaa.outside(path)
    if not goes_cache.is_dir() or not caches or any(not p.is_dir() for p in caches):
        raise ValueError("Supply external NOAA cache directories")
    folder.mkdir(exist_ok=True)
    for name, _, _ in PINS:
        if (folder/name).exists() or (folder/name).is_symlink():
            raise FileExistsError(folder/name)

    gfs = earth.cloud_model
    inputs = forecast_inputs(gfs, caches)
    with TemporaryDirectory(dir=folder) as temp:
        stage = Path(temp)
        with (stage/MODEL).open("xb") as models, (stage/WEST).open("xb") as masks:
            previous = None
            for (scene, raw), (run, pin, cache) in zip(observations(replay), inputs, strict=True):
                # Adjacent requests can share a GRIB field but always have separate headers.
                t = scene.request
                if run != previous:
                    message, posted = gfs.read_field(run, t, cache, offline=True, pin=pin)
                    grid = gfs.decode(message, run)
                    previous = run
                models.write(earth.packet(b"ECL1", grid, t, 0, run.valid, run.valid+3600,
                                          run.cycle, posted))
                masks.write(western_mask(scene, raw, goes_cache, earth))
        verify(stage, replay)
        for name, _, _ in PINS:
            os.link(stage/name, folder/name)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("output", type=Path, help="External directory for both history streams")
    parser.add_argument("--replay", type=Path, required=True, help="Pinned 96-record regional-skies.bin")
    parser.add_argument("--goes-cache", type=Path, help="Original GOES-18 ACMC cache")
    parser.add_argument("--cache", type=Path, action="append", help="GFS .idx and .grib2 directory, repeatable")
    parser.add_argument("--verify", action="store_true", help="Check existing streams without NOAA caches")
    args = parser.parse_args()
    if args.verify:
        if args.cache or args.goes_cache:
            parser.error("--verify only needs --replay and the output directory")
        verify(args.output, args.replay)
    else:
        if not args.cache or not args.goes_cache:
            parser.error("Offline reconstruction needs --goes-cache and at least one --cache")
        build(args.output, args.replay, args.goes_cache, args.cache)
    for name, size, digest in PINS:
        print(name, size, digest)


if __name__ == "__main__":
    main()
