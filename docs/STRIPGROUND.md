# Ground texture on the illustrated Strip

<a href="https://xberenguer.github.io/mini-world-blood/#view=1798410000000,0,0"><img src="https://xberenguer.github.io/mini-world-blood/gallery/sun-blocks-view.webp?v=city1" alt="The I-15 interchanges west of the illustrated Strip in daylight"></a>

Follow I-15 from Spring Mountain to Flamingo and look inside the ramps for the patches of bare ground.

The [private preparation tool](../tools/terrain/strip_ground.py) sampled the original home view and produced **2,531 daylight corrections in 34 connected patches**. Most are in the I-15 interchanges at Spring Mountain and Flamingo. The input windows cover all 1,064,960 source centers at grade. Only 0.24% of the illustration passed every check and received a change.

## Where to look

Use the original illustrated plate, pan (0, 0). Coordinates are zero-based native samples in 1280 × 832, with inclusive bounds below. The probes are before exposure, traffic, weather and ASCII conversion. Hold the camera and clock constant for comparisons. The relief should read as neighboring bands of slightly different sand and aggregate.

| Review area | x range | y range | Changed samples | Daylight probe x, y | Original → prepared RGB |
| --- | --- | --- | ---: | --- | --- |
| Spring Mountain, west ramp pocket | 240–279 | 339–356 | 263 | 265, 351 | `e3baa1` → `d5ae96` |
| Spring Mountain, east ramp pocket | 291–322 | 343–363 | 206 | 296, 356 | `b59c86` → `a7917c` |
| Spring Mountain, upper triangle | 313–337 | 317–330 | 153 | 332, 319 | `e1bda1` → `eac8ac` |
| South of the crossing | 334–398 | 392–432 | 119 | 356, 410 | `dfb89f` → `d1ad94` |
| Flamingo, west islands | 469–494 | 645–679 | 100 | 488, 650 | `e6c1a7` → `efceb5` |
| Flamingo, ramp interior | 541–556 | 657–670 | 130 | 553, 667 | `b99f88` → `bfa993` |
| West of the freeway | 83–135 | 470–549 | 367 | 112, 504 | `b19a8c` → `a38f81` |

The broader Spring Mountain review box (130–393, 266–430) contains 840 corrections and the Flamingo box (450–674, 617–752) contains 520. These totals include smaller patches. Mapped parking, ambiguous construction and roof areas, planted islands, resort landmarks, the Wynn grounds and the existing pavement corrections stay out. Some visually empty areas therefore remain unchanged.

## Evidence and method

