#!/usr/bin/env bash
# Publish only this registered Strip pair and the RTC schedule that the
# existing importer recognizes. Do not scan the checkout for local files.
set -euo pipefail
root=$(cd -- "$(dirname -- "$0")/.." && pwd -P)
site=$(cd -- "${1:?Pass the prepared site directory}" && pwd -P)
source_layer=${2:?Pass the verified strip.bin.gz from web/illustration.sh}
[[ "$site" != "$root" && "$site" != "$root/"* && -f "$source_layer" && ! -L "$source_layer" ]]
for file in index.html worker.js; do [[ -f "$site/$file" && ! -L "$site/$file" ]]; done
for file in strip.bin.gz deuce.json; do [[ ! -e "$site/$file" && ! -L "$site/$file" ]]; done
grep -q '<html lang="en">' "$site/index.html"
grep -q 'strip.bin.gz' "$site/worker.js"
work=$(mktemp -d)
trap 'rm -r -- "$work"' EXIT
gzip -dc -- "$source_layer" | sha256sum | grep -Fx '7da84bb022b871ec34c122495a11ea7492b2ff4504a0c0ddf4a54fb297486ca3  -'
if [[ -n ${RTC_ARCHIVE:-} ]]; then
    cp -- "$RTC_ARCHIVE" "$work/google_transit.zip"
else
    curl -fsSL --retry 3 --max-time 120 --max-filesize 16000000 \
        https://developer.rtcsnv.com/transitData/google_transit.zip -o "$work/google_transit.zip"
fi
python3 "$root/tools/make_deuce.py" "$work/google_transit.zip" "$work/deuce.json"
cp -- "$source_layer" "$site/strip.bin.gz"
cp -- "$work/deuce.json" "$site/deuce.json"
sed 's/<html lang="en">/<html lang="en" data-edition="city1">/' "$site/index.html" > "$work/index.html"
mv -- "$work/index.html" "$site/index.html"
