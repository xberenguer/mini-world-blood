# Buildings along the drive

TRB1 follows the 427,323.74 m [Flamingo to Broadway route](I15ROUTE.md).
It carries **119,261 roof solids**. A multi-level building can contribute
several solids. Missing or uncertain observations leave gaps, especially
in the Mojave. This historical survey conveys no occupancy, access or
road-clearance information.

| Layer | Solids | Position and height |
| --- | ---: | --- |
| Northern I-15 | 4,990 | Overture footprints with 3DEP estimates or explicit mapped heights |
| San Bernardino County | 33,187 | County Primary Urban Area, 2021 |
| Los Angeles County outside Civic | 71,855 | Original elevated LAH1 records |
| LA Civic | 9,229 | All 7,637 LAB1 outlines and their measured tiers |
| **Total** | **119,261** | |

The first 4 km from Flamingo contain 557 solids, reaching 184 m. The
Primm stretch at km 58–65 contains 68, reaching 55.8 m. Another 82
surround Baker, reaching 8.4 m. County observations continue through
Barstow, Victorville, Cajon Pass, Fontana and Ontario to the LA survey.
The downtown skyline retains the original building materials, raised
crossings and courtyard geometry. Elsewhere colors come from registered
LAH1 observations where present or the shared illustrative finishes.

## Survey and limitations

* The full I15B polyline uses WGS84 UTM zone 11 north (EPSG:32611).
  Sparse solids keep their complete outline when their bounding-box
  midpoint is within 800 m of the drive. The original 4 km Civic district
  is included intact. It shares no records with the regional LAH1 layer.
* Sparse outlines must clear the full polyline by 12 m. Around the six-lane
  [approaches](I15PROFILE.md) the minimum is 15.5 m. These conservative
  bounds include a 2.5 m outer shoulder and up to 2.5 or 3.5 lane pitches
  of 3.66 m. The verifier checks the original Civic floors separately by
  route stage. The closest is 10.82 m from the centerline. An upper wall
  or its shadow may still project over the road.
* County search windows overlap. The reader first deduplicates 43,268
  San Bernardino features by their public record number, then checks
  survey area, topology, height and rounding. It withholds overlap with
  earlier LA coverage. Height values in feet convert with 0.3048 m/ft.
  At 146 independently measurable Victorville roofs the median absolute
  difference from 3DEP was 0.31 m and the 90th percentile was 0.95 m.
  This check tests the units and registration on simple roofs in a
  limited area. Other districts and multi-level buildings can differ more.
* The northern survey checks only the two credited Overture sources.
  Microsoft footprints need confidence of at least 0.90. Inferred
  Microsoft heights are excluded. The reader rejects raised floors,
  underground objects, ruins, shelters and other unsuitable classes.
  A mapped ground outline can use an explicit OpenStreetMap height.
  Lidar requires classified ground on at least three sides, interior
  returns inset by 0.8 m, and agreement between two groups of metre
  squares. For an otherwise irregular roof a stable, well-supported
  median can replace an unstable high percentile.
* Large stepped buildings reuse the [LA profile fitter](../../tools/terrain/la_profiles.py).
  Whole metre squares stay out of fitting. Accepted profiles require
  at least 15 held-out cells, a median absolute residual of at most 1.6 m
  and at least 60% of held-out heights within 3 m. Higher terraces also
  need support at their own locations. Each level stays inside the prior
  footprint after half-metre rounding. Distinct mapped towers can nest
  on larger podiums. Ambiguous intersecting floors are omitted.
  Shape generalization, acquisition dates and moving or obscured lidar
  targets limit the result. A tower can therefore have fewer levels
  than the physical structure.

## Sources and credit

