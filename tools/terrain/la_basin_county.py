"""Verify (or explicitly fetch) the public LAH1 survey sources.

No parcel geometry, street addresses or personal attributes are requested.
The skyline audit reads only a sparse selection of 3DEP point-cloud nodes.
"""
import argparse
from collections import defaultdict
import gzip
import hashlib
import io
import json
import os
from pathlib import Path
import tempfile
import time
import urllib.parse
import urllib.request

if __package__:
    from . import la_sources
else:
    import la_sources

COUNTY_PIN = "15dc0b623543c81f7fa0eb7414b8d3ac2b203c41a678136ee1502a6079b4bb09"
HEIGHT_PIN = "ffcecf9c1e6ddc2c6fb4e9fdc0723ebc5efb8b08c0a9b0567b2dba7e51202991"
LAST = 3293177
STEP = 4000
FIELDS = ("OBJECTID", "HEIGHT", "AREA", "DATE_")


def inventory(name, pin):
    raw = Path(__file__).with_name(name).read_bytes()
    if hashlib.sha256(raw).hexdigest() != pin:
        raise ValueError(f"Unexpected survey inventory {name}")
    for line in raw.decode("ascii").splitlines():
        if line and not line.startswith("#"):
            yield line.split()


def survey():
    total = 0
    expected = 1
    for key, count, size, sha in inventory("la_basin_county.txt", COUNTY_PIN):
        if int(key) != expected or not 0 <= int(count) <= STEP:
            raise ValueError("Incomplete County survey")
        yield int(key), int(count), int(size), sha
        total += int(count)
        expected += STEP
    if total != 3115967 or not LAST < expected <= LAST+STEP:
        raise ValueError("Unexpected total in County survey")


def peak_inventory():
    files = {}
    sites = defaultdict(list)
    for name, size, sha, keys in inventory("la_basin_peaks.txt", HEIGHT_PIN):
        if name in files:
            raise ValueError("Duplicate elevation node")
        files[name] = (int(size), sha)
        for key in keys.split(","):
            sites[int(key)].append(name)
    if (len(files), len(sites)) != (225, 397):
        raise ValueError("Unexpected peak inventory")
    return files, sites


def county_query(start):
    if start not in range(1, LAST+1, STEP):
        raise ValueError("Unregistered page")
    stop = min(LAST, start+STEP-1)
    params = dict(f="json", where=f"OBJECTID BETWEEN {start} AND {stop} AND CODE='Building'",
                  returnGeometry="true", outFields=",".join(FIELDS), outSR=32611,
                  geometryPrecision=2, orderByFields="OBJECTID ASC", resultType="tile",
                  resultOffset=0, resultRecordCount=STEP)
    return la_sources.COUNTY + "?" + urllib.parse.urlencode(params)


def canonical(raw, start, count):
    page = json.loads(raw)
    if (page.get("error") or page.get("exceededTransferLimit")
            or page["spatialReference"]["wkid"] != 32611):
        raise ValueError("Incomplete or misprojected County response")
    records = page["features"]
    keys = [item["attributes"]["OBJECTID"] for item in records]
    if (len(keys) != count or keys != sorted(set(keys)) or
            keys and not start <= keys[0] <= keys[-1] <= min(start+STEP-1, LAST)):
        raise ValueError("Missing, duplicated or misplaced County outline")
    for item in records:
        if (set(item) != {"attributes", "geometry"} or set(item["attributes"]) != set(FIELDS)
                or set(item["geometry"]) != {"rings"}):
            raise ValueError("Additional County response fields")
    return json.dumps(records, sort_keys=True, separators=(",", ":")).encode("ascii")


def retrieve(url, maximum):
    request = urllib.request.Request(url, headers={"User-Agent": "MiniWorldTerrain/1.0",
                                                   "Accept-Encoding": "gzip"})
    for attempt in range(4):
        try:
            with urllib.request.urlopen(request, timeout=45) as response:
                raw = response.read(maximum+1)
            if len(raw) > maximum:
                raise ValueError("Source too large")
            if raw.startswith(b"\x1f\x8b"):
                with gzip.GzipFile(fileobj=io.BytesIO(raw)) as archive:
                    raw = archive.read(maximum+1)
                if len(raw) > maximum:
                    raise ValueError("Decoded source too large")
            return raw
        except OSError:
            if attempt == 3:
                raise
            time.sleep(2**attempt)


def source(path, size, sha, page=None, download=False):
    if path.is_symlink() or path.parent.is_symlink():
        raise ValueError("Regular source files required")
    if path.exists() or not download:
        if not path.is_file() or path.stat().st_size > max(size, 1 << 20):
            raise ValueError(f"Missing or incorrect source file {path.name}")
        with (gzip.open(path) if page else path.open("rb")) as fd:
            raw = fd.read(size+1)
        return la_sources.verified(raw, size, sha)
    if path.resolve().is_relative_to(Path(__file__).resolve().parents[2]):
        raise ValueError("Keep survey data outside the checkout")
    if page:
        start, count = page
        raw = canonical(retrieve(county_query(start), 24 << 20), start, count)
    else:
        raw = retrieve(la_sources.USGS + path.name, size)
    la_sources.verified(raw, size, sha)
    path.parent.mkdir(parents=True, exist_ok=True)
    with tempfile.NamedTemporaryFile(dir=path.parent) as temp:
        temp.write(gzip.compress(raw, compresslevel=3, mtime=0) if page else raw)
        temp.flush()
        os.link(temp.name, path)
    time.sleep(.18)
    return raw


def pages(folder, download=False):
    for start, count, size, sha in survey():
        path = folder / "county" / f"{start:07}.json.gz"
        yield source(path, size, sha, (start, count), download)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("folder", type=Path)
    parser.add_argument("--download", action="store_true", help="Retrieve missing pinned sources")
    args = parser.parse_args()
    for i, _ in enumerate(pages(args.folder, args.download), 1):
        if i % 40 == 0:
            print("Verified County source pages", i, flush=True)
    files, sites = peak_inventory()
    for key, (size, sha) in files.items():
        source(args.folder / "b23" / f"{key}.laz", size, sha, download=args.download)
    print("Verified", i, "County pages and", len(files), "3DEP nodes at", len(sites), "locations")


if __name__ == "__main__":
    main()
