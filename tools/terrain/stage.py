"""Stage the six regional layers and requested c-edition additions.

Run outside the installation. The site only offers the new stops once every
compressed file and its decoded bytes have been checked in private staging.
"""
import argparse
import gzip
import hashlib
import os
import re
from pathlib import Path
import subprocess
import tempfile

from export import (FOOTPRINT_SURVEY, GROUND, GROUND_DIR, PAVEMENT, PAVEMENT_DIR, CITY, CITY_DIR, ROOFS, ROOFS_DIR, DETAILS, DETAILS_DIR, HOMES, HOMES_DIR, INFILL, INFILL_DIR,
                    STREETS, STREETS_DIR, SUPPLEMENTS, SURVEY, asset, copy_checked)

SUPPLEMENT_VERSION = "20261228c"
# Pin each optional transport independently from the uncompressed survey.
# Missing pins make only an explicit request for edition c fail.
SUPPLEMENT_ARCHIVES = {
    "mountain-traffic.bin": (4803734, "4b500e4ce24d7342ec8724668261c0f60019659f044c06979fe80931c2e6a177"),
    "mountain-lamps.bin": (30136, "6428a3829389358e7f6c875aa019cb069653665f4efbbfa3201b505d4d939ae4"),
}

VERSION = "20261228b"
# Cache the flat residential viewer and its WASM contract together whichever
# optional traffic or housing pack is chosen.
VIEW_BUILD = "20261228f"
PRIOR_STREETS_BASE = "https://github.com/xberenguer/mini-world-blood/releases/download/vegas-residential-streets-20261228"
CITY_VIEW_VERSION = "20261229v"
# Expanded sites also serve the original 135,165-stroke file as the
# public fallback. The flat 20261228f viewer has a separate hashed URL.
ORIGINAL_STREETS_ARCHIVE = (812488, "6c3e0717eebc99585f624566025e6e04e14a7e48c6eac88716b20c9f34025840")
TAG = "vegas-region-20261228"
BASE = "https://github.com/xberenguer/mini-world-blood/releases/download/" + TAG
LOTS_BASE = "https://github.com/xberenguer/mini-world-blood/releases/download/vegas-outer-lots-20261228"
# Additional home edition. Keep all previous layer URLs immutable.
HOMES_BASE = "https://github.com/xberenguer/mini-world-blood/releases/download/vegas-outer-homes-20261228"
HOMES_ARCHIVE = (6156027, "d721e2ab87fa374540e22609358132c14b23f4a98b46b0072460290802604bcf")
HOMES_KEY = HOMES_DIR + "/lots.bin"
HOMES_MARKER = f'data-lots="{HOMES_DIR}"'
DETAILS_BASE = "https://github.com/xberenguer/mini-world-blood/releases/download/vegas-outer-details-20261228"
DETAILS_ARCHIVE = (1887, "f4a0799aa4aea27c02890e597ca4cf37bf9c87e9e752c9283b622822ed111b26")
DETAILS_CRC = 0xec70b081
DETAILS_KEY = DETAILS_DIR + "/" + DETAILS[0]
DETAILS_MARKER = f'data-details="{DETAILS_DIR}"'
STREETS_BASE = "https://github.com/xberenguer/mini-world-blood/releases/download/vegas-outer-streets-20261229"
STREETS_ARCHIVE = (1252516, "e4063d80c28ed4dfc1ab88451bc6835347eb9ef0e3f3cafb181f4ead96dbf799")
STREETS_KEY = STREETS_DIR + "/" + STREETS[0]
STREETS_MARKER = f'data-streets="{STREETS_DIR}"'
GROUND_BASE = "https://github.com/xberenguer/mini-world-blood/releases/download/vegas-ground-20261229"
GROUND_ARCHIVE = (1601111, "f6b0523373e54c219e98d38f1708154c0218214eb98d02ec4a95aae8b2db1262")
GROUND_KEY = GROUND_DIR + "/" + GROUND[0]
GROUND_MARKER = f'data-city-ground="{GROUND_DIR}"'
PAVEMENT_BASE = "https://github.com/xberenguer/mini-world-blood/releases/download/vegas-pavement-20261229"
PAVEMENT_ARCHIVE = (562680, "a4d82c871404aff97ad01ce6aaf61a3b5d5ff9d90a38efbdd1d5b6fd322dc5e5")
PAVEMENT_KEY = PAVEMENT_DIR + "/" + PAVEMENT[0]
PAVEMENT_MARKER = f'data-city-pavement="{PAVEMENT_DIR}"'
INFILL_BASE = "https://github.com/xberenguer/mini-world-blood/releases/download/vegas-rim-buildings-20261229"
INFILL_ARCHIVE = (332470, "aeb48be27c145ed25e4478a1e9b0648ef522e10727dcb74b922a012472ad6404")
INFILL_KEY = INFILL_DIR + "/" + INFILL[0]
INFILL_MARKER = f'data-infill="{INFILL_DIR}"'
CITY_BASE = "https://github.com/xberenguer/mini-world-blood/releases/download/vegas-city-depth-20261229"
CITY_ARCHIVE = (1589613, "88c86b413cfc7dadf27d6bc6ee8ef4fdb586b4ffce871f4ff4b7e133e2ec48eb")
ROOFS_ARCHIVE = (308912, "36378ae89b171a8c2f70c6b0a502e09dac8856272873d180a3b37c1eccc34e06")
CITY_KEY = CITY_DIR + "/" + CITY[0]
ROOFS_KEY = ROOFS_DIR + "/" + ROOFS[0]
CITY_MARKER = f'data-city-homes="{CITY_DIR}"'
ROOFS_MARKER = f'data-roofs="{ROOFS_DIR}"'
ARCHIVES = {
    "season.bin": (1281794, "d2cef0c05b73918ed13588d6485277bb59d6038e3fd0f5cdec67b8e623bf9999"),
    "mountain-roads.bin": (1081445, "98a3009eec55c4081423a8923b952abd48d21177c1f1f8a145de6b3df826f5ec"),
    "mountain-streets.bin": (1234609, "a1c19ef0df1c73d353074bcccd947ddff706ea4a4128b6aaf3df671d7762810c"),
    "ridge.bin": (238701002, "f07eac807442ee576f790f1b0379eef453cbc47abee6ec6b614ef4c17891518e"),
    "basin.bin": (188548392, "73cc8136c43cc315de73d525bd0f9bf4cb305623e4f5b18c0b78dcdc1fa2c925"),
    "lots.bin": (5516645, "fce3f008766b215be3c4b293247ae90109d186392496938e5401835e1c9a8988"),
}
CREDITS = """Regional elevation from USGS 3DEP.
          Land cover © ESA WorldCover project 2021, CC BY 4.0.
          Contains modified Copernicus Sentinel data (2024, 2026).
          Vegetation from NASA MOD13Q1.
          Additional footprints from <a href="https://github.com/microsoft/USBuildingFootprints" target="_blank" rel="noopener noreferrer">Microsoft</a> under <a href="https://opendatacommons.org/licenses/odbl/1-0/" target="_blank" rel="noopener noreferrer">ODbL</a>.
          <a href="https://github.com/xberenguer/mini-world-blood/blob/main/docs/TERRAIN-BUILD.md" target="_blank" rel="noopener noreferrer">Map sources and changes</a>.<br>"""


