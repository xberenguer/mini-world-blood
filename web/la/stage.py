"""Build the hosted LA preview from the pinned public survey. No artwork."""
import argparse
import hashlib
import io
from pathlib import Path
import tempfile
from zipfile import ZipFile

from assemble import PINS, assemble
from observations import LA_WEATHER, unpack_weather

ZIP_BYTES = 114723095
ZIP_SHA = "4c4c8154e16ad1065669a93b53520c79d2534bd2dfa92b500cacb3fb3748bc37"


def read_archive(archive, folder):
    if archive.is_symlink() or not archive.is_file() or archive.stat().st_size != ZIP_BYTES:
        raise ValueError("Wrong archive size or path")
    raw = archive.read_bytes()
    if hashlib.sha256(raw).hexdigest() != ZIP_SHA:
        raise ValueError("Wrong LA survey")
    with ZipFile(io.BytesIO(raw)) as z:
        if z.namelist() != [p[0] for p in PINS] + ["SOURCES.md"]:
            raise ValueError("Unexpected LA file list")
        for name, n, sha in PINS:
            if z.getinfo(name).file_size != n:
                raise ValueError(f"Wrong length for {name}")
            data = z.read(name)
            if hashlib.sha256(data).hexdigest() != sha:
                raise ValueError(f"Wrong hash for {name}")
            with (folder / name).open("xb") as output:
                output.write(data)


def stage(archive, wasm, site, weather=None, *, compact=False):
    target = site / "la"
    if (not site.is_dir() or site.is_symlink() or target.exists() or target.is_symlink()
            or site.resolve().is_relative_to(Path(__file__).resolve().parents[2])):
        raise ValueError("Use a fresh staging directory outside the project")
    with tempfile.TemporaryDirectory(dir=site) as work:
        folder = Path(work)
        read_archive(archive, folder)
        if weather is not None:
            unpack_weather(weather, folder, LA_WEATHER)
        public = folder / "la"
        public.mkdir(mode=0o755)
        index = public / "index.html"
        assemble(wasm, folder, index, online=True, compact=compact)
        index.chmod(0o644)
        public.rename(target)


if __name__ == "__main__":
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument("archive", type=Path)
    cli.add_argument("wasm", type=Path)
    cli.add_argument("site", type=Path)
    cli.add_argument("--weather", type=Path)
    cli.add_argument("--compact", action="store_true",
                     help="Try a smaller, verified gzip using libdeflate-gzip")
    args = cli.parse_args()
    stage(args.archive, args.wasm, args.site, args.weather, compact=args.compact)
