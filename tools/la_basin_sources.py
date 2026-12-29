"""Verify pinned California source windows or explicitly retrieve missing ones."""
import argparse
import hashlib
import json
import os
from pathlib import Path
import re
import tempfile
from urllib.parse import urlencode
from urllib.request import Request, urlopen

MANIFEST = Path(__file__).with_name("la_basin_inputs.txt")
WORLD = "ESA_WorldCover_10m_2021_v200_N33W120_Map.tif"
USDA = "https://apps.geo.fpac.usda.gov/geo-imagery/rest/services/naip/conus_naip/ImageServer/exportImage"
ESA = "https://esa-worldcover.s3.eu-central-1.amazonaws.com/v200/2021/map/"
GLO = "https://copernicus-dem-30m.s3.amazonaws.com/"
AIR = re.compile(r"T-([0-9]{6})-([0-9]{7})-16000-8\.png")
DEM = re.compile(r"Copernicus_DSM_COG_10_N3[34]_00_W11[89]_00_DEM\.tif")


def pins():
    rows = {}
    for line in MANIFEST.read_text(encoding="ascii").splitlines():
        if not line or line.startswith("#"):
            continue
        name, size, sha, *rest = line.split()
        if name in rows or not re.fullmatch("[0-9a-f]{64}", sha) or not 0 < int(size) <= 110000000:
            raise ValueError("Unexpected regional source pin")
        tile = AIR.fullmatch(name)
        ids = ()
        if tile:
            x, y = map(int, tile.groups())
            if x not in range(320000,448000,16000) or y not in range(3712000,3808000,16000):
                raise ValueError("Invalid regional source extent")
            if len(rest) != 1:
                raise ValueError("Missing mosaic order")
            ids = tuple(map(int,rest[0].split(",")))
            if not ids or min(ids) < 1 or ids != tuple(sorted(set(ids))):
                raise ValueError("Invalid mosaic order")
        elif rest or (not DEM.fullmatch(name) and name not in (WORLD,"mojave.bin")):
            raise ValueError("Unexpected source name")
        rows[name] = (int(size),sha,ids)
    if len(rows)!=46 or sum(bool(AIR.fullmatch(k)) for k in rows)!=40:
        raise ValueError("Incomplete LA source list")
    return rows


def source_url(name, ids):
    tile = AIR.fullmatch(name)
    if tile:
        x, y = map(int, tile.groups())
        rule = {"mosaicMethod":"esriMosaicLockRaster","lockRasterIds":ids}
        params = dict(bbox=f"{x},{y},{x+16000},{y+16000}",bboxSR=32611,imageSR=32611,
                      size="2000,2000",format="png24",bandIds="0,1,2",
                      mosaicRule=json.dumps(rule,separators=(",",":")),
                      interpolation="RSP_BilinearInterpolation",adjustAspectRatio="false",f="image")
        return USDA + "?" + urlencode(params)
    if DEM.fullmatch(name):
        return GLO + name[:-4] + "/" + name
    if name == WORLD:
        return ESA + name
    raise ValueError("Generate the MJV1 survey separately")


def load_naip(folder):
    root = Path(folder).resolve() / "samples"
    return tuple(root / name for name in pins() if AIR.fullmatch(name))


def verify(path, pin):
    size, sha, _ = pin
    if path.is_symlink() or not path.is_file() or path.stat().st_size != size:
        raise ValueError(f"Missing or wrong size: {path.name}")
    digest = hashlib.sha256()
    with path.open("rb") as f:
        for chunk in iter(lambda: f.read(1048576), b""):
            digest.update(chunk)
    if digest.hexdigest() != sha:
        raise ValueError(f"Unexpected revision: {path.name}")


def verify_naip(folder):
    rows = pins()
    for path in load_naip(folder):
        verify(path,rows[path.name])
    # Do not silently fill any of the eight sea windows from local files.
    samples = Path(folder) / "samples"
    if any(p.name not in rows for p in samples.glob("T-*-16000-8.png")):
        raise ValueError("Unexpected 16 km source window")


def verify_all(folder, world, mojave):
    rows = pins()
    verify_naip(folder)
    verify(Path(world)/WORLD, rows[WORLD])
    verify(Path(mojave), rows["mojave.bin"])
    for name,pin in rows.items():
        if DEM.fullmatch(name):
            verify(Path(folder)/"elevation"/name, pin)


def retrieve(path, pin, download):
    if path.exists() or path.is_symlink() or not download:
        verify(path,pin)
        return
    size, sha, ids = pin
    req = Request(source_url(path.name,ids),
                  headers={"User-Agent":"MiniWorldTerrain/1.0 (geographic analysis)"})
    path.parent.mkdir(parents=True,exist_ok=True)
    with tempfile.NamedTemporaryFile(dir=path.parent) as f:
        with urlopen(req,timeout=100) as stream:
            while f.tell() <= size:
                part = stream.read(min(1048576,size+1-f.tell()))
                if not part:
                    break
                f.write(part)
        f.flush()
        verify(Path(f.name),pin)
        os.link(f.name,path)


def main():
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument("folder",type=Path)
    cli.add_argument("--world",type=Path,help="Directory containing the existing WorldCover tile")
    cli.add_argument("--download",action="store_true",help="Request only missing public source windows")
    args = cli.parse_args()
    world = args.world or args.folder/"world"
    for name,pin in pins().items():
        if name=="mojave.bin":
            continue
        if name==WORLD:
            parent = world
        elif DEM.fullmatch(name):
            parent = args.folder/"elevation"
        else:
            parent = args.folder/"samples"
        path = parent/name
        if args.download and path.resolve().is_relative_to(Path(__file__).resolve().parents[1]):
            raise ValueError("Keep survey files outside the repository")
        retrieve(path,pin,args.download)
        print("verified",name,flush=True)
    verify_naip(args.folder)


if __name__=="__main__":
    main()