The [USDA National Agriculture Imagery Program](https://naip-usdaonline.hub.arcgis.com/) provided the 16 May 2024 Nevada orthophotography. The [image service](https://apps.geo.fpac.usda.gov/geo-imagery/rest/services/naip/conus_naip/ImageServer) exports were locked to records [126219](https://apps.geo.fpac.usda.gov/geo-imagery/rest/services/naip/conus_naip/ImageServer/126219?f=pjson), [126220](https://apps.geo.fpac.usda.gov/geo-imagery/rest/services/naip/conus_naip/ImageServer/126220?f=pjson), [126250](https://apps.geo.fpac.usda.gov/geo-imagery/rest/services/naip/conus_naip/ImageServer/126250?f=pjson) and [126251](https://apps.geo.fpac.usda.gov/geo-imagery/rest/services/naip/conus_naip/ImageServer/126251?f=pjson). The acquisition is 60 cm. Eight paired RGB and near-infrared windows use 90 cm bilinear sampling in UTM zone 11N, EPSG 32611. The 16 PNGs total 54,430,498 bytes. The tool pins each window's extent, length and SHA-256. Imagery can predate changes in grading or land use.

The ground transform comes from [the Strip registration](../tools/terrain/strip_roofs.py). Road, building and land-use checks use the Geofabrik Nevada extract dated 26 December 2026 at 21:21:21 UTC, © [OpenStreetMap contributors](https://www.openstreetmap.org/copyright), ODbL 1.0, via [Geofabrik](https://download.geofabrik.de/north-america/us/nevada.html). No local maps or street geometry are bundled here.

1. Verify the exact original `strip.png` (SHA-256 `1aa81f6661085ad159f6c9eca9bd275110d56002546052d4bde03240193f37af`), SUN1 and RFS1. Require an open four-bit ground tile with zero caster height and no sparse roof entry. Screen warm tan colors in the untouched daylight art. A 3 × 3 neighborhood must span at most 12 red, 10 green and 12 blue levels. Conservative site exclusions leave 18,693 plain candidates.
2. Reject every candidate square touching a buffered road, link, footpath, rail, building, part or reserved surface. Include 0.35 native samples beyond the square. Also reserve the six illustrated traffic paths in [cars](../src/cars.blood) and [Sands](../src/sands.blood), with nine-sample buffers along I-15 and the Boulevard and seven on the others. This leaves 5,894 positions.
3. Use small building outlines as an independent **registration check** in each window. Aggregate edge peaks were within four image pixels horizontally and one vertically. Roof parallax changes within a window. Ground measurements stay at the unshifted grade coordinate. Require an illuminated 5 × 5 center, at least 21 soil-like observations, limited central spread and compatible flanking strips on both sides. Reject dark, clipped, green, wet and road-like colors and conflicting repeat observations. This leaves 4,268 samples. The thresholds are conservative appearance tests. They cannot establish soil composition or exact ground alignment.
4. Open the mask with a 2 × 2 kernel and retain four-connected regions of at least 20 samples. Normalize a 1.05-sample Gaussian over each region alone. Use the measured local visible and infrared values relative to that region's median. Limit overall tone drift to three levels, chroma correction to four and final per-channel change to fourteen. Taper partial edges, keep the original grain and drop any remaining changed group below 12 samples. No material is filled across rejected samples.

## Verification and integration

An independent Python model of the 5 × 7 printable projection found 574 cells touching records. At pan zero, 502 cells changed color and 99 changed character. On the touched cells the estimated mean glyph-weighted luma went from 167.87 to 168.18, mean ink-to-background luma difference from 78.72 to 79.75 and mean channel range from 48.40 to 46.96. The base-color comparison changed 500 and 494 cells at opposite one-display-pixel diagonal offsets. These are isolated daylight estimates. Verify final rendering, moving sun and traffic, day/dusk/night, wider views and camera motion in the integrated build.

Keep all source-dependent registrations, restoration, solar, night and vegetation preparation on the original input. Use the new RGB as a daylight material replacement with the existing exposure and dynamic cast applied once. Leave the original night material, visibility, road masks and movement clocks intact. The pack contains no stored cast, object, traffic, light or animation. New art or a different city needs independent evidence and a new registration.

SGD1 uses little-endian words. A 16-byte header contains the four ASCII bytes `SGD1`, stamp `1798320081`, north CRC `0xd8ab8858` and count. The next records are sorted unique pairs of `y*1280+x` and final `0x00RRGGBB`. A trailing CRC32C covers all preceding bytes. The verified output is **20,268 bytes**, footer `0xc1ffd837`, SHA-256 `bf5a5dbf83b3d74a8512017ef0edfb1628b4eb315203df8f9a9cbfc8235a11d4`. An offline rebuild matched every byte. A separate bitwise Castagnoli check verified the footer, and 15 malformed examples were rejected.

## Reproduce privately

The review used Python 3.13, NumPy 2.6.0, SciPy 1.18.1, Shapely 2.2.0, pyproj 3.8.0, Pillow 13.0.0 and osmium 4.4.0. Set `work` to an existing private directory outside Git, `city` to the read-only prepared edition and `pbf` to its Nevada extract. Only the first command after the exports can contact USDA. Existing pinned images are reused.

```sh
export OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 PROJ_NETWORK=OFF
python3 -B -m tools.terrain.strip_ground fetch "$work/naip"
python3 -B -m tools.terrain.strip_ground prepare "$pbf" "$city" "$work/naip" "$work/strip-ground.bin"
python3 -B -m tools.terrain.strip_ground check "$pbf" "$city" "$work/naip" "$work/strip-ground.bin"
```

The offline check reconstructs the complete expected pack, including road exclusions and image measurements. Preparation refuses to replace an existing different output. Keep the imagery, source illustration, map files, extract and binary private.
