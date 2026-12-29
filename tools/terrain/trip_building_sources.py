"""Fetch and verify the narrow TRB1 county and 3DEP survey inputs."""
import argparse
import hashlib
import json
import os
from pathlib import Path
import re
import tempfile
import time
from urllib.parse import urlencode

import numpy as np
import shapely as sh
from shapely.ops import substring

if __package__:
    from . import la_basin_county as county, la_sources
else:
    import la_basin_county as county
    import la_sources

INVENTORY = "0ca5e4ead49fc051f8d6cd697506efff5854ea17bcd4cf095746476dc9978764"
ROUTE = "5d928252207f7e5a27746472d64eab631b180f9f068a5c2bd1bb03dfb12c75c6"
SB = ("https://services.arcgis.com/aA3snZwJfFkVyDuP/arcgis/rest/services/"
      "2D_Building_Footprints_2021/FeatureServer/0/query")
USGS = "https://s3-us-west-2.amazonaws.com/usgs-lidar-public/"
PROJECTS = {"clark": "NV_ClarkCo_2_B22", "pass": "CA_MountainPass_B1_2019",
            "qa": "CA_FEMAR9Southeast_2_D24", "baker": "CA_FEMALevee_2_D23"}
COLUMNS = ("FID", "Height", "Elevation", "Area")


def alignment(path):
    """Read absolute centimetres from the public I15B edition."""
    if path.is_symlink() or not path.is_file() or path.stat().st_size != 44224:
        raise ValueError("Expected the registered I15B road")
    data = la_sources.verified(path.read_bytes(), 44224, ROUTE)
    rows = np.frombuffer(data, "<u4", offset=64).reshape(-1, 3)
    return rows[:, 1:].astype("f8") / 100, rows[:, 0] >> 29


def query(route, km, page):
    if km not in range(200, 380, 10) or page not in range(7):
        raise ValueError("Outside the approved 2021 county corridor")
    segment = substring(route, km*1000, (km+10)*1000).simplify(20)
    points = [list(map(round, p)) for p in segment.coords]
    geometry = json.dumps(dict(paths=[points]), separators=(",", ":"))
    # Include overlap at page ends. Exact distances use the unsimplified road.
    params = dict(f="json", geometry=geometry, distance=900, units="esriSRUnit_Meter",
                  inSR=32611, outSR=32611, geometryType="esriGeometryPolyline",
                  geometryPrecision=2, spatialRel="esriSpatialRelIntersects",
                  orderByFields="FID ASC", resultOffset=page*2000, resultRecordCount=2000,
                  outFields=",".join(COLUMNS))
    return SB + "?" + urlencode(params)


def canonical(data):
    page = json.loads(data)
    rows = page["features"]
    if (page.get("error") or len(rows) > 2000 or
            page.get("exceededTransferLimit") and len(rows) != 2000 or
            rows and page["spatialReference"]["wkid"] != 32611):
        raise ValueError("Unregistered county projection or truncated page")
    last = -1
    for item in rows:
        record = item["attributes"]
        if (set(item) != {"attributes", "geometry"} or set(record) != set(COLUMNS)
                or set(item["geometry"]) != {"rings"} or record["FID"] <= last):
            raise ValueError("Unexpected fields, geometry or sorting")
        last = record["FID"]
    return json.dumps(rows, sort_keys=True, separators=(",", ":")).encode("ascii")


def index():
    key_pattern = (r"(sb-[23]\d0-[0-6]\.json|"
                   r"(?:clark|pass|qa|baker)-(?:8|9|10)-\d{1,3}-\d{1,3}-\d{1,3}\.laz)")
    inventory = {}
    for key, size, digest in county.inventory("trip_buildings.txt", INVENTORY):
        if (key in inventory or not 0 < int(size) < 2 << 20 or
                not re.fullmatch(key_pattern, key)):
            raise ValueError("Unexpected or duplicate source in TRB1 inventory")
        inventory[key] = int(size), digest
    return inventory


def source(folder, key, spec, route=None, download=False):
    path = folder / key
    size, digest = spec
    if path.is_symlink() or folder.is_symlink():
        raise ValueError("Expected regular survey inputs")
    if path.exists() or not download:
        if not path.is_file() or path.stat().st_size != size:
            raise ValueError(f"Missing or inconsistent TRB1 survey input {key}")
        return la_sources.verified(path.read_bytes(), size, digest)
    if path.resolve().is_relative_to(Path(__file__).resolve().parents[2]):
        raise ValueError("Keep survey data outside the checkout")
    if key.startswith("sb-"):
        _, km, page = path.stem.split("-")
        data = canonical(county.retrieve(query(route, int(km), int(page)), 2 << 20))
    else:
        project, name = key.split("-", 1)
        data = county.retrieve(USGS+PROJECTS[project]+"/ept-data/"+name, size)
    la_sources.verified(data, size, digest)
    folder.mkdir(exist_ok=True, parents=True)
    with tempfile.NamedTemporaryFile(dir=folder) as tmp:
        tmp.write(data)
        tmp.flush()
        os.link(tmp.name, path)
    time.sleep(.15)
    return data


def pages(folder):
    """Yield each public outline once, including overlapping search windows."""
    known = set()
    for key, spec in index().items():
        if not key.startswith("sb-"):
            continue
        for item in json.loads(source(folder, key, spec)):
            fid = item["attributes"]["FID"]
            if fid not in known:
                known.add(fid)
                yield item


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("route", type=Path)
    p.add_argument("folder", type=Path)
    p.add_argument("--download", action="store_true")
    args = p.parse_args()
    route = sh.LineString(alignment(args.route)[0])
    files = index()
    size = sum(len(source(args.folder, key, spec, route, args.download))
               for key, spec in files.items())
    print(f"Verified {len(files)} TRB1 inputs, {size:,} bytes")


if __name__ == "__main__":
    main()
