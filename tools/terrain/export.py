"""Export the six regional layers or a separately pinned optional release.

Inputs remain outside the checkout. No general-purpose directory archiving.
The raw hashes identify the data independently of the gzip implementation.
"""
import argparse
import gzip
import hashlib
import os
from pathlib import Path
import tempfile


# Separate release. Keep SURVEY and its six-file consumers unchanged.
HOMES = ("lots.bin", 9160756, "77d78aeaddbc95ff33a7f6bc6965db311f7bed5b311ea8c671e2c20ac1a55eef")
HOMES_DIR = "lots-" + HOMES[2]
# Offline validation only. Keep the public staging and export lists unchanged.
LOT_INFILL = ("lots.bin", 9204708, "18146620de1ed79a98517a1ef59f8cac4b8a6c050eb50679c157b61c2cf6a608")
DETAILS = ("mountain-details.bin", 23180, "f87797b44e6cfedf0f73fb472ea114b23e31ba94f157a3e767196ffdf370db20")
DETAILS_DIR = "mountain-details-" + DETAILS[2]
STREETS = ("mountain-streets.bin", 2567228, "c2b1a870b511854a6db22d2f5992c605574e41a2e5a7f30263f375bd64fe8b1f")
STREETS_DIR = "mountain-streets-" + STREETS[2]
INFILL = ("mountain-infill.bin", 536028, "b60b37a0d99c10368983c01e4e17bf82f52b7ced43c56bb47927dbc52aa1bb2e")
INFILL_DIR = "mountain-infill-" + INFILL[2]
ROOFS = ("mountain-roofs.bin", 600733, "5b6dca9cb5c23d0ff99592dd7fdc901d65bc0a861ad191d6e121e21660b3ee65")
ROOFS_DIR = "mountain-roofs-" + ROOFS[2]
CITY = ("city-homes.bin", 2422456, "a5b4924677bdf85d35ecfb849933a1d866b7c6607c9be1e86224e9857ee901f3")
CITY_DIR = "city-homes-" + CITY[2]
PAVEMENT = ("city-pavement.bin", 1466928, "3119a94db010eb7c8a63c622da39e80310fdbd67f2a0e54ec99e59f82707b571")
PAVEMENT_DIR = "city-pavement-" + PAVEMENT[2]
GROUND = ("city-ground.bin", 2655920, "3c47e267af70bbd1b9bdd2abf2b1ddd6405daa5bb7e8c36d2f23d232f8b2f2a4")
GROUND_DIR = "city-ground-" + GROUND[2]

# Raw local names match ridge_load. Public names are bound to decoded content.
SUPPLEMENTS = (
    ("mountain-traffic.bin", 10646156, "bad85f46c30b1cdb1744694df1aff9b9a09f38477a6394017e10e279f3c9c004"),
    ("mountain-lamps.bin", 31704, "19cbe4cf43e3401464c3e74d974788fd2943f73dfecbba51c102d974b6d00b88"),
)


def asset(name, digest):
    # The expanded VST1 release lives in a digest-named directory. The
    # fallback and regional editions carry their hash in the leaf instead.
    if (name, digest) == (STREETS[0], STREETS[2]):
        return name
    if name in ("mountain-traffic.bin", "mountain-lamps.bin", "mountain-streets.bin"):
        return f"{name[:-4]}-{digest}.bin"
    return name


SURVEY = (
    ("season.bin", 4149144, "0a6172df74983a69ff90f17c754d03903e6d4cb19c19f2f4e1f0433745dce321"),
    ("mountain-roads.bin", 2149888, "3cdbf2b86f988a9e30b528a4347b888cd71f42b2cfd50ff228a46a1288ab0a13"),
    ("mountain-streets.bin", 2534420, "416178196b9d13c6f96c47749f69b781bfb2a34e14803f3224b7338fb918d04e"),
    ("ridge.bin", 352548900, "c6b17916630d5b31a7addf90ad0c2bd529ff23842efa2ee7bb0019f29c8712f2"),
    ("basin.bin", 401313492, "a29d891b7703517cfb97a8b04c539471fc9b982d91368861aca02df17a2c26b1"),
    ("lots.bin", 8482508, "01b42c809f653e28ea32269e97d6e51588bf50d5967a31ada44cd7d21ed47fae"),
)


