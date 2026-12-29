#!/usr/bin/env bash
# Build a headless reader with the same road painter and final city font.
set -euo pipefail
if [[ $# != 2 ]]; then
    echo "Usage: $0 /path/to/la-roads.bin NEW_OUTPUT_DIRECTORY" >&2
    exit 2
fi
root=$(cd -- "$(dirname -- "$0")/.." && pwd -P)
mkdir -- "$2"
out=$(cd -- "$2" && pwd -P)
work=$(mktemp -d "${TMPDIR:-/tmp}/la-road-probe.XXXXXXXX")
work=$(cd -- "$work" && pwd -P)
trap 'rm -r -- "$work"' EXIT
mkdir "$work/src" "$work/capture"
cp "$1" "$work/capture/la-roads.bin"
cp "$root"/src/*.blood "$work/src/"
sed '/^pub fn main(/,/^}/d' "$root/src/main.blood" > "$work/src/main.blood"
sed '/linux: Link/d' "$root/package.blood" > "$work/package.blood"
cp "$root/tools/la_road_probe.blood.in" "$work/src/probe.blood"
cd "$work"
blood build projector.main --release -o la-probe
cd capture
"$work/la-probe"
mv la-road-*.ppm "$out/"
