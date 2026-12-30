#!/bin/bash
set -eu
if [[ $# != 3 ]]; then
    echo "usage: $0 DRIVE_DIRECTORY opposite.bin mountain-traffic.bin" >&2
    exit 2
fi
root=$(cd -- "$(dirname -- "$0")/.." && pwd -P)
work=$(mktemp -d "${TMPDIR:-/tmp}/atlas-opposite.XXXXXXXX")
work=$(cd -- "$work" && pwd -P)
trap 'rm -r -- "$work"' EXIT
mkdir "$work/src"
cp "$1"/i15-{route,return,streets}.bin "$work/"
cp "$2" "$work/opposite.bin"
cp "$3" "$work/mountain-traffic.bin"
cp "$root/package.blood" "$work/"
cp "$root"/src/*.blood "$work/src/"
sed '/^pub fn main()/,/^}/d' "$root/src/main.blood" > "$work/src/main.blood"
# Run the Devore, rig and crossing proofs in the same build as the Jean check.
sed 's/^pub fn main()/fn opposite_rig_proof()/' "$root/tools/atlas_rig_probe.blood.in" > "$work/src/atlas_rig_probe.blood"
sed 's/^pub fn main()/fn opposite_crossing_proof()/' "$root/tools/atlas_crossings_probe.blood.in" > "$work/src/atlas_crossings_probe.blood"
sed 's/^pub fn main()/fn opposite_devore_proof()/' "$root/tools/atlas_devore_probe.blood.in" > "$work/src/atlas_devore_probe.blood"
cp "$root/tools/atlas_opposite_probe.blood.in" "$work/src/atlas_opposite_probe.blood"
cd "$work"
blood --db "$work/database" build projector.main --release -o opposite-check
./opposite-check

# Missing or corrupt opposition must fail the real Jean check too.
rejected_by_jean() {
    local rc=0
    ./opposite-check || rc=$?
    if [[ $rc != 1 ]]; then
        echo "expected Jean rejection, got $rc" >&2
        exit 1
    fi
}
mv opposite.bin accepted.bin
rejected_by_jean
# Corrupt the magic on a scratch copy only.
{ printf '\000'; tail -c +2 accepted.bin; } > opposite.bin
rejected_by_jean
echo "Jean rejected missing and corrupt opposite.bin" >&2
