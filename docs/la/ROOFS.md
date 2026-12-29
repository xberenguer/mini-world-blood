# Roof colors in the detailed Los Angeles districts

<a href="https://xberenguer.github.io/mini-world-blood/la/#view=1798408836217,-1057000,-265000,2350"><img src="../gallery/la-skyline.webp" alt="Daylight on the glass and granite towers of the Financial District" width="100%"></a>

Map data © [OpenStreetMap contributors](https://www.openstreetmap.org/copyright) · [ODbL 1.0](https://opendatacommons.org/licenses/odbl/1-0/) · [Survey credits](SOURCES.md)

LAM1 is a small optional table of observed daytime colors and confidence weights for the [LAB1 buildings](BUILDINGS.md). The three geometry files stay unchanged. The table supplies 22,678 measured tiers across 22,223 of 36,058 buildings. The uppermost surveyed tiers of 38 out of 50 buildings at least 100 m tall have a measurement. If evidence is insufficient, the [shared reader](../../src/laroofs.blood) leaves the existing finish in place. Special landmark finishes such as City Hall can override a reading.

## Evidence

The source is the USDA Farm Production and Conservation Business Center, Geospatial Enterprise Operations, [National Agriculture Imagery Program](https://catalog.data.gov/dataset/national-agriculture-imagery-program-naip-imagery), California, May 6, 2024. The same public-domain 2 m RGB and near-infrared windows supply the [ground survey](COVER.md). The [building source credits](BUILDINGS.md#dated-sources-and-permission) apply to the County outlines and USGS heights. The output contains one numeric observation per supported tier. Colors represent the dated daylight appearance in the source sRGB samples. They cannot recover physical albedo, glazing, occupancy or current finishes.

Aerial views shift taller roofs away from their ground plans. The [calibration](../../tools/terrain/la_roof_calibration.py) finds broad upper tiers and scores translated boundaries against signed image gradients. Among clear matches it withholds every fifth building by district index and every tier below 20 m. A robust fit on 248 central and 27 western examples estimates the easting shift as `(east - axis) * height / (distance - height)` in local metres. The fitted axis and distance are −490 and 4900 in the central band, −3897 and 5500 west of −2850 m. East of 1400 m no fit was supported. These are empirical parameters for this flight, with no claim of measured aircraft positions.

| Held-out clear matches | Count | Median discrepancy before | After |
| --- | ---: | ---: | ---: |
| Central, 20 m and higher | 68 | 4.472 m | 2.002 m |
| Central, 50 m and higher | 12 | 11.000 m | 2.007 m |
| Western, 20 m and higher | 11 | 2.000 m | 1.217 m |

The [converter](../../tools/terrain/la_roofs.py) refines taller roofs locally. Higher tiers claim overlapping samples first. A narrow swept corridor over a tall wall suppresses likely facade pixels. Every eligible sample must have eight neighbours with the same owner and remain inside a continuous 2.05 m inset. The fit rejects likely vegetation, deep shadow, strongly blue or clipped pixels and scattered readings. Fewer than three retained observations or a weak tall-roof match leaves a zero entry.

## Validation and uncertainty

The [audit](../../tools/terrain/check_la_roofs.py) verifies the geometry order, all color decisions and a separate 1.5 m edge guard. No assigned sample crossed that guard. The converter fit on 1,145,029 usable observations and withheld complete 4 m blocks by coordinate hash. The table compares the per-tier estimate and the original seed-based roof palette to their held-out observations, before applying lighting, confidence or landmark overrides.

| District | Observed tiers | Buildings with color | Held-out observations | Mean absolute RGB channel error | Earlier palette |
| --- | ---: | ---: | ---: | ---: | ---: |
| Civic Center | 5,732 | 5,432 | 131,015 | 14.534 | 35.290 |
| Echo Park | 7,743 | 7,711 | 39,006 | 13.430 | 38.899 |
| South Park | 9,203 | 9,080 | 114,595 | 12.999 | 39.500 |

On the 0–255 channel scale, observations weighted at least 174 averaged 8.599 error across 121,163 withheld points. Lower weights averaged 17.594 across 163,453. These checks measure consistency within the same survey. Registration still uses the imagery and can select a nearby edge. Smaller roofs, vegetation, neighboring structures and changes between surveys remain sources of uncertainty.

## Reproduction

Use the environment and three verified raw building packs from [the building guide](BUILDINGS.md) and the observation windows from [the ground guide](COVER.md). Choose an empty output directory outside Git. The standalone integrity checker works with the standard library. The registration and holdout checks also require the Python preparation dependencies.

```sh
export PROJ_NETWORK=OFF
python3 -B -m unittest tools.terrain.test_la_roofs
python3 -B tools/terrain/la_cover_sources.py "$cache" --download
python3 -B tools/terrain/la_cover_sources.py "$cache" --download --south
python3 -B tools/terrain/la_roof_calibration.py "$cache" "$packs"
python3 -B tools/terrain/la_roofs.py "$cache" "$packs" "$out"
python3 -B tools/terrain/check_la_roofs.py "$out/la-roofs.bin.gz"
python3 -B tools/terrain/check_la_roofs.py "$out/la-roofs.bin" --sources "$cache" --packs "$packs"
```

Both transports reproduced exactly. The raw file is 152,248 bytes and its gzip is 94,894 bytes. The 64-byte little-endian header begins with `LAM1`. Fifteen 32-bit words give raw size, EPSG, easting and northing origin, acquisition date, total solid count, district count, three district solid counts, three raw LAB1 CRC32Cs, four bytes per entry and a 2 m observation step. Each following word has the form `0xAARRGGBB`. The high byte is confidence on a 0–255 scale. Zero abstains. Order follows all 9,229 Civic Center solids, 14,580 Echo Park solids and 14,237 South Park solids, including raised terraces.
