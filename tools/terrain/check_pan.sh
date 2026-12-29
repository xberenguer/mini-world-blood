#!/usr/bin/env bash
# Offline check of the six prepared region files. No art or desktop needed.
set -euo pipefail
if [[ $# != 1 && ( $# != 2 || ( ${2:-} != --homes && ${2:-} != --infill ) ) ]]; then
    echo "Usage: $0 REGIONAL_DIRECTORY [--homes|--infill]" >&2
    exit 2
fi
root=$(cd -- "$(dirname -- "$0")/../.." && pwd -P)
maps=$(cd -- "$1" && pwd -P)
for layer in ridge season mountain-roads mountain-streets basin lots; do
    if [[ ! -s "$maps/$layer.bin" || ! -f "$maps/$layer.bin" || -L "$maps/$layer.bin" ]]; then
        echo "Need a regular $layer.bin in the regional directory" >&2
        exit 2
    fi
done
umask 077
work=$(mktemp -d "${TMPDIR:-/tmp}/mini-world-pan.XXXXXXXX")
trap 'rm -r -- "$work"' EXIT
work=$(cd -- "$work" && pwd -P)
mkdir "$work/src"
cp "$root"/src/*.blood "$work/src/"
# Use the same isolated main replacement as the offline gallery.
sed '/^pub fn main(/,/^}/d' "$root/src/main.blood" > "$work/src/main.blood"
sed '/linux: Link/d' "$root/package.blood" > "$work/package.blood"
cp "$root/tools/terrain/pan_check.blood.in" "$work/src/pan_check.blood"
(cd "$work" && blood build projector.main --release -o pan-check)
shift
(cd "$maps" && "$work/pan-check" "$@")
