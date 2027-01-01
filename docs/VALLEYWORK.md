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
| Strip traffic, signal queues and the Strip day in the watch guide | City integration | Keep these changes separate from terrain, with independent counts and frame checks. |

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

The table lists the December 28 desktop export with its residential
street file. Two other street files serve different steps.

| Street selection | Bytes | SHA-256 |
| --- | ---: | --- |
| Original footprint and road-join input | 1,665,044 | `009acc00dbc9a9b7d121dcc4cca4590998e6ad8b319199f0c6fbc78756fc0b59` |
| December 29 public `--streets` selection | 2,567,228 | `c2b1a870b511854a6db22d2f5992c605574e41a2e5a7f30263f375bd64fe8b1f` |

Use one street file at a time. Each digest identifies decoded bytes.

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
```

For the [December 29 expanded survey](MOUNTAINSTREETS.md#reproduce-the-expanded-edition),
leave the original file in `$survey` for the subdivision and circuit checks.
For the December 28 desktop export only, continue with the commands below
in a separate copy of that directory using the matching export tool.

```sh
# Keep a copy of the footprint preparation input before staging the desktop edition.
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
python3 -B tools/terrain/stage.py native ../valley-layers --supplements --homes --details --streets --infill --neighborhoods --pavement --ground
```

The [traffic, streetlight and pavement layers](REGIONALTRAFFIC.md#freeway-lighting-and-pavement) add 4,835,757 compressed bytes. For an offline install, add `--source /path/to/archives` with the five base archives, `lots-77d78aeaddbc95ff33a7f6bc6965db311f7bed5b311ea8c671e2c20ac1a55eef/lots.bin.gz` and both hash-named supplements. Include [`mountain-details.bin.gz`](https://github.com/xberenguer/mini-world-blood/releases/tag/vegas-outer-details-20261228) at the archive root or omit `--details`. Omit `--homes`, `--infill` and `--neighborhoods` for the original footprint archive at `lots.bin.gz`. Omit all optional flags for the six original layers. Place the verified contents in a separate prepared city directory. The browser uses the same decoded bytes in [an optional download](BROWSER.md#mountains-and-lake-mead).

The [expanded street edition](MOUNTAINSTREETS.md#residential-subdivisions)
adds 440,028 bytes to a normal compressed download. Omit `--streets`, `--infill`, `--neighborhoods`, `--pavement` and `--ground` for
the original. For offline installation, put the expanded
`mountain-streets.bin.gz` under
`mountain-streets-c2b1a870b511854a6db22d2f5992c605574e41a2e5a7f30263f375bd64fe8b1f/`.
This keeps the base archive in the root for older clients. Use a fresh output
directory. Only one decoded `mountain-streets.bin` is installed.

The [neighborhood release](https://github.com/xberenguer/mini-world-blood/releases/tag/vegas-rim-buildings-20261229) adds three independent files. The [pavement release](https://github.com/xberenguer/mini-world-blood/releases/tag/vegas-pavement-20261229) adds a fourth and the [open ground release](https://github.com/xberenguer/mini-world-blood/releases/tag/vegas-ground-20261229) adds a fifth. The [third city survey](https://github.com/xberenguer/mini-world-blood/releases/tag/vegas-city-depth-20261229) replaces only the city housing file. Use these paths within an offline archive directory. The directory suffix is the SHA-256 of the decoded file.

| Offline archive path | Download bytes |
| --- | ---: |
| `city-ground-3c47e267af70bbd1b9bdd2abf2b1ddd6405daa5bb7e8c36d2f23d232f8b2f2a4/city-ground.bin.gz` | 1,601,111 |
| `city-pavement-3119a94db010eb7c8a63c622da39e80310fdbd67f2a0e54ec99e59f82707b571/city-pavement.bin.gz` | 562,680 |
| `city-homes-a5b4924677bdf85d35ecfb849933a1d866b7c6607c9be1e86224e9857ee901f3/city-homes.bin.gz` | 1,589,613 |
| `mountain-infill-b60b37a0d99c10368983c01e4e17bf82f52b7ced43c56bb47927dbc52aa1bb2e/mountain-infill.bin.gz` | 332,470 |
| `mountain-roofs-5b6dca9cb5c23d0ff99592dd7fdc901d65bc0a861ad191d6e121e21660b3ee65/mountain-roofs.bin.gz` | 308,912 |

`--infill` adds [10,906 outlines](RIMBLOCKS.md) including the earlier [8,217](EASTBLOCKS.md).
`--neighborhoods` adds [the city survey](INNERBLOCKS.md) and [regional roof colors](ROOFCOLORS.md).
`--pavement` adds [measured daylight road colors](PAVEMENT.md).
`--ground` adds [daylight tones for open ground](GROUND.md).
To stage all three city files use `python3 -B tools/terrain/stage.py city ../prepared-city --pavement --ground`.
For the earlier nine-file installation, omit `--infill`, `--neighborhoods`, `--pavement` and `--ground`.

For the December 28 desktop edition, use the [earlier digest-named
street archive](https://github.com/xberenguer/mini-world-blood/releases/tag/vegas-residential-streets-20261228)
with its matching installer. The [private outer infill](OUTERINFILL.md)
has a separate offline verification path and does not change the
published downloads.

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

A [monthly VIIRS sample](https://www.arcgis.com/home/item.html?id=edabcbb5407547f5bc883018eb6e7986)
covers 15 arc seconds, about 375 × 463 metres here. A bright sample can
come from only part of that area. On open ground the night shader uses
it for a subtle change in colour below the first printable dot.
Developed areas, mapped road lights and moving vehicles retain separate
lighting. Look [south of the city](https://xberenguer.github.io/mini-world-blood/#view=1798516992000,10887,9262)
to see the effect along the I-15 corridor. The time and traffic form a
modelled replay. Local illumination and lamp output are estimates.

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

### Registered neighborhood streets on December 29

[Explore Sunrise Manor](https://xberenguer.github.io/mini-world-blood/#view=1798488000000,-512,-8064) · [Open the subdivision view](https://xberenguer.github.io/mini-world-blood/#view=1798488000000,-1024,7616)

The [street survey](MOUNTAINSTREETS.md#residential-subdivisions) at
`0441738` adds about 1,612 km without changing the city rectangle or the
traffic graph. Of 214,334 supplemental building centres, the count over
100 m from a mapped road fell from 23,458 to 2,642. This measures
proximity only. It cannot establish access, road condition or the number
of occupied homes.

At that revision 1,838 guarded tests passed on macOS and 1,833 on ARM64
Linux. Both audited 430 ASCII frames. Across the Mac, Linux and the local
WebAssembly worker, 19 complete RGB frames matched byte for byte. These
included one-pixel and whole-cell moves, two clock settings, returns to
previous positions, both far corners, an Anthem queue and Hemenway at
night. The web worker repeated each view and returned to live time.
All nine regional files unpacked from the staged site matched the native
files. The [download](https://github.com/xberenguer/mini-world-blood/releases/tag/vegas-outer-streets-20261229)
passed a second check of its compressed and decoded hashes after publication.

Next, separate missing structures on the older map from partially built
blocks in the expansion. Check outlines against existing roof samples,
curbs, trees, lights and dated imagery before adding any new roofs.

### Two parks and a crossing

The [McCullough Vista Park pass and Aliante crossing](OUTERHOMES.md) and
the [Cheyenne and Commerce queues](REGIONALTRAFFIC.md#cheyenne-avenue-at-commerce-street)
share the clock, streets and ASCII renderer. The play, ducklings and signal
timing are simulations. Each guide links to an active moment and gives
the source and limits of the model.

At `b2bef85`, macOS passed 1,851 guarded tests and Linux ARM64 passed
1,846. Both checked 430 printable ASCII frames. The Mac, Linux and the
locally staged WebAssembly worker returned the same bytes in all 24 full
frames, including clock reversals, pans, active and quiet scenes and the
city center. The worker repeated each frame and returned to live time.
All nine gallery outputs and 31 archived files passed the cell audit.
The signed Mac window presented 96 updates in 1.624 seconds across four
backing sizes. One submission interval exceeded 25 ms. These short runs
don't establish sustained frame rate.

Next, check how signals farther along each route respond to changed queue
spacing. Keep the same arrivals and test weekday and weekend traffic.

### Russell Road and Heritage Street

[Heritage Holidays](HERITAGE.md) shows a simulated cocoa handoff at the
Clark County Museum on the two published 2026 evenings. The
[Russell signal](REGIONALTRAFFIC.md#russell-road-at-grand-canyon-drive)
preserves the four approach schedules. Follow both cross streets as the
queues clear. Check the narrower crossing interval at Hualapai next.

At `eded8aa`, 1,858 guarded tests passed on macOS and 1,853 on Debian
ARM64. Both native runs audited 430 ASCII frames. Nineteen full frames
matched byte for byte across both systems and the staged web worker,
including both evenings, cleanup, pan and return, and six comparison
scenes. The worker replayed the same views and returned to live time.
The signed Mac window ran 96 updates over four backing sizes in 1.612 s.
One interval exceeded 25 ms. All six new gallery files and 31 archive
files passed the glyph audit.

The prior release at `f0d69c5` deployed the street survey and marina
and Anthem clips. The worker and WebAssembly program from Pages matched
all 19 native street test frames with the same pinned public maps.

### Eastern neighborhoods

The [eastern survey](EASTBLOCKS.md) adds 8,217 outlines. The old city
accounts for 8,201. Sixteen more sit on the adjoining terrain. This is
a gap count, with no assumptions about addresses or occupancy. The
installer checks the [separate numeric archive](https://github.com/xberenguer/mini-world-blood/releases/tag/vegas-east-buildings-20261229).
A public download on December 29 matched both the staged archive and
the decoded data. The gallery is a real 97-frame day at 15-minute steps.

The following checks used `07a06db` and the new archive.

* Passed 1,861 guarded tests on macOS and 1,856 on ARM64 Linux. Both
  checked 430 ASCII frames. All 43 full frames matched the staged
  WebAssembly worker. These included half steps, the old eastern camera
  limit, summer and winter mornings, noon, evening, night, leap day,
  a year change and repeated locations. The worker replayed every view
  and returned to live time.
* Passed 77 additional web and regional guards, 113 preparation tests,
  48 worker tests, seven gallery files and 31 archive checks. All ten
  layers matched after conversion from the site to the native layout.
  Ten views without the file matched the prior executable. Short, oversized,
  linked and damaged files all left the prior scene intact.
* One signed Mac run presented 96 updates across four sizes in 1.618 s
  with one submission interval above 25 ms. The desktop restarted with
  the same camera and the optional tour off.
* In an isolated Mac timing run, 120 measured frames after 30 warmups
  averaged 0.14 ms while stationary at `7226 1408` and 4.99 ms panning
  from `6034 1408` toward the eastern limit. Crossing the join averaged
  6.44 ms, with a 29.1 ms worst frame. These cover the renderer only.
  The new survey uses 422,276 bytes and its optional inner tile cache
  adds 7.5 MiB when used.

Next, look for clear sites beyond the original city on all four sides.
Use newer imagery where a 2021 classification missed subsequent
construction. Keep surveying open industrial land separately from homes.
Profile the long frames when the view crosses a tile or the sun changes.

### Blue Diamond and Warm Springs

The [post office](BLUEDIAMOND.md) has a Saturday pickup before the
counter closes. A neighbor helps lift a large parcel. The visit is
simulated during published service hours. The [Cimarron signal](REGIONALTRAFFIC.md#warm-springs-road-at-cimarron-road)
releases both directions on Warm Springs. Queue lengths and timings
remain estimates. The guide lists the count gaps along both streets.

Checked `d34d0e8` against the eastern building archive and expanded streets.
All 22 full frames matched on Mac, ARM64 Linux and the staged browser
worker. The tests included a return to the same instant after moving,
single-pixel offsets, the end of counter hours, both signal phases
and a return to the central Strip. The worker also replayed each frame and went
back to live time. Both native hosts passed 430 ASCII frames. Guarded
release tests passed 1,867 on Mac and 1,862 on Linux. All ten regional
files survived the browser to native conversion. The gallery verified
six new files and all 31 archive files. The signed Mac app submitted
96 updates across four sizes in 1.616 seconds. One interval exceeded
25 ms. The replacement desktop held its previous camera.

The [preceding web release](https://github.com/xberenguer/mini-world-blood/actions/runs/52433838277)
passed all five new public animation downloads and 19 hosted worker
replays against native frames. Next, check the two pedestrian crossings
on each axis at Carey and add a weekend stop at Pumpkin Park.

### Carey and Pumpkin Park

At [Carey](REGIONALTRAFFIC.md#carey-avenue-at-north-las-vegas-boulevard),
the four marked exit crosswalks no longer act as a second set of red
lights for vehicles. In Henderson, [Pumpkin Park](PUMPKINPARK.md) has a
garden with a Saturday harvest and a volunteer shift. The location and
public hours come from the city. Visits and activity are simulated.

Checked `3bcf8d0` using the public maps. The 26 whole frames matched
across macOS, ARM64 Linux and the staged WebAssembly worker. Checks
included the garden before opening, Saturday, Sunday, volunteer day,
rewind, an odd pan, both streets, the first eastern houses and the
central Strip. The worker also repeated the views and returned to live
time. A change farther up the boulevard at `-512 -8064` traced back to
two through routes leaving Carey. The returning vehicles were unchanged.

* 1,871 guarded release tests passed on macOS and 1,866 on Linux.
  Both hosts passed 430 ASCII frames.
* All ten regional files matched after conversion. Six new gallery files
  and the 31 archived examples passed their printable-cell checks.
* The signed Mac window submitted 96 updates across four sizes in 1.651 s
  with one submission interval over 25 ms. Restart preserved the camera.

Next, compare Deer Springs and Water Street, then check the stop lines
at Spring Mountain and Sands against actual approach geometry.

### Winter stops and the east-side replay

[Seastrand Park](SEASTRAND.md) has a seasonal tree collection. The
[traffic notes](REGIONALTRAFFIC.md) explain the final crosswalk checks
at Deer Springs and Water Street. The [eastern street](EASTBLOCKS.md)
can now load its extra houses without a detour. A direct replay on the
old limit offers **Explore farther** after the smaller survey arrives.

On `bdf8aef` all 28 full frames matched on Mac, ARM64 Linux and the
staged WebAssembly worker. The set includes opening dates, empty and
occupied lots, both crossings, nighttime and three odd offsets. Both
native hosts checked 430 ASCII frames. Guarded release tests passed
1,875 on Mac and 1,870 on Linux. All ten regional files matched after
conversion. Nine new gallery files and 31 archive examples passed.
The signed Mac app submitted 96 updates across four sizes in 1.629 s,
with one submission interval above 25 ms. It restarted at the held view.

In an isolated Chrome session with the new interface and the published
eastern data, canceling the offer made no regional download. Accepting it
kept the camera at `7226 1408` and the same clock offset. Both time
buttons, click to move, animation, resize, live time and Home passed.

Next, check street and hotel changes against the dated evidence on
Las Vegas Boulevard. Compare east-side building colors to measured
samples and leave unverified locations on their existing palette.

### December 29 · The Strip in three places

[The Mirage site](GUITAR.md) now moves from closure through slab, decks,
glazing and exposed steel. Follow the [Sands queues](SANDS.md) north to
the four approaches, or [watch a wave](MANDALAY.md) at the south end.
The new materials and movement use the existing Blood projector.
The weekly sequence uses 129 dates. The opening date remains
uncertain, so the job stays at the last observed shape.

Revision `3cd1dea` passed 1,887 macOS and 1,882 Linux release guard tests.
The two hosts and a staged WebAssembly worker produced 28 identical RGB
frames, including shifted views, daylight, night, dates before closing,
rewind, crest and off-season. The worker repeated each frame, checked
every character and returned to live time. Both native checks covered
430 frames each. The six new gallery recipes passed printable mask checks
and the 31 archive checks passed. The signed Mac window animated and
resized on restart. The central Strip kept its camera on activation.

Next, expose full coverage at the first browser view. Check the large
roads-only gaps in the original west, Summerlin, south and north sheets
against the current outlines and imagery. Revisit the steel crown, reclad
and crane when new site photographs establish the next construction stage.

### Original neighborhoods and the four edges

[Seven city blocks](INNERBLOCKS.md) show the new streetscape through the
day. The [four outer crossings](RIMBLOCKS.md) use the same clock, building
spans and shadows. The smaller browser download carries the city outlines
and the nearby shadow casters. It can show all 41,279 city buildings
before a visitor chooses the full map. On the Summerlin edge a car used
to disappear on Alexander Road without the mountain download. The two
maps now share the same in-bounds registration for Alexander and CC 215.

The release adds 33,078 outlines on the old sheets and 2,689 beyond them.
All 1,354,653 tested projected positions cleared the existing structures,
sun receivers and protected areas. These numbers measure the accepted
geometry. Some developments still lack outlines. Check the acquisition
dates and the rejection counts before interpreting an empty parcel.

* Release guards passed 1,926 tests on macOS and 1,921 on Linux. Each host
  passed 505 ASCII frames covering 61,537,280 cells. On macOS both launches
  completed 96 updates at four backing sizes, with a matching return frame.
* All 68 fixed views matched byte for byte across macOS, Linux and
  WebAssembly. All 51 in-city views also matched the smaller browser
  download. Browser checks covered six window sizes, the download prompt,
  the clock, navigation, the return to live time and the home camera.
* Passed 79 browser bridge checks, 51 worker tests, 173 terrain tests and
  the 31-file gallery audit. Verified 17 additional files rendered for the
  site. All three [release archives](https://github.com/xberenguer/mini-world-blood/releases/tag/vegas-rim-buildings-20261229)
  matched their published hashes after download.

Next, compare mapped pavement colors at the same addresses, verify street
traffic and crossings, and investigate the remaining rejected outlines.
Keep the [shared desktop checks](../AGENTS.md#keep-a-managed-desktop-current-across-machines)
in the handoff after each merge.

### South Strip rides and Flamingo crossings

Look for [six new replays](EVENTS.md#rides-and-crossings). Taxi trains
crest the Big Apple Coaster, two trams pass near Luxor, and friends wave
from the bridge at MGM Grand. On Flamingo, follow the brake lights at
Howard Hughes, two through signals above I-15 and Route 202 passengers
at the Rio and Valley View stops. The guides distinguish mapped paths,
timetable data and operating hours from simulated visitors and signals.

Both releases passed 505 ASCII frames, with 1,952 guarded tests on
macOS and 1,947 on Linux. The 48 fixed views matched macOS, Linux
and WebAssembly, including 44 city views that also matched without the
regional download. Two window launches animated through four backing
sizes. Home matched after the four corners and the Summerlin boundary.
Verified 24 distinct website files and 31 repository gallery files.
The Howard Hughes and I-15 crossings matched the pinned Nevada extract.
Both Route 202 curbs matched the 238 westbound and 242 eastbound RTC
templates checked against the published schedule.

Next, inspect eastbound lane placement on West Flamingo, prepare the
street material study and revisit the TI boardwalk on the north Strip.

### Treasure Island after class and the eastbound bend

The two ships at [Treasure Island](COVE.md) frame an evening walk and a
stop for photos near Gilley’s. The guide separates the 2025 ceremony
example from the current activity. On [Flamingo](FLAMINGORAMPS.md#eastbound-onto-the-deck)
eastbound cars follow the mapped bend as they approach the freeway.
In a 22-cycle replay the new alignment preserved the 423 recorded
vehicle and lane pairs, crossing times, brake states and westbound paths.
All 303 front ends crossed the signal line during the permitted phase.
The remaining four isolated road-mask misses are documented in the guide.

The release passed 1,960 macOS guards and 1,955 Linux guards and
505 printable ASCII frames on each. All 40 selected views matched the
browser and both native builds, with 36 city views also matching before
the outer map download. Each Mac launch passed 96 animated updates at
four backing sizes and both navigation tests returned to Home. The
gallery check covered 11 website files and 31 committed files.

Next, verify the seven-sheet asphalt layer against both browser downloads
and the two native hosts. Check the Palazzo arrival loop, timed Route 202
calls and the unfinished tan parcels before broadening the material pass.

### Surveyed daylight pavement

[Seven city surveys](PAVEMENT.md) now have 933,899 measured road samples.
The 562,680-byte archive reinstalled from GitHub with the same SHA-256 as
the tested file. At native resolution, the east and west night controls
and central Strip control were unchanged. Both city downloads now give
the worker and renderer a build ID when staged with the pavement file.

The release passed 1,963 macOS and 1,958 Linux guards, 79 browser guards,
53 worker checks and 200 preparation tests. The native hosts each passed
505 ASCII frames. All 85 fixed views matched across macOS, Linux and the
full browser, including the 68 views shared by the smaller download.
Two window launches each animated 96 updates through four backing sizes.
Home repeated after travel in both directions. Three browser entry paths
passed the regional prompt, navigation, time, resize and live clock checks.
The gallery passed 13 hosted crops and 31 archive files.

Next check the same samples with the deployed worker. For the remaining
pale ground, exclude roof edges and living vegetation before comparing
the clear ground samples. Leave the night exposure and original source
bytes in place.

### A drive, a crosswalk and an arena

The [Palazzo arrival](PALAZZO.md), [Flamingo buses](STRIP202.md) and
[Horseman’s Park](BARRELS.md) bring the [guide](EVENTS.md) to 189 entries.
The arena comes from the other machine’s published change `25595bb`.
Register it once as the valley loads. Keep the newer Silverado forecourt
and extended shadow bounds. The live city uses the normal clock. Use
the May 8, 2026 replay for the rodeo.

All 1,869 departures matched the published GTFS calendar in the test
period. A check of 85,103 passing positions found no bus overlaps, and
145,255 successive measurements showed no sideways drift at a stop.
The bus times are scheduled. The passing cars and the rides are simulated.

The release passed 1,978 macOS and 1,973 Linux guards, with 525 ASCII
frames on each. The native hosts and the full browser matched all 48
tested views, including 44 on the smaller map. Two Mac launches each
ran 96 updates across four backing sizes. Home repeated after two-way
travel. Under simultaneous builds, one window submission took 348 ms.
Recheck timing separately from builds before drawing a performance
conclusion. The gallery verified 30 Pages files and 31 archived files.

The browser release from `8084936` matched the tested 48 full and 44
city views again using the published code. Check the later pavement
release when it reaches Pages, then compare the new arena and bus clips.

### Open ground in the original city

[The survey](GROUND.md) covers 3,712,869 of 11,951,443 eligible samples.
Use the stronger local observations only where the aerial registration,
land use and adjacent readings agree. Keep broader estimates at half
strength or less. Even a good ground sample cannot identify the use of
a property. The daylight-only change preserves the original surveys
for registration and the same lamp samples at night.

The 1,601,111-byte download from GitHub reproduced the tested file.
The release passed 1,981 macOS, 1,976 Linux and 80 browser guards, 54
worker tests and 225 preparation tests. Each native host passed 525
printable-ASCII frames. All 74 fixed views agreed across both native
hosts and the full browser. Every one of the 70 city views matched the
smaller installation. Two Mac launches each ran 96 updates at four
backing sizes, then the return to Home matched. Three Chrome entry paths
passed regional consent, navigation, resizing and live clock checks.
The gallery verified 18 Pages files and 31 archive files.

Next compare the deployed ground release against the same camera list.
Validate the next house survey independently of the ground, road and
visible tree masks. Check crossing the regional boundary in motion with
that survey before promoting the pan optimization.

### Another 1,921 measured city buildings

[Summerlin and two more cameras](INNERGAPS.md) show where the second
survey fills gaps. The city now has 43,200 additional-layer outlines,
34,999 more than the original east survey. All 226,076 earlier spans
remain. The 1,398,955-byte GitHub download reproduced the tested bytes.
Twelve earlier day and night views matched when the new program read
the previous file.

With the new file, all 84 full views agreed across macOS, Linux and
the local browser build. All 80 city views agreed on both download
sizes. Passed 1,983 Mac, 1,978 Linux and 81 browser guards, 54 worker
and 238 preparation tests. Both native builds checked 525 ASCII frames.
The gallery verified 22 Pages files and 31 archive files. The three
Chrome entry paths exercised regional consent, resize, navigation and
time controls. Both Mac launches animated for 96 updates across four
backing sizes, and returning Home matched the reference.

The preceding pavement deployment also matched all 85 full and 68 city
views. Next verify this release on Pages, measure a diagonal pan across
the city boundary and check remaining clusters where a projected eave
touches another building or a curb. Keep any ambiguous plot open.

### Dragging from the city into the region

The renderer spends at most one spare section per otherwise cached frame
on the nearest terrain along the current drag. It leaves occupied slots
alone. Releasing the mouse, teleporting, changing a survey or refreshing
a minute still uses the regular drawing path. No extra terrain storage,
tour or camera movement is required.

All 47 camera frames matched on Mac, Linux and the full browser build.
The smaller download reproduced all 24 city frames. Both native builds
checked 525 ASCII frames. The guard counts were 1,990 on Mac, 1,985
on Linux and 81 on the browser, plus 54 worker tests. Both platforms
completed the original tour check and the new regional motion check.
In Chrome, each of eight mouse drags reported 12 distinct intermediate
positions, including east and west returns, diagonal movement and Lake
Mead. Both Mac launches animated for 96 updates across four backing sizes.
[Timing and reproduction](PERFORMANCE.md#regional-camera-motion) cover
the deliberate long jumps separately.

The previous Pages release used 999,039,870 bytes of served files.
The next release exceeded the project limit. Test stronger lossless
compression for large gallery stills only. Accept a replacement only if
every decoded pixel matches, including alpha. Two large posters saved
1,233,140 bytes in a focused run. Six failure and success checks passed.
Keep the original release cap and report the actual remaining space.
Next confirm the hosted site, then add the third measured housing survey,
new rides and the eastern intersection.

### Six more stops from the Strip to Hollywood Boulevard

On December 29, 2026 the [replay guide](EVENTS.md) reached 195 places.
Try the [Fly LINQ return line](LINQ.md), [late RV arrivals](CIRCUS-RV.md),
[Big Shot](BIGSHOT.md), [balls crossing the range at Topgolf](TOPGOLF.md),
[the SX at Blue Willow](WILLOWSX.md) and [drivers waiting at East Desert
Inn and Hollywood](REGIONALTRAFFIC.md#east-desert-inn-road-at-hollywood-boulevard).
The guides give the sources and separate observed geometry, hours and schedules
from simulated riders, loads, turn choices and timing. The regional stop needs
the full survey. Check both sides of the SX median and the quiet ride and
range times after any change to the city clock.

The shared native builds passed 2,022 guarded tests on macOS and 2,017 on
Linux. Each verified 525 printable frames. The city and full browser downloads
agreed at 42 positions. All 67 full views matched on Mac, Linux and WebAssembly,
including repeat browser draws. The two window runs exercised 96 updates
each, four backing sizes, menus, camera and clock actions, followed by a
fresh process. The worker passed 54 checks, the WebAssembly guard suite
81 and terrain tools 238. The focused gallery verified 43 files plus all
31 survey examples. Scalar comparisons now include registered pavement,
ground and roof layers in the reference render. No map or illustration
bytes are in this change.

Next, check the published gallery and leave room in the Pages budget for the
next building and terrain surveys. Keep the real street and solar work shared
with the Los Angeles pilot.

### A smaller terrain transfer with the original elevation grid

The December 29 Pages build packs successive blocks of 65,536 terrain
samples. Each block separates the four byte lanes, stores differences
modulo 256 and resets all four accumulators. The final block is shorter.
Staging reads through gzip EOF, decodes into the original order and
checks the full SHA-256 before changing the consent text. The original
release archives and native staging commands keep their existing formats.

The 352,548,900-byte terrain grid took 147,988,809 compressed bytes, down
from 238,701,002. This saves 90,712,193 bytes, including the whole plateau
and mountain profile. A full transfer now asks for about 353 MB. Decoded
Wasm memory is unchanged. The worker keeps a pair of 256 KiB buffers and
passes each reconstructed block to the usual Blood loader. A page without
the new marker still requests the original archive. Reload if an older
tab needs to fetch a missing archive after deployment.

Two independent packs agreed byte for byte. All 56 worker tests and 242
terrain tests passed. The full browser load requested the packed URL and
matched all 67 native checks including the new events. Chrome exercised
consent, animation, eight full-map drags, resize and return
to live time. Next, verify the hosted download and the six new replay stops.

### Third city survey along empty streets

The [next housing survey](INNERDEPTH.md) keeps the geometry of 43,200 buildings
and adds 6,543 whole outlines. Of these, 685 come from eligible clusters on
named streets and 5,858 pass a screen-space visibility check for neighboring
roofs at different depths. The [public numeric file](https://github.com/xberenguer/mini-world-blood/releases/tag/vegas-city-depth-20261229)
is 1,589,613 compressed bytes. A fresh download matched the tested copy.
The city and full valley use the same file. Its uncompressed SHA-256 is
`a5b4924677bdf85d35ecfb849933a1d866b7c6607c9be1e86224e9857ee901f3`.

The Mac ran 2,022 tests and Linux ran 2,017. Each passed the 525-frame
ASCII check. All 87 fixed positions and times matched the browser worker
byte for byte, including 62 that also fit the smaller city. Six day and
night views on each of the two older surveys remained unchanged in native
replays. Browser tests covered eight continuous drags, window resizing,
live time and the return to the Strip. The two native restart runs each
drew 96 moving frames at four backing sizes. The signed app also passed
that check, with one frame submission gap of 40 ms. The 258 terrain tests,
81 browser guards, 56 stream checks, nine selected gallery files and the
31-file gallery archive passed.

Next, examine places such as Briar Knoll where the projected building would
hide a sidewalk. Check road elevation and foreground depth there before
admitting more outlines. Retain drainage basins and confirmed open ground.

### A smaller elevation download for the two cities

The hosted survey now groups the four byte channels into blocks of 24
rows. The first row predicts from the west. Later rows predict from the
north, and the low elevation byte also records changes in the slope. The
viewer restores each block before Blood sees it. A previous d1 site and
an unpacked site still load through their original paths.

The rehearsal transferred 121,307,013 compressed bytes for the elevation
grid, down from 147,988,809. All 352,548,900 decoded bytes matched the
survey. The five preparation checks, 57 stream tests and 87 repeated
browser views passed. The test used the actual chunk decoder with both
fragmented streams and multiple blocks arriving together.
