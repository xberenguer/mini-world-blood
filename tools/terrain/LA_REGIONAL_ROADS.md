# Greater Los Angeles roads

The regional index covers UTM 11N easting 320000–448000 and northing 3712000–3808000 in metres. The 128 × 96 km rectangle includes the central 64 × 48 km survey at 352000–416000, 3744000–3792000. Each [detailed district](LA_ROADS.md) can take over its actual footprint independently of the 4 km regional grid.

## Load and draw

Read at most `LA_REGIONAL_ROAD_BYTES` for `la-regional-roads.bin`. Keep the bytes only if `la_regional_roads_valid(data)` succeeds. The pinned file is 5,319,704 bytes, CRC32C `fbb8594e`, SHA-256 `1737d176752c3f37b7a3ea4947d5d44d993255d6c5e6f4fb016a769f2ede11b7`. Absence leaves the independent detailed scene available.

Call `la_regional_roads(mut view,data,v,day,active)` once when refreshing cached ground. Draw it after broad land cover and before the detailed roads, buildings, moving traffic and final 5×7 pass. Use the common City Hall `LaView`, working field of 1280 × 832 RGB samples, and light level 0–256. The return value counts submitted segments after camera and tier selection. [Regional freeway traffic](LA_REGIONAL_TRAFFIC.md) is an optional moving layer that references this exact edition.

Pass `active=0` at overview scales. When detail is painted, sum the flags for the active road districts and invalidate the cache on any change.

| Flag | Detailed roads | Local easting in m | Local northing in m |
| ---: | --- | --- | --- |
| 1 | Civic Center | −2,000 to 2,000 | −2,000 to 2,000 |
| 2 | Echo Park | −3,500 to 500 | 250 to 4,250 |
| 4 | South Park | −4,750 to −750 | −4,750 to −750 |

The Civic square owns both overlaps. If Civic is absent the overview still covers them. The reader skips owned segments and checks the inverse ground coordinates of working samples near detail boundaries to keep line edges out of the detailed paintings.

## Public inputs and rebuild

