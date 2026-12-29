"""Verify LA canopy and near-infrared observations in an external working directory."""
import argparse
import os
from pathlib import Path
import re
import sys
import tempfile
from urllib.parse import parse_qsl, urlencode
from urllib.request import Request, urlopen

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
import la_basin_sources as basin


PUBLIC_WORKS = ("https://image.gis.lacounty.gov/image/rest/services/"
                "LARIAC7/TREE_CANOPY_2024/ImageServer/exportImage")
PINS = Path(__file__).with_name("la_yard_inputs.txt")


def sources():
    """Use the mosaic order of the 2024 basin survey for its fourth band."""
    air = basin.pins()
    for x in range(352000, 400000, 16000):
        for y in (3744000, 3760000):
            name = f"T-{x}-{y}-16000-8.png"
            base, params = basin.source_url(name, air[name][2]).split("?")
            query = dict(parse_qsl(params))
            query.update(format="png", bandIds="3")
            yield "nir-" + name, base + "?" + urlencode(query)
    for x in range(352000, 400000, 4000):
        for y in range(3752000, 3776000, 4000):
            params = dict(bbox=f"{x},{y},{x+4000},{y+4000}", bboxSR=32611, imageSR=32611,
                          size="4000,4000", format="tiff", compression="LZ77",
                          interpolation="RSP_NearestNeighbor", pixelType="U8",
                          adjustAspectRatio="false", f="image")
            yield f"PW-{x}-{y}-4000-4000.tif", PUBLIC_WORKS + "?" + urlencode(params)


def pins(path=PINS):
    rows = {}
    for line in path.read_text(encoding="ascii").splitlines():
        if not line or line.startswith("#"):
            continue
        name, size, digest = line.split()
        if (name in rows or not 0 < int(size) <= 18000000
                or not re.fullmatch("[0-9a-f]{64}", digest)):
            raise ValueError("Invalid LAV1 observation pin")
        rows[name] = (int(size), digest, ())
    if rows.keys() != dict(sources()).keys():
        raise ValueError("Expected six infrared and 72 tree windows")
    return rows


def retrieve(path, url, pin):
    size = pin[0]
    req = Request(url, headers={"User-Agent": "MiniWorldTerrain/1.0 (geographic analysis)"})
    with tempfile.NamedTemporaryFile(dir=path.parent) as f:
        with urlopen(req, timeout=150) as stream:
            if not stream.geturl().startswith("https://"):
                raise ValueError("Expected HTTPS survey response")
            while f.tell() <= size:
                block = stream.read(min(1048576, size+1-f.tell()))
                if not block:
                    break
                f.write(block)
        f.flush()
        basin.verify(Path(f.name), pin)
        os.link(f.name, path)


def verify(folder, download=False):
    if download:
        folder.mkdir(parents=True, exist_ok=True)
    manifest = pins()
    for name, url in sources():
        p = folder / name
        if download and not p.exists() and not p.is_symlink():
            retrieve(p, url, manifest[name])
        basin.verify(p, manifest[name])


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("folder", type=Path)
    parser.add_argument("--download", action="store_true", help="Fetch missing, pinned public data")
    args = parser.parse_args()
    verify(args.folder, args.download)
    print("Verified six USDA infrared windows and 72 LA County canopy windows.")
