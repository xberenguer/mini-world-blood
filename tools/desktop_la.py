"""Stage only the pinned desktop LA album surveys in an empty capture folder."""

import hashlib
from pathlib import Path
import sys

ROOT = Path(__file__).resolve().parents[1]
sys.path[:0] = [str(ROOT / "web"), str(ROOT / "tools")]

from archive_la_detail import records
from drive.assemble import read
from earth.assemble import EARTH
from la.assemble import PINS as LA
from observations import BANKS, PLANTS, RIVER

# Native MJV1 from gallery.sh, LAN1 from docs/world/DESKTOP.md and LGC1
# from tools/terrain/LA_GRADES.md. The web Earth supplement is a different grid.
MOJAVE = ("mojave.bin", 73728068, "ddfd043542e19119b5ea3479d9e28307e28c530c2d6919344c4846f39e30334a")
NEAR = ("la-near.bin", 8750572, "515b6bce2043bb33df468546b436cdb76c5b9bac2bcbd4e979b1ba173f76be6f")
GRADES = ("la-grades.bin", 171976, "7f0305e2ebb6e1884f7afe2050da0a8dd00117bb25a8034b711b4b5cf129db62")
# la_detail_request at 1x for I-405, downtown, Echo Park, the Coliseum,
# Santa Monica Pier, Berth 404, Angels Gate and Pier E. Wider shots skip LAD2.
TILES = (69, 70, 71, 72, 84, 85, 86, 87, 88, 136, 151, 152)
LIMIT = 487147975
EDITION = "6c0dd685733eb726205a4872e87bafa249f19ba9ae6098e37a38955499efc500"


def pins():
    need = {"la-material.bin", *(f"la-detail-{i}.bin" for i in TILES)}
    # Only the three public road supplements. SPV1 is the pinned river series.
    layers = (EARTH, MOJAVE, *LA, RIVER, BANKS, PLANTS, NEAR, GRADES,
              *(p for p in records() if p[0] in need))
    manifest = "".join(f"{name} {size} {sha}\n" for name, size, sha in sorted(layers))
    if (sum(p[1] for p in layers) != LIMIT or
            hashlib.sha256(manifest.encode("ascii")).hexdigest() != EDITION):
        raise ValueError("Review changed LA album pins or byte budget")
    return layers


def stage(source):
    source = Path(source)
    if not source.is_dir() or source.is_symlink():
        raise ValueError("Expected a survey directory")
    for pin in pins():
        with open(pin[0], "xb") as target:
            target.write(read(source, pin))


if __name__ == "__main__":
    stage(sys.argv[1])
