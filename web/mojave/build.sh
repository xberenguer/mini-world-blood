#!/usr/bin/env bash
# Run at the repository root, with the same toolchain as web/build.sh.
# No terrain samples, network requests or local media are part of this build.
set -euo pipefail
out=${1:?Supply the path of a new WebAssembly file}
test "$#" = 1 && test ! -e "$out" && test ! -L "$out"
work=$(mktemp -d)
trap 'rm -r -- "$work"' EXIT
mkdir "$work/src"
cp src/*.blood "$work/src/"
cp web/mojave/bridge.blood.in "$work/src/atlasbridge.blood"
sed -e 's/entry: "projector.main"/entry: "projector.regional"/' \
    -e 's/symbols: \[/common: Link { ld_flags: ["--allow-undefined", "--export-memory"] }\n        symbols: ["mojave_web_*",/' \
    package.blood > "$work/package.blood"
(
    cd -- "$work"
    blood build projector.regional --target wasm32-unknown-unknown --emit cdylib --release -o regional.raw.wasm
    wasm-opt regional.raw.wasm --detect-features --enable-simd --enable-bulk-memory \
        --enable-mutable-globals --enable-sign-ext --enable-nontrapping-float-to-int \
        --asyncify --pass-arg=asyncify-imports@env.mojave_web_step \
        --strip-debug --strip-producers --print-boundary -o atlas.wasm > boundary.json
    imports=$(awk -F'"' '
        $2 == "exports" {exit}
        $2 == "module"  {module = $4}
        $2 == "base"    {name = $4}
        $2 == "kind"    {print module "." name ":" $4}
    ' boundary.json | LC_ALL=C sort)
    expected=$(printf 'env.mojave_web_%s:func\n' present read section step)
    if [[ $imports != "$expected" ]]; then
        echo "Unexpected browser imports: $imports" >&2
        exit 1
    fi
)
cp -n "$work/atlas.wasm" "$out"