def download(name, target, size):
    base = LOTS_BASE if name == "lots.bin" else BASE
    if name == STREETS_KEY:
        base, name = STREETS_BASE, STREETS[0]
    elif name.startswith("mountain-streets-"):
        base = PRIOR_STREETS_BASE
    elif name == HOMES_KEY:
        base, name = HOMES_BASE, "lots.bin"
    elif name == DETAILS_KEY:
        base, name = DETAILS_BASE, DETAILS[0]
    elif name == GROUND_KEY:
        base, name = GROUND_BASE, GROUND[0]
    elif name == PAVEMENT_KEY:
        base, name = PAVEMENT_BASE, PAVEMENT[0]
    elif name == CITY_KEY:
        base, name = CITY_BASE, CITY[0]
    elif name in (INFILL_KEY, ROOFS_KEY):
        base, name = INFILL_BASE, Path(name).name
    subprocess.run([
        "curl", "-q", "--fail", "--silent", "--show-error", "--location",
        "--proto", "=https", "--proto-redir", "=https", "--max-redirs", "5",
        "--retry", "3", "--connect-timeout", "30", "--max-time", "900",
        "--max-filesize", str(size), "--output", str(target), f"{base}/{name}.gz"
    ], check=True)


def regular(path):
    if path.is_symlink() or not path.is_file():
        raise ValueError(f"Expected a regular file at {path.name}")
    return path


def site_inputs(folder, *, supplements=False):
    if supplements:
        # The b viewer disables travel on an unknown edition. A cache key
        # cannot upgrade stale files. web/build.sh copies these verbatim.
        source = Path(__file__).resolve().parents[2] / "web"
        for name in ("view.js", "worker.js"):
            expected = regular(source / name).read_bytes()
            with regular(folder / name).open("rb") as current:
                if not expected or current.read(len(expected) + 1) != expected:
                    raise ValueError(f"Rebuild this site with the matching {name} before staging supplements")
    inputs = []
    for name in ("north", "south", "west", "sun", "valley", "summerlin", "strip"):
        info = regular(folder / (name + ".bin.gz")).stat()
        inputs.append((info.st_dev, info.st_ino, info.st_size, info.st_mtime_ns))
    doc = regular(folder / "index.html").read_text()
    start = '<html lang="en" data-edition="city1"'
    credit = "<!-- region-credit -->"
    if doc.count(start + ">") != 1 or doc.count(credit) != 1 or "data-region=" in doc:
        raise ValueError("Stage a fresh illustrated city with regional support first")
    return inputs, doc.replace(start, start + f' data-region="{VERSION}"').replace(credit, CREDITS)


