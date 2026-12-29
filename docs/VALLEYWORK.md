# Coordinating the larger Las Vegas map

<a href="https://xberenguer.github.io/mini-world-blood/#view=1798437724000,6072,365"><img src="https://xberenguer.github.io/mini-world-blood/gallery/sunset-roads.webp?v=vegas1" alt="Street lighting outlines the original eastern survey near Sunset Park." width="630"></a>

[Inspect the existing city](https://xberenguer.github.io/mini-world-blood/#view=1798437724000,6072,365) · This public replay is inside the old boundary. The outer terrain requires the regional files below.

The current city, its Linux host and the mountain branch can advance
independently. Check the latest commits on `main`, `vegas-dev` and
`codex/vegas-mountain-map` before taking a task. Change this table if
a task moves. A handoff stays open until the receiving build passes.

| Work | Where to make the change | Handoff |
| --- | --- | --- |
| Elevation, land cover, seasonal data, shared outer renderer, Lake Mead and macOS camera | Mountain branch | Publish the preparation recipe, dates, coordinate transform and file hashes. Keep source rasters and packs outside Git. |
| Linux camera, resource limits, edge travel, old-to-new road registration and fallback tests | Linux integration | Consume the shared renderer and the same verified packs. Return any rendering issues with a location, time and reproduction. |
| December 28 dock cross sections, southern road curves and traffic beyond the old city | Linux integration, shared drawing code | Preserve measured axes and camera offsets. Check both harbors, the Sloan approach and Garnet against the public map and the Linux views. Leave the elevation and shoreline survey with the mountain branch. |
| Strip traffic, signal queues and the animated README day | City integration | Keep these changes separate from terrain, with independent counts and frame checks. |

Use topic branches. Fetch before integration, inspect overlapping files and
bring both heads forward without force pushing. Coordinate any changes to
the shared projection, clock, pack format or release tooling before editing.
Keep the existing city available while validating the larger one.

## Reproduce the regional baseline

The [terrain and season recipe](TERRAIN-BUILD.md) now supplies both missing
layers. The December 28 reference build regenerated **the five base files** from
the pinned public numerical inputs, outside the project. The four relief
windows, two land-cover tiles, 67 paired spectral windows and 127 available
MODIS composites are reproducible inputs. This is a typical seasonal
landscape. It does not claim current snow, lake levels or plant conditions.

| Public layer | Bytes | SHA-256 |
| --- | ---: | --- |
| `ridge.bin` | 352,548,900 | `c6b17916630d5b31a7addf90ad0c2bd529ff23842efa2ee7bb0019f29c8712f2` |
| `season.bin` | 4,149,144 | `0a6172df74983a69ff90f17c754d03903e6d4cb19c19f2f4e1f0433745dce321` |
| `mountain-roads.bin` | 2,149,888 | `3cdbf2b86f988a9e30b528a4347b888cd71f42b2cfd50ff228a46a1288ab0a13` |
| `mountain-streets.bin` | 2,534,420 | `416178196b9d13c6f96c47749f69b781bfb2a34e14803f3224b7338fb918d04e` |
| `basin.bin` | 401,313,492 | `a29d891b7703517cfb97a8b04c539471fc9b982d91368861aca02df17a2c26b1` |
| `lots.bin` | 8,482,508 | `01b42c809f653e28ea32269e97d6e51588bf50d5967a31ada44cd7d21ed47fae` |

The sixth layer uses the [Microsoft Nevada footprints and registration recipe](OUTERHOMES.md#install-or-reproduce). Extract the pinned `Nevada.geojson` into the survey directory before running the following commands. Install NumPy and Shapely 2.1 or later in your preparation environment.

Start with a registered city including both western surveys. To generate
the optional files locally, run the terrain recipe into a separate
`$survey` directory. Put the [pinned Nevada extract](MOUNTAINROADS.md#preparation-and-checks)
beside the two grids as `nevada-latest.osm.pbf`. In the same environment
install `osmium==4.4.0` and put Blood 0.0.22 on the path.

```sh
export OSMIUM_POOL_THREADS=1
python3 -B tools/valley_roads.py "$survey/nevada-latest.osm.pbf" "$survey/mountain-roads.bin"
python3 -B tools/valley_streets.py "$survey/nevada-latest.osm.pbf" "$survey/mountain-roads.bin" "$survey/mountain-streets.bin"
tools/prepare-neighborhoods.sh "$survey"
python3 -B tools/terrain/lots.py "$survey/Nevada.geojson" "$survey" "$survey/lots.bin"
python3 -B tools/terrain/audit_lots.py "$survey"
# Keep a copy of the footprint preparation input before staging the new edition.
mv "$survey/mountain-streets.bin" "$survey/original-streets.bin"
python3 -B tools/valley_streets.py "$survey/nevada-latest.osm.pbf" "$survey/mountain-roads.bin" "$survey/mountain-streets.bin" --residences
python3 -B tools/test_valley_access.py --subset "$survey/original-streets.bin" "$survey/mountain-streets.bin"
python3 -B tools/terrain/export.py "$survey" --to ../regional-gzip
python3 -B tools/terrain/export.py ../regional-gzip --check
```

Both published footprint editions and the road-join analysis use the [original street file](MOUNTAINSTREETS.md). Run those preparation steps before replacing the local street file or keep a separate input folder. The later street overlay can reveal further clashes. See the [whole-map checks](ROADNETWORK.md).

The Blood preparation reads 6,922,086 points and 829,962 ways from
[Geofabrik's December 26 Nevada data](https://download.geofabrik.de/north-america/us/nevada.html).
It bakes 533 occupied sectors with an overlap before indexing 4,153
neighborhood sections. Allow about 5 GiB of additional working space for
the temporary blocks. The index keeps two color dictionaries, heights,
surface material and measured development. Both the neighborhood survey and
road tables derive from © [OpenStreetMap contributors](https://www.openstreetmap.org/copyright)
under the [Open Database License](https://opendatacommons.org/licenses/odbl/1-0/).
See [the terrain credits](TERRAIN-BUILD.md#registration-and-surface-measurements)
for the other sources. No source imagery or capture is required to build
these numeric layers.

### Download prepared data

To skip the source bake, download the [December 2026 map layers](https://github.com/xberenguer/mini-world-blood/releases/tag/vegas-region-20261228) and the [outer building layer](https://github.com/xberenguer/mini-world-blood/releases/tag/vegas-outer-homes-20261228) with the command below. Run it from the project root against an existing, separate directory outside the checkout. It checks the size and SHA-256 of each archive and each decoded file. It refuses to overwrite an existing layer.

```sh
mkdir ../valley-layers
python3 -B tools/terrain/stage.py native ../valley-layers --supplements --homes --details
```

The [traffic, streetlight and pavement layers](REGIONALTRAFFIC.md#freeway-lighting-and-pavement) add 4,835,757 compressed bytes. For an offline install, add `--source /path/to/archives` with the five base archives including the [digest-named street file](https://github.com/xberenguer/mini-world-blood/releases/tag/vegas-residential-streets-20261228), `lots-77d78aeaddbc95ff33a7f6bc6965db311f7bed5b311ea8c671e2c20ac1a55eef/lots.bin.gz` and both hash-named supplements. Include [`mountain-details.bin.gz`](https://github.com/xberenguer/mini-world-blood/releases/tag/vegas-outer-details-20261228) at the archive root or omit `--details`. Omit `--homes` for the original footprint archive at `lots.bin.gz`. Omit all three flags for the six original layers. Place the verified contents in a separate prepared city directory. The browser uses the same decoded bytes in [an optional download](BROWSER.md#mountains-and-lake-mead).

The [private outer infill](OUTERINFILL.md) has a separate offline verification path and does not change the published downloads.

## Exploring the full rectangle

<a href="https://xberenguer.github.io/mini-world-blood/#view=1798507768074,-13700,600"><picture><source media="(prefers-reduced-motion: reduce)" srcset="https://xberenguer.github.io/mini-world-blood/gallery/regional-cliff215.webp?v=28r2"><img src="https://xberenguer.github.io/mini-world-blood/gallery/regional-cliff215.gif?v=28r2" alt="Headlights and red taillights cross the 215 through the old map edge in both directions at dusk." width="800"></picture></a>

[Cross the old boundary](https://xberenguer.github.io/mini-world-blood/#view=1798507768074,-13700,600) · [Full view](https://xberenguer.github.io/mini-world-blood/gallery/regional-cliff215-view.webp?v=28r2) · Normal speed · Dec 28, 2026 · 5:29 PM PST

[Explore the boundaries and replay guide](VALLEYPLAN.md)

Place the six uncompressed files beside the existing district files in
a separate test installation. Start the ordinary city window. On macOS,
choose **LV → Mountains & Lake Mead**. The browser has the same group in
**Destinations**. The 22 regional stops include [four new neighborhoods](OUTERHOMES.md), Cliff Shadows, Alexander and
Hualapai, Gilcrease Orchard, Las Vegas Motor Speedway, Railroad Pass,
Hemenway Valley Park and Boulder Basin. A destination changes the view
and keeps the selected time. Use a [dated replay](VALLEYPLAN.md) to see
a particular event. Choose **Central Strip** to return.
Panning remains manual. The camera can move
from `-37888` to `25088` horizontally and `-21504` to `19840` vertically
in display pixels. These limits leave the entire viewport on the map.

The 128 by 84 grid contains 10,752 sections of 256 by 256 source samples.
Up to 30 touch one view. The city keeps its existing terrain, moving
objects and clock. At the old edge the renderer combines both source
grids before the half-pixel camera sample and final ASCII fit. This
preserves roads on the same projection. It can leave changes in the
color of open ground, density of houses or local road detail. Check
[municipal coverage](MOUNTAINCOVERAGE.md) before claiming completeness.

A missing or corrupt main terrain, seasonal grid or road table keeps
travel within the ordinary city. Without the extra streets or neighborhoods
the valid terrain still runs at reduced detail. Keep incomplete downloads
out of active installations. Without `lots.bin` the five base layers still work. The six original files occupy about 734.6 MiB
uncompressed. With the two optional files the total is 744.8 MiB. The earlier five-file app peaked around 1.5 GiB in one cold proof.
This measurement includes the rest of the city and is machine-dependent.

## Native verification and handoff

The city and the extension have separate diagnostic arguments. Each writes
a complete, printable ASCII frame to `view-proof.ppm` in the test directory.
Save each result before running another command. An ordinary city proof
still rejects a position beyond its limits.

```sh
./projector --view-proof 1798479000000 0 600
./projector --mountain-proof 1798479000000 0 600
./projector --mountain-proof 1798479000000 -13700 600
./projector --mountain-proof 1798479000000 25032 -9710
./projector --mountain-proof 1781968220550 23490 -13372
```

At `3f1c2a8`, 1,712 Mac guards and 1,707 Linux guards passed with two and
seven platform skips, respectively. The two hosts matched 323 fixed
frames, including 32 regional cameras and times. Each passed the ordinary
406-frame ASCII survey. A separate 168-frame Mac navigation pass checked
all 11 new stops, the four corners, movement along each axis, Home and
one-pixel steps over each old edge. The signed Mac window and the Linux
Wayland compositor changed size, animated and restarted. A Linux virtual
machine provided that comparison.

### Open desert after dark

<a href="https://xberenguer.github.io/mini-world-blood/#view=1798419180000,25088,-21504"><img src="https://xberenguer.github.io/mini-world-blood/gallery/regional-desert-dusk.webp?v=28r2" alt="Ridgelines become silhouettes in the last light." width="780"></a>

[Watch twilight](https://xberenguer.github.io/mini-world-blood/#view=1798419180000,25088,-21504) · [Full size](https://xberenguer.github.io/mini-world-blood/gallery/regional-desert-dusk.webp?v=28r2) · Dec 27, 2026 · 4:53 PM PST

<a href="https://xberenguer.github.io/mini-world-blood/#view=1798452000000,25088,-21504"><img src="https://xberenguer.github.io/mini-world-blood/gallery/regional-desert-night.webp?v=28r2" alt="Faint dots mark exposed desert slopes after dark in an unlit corner." width="780"></a>

[Inspect unlit ground at night](https://xberenguer.github.io/mini-world-blood/#view=1798452000000,25088,-21504) · [Full size](https://xberenguer.github.io/mini-world-blood/gallery/regional-desert-night.webp?v=28r2) · Dec 28, 2026 · 2:00 AM PST

<a href="https://xberenguer.github.io/mini-world-blood/#view=1798479000000,25088,-21504"><img src="https://xberenguer.github.io/mini-world-blood/gallery/regional-desert-day.webp?v=28r2" alt="Morning light reveals the northeast corner of the survey." width="780"></a>

[Compare daytime](https://xberenguer.github.io/mini-world-blood/#view=1798479000000,25088,-21504) · [Full size](https://xberenguer.github.io/mini-world-blood/gallery/regional-desert-day.webp?v=28r2) · Dec 28, 2026 · 9:30 AM PST

The first printable dot needs a cell luma of 13. Unlit desert slopes
previously peaked at 12, leaving spaces even on steep ridges. The
[terrain renderer](../src/valleyrelief.blood) now lets exposed rock and
scrub reach 16. This is a shading choice based on the measured slope.
It adds no lamps and does not model the Moon. The adjustment fades out
near city ground and before the first visible artificial glow.

Compare the northeast corner at dusk on December 27, 2026, then at
2 a.m. and 9:30 a.m. Pacific the next day. Save each proof separately.

```sh
./projector --mountain-proof 1798419180000 25088 -21504
./projector --mountain-proof 1798452000000 25088 -21504
./projector --mountain-proof 1798479000000 25088 -21504
```

Against `5a639ba`, the 2 a.m. proof went from zero to 46,916 two-tone
cells out of 121,856. Mean displayed luma rose from 8.38 to 9.52 on a
0–255 scale. The southwest corner at `-37888 19840` went from zero to
37,267. The Mac comparison matched all 21 daylight views and preserved
the night frame at each former city limit and one display pixel beyond.
All 63 views passed the ASCII check on first draw and when held.

### Omarchy installation on December 28

The installed ARM64 build at `7aef1f6` loaded all five matching regional
files on the physical machine. The native suite passed 1,708 tests with
seven platform skips. The 406-frame check covered 49,473,536 cells. A
separate private Wayland test of the regional build dragged from the
Strip through the former edges to Lake Mead at `(25032, -9710)` and
Callville Bay at `(22136, -16342)`. Home returned to `(0, 0)`. The live
wallpaper ran at 2560 × 1664. Camera travel and matching file hashes
do not establish complete neighborhood detail or street alignment.

At pan `-13700 600`, the two directions of [CC 215 northbound](https://www.openstreetmap.org/way/663984376)
and [southbound](https://www.openstreetmap.org/way/663990935) cross the
old edge at display x = 1214 and approximately y = 786 and 816. Both
roads remain visible in the fixed frame. The rest of the valley still
needs individual checks of bridges, obstructions, lanes and local traffic.
Next, compare all crossings at night, include dated work zones where
verified and keep time-of-day estimates distinct from observed counts.

### Combined view checks on December 28

The regional scenes at `5a639ba` and the browser loader at `31a7644`
rendered the same 111 fixed views in macOS, Linux and WebAssembly.
These include both cycling jerseys at Calico Hills, traffic through
the CC 215 join, the train at Railroad Pass, the sheep at Hemenway
and quiet times when the visitors are gone. The native ASCII audit
checked 49,473,536 cells across 406 frames per host. Both window hosts
animated, resized and restarted. The browser checks covered camera
movement, held views, four boundary prompts, interrupted downloads,
an older worker and low memory. The optional regional files came from
the [December 28 release](https://github.com/xberenguer/mini-world-blood/releases/tag/vegas-region-20261228).

Next, address two far corners where the darkest night frames contain
only space glyphs. Preserve the unlit desert, the city lights and the
daytime relief. Check the northwestern beltway crossing and Gilcrease
Orchard separately before extending the public replays.
