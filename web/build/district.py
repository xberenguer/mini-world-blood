"""Acquire the registered inputs in web/maps.sh's private working directory.

Only public source files are handled here. Blood owns all survey processing.
"""
import hashlib
import os
from pathlib import Path
import time
from urllib.parse import urlencode
from urllib.request import build_opener, HTTPRedirectHandler
import zipfile


NAIP = "https://apps.geo.fpac.usda.gov/geo-imagery/rest/services/naip/conus_naip/ImageServer/exportImage"
# Each source row supplies the RGB and near-infrared exports, in that order.
TILES = (
    (126223, "-5448_-2464_-2000_232", 3448,
     "-12833903.57165448,4310184.38704803,-12829638.798273865,4313529.883751636",
     (15400656, "3fbb8a56738f4bb7a36f48aa87d65b6f814fd74fea002d211c2d50561ec04420"),
     (5018694, "40ead5e171b2eab32b9bfc09cbb5291fd18d7db0fe47f61e51aa551b1445efc7")),
    (126223, "-5448_232_-2000_2928", 3448,
     "-12833903.57165448,4313529.883751636,-12829638.798273865,4316876.414541462",
     (17215188, "c60a79ea042016c4de5fff4267bf4c6c944617e5f9aa6c98d36cf22b7e70fd80"),
     (5637416, "e984ba4bafa709c0f5315830e73654b45d08f8bc98e19a543cf470fb2b93cc60")),
    (126220, "-2000_-2464_2560_232", 4560,
     "-12829638.798273865,4310184.38704803,-12823998.610740338,4313529.883751636",
     (20431782, "9dc142e959fb78cab1d8cb49bf88508fe02ae168331baee87651c90e292b284d"),
     (6688351, "054ba30e7afd67fff2f118c43bad4ea0b10868d9854675d1b2353eb60f5c25c6")),
    (126220, "-2000_232_2560_2928", 4560,
     "-12829638.798273865,4313529.883751636,-12823998.610740338,4316876.414541462",
     (22336526, "a90efc4a63c5fffa76f6034791f3cd7bf71ceb65271bd33ac7ba7f6ffe46ac12"),
     (7453330, "8ce24fbc828dec215f57cd784f1acc9c86ad29e5e1bbdd34bff88e67ab1e7c92")),
)


def copy_checked(stream, name, size, expected):
    digest = hashlib.sha256()
    with open(name, "xb") as dest:
        while size:
            block = stream.read(min(size, 1024 * 1024))
            if not block:
                raise SystemExit(f"Short district input: {name}")
            digest.update(block)
            dest.write(block)
            size -= len(block)
        if stream.read(1) or digest.hexdigest() != expected:
            raise SystemExit(f"Changed district input: {name}")
    print(f"{name}: OK", flush=True)


class FixedSources(HTTPRedirectHandler):
    def redirect_request(self, *args):
        raise SystemExit("District source redirected. Review the pinned URL.")


def fetch(name, url, size, expected):
    if "DISTRICT_INPUTS" in os.environ:
        base = Path(os.environ["DISTRICT_INPUTS"])
        path = base / name
        if name == "nevada-latest.osm.pbf" and "PBF" in os.environ:
            path = Path(os.environ["PBF"])
        if (not base.is_absolute() or not path.is_absolute() or path.is_symlink()
                or not path.is_file() or path.stat().st_size != size):
            raise SystemExit(f"Missing or invalid local district input: {name}")
        source = path.open("rb")
    else:
        if "PBF" in os.environ:
            raise SystemExit("Set DISTRICT_INPUTS for a fully offline district build.")
        if url.startswith(NAIP):
            time.sleep(2)
        source = build_opener(FixedSources).open(url, timeout=120)
    with source:
        copy_checked(source, name, size, expected)


def main():
    if os.environ.get("DISTRICT") != "1":
        raise SystemExit("Use DISTRICT=1 web/maps.sh with a fresh site.")
    fetch("nevada-latest.osm.pbf",
          "https://download.geofabrik.de/north-america/us/nevada/nevada-261226.osm.pbf",
          124670407, "9c3bddcb5d2fcbc0c648e59301325a34def8986118c1943c26db9afa77ee3c25")
    fetch("Nevada.geojson.zip",
          "https://minedbuildings.z5.web.core.windows.net/legacy/usbuildings-v2/Nevada.geojson.zip",
          39893988, "5a6a9e51368e427d0e9c6b5485cb40c77af89be167319ffe46f824c15feefe0c")
    with zipfile.ZipFile("Nevada.geojson.zip") as archive, archive.open("Nevada.geojson") as member:
        copy_checked(member, "Nevada.geojson", 310487266,
                     "0d99e0dd66a799d615689447e3f5014bff2f349cce0bf51fd105a1e69c39492b")
    Path("naip").mkdir()
    for raster, stem, width, bounds, rgb, nir in TILES:
        rule = '{"mosaicMethod":"esriMosaicLockRaster","lockRasterIds":[%d]}' % raster
        for plane, fmt, bands, spec in [("rgb", "png24", "0,1,2", rgb), ("nir", "png", "3", nir)]:
            query = urlencode(dict(bbox=bounds, bboxSR=3857, imageSR=3857, size=f"{width},2696",
                                   format=fmt, bandIds=bands, mosaicRule=rule,
                                   interpolation="RSP_BilinearInterpolation",
                                   adjustAspectRatio="false", f="image"))
            fetch(f"naip/{plane}-{raster}-{stem}.png", f"{NAIP}?{query}", *spec)


if __name__ == "__main__":
    main()