def site_revision(folder):
    # A release containing only new Blood code still needs a fresh
    # worker and Wasm URL. Leave the verified map archives cacheable.
    key = hashlib.sha256()
    for name in ("view.js", "worker.js", "vegas.wasm"):
        path = regular(folder / name)
        if not 0 < path.stat().st_size <= 16 * 1048576:
            raise ValueError(f"Unexpected site file size for {name}")
        raw = path.read_bytes()
        if name == "vegas.wasm" and not raw.startswith(b"\x00asm"):
            raise ValueError("Expected a WebAssembly city")
        key.update(hashlib.sha256(raw).digest())
    return key.hexdigest()[:24]


def checked_pins(entries, archives):
    for name, raw_size, _ in entries:
        pin = archives.get(name)
        if not (isinstance(pin, tuple) and len(pin) == 2 and type(pin[0]) is int
                and 0 < pin[0] <= raw_size+65536 and isinstance(pin[1], str)
                and re.fullmatch("[0-9a-f]{64}", pin[1])):
            raise ValueError(f"Missing approved compressed pin for {name}")
    return {name: archives[name] for name, _, _ in entries}


def supplement_pins():
    return checked_pins(SUPPLEMENTS, SUPPLEMENT_ARCHIVES)


def homes_pins():
    return checked_pins([(HOMES_KEY, *HOMES[1:])], {HOMES_KEY: HOMES_ARCHIVE})


def details_pins():
    if (DETAILS[0] != "mountain-details.bin" or type(DETAILS[1]) is not int or
            not 0 < DETAILS[1] < 200*1024 or not re.fullmatch("[0-9a-f]{64}", DETAILS[2]) or
            DETAILS_DIR != "mountain-details-" + DETAILS[2]):
        raise ValueError("Check the regional details edition")
    return checked_pins([(DETAILS_KEY, *DETAILS[1:])], {DETAILS_KEY: DETAILS_ARCHIVE})


def streets_pins():
    if (STREETS[0] != "mountain-streets.bin" or type(STREETS[1]) is not int or
            not 1665044 < STREETS[1] <= 6300000 or (STREETS[1] - 1665044) % 12 or
            not re.fullmatch("[0-9a-f]{64}", STREETS[2]) or STREETS_DIR != "mountain-streets-" + STREETS[2]):
        raise ValueError("Check the expanded street edition")
    return checked_pins([(STREETS_KEY, *STREETS[1:])], {STREETS_KEY: STREETS_ARCHIVE})


def infill_pins():
    if (INFILL[0] != "mountain-infill.bin" or type(INFILL[1]) is not int or
            not 43044 < INFILL[1] <= 1048576 or (INFILL[1] - 43044) % 8 or
            not re.fullmatch("[0-9a-f]{64}", INFILL[2]) or INFILL_DIR != "mountain-infill-" + INFILL[2]):
        raise ValueError("Check the regional building edition")
    return checked_pins([(INFILL_KEY, *INFILL[1:])], {INFILL_KEY: INFILL_ARCHIVE})


def ground_pins():
    name, size, digest = GROUND
    if (name != "city-ground.bin" or type(size) is not int or not 19524 < size <= 3 * 1048576 or
            (size - 19524) % 4 or not re.fullmatch("[0-9a-f]{64}", digest) or
            GROUND_DIR != "city-ground-" + digest or GROUND_KEY != GROUND_DIR + "/" + name):
        raise ValueError("Check the registered ground edition")
    return checked_pins([(GROUND_KEY, size, digest)], {GROUND_KEY: GROUND_ARCHIVE})


def pavement_pins():
    name, size, digest = PAVEMENT
    if (name != "city-pavement.bin" or type(size) is not int or not 52960 < size <= 2 * 1048576 or
            (size - 52960) % 8 or not re.fullmatch("[0-9a-f]{64}", digest) or
            PAVEMENT_DIR != "city-pavement-" + digest or PAVEMENT_KEY != PAVEMENT_DIR + "/" + name):
        raise ValueError("Check the registered pavement edition")
    return checked_pins([(PAVEMENT_KEY, size, digest)], {PAVEMENT_KEY: PAVEMENT_ARCHIVE})


def neighborhood_pins():
    if (CITY[0] != "city-homes.bin" or type(CITY[1]) is not int or
            not 99640 < CITY[1] <= 4*1048576 or (CITY[1] - 99640) % 8 or
            ROOFS[0] != "mountain-roofs.bin" or type(ROOFS[1]) is not int or
            not 64 < ROOFS[1] <= 1048576 or ROOFS[1] + INFILL[1] + 4*30*65536 > 9*1048576):
        raise ValueError("Check the neighborhood file lengths")
    for data, directory, key in ((CITY, CITY_DIR, CITY_KEY), (ROOFS, ROOFS_DIR, ROOFS_KEY)):
        if (not re.fullmatch("[0-9a-f]{64}", data[2]) or directory != data[0][:-4] + "-" + data[2] or
                key != directory + "/" + data[0]):
            raise ValueError("Check the neighborhood release paths")
    return checked_pins([(CITY_KEY, *CITY[1:]), (ROOFS_KEY, *ROOFS[1:])],
                        {CITY_KEY: CITY_ARCHIVE, ROOFS_KEY: ROOFS_ARCHIVE})


