#!/bin/bash
set -eu
if [[ $# != 3 ]]; then
    echo "usage: $0 la-regional-roads.bin la-sepulveda-ground.bin sepulveda.bin" >&2
    exit 2
fi
root=$(cd -- "$(dirname -- "$0")/.." && pwd -P)
work=$(mktemp -d "${TMPDIR:-/tmp}/la-sepulveda-ground.XXXXXXXX")
work=$(cd -- "$work" && pwd -P)
trap 'rm -r -- "$work"' EXIT
mkdir "$work/src"
cp "$1" "$work/la-regional-roads.bin"
cp "$2" "$work/la-sepulveda-ground.bin"
cp "$3" "$work/sepulveda.bin"
cp "$root/package.blood" "$work/"
cp "$root"/src/*.blood "$work/src/"
# Keep the shared entry helpers but run the proof in a separate program.
sed '/^pub fn main()/,/^}/d' "$root/src/main.blood" > "$work/src/main.blood"
cp "$root/tools/sep_ground_probe.blood.in" "$work/src/sep_ground_probe.blood"
cd "$work"
blood --db "$work/database" build projector.main --release -o sep-ground-check
./sep-ground-check
