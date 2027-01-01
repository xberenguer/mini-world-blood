# North Strip roof pigments

<a href="https://xberenguer.github.io/mini-world-blood/#view=1798848097000,0,-1344"><img src="https://xberenguer.github.io/mini-world-blood/gallery/westgate-view.webp?v=two-expressions-1" alt="The north Strip and the residential roofs around Las Vegas Country Club"></a>

Use the fairways in the upper right to locate the Country Club roofs for the color comparison.

The [offline preparation tool](../tools/terrain/strip_roofs.py) measured **1,017 of 1,243 eligible roofs**, covering **41,061 existing map samples** in the north view. All coordinates are native source samples within x −53…1221 and y −569…−1. The illustrated central Strip and its wings receive no records.

## Reproduce

The replay used Python 3.13, NumPy 2.6.0, Shapely 2.2.0, pyproj 3.8.0, Pillow 13.0.0 and osmium 4.4.0. Set `work` to an existing private directory outside Git, `city` to the prepared release and `pbf` to its original Geofabrik Nevada extract. From the repository root, run the first command only to acquire or verify the pinned images. The remaining commands work offline.

```sh
export OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 PROJ_NETWORK=OFF
python3 -B -m tools.terrain.strip_roofs fetch "$work/naip"
python3 -B -m tools.terrain.strip_roofs prepare "$pbf" "$city" "$work/naip" "$work"
python3 -B -m tools.terrain.strip_roofs check "$city" "$work/strip-roofs.bin"
```

Keep the imagery, maps, extract, binary and diagnostic `strip-roofs.csv` private. The preparation checks the exact input editions and refuses to replace different outputs. The CSV gives one decision per complete valid building outline, its modeled rise, visible and clear sample counts, accepted source, registration offset and median RGB. First and last indices bound each building's records, which can be interleaved.

## Evidence and limits