def check_neighborhood_host():
    root = Path(__file__).resolve().parents[2]
    js = regular(root / "web/worker.js").read_text()
    view = regular(root / "web/view.js").read_text()
    bridge = regular(root / "web/bridge.blood.in").read_text()
    for data, field, obj, file, crc, count, probe in (
        (GROUND, "cityGround", "groundFile", "cityground", "VGM_CRC", "VGM_BYTES", "vgm_valid"),
        (PAVEMENT, "cityPavement", "pavementFile", "citypavement", "VPM_CRC", "VPM_BYTES", "vpm_decode"),
        (CITY, "cityHomes", "cityFile", "cityhouses", "CITY_CRC", "CITY_SPANS", "city_housing_valid"),
        (ROOFS, "roofs", "colorFile", "valleycolors", "ROOF_CRC", "ROOF_COLORS", "ROOF_CRC"),
    ):
        native = regular(root / f"src/{file}.blood").read_text()
        size = re.search(rf"^const {count}:u(?:32|64)=(\d+)$", native, re.M)
        pin = re.search(rf"^const {crc}:u32=(0x[0-9a-fA-F]+)$", native, re.M)
        block = re.search(r"const " + obj + r"\s*=\s*\{([^}]+)\}", js)
        vals = dict(re.findall(r"\b(bytes|crc32c|sha256):\s*'?([0-9a-fA-Fx]+)'?\s*(?:,|$)", block[1])) if block else {}
        casts = re.search(r"^const CITY_CASTS:u32=(\d+)$", native, re.M)
        if (not size or not pin or not 0 < int(pin[1], 0) <= 0xffffffff or
                (data == CITY and (not casts or 99640 + 8*(int(size[1]) + int(casts[1])) != data[1])) or
                (data in (ROOFS, PAVEMENT, GROUND) and int(size[1]) != data[1]) or
                int(vals.get("bytes", "0"), 0) != data[1] or vals.get("sha256") != data[2] or
                int(vals.get("crc32c", "0"), 0) != int(pin[1], 0) or
                f"dataset.{field}" not in view or probe not in bridge):
            raise ValueError(f"Check the viewer, worker pins and bridge for {field}")


def check_infill_host():
    root = Path(__file__).resolve().parents[2]
    js = regular(root / "web/worker.js").read_text()
    native = regular(root / "src/valleyinfill.blood").read_text()
    block = re.search(r"const infillFile\s*=\s*\{([^}]+)\}", js)
    fields = dict(re.findall(r"\b(bytes|crc32c|sha256):\s*'?([0-9a-fA-Fx]+)'?\s*(?:,|$)", block[1])) if block else {}
    crc = re.search(r"^const INFILL_CRC:u32=(0x[0-9a-fA-F]+)$", native, re.M)
    spans = re.search(r"^const INFILL_SPANS:u32=(\d+)$", native, re.M)
    if (not crc or not spans or not 0 < int(crc[1], 0) <= 0xffffffff or
            43044 + 8 * int(spans[1]) != INFILL[1] or
            int(fields.get("bytes", "0"), 0) != INFILL[1] or fields.get("sha256") != INFILL[2] or
            int(fields.get("crc32c", "0"), 0) != int(crc[1], 0) or
            "dataset.infill" not in regular(root / "web/view.js").read_text() or
            "INFILL_CRC" not in regular(root / "web/bridge.blood.in").read_text()):
        raise ValueError("Check the eastern building viewer, worker pins and bridge")


def check_streets_host():
    root = Path(__file__).resolve().parents[2]
    js = regular(root / "web/worker.js").read_text()
    native = regular(root / "src/valleystreets.blood").read_text()
    block = re.search(r"const streetFile\s*=\s*\{([^}]+)\}", js)
    fields = dict(re.findall(r"\b(bytes|crc32c|sha256):\s*'?([0-9a-fA-Fx]+)'?\s*(?:,|$)", block[1])) if block else {}
    crc = re.search(r"^const VALLEY_STREET_CRC:u32=(0x[0-9a-fA-F]+)$", native, re.M)
    records = re.search(r"^const VALLEY_STREET_MAX:u64=16\+VALLEY_ROAD_DATA\+(\d+)\*12\+4$", native, re.M)
    if (not crc or not records or not 0 < int(crc[1], 0) <= 0xffffffff or
            43064 + 12 * int(records[1]) != STREETS[1] or
            int(fields.get("bytes", "0"), 0) != STREETS[1] or fields.get("sha256") != STREETS[2] or
            int(fields.get("crc32c", "0"), 0) != int(crc[1], 0) or
            "dataset.streets" not in regular(root / "web/view.js").read_text() or
            "VALLEY_STREET_CRC" not in regular(root / "web/bridge.blood.in").read_text()):
        raise ValueError("Check the street viewer, worker pins and bridge")


