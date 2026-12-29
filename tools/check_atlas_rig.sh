#!/bin/bash
set -eu
if [[ $# != 1 ]]; then
    echo "usage: $0 opposite.bin" >&2
    exit 2
fi
root=$(cd -- "$(dirname -- "$0")/.." && pwd -P)
work=$(mktemp -d "${TMPDIR:-/tmp}/atlas-rig.XXXXXXXX")
work=$(cd -- "$work" && pwd -P)
trap 'rm -r -- "$work"' EXIT
mkdir "$work/src"
cp "$1" "$work/opposite.bin"
cp "$root/package.blood" "$work/"
cp "$root"/src/*.blood "$work/src/"
# Keep the shared entry helpers but run the proof in a separate program.
sed '/^pub fn main()/,/^}/d' "$root/src/main.blood" > "$work/src/main.blood"
cp "$root/tools/atlas_rig_probe.blood.in" "$work/src/atlas_rig_probe.blood"
cd "$work"
blood --db "$work/database" build projector.main --release -o rig-check
./rig-check
