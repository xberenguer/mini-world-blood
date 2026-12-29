"""One portable, lossless cloud packet per UTC hour. All inputs are pinned."""
import hashlib
from pathlib import Path
import struct
import sys
from tempfile import TemporaryDirectory

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from observations import FIELD

MODEL = ("earth-history-ecl.bin", 99_677_568, "887f64662e76110852722a07eccc2f8f6895f70c9b4719b4927c9d3d1b9f9d33")
WEST = ("earth-history-west.bin", 5_904_768, "6e960524de62bddb901c62056554bc09546639c3a33b2bdda8541b5507558e94")
CELLS = 1_038_240
MASK = 61_508
FINE = 983_172
STRIDE = 68 + MASK + FINE
LIMIT = 8
HOURS = 57


def load(path, pin):
    name, length, sha = pin
    if (path.name != name or path.is_symlink() or not path.is_file() or
            path.stat().st_size != length):
        raise ValueError(f"Expected a regular {name} from the observation release")
    hasher = hashlib.sha256()
    with path.open("rb") as stream:
        for block in iter(lambda: stream.read(1024 * 1024), b""):
            hasher.update(block)
    if hasher.hexdigest() != sha:
        raise ValueError(f"Wrong edition of {name}")


def columns(scene):
    """Keep the original MWX1 header, seal and every 1 km measurement.

    Separate byte lanes for gzip. Top height and optical depth influence
    local shadow and opacity even when the cloud percentages match.
    """
    if len(scene) != FINE or not scene[40] & 4:
        raise ValueError("Missing regional cloud observation")
    return scene[:128] + scene[-4:] + b"".join(scene[128+n:-4:8] for n in range(8))


def groups(root, regional):
    """Stream the verified files. Never change a request or publication time."""
    if root.is_symlink() or not root.is_dir():
        raise ValueError("Expected the Earth history supplement directory")
    for path, pin in ((root / MODEL[0], MODEL), (root / WEST[0], WEST), (regional, FIELD)):
        load(path, pin)
    previous = 0
    current = []
    hour = None
    count = 0
    with (root / MODEL[0]).open("rb") as models, (root / WEST[0]).open("rb") as masks, regional.open("rb") as scans:
        for _ in range(96):
            model = models.read(CELLS + 68)
            west = masks.read(MASK)
            scene = scans.read(FINE)
            at, valid, end, cycle, posted = struct.unpack_from("<5I", model, 32)
            request, observed, _, _, arrival, mode, readback = struct.unpack_from("<7I", west, 32)
            local = struct.unpack_from("<32I", scene)
            late = arrival > at
            if (model[:4] != b"ECL1" or west[:4] != (b"ECW1" if late else b"ECM1")
                    or request != at or local[9] != at or local[18] != observed or local[23] != arrival
                    or valid % 3600 or not valid <= at < end or end != valid + 3600
                    or not cycle <= posted <= at or at <= previous or not 0 <= at-observed <= 1200
                    or late and (mode != 2 or readback < arrival or local[11])
                    or not late and mode != local[11]):
                raise ValueError("Inconsistent GFS, GOES or regional clock")
            previous = at
            if hour != valid:
                if current:
                    yield hour, current, bytes(packet)
                count += 1
                hour = valid
                current = []
                packet = bytearray(model[64:-4])
            elif packet[:CELLS] != model[64:-4]:
                raise ValueError("Two distinct forecasts for the same hour")
            if len(current) >= LIMIT:
                raise ValueError("Too many requests in one hour")
            current.append([at, observed, arrival, cycle, posted, readback if late else 0])
            packet.extend(model[:64] + model[-4:] + west + columns(scene))
    if count != HOURS:
        raise ValueError("Unexpected number of forecast hours")
    yield hour, current, bytes(packet)


def native(root, regional, out):
    if out.exists() or out.is_symlink() or out.resolve().is_relative_to(Path(__file__).resolve().parents[2]):
        raise ValueError("Choose a new folder outside the source tree")
    with TemporaryDirectory(dir=out.parent) as work:
        folder = Path(work) / "hours"
        folder.mkdir()
        for hour, _, data in groups(root, regional):
            (folder / f"{hour}.bin").write_bytes(data)
        folder.rename(out)


if __name__ == "__main__":
    import argparse
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument("supplement", type=Path)
    cli.add_argument("regional_skies", type=Path)
    cli.add_argument("output", type=Path)
    args = cli.parse_args()
    native(args.supplement, args.regional_skies, args.output)
