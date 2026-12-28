#!/usr/bin/env bash
# Generate reproducible public survey layers in a fresh directory, without
# installing any of the desktop GUI libraries. Requires GNU/Linux and Blood.
set -euo pipefail
root=$(cd -- "$(dirname -- "$0")/.." && pwd -P)
site=$(realpath -- "${1:?Pass the site directory created by web/build.sh}")
[[ "$site" != "$root" && "$site" != "$root/"* && -s "$site/vegas.wasm" && ! -L "$site/vegas.wasm" ]]
maps=(south north valley sun west summerlin)
case ${DISTRICT-0} in
    0) builder=survey
       [[ -z ${DISTRICT_INPUTS+x} ]] || { echo 'DISTRICT_INPUTS requires DISTRICT=1' >&2; exit 1; } ;;
    1) builder=district
       [[ -f "$site/index.html" && ! -L "$site/index.html" ]]
       grep -Fq '<!-- district-credit -->' "$site/index.html" || {
           echo 'Build a fresh viewer with web/build.sh before adding district maps.' >&2
           exit 1
       } ;;
    *) echo 'Use DISTRICT=1 for the registered district or omit it for ordinary maps.' >&2; exit 1 ;;
esac
# Reserve the optional name even on a survey-only build.
[[ ! -e "$site/northcast.bin" && ! -L "$site/northcast.bin" ]]
for map in "${maps[@]}" northcast; do
    [[ ! -e "$site/$map.bin.gz" && ! -L "$site/$map.bin.gz" ]] || {
        echo 'Choose a new site directory to prevent mixed map sets.' >&2
        exit 1
    }
done
work=$(mktemp -d)
trap 'rm -r -- "$work"' EXIT
if [[ ${PUBLISHED_DISTRICT:-0} == 1 ]]; then
    [[ $builder == district ]] || { echo 'PUBLISHED_DISTRICT requires DISTRICT=1' >&2; exit 1; }
    cd "$work"
    python3 -I "$root/web/build/district.py"
else
    [[ ${PUBLISHED_DISTRICT:-0} == 0 ]] || { echo 'Invalid PUBLISHED_DISTRICT value' >&2; exit 1; }
    mkdir "$work/src"
    cp "$root"/src/*.blood "$work/src/"
    cp "$root/web/build/$builder.blood.in" "$work/src/survey.blood"
    sed '/^pub fn main(/,/^}/d' "$root/src/main.blood" > "$work/src/main.blood"
    sed -e '/linux: Link/d' "$root/package.blood" > "$work/package.blood"
    cd "$work"
    if [[ $builder == district ]]; then
        python3 -I "$root/web/build/district.py"
    elif [[ -n ${PBF:-} ]]; then
        cp -- "$PBF" nevada-latest.osm.pbf
    else
        # The runner can lose the connection before the first HTTP reply.
        # Retry only this public GET and still require the pinned digest.
        curl -fLsS --retry 5 --retry-all-errors --retry-max-time 240 \
            --connect-timeout 15 --max-time 240 -o nevada-latest.osm.pbf \
            https://download.geofabrik.de/north-america/us/nevada-261226.osm.pbf
    fi
    echo '9c3bddcb5d2fcbc0c648e59301325a34def8986118c1943c26db9afa77ee3c25  nevada-latest.osm.pbf' | sha256sum -c -
    blood build projector.main --release -o survey
    ./survey
    # Check the complete survey, including the paired v2 western sheets.
    # No local desktop map is used by this build.
    sha256sum -c "$root/web/build/$builder.sha256"
fi
if [[ $builder == district ]]; then
    # Only the current district bake can supply this optional companion.
    # Pin the uncompressed bytes after all six mandatory maps have passed.
    if [[ -e northcast.bin || -L northcast.bin ]]; then
        [[ -f northcast.bin && ! -L northcast.bin && $(stat -c %s northcast.bin) == 5716 ]]
        echo '1b5d9b4160038afca32e282eadde7c2621b29d097f2385f28327408fede223b0  northcast.bin' | sha256sum -c -
        maps+=(northcast)
    fi
    sed '/<!-- district-credit -->/c\          District outlines © <a href="https://github.com/microsoft/USBuildingFootprints" target="_blank" rel="noopener noreferrer">Microsoft</a> (ODbL 1.0), checked against USDA NAIP 2024.' "$site/index.html" > index.html
fi
for map in "${maps[@]}"; do
    if [[ ${PUBLISHED_DISTRICT:-0} != 1 ]]; then
        gzip -n -9 -c "$map.bin" > "$map.bin.gz"
    fi
    gzip -dc "$map.bin.gz" | cmp - "$map.bin"
done
for map in "${maps[@]}"; do mv -- "$map.bin.gz" "$site/"; done
if [[ $builder == district ]]; then mv -- index.html "$site/"; fi
