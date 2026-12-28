#!/usr/bin/env bash
# Optional web edition, built outside the checkout on Linux ARM64.
# Only the approved City 1 plate and its margins are delivered.
set -euo pipefail
root=$(cd -- "$(dirname -- "$0")/.." && pwd -P)
out=$(cd -- "${1:?Pass a new empty directory outside the checkout}" && pwd -P)
[[ "$out" != "$root" && "$out" != "$root/"* && -z "$(ls -A "$out")" ]]
work=$(mktemp -d)
trap 'rm -r -- "$work"' EXIT
mkdir "$work/src"
cp "$root"/src/*.blood "$work/src/"
cp "$root/web/build/illustration.blood.in" "$work/src/atlas.blood"
sed '/^pub fn main(/,/^}/d' "$root/src/main.blood" > "$work/src/main.blood"
# The headless crop uses the native GDK decoder and texture reader only.
sed 's/linux: Link .*/linux: Link { libs: ["gdk_pixbuf-2.0","gtk-4","gobject-2.0","glib-2.0"] }/' \
    "$root/package.blood" > "$work/package.blood"
cd "$work"
blood build projector.main --release -o atlas
if [[ -n ${CITY_SOURCE:-} ]]; then
    cp -- "$CITY_SOURCE" strip-8k.jpg
else
    curl -fsSL --retry 3 --max-time 120 --max-filesize 19143965 \
        https://tiles.themini.world/wallpapers/loc_las_vegas_1_desktop.jpg -o strip-8k.jpg
fi
echo '5ea98b10f2cb929f29b64e6ff26c3ab922b03823b8b10e3575b7f25b8bea18a1  strip-8k.jpg' | sha256sum -c -
./atlas
echo '7da84bb022b871ec34c122495a11ea7492b2ff4504a0c0ddf4a54fb297486ca3  strip.bin' | sha256sum -c -
gzip -n -9 -c strip.bin > "$out/strip.bin.gz"
