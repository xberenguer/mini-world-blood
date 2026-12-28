#!/usr/bin/env bash
# Generate reproducible public survey layers in a fresh directory, without
# installing any of the desktop GUI libraries. Requires GNU/Linux and Blood.
set -euo pipefail
root=$(cd -- "$(dirname -- "$0")/.." && pwd -P)
site=$(realpath -- "${1:?Pass the site directory created by web/build.sh}")
[[ "$site" != "$root" && "$site" != "$root/"* && -s "$site/vegas.wasm" ]]
work=$(mktemp -d)
trap 'rm -r -- "$work"' EXIT
mkdir "$work/src"
cp "$root"/src/*.blood "$work/src/"
cp "$root/web/build/survey.blood.in" "$work/src/survey.blood"
sed '/^pub fn main(/,/^}/d' "$root/src/main.blood" > "$work/src/main.blood"
sed -e '/linux: Link/d' "$root/package.blood" > "$work/package.blood"
cd "$work"
blood build projector.main --release -o survey
if [[ -n ${PBF:-} ]]; then
    cp -- "$PBF" nevada-latest.osm.pbf
else
    # The runner can lose the connection before the first HTTP reply.
    # Retry only this public GET and still require the pinned digest.
    curl -fLsS --retry 5 --retry-all-errors --retry-max-time 240 \
        --connect-timeout 15 --max-time 240 -o nevada-latest.osm.pbf \
        https://download.geofabrik.de/north-america/us/nevada-261226.osm.pbf
fi
echo '9c3bddcb5d2fcbc0c648e59301325a34def8986118c1943c26db9afa77ee3c25  nevada-latest.osm.pbf' | sha256sum -c -
./survey
for map in south north valley sun west; do
    gzip -n -9 -c "$map.bin" > "$site/$map.bin.gz"
done
