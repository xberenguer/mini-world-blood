# The Mojave from Earth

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
Put [earth-mojave.bin](https://github.com/xberenguer/mini-world-blood/releases/download/weather-sundays-20261229/earth-mojave.bin)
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
