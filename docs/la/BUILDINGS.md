# Los Angeles building survey

<a href="https://xberenguer.github.io/mini-world-blood/la/#view=1798408836217,-1057000,-265000,2350"><img src="../gallery/la-skyline.webp" alt="Daylight on the glass and granite towers of the Financial District" width="100%"></a>

Map data © [OpenStreetMap contributors](https://www.openstreetmap.org/copyright) · [ODbL 1.0](https://opendatacommons.org/licenses/odbl/1-0/) · [Survey credits](SOURCES.md)

The Civic Center and Echo Park districts share [City Hall](https://ohp.parks.ca.gov/pages/1067/files/CA_Los%20Angeles%20County_Los%20Angeles%20City%20Hall_DRAFT.pdf#page=73) as their anchor. WGS84 at 34.053762, -118.242921 rounds to 385288 E, 3768814 N in UTM zone 11 north (EPSG:32611). Local easting and northing are metres from that point. The second 4 km square is centered 1,500 m west and 2,250 m north. Their union is 27.625 km².

## Dated sources and permission

* County of Los Angeles, LARIAC, Pictometry and EagleView. 2020. [Countywide Building Outlines](https://www.arcgis.com/home/item.html?id=e6a1e375e12a4fe6849d896a26ec028a), County of Los Angeles Enterprise GIS. Accessed December 28, 2026 Pacific time. The [County terms](https://egis-lacounty.hub.arcgis.com/pages/terms-of-use) and [published license text](https://www.arcgis.com/sharing/rest/content/items/799d631faeae4703949b0061cef7a611/data?f=json) allow copying, adaptation, distribution and commercial use without implying endorsement. These outlines serve informational purposes. The County makes no warranty.
* U.S. Geological Survey, [3D Elevation Program](https://www.usgs.gov/3d-elevation-program), [CA_LosAngeles_1_B23](https://s3-us-west-2.amazonaws.com/usgs-lidar-public/CA_LosAngeles_1_B23/ept.json), work unit 300609. [Collection metadata](https://www.fisheries.noaa.gov/inport/item/80274) dates acquisition to winter 2023 through winter 2024. 3DEP products have no use restrictions. The [public LiDAR archive](https://registry.opendata.aws/usgs-lidar/) provides the numeric point files without an account.

Roads and activities load separately. The building data contain coordinates, shape indices, measured or estimated elevations, numeric rendering flags and position-derived seeds. They do not encode parcel information, addresses, people, source identifiers, access rights or route clearances.

## Coverage

| Quantity | Civic Center | Echo Park addition |
| --- | ---: | ---: |
| County records including courtyards | 8,354 | 19,632 |
| Separate courtyard records skipped | 349 | 377 |
| Shared building identifiers already owned by Civic Center | 0 | 3,745 |
| Unique candidate outlines | 8,005 | 15,510 |
| Height below 2 m | 29 | 363 |
| Remaining area below 15 m² | 337 | 666 |
| Earlier overlapping record retired | 1 | 0 |
| Reserved for separate activity | 1 upper railway station | 1 boathouse |
| Buildings in LAB1 | 7,637 | 14,480 |
| County heights kept | 7,069 | 14,426 |
| Low annex height corrections | 37 | 7 |
| Elevated passages | 17 | 2 |
| Buildings with two to eight roof levels | 514 | 45 |
| All solids including levels | 9,229 | 14,580 |
| Interior 3DEP returns | 7,869,453 | 511,593 |
| Outlines with any retained returns | 7,110 | 12,208 |

Footprint years for the two editions respectively are 6,532 and 12,293 from 2008, 291 and 553 from 2014, 335 and 853 from 2017, and 479 and 781 from 2020. The survey includes historical structures. Subsequent demolitions or construction can disagree with the outlines.

The first inventory samples 411 EPT blocks, 17,304,350 points and 125,120,093 compressed bytes. The second uses 82 blocks and 2,544,789 points, including 20 existing blocks. Selective sampling favors buildings at least 28 m tall with areas above 150 m². The finest cells are near City Hall. The exact inputs are in the [first inventory](../../tools/terrain/la_sources.txt) and [second inventory](../../tools/terrain/la_park_sources.txt). The source reader checks every digest before numerical decoding.

## Reproduction

Use an external workspace. The measured build used Python 3.12.16, NumPy 2.6.0, Shapely 2.2.0 with GEOS 3.14.1, SciPy 1.18.1, pyproj 3.8.0 with PROJ 9.8.1, laspy 2.7.0 and lazrs 0.9.0. Only the explicit download commands contact the public services. Existing checked inputs support a fully offline build. A changed public response requires a fresh review.

```sh
work="$(mktemp -d)"
cache="$work/cache"
export PROJ_NETWORK=OFF
python3 -B -m unittest tools.terrain.test_la_buildings
python3 -B tools/terrain/la_sources.py "$cache" --download
python3 -B tools/terrain/la_sources.py "$cache" --download --echo-park
python3 -B tools/terrain/la_buildings.py "$cache" "$work"
python3 -B tools/terrain/la_buildings.py "$cache" "$work" --echo-park
python3 -B tools/terrain/check_la_buildings.py "$work/la-buildings.bin" --sources "$cache"
python3 -B tools/terrain/check_la_buildings.py "$work/la-echo-buildings.bin" --echo-park --sources "$cache"
python3 -B tools/terrain/check_la_buildings.py "$work/la-buildings.bin.gz"
python3 -B tools/terrain/check_la_buildings.py "$work/la-echo-buildings.bin.gz" --echo-park
```

The standalone checker uses the standard library without `--sources`. With sources, it reconstructs outlines independently, matches every complete Q4 footprint including holes, verifies the exclusions and compares roof profiles to withheld returns. Reproduction and transport pins are in [the checker](../../tools/terrain/check_la_buildings.py).

## Height and footprint uncertainty

County heights and elevations convert from feet using 0.3048 m per foot. The difference between supplied peak and building height estimates a single local ground datum. The model omits sloped ground and fine roof ornament. Upper wings use unclassified or building returns at least 2.3 m above that datum. Each oriented 1 to 5 m grid uses occupied cell medians, nearby supported neighbours and a three-cell median filter. Distinct height modes with enough support can form nested roofs. Every tier is clipped to its support. For a narrow deck, the fit also requires ground and elevated returns in multiple overlapping interior cells. The drawn underside is illustrative.

The holdout withholds complete 1 m squares by XY hash. It estimates prediction error within the same survey. Returns can hit walls, vegetation or ground. Dense sites contribute more points. The following diagnostics include county heights above 15 m with usable elevated holdouts. Errors are in metres.

| Group | Buildings | Held-out points | Mean absolute error before | After |
| --- | ---: | ---: | ---: | ---: |
| Civic Center | 1,022 | 933,792 | 35.675 | 11.141 |
| Adjusted Civic Center | 557 | 742,093 | 41.541 | 10.670 |
| City Hall | 1 | 15,856 | 102.191 | 3.658 |
| Echo Park addition | 174 | 32,246 | 11.311 | 4.402 |
| Adjusted Echo Park | 50 | 23,543 | 13.036 | 3.573 |

City Hall's eight levels rise from a 10.2 m lower mass through 21.5 m wings to 138.6 m. Its median absolute error falls from 116.756 to 0.496 m. The City Hall bridge over North Main Street has a measured upper surface near 15.3 m.

After Q8 preparation and Q4 storage all 22,117 wire outlines match the quantized source. Thin extensions sometimes collapse. Compared with unrounded survey polygons, median symmetric area difference is 0.366% downtown and 0.482% for Echo Park. The respective 95th percentiles are 0.983% and 1.049%, with maxima 7.461% and 4.085%. Bounds move by more than 12 cm for 19 and 10 outlines. The longest such change is 5.733 m along a narrow spike. All 1,692 upper terraces fit their supporting outline within 12 cm after separate rounding.

## LAB1 and the shared renderer

All integers are little-endian. A 64-byte header contains the magic `LAB1` and fifteen 32-bit words for size, EPSG code, shared E and N, district center E and N, radius, tile size, horizontal units per metre, vertical units per metre, building count, solid count, ring count, corner count and the maximum corners of one solid.

* Each of 256 tiles contains a 32-bit starting solid, 16-bit count and maximum height, then four signed 16-bit bounds. Order is west to east within rows from the south. A building belongs to one tile by centroid. The complete footprint can cross a tile or district boundary.
* Each 20-byte solid contains a 32-bit ring index, 16-bit ring count and height, 8-bit lower edge and flags, a 16-bit coordinate seed and four signed 16-bit bounds. Bits 0 to 4 respectively mark a base, upper tier, LiDAR adjustment, raised deck and City Hall. Heights use decimetres.
* A 32-bit first-vertex index per ring plus a final sentinel precede signed 16-bit Q4 easting and northing pairs relative to the tile center. Bounds use the same units. Closing edges are implicit. Even-odd intersection pairs leave surveyed courtyards open.

[Shared Blood](../../src/labuildings.blood) uses the same camera for the 1280 × 832 working grid as streets. Off-screen casters can reach the visible street. Apply the union of all ground shadows once. The facade and roof passes retain the highest visible decimetre plus one in the depth grid, with zero for ground. A final sun-plane sweep estimates relief shading on visible elevated receivers. This last estimate cannot include an invisible tower beyond the frame. Surface colors, windows and occupancy are illustrative. The final display uses only the shared 5 × 7 printable font.

A native Blood proof checked 121,856 printable cells at each of 18 poses. Reproducible registration controls include City Hall at (33, 21), zoom 6, Bunker Hill at (-674, -261), zoom 10, and the lake at (-1600, 2200), zoom 3. Three boundary cameras at (-2000, 1500), (-2000, 2000) and (-615, 2000) check that both districts use one projection.

## After sunset

City Hall's upper piers and cornices turn white above the warmer lower stonework. See the [restoration lighting designer](https://hlblighting.com/project/los-angeles-city-hall/). The glass ring on [U.S. Bank Tower](https://www.latimes.com/entertainment-arts/story/2020-03-06/architect-henry-cobb-los-angeles-skyline-crown-library-tower) and the [programmable Wilshire Grand sail](https://www.lightingdesignalliance.com/portfolio-item/wilshire-grand-tower/) use white and blue respectively. The two towers use a coordinate seed plus the surveyed tier height. Only the existing wall faces light up. The colors illustrate normal evenings, with no live events or signs. The lighting state controls groups of adjacent bays, quieter floors and warmer lobbies. No occupancy data is collected.

In the native proof, 14 daylight frames retained their previous RGB hashes. All 28 poses retained their occupied depth sample count and peak height. At (-640, -225), zoom 2 and window level 79, the share of pixels above weighted brightness 112 rose from 5.09% to 10.59% in the central 1000 × 770 crop. At (62, 43), zoom 6.5, it fell from 16.77% at level 79 to 9.70% at level 8. The comparison uses fixed light and 0.21 R + 0.72 G + 0.07 B to estimate on-screen brightness.

### Gloria Molina Grand Park, New Year's Eve 2026

The [NYELA schedule](https://grandparkla.org/nyela/) lists a City Hall countdown at 11:55 p.m. and the first post-midnight set at 12:02 a.m. Pacific. Only during that interval on December 31, 2026 and January 1, 2027, the renderer adds original abstract light to the surveyed City Hall walls. Color bands rise into gold at midnight and shift toward turquoise. This is a simulation independent of the show's production. It includes no media from the event.

`la_civic_display` takes the current surface, read-only height buffer, Civic LAB1 pack, camera and UTC milliseconds. Apply it once to a fresh copy of the static scene before activities. In a native proof at (62, 43) and zoom 6.5 the effect changed 29,565 working samples at midnight. No ground, terrace roof heights or samples before the start or from the end changed. The 28 control frames without the effect retained their previous hashes.

## South Park, USC and Exposition Park

The third 4 km square is centered on (−2750, −2750), or 382538 E, 3766064 N. It adds 14.4375 km² outside the earlier districts. The total area becomes 42.0625 km². The [additional inventory](../../tools/terrain/la_south_sources.txt) uses the same County and USGS products, credits, dates and terms as the first two districts.

From 15,659 County records, the additional survey removes 829 identifiers already owned by the Civic pack and 177 separate courtyard records. The latter stay open as holes in their parent polygons. Of 14,653 remaining candidates, 52 fall below 2 m and another 658 fall below 15 m². Two tall outlines lacked support in newer elevation data. The training set had fewer than one elevated return in fifteen for each site. Independently, only 2 of 95 and 1 of 12 withheld points reach 2.3 m above local ground. Both sites remain open.

The 253 elevation tiles include 9,983,848 returns, of which 3,566,602 survive the building and elevation bounds. The pack has 13,941 buildings. Of these, 13,762 use the County profile, 145 have terraces, 10 have elevated decks and 24 have a lower measured roof. The 296 additional tiers include six levels on the 71,808 m² Convention Center outline, five on the nearby arena, and four on the Coliseum bowl. These are simplified elevations from the dated survey. Later construction may differ.

All 13,941 Q4 footprints matched the quantized outlines. Relative to the unrounded survey the 50th, 95th and maximum symmetric area differences were 0.435%, 0.991% and 9.269%. For 24 outlines the bounds changed over 12 cm, up to 3.772 m on a thin extension. Tests on 336,072 withheld points in 339 buildings over 15 m gave a mean absolute height error of 2.501 m, down from 11.833 m. On 303,869 points in the adjusted subset the figures were 2.318 m and 12.639 m.

Add these commands to the earlier reproduction steps.

```sh
python3 -B tools/terrain/la_sources.py "$cache" --download --south
python3 -B tools/terrain/la_buildings.py "$cache" "$work" --south
python3 -B tools/terrain/check_la_buildings.py "$work/la-south-buildings.bin" --south --sources "$cache"
python3 -B tools/terrain/check_la_buildings.py "$work/la-south-buildings.bin.gz" --south
```

The third pack uses the same LAB1 format. `la_building_districts` combines shadows first, then draws bodies in a shared depth field. An empty slot leaves that district out. The staged shadow and body functions accept each verified district independently. The installation can add the new pair of survey files without altering the previous files.

A native proof kept all 28 earlier frame hashes without the extension. The Civic day and night controls at (33, 21) zoom 6 and the lake at (−1600, 2200) zoom 3 also matched with the extension present. Additional cameras checked the Convention Center at (−2450, −1340) zoom 5, the Coliseum at (−4170, −4330) zoom 4 and the overlap corner at (−2000, −2000) zoom 6.1. At (−3200, −300) zoom 10 no surveyed building or material entered the uncovered gap.

## Road decks on the connected desktop

A tagged bridge casts along the same local solar vector as a building.
The encoded grade determines which lower surfaces can receive the shadow.
One level uses the shared Nevada portal estimate of about 5.45 m. Actual
clearance is unknown. Relative layer tags alone do not create a bridge.
A shared mask combines deck and roof shade once. The road keeps its
pavement, lane markings and recorded lamps at night, with no solar cast.
The standalone drawing helpers with only a brightness argument omit
casts because they have no sun direction.
