# Belmont Veterans Memorial Pier

<a href="https://xberenguer.github.io/mini-world-blood/la/#view=1790709011200,8312000,-33181000,13800"><img src="../gallery/la-belmont-wings.webp" alt="The broad wings at the end of Belmont Veterans Memorial Pier."></a>

[Daytime wings](https://xberenguer.github.io/mini-world-blood/la/#view=1790709011200,8312000,-33181000,13800) · [Dusk approach](https://xberenguer.github.io/mini-world-blood/la/#view=1798592382000,8380000,-32890000,7700) · [Evening lamps](https://xberenguer.github.io/mini-world-blood/la/#view=1790737811200,8340000,-33070000,3550) · [Closed at midnight](https://xberenguer.github.io/mini-world-blood/la/#view=1790665200000,8312000,-33181000,13800)

On September 29, 2026 at 12:10 p.m. Pacific, follow the long concrete
walkway from the beach in Long Beach. At 3.55× the fishing wings meet at
a low pavilion. At 13.8× walkers turn around near the end, while anglers
lift their rods along the outside rails. At 8:10 p.m. the lamps trace both
sides of the deck. At midnight the people have left.

## What sets the scene

[Long Beach Municipal Code §16.04.050](https://gocodebook.com/library/us/ca/long-beach/title-16-public-facilities-and-historical-landmarks/chapter-16.04-piers-1)
sets daily public access from an hour before local sunrise until midnight.
[Access California](https://accessca.org/access-california/explore/explore-detail-view/?site_id=647)
describes the pier, path and fishing. [An angler's account](https://kenjonesfishing.com/articles/belmont-veterans-memorial-pier/)
describes the sheltered water and fishing near the end. Attendance, the
individual fishing positions, reeling intervals and lamp colors are modeled.
The two wings do not imply permission to fish everywhere along them.

The [city's August 2026 filing](https://ceqanet.lci.ca.gov/2026080346)
and [October 2026 water board notice](https://www.waterboards.ca.gov/rwqcb4/water_issues/programs/401_water_quality_certification/public_notice/2026/401_public_notice_10292026.pdf#page=5)
describe replacement of storm-damaged docks. The scene retains four
offshore supports visible in the older surveys. Leave ferry operations
out until the operator confirms service.

## Reproduce the measurements

* Use the [pinned harbor survey](../../tools/terrain/harbor.osmql) from
  December 30, 2026 at 02:14:05 UTC. The [pier](https://www.openstreetmap.org/way/44668312),
  coast 157341962 and beaches 251520532 and 254371900 are © OpenStreetMap
  contributors, [ODbL 1.0](https://www.openstreetmap.org/copyright).
  All distances use the Los Angeles City Hall origin in EPSG:32611.
* Sample [USGS 3DEP CA Los Angeles 1 B23](https://s3-us-west-2.amazonaws.com/usgs-lidar-public/CA_LosAngeles_1_B23/ept.json)
  around offsets east 8200 to 8520 and north −33270 to −32720 m.
  Clip to the transformed EPSG:3857 rectangle and heights −12 to 57 m.
  The 49 source nodes yielded 1,207,296 returns dated October 3, 2023 UTC.
  Measure along unit direction (−0.2514, −0.967883278) from (8390.11, −32881.52).
  The median deck is 5.70 m NAVD88. Rails sit about 1.1 m above it.
  The central and end roofs lie at 9.47 and 12.29 m NAVD88. Lamp positions
  follow isolated high returns. The pile spacing and fixtures are approximate.
* At [NOAA station 9410678](https://www.tidesandcurrents.noaa.gov/datums.html?id=9410678)
  mean sea level is about 0.75 m above NAVD88 and mean high water is
  0.588 m above mean sea level. In 8 m strips nearest the pier, fit
  class 2 land elevations from 0.77 to 1.87 m against northing. Use
  their high-water intersections and inverse slopes of 11–13 m/m.
  The remaining profiles use the chart edge and a 12 m/m estimate.
  These 37 cross sections span 2.5 km of coast. Tide and wet sand change
  visually without altering the harbor navigation polygons.
* Check alignment against [USDA NAIP](https://apps.geo.fpac.usda.gov/geo-imagery/rest/services/naip/conus_naip/ImageServer)
  tile `m_3311815_se_11_060_20240506` from May 6, 2024. The path, lookout,
  palm rows and gateway derive from the two surveys. Landward parking and
  street access remain generalized. Keep source imagery and returns outside Git.

## Checks and next work

Run `blood test --release --guard -k 'LA Belmont'` in the integrated tree.
The checks cover the two exact LAH1 replacements, waterline continuity,
daylight hours, quiet replay, motion, masking and printable ASCII.
Inspect the public camera links after the matching source is deployed.

On December 30, 2026, matching native captures at 1×, 3.55×, 7.7×, 21× and
32× covered day, dusk and night. At 3.55× mean brightness of changed
pixels moved from 169 to 162 by day and from 12 to 16 at night, close to
16 in adjacent night pixels. At 21× the lit deck above dark water raised
night brightness from 19 to 24. The fraction of changed night pixels with
a channel spread above 85 fell from 0.98% to 0.01% at that camera.

Next verify the parking access and watch the dock project for completion.
