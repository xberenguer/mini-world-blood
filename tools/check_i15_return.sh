#!/bin/bash
set -eu
if [[ $# != 1 ]]; then
    echo "usage: $0 /path/to/i15-return.bin" >&2
    exit 2
fi
root=$(cd -- "$(dirname -- "$0")/.." && pwd -P)
work=$(mktemp -d "${TMPDIR:-/tmp}/i15-return.XXXXXXXX")
work=$(cd -- "$work" && pwd -P)
trap 'rm -r -- "$work"' EXIT
mkdir "$work/src"
cp "$1" "$work/i15-return.bin"
cp "$root/src/"{i15drive,tripaxes,i15return,returnaxes}.blood "$work/src/"
cp "$root/tools/i15_return_probe.blood.in" "$work/src/main.blood"
cd "$work"
printf 'Package {name: "projector", entry: "projector.main"}\n' >package.blood
blood --db "$work/database" build projector.main --release -o return-check
./return-check
