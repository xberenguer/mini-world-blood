# Across the Mojave by I-15

The [shared route](../../src/mojaveroad.blood) starts at the Las Vegas
Spaghetti Bowl, beside downtown. It follows I-15 south through Primm,
Baker, Barstow and Cajon Pass. A curved connector at Ontario leads
to I-10 west. At I-5 the line continues on the downtown spur to
US 101 north, ending at N Broadway by the Los Angeles Civic Center.

This is a **432.981 km landscape guide** with no street directions,
traffic observations, lane rules, closures or estimated arrival times.
The line follows one mapped carriageway. A reverse seek retraces it.
Other carriageways can be farther away, especially in the mountains.
The coordinates are available offline. Drawing and travel controls
are separate work.

## Using the route

* `mojave_road_point(i:u64)` reads each of `MOJAVE_ROAD_COUNT` ordered
  knots. The 397 triples hold cumulative distance, easting and northing
  in integer metres. Out-of-range indices hold at the end.
* `mojave_road_at(metre:f64)` clamps the distance between zero and
  `MOJAVE_ROAD_LENGTH`. The result includes `metre`, `east`, `north`
  and a unit vector `dx,dy` pointing toward LA in east and north axes.
  Position interpolates continuously. Direction follows the outgoing
  segment at each knot and the incoming segment at the end. Turns
  can change heading by up to 23.8 degrees in one step.
* The map is UTM zone 11N, EPSG:32611. The 1,920 × 1,600 overview
  covers east [320000, 704000) and north (3712000, 4032000].
  For a 200 m pixel grid with row zero at the top, use
  `floor((east - 320000) / 200)` and
  `floor((4032000 - north) / 200)`. An exact horizontal boundary
  belongs to the row below it. Centre (512000, 3886000) selects
  column 960 and row 730. Connect **every** pair of
  consecutive knots. The longest straight chord spans 14.47 km.

## Source geometry

