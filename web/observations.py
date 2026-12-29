"""Strict allow-list for the optional public observation archive."""
import hashlib
from pathlib import Path
import stat
from io import BytesIO
from zipfile import ZipFile

REGIONAL_PINS = (
    ("regional-skies.bin", 17697096, "f398e515ab28abfd69a7c2826586ceeaebfa89537c062d9377b0b3f472d79a0e"),
    ("regional-replay.csv", 412707, "f9708114739093268f19cda069b59f3392c41404cff426a701c8296f566afd07"),
    ("sepulveda.bin", 1556, "3d1e1d4a2caa559fc170f837a91c5fc0961f944b27f2dce55f0ee6ef629e1afe"),
    ("earth-ecl.bin", 2076616, "875520b82a874df2bdaa0a31e511683f0a63b7563d753a325deb9f24d439fed5"),
    ("earth-ecm.bin", 123016, "7637159c60181767571fb0e6e268e25de5b1b0bd1697de38d7c735e0574a63cb"),
    ("la-sepulveda-ground.bin", 124248, "b4143b19fa7360219ac4dd3abda450028731b550626fef75f249fe9d706fd899"),
    ("i15-snow.bin", 53078, "726cbbf911f94d3caec762eaf5d017ca8ade71e01500bcd87073a100ad423bff"),
    ("earth.bin", 58321092, "2223e7be369e238236784b788d32647ed043c267392083432203b13405510d48"),
)
FIELD, REPORTS, RIVER, MODEL, WEST, BANKS, SNOW, EARTH = REGIONAL_PINS
LA_WEATHER = (RIVER, FIELD, REPORTS, BANKS)
DRIVE_WEATHER = (FIELD, REPORTS, SNOW)
EARTH_WEATHER = (EARTH, MODEL, WEST, FIELD)
ARCHIVE_SIZE = 20376474
ARCHIVE_SHA = "6070b89a3e6d244530e76e375e5392b2241e8df4c6115519732775fe09a4e37c"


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
