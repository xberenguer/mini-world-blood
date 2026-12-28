"""Export only the six registered public numeric layers for the regional viewer.

Inputs remain outside the checkout. No general-purpose directory archiving.
The raw hashes identify the data independently of the gzip implementation.
"""
import argparse
import gzip
import hashlib
import os
from pathlib import Path
import tempfile


SURVEY = (
    ("season.bin", 4149144, "0a6172df74983a69ff90f17c754d03903e6d4cb19c19f2f4e1f0433745dce321"),
    ("mountain-roads.bin", 2149888, "3cdbf2b86f988a9e30b528a4347b888cd71f42b2cfd50ff228a46a1288ab0a13"),
    ("mountain-streets.bin", 1665044, "009acc00dbc9a9b7d121dcc4cca4590998e6ad8b319199f0c6fbc78756fc0b59"),
    ("ridge.bin", 352548900, "c6b17916630d5b31a7addf90ad0c2bd529ff23842efa2ee7bb0019f29c8712f2"),
    ("basin.bin", 401313492, "a29d891b7703517cfb97a8b04c539471fc9b982d91368861aca02df17a2c26b1"),
    ("lots.bin", 8482508, "01b42c809f653e28ea32269e97d6e51588bf50d5967a31ada44cd7d21ed47fae"),
)


def copy_checked(src, size, expected, out=None):
    digest = hashlib.sha256()
    remaining = size
    while chunk := src.read(min(remaining+1, 1048576)):
        if len(chunk) > remaining:
            raise ValueError("Excess data")
        remaining -= len(chunk)
        digest.update(chunk)
        if out is not None:
            out.write(chunk)
    if remaining or digest.hexdigest() != expected:
        raise ValueError("Wrong regional edition or incomplete data")


def validate(folder):
    for name, size, pin in SURVEY:
        path = folder / (name + ".gz")
        if path.is_symlink() or not path.is_file() or path.stat().st_size > size + 65536:
            raise ValueError(f"Missing, linked or oversize {path.name}")
        with gzip.open(path, "rb") as raw:
            copy_checked(raw, size, pin)
        print(f"Verified {name} {size} {pin}", flush=True)


def export(folder, destination):
    checkout = Path(__file__).resolve().parents[2]
    if destination.exists() or destination.is_symlink() or destination.resolve().is_relative_to(checkout):
        raise ValueError("Choose a new destination outside Git")
    for name, size, pin in SURVEY:
        path = folder / name
        if path.is_symlink() or not path.is_file() or path.stat().st_size != size:
            raise ValueError(f"Missing, linked or wrong size {name}")
    with tempfile.TemporaryDirectory(dir=destination.parent) as temp:
        out = Path(temp)
        for name, size, pin in SURVEY:
            target = out / (name + ".gz")
            with (folder / name).open("rb") as src, target.open("xb") as dest:
                with gzip.GzipFile(fileobj=dest, filename="", mode="wb", compresslevel=6, mtime=0) as gz:
                    copy_checked(src, size, pin, gz)
            print(f"Packed {target.name} {target.stat().st_size}", flush=True)
        validate(out)
        destination.mkdir(mode=0o700)
        for name, _, _ in SURVEY:
            os.link(out / (name + ".gz"), destination / (name + ".gz"))


if __name__ == "__main__":
    os.umask(0o077)
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("directory", type=Path)
    mode = parser.add_mutually_exclusive_group(required=True)
    mode.add_argument("--to", type=Path)
    mode.add_argument("--check", action="store_true")
    args = parser.parse_args()
    try:
        if args.check:
            validate(args.directory)
        else:
            export(args.directory, args.to)
    except (OSError, EOFError, ValueError) as error:
        parser.exit(1, f"{error}\n")
