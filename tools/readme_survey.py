"""Stage a verified public edition and numerical layers for a full-screen capture.

Accept only the registered public Strip release and matching public map files.
Never copy a directory, desktop state, observation or local media pack. The renderer runs in an empty temporary
folder and checks registration
again. The neutral map pins match canopy.py. Include the matching neutral canopy survey.
"""

import hashlib
import os
import stat
import sys
from pathlib import Path

LAYERS = {
    "canopy.bin": (9443098, "92f98bf6379fccff43d02a7777cbc3d236bea6e3e474549cb6a61933e52987c5"),
    "city-traffic.bin": (395348, "ef65531bd7ab5f3e82076a0c96ebc55434e39dc20eafebf6581b79c519eef6af"),
    "deuce.json": (60097, "27a9dff9511b168e3b19b031b7e1e7ff27112c11e3e7cb48b1ebc0e3d891e40a"),
    "district-traffic.bin": (1333684, "3909626a204ccb634daabd8177196a49866df28e97902e09915ceea244d430f2"),
    "district-visits.bin": (26936, "0f850b0c84811803e1ff60a54513bccb95f35656242642d4e797cb51b61bdc4b"),
    "home-roofs.bin": (133172, "7fb47395c431fa6a04a206e68753b3d20af379fc5b0f27411dcf02069949ec3c"),
    "north-lots.bin": (1798772, "6b0301d29b30442d8977d8bd7bffbfffedf26ff88f061bde29bf21fd0fd87f15"),
    "strip-ground.bin": (20268, "bf5a5dbf83b3d74a8512017ef0edfb1628b4eb315203df8f9a9cbfc8235a11d4"),
    "strip-roofs.bin": (353436, "fa75d15e41183681b512c3545939eed70876636e10431b79e848b48d8e2da4c1"),
    "strip.bin": (8519680, "7da84bb022b871ec34c122495a11ea7492b2ff4504a0c0ddf4a54fb297486ca3"),
    "urban-join.bin": (1088736, "59b320f6779916378decc20498119dda9c8e385594e140676dc53baa60b4009d"),
    "urban-night.bin": (40613161, "5b764fd84d93324296b4dafbc02f3480d8562e7c3aa77a45d4416ef94bb47896"),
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


REGIONAL = {
    "C-ridge.bin": (1481766, "470784f57261b9a29a24323c8ac4d66104911ed0e129d53a224b8bb83a91d2b4"),
    "H-ridge.bin": (3943206, "ea4cc8ea29d6eb822965f19fdad04ba01369b486a36a8fd4d8710db337a6fb19"),
    "basin.bin": (401313492, "a29d891b7703517cfb97a8b04c539471fc9b982d91368861aca02df17a2c26b1"),
    "boulder.bin": (60348, "ddfa9d11745012039580b98f6b60a299246e7176597a32b2ab193a79b40a0563"),
    "lots.bin": (9160756, "77d78aeaddbc95ff33a7f6bc6965db311f7bed5b311ea8c671e2c20ac1a55eef"),
    "mead-colour.bin": (16592384, "7d936194bb94e1a249a7debfdd9ed1216a6d0dedbfc72bf155b021c6ae750ff6"),
    "mead.bin": (461204, "393fac41fc05cbfced596f9bd535c022be172f9650e788ef68366fa284f0b9de"),
    "mountain-details.bin": (23180, "f87797b44e6cfedf0f73fb472ea114b23e31ba94f157a3e767196ffdf370db20"),
    "mountain-infill.bin": (536028, "b60b37a0d99c10368983c01e4e17bf82f52b7ced43c56bb47927dbc52aa1bb2e"),
    "mountain-lamps.bin": (31704, "19cbe4cf43e3401464c3e74d974788fd2943f73dfecbba51c102d974b6d00b88"),
    "mountain-roads.bin": (2149888, "3cdbf2b86f988a9e30b528a4347b888cd71f42b2cfd50ff228a46a1288ab0a13"),
    "mountain-roofs.bin": (600733, "5b6dca9cb5c23d0ff99592dd7fdc901d65bc0a861ad191d6e121e21660b3ee65"),
    "mountain-streets.bin": (2567228, "c2b1a870b511854a6db22d2f5992c605574e41a2e5a7f30263f375bd64fe8b1f"),
    "mountain-traffic.bin": (10646156, "bad85f46c30b1cdb1744694df1aff9b9a09f38477a6394017e10e279f3c9c004"),
    "ridge.bin": (352548900, "c6b17916630d5b31a7addf90ad0c2bd529ff23842efa2ee7bb0019f29c8712f2"),
    "season.bin": (4149144, "0a6172df74983a69ff90f17c754d03903e6d4cb19c19f2f4e1f0433745dce321"),
    "valley-flow.bin": (45908608, "ffe62eccc8fc619d46d635f2805c8d318a47ce81301da8e1f1bcb35f6151cacf"),
}


# Public numerical material, canopy and traffic inputs only. The album
# update must not consult an installation or read any other local packs.
DETAIL = {
    "pool-life.bin": (4925576, "829ffdb3fd718352b18a06dd643e2234e5cec261e3c254efc39d9f9da16b835c"),
    "road-decks.bin": (262108, "ba3fbb5449111a653a87c7cb57d3e00e3f305c28b08eec9068334d374a0a010a"),
    "premises-city.bin": (358405912, "38277534939bfb9cab2a22c5475389e714bfa0b817968941b5c69be216c348d6"),
    "premises-ranch.bin": (8064, "45aac5fa7a3ae27e1816d7300a47a1ccd60dea3104028bb3ac43a921931530d5"),
    "premises-relief.bin": (92564, "b594eca3c24dcf4487be889b7cc9cfb9de3953b7cebfd7aced34793a23af66c6"),
    "premises-rim.bin": (73918168, "dc19af8d9d55bdc0e15459a822f66a437eb24d72fd84b1ee002b9660c1514bf6"),
    "premises-west.bin": (15780, "711a756a0c4fbedfc149956d679fb71fe6aff33df67f57b4a647ef86f7df14ee"),
}


def stage(source, regional=False, detail=False):
    layers = LAYERS | REGIONAL if regional else LAYERS
    if detail:
        layers = LAYERS | REGIONAL | DETAIL
    for name, (size, checksum) in layers.items():
        path = source / name
        if not stat.S_ISREG(path.lstat().st_mode):
            raise ValueError(f"Expected a regular file for {name}")
        flags = os.O_RDONLY | os.O_NOFOLLOW | os.O_NONBLOCK
        with os.fdopen(os.open(path, flags), "rb") as reader:
            attrs = os.fstat(reader.fileno())
            if not stat.S_ISREG(attrs.st_mode) or attrs.st_size != size:
                raise ValueError(f"Incorrect size or type for {name}")
            digest = hashlib.sha256()
            copied = 0
            with open(name, "xb") as target:
                while chunk := reader.read(1 << 20):
                    copied += len(chunk)
                    if copied > size:
                        raise ValueError(f"Excess data in {name}")
                    target.write(chunk)
                    digest.update(chunk)
            if copied != size or digest.hexdigest() != checksum:
                raise ValueError(f"Unrecognized {name}")


if __name__ == "__main__":
    stage(
        Path(sys.argv[1]), sys.argv[2:] == ["--regional"], sys.argv[2:] == ["--detail"]
    )
