"""Strict allow-list for the optional public observation archive."""
import hashlib
import re
from gzip import GzipFile
from pathlib import Path
import stat
from io import BytesIO
from zipfile import ZipFile

REGIONAL_PINS = (
    ("regional-skies.bin", 88485480, "5eaed202f5392b78bddf1af6cb11b1e8b88dc827ffb712848182751388a65bd8"),
    ("regional-replay.csv", 611729, "0162347e823f3ac9bcd420def5eb9b8286bf120751186eb0c6b216d746b48541"),
    ("sepulveda.bin", 1556, "3d1e1d4a2caa559fc170f837a91c5fc0961f944b27f2dce55f0ee6ef629e1afe"),
    ("earth-ecl.bin", 8306464, "8a67844a4ee195639974b2031df46d1b5544ecb1e76fbd813e801ae882e9cf6a"),
    ("earth-ecm.bin", 492064, "6db798187241c44750e7db188b100ad5d897eab1b649ec9dae97b64130cbe860"),
    ("la-sepulveda-ground.bin", 124248, "b4143b19fa7360219ac4dd3abda450028731b550626fef75f249fe9d706fd899"),
    ("i15-snow.bin", 53078, "726cbbf911f94d3caec762eaf5d017ca8ade71e01500bcd87073a100ad423bff"),
    ("earth.bin", 58321092, "2223e7be369e238236784b788d32647ed043c267392083432203b13405510d48"),
)
FIELD, REPORTS, RIVER, MODEL, WEST, BANKS, SNOW, EARTH = REGIONAL_PINS
LA_WEATHER = (RIVER, FIELD, REPORTS, BANKS)
DRIVE_WEATHER = (FIELD, REPORTS, SNOW)
EARTH_WEATHER = (EARTH, MODEL, WEST, FIELD)
ARCHIVE_SIZE = 29475392
ARCHIVE_SHA = "b782a3dead8418189ca5b5801bcf14ac7e6c7152a7d6f5d7dd06be184db31356"


def find_layer(folder, page, pin):
    _, size, digest = pin
    pattern = (rf'data-size="{size}" data-archive="([0-9a-f]{{64}})" '
               rf'data-codec="raw" data-digest="{digest}"')
    hits = re.findall(pattern, page)
    if len(hits) != 1:
        raise ValueError("Expected one shared LA observation layer")
    key = hits[0]
    src = folder / (key + ".gz")
    if src.is_symlink() or not src.is_file() or src.stat().st_size > size+65536:
        raise ValueError("Invalid weather layer")
    wire = src.read_bytes()
    if hashlib.sha256(wire).hexdigest() != key:
        raise ValueError("Unexpected gzip digest")
    with GzipFile(fileobj=BytesIO(wire)) as stream:
        raw = stream.read(size+1)
    if len(raw) != size or hashlib.sha256(raw).hexdigest() != digest:
        raise ValueError("Unexpected observation data")
    return key


def shared_keys(site):
    """Verify both stored LA streams before another viewer links to them."""
    la = site / "la"
    source = la / "index.html"
    if (la.is_symlink() or source.is_symlink() or not source.is_file()
            or source.stat().st_size > 4*1024*1024):
        raise ValueError("Missing or invalid LA page")
    page = source.read_text(encoding="utf-8")
    return {pin[0]: find_layer(la, page, pin) for pin in (FIELD, REPORTS)}


def unpack_weather(path, output, layers):
    """Copy just the requested, verified inputs to an empty staging area."""
    if (output.is_symlink() or not output.is_dir()
            or output.resolve().is_relative_to(Path(__file__).resolve().parents[1])):
        raise ValueError("Use an external staging directory")
    if not layers or any(layer not in REGIONAL_PINS for layer in layers) or len(set(layers)) != len(layers):
        raise ValueError("Unknown observation layer selection")
    if path.is_symlink() or not path.is_file() or path.stat().st_size != ARCHIVE_SIZE:
        raise ValueError("Wrong observation archive or path")
    raw = path.read_bytes()
    if hashlib.sha256(raw).hexdigest() != ARCHIVE_SHA:
        raise ValueError("Unexpected observation archive")
    with ZipFile(BytesIO(raw)) as z:
        if z.namelist() != [p[0] for p in REGIONAL_PINS] + ["SOURCES.md"]:
            raise ValueError("Unexpected observation layers")
        if any(not stat.S_ISREG(entry.external_attr >> 16) for entry in z.infolist()):
            raise ValueError("Observation archive requires regular files")
        for name, n, sha in layers:
            if z.getinfo(name).file_size != n:
                raise ValueError(f"Wrong length for {name}")
            data = z.read(name)
            if hashlib.sha256(data).hexdigest() != sha:
                raise ValueError(f"Unexpected observation grid for {name}")
            with (output / name).open("xb") as stream:
                stream.write(data)