Credit the **U.S. Census Bureau, 2026 TIGER/Line All Roads** and the **California Department of Transportation (Caltrans), Public Road Functional Classification** with a link to [the state dataset and attribution license](https://publish.data.ca.gov/dataset/public-road-functional-classification). The preparation selects, reprojects and simplifies geometry, matches corridors and adds display priorities. Check [Census map data](https://www.census.gov/geographies/mapping-files/time-series/geo/tiger-line-file.html) for source accuracy. These lines illustrate broad road patterns. Detailed lane counts, bridge heights, traffic, lighting and current closures cannot be inferred from this overview.

* The [2026 Census county archives](https://www2.census.gov/geo/tiger/TIGER2026/ROADS/) for Los Angeles (06037), Orange (06059), Riverside (06065), San Bernardino (06071) and Ventura (06111) total 64,608,635 compressed bytes. NAD83 geographic coordinates use the null geographic shift of NAD83 to WGS 84 (1), followed by the shared EPSG:32611 projection.
* The [Caltrans functional classification service](https://caltrans-gis.dot.ca.gov/arcgis/rest/services/CHhighway/CRS_Functional_Classification/FeatureServer/0) describes the July 3, 2024 export. The area query uses [FHWA functional system codes](https://www.fhwa.dot.gov/policyinformation/hpms/fieldmanual/page04.cfm) 3, 4 and 5. The eleven responses total 8,482,798 bytes and cover 2,133 other principal arterial records, 3,151 minor arterials and 5,225 major collectors. The 10,509 unique object IDs were queried in disjoint ranges after a separate ID inventory. Offset pagination gave an overlapping record.

Use Python 3.11 or newer, pyproj 3.8.0 and pyshp 3.2.0. The packer works offline. Its first command lists filenames and exact public requests. Keep responses under the listed names outside Git. Changed data needs new pins and review.

```sh
python3 tools/pack_la_regional_roads.py --sources
python3 tools/test_pack_la_regional_roads.py
python3 tools/pack_la_regional_roads.py INPUT /tmp/la-regional-roads.bin
blood test --release --guard -k 'LA road'
tools/check_la_roads.sh /tmp/la-regional-roads.bin /tmp/regional-frames --regional
```

## Selection and resolution

[Census feature codes](https://www2.census.gov/geo/pdfs/maps-data/data/tiger/tgrshp2025/TGRSHP2025_TechDoc_E.pdf#page=21) supply the road classes. Many Los Angeles boulevards also appear under S1400. A local segment gains a higher display priority when its midpoint is within 12 m of a Caltrans segment and their squared direction cosine is at least 0.90. The highest matching priority wins. This heuristic can miss turns and include nearby parallel streets. It never adds a second street centerline from the state data.

| Tier | Geometry or match | Segments | Zoom at start and end of fade |
| ---: | --- | ---: | --- |
| 0 | S1100 primary routes | 12,623 | 0.003–0.016 |
| 1 | S1200 or principal arterial match | 45,345 | 0.012–0.041 |
| 2 | Minor arterial match | 42,625 | 0.030–0.080 |
| 3 | S1630 ramps and S1640 service drives | 27,155 | 0.061–0.120 |
| 4 | Major collector match | 51,172 | 0.089–0.180 |
| 5 | Remaining S1400 local streets and roads | 704,614 | 0.210–0.520 |

Projected vertices round to whole metres. Integer Douglas–Peucker tolerances are 2 m for S1100, S1200 and S1630, otherwise 1 m. Clip at every tile and detailed boundary, then round to 2 m local coordinates. Canonical endpoint order removes identical segments and reversed aliases within each tile. Parallel carriageways and distinct route variants remain separate. The 883,534 records occupy 555 of 768 grid squares. The 335,297 central records match the initial core-only survey tile for tile.

**LRS1** uses a 64-byte header of little-endian u32 values for magic, projection, survey year, bounds, tile size, columns, rows, tier count, record size, coordinate step, total records, payload offset and classification date. A flat array of 768 × 6 start indices and one final count follows. Tile order runs west to east from the southernmost row. Each six-byte little-endian record stores four 11-bit values for the two endpoints, then three detail bits and one reserved bit. No strings, street addresses or rendered pixels are stored.

## Replay evidence

Three fresh macOS release builds produced identical bytes for all nine printable frames. Each time below is the median of three runs, each averaging two draws after warmup. Times exclude the background clear, validation, glyph projection and file output. The probe uses a neutral backing. Index 6 leaves the areas for all three districts empty and checks every changed sample against their bounds.

| Index | Camera, local east and north in m | Zoom | Light | Segments | Changed samples | Draw ms |
| ---: | --- | ---: | --- | ---: | ---: | ---: |
| 0 | −1,288, −814 | 0.038 | Day | 70,022 | 149,934 | 11.66 |
| 1 | −1,288, −814 | 0.038 | Night | 70,022 | 154,645 | 11.50 |
| 2 | −1,288, −8,814 | 0.019 | Day | 57,968 | 57,187 | 8.53 |
| 3 | −1,288, −8,814 | 0.019 | Night | 57,968 | 58,417 | 8.37 |
| 4 | −10,000, −2,000 | 0.11 | Day | 34,518 | 198,052 | 7.61 |
| 5 | −1,288, −814 | 0.22 | Night | 25,205 | 181,181 | 8.06 |
| 6 | −1,375, −250 | 0.36 | Day | 4,597 | 133,951 | 3.31 |
| 7 | −22,650, −3,900 | 1.0 | Day | 1,529 | 233,919 | 2.35 |
| 8 | −1,375, −250 | 0.36 | Day | 10,000 | 281,369 | 5.02 |

## Night lighting at street scale

LRS1 has no registered lamp inventory. The [regional road renderer](../../src/laregionalroads.blood) uses darker pavement under ambient night light. Do not infer fixed fixtures from road class, grid spacing, street density or a passing vehicle. Keep the [detailed district inventories](LA_ROADS.md) in their own surveyed areas. Check a dark freeway, a bright district edge and a quiet surface street at zoom 0.36 and 1.0. Check that a moving headlight leaves no permanent pool.

The earlier illustrative lamp model used staggered spacing of 28-50 m and
a 42 m freeway interval. The [city guidelines](https://ladot.lacity.org/sites/default/files/2022-08/bsl-street-lighhting-design-standards-and-guidelines.pdf#page=7)
and district spacing describe road classes and typical distances. They
cannot locate individual regional lamps. Use the [freeway replay](LA_REGIONAL_TRAFFIC.md)
to check for stray pools during the transition from zoom 0.24 to 0.80.

## Registered crossings

For Monterey Park, [twenty reviewed crossings](../../src/montereywalk.blood) use their existing LRS1 axes and the estimated road widths. Pair shared-road positions, skip unmarked legs and draw beneath any bridge. The join at SR 60 must not move a crosswalk onto the deck. The west and east Arlight crossings at Wilcox and both more easterly ones at Lupine share a single record. Retain all four. Follow the [release checks](../../docs/ROADCHECKS.md#turns-signs-and-crossings) before changing records, widths or grade.