def check_details_host():
    web = Path(__file__).resolve().parents[2] / "web"
    js = regular(web / "worker.js").read_text()
    block = re.search(r"const detailFile\s*=\s*\{([^}]+)\}", js)
    fields = dict(re.findall(r"\b(bytes|crc32c|sha256):\s*'?([0-9a-fA-Fx]+)'?\s*(?:,|$)", block[1])) if block else {}
    if (int(fields.get("bytes", "0"), 0) != DETAILS[1] or fields.get("sha256") != DETAILS[2] or
            int(fields.get("crc32c", "0"), 0) != DETAILS_CRC or
            "dataset.details" not in regular(web / "view.js").read_text() or
            "RIM_DETAIL_CRC" not in regular(web / "bridge.blood.in").read_text()):
        raise ValueError("Check the details viewer, worker pins and bridge")


def check_homes_host():
    # Refuse a marked site with disabled or mismatched dual-edition sources.
    root = Path(__file__).resolve().parents[2]
    js = (root / "web/worker.js").read_text()
    native = (root / "src/valleylots.blood").read_text()
    pins = dict(re.findall(r"^const LOT_NEXT_(\w+):u32=(0x[0-9a-fA-F]+|[0-9]+)$", native, re.M))
    crc = int(pins.get("CRC", "0"), 0)
    block = re.search(r"const nextLots = \{([^}]+)\}", js)
    if (not block or not 0 < crc <= 0xffffffff or crc == 0xa8a4dd93 or
            [pins.get(k) for k in ("FOOTPRINTS", "SPANS", "SAMPLES")] != ["214334", "1139714", "4766524"]):
        raise ValueError("Check the native VLT1 pins and dual worker")
    fields = dict(re.findall(r"(bytes|crc32c|sha256):\s*'?([0-9a-fA-Fx]+)'?,", block[1]))
    if (int(fields.get("bytes", "0"), 0) != HOMES[1] or fields.get("sha256") != HOMES[2] or
            int(fields.get("crc32c", "0"), 0) != crc):
        raise ValueError("Check the worker VLT1 pins")


def supplement_page(doc, wire_size):
    marker = f'data-region="{VERSION}"'
    size = "<strong>436 MB</strong>"
    script = 'src="./view.js"'
    if any(doc.count(x) != 1 for x in (marker, size, script)):
        raise ValueError("Review the regional edition and consent text")
    mb = (wire_size + 999999) // 1000000
    return (doc.replace(marker, f'data-region="{SUPPLEMENT_VERSION}"')
            .replace(script, f'src="./view.js?v={VIEW_BUILD}"')
            .replace(size, f"<strong>{mb} MB</strong>")
            .replace("Regional elevation from USGS 3DEP.",
                     "Modeled traffic uses OpenStreetMap roads and 2025 NDOT and FHWA counts. "
                     "Modeled lighting uses City of Las Vegas TEFO streetlight positions.<br>"
                     "Regional elevation from USGS 3DEP."))


