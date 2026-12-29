#!/bin/bash
set -eu
if [[ $# != 3 ]]; then
    echo "usage: $0 i15-route.bin i15-wash.bin i15-streets.bin" >&2
    exit 2
fi
root=$(cd -- "$(dirname -- "$0")/.." && pwd -P)
work=$(mktemp -d "${TMPDIR:-/tmp}/i15-wash.XXXXXXXX")
work=$(cd -- "$work" && pwd -P)
trap 'rm -r -- "$work"' EXIT
mkdir "$work/src"
cp "$1" "$work/i15-route.bin"
cp "$2" "$work/i15-wash.bin"
cp "$3" "$work/i15-streets.bin"
cp "$root/package.blood" "$work/"
cp "$root"/src/*.blood "$work/src/"
# Keep the shared entry helpers but run the proof in a separate program.
sed '/^pub fn main()/,/^}/d' "$root/src/main.blood" > "$work/src/main.blood"
cp "$root/tools/i15_wash_probe.blood.in" "$work/src/wash_probe.blood"
cd "$work"
blood --db "$work/database" build projector.main --release -o wash-check
./wash-check
