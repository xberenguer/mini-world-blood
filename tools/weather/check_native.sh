#!/usr/bin/env bash
# Explicit network opt-in. This is never run by the offline test suite.
set -euo pipefail
root=$(cd "$(dirname "$0")/../.." && pwd)
work=$(mktemp -d)
trap 'rm -r -- "$work"' EXIT
mkdir "$work/src"
cp "$root"/src/*.blood "$work/src/"
cp "$root/package.blood" "$work/"
sed '/^pub fn main()/,/^}/d' "$root/src/main.blood" > "$work/src/main.blood"
cp "$root/tools/weather/native_probe.blood.in" "$work/src/native_probe.blood"
(cd "$work" && blood build projector.main --release -o verify)
"$work/verify"
