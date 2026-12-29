"""Verified public numeric inputs for the LA Civic Center district.

Only an explicit --download may use the network. Keep the cache outside
the checkout. The reader needs no parcel, address, name or imagery layers.
"""
import argparse
import gzip
import hashlib
import io
import json
import os
from pathlib import Path
import tempfile
import urllib.parse
import urllib.request

EAST, NORTH = 385288, 3768814
COUNTY = ("https://services.arcgis.com/RmCCgQtiZLDCtblq/arcgis/rest/services/"
          "Countywide_Building_Outlines_(2020)/FeatureServer/0/query")
USGS = ("https://s3-us-west-2.amazonaws.com/usgs-lidar-public/"
        "CA_LosAngeles_1_B23/ept-data/")
INVENTORY = "24cffc1598ec139a3c97662551dd68d78555f376166b56105f2bff81c809e5d5"
PARK = "baf3a0075bff85f513a56644e6434d47992df8cbbc4e4cc81899ddb2c98b332f"


def inventory(park=False):
    name = "la_park_sources.txt" if park else "la_sources.txt"
    text = Path(__file__).with_name(name).read_bytes()
    if hashlib.sha256(text).hexdigest() != (PARK if park else INVENTORY):
        raise ValueError("Unexpected LA district inventory")
    for line in text.decode("ascii").splitlines():
        if line and not line.startswith("#"):
            key, count, size, sha = line.split()
            yield key, int(count), int(size), sha


def county_query(offset, park=False):
    params = dict(f="json", geometryType="esriGeometryEnvelope", inSR=32611,
                  spatialRel="esriSpatialRelIntersects", where="1=1",
                  geometry=("381788,3769064,385788,3773064" if park
                            else "383288,3766814,387288,3770814"),
                  returnGeometry="true",
                  outFields="OBJECTID,HEIGHT,ELEV,AREA,STATUS,DATE_,SOURCE,CODE",
                  outSR=32611, geometryPrecision=3, orderByFields="OBJECTID ASC",
                  resultOffset=int(offset), resultRecordCount=1000)
    return COUNTY + "?" + urllib.parse.urlencode(params)


def verified(data, size, digest):
    if len(data) != size or hashlib.sha256(data).hexdigest() != digest:
        raise ValueError("Unexpected LA survey response")
    return data


def source(folder, key, size, digest, download=False, park=False):
    page = key.isdecimal()
    county = "park" if park else "county"
    path = (folder / county / f"page-{int(key):05}.json.gz" if page
            else folder / "b23" / f"{key}.laz")
    if path.is_symlink() or path.parent.is_symlink():
        raise ValueError("Regular LA survey files required")
    if path.exists() or not download:
        if not path.is_file() or path.stat().st_size > max(size, 1 << 20):
            raise ValueError(f"Missing or incorrect LA input {path.name}")
        if page:
            with gzip.open(path) as fd:
                data = fd.read(size + 1)
        else:
            data = path.read_bytes()
        return verified(data, size, digest)
    url = county_query(key, park) if page else USGS + key + ".laz"
    cap = 16 << 20 if page else size
    with urllib.request.urlopen(url, timeout=35) as response:
        data = response.read(cap + 1)
    if len(data) > cap:
        raise ValueError("Oversized LA survey response")
    if page:
        data = json.dumps(json.loads(data), sort_keys=True,
                          separators=(",", ":")).encode("ascii")
    verified(data, size, digest)
    path.parent.mkdir(parents=True, exist_ok=True)
    with tempfile.NamedTemporaryFile(dir=path.parent, delete=False) as temp:
        temp.write(gzip.compress(data, mtime=0) if page else data)
    try:
        os.link(temp.name, path)
    finally:
        Path(temp.name).unlink()
    return data


def pages(folder, park=False):
    for key, count, size, digest in inventory(park):
        if not key.isdecimal():
            continue
        page = json.loads(source(folder, key, size, digest, park=park))
        if page["spatialReference"]["wkid"] != 32611 or len(page["features"]) != count:
            raise ValueError("Unexpected shape registration")
        yield from page["features"]


