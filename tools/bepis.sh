#!/usr/bin/env bash
# Materialise just the reviewed public drawings. No local recordings
# or private LED packs are input to this operation.
set -euo pipefail
if [[ $# -lt 2 || $# -gt 3 || ( $1 != native && $1 != site ) ]]; then
    echo "Usage: tools/bepis.sh native|site EXISTING_DIRECTORY [bepis.txt.gz]" >&2
    exit 2
fi
tag=bepis-ascii-v1
raw=28447f056dbf923b2c143edb517fa49c70374a7c50db36a17fe45a1319ec6587
packed=27a11ae576e9ed6e916532aac09da419adf670c4108d3fdd23405d77889fb2d9
if ! command -v sha256sum >/dev/null; then
    sha256sum() { shasum -a 256 "$@"; }
fi
dest=$(cd -- "$2" && pwd -P)
name=bepis.txt
if [[ $1 == site ]]; then name=bepis.txt.gz; fi
if [[ -e "$dest/$name" || -L "$dest/$name" ]]; then
    echo "Refusing to overwrite $dest/$name" >&2
    exit 1
fi
work=$(mktemp -d "$dest/.bepis.XXXXXXXX")
trap 'rm -rf -- "$work"' EXIT
if [[ $# == 3 ]]; then
    [[ -f $3 && ! -L $3 && $(wc -c < "$3") -eq 2734520 ]]
    cp -- "$3" "$work/bepis.txt.gz"
else
    url="https://github.com/xberenguer/mini-world-blood/releases/download/$tag/bepis.txt.gz"
    curl -q -fsSL --proto '=https' --proto-redir '=https' --retry 3 --max-time 90 \
        --max-filesize 2734520 "$url" -o "$work/bepis.txt.gz"
fi
cd "$work"
[[ $(wc -c < bepis.txt.gz) -eq 2734520 ]]
echo "$packed  bepis.txt.gz" | sha256sum -c -
gzip -dc bepis.txt.gz | head -c 10205967 > bepis.txt
[[ $(wc -c < bepis.txt) -eq 10205966 ]]
echo "$raw  bepis.txt" | sha256sum -c -
chmod 644 "$name"
# Work beside the target. Publishing with a hard link is atomic and
# refuses replacement even if another installer raced the checks.
ln "$name" "$dest/$name"
