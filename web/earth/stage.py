"""Build the Earth page from the verified numerical observation release."""
import argparse
import hashlib
from pathlib import Path
import struct
import sys
from tempfile import TemporaryDirectory

from assemble import EARTH_WEATHER, assemble
sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from observations import EARTH_WEATHER as INPUTS, unpack_weather

RECORD = 983172
TIMES = (1677044760, 1693092120, 1693696920, 1694301720,
         1707159329, 1707170160, 1707242400, 1707774960)


def comparison(data):
    """Extract the regional observations paired with global fields."""
    if not data or len(data) % RECORD or len(data) > INPUTS[-1][1]:
        raise ValueError("Invalid regional archive length")
    matched = []
    previous = 0
    for offset in range(0, len(data), RECORD):
        instant, = struct.unpack_from("<I", data, offset+36)
        if data[offset:offset+4] != b"MWX1" or instant <= previous:
            raise ValueError("Unexpected archive order or header")
        previous = instant
        if instant in TIMES:
            matched.append(data[offset:offset+RECORD])
    out = b"".join(matched)
    _, length, digest = EARTH_WEATHER[-1]
    if len(out) != length or hashlib.sha256(out).hexdigest() != digest:
        raise ValueError("Wrong regional observations")
    return out


def stage(archive, wasm, site, offline=False, *, mojave=None, history=None, detail=None, barcelona=None, relief=None):
    target = site / ("Earth.html" if offline else "earth")
    if (site.is_symlink() or not site.is_dir() or target.is_symlink() or target.exists()
            or site.resolve().is_relative_to(Path(__file__).resolve().parents[2])):
        raise ValueError("Choose an external destination with no existing Earth page")
    with TemporaryDirectory(dir=site) as work:
        folder = Path(work)
        unpack_weather(archive, folder, INPUTS)
        sky = folder / "regional-skies.bin"
        if history is None:
            sky.write_bytes(comparison(sky.read_bytes()))
        if offline:
            assemble(wasm, folder, target, weather=True, mojave=mojave, history=history, detail=detail, barcelona=barcelona, relief=relief)
        else:
            page = folder / "earth"
            page.mkdir(mode=0o755)
            assemble(wasm, folder, page / "index.html", online=True, weather=True, mojave=mojave, history=history, detail=detail, barcelona=barcelona, relief=relief)
            page.rename(target)


if __name__ == "__main__":
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument("archive", type=Path)
    cli.add_argument("wasm", type=Path)
    cli.add_argument("site", type=Path)
    cli.add_argument("--offline", action="store_true")
    cli.add_argument("--mojave", type=Path, help="Optional path to earth-mojave.bin")
    cli.add_argument("--relief", type=Path, help="Optional global two-minute relief and shores")
    cli.add_argument("--barcelona", type=Path, help="Directory with the city and regional Barcelona surveys")
    cli.add_argument("--detail", type=Path, help="Optional 200 m supplement for --mojave")
    cli.add_argument("--history", type=Path, help="Add all 96 comparisons from the history supplement")
    args = cli.parse_args()
    stage(args.archive, args.wasm, args.site, args.offline, mojave=args.mojave, history=args.history, detail=args.detail, barcelona=args.barcelona, relief=args.relief)
