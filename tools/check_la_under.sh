#!/usr/bin/env bash
# Read installed source and release files, build a
# disposable headless executable beside this script. No app entry point.
set -euo pipefail
umask 077
here=$(cd -- "$(dirname -- "$0")" && pwd -P)
root=$(cd -- "$here/.." && pwd -P)
wide=${1:?Supply a release directory containing LA street and regional road data}
wide=$(cd -- "$wide" && pwd -P)
dir=$(mktemp -d "${TMPDIR:-/tmp}/la-under.XXXXXXXX")
trap 'rm -rf -- "$dir"' EXIT
mkdir "$dir/src" "$dir/tmp"
cp "$root"/src/*.blood "$dir/src/"
sed '/^pub fn main(/,/^}/d' "$root/src/main.blood" > "$dir/src/main.blood"
sed '/linux: Link/d' "$root/package.blood" > "$dir/package.blood"
case ${2:-under} in
    under) probe=la_under_probe ;;
    week) probe=la_street_probe ;;
    *) echo 'Choose under or week' >&2; exit 1 ;;
esac
cp "$here/$probe.blood.in" "$dir/src/wilcox_under.blood"
export TMPDIR="$dir/tmp"
(cd "$dir" && blood build projector.main --release -o wilcox-under)
(cd "$wide" && "$dir/wilcox-under")
