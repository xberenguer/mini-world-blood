# Offline housing weights for the neighborhood graph

Run from the project root after preparing and verifying the
[neighborhood road census](README.md). Use Python 3.11 or newer with
pyshp 2.3.1 and the road census dependencies, including pyosmium for
the shared classification rules. The join reader uses only the standard
library. No online services, display or simulator are involved.

## Public sources

- U.S. Census Bureau, [Nevada TIGER/Line 2026 TABBLOCK20](https://www2.census.gov/geo/tiger/TIGER2026/TABBLOCK20/tl_2026_32_tabblock20.zip).
  Keep the original ZIP intact. Its field metadata describes HOUSING20
  and POP20 as **2020** counts affected by disclosure avoidance. UR20
  classifies urban and rural blocks. ALAND20 gives land area in square
  metres. The edition year does not update population or housing.
- [OpenStreetMap contributors](https://www.openstreetmap.org/copyright),
  ODbL 1.0. Use the verified road ledger prepared from the project's pinned
  Nevada extract. Retain attribution for derivative data.

Use a completed, immutable road database and new output paths in existing
private directories supporting hard links. Keep all source data, generated
tables and reports outside version control. The command records input and
output digests in the report. Verify the TSV digest before reading it.

    python -m unittest tools.neighborhood.test_housing
    python -m tools.neighborhood.housing --database "$DATABASE" \
        --blocks "$BLOCKS" --output "$WEIGHTS" --report "$REPORT"

Tests build a synthetic SQLite ledger and polygon ZIP in a temporary
directory. They check both sides of a road, holes, gaps, clipping,
repeated vertices, reverse duplicates, gates, weak classes, numeric
balance, deterministic regeneration and invalid joins.

## Contract

The TSV has four fields in ascending numeric order. A key is the original
way_id and zero-based seq from vertex seq to seq+1, even for a reversed
traverse. Units and population are additive fractional estimates with six
decimal places. Eligible residential chords without support have explicit
zeroes. Unsupported living_street and unclassified chords have no row.

Pass ordered, disjoint physical blocks to housing_join.attach. Each block
must expose way, seq, nodes and writable units and population fields.
Omit sentinels and reversed copies. For example, given graph and weights_path

    from tools.neighborhood.housing_join import attach
    audit = attach(graph.blocks[1:], weights_path)

The reader sums all len(nodes)-1 consecutive original chords in each block.
It checks the entire file before assigning values. Each audit result records
matched and positive chord counts plus exact totals in millionths. Unselected
chords retain their share outside this graph. Avoid applying a second length
weight or counting the reverse direction as extra capacity. Split any
sub-chord geometry in proportion to retained length before duplicating
directions. Apply access and routing rules separately. A link with no home
weight can still serve supported destinations along a legal path.

## Model choices and exclusions

These thresholds are screening assumptions. They do not measure household
occupancy, building locations, gate access or vehicle trips.

- Clip original Q64 chords against the valley footprint and check lengths
  against the ledger. Require a motor direction and open, permissive,
  destination, private or resident scope. Suppress service subtypes, grade
  separations, circulation loops, conflicting barriers, military private
  tags and explicit facility risks such as hotel or prison tags and names.
  Gate contact and resident scope are aggregate reporting flags only.
  Exact duplicate endpoints in either order have one owner, preferring
  residential, living_street, then unclassified in source key order.
  Different geometry or segmentation can still describe parallel access.
- Hold crossing blocks whole. Require at least three housing units and
  three people, positive land and 0.5 to 6 people per housing unit.
  Rural blocks require at least 100 units per square km and at most 0.5
  square km. Urban blocks through 1.5 square km require at least 40 units
  per square km. Above 1.5 through 4 square km require 100 units per square
  km and at least three residential ways. For these larger blocks require
  residential side metres between the square root of land area in square
  metres and 120 times the number of units.
- Split each clipped chord into equal intervals no longer than 16 nominal
  ground metres. At each midpoint sample 8 m along both ground normals
  using the shared valley registration. Assign interval length in mm to
  the unique eligible polygon containing each sample. Never borrow from
  the nearest polygon. The approximation can miss a narrow parcel, cross
  a wall or mistake a frontage with no actual entrance.
- Require independent residential frontage before accepting living_street
  or unclassified exposure on that same polygon. Require an urban block up
  to 1.5 square km with at least five units, 200 units per square km, 24
  residential side metres and at least 10% residential exposure. Require
  total accepted side metres of at least the maximum of 16, 0.35 times
  the square root of land area in square metres and 0.5 times unit count.
- Partition each admitted block's units and population in proportion to
  accepted side length. Both sides may border one block. Public and gated
  streets share one denominator. Cumulative integer rounding preserves
  both totals exactly. The original housing counts include vacant units.
  Population includes group quarters. These controls cannot isolate
  institutions in mixed blocks or account for subsequent construction.

The JSON partitions inside blocks by disposition. Edge counts are separate.
Road lengths ending in _mm use physical millimetres. Side exposure,
denominator percentiles and residential gap causes use side millimetres.
Consecutive zero runs stop at a missing sequence or way boundary. Overlap,
resident and private/gate figures are subsets. Missing counters mean zero.
This preparation uses the valley registration. Other regions require their
own verified ledger, projection, block source and coverage checks.

## Optional November 2026 housing comparison

The original command is unchanged. Keep its completed TSV as the read-only
baseline. For a second, independent table use the following command from the
repository root with new output paths. The private ledger and report are
required. No traffic logic is involved.

    python -m unittest tools.neighborhood.test_housing tools.neighborhood.test_housing_november
    python -m tools.neighborhood.housing --database "$DATABASE" \
        --blocks "$BLOCKS" --baseline "$WEIGHTS" --november-counts "$NOVEMBER" \
        --review "$REVIEW" --boundaries "$BOUNDARIES" --ledger "$LEDGER" \
        --output "$NEW_WEIGHTS" --report "$NEW_REPORT"

**Use one complete TSV at a time.** The optional result is the original
valley allocation with supported inventory replacements. It is a mixed
vintage estimate. The population column stays exactly at the original
2020 allocation on every existing chord. New chords receive zero in that
column because this source has no current population figure. Neither zero
population weight nor zero assigned units establishes vacancy.

### Source contract

- The [Census November Nevada address count listing](https://www2.census.gov/geo/pvs/addcountlisting/2026/32_Nevada_AddressBlockCountList_112026.txt)
  is pinned by SHA-256. The importer reconciles the statewide footer and
  then checks the five geographic components for Clark County. Preserve
  leading zeros and block suffixes. The [Census definitions](https://www.census.gov/geographies/reference-files/time-series/geo/addcountlisting.2026.html)
  describe an inventory including transitory housing. Group quarters are
  independent counts and never contribute additional units.
- BOUNDARIES is a GeoJSON FeatureCollection in longitude, latitude order
  from [Census housing change layer 13](https://mtgis-server.geo.census.gov/arcgis/rest/services/HU_Change_Viewer_ACS26/HU_Change_Vewer_ACS26/MapServer/13).
  Keep full polygons, holes, GEOID as text, TOT_HUTAB20, TOT_HUACS25,
  TOT_HUACS26 and TOT_GQACS26. Include decreases and neighboring blocks
  in a review area. This layer supplies July geometry. The November text
  file has no boundary coordinates.
- REVIEW is a CSV with one row for each supplied feature, using the fields
  geoid, hu20, hu25jul, hu26jul, gq26jul, hu26nov, gq26nov, boundary_check_m
  and int20_inside_jul. Use the listing for November, the layer for July
  and [2020 TIGERweb block records](https://tigerweb.geo.census.gov/arcgis/rest/services/Census2020/Tracts_Blocks/MapServer/2)
  for the original count, interior point and complete reference rings.
  Confirm the original count against the tabulation file. Record 1 when
  the original interior point is inside the July polygon, otherwise 0.
  For boundary_check_m take the larger of the two directed maximum
  vertex-to-nearest-opposite-edge distances in nominal ground metres
  over both complete geometries. Duplicate and inconsistent rows fail
  the run. The reviewed set may cover a subset of the region.

### Reconciliation

A changed count requires an exact original unsuffixed block key without
split siblings. Never shorten a suffixed key for assignment. Boundary
review over 4 m or an exterior reference point vetoes the change. The
July and November unit and group-quarter counts must agree. Mixed
group-quarter cases are held. Equal and opposite July-to-July changes
within a reviewed tract that persist in November are held on both sides.
A prior-year difference is never added to original weights.

For admitted changes compare the July rings against the exact tabulation
polygons in use, including hole counts, independent of ring order or
winding. Require one-to-one ring matches within one nominal metre at
vertices in both directions. Every sampled road side must also have the
same membership in the two geometries. These are conservative operational
screens. The comparison cannot certify a November survey or a move-in
date. Unknown geography retains its previous allocation.

Recheck supported frontage and density with the replacement inventory,
without dividing a historical population by a later unit count. A supported
retirement to zero removes housing mass. A supported gain replaces the
entire previous block amount, including when the block previously had
no supported frontage. Never add a project count, a held-pool scenario or
a second copy of an earlier weight. Existing physical street and gate
denominators remain shared. Unresolved records retain the baseline.

The ledger contains one row per original inside or crossing polygon.
Raw changes compare the two inventory counts. Assigned changes compare
the totals actually distributed. A newly supported block can therefore
have different raw and assigned changes. Missing counts are blank.
The report reconciles the decision categories, original and final mass,
changed chord counts and SHA-256 digests. It covers the full valley
even when the reviewed evidence covers only part of it. A byte-for-byte
baseline reconstruction and a full ordered-key comparison must pass
before publishing any local output files. Keep all generated files private.

### Reproduce either November review offline

Use the archived Census responses described above, outside the repository.
The optional source step takes only the original ZIP, November text file
and raw GeoJSON. It needs no earlier weights, prepared CSV or network.
Use new paths for REVIEW and BOUNDARIES for each edition.

    python -m unittest tools.neighborhood.test_housing_sources
    python -m tools.neighborhood.housing_sources --edition initial \
        --archive "$ARCHIVE" --blocks "$BLOCKS" --november-counts "$NOVEMBER" \
        --review "$REVIEW" --boundaries "$BOUNDARIES"

Run the November housing command above with those two files. Repeat with
--edition expanded and fresh destinations, always using the same 2020
baseline. The expanded set rechecks the entire union for offsetting changes.
An earlier replacement can return to baseline when its counterpart appears.

The archive contains the original layer 13 and layer 2 responses in
longitude, latitude order with seven decimal places. Preserve bytes and
filenames. Keep request URLs and receipts with the private archive.

- Both editions use seed/growth-crossing.geojson and its
  growth-crossing-tiger20.geojson counterpart, plus growth-south.geojson
  and growth-tiger20.geojson in the same directory. These are the crossing
  intersection sample and the southern gain sample (HU_DIF >= 10).
  Only exact duplicates across these two samples may overlap.
- Expanded also uses receipts/GROUP-NN-july.geojson paired with
  GROUP-NN-original.geojson for the pending blocks from the initial
  unverified_geography decision. GROUP is south, screen or valley. NN
  starts at 00 in each group. Each pair covers up to 64 exact block keys.
  Priority identifies the retrieval batch only.

[Source pins](housing_sources.py) cover the ZIP, both response sets and
both generated CSV and GeoJSON pairs. The [November importer](housing_november.py)
pins the state listing. Each response set pin hashes the ASCII manifest in
filename order, one line per .geojson file with lowercase SHA-256, two
spaces, basename and LF. The initial review preserves its original
two-decimal boundary distances. Expanded retains full precision.

Compare SHA-256 of the resulting road TSV with the corresponding digest.

    356b162d3ea0df34bad5279dcddfe2790af6cddb4f65e3d8788d4478e463a5e8  baseline
    9e9cbe9370d8142d05be0fe44397c080fb2f093a65b0a30bd6e097a69627a732  initial
    3bd2ebe6efc121da8887a5b17661aa4f8338b6fd484e62398f273027ae9e47ad  expanded

A report also contains the input database file digest, which can differ
with SQLite page layout. This offline comparison leaves the route compiler's
separate reviewed input check in place.