def buildings(folder, park=False):
    import numpy as np
    import shapely as sh

    attrs, shapes = [], []
    # Keep every original owner even if the second window also intersects
    # its boundary. Street continuity is independent of this decision.
    original = ({r["attributes"]["OBJECTID"] for r in pages(folder)} if park else set())
    for item in pages(folder, park):
        a = item["attributes"]
        if a["CODE"] == "Courtyard" or a["OBJECTID"] in original:
            continue
        if a["CODE"] != "Building" or not (0 < a["HEIGHT"] < 1500):
            raise ValueError("Invalid county record")
        # The exterior may follow one or more void rings in Esri order.
        rings = [np.array(r) - [EAST, NORTH] for r in item["geometry"]["rings"]]
        exterior = max(range(len(rings)), key=lambda j: sh.Polygon(rings[j]).area)
        outer = rings.pop(exterior)
        shape = sh.Polygon(outer, rings)
        if not shape.is_valid and rings:
            # One sub-15 m2 outbuilding contains two touching exteriors.
            shape = sh.MultiPolygon([sh.Polygon(r) for r in [outer, *rings]])
        if not shape.is_valid or abs(shape.area / (a["AREA"] * .3048**2) - 1) > .01:
            raise ValueError("Invalid outline, courtyard or area units")
        attrs.append(a)
        shapes.append(shape)
    ids = np.array([a["OBJECTID"] for a in attrs])
    if len(shapes) != (15510 if park else 8005) or (np.diff(ids) <= 0).any():
        raise ValueError("Missing or duplicate building")
    h = np.array([a["HEIGHT"] for a in attrs]) * .3048
    base = np.array([a["ELEV"] for a in attrs]) * .3048 - h
    return attrs, np.array(shapes), h, base


def measurements(folder, shapes, heights, base, park=False):
    """Keep interior returns in mm XY and cm Z, sorted by building.

    EPT uses Web Mercator for horizontal coordinates and metres for height.
    Ignore noise and retain both ground and unclassified/building returns.
    """
    import laspy
    import numpy as np
    import pyproj
    import shapely as sh

    transform = pyproj.Transformer.from_crs(3857, 32611, always_xy=True)
    tree = sh.STRtree(shapes)
    sh.prepare(shapes)
    rows = []
    for key, count, size, digest in inventory(park):
        if key.isdecimal():
            continue
        raw = source(folder, key, size, digest)
        tile = laspy.read(io.BytesIO(raw), laz_backend=laspy.LazBackend.Lazrs)
        if len(tile.points) != count:
            raise ValueError("Unexpected number of returns")
        x, y = transform.transform(np.array(tile.x), np.array(tile.y))
        xy = np.column_stack((x - EAST, y - NORTH))
        z = np.array(tile.z)
        c = np.array(tile.classification)
        good = ((np.abs(xy) < ([3630, 4340] if park else [2180, 2280])).all(axis=1)
                & (z > 35) & (z < 460) & np.isin(c, [1, 2, 6]))
        xy, z, c = xy[good], z[good], c[good]
        if not len(xy):
            continue
        i, j = tree.query(sh.points(xy))
        ok = ((z[i] > base[j] - 24) & (z[i] < base[j] + heights[j] + 30)
              & sh.contains_xy(shapes[j], *xy[i].T))
        i, j = i[ok], j[ok]
        if len(i):
            rows.append(np.rint(np.column_stack((j, xy[i], z[i], c[i]))
                                * [1, 1000, 1000, 100, 1]).astype(np.int32))
    points = np.concatenate(rows)
    points = points[np.argsort(points[:, 0], kind="stable")]
    offsets = np.r_[0, np.cumsum(np.bincount(points[:, 0], minlength=len(shapes)))]
    if len(points) != (511593 if park else 7869453):
        raise ValueError("Changed 3DEP projection or point inventory")
    return points[:, 1:], offsets


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("folder", type=Path)
    parser.add_argument("--download", action="store_true")
    parser.add_argument("--echo-park", action="store_true")
    args = parser.parse_args()
    if args.echo_park:
        for key, _, size, digest in inventory():
            if key.isdecimal():
                source(args.folder, key, size, digest, args.download)
    for i, (key, count, size, digest) in enumerate(inventory(args.echo_park), 1):
        source(args.folder, key, size, digest, args.download, args.echo_park)
        if i % 50 == 0:
            print("Verified", i, "survey files")
    print("Verified", i, "district files")


if __name__ == "__main__":
    main()
