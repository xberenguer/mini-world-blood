#!/usr/bin/env bash
# Local-only native / browser parity. With no arguments the HDF5 samples
# are synthetic. Optionally pass directories containing the pinned copies
# of the OR_ABI-L2-ACMC files in tools/weather/mojave_events.txt.
set -euo pipefail
work=$(mktemp -d)
trap 'rm -r -- "$work"' EXIT
mkdir "$work/src"
cp src/noaagoes*.blood "$work/src/"
# Pull the unmodified inverse UTM helper without linking a desktop host.
sed -n '1p; /^fn mojave_basis(/,/^}/p' src/mojavesun.blood > "$work/src/basis.blood"
cp tests/noaagoes.blood.in "$work/src/main.blood"
cat > "$work/package.blood" <<'BLOOD'
Package {
    name: "projector"
    entry: "projector.main"
}
BLOOD
(
    cd "$work"
    blood --db "$PWD/db" test --release --guard -k 'NOAA GOES'
    blood --db "$PWD/db" build --release -o "$PWD/verify"
)
node tests/noaagoes.cjs "$work/verify" "$@"
