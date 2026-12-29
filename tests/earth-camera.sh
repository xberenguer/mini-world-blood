#!/usr/bin/env bash
# Exercise the browser-only camera functions against the shared native rays.
# As with web/earth/build.sh, run at the root of the source checkout.
set -euo pipefail
work=$(mktemp -d)
trap 'rm -r -- "$work"' EXIT
mkdir "$work/src"
cp src/*.blood "$work/src/"
cp web/earth/bridge.blood.in "$work/src/atlasbridge.blood"
cp tests/earth-camera.blood.in "$work/src/webtests.blood"
sed 's/symbols: \[/symbols: ["earth_web_*",/' package.blood > "$work/package.blood"
cd -- "$work"
blood --db "$PWD/db" test --release --guard -k 'Earth web'
