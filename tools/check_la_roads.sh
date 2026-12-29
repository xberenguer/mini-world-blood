#!/usr/bin/env bash
# Build a headless reader with the same road painter and final city font.
set -euo pipefail
mode=${3:-}
if [[ $# != 2 && $# != 3 && $# != 4 ]] || [[ $# == 4 && $mode == --* && $mode != --highways ]] ||
        [[ $mode == --highways && $# != 4 ]]; then
    echo "Usage: $0 /path/to/la-roads.bin NEW_OUTPUT_DIRECTORY [la-echo-roads.bin [la-south-roads.bin]|--traffic]" >&2
    echo "       $0 /path/to/la-regional-roads.bin NEW_OUTPUT_DIRECTORY --regional" >&2
    echo "       $0 /path/to/la-regional-roads.bin NEW_OUTPUT_DIRECTORY --highways /path/to/la-regional-traffic.bin" >&2
    exit 2
fi
root=$(cd -- "$(dirname -- "$0")/.." && pwd -P)
mkdir -- "$2"
out=$(cd -- "$2" && pwd -P)
work=$(mktemp -d "${TMPDIR:-/tmp}/la-road-probe.XXXXXXXX")
work=$(cd -- "$work" && pwd -P)
trap 'rm -r -- "$work"' EXIT
mkdir "$work/src" "$work/capture"
if [[ $mode == --regional || $mode == --highways ]]; then
    cp "$1" "$work/capture/la-regional-roads.bin"
else
    cp "$1" "$work/capture/la-roads.bin"
fi
probe=la_road_probe
districts=()
if [[ $mode == --traffic ]]; then
    probe=la_traffic_probe
elif [[ $mode == --highways ]]; then
    cp "$4" "$work/capture/la-regional-traffic.bin"
    probe=la_regional_traffic_probe
elif [[ $mode == --regional ]]; then
    probe=la_regional_probe
elif [[ $# -ge 3 ]]; then
    cp "$3" "$work/capture/la-echo-roads.bin"
    districts=(--echo)
    if [[ $# == 4 ]]; then
        cp "$4" "$work/capture/la-south-roads.bin"
        districts=(--both)
    fi
fi
cp "$root"/src/*.blood "$work/src/"
sed '/^pub fn main(/,/^}/d' "$root/src/main.blood" > "$work/src/main.blood"
sed '/linux: Link/d' "$root/package.blood" > "$work/package.blood"
cp "$root/tools/$probe.blood.in" "$work/src/probe.blood"
cd "$work"
blood build projector.main --release -o la-probe
cd capture
if [[ ${#districts[@]} != 0 ]]; then "$work/la-probe" "${districts[@]}"; else "$work/la-probe"; fi
mv la-road-*.ppm "$out/"