# Both published footprint editions were prepared against the first VST1.
# Rebuilding either footprint file with the later street exclusions changes
# the input set, even if all prior streets remain in the new map.
FOOTPRINT_SURVEY = (
    *SURVEY[:2],
    ("mountain-streets.bin", 1665044, "009acc00dbc9a9b7d121dcc4cca4590998e6ad8b319199f0c6fbc78756fc0b59"),
    *SURVEY[3:],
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


def validate(folder, entries=SURVEY):
    for name, size, pin in entries:
        path = folder / (asset(name, pin) + ".gz")
        if path.is_symlink() or not path.is_file() or path.stat().st_size > size + 65536:
            raise ValueError(f"Missing, linked or oversize {path.name}")
        with gzip.open(path, "rb") as raw:
            copy_checked(raw, size, pin)
        print(f"Verified {name} {size} {pin}", flush=True)


def export(folder, destination, entries=SURVEY):
    checkout = Path(__file__).resolve().parents[2]
    if destination.exists() or destination.is_symlink() or destination.resolve().is_relative_to(checkout):
        raise ValueError("Choose a new destination outside Git")
    for name, size, pin in entries:
        path = folder / name
        if path.is_symlink() or not path.is_file() or path.stat().st_size != size:
            raise ValueError(f"Missing, linked or wrong size {name}")
    with tempfile.TemporaryDirectory(dir=destination.parent) as temp:
        out = Path(temp)
        for name, size, pin in entries:
            target = out / (asset(name, pin) + ".gz")
            with (folder / name).open("rb") as src, target.open("xb") as dest:
                with gzip.GzipFile(fileobj=dest, filename="", mode="wb", compresslevel=6, mtime=0) as gz:
                    copy_checked(src, size, pin, gz)
            if target.name != name + ".gz" or entries in ((HOMES,), (DETAILS,), (STREETS,), (INFILL,), (ROOFS,), (CITY,), (PAVEMENT,), (GROUND,)):
                wire = hashlib.sha256()
                with target.open("rb") as stream:
                    while chunk := stream.read(1048576):
                        wire.update(chunk)
                print(f"Packed {target.name} {target.stat().st_size} {wire.hexdigest()}", flush=True)
        validate(out, entries)
        destination.mkdir(mode=0o700)
        for name, _, digest in entries:
            archive = asset(name, digest) + ".gz"
            os.link(out / archive, destination / archive)


if __name__ == "__main__":
    os.umask(0o077)
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("directory", type=Path)
    mode = parser.add_mutually_exclusive_group(required=True)
    mode.add_argument("--to", type=Path)
    mode.add_argument("--check", action="store_true")
    group = parser.add_mutually_exclusive_group()
    group.add_argument("--homes-only", action="store_true",
                       help="export/check the new standalone lots.bin.gz in its own directory")
    group.add_argument("--streets-only", action="store_true",
                       help="export/check the expanded mountain-streets.bin.gz in its own directory")
    group.add_argument("--ground-only", action="store_true",
                       help="export/check the optional city ground survey")
    group.add_argument("--pavement-only", action="store_true",
                       help="export/check the optional city road surface survey")
    group.add_argument("--city-only", action="store_true",
                       help="export/check the original city homes in their own directory")
    group.add_argument("--roofs-only", action="store_true",
                       help="export/check the regional roof colors in their own directory")
    group.add_argument("--infill-only", action="store_true",
                       help="export/check the eastern building survey in its own directory")
    group.add_argument("--details-only", action="store_true",
                       help="export/check the standalone mountain-details.bin.gz")
    group.add_argument("--supplements-only", action="store_true",
                        help="export/check the two optional 20261228c assets separately")
    args = parser.parse_args()
    entries = ((GROUND,) if args.ground_only else (PAVEMENT,) if args.pavement_only else
               (ROOFS,) if args.roofs_only else (CITY,) if args.city_only else (INFILL,) if args.infill_only else
               (STREETS,) if args.streets_only else (DETAILS,) if args.details_only else (HOMES,) if args.homes_only
               else SUPPLEMENTS if args.supplements_only else SURVEY)
    single = (args.details_only or args.streets_only or args.infill_only or args.roofs_only or
              args.city_only or args.pavement_only or args.ground_only)
    if single and args.directory.is_symlink():
        parser.error("Expected an unlinked archive directory")
    try:
        if args.check:
            validate(args.directory, entries)
        else:
            export(args.directory, args.to, entries)
    except (OSError, EOFError, ValueError) as error:
        parser.exit(1, f"{error}\n")
