# Catch the freight at Crowder Creek

On the southbound [I-15 drive](I15ROUTE.md), look to the right after
Cajon Junction. The track runs below the road in the picture. The
train crosses a wash and the Pacific Crest Trail on its own bridge.
It never crosses the car's lane. The car overtakes the three diesels,
then leaves the curving line behind.

## Replay

Leave Las Vegas at 08:30 PST on December 27, 2026. Each command writes
a fresh `drive.ppm`. In the second frame the local clock reads
11:46:11.903 PST. The lead engine is crossing the bridge. The same
drive works continuously between these samples.

```sh
./projector --drive-view 1798389000000 11758658 7000
./projector --drive-view 1798389000000 11771903 7000
./projector --drive-view 1798389000000 11780863 7000
./projector --drive-view 1798389000000 11794185 7000
```

By distance, compare the same 326,650 m position at 3.5× in daylight,
at 7× with empty rails, and at 7× when the lead lights pick out the
track at 00:28:34.575 PST on December 28.

```sh
./projector --drive-at 1798389000000 326650000 3500
./projector --drive-at 1798389600000 326650000 7000
./projector --drive-at 1798434933568 326650000 7000
```

## Ground and track

The [track](../../src/tripcajon.blood) follows 52 points of Main 3
on the BNSF Cajon Subdivision, rounded to centimetres in WGS84 / UTM
11N. The source is © [OpenStreetMap contributors](https://www.openstreetmap.org/copyright)
under [ODbL 1.0](https://opendatacommons.org/licenses/odbl/1-0/).
The December 29, 2026 Overpass extract at 10:08:33 UTC uses ways
48909717, 104332397, 104332373, 104332399, 898567890, 104332427 and
104332433 in the downhill direction. At the ends, details thin out
before the State Route 138 overpass and beyond the short southern
span. The nearest point to the I15B car path is 43.2 m away.

The [93.33 m bridge](https://www.openstreetmap.org/way/104332397)
starts at 457233.33 E, 3795942.64 N. Ways 104333845 and 766588336
put the trail and intermittent Crowder Creek underneath at about
23 m and 69 m along the bridge. The
[local trail account](https://edition.pagesuite.com/tribune/article_popover.aspx?guid=817e8e6d-a3dd-45c6-b8d2-5b44bc4249a1)
also describes this underpass. The ordinary scene shows a dry channel.

* [USGS 3DEP tile w1944n1469](https://rockyweb.usgs.gov/vdelivery/Datasets/Staged/Elevation/LPC/Projects/CA_SoCAL_Wildfires_2018_D18/CA_SoCal_Wildfires_B1_2018/LAZ/USGS_LPC_CA_SoCAL_Wildfires_2018_D18_w1944n1469.laz)
  has July 21–26, 2018 returns in this area. Transform the horizontal
  coordinates from NAD83(2011) Conus Albers to UTM 11N. Fit elevation
  along the track within 1.4 m of the axis from −56 to +95 m, trimming
  residuals at 1, 0.25 and 0.15 m. The 1,903 retained samples give
  907.02 m NAVD88 at zero and a local fall of 1.99%. The dry bed beside
  the deck lies roughly 3.5 m lower. Only local relief is added to the
  shaded atlas ground. The pier, abutments, approach transitions,
  bank texture and short southern bridge height are approximations.
* The 21 groups of trees use 10 m patches, with at least 42 elevated
  returns 3–18 m above nearby ground and at least 68% of those samples
  above a vegetation index of 0.28. The red and near-infrared bands
  come from [USDA NAIP](https://apps.geo.fpac.usda.gov/geo-imagery/rest/services/naip/conus_naip/ImageServer)
  tile `m_3411745_sw_11_060_20240507` of May 7, 2024. Height uses the
  80th percentile. Each crown represents a patch of vegetation.

## Modeled passages

[Southern California's regional rail study, pp. 13 and 16–18](https://www.scag.ca.gov/sites/default/files/2024-05/comprehensive_regional_goods_movement_plan_and_implementation_strategy_-_regional_rail_simulation_findings_0.pdf#page=13)
describes the steeper Main 3 descent, historically separated downhill
moves and domestic double-stack traffic. The [November 2024 observations
at the I-15 crossing farther uphill](https://calelectricrail.org/wp-content/uploads/2025/04/Cajon-Sub-OCS-electrification-appendices-BYanity-2025.01.19.pdf#page=81)
also show stacked containers on Main 3. [Greenbrier's three-unit car](https://www.gbrx.com/railcars/maxi-stack-iv-car/)
measures 203 ft 9.75 in over couplers, or 20.70735 m per platform on
average. [Union Pacific explains how the wells carry paired containers](https://www.up.com/news/service/tr121421-what-is-a-well-car-rail-car).

The [simulation](../../src/tripcajontrain.blood) samples one kind of
freight. Four illustrative passages per 24 hours on average have
clock-dependent timing, 23–33 three-unit cars, a mix of single and
double loads and a steady 8.1–10.1 m/s through the curve. No live
dispatch, observed schedule or current count is implied. The daytime
replay is deliberately timed for one of those trains. Colours, engine
dimensions, lights and car order are original approximations.

The 7× daylight drive showed at least 60 seconds of passing freight.
In 160 day and night samples at 1.5×, 3.5×, 7× and 14×, none of the
rail layer’s changed samples touched the I15B highway. The 7× frame
changed 1,585 printable cells for the train alone. An arm64 release
probe averaged 0.34 ms at 7× in daylight, 0.56 ms at 14× and about
9 ns away from the scene. These are local layer timings.

Run `blood test --release --guard -k 'Cajon Main'` for geometry, driver
separation, quiet intervals, printable ASCII, camera clipping and rewind.
