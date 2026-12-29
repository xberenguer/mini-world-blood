# Outer valley streets

The [neighborhood supplement](OUTERHOMES.md) uses the same integer street samples to reject overlapping structures. Daylight asphalt now preserves a worn shoulder along the surveyed width. The separate [I‑11 simulation](OUTERHOMES.md#past-college-drive) runs near College Drive and Horizon Drive.

<a href="https://xberenguer.github.io/mini-world-blood/#view=1798479000000,14916,-2576"><img src="https://xberenguer.github.io/mini-world-blood/gallery/regional-henderson.webp?v=28r2" alt="The street grid around the mapped center of Henderson." width="840"></a>

[Explore Henderson](https://xberenguer.github.io/mini-world-blood/#view=1798479000000,14916,-2576) · [Full size](https://xberenguer.github.io/mini-world-blood/gallery/regional-henderson.webp?v=28r2) · Dec 28, 2026 · 9:30 AM PST

The [expanded edition](#residential-subdivisions) adds 1,612 km of streets to the original VST1. The original companion contributes about **4,221 km** of mapped centreline to the [mountain study’s main roads](MOUNTAINROADS.md). It covers the area outside the [registered city rectangle M](VALLEYPLAN.md). Each section draws streets on the same scale as the main survey. The overlay contains no house numbers, street labels, traffic, intersection rules or destination data.

The [December 28 gated-neighborhood survey](#gated-neighborhoods)
covers about **5,782 km** including the original streets. The December 29
edition uses different footprint exclusions and adds connected service
streets. Each expansion starts from the original survey. Do not stack
the two expansions or sum their lengths.

Geometry © [OpenStreetMap contributors](https://www.openstreetmap.org/copyright), [ODbL 1.0](https://opendatacommons.org/licenses/odbl/1-0/), via the [Geofabrik Nevada extract](https://download.geofabrik.de/north-america/us/nevada.html) of December 26, 2026 at 21:21:21 UTC. Carry the credit with any visible map and the license with a redistributed derived database. The companion uses the same survey as VRD1.

## Gated neighborhoods

This section describes the December 28 desktop edition. The public
[December 29 edition](#residential-subdivisions) has a different digest.

[View the Henderson hills at 8:14 AM](https://xberenguer.github.io/mini-world-blood/#view=1798474440000,12538,1195). The curved roads through MacDonald Highlands and Ascaya now use the street renderer. Compare the [Henderson private streets](https://maps.cityofhenderson.com/arcgis/rest/services/public/OpenDataTransportation/MapServer/2) and the [city centerlines](https://maps.cityofhenderson.com/arcgis/rest/services/public/OpenDataTransportation/MapServer/3). The map geometry still comes from the Nevada OSM extract. The city layers served as independent checks.

The second pass in `--residences` adds **1,560.99 km** of mapped streets across 9,874 ways inside the expansion. Including the draw margin, 9,948 ways supplied 72,448 additional strokes. All 135,165 earlier records remain. The combined file occupies 1,608 sections, with up to 686 local strokes in one. A stroke can appear in two neighboring sections. These totals measure different things.

The extension keeps selected private roads visible while preserving the separate traffic rules. The pass excludes driveways, service aisles, military ways, tunnels and explicitly loose surfaces. Road widths can still be estimates. A gated community can have both vehicle and foot access for residents. The renderer cannot tell a visitor whether they may enter. See the [connection checks and open issues](ROADNETWORK.md).

The six Henderson sections with calibrated daytime pavement use [USDA NAIP](https://apps.geo.fpac.usda.gov/geo-imagery/rest/services/naip/conus_naip/ImageServer) imagery dated May 16, 2024 (images 126217, 126218, 126669, 126670). Sample the centerline at roughly one metre intervals and at offsets of one and two metres on both sides. Retain segments with at least ten samples, 90% coverage, 80% neutral samples (red and blue differ by less than 19) and luminance deviation at most 30. The 51 qualifying features yield 26 length-weighted street colors. [The daylight lookup](../src/valleyhills.blood) checks the exact street edition before using its indices. This is an appearance reference. It establishes neither current pavement condition nor nighttime illumination.

## Original street selection

| OSM class | Ways with length outside M | Approximate km |
|---|---:|---:|
| Residential | 21,171 | 3,905.51 |
| Unclassified | 985 | 298.68 |
| Named service | 48 | 16.93 |
| Living street | 2 | 0.20 |

Lengths use the inverse [local projection](../src/mapdata.blood) after clipping to the outer rectangle and subtracting M. Each mapped carriageway counts separately. The original selector omits mapped restricted access, driveways, alleys, parking aisles, tunnels and explicitly loose surfaces. Streets that specify no surface receive modeled pavement. OSM coverage, access tagging and widths vary, especially in gated subdivisions. Existing collectors from tertiary up and the special lower-class access ways in VRD1 stay in that pack.

Including shoulder margins, 22,323 candidate ways supply seven usable widths, 1,632 lane counts and 20,684 class estimates. The [preparation code](../tools/valley_streets.py) uses the same width model as VRD1, limiting estimated widths on service and living streets to 5 m when neither width nor lanes are known.

## Regeneration and use

Prepare the [main roads](MOUNTAINROADS.md#preparation-and-checks) first. Then run these commands with the same offline tools. Keep all survey files outside the checkout.
The first command produces the original VST1. For the current public
survey, keep that file for the [footprint and subdivision recipe](#reproduce-the-expanded-edition).
The remaining commands below reproduce and check the December 28 desktop file.

```sh
OSMIUM_POOL_THREADS=1 python3 -B tools/valley_streets.py /path/to/nevada-latest.osm.pbf /path/to/mountain-roads.bin /path/to/mountain-streets.bin
mv /path/to/mountain-streets.bin /path/to/original-streets.bin
OSMIUM_POOL_THREADS=1 python3 -B tools/valley_streets.py /path/to/nevada-latest.osm.pbf /path/to/mountain-roads.bin /path/to/mountain-streets.bin --residences
python3 -B tools/test_valley_access.py
python3 -B tools/test_valley_access.py --subset /path/to/original-streets.bin /path/to/mountain-streets.bin
blood test --engine native --guard -k 'Mountain roads' -k 'Outer streets'
```

[The December 28 file](https://github.com/xberenguer/mini-world-blood/releases/tag/vegas-residential-streets-20261228) has 2,534,420 bytes and SHA-256 `416178196b9d13c6f96c47749f69b781bfb2a34e14803f3224b7338fb918d04e`. The [desktop validator](../src/valleystreets.blood) recognizes the original,
December 28 and December 29 files by size and checksum. When reproducing
the earlier release use its matching browser and digest. The public
expanded map below selects the December 29 file.

The original 1,665,044-byte file reproduced byte for byte with SHA-256 `009acc00dbc9a9b7d121dcc4cca4590998e6ad8b319199f0c6fbc78756fc0b59`. The first 16 bytes are `VST1` and three little-endian u32 words for the expected VRD1 CRC32C, companion payload CRC32C and payload length. The payload reuses the VRD1 section directory and stroke format. The wrapper prevents accidental substitution of this subset for the main roads.

Bound the optional read by `VALLEY_STREET_MAX`. Call [`valley_streets_valid(streets,roads)`](../src/valleystreets.blood) on attachment, then keep each validated buffer immutable. On failure pass an empty street slice. A single `valley_street_light(mut out,roads,streets,x,y,sun,night)` draws both sorted lists in grade order, with no per-section allocation. An absent companion uses the existing main-road pass. Discard cached sections if switching surveys. The added strokes stop before any registered city sample, including at the four partially shared corner sections.

## Original edition checks

The offline check covered six pinned sections and a fresh regeneration. Independent decoding found 122,478 distinct pieces, including 11,777 crossing section boundaries or touching adjacent sections with their shoulders. All required exterior copies were present. All 142,931 exterior vertex occurrences in the selected ways matched the quantized geometry. The two packs share 7,049 vertices. No whole segment was repeated between them.

The 135,165 records occupy 1,495 sections, 309 without major roads. The busiest section with streets has 499 street strokes. The highest combined count in a street-bearing section is 627. An isolated native pass compared those sections by day on uniform ground. It found 4,102,347 changed exterior samples and zero changed interior samples. Seventeen final ASCII frames exercised daylight, dusk, midnight, movement, a stationary repeat and rewind. Source (−9216, −1280) gained 67,607 road samples by day. The Red Rock control at (−6656, 4096) stayed identical. These tests measure the isolated overlay before full terrain and city integration.

## Bounding the cost on slopes

A long diagonal occupies a fraction of its bounding box. At each row, the [stroke pass](../src/valleyroadink.blood) starts near the extended centreline and allows for both the projected horizontal radius and the possible shift over the vertical radius. It tests the original finite segment inside this interval. Nearly horizontal and short pieces keep the original box.

Two paired native runs alternated the old and new draw order between sections. Each compared every source sample of all 2,768 occupied sections across both packs at day, twilight and night, with varying background and light codes. All 544,210,944 samples per run matched exactly. Across the six comparisons this reduced isolated road shading time by about 33–36% on the test Mac. The 17 final ASCII frame hashes and changed-cell counts also matched. These numbers exclude terrain, caching and presentation.

## Residential subdivisions

<a href="https://xberenguer.github.io/mini-world-blood/#view=1798488000000,-1024,7616"><img src="https://xberenguer.github.io/mini-world-blood/gallery/regional-subdivision.webp?v=29a" width="840" alt="Residential loops between rows of roofs on the edge of the golf course in the southwest valley."></a>

[Open the full frame](https://xberenguer.github.io/mini-world-blood/gallery/regional-subdivision.webp?v=29a) · [Explore at noon](https://xberenguer.github.io/mini-world-blood/#view=1798488000000,-1024,7616)

Install the [expanded street survey](https://github.com/xberenguer/mini-world-blood/releases/tag/vegas-outer-streets-20261229)
with the [native installer](VALLEYWORK.md#download-prepared-data) or
[web staging command](BROWSER.md#mountains-and-lake-mead). Both validate the
new 2,567,228-byte file and retain support for the original 1,665,044-byte
file. The loader checks the exact size and both checksums, then verifies
the internal section index. The street edition has its own cache key.
Changing the clock or camera does not choose a different survey.

The expanded edition keeps the original 135,165 records and adds
**1,611.797 km** of mapped streets across 883 sections. Compare the same view
at pan `9216 -3648` or `-1024 7616` with both editions. The city rectangle
and main roads stay fixed.

The [selector](../tools/valley_streets.py) reuses the December 26 Nevada
extract, projection, widths and grade rules above. It adds residential,
living-street and unclassified ways for which the only previously
disqualifying access value is `private`. This records physical geometry
behind gates. It grants no access and supplies no routes or traffic.
The original selection already includes streets marked `destination` or
`permissive`. The service roads below have a separate eligibility check.

The [converter](../tools/terrain/residential.py) reproduces the
[214,334 expanded footprints](OUTERHOMES.md#install-or-reproduce) against
the original roads. It trims new strokes against those continuous polygons
before indexing. The cuts allow 0.25 m beyond the estimated half-width,
plus 0.15 m for buffer approximation and rounding. This removed 11.857 km
from 1,556.183 km of subdivision geometry. A gap can reflect disagreement
between the sources. No replacement route is inferred.

### Connected service streets

<a href="https://xberenguer.github.io/mini-world-blood/#view=1798488000000,-512,-8064"><img src="https://xberenguer.github.io/mini-world-blood/gallery/regional-sunrise-loops.webp?v=29a" width="840" alt="Sunrise Manor at noon with the mapped street connections through a residential park."></a>

[Open the full frame](https://xberenguer.github.io/mini-world-blood/gallery/regional-sunrise-loops.webp?v=29a) · [Explore Sunrise Manor](https://xberenguer.github.io/mini-world-blood/#view=1798488000000,-512,-8064)

At pan `-512 -8064` in Sunrise Manor, 2.51 km of unnamed roads form loops
with three connections to existing streets. These bring another 136
building centres within 100 m of mapped roads. The
[service road check](../tools/terrain/circuits.py) retains 76 networks
covering 67.471 km in the wider survey. It uses four tests.

* A junction shares an OSM node with a street at a ground-level vertex
  of the packed map. Remove dangling branches. Keep loops with a street
  connection and links between distinct junctions.
* At least 80% of the length falls inside mapped residential land or
  trailer parks. Count overlapping polygons once. Use valid closed ways.
  Missing tags and multipolygon relations can leave gaps.
* At least four distinct building centres on residential land were farther
  than 50 m from the previous centreline network and now project within
  50 m of a segment's side. Proximity to an endpoint alone does not count.
* Reject whole edges near conflicting footprints before checking connections.
  Exclude covered or elevated ways, marked driveways, parking aisles, alleys
  and crossings of mapped parking, commercial, industrial or military areas.

These thresholds are modeling choices. Where OSM lacks a surface tag,
paving is assumed. A road may be restricted even when visible.

| Building centres farther than 100 m from | Original | Subdivisions only | Expanded |
| --- | ---: | ---: | ---: |
| Nearest mapped road centreline | 23,458 | 3,447 | 2,642 |
| Nearest modeled pavement edge | 22,411 | 3,206 | 2,469 |

Both checks use polygon centroids, both road layers and the inverse scene
projection. Buildings include nonresidential uses. Proximity alone cannot
establish access, surface condition or whether a road is visible behind a
raised roof in the final ASCII frame.

### Reproduce the expanded edition

Keep the five original layers in `$survey` with the pinned Nevada PBF,
Microsoft outlines and Overture ranges from the footprint recipe.
Use Python 3.11 or newer with osmium 4.4.0, NumPy, Shapely 2.1+ and PyArrow.
Choose a new `$out` outside the checkout. The example audits the expanded
building edition. The original `lots.bin` also passes.

```sh
mkdir "$out"
OSMIUM_POOL_THREADS=1 python3 -B -m tools.terrain.residential --circuits "$survey" \
  "$survey/nevada-latest.osm.pbf" "$survey/Nevada.geojson" "$survey/ranges" \
  "$out/mountain-streets.bin"
for layer in ridge season mountain-roads basin lots; do
  cp "$survey/$layer.bin" "$out/"
done
python3 -B tools/terrain/audit_lots.py "$out"
python3 -B -m unittest tools.terrain.test_residential tools.terrain.test_circuits
```

Omit `--circuits` only for the intermediate offline check in the middle
column. The full 2,567,228-byte VST1 has SHA-256
`c2b1a870b511854a6db22d2f5992c605574e41a2e5a7f30263f375bd64fe8b1f`.
The 210,347 records represent 192,077 distinct pieces in 1,608 sections.
The busiest has 686 records. Independent decoding found all required
section copies and no repeated segment against either earlier road layer.
Both footprint editions cleared the decoded road cores at every ground
sample. Retain the [OpenStreetMap](https://www.openstreetmap.org/copyright)
and [building data credits](OUTERHOMES.md#install-or-reproduce) and
[ODbL 1.0](https://opendatacommons.org/licenses/odbl/1-0/) with this edition.
