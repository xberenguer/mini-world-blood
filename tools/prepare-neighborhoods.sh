#!/usr/bin/env bash
# Prepare the optional building and neighborhood overlay in a private
# scratch directory. Never touch a live application's resources.
set -euo pipefail
umask 077
if [[ $# != 1 ]]; then
    echo "Usage: tools/prepare-neighborhoods.sh DIRECTORY" >&2
    exit 2
fi
root=$(cd "$(dirname "$0")/.." && pwd -P)
out=$(cd "$1" && pwd -P)
[[ ! -e "$out/basin.bin" && ! -L "$out/basin.bin" ]] || { echo "basin.bin already exists" >&2; exit 1; }
work=$(mktemp -d "$out/.neighborhoods.XXXXXXXX")
trap 'rm -rf -- "$work"' EXIT
cd "$work"
python3 -B - "$out" <<'PY'
from pathlib import Path
import hashlib, os, sys
import scipy.spatial, numpy
expected = {
    "nevada-latest.osm.pbf": "9c3bddcb5d2fcbc0c648e59301325a34def8986118c1943c26db9afa77ee3c25",
    "ridge.bin": "c6b17916630d5b31a7addf90ad0c2bd529ff23842efa2ee7bb0019f29c8712f2",
    "season.bin": "0a6172df74983a69ff90f17c754d03903e6d4cb19c19f2f4e1f0433745dce321"
}
for name, pin in expected.items():
    src = Path(sys.argv[1]) / name
    if src.is_symlink() or not src.is_file():
        raise SystemExit(f"Expected a regular {name}")
    h = hashlib.sha256()
    with src.open("rb") as f:
        for block in iter(lambda: f.read(1048576), b""):
            h.update(block)
    if h.hexdigest() != pin:
        raise SystemExit(f"Different edition of {name}")
    os.link(src, name)
PY
mkdir src
cp "$root"/src/*.blood src/
sed '/^pub fn main(/,/^}/d' "$root/src/main.blood" >src/main.blood
cp "$root/tools/neighborhoods.blood.in" src/neighborhoods.blood
sed '/linux: Link/d' "$root/package.blood" >package.blood
blood build projector.main --release -o neighborhoods
./neighborhoods {0..671}
python3 -B "$root/tools/valley_index.py" . basin.bin
# A hard link fails safely if a different build finished first.
ln basin.bin "$out/basin.bin"
echo "Prepared $out/basin.bin"
