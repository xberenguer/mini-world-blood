# Greater Los Angeles freeway traffic

Fifteen pairs of separated carriageways use the exact lines in [the regional road file](LA_REGIONAL_ROADS.md). The two directions together cover 1,044.54 km. The dedicated [US 101 and Broadway streams](LA_ROADS.md) remain independent.

## Load and replay

Read at most `LA_REGIONAL_TRAFFIC_BYTES` from `la-regional-traffic.bin`. Validate the regional roads and `la_regional_traffic_valid(survey)` once before drawing. Leave the moving layer out if either file fails. LRT1 is 40,656 bytes, CRC32C `aab1e4c3`, SHA-256 `43aa93f9563d23cb532a41b8ee84deafdb3e579c7c653282fa41773297799bcb`.

Call `la_regional_traffic(mut view,depth,roads,survey,v,ms,day,active)` on a copy of the cached 1280 × 832 RGB scene. Supply the same camera, light level and district bits as the road pass, UTC milliseconds and the building depth plane. Nonzero depth hides traffic. The return value counts visible vehicles. The layer starts at zoom 0.012.

At I-10 and I-405 try City Hall offsets (−17647, −2258) m, zoom 1.0, light 0 and UTC 1798513200000. The isolated road test shows 602 vehicles drawn at the initial instant and 603 two seconds later, with 5,031 changed working samples. At light 256 and UTC 1798473600000, 544 visible vehicles increase to 545 after two seconds. These are modeled draws across the field of view. A vehicle passing under a deck remains in the schedule even while fully hidden.

## Directional coverage

