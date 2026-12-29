#!/bin/bash
set -eu
if [[ $# != 1 ]]; then
    echo "usage: $0 /path/to/i15-route.bin" >&2
    exit 2
fi
root=$(cd -- "$(dirname -- "$0")/.." && pwd -P)
work=$(mktemp -d "${TMPDIR:-/tmp}/i15-drive.XXXXXXXX")
work=$(cd -- "$work" && pwd -P)
trap 'rm -r -- "$work"' EXIT
mkdir "$work/src"
cp "$1" "$work/i15-route.bin"
cp "$root/src/i15drive.blood" "$root/src/tripaxes.blood" "$work/src/"
cp "$root/tools/i15_probe.blood.in" "$work/src/main.blood"
cd "$work"
printf 'Package {name: "projector", entry: "projector.main"}\n' >package.blood
blood --db "$work/database" build projector.main --release -o drive-check
./drive-check