Source is the U.S. Census Bureau,
[2026 TIGER/Line All Roads](https://www2.census.gov/geo/tiger/TIGER2026/ROADS/).
Use the county ZIPs for
[Clark](https://www2.census.gov/geo/tiger/TIGER2026/ROADS/tl_2026_32003_roads.zip),
[San Bernardino](https://www2.census.gov/geo/tiger/TIGER2026/ROADS/tl_2026_06071_roads.zip)
and [Los Angeles](https://www2.census.gov/geo/tiger/TIGER2026/ROADS/tl_2026_06037_roads.zip).
The [2026 release notes](https://www2.census.gov/geo/pdfs/maps-data/data/tiger/tgrshp2026/TGRSHP2026_TechDoc_Ch3.pdf)
describe updates through July. The
[Census accuracy limits](https://www2.census.gov/geo/pdfs/maps-data/data/tiger/tgrshp2026/TGRSHP2026_TechDoc_Ch1.pdf)
apply to the source. Retrieved December 28, 2026 UTC.

Read the following `LINEARID` records in order. Both vertex indices
are inclusive and zero-based in the original shapefile. A descending
range reverses that part. Use the three S1630 ramps and the indicated
parts of the S1100 records only. Filtering by highway name alone can
select aliases, parallel lanes and a turn back toward the east near
I-710. All eight joins match exactly in the source longitude and
latitude. Keep each shared endpoint once.

| County | Road | LINEARID | Vertices | Final knot range |
| --- | --- | --- | ---: | ---: |
| Clark | I-15 | 1104486562246 | 645 → 0 | 0–38 |
| San Bernardino | I-15 | 11020508601175 | 0 → 2000 | 38–290 |
| San Bernardino | Ramp | 1104262100752 | 0 → 10 | 290–292 |
| San Bernardino | Ramp | 1101438197847 | 0 → 9 | 292–293 |
| San Bernardino | Ramp | 1102341945889 | 0 → 14 | 293–295 |
| San Bernardino | I-10 | 11015922199662 | 324 → 0 | 295–310 |
| Los Angeles | I-10 | 11042973271873 | 517 → 37 | 310–369 |
| Los Angeles | I-10 and spur | 11041743145179 | 0 → 137 | 369–392 |
| Los Angeles | US 101 | 1109072947921 | 75 → 122 | 392–396 |

### Distance and simplification

1. Project the 3,667 distinct NAD83 vertices from EPSG:4269 using
   longitude first. The check used PROJ 9.8.1, NAD83 to WGS 84 (1)
   and WGS 84 UTM zone 11N. Sum consecutive planar Euclidean distances
   before rounding. The result is 432,981.237 m. A separate GRS80
   geodesic sum gives 433,108.811 m. Neither includes vertical grades.
2. Preserve all record joins and every source index in the milestone
   table below. Round their distances, eastings and northings to the
   nearest metre. Within each interval, interpolate the two rounded
   coordinates at every intermediate vertex's unrounded cumulative
   distance using the rounded endpoint distances.
3. If the largest Euclidean error exceeds 10 m, retain that vertex
   and repeat on each side. The result has 396 straight segments and
   no self-intersection. Their chord sum is 432,873.861 m. Using the
   original distance at each knot keeps all landmark timings aligned
   with the full route, even where the chords cut bends.

An independent readback of the Blood table checked the union of all
4,063 original and reduced distance breakpoints. Both positions vary
linearly between breakpoints, so the maximum separation occurs at an
endpoint. The largest error was 9.994 m, just under 0.05 overview
pixels. The full and reduced curves hold their last point beyond
their respective end distances. At every integer metre from 0 through
432,981 the reduced path stayed within the map, with consecutive
displacements of 0.987–1.008 m.

## Independent alignment check

Compared points every 5 m from the start of each section to the nearest
segment of the corresponding directional state network in EPSG:32611.
State records served only as checks. The Ontario ramp has no equivalent
in these mainline selections, so its 689 m use the three joined Census
records alone.

| Section | Samples | Median offset | Largest offset |
| --- | ---: | ---: | ---: |
| Nevada I-15 | 13,798 | 4.06 m | 57.60 m |
| California I-15 | 59,376 | 1.87 m | 15.26 m |
| I-10, downtown spur and US 101 | 13,286 | 1.86 m | 17.70 m |

* [NDOT Statewide Routes](https://services1.arcgis.com/9Y4hSlLf13E9S0Eo/ArcGIS/rest/services/StatewideRoutes/FeatureServer/0)
  lists `IR15S` as `403CL`. Use the open-ended record. The service
  reported an August 27, 2026 data update. The largest disagreement
  lies about 2.05 km from the start near Charleston Boulevard.
* [Caltrans State Highway Network Postmiles](https://data.ca.gov/@caltrans/state-highway-network-postmiles)
  used a December 2, 2026 extraction. In the
  [postmile layer](https://caltrans-gis.dot.ca.gov/arcgis/rest/services/CHhighway/SHN_Postmiles/FeatureServer/0)
  use SBD 15 SB, SBD and LA 10 WB and LA 101 NB including independent
  alignments. Include the downtown spur `LA.010.S.L` and exclude the
  separate `LA.010S..L` alignment.

These offsets measure agreement between maps. Roadworks and different
survey vintages can shift a line in either source. Recheck the joins,
especially Charleston and Ontario, with the next Census road release
or by December 2027.

## Milestones

Each source index is counted **after** joining the nine records and
before simplification. Knot numbers refer to the shared Blood table.
Cross-streets mark a mapped crossing, which can be grade-separated.
[Cajon Pass at SR 138](https://dot.ca.gov/-/media/dot-media/programs/environmental-analysis/documents/env/d8-ramna-20200814-a11y.pdf#page=133)
is a reference within the pass, away from the summit.

| Location | Source | Knot | Distance m | East m | North m |
| --- | ---: | ---: | ---: | ---: | ---: |
| Las Vegas / I-11 and US 95 | 0 | 0 | 0 | 665930 | 4004866 |
| W Charleston Boulevard | 42 | 5 | 1830 | 665474 | 4003144 |
| W Tropicana Avenue | 164 | 13 | 8835 | 663757 | 3996649 |
| I-215 | 217 | 14 | 12916 | 663823 | 3992569 |
| SR 160 / Blue Diamond Road | 251 | 15 | 15174 | 663866 | 3990311 |
| Sloan Road | 369 | 23 | 27936 | 662994 | 3977762 |
| Jean / SR 161 | 508 | 30 | 48685 | 651076 | 3960927 |
| W Primm Boulevard | 630 | 37 | 68385 | 645881 | 3942158 |
| Nevada–California | 645 | 38 | 68986 | 645695 | 3941587 |
| Nipton Road | 667 | 40 | 84722 | 640726 | 3926656 |
| Cima Road | 834 | 67 | 106776 | 620261 | 3923090 |
| Halloran Summit Road | 873 | 68 | 118295 | 609743 | 3918392 |
| Baker / SR 127 | 1021 | 79 | 148646 | 584295 | 3902664 |
| Rasor Road | 1180 | 97 | 168525 | 571866 | 3888238 |
| Basin Road | 1227 | 102 | 174645 | 566997 | 3884566 |
| Field Road | 1380 | 129 | 201667 | 542763 | 3874382 |
| Yermo Road | 1493 | 138 | 229404 | 517577 | 3863183 |
| Calico Road | 1518 | 141 | 232222 | 514777 | 3863008 |
| Barstow / I-40 | 1627 | 156 | 248642 | 499315 | 3860527 |
| Barstow Road / SR 247 | 1651 | 159 | 250070 | 497907 | 3860418 |
| Lenwood Road | 1722 | 170 | 257729 | 492213 | 3856805 |
| Victorville / SR 18 | 1999 | 203 | 298425 | 472406 | 3822679 |
| Cajon Pass / SR 138 | 2274 | 241 | 331639 | 456287 | 3796833 |
| I-215 | 2402 | 264 | 342083 | 460934 | 3788378 |
| SR 210 | 2575 | 282 | 356854 | 454269 | 3777407 |
| Ontario connector begins | 2645 | 290 | 365865 | 449709 | 3770184 |
| Join I-10 west | 2678 | 295 | 366554 | 449279 | 3769778 |
| Ontario / N Vineyard Avenue | 2788 | 300 | 372285 | 443606 | 3770170 |
| Los Angeles County | 3002 | 310 | 382089 | 434487 | 3771473 |
| Pomona / SR 57 | 3091 | 324 | 391461 | 425579 | 3769702 |
| I-605 | 3291 | 346 | 409635 | 407711 | 3769839 |
| I-710 | 3493 | 371 | 425397 | 392490 | 3769565 |
| I-5 / downtown spur | 3581 | 386 | 430149 | 387955 | 3768961 |
| Join US 101 | 3619 | 392 | 431293 | 386907 | 3768673 |
| N Alameda Street | 3657 | 395 | 432467 | 385755 | 3768865 |
| Civic Center / N Broadway | 3666 | 396 | 432981 | 385345 | 3769174 |

Run `blood test --engine native --release --guard --show-output -k "Mojave road"`.
The three focused checks cover exact anchors, all knots and midpoints,
approach continuity, turn direction, clipping and fractional seeks in
both orders. They passed on Apple silicon. No renderer is required.