def stage(mode, folder, source=None, *, supplements=False, homes=False, details=False, streets=False, infill=False,
          neighborhoods=False, pavement=False, ground=False):
    if mode not in ("site", "native", "city", "pavement", "ground") or not folder.is_dir() or folder.is_symlink():
        raise ValueError("Choose an existing non-linked directory")
    checkout = Path(__file__).resolve().parents[2]
    if folder.resolve().is_relative_to(checkout):
        raise ValueError("Keep public layers outside the checkout")
    if source is not None and (not source.is_dir() or source.is_symlink()):
        raise ValueError("Expected a directory of verified archives")
    if details and not supplements:
        raise ValueError("Regional details require --supplements")
    if infill and not (homes and streets and supplements):
        raise ValueError("Eastern buildings require --homes, --streets and --supplements")
    if neighborhoods and not infill:
        raise ValueError("Regional roof colors require --infill")
    city_only = mode in ("city", "pavement", "ground")
    ground = ground or mode == "ground"
    pavement = pavement or mode == "pavement"
    if mode == "site" and ground and not neighborhoods:
        raise ValueError("Add --neighborhoods to the site before offering city ground")
    if mode == "site" and pavement and not neighborhoods:
        raise ValueError("Add --neighborhoods to the site before offering city pavement")
    if city_only and (homes or streets or supplements or infill or details or neighborhoods):
        raise ValueError("City downloads are independent of regional options")
    site = mode == "site"
    snapshot = site_inputs(folder, supplements=supplements) if site else None
    revision = site_revision(folder) if site and (pavement or ground) else None
    entries = [] if city_only else list(SURVEY)
    pins = dict(ARCHIVES)
    page = snapshot[1] if site else None
    # Keep the original unversioned public URL on expanded sites. A
    # native install without --streets can also read that site offline.
    original = site and streets
    if not site and not city_only and not streets and source is not None:
        prior = source / (asset(SURVEY[2][0], SURVEY[2][2]) + ".gz")
        original = not os.path.lexists(prior) and os.path.lexists(source / (STREETS[0] + ".gz"))
    if original and SURVEY[2][1] == 2534420:
        entries[2] = FOOTPRINT_SURVEY[2]
        pins[STREETS[0]] = ORIGINAL_STREETS_ARCHIVE

    def public_name(name, digest):
        if original and name == STREETS[0]:
            return name
        return asset(name, digest)

    if streets:
        if site and not supplements:
            raise ValueError("Expanded streets require a c site with --supplements")
        pins.update(streets_pins())
        if site:
            check_streets_host()
            if os.path.lexists(folder / STREETS_DIR) or "data-streets=" in page:
                raise ValueError("Expected a fresh streets destination")
        else:
            entries = [row for row in entries if row[0] != STREETS[0]]
        if source is not None:
            directory = source / STREETS_DIR
            if directory.is_symlink() or not directory.is_dir():
                raise ValueError("Expected a regular street archive directory")
            if os.path.lexists(source / "index.html"):
                doc = regular(source / "index.html").read_text()
                if (doc.count("data-streets=") != 1 or STREETS_MARKER not in doc or
                        f'data-region="{SUPPLEMENT_VERSION}"' not in doc):
                    raise ValueError("Mismatched streets edition on the source page")
        entries.insert(0, (STREETS_KEY, *STREETS[1:]))
    if infill:
        pins.update(infill_pins())
        if site:
            check_infill_host()
            if (os.path.lexists(folder / INFILL_DIR) or "data-infill=" in page or
                    os.path.lexists(folder / (INFILL[0] + ".gz"))):
                raise ValueError("Expected a fresh eastern building destination")
        if source is not None:
            directory = source / INFILL_DIR
            if directory.is_symlink() or not directory.is_dir():
                raise ValueError("Expected a regular eastern building archive directory")
            if os.path.lexists(source / "index.html"):
                doc = regular(source / "index.html").read_text()
                if doc.count("data-infill=") != 1 or INFILL_MARKER not in doc:
                    raise ValueError("Mismatched eastern building edition on the source page")
        entries.insert(0, (INFILL_KEY, *INFILL[1:]))
    if neighborhoods or city_only or pavement or ground:
        parts = []
        if neighborhoods or mode == "city":
            pins.update(neighborhood_pins())
            parts.append((CITY, CITY_DIR, CITY_KEY, CITY_MARKER))
        if pavement:
            pins.update(pavement_pins())
            parts.append((PAVEMENT, PAVEMENT_DIR, PAVEMENT_KEY, PAVEMENT_MARKER))
        if ground:
            pins.update(ground_pins())
            parts.append((GROUND, GROUND_DIR, GROUND_KEY, GROUND_MARKER))
        if site:
            check_neighborhood_host()
        if neighborhoods:
            parts.append((ROOFS, ROOFS_DIR, ROOFS_KEY, ROOFS_MARKER))
        for data, directory, key, marker in parts:
            attr = marker.split("=")[0] + "="
            if site and (os.path.lexists(folder / directory) or attr in page or
                         os.path.lexists(folder / (data[0] + ".gz"))):
                raise ValueError(f"Expected a fresh destination for {data[0]}")
            if source is not None:
                path = source / directory
                if path.is_symlink() or not path.is_dir():
                    raise ValueError(f"Expected a regular archive directory for {data[0]}")
                if os.path.lexists(source / "index.html"):
                    doc = regular(source / "index.html").read_text()
                    if doc.count(attr) != 1 or marker not in doc:
                        raise ValueError(f"Mismatched neighborhood edition for {data[0]}")
            entries.insert(0, (key, *data[1:]))
    if details:
        pins.update(details_pins())
        if site:
            check_details_host()
            if ("data-details=" in page or os.path.lexists(folder / DETAILS_DIR) or
                    os.path.lexists(folder / (DETAILS[0] + ".gz"))):
                raise ValueError("Expected a fresh details destination")
        # Release archives are flat. Only a marked staged site uses the digest directory.
        detail_source = DETAILS[0]
        if source is not None and os.path.lexists(source / "index.html"):
            doc = regular(source / "index.html").read_text()
            directory = source / DETAILS_DIR
            if (doc.count("data-details=") != 1 or DETAILS_MARKER not in doc or
                    f'data-region="{SUPPLEMENT_VERSION}"' not in doc or
                    directory.is_symlink() or not directory.is_dir()):
                raise ValueError("Mismatched details edition on the source page")
            detail_source = DETAILS_KEY
        # Check the small independent file before transferring the large survey.
        entries.insert(0, (DETAILS_KEY, *DETAILS[1:]))
    if homes:
        if site and not supplements:
            raise ValueError("New homes require a c site with --supplements")
        pins.update(homes_pins())
        if site:
            check_homes_host()
            if os.path.lexists(folder / HOMES_DIR) or "data-lots=" in page:
                raise ValueError("Expected a fresh homes destination")
        else:
            entries = [row for row in entries if row[0] != "lots.bin"]
            if source is not None and os.path.lexists(source / "index.html"):
                doc = regular(source / "index.html").read_text()
                if doc.count("data-lots=") != 1 or HOMES_MARKER not in doc or f'data-region="{SUPPLEMENT_VERSION}"' not in doc:
                    raise ValueError("Mismatched homes edition on the source page")
        entries.append((HOMES_KEY, *HOMES[1:]))
    if supplements:
        entries.extend(SUPPLEMENTS)
        pins.update(supplement_pins())
        if site:
            wire = sum(pins[name][0] for name, _, _ in entries)
            if homes:
                # Each client requests one footprint payload. Budget the larger.
                wire -= min(pins["lots.bin"][0], pins[HOMES_KEY][0])
                page = page.replace(f'data-region="{VERSION}"', f'data-region="{VERSION}" {HOMES_MARKER}')
            if streets:
                # A normal load requests just one street survey.
                wire -= min(pins[STREETS[0]][0], pins[STREETS_KEY][0])
            if neighborhoods:
                # City surveys arrive at startup. Only the regional colors
                # count toward the extra download offered by Full map.
                wire -= pins[CITY_KEY][0]
                if pavement:
                    wire -= pins[PAVEMENT_KEY][0]
                if ground:
                    wire -= pins[GROUND_KEY][0]
            page = supplement_page(page, wire)
            if details:
                marker = HOMES_MARKER if homes else f'data-region="{SUPPLEMENT_VERSION}"'
                page = page.replace(marker, marker + " " + DETAILS_MARKER)
            if streets:
                marker = f'data-region="{SUPPLEMENT_VERSION}"'
                page = page.replace(marker, marker + " " + STREETS_MARKER)
                page = page.replace(f"view.js?v={VIEW_BUILD}", "view.js?v=20261229a")
                page = page.replace("Regional elevation from USGS 3DEP.",
                    "Additional residential streets from © OpenStreetMap contributors, ODbL. "
                    "Private roads are shown for context only.<br>Regional elevation from USGS 3DEP.")
            if infill:
                page = page.replace(STREETS_MARKER, STREETS_MARKER + " " + INFILL_MARKER)
                page = page.replace("view.js?v=20261229a", "view.js?v=20261229h")
                page = page.replace("Regional elevation from USGS 3DEP.",
                    "Eastern buildings checked against USDA NAIP 2024.<br>Regional elevation from USGS 3DEP.")
            if neighborhoods:
                page = page.replace(INFILL_MARKER, f"{INFILL_MARKER} {CITY_MARKER} {ROOFS_MARKER}")
                page = page.replace("view.js?v=20261229h", "view.js?v=20261229i")
                page = page.replace("Eastern buildings checked against USDA NAIP 2024.",
                    "City buildings and roof colors checked against USDA NAIP 2024.")
            if pavement or ground:
                if page.count("view.js?v=20261229i") != 1 or "data-build=" in page:
                    raise ValueError("Expected a fresh entry point for the city surveys")
                tags = [CITY_MARKER]
                if pavement:
                    tags.append(PAVEMENT_MARKER)
                if ground:
                    tags.append(GROUND_MARKER)
                tags.append(f'data-build="{revision}"')
                page = page.replace(CITY_MARKER, " ".join(tags))
                page = page.replace("view.js?v=20261229i", f"view.js?v={CITY_VIEW_VERSION}&amp;build={revision}")
                credits = "City buildings and roof colors checked against USDA NAIP 2024."
                if pavement:
                    credits = credits.replace("buildings and roof colors", "buildings, roof colors and pavement")
                if ground:
                    credits += " Ground tones use USDA NAIP and modified Copernicus Sentinel data (2024 and 2026)."
                page = page.replace("City buildings and roof colors checked against USDA NAIP 2024.", credits)
            if homes:
                page = page.replace("Regional elevation from USGS 3DEP.",
                    "Expanded building footprints and estimated heights from "
                    '<a href="https://docs.overturemaps.org/guides/buildings/">Overture Maps</a>, '
                    'Microsoft and © OpenStreetMap contributors, ODbL.<br>'
                    "Regional elevation from USGS 3DEP.")
    elif site:
        mb = (sum(pins[name][0] for name, _, _ in entries) + 999999) // 1000000
        page = page.replace('src="./view.js"', f'src="./view.js?v={VIEW_BUILD}"')
        page = page.replace("<strong>436 MB</strong>", f"<strong>{mb} MB</strong>")
    names = [public_name(name, digest) + ".gz" if site else Path(name).name for name, _, digest in entries]
    for name in names:
        if os.path.lexists(folder / name):
            raise ValueError(f"Will not overwrite {name}")
    with tempfile.TemporaryDirectory(dir=folder, prefix=".regional-") as tmp:
        scratch = Path(tmp)
        if neighborhoods or mode == "city":
            (scratch / CITY_DIR).mkdir()
        if pavement:
            (scratch / PAVEMENT_DIR).mkdir()
        if ground:
            (scratch / GROUND_DIR).mkdir()
        if neighborhoods:
            (scratch / ROOFS_DIR).mkdir()
        if infill:
            (scratch / INFILL_DIR).mkdir()
        if streets:
            (scratch / STREETS_DIR).mkdir()
        if details:
            (scratch / DETAILS_DIR).mkdir()
        if homes:
            (scratch / HOMES_DIR).mkdir()
            if source is not None and ((source / HOMES_DIR).is_symlink() or not (source / HOMES_DIR).is_dir()):
                raise ValueError("Expected a regular homes archive directory")
        for name, raw_size, digest in entries:
            size, pin = pins[name]
            public = public_name(name, digest)
            packed = scratch / (public + ".gz")
            if source is not None:
                archive = detail_source if name == DETAILS_KEY else public
                if original and name == STREETS[0] and not os.path.lexists(source / (archive + ".gz")):
                    # A verified archive directory can use content-addressed names.
                    archive = asset(name, digest)
                src = regular(source / (archive + ".gz"))
                with src.open("rb") as stream, packed.open("xb") as out:
                    copy_checked(stream, size, pin, out)
            else:
                download(public, packed, size)
                with regular(packed).open("rb") as stream:
                    copy_checked(stream, size, pin)
            with gzip.open(packed, "rb") as decoded:
                if site:
                    copy_checked(decoded, raw_size, digest)
                else:
                    with (scratch / Path(name).name).open("xb") as out:
                        copy_checked(decoded, raw_size, digest, out)
                    packed.unlink()
            print(f"Verified {name} ({raw_size:,} bytes)", flush=True)
        if site:
            (scratch / "index.html").write_text(page)
        # Exclusive links keep the previous city usable on errors and races.
        # Replace the entry point last, after the complete set is present.
        created = []
        directories = {}
        try:
            for name in names:
                if name in (HOMES_KEY + ".gz", DETAILS_KEY + ".gz", STREETS_KEY + ".gz",
                            INFILL_KEY + ".gz", CITY_KEY + ".gz", ROOFS_KEY + ".gz", PAVEMENT_KEY + ".gz",
                            GROUND_KEY + ".gz"):
                    # Create only our own new directory. Never follow a pre-existing link.
                    directory = folder / Path(name).parent
                    directory.mkdir()
                    fd = os.open(directory, os.O_DIRECTORY | os.O_NOFOLLOW)
                    directories[name] = fd
                    os.link(scratch / name, Path(name).name, dst_dir_fd=fd)
                else:
                    os.link(scratch / name, folder / name)
                    created.append(name)
            if site:
                if (site_inputs(folder, supplements=supplements) != snapshot or
                        (revision and site_revision(folder) != revision)):
                    raise ValueError("The city changed while staging the regional map")
                os.replace(scratch / "index.html", folder / "index.html")
        except (OSError, ValueError):
            for name, fd in directories.items():
                filename = Path(name).name
                try:
                    file = os.stat(filename, dir_fd=fd, follow_symlinks=False)
                    if os.path.samestat(file, (scratch / name).stat()):
                        os.unlink(filename, dir_fd=fd)
                except FileNotFoundError:
                    pass
                directory = folder / Path(name).parent
                try:
                    if os.path.samestat(directory.lstat(), os.fstat(fd)):
                        directory.rmdir()
                except OSError:
                    pass  # Keep any concurrent writer's directory or files.
            for name in created:
                dest = folder / name
                try:
                    if not dest.is_symlink() and dest.samefile(scratch / name):
                        dest.unlink()
                except FileNotFoundError:
                    pass
            raise
        finally:
            for fd in directories.values():
                os.close(fd)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("mode", choices=("site", "native", "city", "pavement", "ground"),
                        help="city, pavement and ground install their respective files without the regional map")
    parser.add_argument("directory", type=Path)
    parser.add_argument("--source", type=Path, help="offline directory with all requested release archives")
    parser.add_argument("--supplements", action="store_true",
                        help="require both pinned 20261228c files in addition to the six layers")
    parser.add_argument("--homes", action="store_true",
                        help="add the new c site archive, or select that edition for native use")
    parser.add_argument("--details", action="store_true",
                        help="add the independently pinned roadside details to --supplements")
    parser.add_argument("--streets", action="store_true",
                        help="offer regional residential streets on a c site or select them for native use")
    parser.add_argument("--infill", action="store_true",
                        help="add surveyed gaps to --homes --streets --supplements")
    parser.add_argument("--ground", action="store_true",
                        help="add daylight ground tones to a city, native or neighborhood site install")
    parser.add_argument("--pavement", action="store_true",
                        help="add the daylight pavement survey to a city, native or neighborhood site install")
    parser.add_argument("--neighborhoods", action="store_true",
                        help="include original city homes and measured regional roof colors with --infill")
    args = parser.parse_args()
    try:
        stage(args.mode, args.directory, args.source, supplements=args.supplements,
              homes=args.homes, details=args.details, streets=args.streets, infill=args.infill,
              neighborhoods=args.neighborhoods, pavement=args.pavement, ground=args.ground)
    except (OSError, EOFError, ValueError, subprocess.CalledProcessError) as error:
        parser.exit(1, f"{error}\n")
