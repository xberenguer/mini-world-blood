"""Acquire the registered inputs in web/maps.sh's private working directory.

Only public source files are handled here. Blood owns all survey processing.
"""
from email.utils import parsedate_to_datetime
import errno
import gzip
import hashlib
from http.client import IncompleteRead
import os
from pathlib import Path
import socket
import ssl
import tempfile
import time
from urllib.error import HTTPError, URLError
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


def copy_body(stream, dest, name, size, expected):
    digest = hashlib.sha256()
    while size:
        block = stream.read(min(size, 1024 * 1024))
        if not block:
            # A sized HTTP read can return EOF without raising IncompleteRead.
            raise IncompleteRead(b"", size)
        digest.update(block)
        dest.write(block)
        size -= len(block)
    if stream.read(1) or digest.hexdigest() != expected:
        raise SystemExit(f"Changed district input: {name}")


def copy_checked(stream, name, size, expected):
    with open(name, "xb") as dest:
        try:
            copy_body(stream, dest, name, size, expected)
        except IncompleteRead:
            raise SystemExit(f"Short district input: {name}") from None
    print(f"{name}: OK", flush=True)


class FixedSources(HTTPRedirectHandler):
    def redirect_request(self, *args):
        raise SystemExit("District source redirected. Review the pinned URL.")


def retry_delay(error, attempt):
    delay = 2 << attempt
    if isinstance(error, HTTPError):
        error.close()
        if error.code != 429 and not 500 <= error.code < 600:
            return None
        value = (error.headers.get("Retry-After", "") if error.headers else "").strip()
        if value:
            try:
                wait = (float(value) if value.isdecimal()
                        else parsedate_to_datetime(value).timestamp() - time.time())
                delay = max(delay, wait)
            except (TypeError, ValueError, OverflowError):
                pass  # A malformed hint does not disable the local backoff.
        return delay
    cause = error.reason if isinstance(error, URLError) else error
    if isinstance(cause, ssl.SSLError):
        return None
    if isinstance(cause, (ConnectionError, socket.timeout, TimeoutError, IncompleteRead)):
        return delay
    if isinstance(cause, socket.gaierror):
        return delay if cause.errno == socket.EAI_AGAIN else None
    if isinstance(cause, OSError) and cause.errno in (
            errno.ENETDOWN, errno.ENETUNREACH, errno.EHOSTUNREACH, errno.ETIMEDOUT):
        return delay
    return None


def download(name, url, size, expected):
    if os.path.lexists(name):
        raise FileExistsError(name)
    opener = build_opener(FixedSources)
    deadline = time.monotonic() + 240
    retries = 4
    for attempt in range(retries + 1):
        # Start from byte zero each time. Publish only a complete, checked
        # file, without replacing a destination created during the transfer.
        with tempfile.TemporaryDirectory(dir=Path(name).parent) as scratch:
            part = Path(scratch) / "part"
            try:
                with opener.open(url, timeout=120) as source, part.open("xb") as dest:
                    length = getattr(source, "headers", {}).get("Content-Length")
                    if length is not None and length.strip() != str(size):
                        raise SystemExit(f"Changed district input size: {name}")
                    copy_body(source, dest, name, size, expected)
            except (OSError, IncompleteRead) as error:
                delay = retry_delay(error, attempt)
                # Never ignore a long server backoff by retrying earlier.
                if attempt == retries or delay is None or delay > 60 or time.monotonic() + delay >= deadline:
                    if isinstance(error, IncompleteRead):
                        raise SystemExit(f"Short district input: {name}") from None
                    raise
                reason = f"HTTP {error.code}" if isinstance(error, HTTPError) else type(error).__name__
            else:
                os.link(part, name)
                print(f"{name}: OK", flush=True)
                return
        print(f"{name}: {reason}, retry {attempt+1}/{retries} in {delay:g}s", flush=True)
        time.sleep(delay)


def fetch(name, url, size, expected):
    if "DISTRICT_INPUTS" in os.environ:
        base = Path(os.environ["DISTRICT_INPUTS"])
        path = base / name
        if name == "nevada-latest.osm.pbf" and "PBF" in os.environ:
            path = Path(os.environ["PBF"])
        if (not base.is_absolute() or not path.is_absolute() or path.is_symlink()
                or not path.is_file() or path.stat().st_size != size):
            raise SystemExit(f"Missing or invalid local district input: {name}")
        with path.open("rb") as source:
            copy_checked(source, name, size, expected)
        return
    if "PBF" in os.environ:
        raise SystemExit("Set DISTRICT_INPUTS for a fully offline district build.")
    if url.startswith(NAIP):
        time.sleep(2)
    download(name, url, size, expected)


# Optional, explicit reuse of this exact public edition. Keep the archive
# identity separate from the decoded survey pins. No art, local maps, fetch
# URLs supplied by the caller or private inputs belong in this transaction.
PUBLIC_MAPS = {
    "south.bin": (42467360, 22895522, "06da5fcd520233eaac8ab9e1a3084df1d9c37f17bf7c7375681337df9144dc2e"),
    "north.bin": (65667108, 38393329, "97f1fad96a6e5a0977af53d0cd9010382b29482fb7578b3d9fa5306a07228535"),
    "valley.bin": (87012388, 53173413, "be0b71f44d1e23c4a9033536896549e4eca65938312b5e09a45dd5f141a932b9"),
    "sun.bin": (21286236, 5689556, "04f1e24debc4ca4d62bcf608261f8189db8b6d92b866757ee4f5942c23f5c4ac"),
    "west.bin": (84983844, 52869404, "ef9dd7e4530386a4989a22cb24c6653a3c90b70274f9ac8765ff7d3d0cf41957"),
    "summerlin.bin": (84983844, 49649141, "4a09855da2a1794d652fbd3cb7fad0af59fb2a6ddd2a646e5bebf043bcb3b3b1"),
    "northcast.bin": (5716, 2720, "3c21e8e1727cc551f0f6cde469c9af8ee072c439351a349b70f98cfc9119ad12"),
}


def published():
    if "PBF" in os.environ or "DISTRICT_INPUTS" in os.environ:
        raise SystemExit("Choose published maps or offline district inputs separately.")
    manifest = Path(__file__).with_name("district.sha256")
    pins = {name: digest for digest, name in
            (line.split() for line in manifest.read_text().splitlines())}
    del pins["nevada-roofs.bin"]  # Build intermediate, never served.
    pins["northcast.bin"] = "1b5d9b4160038afca32e282eadde7c2621b29d097f2385f28327408fede223b0"
    if pins.keys() != PUBLIC_MAPS.keys():
        raise SystemExit("Refresh the published district registry for this revision.")
    for name, (size, packed_size, packed_digest) in PUBLIC_MAPS.items():
        archive = name + ".gz"
        download(archive, "https://xberenguer.github.io/mini-world-blood/" + archive,
                 packed_size, packed_digest)
        with gzip.open(archive, "rb") as source:
            copy_checked(source, name, size, pins[name])


def main():
    if os.environ.get("DISTRICT") != "1":
        raise SystemExit("Use DISTRICT=1 web/maps.sh with a fresh site.")
    if os.environ.get("PUBLISHED_DISTRICT") == "1":
        published()
        return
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
