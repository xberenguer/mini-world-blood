#!/usr/bin/env bash
# Linux. Requires Blood, Clang, wasm-ld and Binaryen's wasm-opt on PATH.
# This step builds the program and its host only. Stage public maps separately.
set -euo pipefail

fail() { printf '%s\n' "$*" >&2; exit 1; }
[[ $# == 1 && -n $1 ]] || fail "Usage: $0 OUTPUT_DIRECTORY"
root=$(cd -- "$(dirname -- "$0")/.." && pwd -P)
out=$(realpath -m -- "$1")
[[ $out != "$root" && $out != "$root/"* ]] || fail "Choose an output directory outside the repository."
if [[ -e $out ]]; then
    [[ -d $out ]] || fail "The output path is a file."
    shopt -s nullglob dotglob
    entries=("$out"/*)
    (( ${#entries[@]} == 0 )) || fail "Choose a new or empty output directory."
    shopt -u nullglob dotglob
fi

cd -- "$root"
assets=(index.html view.css view.js worker.js)
for file in bridge.blood.in terrain.blood.in mountains.blood.in "${assets[@]}"; do
    [[ -s web/$file && ! -L web/$file ]] || fail "Missing or linked web/$file"
done
# Shared decoder and projection are source dependencies. The optional
# northcast.bin.gz is supplied separately from this program build.
for file in northcast.blood northcastlight.blood; do
    [[ -s src/$file && ! -L src/$file ]] || fail "Missing or linked src/$file"
done
for tool in blood clang wasm-ld wasm-opt; do
    command -v "$tool" >/dev/null || fail "Missing $tool on PATH"
done

parent=$(dirname -- "$out")
mkdir -p -- "$parent"
work=$(mktemp -d -- "$parent/.vegas-build.XXXXXXXX")
trap 'rm -rf -- "$work"' EXIT
mkdir "$work/src" "$work/site"
cp src/*.blood "$work/src/"
# Blood discovers every .blood file below the desktop package root.
# Give the browser modules their compiler suffix only in this workspace.
for name in bridge terrain mountains; do
    cp "web/$name.blood.in" "$work/src/$name.blood"
done
for file in "${assets[@]}"; do cp "web/$file" "$work/site/$file"; done

# Build in isolation. Preserve the desktop package and native declarations.
sed -e 's/entry: "projector.main"/entry: "projector.browser"/' \
    -e 's/symbols: \[/common: Link { ld_flags: ["--allow-undefined", "--export-memory"] }\n        symbols: ["vegas_web_*",/' \
    package.blood > "$work/package.blood"
(
    cd -- "$work"
    blood build projector.browser --target wasm32-unknown-unknown --emit cdylib --release -o vegas.raw.wasm
    # Asyncify adds temporary locals. Reuse slots with disjoint lifetimes
    # so the first frame fits a small browser worker call stack.
    wasm-opt vegas.raw.wasm --detect-features --enable-simd --enable-bulk-memory \
        --enable-mutable-globals --enable-sign-ext --enable-nontrapping-float-to-int \
        --asyncify --pass-arg=asyncify-imports@env.vegas_web_next \
        --coalesce-locals \
        --strip-debug --strip-producers --print-boundary -o site/vegas.wasm > boundary.json
    # The linker accepts unresolved references for browser callbacks.
    # Check the resulting interface before anything reaches the site.
    imports=$(awk -F'"' '
        $2 == "exports" {exit}
        $2 == "module"  {module = $4}
        $2 == "base"    {name = $4}
        $2 == "kind"    {print module "." name ":" $4}
    ' boundary.json | LC_ALL=C sort)
    expected=$(printf 'env.vegas_web_%s:func\n' data next plates present)
    [[ $imports == "$expected" ]] || fail "Unexpected WebAssembly imports: $imports"
)
mv -T -- "$work/site" "$out"
