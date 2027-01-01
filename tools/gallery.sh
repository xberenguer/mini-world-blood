#!/usr/bin/env bash
# Render the public survey archive or the Pages edition in a clean room.
# Only hashed public site inputs are permitted, including in site mode.
set -euo pipefail
export LC_ALL=C
root=$(cd -- "$(dirname -- "$0")/.." && pwd -P)
mode=${1:-check}
ff=${FFMPEG:-ffmpeg}
readme_only=0
updated=0
regional_only=0
fremont_only=0
life_only=0
la_only=0
la_ground=0
la_arrivals=0
atlas_only=0
album_la=0
primary_only=0
primary_compare=0
eclipse_only=0
earth_detail=0
drive_only=0
devore_only=0
weather_only=0
vegas_weather=0
gauge=0
valley_weather=0
bcn_only=0
mojave_only=0
mojave_paths=0
mojave_ground=''
fine_maps=''
wide_maps=''
network=''
corridor=''
extent=''
ten_sections=''
if [[ $mode == render && $# == 5 && $2 == --mojave-ten ]]; then
    mojave_only=1
    mojave_ground=ten
    corridor=$(cd -- "$3" && pwd -P)
    extent="$corridor"
    wide_maps="$corridor"
    ten_sections=$(cd -- "$4" && pwd -P)
    set -- render "$3" "$5"
elif [[ $mode == render && $# == 6 && $2 == --mojave-wide ]]; then
    mojave_only=1
    mojave_ground=${2#--mojave-}
    corridor=$(cd -- "$4" && pwd -P)
    extent=$(cd -- "$5" && pwd -P)
    wide_maps="$extent"
    set -- render "$3" "$6"
elif [[ $mode == render && $# == 7 && $2 == --mojave-fine ]]; then
    mojave_only=1
    mojave_ground=${2#--mojave-}
    corridor=$(cd -- "$4" && pwd -P)
    extent=$(cd -- "$5" && pwd -P)
    fine_maps=$(cd -- "$6" && pwd -P)
    set -- render "$3" "$7"
elif [[ $mode == render && $# == 6 && ( $2 == --mojave-ground || $2 == --mojave-middle ) ]]; then
    mojave_only=1
    mojave_ground=${2#--mojave-}
    corridor=$(cd -- "$4" && pwd -P)
    extent=$(cd -- "$5" && pwd -P)
    set -- render "$3" "$6"
elif [[ $mode == render && $# == 6 && $2 == --mojave ]]; then
    mojave_only=1
    corridor=$(cd -- "$4" && pwd -P)
    extent=$(cd -- "$5" && pwd -P)
    set -- render "$3" "$6"
elif [[ $mode == render && $# == 5 && $2 == --mojave-paths ]]; then
    mojave_only=1
    mojave_paths=1
    network=$(cd -- "$4" && pwd -P)
    set -- render "$3" "$5"
elif [[ $mode == check && $# == 2 && $2 == --mojave ]]; then
    mojave_only=1
    set -- check
fi
if [[ $mode == render && $# == 5 && ( $2 == --vegas-gauge || $2 == --vegas-valley ) ]]; then
    vegas_weather=1
    if [[ $2 == --vegas-gauge ]]; then gauge=1; else valley_weather=1; fi
    numbers=$(cd -- "$4" && pwd -P)
    set -- render "$3" "$5"
fi
if [[ $mode == render && $# == 4 && $2 == --vegas-weather ]]; then
    vegas_weather=1
    set -- render "$3" "$4"
fi
if [[ $mode == render && $# == 4 && $2 == --weather ]]; then
    weather_only=1
    set -- render "$3" "$4"
fi
if [[ $mode == render && $# == 4 && $2 == --drive ]]; then
    drive_only=1
    set -- render "$3" "$4"
fi
if [[ $mode == render && $# == 4 && $2 == --devore ]]; then
    devore_only=1
    set -- render "$3" "$4"
elif [[ $mode == check && $# == 2 && $2 == --devore ]]; then
    devore_only=1
    set -- check
elif [[ $mode == render && $# == 4 && $2 == --barcelona ]]; then
    bcn_only=1
    set -- render "$3" "$4"
elif [[ $mode == check && $# == 2 && $2 == --barcelona ]]; then
    bcn_only=1
    set -- check
fi
if [[ $mode == render && $# == 4 && $2 == --earth-detail ]]; then
    earth_detail=1
    set -- render "$3" "$4"
elif [[ $mode == check && $# == 2 && $2 == --earth-detail ]]; then
    earth_detail=1
    set -- check
fi
if [[ $mode == render && $# == 4 && $2 == --eclipse ]]; then
    eclipse_only=1
    set -- render "$3" "$4"
elif [[ $mode == check && $# == 2 && $2 == --eclipse ]]; then
    eclipse_only=1
    set -- check
fi
if [[ $mode == render && $# == 4 && ( $2 == --vegas-primary || $2 == --vegas-primary-compare ) ]]; then
    primary_only=1
    if [[ $2 == --vegas-primary-compare ]]; then primary_compare=1; fi
    set -- render "$3" "$4"
fi
if [[ $mode == render && $# == 5 && $2 == --atlas-ten ]]; then
    atlas_only=1
    ten_sections=$(cd -- "$4" && pwd -P)
    set -- render "$3" "$5"
elif [[ $mode == render && $# == 4 && $2 == --readme-la ]]; then
    atlas_only=1
    album_la=1
    set -- render "$3" "$4"
elif [[ $mode == render && $# == 4 && $2 == --atlas ]]; then
    atlas_only=1
    set -- render "$3" "$4"
elif [[ $mode == check && $# == 2 && $2 == --atlas ]]; then
    atlas_only=1
    set -- check
fi
if [[ $mode == render && $# == 4 && $2 == --la-ground ]]; then
    la_ground=1
    set -- render --la "$3" "$4"
fi
if [[ $mode == render && $# == 4 && $2 == --la-arrivals ]]; then
    la_arrivals=1
    set -- render --la "$3" "$4"
fi
if [[ $mode == render && $# == 4 && $2 == --la ]]; then
    la_only=1
    set -- render "$3" "$4"
fi
if [[ $mode == render && $# == 4 && $2 == --fremont ]]; then
    fremont_only=1
    set -- render "$3" "$4"
fi
if [[ $mode == render && $# == 4 && $2 == --life ]]; then
    life_only=1
    set -- render "$3" "$4"
elif [[ $mode == check && $# == 2 && $2 == --life ]]; then
    life_only=1
    set -- check
fi
if [[ $mode == render && $# == 4 && $2 == --readme-update ]]; then
    updated=1
    set -- render --readme "$3" "$4"
fi
if [[ $mode == render && $# == 4 && $2 == --readme ]]; then
    readme_only=1
    set -- render "$3" "$4"
elif [[ $mode == check && $# == 2 && $2 == --readme ]]; then
    readme_only=1
    set -- check
fi
regional_option=--regional
if [[ $mode == regional ]]; then regional_only=1; mode=site; fi
if [[ $mode != survey ]]; then
    command -v "$ff" >/dev/null || { echo 'FFmpeg required' >&2; exit 1; }
fi
out="$root/docs/gallery"
if [[ $mode == survey && $# == 2 ]]; then
    maps=$(cd -- "$2" && pwd -P)
elif [[ ( $mode == render || $mode == site ) && $# == 3 ]]; then
    maps=$(cd -- "$2" && pwd -P)
    parent=$(cd -- "$(dirname -- "$3")" && pwd -P)
    [[ "$parent" != "$root" && "$parent" != "$root/"* ]]
    out="$parent/$(basename -- "$3")"
    mkdir -- "$out"
elif [[ $mode != check || $# -gt 1 ]]; then
    echo 'Usage: tools/gallery.sh check [--readme|--life|--atlas|--mojave|--eclipse|--earth-detail|--barcelona|--devore] | tools/gallery.sh render [--readme|--readme-update|--readme-la|--life|--fremont] MAPS NEW_DIRECTORY | tools/gallery.sh render --atlas-ten MAPS SECTIONS NEW_DIRECTORY | tools/gallery.sh render --barcelona MAPS NEW_DIRECTORY | tools/gallery.sh survey MAPS | tools/gallery.sh render --mojave BASE MJR1 MJR2 NEW_DIRECTORY | tools/gallery.sh render --mojave-ground BASE MJR2 MJM1 NEW_DIRECTORY | tools/gallery.sh render --mojave-middle BASE MJR2 MJM1 NEW_DIRECTORY | tools/gallery.sh render --mojave-fine BASE MJR2 MJM1 MJF1 NEW_DIRECTORY | tools/gallery.sh render --mojave-wide BASE MJR2 MATERIALS NEW_DIRECTORY | tools/gallery.sh render --mojave-ten MAPS SECTIONS NEW_DIRECTORY | tools/gallery.sh render --mojave-paths BASE NETWORK NEW_DIRECTORY | tools/gallery.sh render [--la|--la-arrivals|--la-ground|--atlas|--vegas-primary|--vegas-primary-compare|--eclipse|--earth-detail|--drive|--devore|--weather|--vegas-weather] MAPS NEW_DIRECTORY | tools/gallery.sh render (--vegas-gauge|--vegas-valley) SITE NUMBERS NEW_DIRECTORY | tools/gallery.sh site|regional SITE NEW_DIRECTORY' >&2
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
if (( bcn_only )) && [[ $mode == render ]]; then
    sed '/if args\[0\]=="--verify"/i\
        if args[0]=="--barcelona-view" {return bcn_proof(args)}
' "$root/tools/gallery.blood.in" > "$work/src/gallery.blood"
elif (( earth_detail )); then
    sed '/^pub fn main(/,$d' "$root/tools/gallery.blood.in" > "$work/src/gallery.blood"
    cp "$root/tools/gallerydetail.blood.in" "$work/src/gallerydetail.blood"
elif (( mojave_only )) && [[ $mode == render ]]; then
    # Use the native full-frame command and its printable-grid check verbatim.
    sed '/if args\[0\]=="--verify"/i\
        if args[0]=="--mojave-view" {return mojave_proof(args)}
' "$root/tools/gallery.blood.in" > "$work/src/gallery.blood"
elif (( eclipse_only )); then
    sed '/^pub fn main(/,$d' "$root/tools/gallery.blood.in" > "$work/src/gallery.blood"
    cp "$root/tools/galleryeclipse.blood.in" "$work/src/galleryeclipse.blood"
elif (( primary_only )); then
    cp "$root/tools/galleryprimary.blood.in" "$work/src/galleryprimary.blood"
    sed '/if args\[0\]=="--verify"/i\
        if args[0]=="--primary" {return gallery_primary(args)}
' "$root/tools/gallery.blood.in" > "$work/src/gallery.blood"
elif (( devore_only )) && [[ $mode == render ]]; then
    cp "$root/tools/gallerydevore.blood.in" "$work/src/gallerydevore.blood"
    sed '/if args\[0\]=="--verify"/i\
        if args[0]=="--devore-before" || args[0]=="--devore-after" {provide {std.tasks.PoolTasks} {return gallery_devore(args)}}
' "$root/tools/gallery.blood.in" > "$work/src/gallery.blood"
elif (( atlas_only )) && [[ $mode == render ]]; then
    cp "$root/tools/galleryatlas.blood.in" "$work/src/galleryatlas.blood"
    sed '/if args\[0\]=="--verify"/i\
        if args[0]=="--atlas" || args[0]=="--atlas-time" {provide {std.tasks.PoolTasks} {return gallery_atlas(args)}}
' "$root/tools/gallery.blood.in" > "$work/src/gallery.blood"
else
    cp "$root/tools/gallery.blood.in" "$work/src/gallery.blood"
fi
cp "$root/tools/galleryflight.blood.in" "$work/src/galleryflight.blood"
cd "$work"
blood build projector.main --release -o gallery
gallery="$work/gallery"
if (( primary_compare )); then
    # Hold all road clocks, survey seams and paint code fixed. Restoring
    # an entire old widecars unit here would drop new handoff functions.
    # Change only the parent fanout in the disposable control renderer.
    python3 -IB - "$work/src/widecars.blood" <<'PYCONTROL'
from pathlib import Path
import sys
unit = Path(sys.argv[1])
code = unit.read_text()
rule = "merge:if four {4} else {2}"
if code.count(rule) != 1:
    raise SystemExit("Cannot isolate the historical primary weighting")
unit.write_text(code.replace(rule, "merge:2"))
PYCONTROL
    blood build projector.main --release -o previous
elif (( devore_only )) && [[ $mode == render ]]; then
    # Restore the pre-Devore admission rules in the control build alone.
    # Both renderers read the same nine files, including I15N and OPP2.
    # Keep every unrelated road feature and require no Git history.
    python3 -IB - "$work/src" <<'PYDEVORE'
from pathlib import Path
import sys

for unit, rule in (("atlasdevore.blood", "    l.north_decks && !l.warp &&"),
                   ("atlasroadflow.blood", "    let devore=leg==3 && p.lens.north_decks &&")):
    path = Path(sys.argv[1]) / unit
    code = path.read_text()
    if code.count(rule) != 1:
        raise SystemExit("Cannot isolate the Devore control in " + unit)
    path.write_text(code.replace(rule, rule.replace("&&", "&& false &&", 1)))
PYDEVORE
    blood build projector.main --release -o previous
fi
cd "$work/capture"
if (( bcn_only )) && [[ $mode == render ]]; then
    python3 -BS - "$maps" "$root/tools/terrain" "$root/web/barcelona" <<'PYBCN'
from pathlib import Path
import sys
sys.path[:0] = sys.argv[2:]
from export import copy_checked
from assemble import SIZE, DIGEST
source = Path(sys.argv[1]) / "barcelona.bin"
if source.is_symlink() or not source.is_file() or source.stat().st_size != SIZE:
    raise ValueError("Need the released Barcelona metropolitan survey")
with source.open("rb") as src, Path("barcelona.bin").open("xb") as out:
    copy_checked(src, SIZE, DIGEST, out)
PYBCN
elif [[ $mode == render && ( $mojave_only == 1 || ( $atlas_only == 1 && -n $ten_sections ) ) ]]; then
    # Both renderers use the same pinned height and colour packs.
    if (( atlas_only )); then
        corridor=$maps; extent=$maps; wide_maps=$maps; mojave_ground=ten
    fi
    python3 -BS - "$maps" "$corridor" "$extent" "$root/tools/terrain" "$network" "$mojave_ground" "$fine_maps" "$wide_maps" "$ten_sections" <<'PYMJR'
from pathlib import Path
import os
import sys
sys.path.insert(0, sys.argv[4])
from export import copy_checked

def take(folder, target, size, digest):
    source = Path(folder) / target.name
    if source.is_symlink() or not source.is_file() or source.stat().st_size != size:
        raise ValueError("Missing or invalid " + target.name)
    with source.open("rb") as src, target.open("xb") as out:
        copy_checked(src, size, digest, out)

ground = sys.argv[6]
base = Path("paths" if sys.argv[5] else ground + "0" if ground else "mjr1")
base.mkdir()
take(sys.argv[1], base / "mojave.bin", 73728068,
     "ddfd043542e19119b5ea3479d9e28307e28c530c2d6919344c4846f39e30334a")
if sys.argv[5]:
    take(sys.argv[5], base / "mojave-network.bin", 1172868,
         "fbc0069a6f34fd7c20b840eff059f6359daa1db7b9551d2340ca613f9763a577")
elif ground:
    new = Path(ground + "1")
    new.mkdir()
    # At 100 m compare MJV1 alone with both measured layers enabled.
    take(sys.argv[2], new / "mojave-relief.bin", 47893416,
         "9538332808efaac5a9177ad51c7fc33c94d049a04f8454ccc0eb0191ef181511")
    os.link(base / "mojave.bin", new / "mojave.bin")
    if ground != "middle":
        os.link(new / "mojave-relief.bin", base / "mojave-relief.bin")
    take(sys.argv[3], new / "mojave-material.bin", 98304064,
         "6d24a27e6290408c2f397837aea1c060271733c2e08d050962108759488702f9")
    if sys.argv[7] or sys.argv[8]:
        os.link(new / "mojave-material.bin", base / "mojave-material.bin")
    if sys.argv[8]:
        take(sys.argv[8], new / "mojave-25m.bin", 176284256,
             "20bfd1f354f81c2dcbfc16fa2d1b04e0208d3a21d8758874a905b8ef0a6d8f10")
        take(sys.argv[8], new / "mojave-cover.bin", 98304080,
             "94ef34b94bcae3c81578042150a353f9f01a57cbd8d8cec25e4955167f8bac8a")
        if ground == "ten":
            # Both cameras keep the same 25 m base, colour and land cover.
            # Only the comparison receives the registered local 10 m sections.
            for key in ("mojave-25m.bin", "mojave-cover.bin"):
                os.link(new / key, base / key)
            sys.path.insert(0, str(Path(sys.argv[4]).parent))
            from gallery_ten import targets
            for key, size, digest in targets():
                take(sys.argv[9], new / key, size, digest)
    elif sys.argv[7]:
        take(sys.argv[7], new / "mojave-fine.bin", 991296,
             "a29a5798436503df98408d8e2e8ae52a51e47ebb128ab1ac053dd527b90feae5")
else:
    new = Path("mjr2")
    new.mkdir()
    os.link(base / "mojave.bin", new / "mojave.bin")
    take(sys.argv[2], base / "mojave-relief.bin", 6647616,
         "9f4d0730661a6664ed0a1d3c359fd167efe0e068b65de47db7a7b837a7727fb4")
    take(sys.argv[3], new / "mojave-relief.bin", 47893416,
         "9538332808efaac5a9177ad51c7fc33c94d049a04f8454ccc0eb0191ef181511")
PYMJR
    if (( atlas_only )); then
        python3 -BS - "$root/web" "$maps" <<'PYATLASTEN'
from pathlib import Path
import os, sys
sys.path.insert(0,sys.argv[1])
from drive.assemble import read
from earth.assemble import EARTH, RELIEF
from la.assemble import PINS as LA
# The two northern views also sample the globe in the regional edge fade.
for pin in (EARTH, RELIEF, *LA):
    path = Path("ten0") / pin[0]
    with path.open("xb") as out:
        out.write(read(Path(sys.argv[2]), pin))
    os.link(path, Path("ten1") / pin[0])
PYATLASTEN
        capture=--atlas
    fi
elif (( earth_detail )) && [[ $mode == render ]]; then
    # Only EMD1 enters the second run. The third also admits the
    # two pinned 50 m regional layers. Each run uses the same camera.
    python3 -BS - "$root/web/earth" "$maps" <<'PYDETAIL'
from pathlib import Path
import os
import sys
sys.path.insert(0, sys.argv[1])
from assemble import EARTH, MOJAVE, DETAIL, survey
base, extra = Path("800"), Path("200")
base.mkdir()
extra.mkdir()
for pin in (EARTH, MOJAVE):
    (base / pin[0]).write_bytes(survey(Path(sys.argv[2]), pin))
    os.link(base / pin[0], extra / pin[0])
(extra / DETAIL[0]).write_bytes(survey(Path(sys.argv[2]), DETAIL))
fine = Path("50")
fine.mkdir()
for pin in (EARTH, MOJAVE, DETAIL):
    os.link(extra / pin[0], fine / pin[0])
for pin in (("mojave-relief.bin", 47893416,
             "9538332808efaac5a9177ad51c7fc33c94d049a04f8454ccc0eb0191ef181511"),
            ("mojave-material.bin", 98304064,
             "6d24a27e6290408c2f397837aea1c060271733c2e08d050962108759488702f9")):
    (fine / pin[0]).write_bytes(survey(Path(sys.argv[2]), pin))
PYDETAIL
elif (( eclipse_only )) && [[ $mode == render ]]; then
    # No city layers, weather files or local media enter this comparison.
    python3 -BS - "$root/web/earth" "$maps" <<'PYECLIPSE'
from pathlib import Path
import sys
sys.path.insert(0, sys.argv[1])
from assemble import EARTH, survey
data = survey(Path(sys.argv[2]), EARTH)
with open(EARTH[0], "xb") as out:
    out.write(data)
PYECLIPSE
    capture=--eclipse
elif (( primary_only )); then
    python3 -BS - "$root/tools/terrain" "$maps" <<'PYPRIMARY'
from pathlib import Path
import subprocess
import sys
sys.path.insert(0, sys.argv[1])
from export import SURVEY, STREETS, HOMES, SUPPLEMENTS, DETAILS, INFILL, ROOFS, copy_checked

for name, size, digest in (*SURVEY[:2], STREETS, *SURVEY[3:5], HOMES, *SUPPLEMENTS, DETAILS, INFILL, ROOFS):
    source = Path(sys.argv[2]) / name
    if source.is_symlink() or not source.is_file() or source.stat().st_size != size:
        raise ValueError("Missing or invalid " + name)
    if sys.platform == "darwin":
        # Avoid a second 747 MiB on APFS. Check the copy that is rendered.
        subprocess.run(["/bin/cp", "-c", str(source), name], check=True)
        with open(name, "rb") as src:
            copy_checked(src, size, digest)
    else:
        with source.open("rb") as src, open(name, "xb") as out:
            copy_checked(src, size, digest, out)
PYPRIMARY
    capture=--primary
elif (( album_la )) && [[ $mode == render ]]; then
    python3 -IBS "$root/tools/desktop_la.py" "$maps"
    capture=--atlas
elif (( atlas_only )) && [[ $mode == render ]]; then
    # No private plates, local weather, device input or cached city tiles.
    python3 -BS - "$root/web" "$maps" <<'PYATLAS'
from pathlib import Path
import sys
sys.path.insert(0,sys.argv[1])
from drive.assemble import read
from earth.assemble import EARTH
from la.assemble import PINS as LA
for pin in (EARTH, *LA, ("mojave.bin",73728068,"ddfd043542e19119b5ea3479d9e28307e28c530c2d6919344c4846f39e30334a")):
    data = read(Path(sys.argv[2]),pin)
    with open(pin[0],"xb") as out:
        out.write(data)
PYATLAS
    capture=--atlas
elif (( weather_only )); then
    # Only pinned public editions, even when a working directory also
    # contains a current report, a local overlay or an optional map.
    python3 -BS - "$root/web" "$maps" <<'PYWX'
from pathlib import Path
import sys
sys.path.insert(0,sys.argv[1])
from drive.assemble import PINS as DRIVE, read
from la.assemble import PINS as LA
from observations import REGIONAL_PINS
from earth.assemble import MOJAVE
for pin in (*DRIVE,*LA,*REGIONAL_PINS,MOJAVE):
    data = read(Path(sys.argv[2]),pin)
    with open(pin[0],"xb") as out:
        out.write(data)
PYWX
elif (( drive_only || devore_only )) && [[ $mode == render ]]; then
    # Only public drive surveys. Devore also needs the published OPP2.
    python3 -IBS - "$root/web/drive" "$maps" "$devore_only" "$root/tools/terrain" <<'PYDRIVE'
from pathlib import Path
import sys
sys.path.insert(0,sys.argv[1])
from assemble import PINS, read
pins = PINS
if sys.argv[3] == "1":
    sys.path.insert(0,sys.argv[4])
    from public_roads import FILES
    pins = (*pins, ("opposite.bin", *FILES["opposite.bin"]))
for pin in pins:
    data = read(Path(sys.argv[2]),pin)
    with open(pin[0],"xb") as out:
        out.write(data)
PYDRIVE
    capture=--drive
elif (( la_only )); then
    # The allow-list is identical to the released browser data. A source
    # folder may contain unrelated files, including personal wallpapers.
    # No glob, recursive copy or optional media reader is used here.
    python3 -BS - "$root/web/la" "$maps" <<'PYLA'
from pathlib import Path
import sys
sys.path.insert(0,sys.argv[1])
from assemble import PINS, survey
for pin in PINS:
    data = survey(Path(sys.argv[2]),pin)
    with open(pin[0],"xb") as out:
        out.write(data)
PYLA
    if (( la_ground )); then
        # Copy only public classifications needed by the paired cameras.
        # A local archive can also hold observation feeds and personal art.
        python3 -BS - "$root/tools" "$maps" <<'PYFINE'
from hashlib import sha256
from pathlib import Path
import sys
sys.path.insert(0, sys.argv[1])
from archive_la_detail import records
need = {"la-material.bin"}
for row in (Path(sys.argv[1]) / "la-ground-shots.txt").read_text().splitlines():
    name, _, east, north, *_, zoom = row.split()
    if not name.startswith("la-ground-"):
        continue
    radius = 2300000/int(zoom) + 2
    for dx in (-radius, radius):
        for dy in (-radius, radius):
            x = int(east)/1000 + 65288 + dx
            y = 39186 - int(north)/1000 + dy
            if 0 <= x < 128000 and 0 <= y < 96000:
                need.add(f"la-detail-{int(y//8000)*16+int(x//8000)}.bin")
for name, size, digest in records():
    if name not in need:
        continue
    p = Path(sys.argv[2])/name
    if p.is_symlink() or not p.is_file() or p.stat().st_size != size:
        raise ValueError(f"Missing or invalid {name}")
    raw = p.read_bytes()
    if len(raw) != size or sha256(raw).hexdigest() != digest:
        raise ValueError(f"Unrecognized {name}")
    with open(name, "xb") as stream:
        stream.write(raw)
PYFINE
    fi
    capture=--la
elif (( readme_only )) && [[ $mode == render ]]; then
    public_layers=("$maps")
    if (( updated )); then
        public_layers+=(--detail)
    elif grep -q '^readme-rim-' "$root/tools/readme-shots.txt"; then
        public_layers+=(--regional)
    fi
    python3 -IB "$root/tools/readme_survey.py" "${public_layers[@]}"
    capture=--illustrated
elif [[ $mode != check ]]; then
    # The archive also visits Spanish Trail, across the west join.
    # Only site mode can opt into the separately verified Pages inputs.
    layers=(south north valley sun)
    if [[ $mode != site || -f "$maps/west.bin.gz" ]]; then
        layers+=(west)
        if [[ -f "$maps/summerlin.bin.gz" ]]; then layers+=(summerlin); fi
    fi
    for map in "${layers[@]}"; do
        [[ -f "$maps/$map.bin.gz" && ! -L "$maps/$map.bin.gz" ]] || {
            echo "Missing regular map archive $map.bin.gz" >&2
            exit 3
        }
        gzip -dc "$maps/$map.bin.gz" > "$map.bin"
    done
    if command -v sha256sum >/dev/null; then check=(sha256sum -c -)
    else check=(shasum -a 256 -c -); fi
    if [[ $mode == site ]]; then
        [[ -s "$maps/strip.bin.gz" && ! -L "$maps/strip.bin.gz" && -f "$maps/deuce.json" && ! -L "$maps/deuce.json" ]]
        gzip -dc "$maps/strip.bin.gz" > strip.bin
        cp "$maps/deuce.json" deuce.json
        "${check[@]}" <<'EDITION'
7da84bb022b871ec34c122495a11ea7492b2ff4504a0c0ddf4a54fb297486ca3  strip.bin
27a9dff9511b168e3b19b031b7e1e7ff27112c11e3e7cb48b1ebc0e3d891e40a  deuce.json
EDITION
        capture=--illustrated
    else
        capture=--take
    fi
    if [[ $mode == site && ( -e "$maps/bepis.txt.gz" || -L "$maps/bepis.txt.gz" ) ]]; then
        "$root/tools/bepis.sh" native "$PWD" "$maps/bepis.txt.gz"
    fi
    if [[ -f "$maps/index.html" ]] && grep -Fq 'District outlines' "$maps/index.html"; then
        manifest="$root/web/build/district.sha256"
        west_v1=207b7aa31768baacd7558df8ada11dd483054f938b5ffb0e5536566f059d483a
        # The site renderer reads this optional NCS1 beside the verified
        # district north and sun layers. Keep archive captures independent.
        if [[ $mode == site && ( -e "$maps/northcast.bin.gz" || -L "$maps/northcast.bin.gz" ) ]]; then
            file="$maps/northcast.bin.gz"
            [[ ! -L "$maps/index.html" && -f "$file" && ! -L "$file" ]]
            [[ $(wc -c < "$file") -le 8192 ]]
            gzip -dc "$file" | head -c 5717 > northcast.bin
            [[ $(wc -c < northcast.bin) -eq 5716 ]]
            echo '1b5d9b4160038afca32e282eadde7c2621b29d097f2385f28327408fede223b0  northcast.bin' | "${check[@]}"
        fi
    else
        manifest="$root/web/build/survey.sha256"
        west_v1=2e96ad9bf36049cd93e147bcbd1e7121bce12be4134514b00a877e5b144f9f60
        if [[ $mode == site && ( -e "$maps/northcast.bin.gz" || -L "$maps/northcast.bin.gz" ) ]]; then
            echo 'northcast.bin.gz requires the verified district maps.' >&2
            exit 1
        fi
    fi
    # The previous release can still render every earlier crop. Blood
    # requires a v2 West before extending the camera into Summerlin.
    for map in "${layers[@]}"; do
        if [[ $map == west ]] && printf '%s  west.bin\n' "$west_v1" | "${check[@]}" >/dev/null 2>&1; then
            printf '%s  west.bin\n' "$west_v1"
        else
            grep -F "  $map.bin" "$manifest"
        fi
    done > expected-maps
    [[ $(wc -l < expected-maps) == "${#layers[@]}" ]]
    "${check[@]}" < expected-maps
    if (( vegas_weather )); then
        # Use the public street survey. Only the two checked LA layers
        # from the hosted site can supply the replay reports.
        [[ $capture == --take && ! -L "$maps/la" && ! -L "$maps/la/index.html" ]]
        python3 -BS - "$root/web" "$maps/la" <<'PYVEGAS'
from gzip import GzipFile
from hashlib import sha256
from pathlib import Path
import sys
sys.path.insert(0,sys.argv[1])
from vegas_observations import find_layer, REPORTS, FIELD
folder = Path(sys.argv[2])
page = folder / "index.html"
if not page.is_file() or page.stat().st_size > 4*1024*1024:
    raise ValueError("Missing or invalid LA comparison page")
html = page.read_text(encoding="utf-8")
for pin in (REPORTS,FIELD):
    path = folder / (find_layer(folder,html,pin)+".gz")
    with GzipFile(path) as f:
        data = f.read(pin[1]+1)
    if len(data) != pin[1] or sha256(data).hexdigest() != pin[2]:
        raise ValueError("Invalid Vegas replay data")
    with open(pin[0],"xb") as out:
        out.write(data)
PYVEGAS
        if (( gauge || valley_weather )); then
            # Only the registered numeric layers can accompany this
            # public survey crop. Never read a local wallpaper or save.
            python3 -BS - "$root/web" "$root/tools/terrain" "$maps" "$numbers" "$gauge" <<'PYGAUGE'
from pathlib import Path
import sys
sys.path[:0] = sys.argv[1:3]
from vegas_observations import WASH
from export import (SURVEY, SUPPLEMENTS, HOMES, DETAILS, STREETS, INFILL, ROOFS, CITY,
                    PAVEMENT, GROUND, copy_checked)
site, region = map(Path, sys.argv[3:5])
def take(source, pin):
    name, size, digest = pin
    if source.is_symlink() or not source.is_file() or source.stat().st_size != size:
        raise ValueError("Missing or invalid " + name)
    with source.open("rb") as src, open(name, "xb") as dest:
        copy_checked(src, size, digest, dest)
if sys.argv[5] == "1":
    take(site / ("wash-" + WASH[2] + ".bin"), WASH)
for entry in (*SURVEY, *SUPPLEMENTS, HOMES, DETAILS, STREETS, INFILL, ROOFS, CITY, PAVEMENT, GROUND):
    if entry in SURVEY and entry[0] in (HOMES[0], STREETS[0]):
        continue
    take(region / entry[0], entry)
PYGAUGE
        fi
    fi
    if [[ $mode == survey ]]; then
        "$gallery" --survey-check
        exit 0
    fi
fi

# Prefer RGB throughout. Chroma subsampling and dithering can add a third
# color inside an otherwise legal glyph. Check the actual decoded result.
verify() {
    local file=$1 width=$2 height=$3 frames=$4
    [[ -s "$file" && ! -L "$file" ]]
    # Decode each frame once, then validate in bounded batches. The full
    # day in RGBA is over a GiB. Keep the verifier's 128 MiB ceiling.
    if (( width * height * 4 * frames > 120 * 1024 * 1024 )); then
        "$ff" -nostdin -loglevel error -xerror -i "$file" -map 0:v:0 -fps_mode passthrough \
            -pix_fmt rgba -c:v pam -f image2pipe pipe:1 | \
            python3 -IB "$root/tools/gallery_stream.py" "$gallery" "$width" "$height" "$frames"
        return
    fi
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
        if [[ $name == strip-day || $name == sun-blocks-view ]]; then
            # Two passes avoid buffering the whole native-size movie in
            # the palette filter. No resizing or added transition frames.
            "$ff" -nostdin -loglevel error -xerror -y -framerate "$fps" -i frame-%d.ppm \
                -vf palettegen=stats_mode=full -frames:v 1 -threads 1 -update 1 palette.png
            "$ff" -nostdin -loglevel error -xerror -y -framerate "$fps" -i frame-%d.ppm -i palette.png \
                -filter_complex '[0:v][1:v]paletteuse=dither=none' \
                -frames:v "$frames" -loop 0 "$out/$name.gif"
            rm palette.png
        else
            "$ff" -nostdin -loglevel error -xerror -y -framerate "$fps" -i frame-%d.ppm \
                -filter_complex '[0:v]split[video][colors];[colors]palettegen=stats_mode=full[palette];[video][palette]paletteuse=dither=none' \
                -frames:v "$frames" -loop 0 "$out/$name.gif"
        fi
        verify "$out/$name.gif" "$width" "$height" "$frames"
    fi
}

# name, epoch ms, pan x/y, first column/row, width/height in cells,
# frame count, simulation step in ms, playback fps, still frame index.
if (( bcn_only )); then
    cp "$root/tools/bcn-shots.txt" shots
elif (( mojave_only )); then
    if [[ $mode == check ]]; then
        cp "$root/tools/mojave-shots.txt" shots
    elif [[ -n $mojave_ground ]]; then
        grep -E "^mojave-.*-$mojave_ground[01] " "$root/tools/mojave-shots.txt" > shots
    elif (( mojave_paths )); then
        grep -E '^mojave-.*-path[1-7] ' "$root/tools/mojave-shots.txt" > shots
    else
        grep -E '^mojave-.*-mjr[12] ' "$root/tools/mojave-shots.txt" > shots
    fi
elif (( earth_detail )); then
    cp "$root/tools/earth-detail-shots.txt" shots
elif (( eclipse_only )); then
    cp "$root/tools/eclipse-shots.txt" shots
elif (( primary_only )); then
    if (( primary_compare )); then cp "$root/tools/primary-shots.txt" shots
    else grep '^primary-after ' "$root/tools/primary-shots.txt" > shots; fi
elif (( atlas_only )); then
    if [[ $mode == check ]]; then
        cp "$root/tools/atlas-shots.txt" shots
    elif (( album_la )); then
        grep '^atlas-la-' "$root/tools/atlas-shots.txt" > shots
    elif [[ -n $ten_sections ]]; then
        grep '^atlas-terrain-' "$root/tools/atlas-shots.txt" > shots
    else
        grep -Ev '^atlas-(terrain|la)-' "$root/tools/atlas-shots.txt" > shots
    fi
elif (( gauge )); then
    cp "$root/tools/vegas-gauge-shots.txt" shots
elif (( valley_weather )); then
    cp "$root/tools/vegas-valley-shots.txt" shots
elif (( vegas_weather )); then
    cp "$root/tools/vegas-weather-shots.txt" shots
elif (( weather_only )); then
    cp "$root/tools/weather-shots.txt" shots
elif (( drive_only )); then
    cp "$root/tools/drive-shots.txt" shots
elif (( devore_only )); then
    cp "$root/tools/devore-shots.txt" shots
elif (( la_only )); then
    if (( la_ground )); then cp "$root/tools/la-ground-shots.txt" shots
    elif (( la_arrivals )); then grep '^la-arrival-' "$root/tools/la-shots.txt" > shots
    else cp "$root/tools/la-shots.txt" shots; fi
elif [[ $mode == site ]]; then
    if (( regional_only )); then : > shots; else cp "$root/tools/site-shots.txt" shots; fi
    if [[ -f "$maps/index.html" ]] && grep -Eq 'data-region="20261228[bc]"' "$maps/index.html"; then
        [[ "$capture" == --illustrated && ! -L "$maps/index.html" && -s summerlin.bin ]]
        # Use the exact release bytes. Do not pick up local packs or a
        # partial set, even when a lighter desktop fallback could run.
        stage_args=(native "$PWD" --source "$maps")
        if grep -Fq 'data-region="20261228c"' "$maps/index.html"; then
            stage_args+=(--supplements)
            regional_option=--regional-supplements
            if grep -Fq 'data-streets=' "$maps/index.html"; then
                stage_args+=(--streets)
            fi
            if grep -Fq 'data-lots=' "$maps/index.html"; then
                stage_args+=(--homes)
                regional_option=--regional-homes
            fi
            if grep -Fq 'data-details=' "$maps/index.html"; then
                stage_args+=(--details)
                regional_option="${regional_option}-details"
            fi
            if grep -Fq 'data-infill=' "$maps/index.html"; then
                stage_args+=(--infill)
                regional_option="${regional_option}-infill"
            fi
            if grep -Eq 'data-(city-homes|roofs)=' "$maps/index.html"; then
                stage_args+=(--neighborhoods)
                regional_option="${regional_option}-neighborhoods"
            fi
            if grep -Fq 'data-city-pavement=' "$maps/index.html"; then
                [[ "$regional_option" == *-neighborhoods ]] || exit 3
                stage_args+=(--pavement)
                regional_option="${regional_option}-pavement"
            fi
            if grep -Fq 'data-city-ground=' "$maps/index.html"; then
                [[ "$regional_option" == *-neighborhoods || "$regional_option" == *-neighborhoods-pavement ]] || exit 3
                stage_args+=(--ground)
                regional_option="${regional_option}-ground"
            fi
        elif grep -Eq 'data-(lots|details|streets|infill|city-homes|roofs|city-pavement|city-ground)=' "$maps/index.html"; then
            echo "Homes, streets, road details and infill require a c site" >&2
            exit 3
        fi
        python3 -B "$root/tools/terrain/stage.py" "${stage_args[@]}"
        cat "$root/tools/regional-shots.txt" >> shots
    elif (( regional_only )); then
        echo "Stage the regional survey on the illustrated site first." >&2
        exit 3
    fi
elif (( life_only )); then
    cp "$root/tools/life/shots.txt" shots
elif (( readme_only )); then
    if (( updated )); then
        # Keep each animated sequence with its matching original poster.
        # The still-only refresh is independently reproducible.
        awk 'NR==FNR {if ($9>1) {sub(/-motion$/, "", $1); paired[$1]=1}; next}
             $9==1 && !($1 in paired)' "$root/tools/readme-shots.txt" "$root/tools/readme-shots.txt" > shots
        # Optional incremental pass for the registered Resorts World
        # projection, including interpolation at each edge.
        if [[ ${README_RESORTS_WORLD_ONLY:-0} == 1 ]]; then
            awk '$3 < 865 && $3 + 2560 > 681 && $4 < -56 && $4 + 1664 > -209' shots > north
            mv north shots
        fi
    else
        cp "$root/tools/readme-shots.txt" shots
    fi
else
    cat > shots <<'SHOTS'
tropicana-work 1798660810000 1412 748 196 91 120 53 132 1250 10 52
tropicana-three 1795462570000 1412 748 206 95 100 44 106 1250 10 44
tropicana-lamps 1798762800000 1412 748 196 91 120 53 91 30000 10 65
wynn-course 1798747200000 0 -224 274 22 120 32 1 100 10 0
airfield 1798315267000 4000 500 49 21 449 189 1 100 10 0
assistance 1798084195000 2097 1992 204 96 92 39 64 100 10 0
bellagio 1798437795200 0 0 306 142 68 29 72 80 12 0
boulevard 1798435882000 0 0 270 115 138 58 76 100 10 0
concert 1823141400000 1360 1060 98 115 245 103 1 100 10 0
downtown 1798437611652 -1540 -3212 106 48 238 100 1 100 10 0
fremont 1798437611652 -1540 -3212 191 93 138 58 66 100 10 0
gameday 1798405500000 1360 1060 98 115 245 103 1 100 10 0
high-roller 1798437724000 0 0 292 76 92 39 68 100 10 0
i15-late 1798541048000 504 832 196 94 120 50 160 125 8 32
i15-rush 1798594360000 504 832 196 94 120 50 160 125 8 114
landing 1798402811600 2682 1533 211 97 92 39 80 135 12 40
luxor 1798437600000 1540 920 108 11 216 154 1 100 10 0
plaza 1798790456600 -1540 -3212 168 87 92 39 75 80 12 20
red-rock-afternoon 1798498800000 -10040 3768 219 95 74 45 1 100 10 0
rink 1798428600000 -368 -1243 210 97 92 39 65 100 10 0
rio 1798437930000 0 0 104 176 92 39 64 100 10 0
south-strip 1798435882000 1000 600 18 8 479 201 1 100 10 0
spanish-trail-year 1767297600000 -2880 3984 180 101 128 54 122 259200000 9 7
strip 1798437724000 0 0 165 21 320 154 1 100 10 0
summer 1782070200000 -368 -1243 154 76 204 86 1 100 10 0
traffic 1798942500000 1740 1408 0 34 238 100 1 100 10 0
vegas 1798437724000 0 0 0 1 512 236 1 100 10 0
winter 1798428600000 -368 -1243 154 76 204 86 1 100 10 0
SHOTS
    if [[ $mode == check && $fremont_only == 0 ]]; then cat "$root/tools/readme-shots.txt" >> shots; fi
    # The same public Fremont cameras are useful for quick desktop and
    # site comparisons. Keep all crop coordinates in one manifest.
    if (( fremont_only )); then : > shots; fi
    grep '^fremont-public-' "$root/tools/site-shots.txt" >> shots
    if (( !fremont_only )); then cat "$root/tools/life/shots.txt" >> shots; fi
fi
# A final field identifies LA and drive zoom in thousandths or the
# Mojave sampling pitch in metres. The regular Vegas archive command
# and Pages manifests remain independent.
if [[ $mode == check && $readme_only == 0 && $life_only == 0 && $mojave_only == 0 && $eclipse_only == 0 && $earth_detail == 0 && $bcn_only == 0 && $devore_only == 0 && $atlas_only == 0 ]]; then cat "$root/tools/bcn-shots.txt" "$root/tools/la-shots.txt" "$root/tools/la-ground-shots.txt" "$root/tools/drive-shots.txt" "$root/tools/devore-shots.txt" "$root/tools/weather-shots.txt" "$root/tools/vegas-weather-shots.txt" "$root/tools/vegas-gauge-shots.txt" "$root/tools/vegas-valley-shots.txt" "$root/tools/mojave-shots.txt" "$root/tools/atlas-shots.txt" "$root/tools/primary-shots.txt" "$root/tools/eclipse-shots.txt" "$root/tools/earth-detail-shots.txt" >> shots; fi
devore_camera=
mountain_camera=
while read -r name ms x y col row cols rows frames step fps poster zoom; do
    if [[ $name == bcn-* ]]; then
        [[ $mode == check || $bcn_only == 1 ]]
        [[ $col =~ ^[0-9]+$ && $row =~ ^[0-9]+$ && $zoom =~ ^[0-9]+$ && $step =~ ^[1-9][0-9]*$ ]]
        [[ $x =~ ^-?[0-9]+$ && $y =~ ^-?[0-9]+$ && $ms =~ ^[0-9]+$ ]]
    elif [[ $name == mojave-* ]]; then
        [[ $frames == 1 && $col =~ ^[0-9]+$ && $row =~ ^[0-9]+$ ]]
        if [[ $name =~ -path[1-7]$ ]]; then
            [[ $zoom == 300 ]]
        elif [[ $name =~ -middle[01]$ ]]; then
            [[ $zoom == 100 ]]
        elif [[ $name =~ -ten[01]$ ]]; then
            [[ $zoom =~ ^([89]|1[0-9])$ ]]
        elif [[ $name =~ -wide[01]$ ]]; then
            [[ $zoom == 25 || $zoom == 8 ]]
        else
            [[ $name =~ -(mjr[12]|ground[01]|fine[01])$ && $zoom == 25 ]]
        fi
    elif [[ $name == earth-detail-* ]]; then
        [[ $frames == 1 && $col =~ ^[0-9]+$ && $row =~ ^[0-9]+$ && $zoom =~ ^[0-9]+$ ]]
        [[ $name =~ -(50|200|800|orbit)$ && ( $mode == check || $earth_detail == 1 ) ]]
    elif [[ $name == eclipse-* ]]; then
        # Fixed altitude in metres and elapsed milliseconds per frame.
        [[ $zoom =~ ^[0-9]+$ && $step =~ ^[1-9][0-9]*$ && ( $mode == check || $eclipse_only == 1 ) ]]
    elif [[ $name == primary-* ]]; then
        [[ $zoom == 254 && $frames == 4 && $step == 0 && ( $mode == check || $primary_only == 1 ) ]]
    elif [[ $name == devore-before || $name == devore-after ]]; then
        [[ $zoom == 1000 && $frames == 24 && $step == 100 && $fps == 10 && $poster == 0 ]]
        [[ $mode == check || $devore_only == 1 ]]
        camera="$ms $x $y $col $row $cols $rows"
        if [[ $name == devore-before ]]; then devore_camera=$camera
        else [[ $camera == "$devore_camera" ]]; fi
        capture=--$name
    elif [[ $name == atlas-* ]]; then
        # Adjacent terrain rows must differ only by the available survey.
        if [[ $name == atlas-terrain-* ]]; then
            [[ $name =~ -ten[01]$ && $frames == 1 && $step == 0 ]]
            camera="${name%?} $ms $x $y $col $row $cols $rows $zoom"
            if [[ $name == *-ten0 && -z $mountain_camera ]]; then
                mountain_camera=$camera
            elif [[ $name == *-ten1 && $mountain_camera == "$camera" ]]; then
                mountain_camera=
            else
                echo "Mismatched terrain cameras at $name" >&2
                exit 1
            fi
        fi
        # A desktop LA still must be reachable without city inspection.
        if [[ $name == atlas-la-* ]]; then
            [[ $col == 0 && $row == 1 && $cols == 512 && $rows == 236 && $frames == 1 && $step == 0 ]]
            [[ $zoom =~ ^[0-9]+$ && $zoom -ge 3007 && $zoom -le 15600000 ]]
        fi
        # Replay time at a fixed LAX camera. Other atlas rows vary altitude.
        if [[ $name == atlas-lax-* ]]; then capture=--atlas-time
        else capture=--atlas; fi
        [[ $zoom =~ ^[0-9]+$ && $step =~ ^[0-9]+$ && ( $mode == check || $atlas_only == 1 ) ]]
    elif [[ $name == weather-vegas-* ]]; then
        # Optional last field 0 replays a timed event without the skies.
        [[ ( -z $zoom || $zoom == 0 ) && ( $mode == check || $vegas_weather == 1 ) ]]
    elif [[ $name == weather-* ]]; then
        [[ $zoom =~ ^[0-9]+$ && ( $mode == check || $weather_only == 1 ) ]]
        case "$name" in
            weather-la-*) capture=--la-weather ;;
            weather-drive-*) capture=--drive-weather ;;
            weather-earth-*) capture=--earth-weather ;;
            *) exit 2 ;;
        esac
    elif [[ $name == drive-* ]]; then
        [[ $zoom =~ ^[0-9]+$ && ( $mode == check || $drive_only == 1 ) ]]
    elif [[ $name == la-* ]]; then
        if (( la_ground )); then
            case "$name" in
                la-ground-*) capture=--la-ground ;;
                la-regional-*) capture=--la ;;
                *) exit 2 ;;
            esac
        fi
        [[ $zoom =~ ^[0-9]+$ && ( $mode == check || $la_only == 1 ) ]]
    else
        [[ -z $zoom ]]
    fi
    [[ $name =~ ^[a-z0-9-]+$ && $fps =~ ^[1-9][0-9]?$ && $poster =~ ^[0-9]+$ ]]
    [[ $frames =~ ^[1-9][0-9]*$ && $cols =~ ^[1-9][0-9]*$ && $rows =~ ^[1-9][0-9]*$ ]]
    (( poster < frames ))
    echo "$name"
    width=$((5*cols))
    height=$((7*rows))
    if [[ $name == mojave-* || $name == earth-detail-* || $name == bcn-* ]]; then
        (( col + cols <= 512 && row >= 1 && row + rows <= 237 ))
    fi
    echo "$name.webp" >> expected
    if (( frames > 1 )); then echo "$name.gif" >> expected; fi
    if [[ $mode != check ]]; then
        if (( bcn_only )); then
            [[ $name == bcn-* ]]
            for ((index=0; index<frames; index++)); do
                "$gallery" --barcelona-view "$((ms+index*step))" "$x" "$y" "$zoom"
                "$ff" -nostdin -loglevel error -xerror -i barcelona.ppm \
                    -vf "crop=$width:$height:$((5*col)):$((7*row-1)):exact=1" \
                    -frames:v 1 -update 1 "frame-$index.ppm"
                rm barcelona.ppm
            done
            encode "$name" "$width" "$height" "$frames" "$fps" "$poster"
            rm frame-*.ppm
            continue
        fi
        if (( mojave_only || earth_detail )); then
            # The first and last rows lose one pixel each on the full
            # screen. Retain complete 5 x 7 cells only, without resampling.
            edition=${name##*-}
            if (( earth_detail )); then
                [[ $name == earth-detail-* ]]
                args=(--earth-view "$ms" "$x" "$y" "$zoom")
                if [[ $edition == orbit ]]; then
                    edition=800
                    args[0]=--earth-orbit
                fi
                frame=earth.ppm
            else
                [[ $name == mojave-* ]]
                args=(--mojave-view "$ms" "$x" "$y" "$zoom")
                frame=mojave.ppm
                if (( mojave_paths )); then
                    edition=paths
                    args+=(--path "${name##*-path}")
                fi
            fi
            (cd "$edition" && "$gallery" "${args[@]}")
            if [[ $name == earth-detail-*-orbit ]]; then
                # SHA-256 of the matched 800 m control from 639db9fe.
                python3 -BS - "$edition/$frame" <<'PYORBIT'
import hashlib
import sys
with open(sys.argv[1], "rb") as stream:
    if hashlib.sha256(stream.read()).hexdigest() != "9da78f475ab2409fc90993afd53f7de9f0b8323be7f350552d4d06e6333428cd":
        raise SystemExit("Earth exposure control differs from the original")
PYORBIT
            fi
            "$ff" -nostdin -loglevel error -xerror -i "$edition/$frame" \
                -vf "crop=$width:$height:$((5*col)):$((7*row-1)):exact=1" \
                -frames:v 1 -update 1 frame-0.ppm
            rm "$edition/$frame"
            encode "$name" "$width" "$height" "$frames" "$fps" "$poster"
            if [[ $name == mojave-*-ten1 ]] && cmp -s "$out/${name%1}0.webp" "$out/$name.webp"; then
                echo "10 m terrain did not affect $name" >&2
                exit 1
            fi
            rm frame-0.ppm
            continue
        fi
        # Bash 3.2 treats an empty array as unset with nounset enabled.
        args=("$capture" "$ms" "$x" "$y" "$col" "$row" "$cols" "$rows" "$frames" "$step")
        if (( readme_only )); then
            if (( updated )); then
                if [[ $name == readme-rim-* ]]; then args+=(--survey-rim)
                else args+=(--survey-centre); fi
            elif [[ $name == readme-rim-* ]]; then args+=(--public-regional)
            else args+=(--public-desktop); fi
        fi
        if (( la_only || drive_only || devore_only || weather_only || atlas_only || primary_only || eclipse_only )); then args+=("$zoom"); fi
        if (( gauge )); then args+=(--weather-gauge)
        elif (( valley_weather )); then args+=(--weather-valley)
        elif (( vegas_weather )) && [[ $zoom != 0 ]]; then args+=(--weather); fi
        if [[ $name == regional-* ]]; then args+=("$regional_option"); fi
        if [[ $name == return-home ]]; then args+=(--return-home); fi
        if [[ $name == bepis* || $name == orbit-* ]]; then args+=(--require-bepis); fi
        if [[ $name == example-flight-* || $name == example-lake-sahara ]]; then args+=("--example=$name"); fi
        if [[ $name == strip-day ]]; then
            (( fps * step == 1000 ))
            args+=(--day-hold)
        fi
        if [[ $name == atlas-terrain-* ]]; then
            [[ -n $ten_sections ]]
            edition=ten${name: -1}
            (cd "$edition" && "$gallery" "${args[@]}")
            mv "$edition/frame-0.ppm" .
        elif [[ $name == primary-before ]]; then
            (( primary_compare ))
            "$work/previous" "${args[@]}"
        elif [[ $name == devore-before ]]; then
            (( devore_only ))
            "$work/previous" "${args[@]}"
        else
            "$gallery" "${args[@]}"
        fi
        encode "$name" "$width" "$height" "$frames" "$fps" "$poster"
        rm frame-*.ppm
    else
        verify "$out/$name.webp" "$width" "$height" 1
        if (( frames > 1 )); then verify "$out/$name.gif" "$width" "$height" "$frames"; fi
    fi
    if [[ $name == atlas-terrain-*-ten1 ]]; then
        before="$out/${name%1}0.webp"
        if [[ ! -f $before ]] || cmp -s "$before" "$out/$name.webp"; then
            echo "Missing or identical mountain pair for $name" >&2
            exit 1
        fi
    fi
done < shots
[[ -z $mountain_camera ]] || { echo 'Missing second mountain view' >&2; exit 1; }
if [[ -n $devore_camera ]]; then
    for ext in webp gif; do
        if cmp -s "$out/devore-before.$ext" "$out/devore-after.$ext"; then
            echo "Identical Devore $ext captures" >&2
            exit 1
        fi
    done
fi
# Also reject unregistered images, including new files with other extensions.
shopt -s dotglob nullglob
files=("$out"/*)
if [[ $mode == check && $readme_only == 1 ]]; then files=("$out"/readme-*); fi
if [[ $mode == check && $life_only == 1 ]]; then files=("$out"/life-*); fi
if [[ $mode == check && $atlas_only == 1 ]]; then files=("$out"/atlas-*); fi
if [[ $mode == check && $bcn_only == 1 ]]; then files=("$out"/bcn-*); fi
if [[ $mode == check && $mojave_only == 1 ]]; then files=("$out"/mojave-*); fi
if [[ $mode == check && $earth_detail == 1 ]]; then files=("$out"/earth-detail-*); fi
if [[ $mode == check && $eclipse_only == 1 ]]; then files=("$out"/eclipse-*); fi
if [[ $mode == check && $devore_only == 1 ]]; then files=("$out"/devore-*); fi
(( ${#files[@]} > 0 ))
for file in "${files[@]}"; do [[ -f "$file" && ! -L "$file" ]]; done
printf '%s\n' "${files[@]##*/}" | sort > actual
sort expected | diff -u - actual
echo "Verified ${#files[@]} ASCII gallery files."
