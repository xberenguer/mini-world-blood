#!/usr/bin/env bash
# Check what visitors actually get. Render only in an isolated public survey.
set -euo pipefail
export LC_ALL=C
root=$(cd -- "$(dirname -- "$0")/.." && pwd -P)
mode=${1:-check}
ff=${FFMPEG:-ffmpeg}
command -v "$ff" >/dev/null || { echo 'FFmpeg required' >&2; exit 1; }
out="$root/docs/gallery"
if [[ $mode == render && $# == 3 ]]; then
    maps=$(cd -- "$2" && pwd -P)
    parent=$(cd -- "$(dirname -- "$3")" && pwd -P)
    [[ "$parent" != "$root" && "$parent" != "$root/"* ]]
    out="$parent/$(basename -- "$3")"
    mkdir -- "$out"
elif [[ $mode != check || $# -gt 1 ]]; then
    echo 'Usage: tools/gallery.sh check | tools/gallery.sh render MAPS NEW_DIRECTORY' >&2
    exit 2
fi
work=$(mktemp -d)
work=$(cd "$work" && pwd -P)
trap 'rm -r -- "$work"' EXIT
mkdir "$work/src" "$work/capture"
cp "$root"/src/*.blood "$work/src/"
sed '/^pub fn main(/,/^}/d' "$root/src/main.blood" > "$work/src/main.blood"
sed '/linux: Link/d' "$root/package.blood" > "$work/package.blood"
cp "$root/web/terrain.blood.in" "$work/src/terrain.blood"
cp "$root/tools/gallery.blood.in" "$work/src/gallery.blood"
cd "$work"
blood build projector.main --release -o gallery
gallery="$work/gallery"
cd "$work/capture"
if [[ $mode == render ]]; then
    # The four registered survey layers from web/maps.sh. No artwork,
    # timetable, stream, personal data or previous capture can be loaded.
    for map in south north valley sun; do
        gzip -dc "$maps/$map.bin.gz" > "$map.bin"
    done
    if command -v sha256sum >/dev/null; then check=(sha256sum -c -)
    else check=(shasum -a 256 -c -); fi
    "${check[@]}" <<'SHA256'
b18a7acfe57b28807954fe38f70a2de6f34a3729fff81b392aefd9f1adb01d6d  north.bin
9b732abd8b2ec3b7478ab7d02cde45d8cf5e1b12ca8a2a3c87f9bebc9e9a44a2  south.bin
003282b90ac741eb8a295d7a079166b67d7ff1bb477d3f609c50e4eed6b24547  sun.bin
f63079960714dfd85b60a93fd40d8768e4d716bfdac4a1794b1a5d963bf806b6  valley.bin
SHA256
fi

# Prefer RGB throughout. Chroma subsampling and dithering can add a third
# color inside an otherwise legal glyph. Check the actual decoded result.
verify() {
    local file=$1 width=$2 height=$3 frames=$4
    [[ -s "$file" && ! -L "$file" ]]
    "$ff" -nostdin -loglevel error -xerror -y -i "$file" -map 0:v:0 -fps_mode passthrough \
        -pix_fmt rgba -c:v pam -f image2pipe decoded.pam
    "$gallery" --verify "$width" "$height" "$frames"
    rm decoded.pam
}

encode() {
    local name=$1 width=$2 height=$3 frames=$4 fps=$5 poster=$6
    "$ff" -nostdin -loglevel error -xerror -y -i "frame-$poster.ppm" -frames:v 1 \
        -c:v libwebp -lossless 1 -pix_fmt bgra "$out/$name.webp"
    verify "$out/$name.webp" "$width" "$height" 1
    if (( frames > 1 )); then
        "$ff" -nostdin -loglevel error -xerror -y -framerate "$fps" -i frame-%d.ppm \
            -filter_complex '[0:v]split[video][colors];[colors]palettegen=stats_mode=full[palette];[video][palette]paletteuse=dither=none' \
            -frames:v "$frames" -loop 0 "$out/$name.gif"
        verify "$out/$name.gif" "$width" "$height" "$frames"
    fi
}

# name, epoch ms, pan x/y, first column/row, width/height in cells,
# frame count, simulation step in ms, playback fps, still frame index.
while read -r name ms x y col row cols rows frames step fps poster; do
    echo "$name"
    width=$((5*cols))
    height=$((7*rows))
    echo "$name.webp" >> expected
    if (( frames > 1 )); then echo "$name.gif" >> expected; fi
    if [[ $mode == render ]]; then
        "$gallery" --take "$ms" "$x" "$y" "$col" "$row" "$cols" "$rows" "$frames" "$step"
        encode "$name" "$width" "$height" "$frames" "$fps" "$poster"
        rm frame-*.ppm
    else
        verify "$out/$name.webp" "$width" "$height" 1
        if (( frames > 1 )); then verify "$out/$name.gif" "$width" "$height" "$frames"; fi
    fi
done <<'SHOTS'
airfield 1798315267000 4000 500 49 21 449 189 1 100 10 0
assistance 1798084195000 2097 1992 204 96 92 39 64 100 10 0
bellagio 1798437795200 0 0 306 142 68 29 72 80 12 0
boulevard 1798435882000 0 0 270 115 138 58 76 100 10 0
concert 1823141400000 1360 1060 98 115 245 103 1 100 10 0
downtown 1798437611652 -1540 -3212 106 48 238 100 1 100 10 0
fremont 1798437611652 -1540 -3212 191 93 138 58 66 100 10 0
gameday 1798405500000 1360 1060 98 115 245 103 1 100 10 0
high-roller 1798437724000 0 0 292 76 92 39 68 100 10 0
landing 1798402811600 2682 1533 211 97 92 39 80 135 12 40
luxor 1798437600000 1540 920 108 11 216 154 1 100 10 0
plaza 1798790456600 -1540 -3212 168 87 92 39 75 80 12 20
rink 1798428600000 -368 -1243 210 97 92 39 65 100 10 0
rio 1798437930000 0 0 104 176 92 39 64 100 10 0
south-strip 1798435882000 1000 600 18 8 479 201 1 100 10 0
strip 1798437724000 0 0 165 21 320 154 1 100 10 0
summer 1782070200000 -368 -1243 154 76 204 86 1 100 10 0
traffic 1798942500000 1740 1408 0 34 238 100 1 100 10 0
vegas 1798437724000 0 0 0 1 512 236 1 100 10 0
winter 1798428600000 -368 -1243 154 76 204 86 1 100 10 0
SHOTS
# Also reject unregistered images, including new files with other extensions.
shopt -s dotglob nullglob
files=("$out"/*)
printf '%s\n' "${files[@]##*/}" | sort > actual
sort expected | diff -u - actual
echo "Verified ${#files[@]} ASCII gallery files."
