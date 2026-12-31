# The Mojave from Earth

[Open Earth](https://xberenguer.github.io/mini-world-blood/earth/) · [Download the 200 m globe with 96 skies](https://github.com/xberenguer/mini-world-blood/releases/download/barcelona-daylight-20261231/Earth.html) · [Get the native supplement](https://github.com/xberenguer/mini-world-blood/releases/download/earth-mojave-200-20261230/earth-mojave-200.bin)

| February 5 · storm | February 12 · break in the clouds |
| --- | --- |
| <a href="https://xberenguer.github.io/mini-world-blood/earth/#view=1707170160000,35100000,-117000000,560000,1"><img src="../gallery/weather-earth-mojave-storm.webp" alt="A connected cloud deck over the mountain passes and the basin" width="100%"></a> | <a href="https://xberenguer.github.io/mini-world-blood/earth/#view=1707774960000,35100000,-117000000,560000,1"><img src="../gallery/weather-earth-mojave.webp" alt="Los Angeles, Las Vegas and the desert between them emerge under scattered cloud" width="100%"></a> |

These two views look down from 560 km at 21:56 UTC. Click a picture to open that date in the Earth viewer. Come closer for the breakwaters or look east across the valley toward Lake Mead.

| Santa Monica Bay and the harbor | Las Vegas Valley and western Lake Mead |
| --- | --- |
| <a href="https://xberenguer.github.io/mini-world-blood/earth/#view=1707774960000,33940000,-118408000,76000,1"><img src="../gallery/weather-earth-harbor.webp" alt="The Pacific coast curves toward the breakwaters beyond Palos Verdes" width="100%"></a> | <a href="https://xberenguer.github.io/mini-world-blood/earth/#view=1707774960000,36114200,-115172800,450000,1"><img src="../gallery/weather-earth-valley.webp" alt="The city lies between mountain ranges with the reservoir to the east" width="100%"></a> |

With the optional EMJ1 survey, choose **Los Angeles**, **Las Vegas** or
**Mojave Desert** on the [Earth page](EARTHVIEW.md). Try 12 February 2024
at 21:56 UTC to see the harbor, the mountain passes and the urban edges
in the sunlight. At the same time on 5 February much of the ground is
under a cloud deck. The land stays in place beneath the moving camera.

The 384 × 320 km footprint runs from easting 320,000 to 704,000 and
northing 3,712,000 to 4,032,000 in WGS 84 / UTM zone 11N. It includes
the I-15 drive from Las Vegas to LA. **Only western Lake Mead lies inside
the survey.** Water and built-up areas reflect dominant land cover in 2021.
Shorelines can change. Vegetation and snow are seasonal estimates for
2020–25. Night lights summarize five months in 2025. None of these
surveys supplies observations of the selected day.

## Follow the ridges at 200 m

At 86 km altitude, look for the smaller spurs descending from the pale
summit. These are native 128 × 74 cell crops of the same
[San Gabriel Mountains camera](https://xberenguer.github.io/mini-world-blood/earth/#view=1798480800000,34289000,-117646000,86000,0)
at 18:00 UTC on 28 December 2026. The clock, sun and camera stay fixed.
Clouds are off to expose the slope shading.

**800 m regional terrain**

![Broad shaded slopes around Mount Baldy at 800 m spacing](../gallery/earth-detail-baldy-800.webp)

**200 m regional terrain**

![Smaller ridges and ravines around Mount Baldy at 200 m spacing](../gallery/earth-detail-baldy-200.webp)

The optional `EMD1` survey adds measured heights, dominant cover, a red
reflectance code and typical night radiance across the same rectangle,
including sites far from roads. The transition begins below 320 km
altitude and reaches full strength at 104 km. Zooming further magnifies
these samples. The [regional viewer](MOJAVE25.md) has separate, finer
relief layers. The weather pictures above use the 800 m edition.

Open **Explore Earth** to see which survey is available. A page built
with the 200 m layer can fetch it from its own site while approaching
the region below 500 km. An offline build can carry the same compressed
bytes. With the 800 m survey alone, or after a failed transfer, choose
the verified earth-mojave-200.bin in that panel to add it for this tab.
The browser reads this file locally and keeps the current camera and
clock. The 800 m terrain remains usable on a missing or damaged file.

## Watch the Strip on approach

[Open the 98 km night camera](https://xberenguer.github.io/mini-world-blood/earth/#view=1798513200000,36114200,-115172800,98000,0)
at 03:00 UTC on 29 December 2026. The cloud layer is off for this
comparison. Look for the north–south chain of bright commercial lights,
the darker airport and the gaps between neighbourhoods.

**Former orbital exposure at 98 km**

![The former globe exposure spreads amber light across Las Vegas](../gallery/earth-detail-vegas-orbit.webp)

**Same 800 m survey and clock with the closer exposure**

![The bright Strip and east–west roads emerge from darker surroundings](../gallery/earth-detail-vegas-800.webp)

**Same exposure with the optional 200 m supplement**

![Closer-spaced survey sites resolve additional gaps around the Strip](../gallery/earth-detail-vegas-200.webp)

The previous globe display saturated many built-up cells at the same
brightness. The camera now eases from the orbital response at 560 km
to the geographic desktop's lamp curve at 104 km. It follows the
logarithm of altitude so in and out gestures cover the same sequence.
The distant 15 km light halo also recedes near the survey boundary.
Below 104 km this viewer keeps the last measured lamp response.
The detailed desktop can bring in finer local street lights separately.

The three crops share column 192, row 82 and a 128 × 74 character
window. On the 800 m survey, the fraction of displayed pixels above
or equal to 125 on an 8-bit weighted RGB scale fell from 40.16% to
1.15%. The optional 200 m survey gives 1.31%. These figures describe
the display using 0.2126 R + 0.7152 G + 0.0722 B. The mapping is a
visual approximation of median satellite radiance. It cannot locate
individual lamps or report which businesses are open.

The same gallery command below regenerates all three views. It checks
the old full frame against the original public PPM before cropping.
The near lamp responses for land, buildings and water add 2.2 MiB of
memory to the 800 m layer and use the existing survey bytes. A camera
change reuses them while the UTC instant stays fixed. Full daylight
and the 560 km weather comparisons retain their earlier output.

### Night replay and timing checks

The 98 km Vegas frame matched on macOS, Linux and in the WebAssembly
worker, with and without the supplement. A headless Chrome run also
checked the reverse zoom. With clouds on, the layer selected for
22 February 2023 at 05:46 UTC gave the same RGB bytes from the eight
comparison records and the full hourly archive on macOS.

### Work skipped beneath the visible layer

At full coverage the renderer can use the 200 m surface directly. The
800 m survey still sets the shoreline and urban fades near the edges.
Where the 800 m layer has a gap, its dry terrain still falls back to
the global colour. Terrain and local weather share one UTM projection
per ray. A complete set of four satellite samples replaces the cloud
model at that point. The cloud, eclipse and ASCII passes retain their order.

These timings compare the same 200 m views before and after this change
in milliseconds. The night camera is the Strip at 98 km, daylight is
Mount Baldy at 86 km, and the [storm camera](https://xberenguer.github.io/mini-world-blood/earth/#view=1707170160000,35100000,-117000000,112000,1)
is at 112 km on 5 February 2024 at 21:56 UTC.

| Viewer and camera | Cold | Held | Gesture | Settled pan |
| --- | ---: | ---: | ---: | ---: |
| Native, night | 513 → 545 | 439 → 332 | 24.7 → 20.0 | 454 → 295 |
| Native, daylight | 448 → 352 | 335 → 212 | 25.7 → 17.4 | 343 → 219 |
| Native, storm | 2048 → 1061 | 844 → 911 | 52.4 → 64.3 | 858 → 989 |
| Worker, night | 435 → 383 | 275 → 220 | 26.5 → 19.5 | 318 → 221 |
| Worker, daylight | 417 → 331 | 240 → 154 | 23.1 → 17.2 | 245 → 156 |
| Worker, storm | 1231 → 927 | 883 → 698 | 63.5 → 52.1 | 876 → 702 |

The native Earth test paired three process starts per revision,
reversing the order on the middle run. Its cold column gives the median
including local reads and ASCII conversion, excluding PPM output.
The worker test used one local Node process per revision and camera.
Its cold value starts after worker startup and includes the first
supplement request and decode. Each process measured seven frames per
warm condition. Warm columns give medians. A held test explicitly asks for
another frame at the same UTC. The page can stay idle between requests.

Pans move east in 0.004° steps. Gestures use the existing 4 × 4 preview
sampling and the full printable grid. A settled frame samples every ray.
These measurements on a shared Mac exclude network and screen presentation.
They apply to the Earth viewer. The desktop city camera has a separate
renderer. Other builds ran during these measurements. Individual trials
varied widely, particularly the 800 m control. The worker improved on all three
200 m cameras. The native storm took longer on warm frames in this run
and native cold night startup also varied. Cloudy frames still take much
longer to draw than clear ones.

On macOS, all 113 full PPM checks matched the earlier renderer. The
cases include all four edges, the date line, both poles and an eclipse.
The worker comparison matched all 138 full RGBA frames, including
gestures and returns, with and without the supplement. To repeat a worker
sequence, run the following on each page built with weather and detail.
Use `vegas`, `baldy` or `storm` and select either 200 or 800.

    node tests/earth-detail.cjs "$out/Earth200.html" --measure storm 200

The first number after each frame label is the worker time in milliseconds.
The second includes any local file retrieval and is the one used above.
Compare the `rgba` lines between builds for exact change detection.
The [four-column cloud test](EARTHCLOUDS.md#reusing-the-four-measured-columns)
measures a subsequent change against this version.

## Rebuild and verify the supplement

Use the same MJV1 as the 800 m conversion below. Keep the [source
credits](#source-credits) and [regional notices](REGIONAL-TERRAIN.md)
with the numeric derivative. All output paths must be outside the
checkout. The following commands expect earth-mojave.bin in the output
directory and earth.bin in the maps directory.

    python3 -B tools/pack_earth_detail.py "$maps/mojave.bin" "$out/earth-mojave-200.bin"
    python3 -B tests/earth-detail.py --compare "$maps/mojave.bin" "$out/earth-mojave-200.bin"
    python3 -B web/earth/assemble.py "$out/earth.wasm" "$maps" "$out/Earth200.html" \
      --mojave "$out/earth-mojave.bin" --detail "$out/earth-mojave-200.bin"
    node tests/earth-detail.cjs "$out/Earth200.html"

The stage command below accepts the same optional `--detail` argument.
For native views put both regional files beside earth.bin. Run
the projector from that directory. To reproduce the public pair,
set `maps` to that same directory.

    "$projector" --earth-view 1798480800000 34289000 -117646000 86000
    bash tools/gallery.sh render --earth-detail "$maps" "$out/earth-controls"
    bash tools/gallery.sh check --earth-detail

The 12,288,068-byte EMD1 output has SHA-256
`39c8dd6d2d246b55f56c6714d7cf7bc1399efc3a3efc33c362477a99d0c07968`.
The test build transferred 3,800,609 bytes at gzip level 6. The decoded
survey and lighting cache together need about 23.4 MiB before temporary
transfer buffers. The worker lights only nearby 32 × 32 tiles, reuses
them while panning and invalidates them when UTC changes.

The 34 Earth guards passed on macOS and Linux. Including the five
web camera tests, the Mac camera check passed all 39. The two full
2560 × 1664 PPM images matched byte for byte on those systems and
after reconstructing RGB from the WebAssembly worker. The headless
browser test covered the close camera, a denied transfer, recovery
with a local file and the original camera and weather controls.
The recorded grid sizes and platform checks apply to this edition.

| Baldy camera | Full PPM SHA-256 |
| --- | --- |
| 800 m | `5575aee76091c435eaff3b5cdd40609205d630c5140c328780b583ccbda81d92` |
| 200 m | `c799d1b24caccf74bbcf17ee7a1730d1ad5ddc5c7ca9c63daa60fe847cde2f59` |

### What the 200 m layer preserves

The independent comparison reads each original 64 × 64 source tile.
All 3,072,000 sites match the four retained MJV1 fields exactly.
Heights range from −86 to 3,720 m. The source's second cover class and
mixture fraction are omitted. Vegetation and snow still interpolate
from the four seasonal vegetation anchors and twelve monthly snow
fields in the 800 m layer. The 200 m shading uses the measured grade
between adjacent sites, the same solar clock and a level water surface.
The 200 m grid spacing does not increase the optical or radiance
resolution of the [source instruments](MOJAVEPACK.md#source-measurements-and-limits).

The header contains sixteen little-endian 32-bit words. They encode
EMD1, version 1, header length 64, EPSG 32611, northwest corner
320000 and 4032000, width 1920, height 1600, 200 m spacing, four
planes, the MJV1 and EMJ1 checksums, the cover and radiance years
2021 and 2025, and two zero words. Each byte plane runs west to east,
then north to south. Decode the first two as the low and high bytes
of a ZigZag-encoded height difference. Accumulate from zero at the
start of each row and subtract 512 m from the cumulative level.
Plane three stores night light. Plane four stores the high nibble
of the source reflectance byte and the low nibble of the dominant
cover byte. The trailing little-endian CRC32C is 0xe1b1060d.

## Rebuild from the public numerical survey

Use Python 3.11+, NumPy and the pinned [MJV1 file](MOJAVEPACK.md).
The converter reads the local survey without contacting a service.
Choose a new destination outside the repository.

```sh
python3 -B tests/earth-mojave.py
python3 -B tools/pack_earth_mojave.py "$maps/mojave.bin" "$out/earth-mojave.bin"
python3 -B tests/earth-mojave.py --compare "$maps/mojave.bin" "$out/earth-mojave.bin"
python3 -B web/earth/assemble.py "$out/earth.wasm" "$maps" "$out/Earth.html" \
  --weather --mojave "$out/earth-mojave.bin"
```

Omit `--weather` to use only the global atlas and regional ground.
The [hosted and offline build instructions](EARTHVIEW.md#build) also
apply. To use an existing observation archive with a new site directory,
run the following command.

```sh
python3 -B web/earth/stage.py "$archive" "$out/earth.wasm" "$site" \
  --mojave "$out/earth-mojave.bin"
```

The 3,264,068-byte output has SHA-256
`a1d99fe7f18e5186e8d6620d992f1c68cedd174c341aeb2d806fe6ff50761035`.
In the tested hosted edition gzip level 6 produced 645,861 bytes.
Put [earth-mojave.bin](https://github.com/xberenguer/mini-world-blood/releases/download/weather-trails-20261229/earth-mojave.bin)
beside `earth.bin` to see the same terrain in native frames. Both
`--earth-view` and `--earth-weather` use it below 2,000 km altitude.
They skip absent files, symbolic links, bad headers and checksum failures.
For a daylight control, run
`./projector --earth-view 1707774960000 33940000 -118408000 76000`.
The browser and [gallery](../../DEVELOPMENT.md#weather-captures) use the same plane.

The web worker verifies the raw digest independently of the global
and sky files. A missing or unreadable supplement leaves those files
available. Offline HTML embeds the compressed bytes.

## Measurements and checks

The [converter](../../tools/pack_earth_mojave.py) groups each 4 × 4
square of 200 m samples and retains separate full-resolution water and
built-up bits. The [comparison](../../tests/earth-mojave.py) uses independent
tile addressing. All 3,072,000 pairs match the source, including 96,473
water and 177,161 built-up sites. On dry sites where the leading class
has at least 217 of 255 parts of the leading pair, the median and 95th
percentile absolute height differences from the original are 7 and 70 m.
For supported 800 m monthly mean vegetation indices, the corresponding
absolute differences are 0.0125 and 0.03584. These measure compression
and resampling against MJV1. Field conditions can differ.

The 64-byte little-endian header holds `EMJ1`, version 1, header length
64, EPSG 32611, northwest easting and northing, 480 columns, 400 rows,
800 and 200 m spacing, 13 fields, one-based months 2, 5, 8, 11 and
reserved zero. Each entry occupies four bytes. Thirteen 480 × 400 byte
planes follow in northwest-first row order.

| Planes | Numeric content |
| --- | --- |
| 0–1 | Low and high byte of mean elevation in metres plus 512. |
| 2–3 | Two remaining classes after excluding codes 4 and 7, primary in the low nibble. The next byte packs the leading share in fifteenths and the red reflectance code in its high nibble. Class byte 255 and share zero mean no remaining material. |
| 4 | Mean of the original logarithmic VIIRS light codes. |
| 5–6 | Four dry-site NDVI anchors in units of 0.05, rounded and clamped to codes 1–15. Zero means missing. Earlier month in the low nibble. |
| 7–12 | January through December mean dry-site snow frequencies in fifteenths, two per byte. |

The water and built-up bit planes each contain 1,920 × 1,600 bits.
The western site is the low bit. A final little-endian CRC32C covers
everything before it.

## Shared Blood API and visual controls

Validate once with `earth_mojave_valid`. Allocate `EARTH_MOJAVE_WORDS`
u32 entries and call `earth_mojave_prepare(data, ms, mut plane)` whenever
the UTC stamp changes. Reuse the plane while panning. Call
`earth_terrain_surface(mut screen, earth, view, models, masks, scans, frame, plane, preview)`
with the same validated cloud frame as the ordinary projection, or an
empty frame and empty sky inputs. The empty plane preserves global
rendering. The [projector](../../src/earthmojave.blood) uses the same
solar grid and material rules as the regional survey. It shades slopes
at twice the vertical scale, samples the masks across the projected
pixel and softens the outer margins. Detail fades in between 2,000 and
600 km altitude. Every layer is composed before the printable glyph pass.

Run `bash tests/earth-camera.sh`, then run `node tests/earth.cjs` and
`node tests/earth-browser.cjs` with the staged page path. The tests
compare native and web frame hashes, drag and settle, change time in
both directions and exercise unavailable files. Try these replay links
as fragments on the Earth page.

| Control | Fragment |
| --- | --- |
| Clear LA basin | `#view=1707774960000,34053762,-118242921,450000,1` |
| LAX coast and harbor | `#view=1707774960000,33940000,-118408000,76000,1` |
| Las Vegas | `#view=1707774960000,36114200,-115172800,450000,1` |
| Lake Mead survey limit | `#view=1707774960000,36065000,-114762000,76000,1` |
| February storm | `#view=1707170160000,35100000,-117000000,560000,1` |
| Night lights | `#view=1707807360000,35100000,-117000000,560000,0` |

## Source credits

Keep the [regional notices and licensing terms](REGIONAL-TERRAIN.md)
with the product. The regional conversion uses modified Copernicus
GLO-90 elevation, aggregated ESA WorldCover 2021 v200 (Zanaga et al.,
2022), seasonal NASA Terra MOD13Q1.061 (Didan, 2021) and EOG VIIRS data.

> produced using Copernicus WorldDEM™-90 © DLR e.V. 2010-2014 and © Airbus
> Defence and Space GmbH 2014-2018 provided under COPERNICUS by the European
> Union and ESA; all rights reserved.
>
> The organisations in charge of the Copernicus programme by law or by
> delegation do not incur any liability for any use of the Copernicus
> WorldDEM™-90.

© ESA WorldCover project 2021 / Contains modified Copernicus Sentinel
data (2021) processed by ESA WorldCover consortium. This product was
made utilizing VIIRS Nighttime Lights data produced by the Earth
Observation Group, Payne Institute for Public Policy, Colorado School
of Mines. The WorldCover and VIIRS inputs are used under
[CC BY 4.0](https://creativecommons.org/licenses/by/4.0/).
