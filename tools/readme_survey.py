"""Stage a closed list of public numerical layers for a full-screen capture.

Never copy an input directory, desktop state, artwork, reports or a local media
pack. The renderer runs in an empty temporary folder and checks registration
again. The neutral map pins match canopy.py. No canopy atlas is required.
"""

import hashlib
import os
import stat
import sys
from pathlib import Path

LAYERS = {
    "i15sun.bin": (193984, "751a142a0690824baa2aa2050c2022349c903d258d1a7e34fb32d3e800c623f3"),
    "city-ground.bin": (2655920, "3c47e267af70bbd1b9bdd2abf2b1ddd6405daa5bb7e8c36d2f23d232f8b2f2a4"),
    "city-homes.bin": (2422456, "a5b4924677bdf85d35ecfb849933a1d866b7c6607c9be1e86224e9857ee901f3"),
    "city-pavement.bin": (1466928, "3119a94db010eb7c8a63c622da39e80310fdbd67f2a0e54ec99e59f82707b571"),
    "north.bin": (65667108, "dcb5806ba0e097acd6179ef9e17db59042e0a8e335dd707600251d3419750475"),
    "northcast.bin": (5716, "e9b0e1e548fa44a3b49dbcd6cc0f2e6ad9f98a745a82c0cc222fd363830cace0"),
    "pecos.bin": (14942272, "32774278d2f2830cec1c994c92ee613812a211efe597548d45c308a03a89a0ae"),
    "roof-sun.bin": (49988288, "4ff58d6c881c228f770b1f4a17cffaa173ae0b1f5232300d1bd79c15db4134cc"),
    "south-district.bin": (92639296, "b1b0f05bd60e95bbc9eabd8b4c6d34479b48784cd7bb0dc7bc99112915a80cc4"),
    "south.bin": (42467360, "2252f0a94d3d844aafe24ea0a8e00d451679caa0c2e57d9bca5fcc198047a3fe"),
    "summerlin.bin": (84983844, "4ae734720989b9e2aedc1d2be56ffade7add7180c197f154cfbc223c54e0d280"),
    "sun.bin": (21286668, "f20f3d95814a825a1114339e27ed5f7f9ca82f6e1fa15fcaab0ead93f0054fdf"),
    "valley.bin": (87012388, "07ac8f5d989feca25e8a6fc43927bc200f47a8c67a430fa2e1e85fe5f4bff05c"),
    "west.bin": (84983844, "55f5355a308f06505396a07a1c67e112dd40131f145a46c2bf6847bd5ec26c45"),
}


def stage(source):
    for name, (size, checksum) in LAYERS.items():
        path = source / name
        if not stat.S_ISREG(path.lstat().st_mode):
            raise ValueError(f"Expected a regular file for {name}")
        flags = os.O_RDONLY | os.O_NOFOLLOW | os.O_NONBLOCK
        with os.fdopen(os.open(path, flags), "rb") as reader:
            attrs = os.fstat(reader.fileno())
            if not stat.S_ISREG(attrs.st_mode) or attrs.st_size != size:
                raise ValueError(f"Incorrect size or type for {name}")
            raw = reader.read(size + 1)
        if len(raw) != size or hashlib.sha256(raw).hexdigest() != checksum:
            raise ValueError(f"Unrecognized {name}")
        with open(name, "xb") as target:
            target.write(raw)


if __name__ == "__main__":
    stage(Path(sys.argv[1]))