The [release record](../../docs/ROADCHECKS.md#freeways-and-dated-access) identifies the 179 supported multi-lane spans, including I-710 at Willow. Inspect the three interior positions at local (3000, −26840) m and (2956, −28814) m, and the omitted extra ranks by the PCH bridge. PeMS and road records constrain these positions. The hourly split is modeled. Keep lane count, painted width, legal through movements, timing and demand separate.

The [local street loader](../../src/lastreetmap.blood) validates the original graph, geometry windows, opposing traffic and LAD1 bytes before applying the [eight-path Monterey Park speed correction](../../src/montereyspeed.blood) in memory. Preserve the daily counts and do not write the corrected clock back to the pack. When rebuilding, reconcile the registered limits with updated geometry and retire overlapping corrections.

## Source and interpretation

The [Caltrans Traffic Census Program](https://dot.ca.gov/programs/traffic-operations/census) publishes [2024 traffic volumes](https://dot.ca.gov/-/media/dot-media/programs/traffic-operations/documents/census/2024/2024-traffic-volumes-ca-a11y.xlsx). We use the `AHEAD_AADT` and `AHEAD_PEAK_HOUR` fields of the `2024 AADT DATA` worksheet. Each row describes a reference section in Los Angeles County. Extending its two-way totals along the corresponding pair and splitting them equally by direction are modeling assumptions.

| Route | Worksheet row | Reference section | Daily vehicles | Peak hour |
| --- | ---: | --- | ---: | ---: |
| I-5 | 550 | Valley View Ave | 158,000 | 10,100 |
| I-5 | 575 | Western Ave | 217,000 | 13,800 |
| I-5 | 598 | Calgrove Blvd | 193,000 | 12,300 |
| I-10 | 972 | I-405 | 243,000 | 14,700 |
| I-10 | 1016 | I-605 | 216,000 | 13,100 |
| SR 60 | 2700 | Crossroads Pkwy | 242,000 | 14,800 |
| SR 91 | 3680 | I-710 | 269,000 | 18,300 |
| I-105 | 4714 | Crenshaw Blvd | 283,000 | 17,300 |
| I-110 | 4793 | Century Blvd | 317,000 | 19,000 |
| SR 110 | 4820 | Avenue 52 | 110,000 | 6,600 |
| SR 118 | 4999 | I-405 | 224,000 | 18,400 |
| I-210 | 6165 | I-605 | 243,000 | 16,500 |
| I-405 | 6872 | Century Blvd | 322,000 | 20,000 |
| I-605 | 7020 | Beverly Blvd | 237,000 | 15,200 |
| I-710 | 7114 | I-405 | 176,000 | 11,300 |

Every ordinary 24-hour simulation day conserves the reference daily total. Weekdays assign the peak number to both 08:00 and 17:00 Pacific time. The remainder and the weekend hours follow the local US 101 model. The Pacific clock observes daylight saving changes. Speeds, headways, vehicle types and hourly variation are simulated. The [February 4 Alameda replay](../../docs/la/ALAMEDA.md) models caution near reported water on eastbound I-10. The [February 6 Arcadia replay](../../docs/la/ARCADIA.md) uses a reported eastbound speed on I-210. Current congestion and closures are unknown.

The desktop build allocates individual admissions to directional lanes at 1×. On SR 60 near Wilcox the checked cross section has four through lanes each way. Widths and lane splits elsewhere are modeled where separate lane evidence is unavailable. Smaller scales retain stable, progressively sparser subsets. Bodies and lamps fade near path ends. This model omits lane changes and ramp maneuvers.

## Where detailed streets cross the freeway

The regional clock keeps driving on I-10, SR 110, I-110 and I-5 through the detailed districts. The detailed survey supplies the pavement. Its street trips exclude those freeway lanes. Hiding a whole square at that boundary used to leave the mainline empty. [Signed offsets](../../src/lacityaxes.blood) place the same vehicles on the corresponding carriageway, measured perpendicular to the direction of travel. The offsets ease out over 120 m. At the Harbor Transitway split the affected stream fades across the uncertain connection. Bridges, tunnels and building depth still limit what can be seen.

The [section table](../../src/lacounters.blood) pairs 22 sections across both directions. Match the postmiles and back/ahead values in the [2024 Caltrans workbook](https://dot.ca.gov/-/media/dot-media/programs/traffic-operations/documents/census/2024/2024-traffic-volumes-ca-a11y.xlsx) with the [Caltrans point survey](https://gisdata.dot.ca.gov/arcgis/rest/services/CHhighway/Traffic_AADT/FeatureServer/0). Comments identify the survey points. Each daily count already includes both directions. The two carriageways share that demand and alternate the odd vehicle. Each [admission](../../src/lamainline.blood) retains its identity as the subset changes over 90 m at a section edge. Reference values in the table above still cover the rest of each path.

For example, 293,000 vehicles per day on one downtown SR 110 section gives a modeled 2,658 passages across both directions between 02:00 and 03:00 on a weekday. The Western–Normandie I-10 section uses 337,000 and gives 3,053. These are passages past a point. The number on screen depends on travel time through the view, occlusion, clock, zoom and glyph coverage. No live traffic feed or measured 02:00 split is implied. A view can also include local streets, US 101 and Broadway. Count those layers separately.

The renderer currently supports up to four departure streams of 2,300 vehicles each per direction per hour on the new sections. [Tests](../../src/lamainlinetests.blood) check the full demand before that display limit, the selected subset and shared vehicle lighting. A rush hour above that ceiling is underrepresented. Matching demand alone does not establish observed queue lengths, speeds or lane usage.

## Which road passes over the other?

The [Federal Highway Administration National Bridge Inventory](https://services.arcgis.com/xOi1kZaI0eWDREZv/ArcGIS/rest/services/NTAD_National_Bridge_Inventory/FeatureServer/0) in the Bureau of Transportation Statistics National Transportation Atlas Database, dated June 20, 2025, identifies ten structures used here. Fields 006A and 007 identify the road crossed and the one carried. Fields 049 and 052 supply lengths and deck widths in metres. These are individual corrections to LRS1, which lacks grade information elsewhere.

| Structure numbers | Upper road | Lower road |
| --- | --- | --- |
| 53 1628 | I-10, dividing the 35.6 m width equally between its carriageways | I-405 |
| 53 1630G | Northbound I-405 to westbound I-10 connector | I-10 and I-405 |
| 53 0905, 0904, 0906, 0907, 0908 | 42nd, 43rd, Vernon, 47th, 49th | I-110 |
| 53 1373, 1379, 1374 | North Broadway, Pasadena, Humboldt | I-5 |

Center each straight deck between its intersections with the two lower carriageways. Six consecutive links on Census LINEARID 1104492478089 trace the central part of the 398.4 m connector. The approaches blend back into the ordinary roadway. At street scale the cached road painter and moving lights use the same projected spans. The probe checks all 24 crossings with the lower centerlines. To inspect the stack use `--la-view 1798478546000 -17634000 -2260000 12500` and repeat at 1798514508000 for night.

Use `la_regional_roads_lit(mut view,data,v,light,active)` for sun casts. The illustrative deck heights step up by 5.8 m per level. The upper connector therefore casts a shorter shadow on I-10 than on the ground. The day-level-only test API omits directional shadows. Mainline ticks use the 12 ft broken white segments and 36 ft gaps from the [2026 California MUTCD, Figure 3A-102(CA), sheet 2](https://dot.ca.gov/-/media/dot-media/programs/safety-programs/documents/ca-mutcd/2026/2026-camutcd-2026-3a-a11y.pdf#page=7). Spacing follows the nearest of four ground axes. Lane divisions are visual estimates and do not indicate surveyed lane counts or current restrictions.

## Streets near the detailed districts

The [City of Los Angeles Bureau of Engineering, NavigateLA](https://maps.lacity.org/arcgis/rest/services/Mapping/NavigateLA/MapServer) supplies mapped [curbs](https://maps.lacity.org/arcgis/rest/services/Mapping/NavigateLA/MapServer/324) and [sidewalks](https://maps.lacity.org/arcgis/rest/services/Mapping/NavigateLA/MapServer/327). On December 29, 2026 we compared fourteen 1,160 m squares with Census roads in local UTM coordinates. The center coordinates and local street medians are recorded in `la_street_local`.

For each square, request both layers with a 600 m half-extent, input and output EPSG:32611, two decimal places. Use only geometry and feature class. Clip each LRS1 link to the inner 580 m half-extent, skip links shorter than 10 m, and take a cross section every 10 m starting 5 m from the clipped start. On each side take the first curb polygon intersecting the perpendicular from 1.7 to 22 m away. Exclude walks spanning less than 0.45 m along the cut. Partial coverage, curb ramps, intersections and differences in survey date can affect the result.

| Regional road | Paired curb samples | Median paved width | Median setback | Median walk |
| --- | ---: | ---: | ---: | ---: |
| Principal | 2,014 | 21.3 m | 0.2 m | 3.5 m |
| Minor arterial | 2,164 | 17.0 m | 0.2 m | 2.7 m |
| Collector | 4,117 | 12.0 m | 1.2 m | 1.5 m |
| Local | 11,140 | 10.9 m | 1.5 m | 1.5 m |

The local street treatment blends toward the nearest sample inside 1,350 m. Median local widths are 12.15 m at (−3200, −300) and 11.94 m at (3850, −1070). Concrete walks fade down where fewer cross sections meet mapped sidewalks. A density estimate uses the interpolated surface street length on the surrounding 4 km tiles. Links shorter than 60 m contribute proportionally less so bends do not dominate. Between 110 and 190 km of weighted streets per tile, the profile moves from the previous rural treatment to these urban estimates. These widths and surface colors are illustrative. They do not identify individual sidewalk access, parking or lane restrictions. The eight surveyed street overpasses use the available NBI 051 roadway width inside the 052 deck.

Try `--la-view 1798478546000 -3200000 -300000 3300` and `--la-view 1798478546000 3850000 -1070000 2200`. Repeat at UTC 1798514508000 for evening. At zoom 0.36 and below the earlier overview treatment still applies.

### Alley exceptions on existing streets

Of the pinned LRS1 local records, 336 correspond to S1400 features whose names contain the whole word “Alley” or “Aly”. Keep these narrow. In Boyle Heights 21 of those links follow seven Census lines marked “Unnamed Road-Alley”. The Census axes cross two LAH1 roofs for 11.3 m in total. At street scale replace them with the eight numeric segments of [City alley records](https://maps.lacity.org/arcgis/rest/services/Mapping/NavigateLA/MapServer/338) 1407, 1408, 1413, 1414, 6560, 6567 and 6568. All are asphalt. No replacement axis intersects a LAH1 footprint. Half-widths of 1–2 m allow for the closest building margins. See `--la-view 1798478546000 3445000 -1081000 13800`.

To check the exact records, place the five pinned county ZIP files from the [regional build](LA_REGIONAL_ROADS.md) in `INPUT`. Download the [City's mapped asphalt and concrete alleys](https://maps.lacity.org/arcgis/rest/services/Mapping/NavigateLA/MapServer/338/query?where=SURFACE+in+%28%27PC%27%2C%27AS%27%29&outFields=OBJECTID%2CSURFACE&outSR=32611&geometryPrecision=2&orderByFields=OBJECTID&f=json) as `INPUT/alleys.json`. The 10,756 records have SHA-256 `59397dc20d45af5416b256bf8fe32c2b1af093c7fcd41ad86179e757ee794f92`. The checker will reject a different survey.

```sh
python3 tools/terrain/check_la_streets.py INPUT /tmp/la-regional-roads.bin INPUT/alleys.json
```

## Rebuild and check

Use the regional road packer's environment plus openpyxl 3.1.5. The Los Angeles County ZIP is the same 2026 TIGER/Line All Roads source used by LRS1. Credit the U.S. Census Bureau and Caltrans. Download the workbook linked above and keep all inputs outside Git. All three inputs are checked by SHA-256.

```sh
python3 tools/test_pack_la_regional_traffic.py
python3 tools/pack_la_regional_traffic.py /tmp/la-regional-roads.bin \
  INPUT/tl_2026_06037_roads.zip INPUT/2024-traffic-volumes-ca-a11y.xlsx \
  /tmp/la-regional-traffic.bin
blood test --release --guard -k 'LA traffic'
tools/check_la_roads.sh /tmp/la-regional-roads.bin /tmp/new-freeway-frames \
  --highways /tmp/la-regional-traffic.bin
```

The signed Census LINEARIDs in `RUNS` specify source order and reviewed half-open link slices. A negative ID reverses the path before slicing. The packer requires contiguous primary lines, excludes duplicated links and checks right-hand travel at 41,676 stations. Each test uses the local tangent over 30 m, a nearest opposing line within 125 m and a signed lateral clearance of at least 4 m. Stations are 25 m apart outside 50 m end margins.

The 64-byte little-endian header includes the LRS1 CRC32C. Thirty 32-byte path records store the link range, length in cm, daily and peak counts, route number, source row and a reserved word. Each of the 4,954 eight-byte links stores its LRS1 index in bits 0–19, tile in bits 20–29, reverse flag in bit 30, then cumulative distance in cm.

The release probe checks every link and all counts, replays time jumps and a fully covered depth plane, exports sixteen printable 5×7 frames and checks 48 timestamps at each of fourteen cameras, plus five replay and depth checks at each of two Wilcox cameras. In the 672-frame sweep, every changed working sample must land on a regional road and outside active detailed roads.
