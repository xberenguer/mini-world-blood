"""Verify projected OC outlines, Census boundary and 2011 USGS point samples.

The default path is offline. The explicit downloader only accepts responses
matching the frozen field set, geometry, length and digest.
"""
import argparse
from collections import defaultdict
import gzip
import json
import os
from pathlib import Path
import tempfile
import time
import urllib.parse

if __package__:
    from . import la_basin_county as county
    from . import la_sources
else:
    import la_basin_county as county
    import la_sources

COUNTY_PIN = "375ec88b9a3d03c306b3fb929fa67cef2d2d4cbadaa84d5b406ff6b6074245e0"
HEIGHT_PIN = "10f7e218e75793b7eb62ae6ebfb790bcd5cda0e513b188789e194b2a64c89e94"
BOUNDARY_PIN = "544115eb103d07a25f317a0875b16ed044ead96a1fd537e0f5163f4f563a933d"
OUTLINES = ("https://www.ocgis.com/arcpub/rest/services/Map_Layers/"
            "Building_Footprints/FeatureServer/0/query")
BORDER = ("https://tigerweb.geo.census.gov/arcgis/rest/services/"
          "TIGERweb/State_County/MapServer/1/query")
CLOUD = "https://s3-us-west-2.amazonaws.com/usgs-lidar-public/CA_OrangeCo_2011/ept-data/"
FIELDS = ("OBJECTID", "Height", "Shape__Area")
STEP = 1000


def survey():
    expected = 1
    total = 0
    for row in county.inventory("la_orange_county.txt", COUNTY_PIN):
        start, count, size, sha = row
        if int(start) != expected or not 0 < int(count) <= STEP:
            raise ValueError("Incomplete Orange County inventory")
        yield int(start), int(count), int(size), sha
        expected += STEP
        total += int(count)
    if expected != 756001 or total != 754811:
        raise ValueError("Changed Orange County coverage")


def peaks():
    files = {}
    sites = defaultdict(list)
    for name, size, sha, keys in county.inventory("la_orange_peaks.txt", HEIGHT_PIN):
        if name in files:
            raise ValueError("Repeated Orange County 3DEP node")
        files[name] = (int(size), sha)
        for key in keys.split(","):
            sites[int(key)].append(name)
    if (len(files), len(sites)) != (270, 317):
        raise ValueError("Incomplete Orange County height inventory")
    return files, sites


def query(start):
    if start is None:
        params = dict(f="json", where="GEOID='06059'", outFields="GEOID",
                      returnGeometry="true", outSR=32611, geometryPrecision=2)
        return BORDER + "?" + urllib.parse.urlencode(params)
    if start not in range(1, 756001, STEP):
        raise ValueError("Unregistered Orange County request")
    params = dict(f="json", where=f"OBJECTID BETWEEN {start} AND {start+STEP-1}",
                  orderByFields="OBJECTID ASC", outSR=32611, geometryPrecision=2,
                  returnGeometry="true", outFields=",".join(FIELDS))
    return OUTLINES + "?" + urllib.parse.urlencode(params)


def canonical(response, start, count):
    page = json.loads(response)
    if (page.get("error") or page.get("exceededTransferLimit")
            or page["spatialReference"]["wkid"] != 32611 or len(page["features"]) != count):
        raise ValueError("Missing or misaligned Orange County data")
    records = page["features"]
    allowed = {"GEOID"} if start is None else set(FIELDS)
    for item in records:
        if (set(item) != {"attributes", "geometry"} or set(item["attributes"]) != allowed
                or set(item["geometry"]) != {"rings"}):
            raise ValueError("Unexpected Orange County attributes")
    if start is None:
        if count != 1 or records[0]["attributes"]["GEOID"] != "06059":
            raise ValueError("Incorrect Census county")
    else:
        keys = [f["attributes"]["OBJECTID"] for f in records]
        if keys != sorted(set(keys)) or not start <= keys[0] <= keys[-1] < start+STEP:
            raise ValueError("Misplaced or duplicate Orange County records")
    return json.dumps(records, sort_keys=True, separators=(",", ":")).encode("ascii")


def source(path, size, sha, page=None, download=False):
    if path.exists() or not download:
        return county.source(path, size, sha, page)
    if (path.parent.is_symlink() or path.is_symlink() or
            path.resolve().is_relative_to(Path(__file__).resolve().parents[2])):
        raise ValueError("Use regular survey files outside the project")
    if page:
        raw = canonical(county.retrieve(query(page[0]), 3 << 20), *page)
    else:
        raw = county.retrieve(CLOUD + path.name, size)
    la_sources.verified(raw, size, sha)
    path.parent.mkdir(parents=True, exist_ok=True)
    with tempfile.NamedTemporaryFile(dir=path.parent) as temp:
        temp.write(gzip.compress(raw, compresslevel=4, mtime=0) if page else raw)
        temp.flush()
        os.link(temp.name, path)
    time.sleep(.18)
    return raw


def boundary(folder, download=False):
    raw = source(folder / "county-06059.json.gz", 41591, BOUNDARY_PIN, (None, 1), download)
    return json.loads(raw)[0]["geometry"]["rings"]


def pages(folder, download=False):
    for start, count, size, sha in survey():
        path = folder / "county" / f"orange-{start:07}.json.gz"
        yield source(path, size, sha, (start, count), download)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("folder", type=Path)
    parser.add_argument("--download", action="store_true", help="Fetch missing verified inputs")
    args = parser.parse_args()
    boundary(args.folder, args.download)
    for i, _ in enumerate(pages(args.folder, args.download), 1):
        if i % 40 == 0:
            print("Verified Orange County pages", i, flush=True)
    files, sites = peaks()
    for name, (size, sha) in files.items():
        source(args.folder / "point" / f"{name}.laz", size, sha, download=args.download)
    print("Verified Census boundary,", i, "County pages and", len(files), "3DEP nodes for",
          len(sites), "unusual heights")


if __name__ == "__main__":
    main()
