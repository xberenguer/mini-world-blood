# The I-15 signs

Look between the gold Mandalay Bay towers and the black stadium roof. Four small south-facing displays run original campaigns there. The tall gold frame cycles through a pool sunrise, surf, lanterns and moonlight. The stadium screens move from a field and a ball to concert lighting. Their largest panels span roughly two ASCII columns, so the stories use colour and silhouette. The content, timing offsets and exposure curves are simulated. There is no ad feed.

## Locating the signs

The [USGS Clark County survey](https://rockyweb.usgs.gov/vdelivery/Datasets/Staged/Elevation/metadata/NV_ClarkCounty_B22/USGS_NV_ClarkCounty_B22_Project_Report.pdf#page=1) collected lidar between July 8 and August 1, 2022. Small local samples of the public [3DEP point cloud](https://registry.opendata.aws/usgs-lidar/) from `NV_ClarkCo_2_B22` give approximate midpoints and heights. The heights use the cluster of returns at the top of each structure relative to nearby classified ground. The projection uses the map's [registration](../src/mapdata.blood) and [0.275 vertical samples per metre](../src/cartography.blood). Positions are approximate, especially on the short angled boards.

| Structure | Latitude, longitude | Height | Ground x, y | Visible samples, including frame |
| --- | --- | ---: | --- | ---: |
| Mandalay Bay west | 36.089509, −115.180016 | 56 m | 1384.7, 1170.2 | 66 |
| Stadium [pedestal](https://www.openstreetmap.org/node/5901492421) | 36.091530, −115.181513 | 37.8 m | 1287.3, 1151.5 | 34 |
| Stadium [north board](https://www.openstreetmap.org/node/11581280960) | 36.092501, −115.181558 | 12.5 m | 1257.3, 1131.2 | 9 |
| Stadium [south board](https://www.openstreetmap.org/node/11585160796) | 36.090441, −115.181650 | 12.5 m | 1316.3, 1177.4 | 9 |

Map and sign tags © [OpenStreetMap contributors](https://www.openstreetmap.org/copyright), [ODbL](https://opendatacommons.org/licenses/odbl/1-0/). The December 26, 2026 [Nevada extract](https://download.geofabrik.de/north-america/us/nevada.html) marks a lit pedestal between two lit electronic boards on poles. [YESCO](https://www.yesco.com/yesco-completes-nearly-4000-custom-signs-at-allegiant-stadium/) reports a 124 × 44 ft pylon with an 80 × 36 ft electronic section. The survey agrees with that height to within a metre.

[MGM's sponsorship guide](https://assets.contentstack.io/v3/assets/bltc6ce635bc4868eb2/blt3c94703ac8ed966e/mandalay-bay-meetings-convention-sponsorship-guide-no-pricing.pdf#page=17) identifies the freeway and boulevard marquees. [UNLV's 2002 survey](https://special.library.unlv.edu/ark:/62930/d1fb4wt68) describes their paired legs and moulded crowns. [Spotlight Outdoor's 2025 inventory](https://static1.squarespace.com/static/6041804551d4863950d2dba0/t/68224e7083f7512a7b186a49/1747078777613/SpotlightOutdoor_MarqueeDeck_2025.pdf#page=20) lists one south-facing 70 × 51 ft freeway screen. The eastern pylon near 36.091890, −115.173373 rises about 64 m but the [gold tower](https://www.openstreetmap.org/way/27858550) hides it from this camera. The [stadium](https://www.openstreetmap.org/way/691478555) also hides the lower portion of the central screen. Both exclusions follow the foreground surfaces in a local bake of the half-sample height field.

## Playback

[The Blood renderer](../src/marqueeview.blood) takes the same motion clock as the cars and the daylight of the selected Las Vegas time. It dims the LEDs after sunset, lights the trim and leaves the posts steady. The two large units hold each card for 14.36 seconds, then dissolve for 0.64 seconds. Fifteen seconds is a model choice based on [Spotlight's network spots](https://static1.squarespace.com/static/6041804551d4863950d2dba0/t/68224e7083f7512a7b186a49/1747078777613/SpotlightOutdoor_MarqueeDeck_2025.pdf#page=3). Actual durations vary. For example, a [2025 convention](https://envision.freeman.com/show/black-hat-usa-2025/signs-and-graphics/marquee-signs/marquee-sign-mandalay-bay) offered eight seconds on the boulevard unit.

[Local reporting in 2022](https://lvsportsbiz.com/2022/05/27/grass-does-grow-here-no-marijuana-advertisements-on-billboards-at-allegiant-stadium-nevada-cannabis-regulations-could-be-the-reason/) identifies Lamar as the operator of the stadium billboards. [Lamar](https://lamar.com/en/products/programmatic/media-formats) describes a rotation of six to ten seconds depending on location. The small boards use eight seconds, including a 240 ms dissolve. They are about 229 m apart. A northbound traveller moving at the model's 25.5 m/s sees the next card about nine seconds later. Slower trips encounter other parts of the loop.

## Checks and next steps

Call `marquee_overlay(mut view,pan,phase,t.daylight)` after the extended map and before arena activity, road traffic and aircraft. Pass the same phase and light to the offline comparison. Run `blood test --release` for the [self-contained tests](../src/marqueetests.blood). They include half-step clipping, the exact column masks, reversal, the staggered board sequence, dimming and ASCII cache reuse.

On macOS with Blood 0.0.22, the isolated comparison used `e40bd2a` with and without that hook, the same map and no live input. All 24 `--south-check` views matched the reference with the corresponding overlays. At noon, sunset and 22:00 on December 27, 2026, camera (1240, 920) changed only the 29 expected cells, or 1,015 output pixels. Camera (200, 832) changed 17 cells, or 595 pixels. The east and KLAS frames and both central proofs stayed byte-identical. The complete mask contains 118 source samples. Comparing motion phases 0 and 15,000 ms changes 58 of them, leaving the hardware steady.

A separate sweep with the arena and traffic from `0ba3d1c` and `d0de59f` checked 1,024 times across the January 2, 2027 game and all four pan parities. No car, signal or arena activity touched a sign. The closest visible lane centre was 4.52 source samples away. If the map registration, tower geometry or lanes change, recheck the roof and road masks before moving a sign. A later lidar survey could also refine the two short board angles.