* The [USDA NAIP service](https://apps.geo.fpac.usda.gov/geo-imagery/rest/services/naip/conus_naip/ImageServer) supplied 16 May 2024 rasters [126250](https://apps.geo.fpac.usda.gov/geo-imagery/rest/services/naip/conus_naip/ImageServer/126250?f=pjson) and [126219](https://apps.geo.fpac.usda.gov/geo-imagery/rest/services/naip/conus_naip/ImageServer/126219?f=pjson). Seven locked windows pair visible and near-infrared data, 46,819,942 bytes in total. The source resolution is 60 cm, sampled at 90 cm in UTM zone 11N (EPSG 32611). The image can predate construction or repairs. Its brightness reflects capture conditions.
* The Nevada extract dated 26 December 2026, 21:21:21 UTC is © [OpenStreetMap contributors](https://www.openstreetmap.org/copyright), ODbL 1.0, via [Geofabrik](https://download.geofabrik.de/north-america/us/nevada.html). Of 1,513 complete valid outlines, 270 failed geometry, site or visibility checks. The accepted set has 4 explicit heights, 19 storey estimates and 994 ordinary height fallbacks from [the original bake](../src/cartography.blood). Matching a modeled rise does not measure a real height.
* Two independent control groups must agree within one image pixel per axis. Only the sampling offset moves. The [shared roof tests](../tools/terrain/roof_tones.py) inset each footprint by 2.1 m and screen foliage, water, shade, clipped channels, weak boundaries and one-pixel shifts. They rejected 135 unstable, 45 undersampled, 23 obstructed, 16 weak-edge and 7 out-of-range roofs. Failed roofs retain their previous finish.
* Require all four MWLN cover bits and four equal positive RFS1 taps matching the predicted rise. Back-project each quarter-sample by adding half the rise to its y coordinate. Check all four against one OSM outline. A concave corner can leave the center outside even with all four taps inside. Street casings, paths, rail, overlapping outlines, landmark areas, the Oasis deck, Wynn landscaping and other reserved surfaces are excluded. A final test checks complete sample squares against road radii at grade and projected height.
* Use the measured RGB as a daylight pigment under the renderer's existing lighting. Local 5 × 5 neighborhoods adjust 3,724 samples across 580 roofs by at most six channel levels. Each adjustment preserves R + 2G + B exactly, so no spatial brightness pattern from the photograph enters the map. Leave night illumination, cast direction and moving shadows to Blood.

## SRF1

The 16-byte little-endian header holds `SRF1`, timestamp `1798320081`, north CRC `0xd8ab8858` and count. Each record contains two 32-bit words, a strictly increasing unique index `(y + 1664) * 4224 + x + 867` and `0x00RRGGBB`. The last word is CRC32C over all preceding bytes. An offline replay matched the pack and CSV byte for byte. The reference pack is 328,508 bytes with footer `0xe18c61fd` and SHA-256 `f3f7821ec10576b11034943e996fdf54f87d562e5616fff9a78bf5bc219133b6`.

## Conservative recovery edition

Run the [second pass](../tools/terrain/strip_roofs_recovery.py) offline after preparing the first pair. It reproduces both originals in memory, requires exact matches and writes a complete alternative pack and identically formatted CSV under `$work/roof2/`. Load just one edition. The checker recognizes both reviewed hashes.

```sh
python3 -B -m unittest tools.terrain.test_strip_roofs_recovery
python3 -B -m tools.terrain.strip_roofs_recovery "$pbf" "$city" "$work"
python3 -B -m tools.terrain.strip_roofs check "$city" "$work/roof2/strip-roofs.bin"
```

Only the 135 unstable and 45 undersampled cases are reconsidered. The same May 2024 imagery supplies all evidence. Overlapping windows share an acquisition date. Each must pass independently and agree within five RGB levels per channel. The method keeps the original geometry, registration, visibility, height, road and site checks.

* Find a compact bright cluster in the 2.1 m inset. Recompute after four one-pixel shifts. Reject a channel drift over eight, large spread, too few occupied quadrants or a substantial brighter population. A mixed roof needs a majority of clear pixels. Each recovered roof uses one measured median with no spatial shading.
* Small cores need at least eight pixels and a separate corroborating band between 1.5 and 2.1 m inside the footprint. Below twelve pixels require all core pixels, all four quadrants, at least 90% of the band and at least 19 agreeing samples in total. The band contributes no pigment.
* Check contrast 2.5 m either side of the boundary against four displaced outlines. Require a ten percentage point lead. At 1.25 m either side, also require a positive lead over four cardinal shifts of 4.5 m. A failed check leaves the original rejection in the CSV. Repeating the entire decision 4.5 m north, south, east and west of each of the 180 candidates rejected all 720 displaced controls. This checks alignment sensitivity within the same imagery and cannot establish the current condition of a roof.

| Selection | Eligible outlines | First → second accepted | First → second roof records |
| --- | ---: | ---: | ---: |
| North frame | 1,243 | 1,017 → 1,041 | 41,061 → 41,323 |
| Country Club, whole footprints | 360 | 257 → 272 | 6,079 → 6,177 |
| Same box, footprint area under 100 square world units | 344 | 252 → 267 | 5,438 → 5,536 |

The box spans x 674…1106.5, y −547.5…−316.5 inclusively. Of 374 contained outlines, five were reserved and nine lacked usable geometry or visibility. Eight undersampled and seven unstable outlines were recovered. All 15 have generic `building=yes` tags. Residential use remains unverified. Counting projected centers inside the box instead includes boundary-crossing buildings and gives 6,885 → 6,983 records from 276 → 291 outlines.

The full edition adds 13 unstable and 11 undersampled roofs. All 41,061 original index and color pairs remain identical. The replay fixture is 330,604 bytes with footer `0x4d0d5109`, binary SHA-256 `e53e55b7d8277997e5ceaf3488b4b06f41913be2bd36e05d6364164dfdaa644c` and CSV SHA-256 `a8c8a9a211244c5dc36426e2e6f327a88ca159be286e4593af02571ba24bc888`.

## Second northern survey

[strip_north_next.py](../tools/terrain/strip_north_next.py) takes the verified recovery edition as input. It checks local registered views, individual roof surfaces and color evidence for the remaining northern group. The pinned replay keeps all 41,323 earlier address and pigment pairs unchanged. Of 506 base receivers, 88 gain 2,827 samples. The other 418 retain their original materials. This yields 1,129 ways with some sampled color and 44,150 pairs in total. No lot or facade inherits a neighbor's roof color. This count does not mean every wall or full roof was confirmed.

The complete replacement is 353,220 bytes. North stamp 1798320081, input CRC 0xd8ab8858, footer CRC32C 0x04eb8996, SHA-256 `4d67e7b578187fbc7492d2cbf158db9019b7dd1cf31676db81cf859341c23339`. Use one edition at a time. Keep the inputs and outputs local. The survey folder holds the frozen inventory, local ground, returns and the initial SRF1 edition. The extra folder holds paired heights, protected masks and reference probes. The city folder is a read-only copy of the pre-change release.

```bash
python3 -B -m tools.terrain.strip_north_next compare --city "$city" --extra "$extra" --out "$review" \
    --survey "$survey" --pbf "$pbf" --ranges "$ranges"
python3 -B -m tools.terrain.strip_north_next verify --city "$city" --extra "$extra" --out "$review"
```

Use prepare with the compare arguments and a fresh private output folder for the first run. Verify before installing. Repeat the actual ASCII comparison at both zooms. Building eligibility, sample ownership and the number of visible glyphs are separate checks.