* Northern outlines form a separate derived database under
  [ODbL 1.0](https://opendatacommons.org/licenses/odbl/1-0/).
  © [OpenStreetMap contributors](https://www.openstreetmap.org/copyright),
  [Overture Maps Foundation](https://docs.overturemaps.org/attribution/)
  and [Microsoft ML Buildings](https://github.com/microsoft/GlobalMLBuildingFootprints).
  The [pinned ranges](../../tools/terrain/outer_buildings.txt) use
  Overture release 2026-12-16.0. The route also credits OpenStreetMap
  and the U.S. Census Bureau.
* San Bernardino County, [2D Building Footprints 2021](https://www.arcgis.com/home/item.html?id=195a5bcffd164274bb84575d87305d8f),
  accessed December 29, 2026. The County's [public item terms](https://www.arcgis.com/sharing/rest/content/items/195a5bcffd164274bb84575d87305d8f?f=json)
  note possible use of AI, no accuracy or completeness warranty and
  no liability. The derived layer uses numerical outlines and heights.
* U.S. Geological Survey [3D Elevation Program](https://www.usgs.gov/3d-elevation-program),
  public [lidar archive](https://registry.opendata.aws/usgs-lidar/).
  The [source inventory](../../tools/terrain/trip_buildings.txt)
  includes 611 [Clark County](https://s3-us-west-2.amazonaws.com/usgs-lidar-public/NV_ClarkCo_2_B22/ept.json),
  66 [Mountain Pass](https://s3-us-west-2.amazonaws.com/usgs-lidar-public/CA_MountainPass_B1_2019/ept.json),
  40 [Baker](https://s3-us-west-2.amazonaws.com/usgs-lidar-public/CA_FEMALevee_2_D23/ept.json)
  and 38 independent [Victorville](https://s3-us-west-2.amazonaws.com/usgs-lidar-public/CA_FEMAR9Southeast_2_D24/ept.json)
  nodes, plus 37 San Bernardino pages. These 792 inputs occupy 171,387,298 bytes.
* County of Los Angeles, LARIAC, Pictometry and EagleView, 2020 Countywide
  Building Outlines including earlier capture years. USGS 3DEP and USDA
  National Agriculture Imagery Program, California 2024. See the existing
  [Civic](../la/BUILDINGS.md#dated-sources-and-permission),
  [basin](../la/BASINBUILDINGS.md#sources) and [material credits](../la/SOURCES.md).
  No endorsement is implied.

The numeric release contains no photography, point clouds, parcel
identifiers, names or addresses. The source bits let the independent
ODbL database be exported losslessly in absolute half-metres and
decimetre heights. Close each ring from its last vertex to its first.

## Verify and reproduce

The standard-library verifier checks either published file. It verifies
the digest before geometry, including all directory bounds, tower
culling heights, record owners and both unchanged nested packs.

```sh
python3 -B tools/terrain/check_trip_buildings.py "$out/trip-buildings.bin.gz"
python3 -B tools/terrain/check_trip_buildings.py "$out/trip-buildings.bin" \
  --northern "$out/northern-odbl.jsonl"
```

For a full rebuild use the [LA preparation environment](../la/BUILDINGS.md#reproduction)
with PyArrow 27.0.0. Keep all generated files outside the checkout.
Set `route` to the [I15B file](I15ROUTE.md#rebuild-from-public-geometry)
with SHA-256 `5d928252207f7e5a27746472d64eab631b180f9f068a5c2bd1bb03dfb12c75c6`.
Set `atlas` to the directory containing `la-buildings.bin`, `la-roofs.bin`,
`la-basin-buildings.bin` and `la-basin-ring.bin`. The original uncompressed
LA files stay unchanged. Existing verified caches can skip both fetches.

```sh
work="$(mktemp -d)"
out="$work/out"
export PROJ_NETWORK=OFF
python3 -B -m unittest tools.terrain.test_trip_buildings
python3 -B tools/terrain/outer_source.py "$work/ranges"
python3 -B tools/terrain/trip_building_sources.py "$route" "$work/sources" --download
python3 -B tools/terrain/trip_buildings.py "$route" "$atlas" "$work/sources" "$work/ranges" "$out"
python3 -B tools/terrain/check_trip_buildings.py "$out/trip-buildings.bin" --route "$route"
```

## Wire and drawing

The 64-byte little-endian header stores magic TRB1, byte length, 32611,
the southwest and northeast bounds (380000, 3760000) and (670000, 4005000),
250 m tile size, 1160 columns, 980 rows, two coordinate units per metre,
800 m selection radius, 110,032 solids, 3,593 occupied entries and the
LAB1 and LAM1 offsets. Each sorted entry has a 32-bit key followed by a
16-byte [LAH1 tile](../la/BASINBUILDINGS.md). Its key equals four times
the south-first row-major tile index plus 0 for LA, 1 for San Bernardino
or 2 for Overture. The [Blood consumer](../../src/tripbuildings.blood)
uses absolute easting and northing in `LaView` at 1.5× through 14×.
It draws shadows, applies `la_building_light`, draws bodies and finishes
with `la_building_relief`. The caller supplies the light and shared depth.

| File | Bytes | SHA-256 |
| --- | ---: | --- |
| `trip-buildings.bin` | 4,594,230 | `0e98b9a4bdaa3d7e2c2da11c52e873a276f184e426455581d25dc3a3f5ba0af3` |
| `trip-buildings.bin.gz` | 3,142,961 | `234fbf8fd49a1e9ab5af864e1f0a4a81c3e43ce74835b1f4145fb214728a4e82` |
