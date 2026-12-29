#!/usr/bin/env bash
# Supply one or more pairs of downloaded PrecipRate files and independently
# prepared single-scan MWX1 references. Never use live data in unit tests.
set -euo pipefail
if (( $# == 0 || $# % 2 )); then
    echo "usage: $0 PrecipRate.grib2.gz reference.bin [other.gz other.bin ...]" >&2
    exit 1
fi
root=$(cd "$(dirname "$0")/../.." && pwd)
work=$(mktemp -d)
trap 'rm -r -- "$work"' EXIT
mkdir "$work/src"
cp "$root"/src/*.blood "$work/src/"
cp "$root/package.blood" "$work/"
sed '/^pub fn main()/,/^}/d' "$root/src/main.blood" > "$work/src/main.blood"
cp "$root/tools/weather/mrms_probe.blood.in" "$work/src/mrms_probe.blood"
(cd "$work" && blood build projector.main --release -o verify)
"$work/verify" "$@"
