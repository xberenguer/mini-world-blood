# The I-15 signs

<a href="https://xberenguer.github.io/mini-world-blood/#view=1798437600000,1360,1060"><picture><source media="(prefers-reduced-motion: reduce)" srcset="https://xberenguer.github.io/mini-world-blood/gallery/marquees-i15.webp?v=vegas1"><img src="https://xberenguer.github.io/mini-world-blood/gallery/marquees-i15.gif?v=vegas1" alt="Freeway traffic passes between the pale stadium sign at left and warm Mandalay Bay sign at right" width="741"></picture></a>

[Open the freeway at night](https://xberenguer.github.io/mini-world-blood/#view=1798437600000,1360,1060) · Follow the moving lights down I-15. The two brighter rectangular signs stay steady and carry no simulated ads.

The registered survey lights the two tall south-facing signs between Mandalay Bay and the stadium roof. The pale warm and white fields come from the [April 2026 twilight drive, around 7:15](https://www.youtube.com/watch?v=RrthZx_C9SU&t=435s) and [May 2026 daylight drive, around 8:44](https://www.youtube.com/watch?v=Gyy8996fDoE&t=524s). Preview frames establish broad tones. Fine text and exact timing remain unknown. The smaller pair could not be identified individually in these views and stays on the base map.

## Locating the signs

The [USGS Clark County survey](https://rockyweb.usgs.gov/vdelivery/Datasets/Staged/Elevation/metadata/NV_ClarkCounty_B22/USGS_NV_ClarkCounty_B22_Project_Report.pdf#page=1) collected lidar between July 8 and August 1, 2022. Small local samples of the public [3DEP point cloud](https://registry.opendata.aws/usgs-lidar/) from `NV_ClarkCo_2_B22` give approximate midpoints and heights. The heights use the cluster of returns at the top of each structure relative to nearby classified ground. The projection uses the map's [registration](../src/mapdata.blood) and [0.275 vertical samples per metre](../src/cartography.blood). Positions are approximate, especially on the short angled boards.

<details>
<summary>Surveyed positions and visible sign areas</summary>

| Structure | Latitude, longitude | Height | Ground x, y | Visible samples, including frame |
| --- | --- | ---: | --- | ---: |
| Mandalay Bay west | 36.089509, −115.180016 | 56 m | 1384.7, 1170.2 | 66 |
| Stadium [pedestal](https://www.openstreetmap.org/node/5901492421) | 36.091530, −115.181513 | 37.8 m | 1287.3, 1151.5 | 34 |
| Stadium [north board](https://www.openstreetmap.org/node/11581280960) | 36.092501, −115.181558 | 12.5 m | 1257.3, 1131.2 | 9 |
| Stadium [south board](https://www.openstreetmap.org/node/11585160796) | 36.090441, −115.181650 | 12.5 m | 1316.3, 1177.4 | 9 |

</details>

Map and sign tags © [OpenStreetMap contributors](https://www.openstreetmap.org/copyright), [ODbL](https://opendatacommons.org/licenses/odbl/1-0/). The December 26, 2026 [Nevada extract](https://download.geofabrik.de/north-america/us/nevada.html) marks a lit pedestal between two lit electronic boards on poles. [YESCO](https://www.yesco.com/yesco-completes-nearly-4000-custom-signs-at-allegiant-stadium/) reports a 124 × 44 ft pylon with an 80 × 36 ft electronic section. The survey agrees with that height to within a metre.

[MGM's sponsorship guide](https://assets.contentstack.io/v3/assets/bltc6ce635bc4868eb2/blt3c94703ac8ed966e/mandalay-bay-meetings-convention-sponsorship-guide-no-pricing.pdf#page=17) identifies the freeway and boulevard marquees. [UNLV's 2002 survey](https://special.library.unlv.edu/ark:/62930/d1fb4wt68) describes their paired legs and moulded crowns. [Spotlight Outdoor's 2025 inventory](https://static1.squarespace.com/static/6041804551d4863950d2dba0/t/68224e7083f7512a7b186a49/1747078777613/SpotlightOutdoor_MarqueeDeck_2025.pdf#page=20) lists one south-facing 70 × 51 ft freeway screen. The eastern pylon near 36.091890, −115.173373 rises about 64 m but the [gold tower](https://www.openstreetmap.org/way/27858550) hides it from this camera. The [stadium](https://www.openstreetmap.org/way/691478555) also hides the lower portion of the central screen. Both exclusions follow the foreground surfaces in a local bake of the half-sample height field.

## Playback and checks

[The renderer](../src/marqueeview.blood) draws the registered panels in the normal map pass. Both timestamped and zero-timestamp views use the same two steady fields. Only the comparison layout draws the two lower housings and their poles, with neutral glass. The surveyed view leaves those sites on the base map. Neither path selects cards by time. Check both odd and even offsets at (1540,1120), including the edge behind the stadium roof. The two tall faces should retain the same color at a given daylight level through a hold, rewind or release.
