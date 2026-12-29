# Summerlin survey

<a href="https://xberenguer.github.io/mini-world-blood/#view=1767297600000,-9966,1140"><picture><source media="(prefers-reduced-motion: reduce)" srcset="https://xberenguer.github.io/mini-world-blood/gallery/summerlin-year.webp?v=vegas1"><img src="https://xberenguer.github.io/mini-world-blood/gallery/summerlin-year.gif?v=vegas1" alt="A full year of seasonal change in Summerlin at one camera position." width="640"></picture></a>

[Start the year in Summerlin](https://xberenguer.github.io/mini-world-blood/#view=1767297600000,-9966,1140) · [Full view](https://xberenguer.github.io/mini-world-blood/gallery/summerlin-year-view.webp?v=vegas1) · Each frame advances three days.

The next western sheet continues the [West valley](WEST.md) projection by 2,688 samples. It covers x −6243 through −3556, y −1664 through 3199. This includes Las Vegas Ballpark and the lakes at Desert Shores. The measurements below describe ground lighting. They do not imply that any field or venue has its lamps on.

See [Desert Shores from the water](SHORES.md) for the lagoon, seasonal park hours and the paddle boat replay.

The [Park Centre Drive parade](PARADE.md) passes below the ballpark on nine evenings in late 2026.

[Watch the Sahara Express](WILLOWSX.md) serve the two curbs at Blue Willow Lane near Howling Coyote.

## Night exposure

The [radiance table](../src/summerlinlight.blood) adds 770 medians at 15 arcsecond spacing to the 2,553 used by the preceding regions. These are [VIIRS nighttime light measurements](https://eogdata.mines.edu/products/vnl/) from the Earth Observation Group at the Colorado School of Mines, via [Esri NighttimeLightsMDNB](https://di-lawimagery1.img.arcgis.com/arcgis/rest/services/NighttimeLightsMDNB/ImageServer). The source data are [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/). The simulation interpolates the rounded medians and sets the local exposure separately from vehicle lights, street lamps and building details.

Use the same January, June, August, October and December 2025 composites as the [previous sheet](WEST.md). For each required integer grid position (i, j), sample the nearest raw monthly value at longitude −115 − 12.5/60 + (i + 0.5)/240 and latitude 36.15 − (j + 0.5)/240. Check that all five readings have positive coverage, then select the median and round to the nearest integer. The 3,850 new observations had coverage from 9 through 21. Repeat sampling the 127 shared locations returned the same medians as the existing table.

The [release checks](../src/summerlinlighttests.blood) compare every one of the previous 41,091,072 interpolated values. All 13,074,432 new samples have four measured neighbours. Across the x −3555 boundary, the interpolated values matched on 4,559 rows and differed by one unit on 305 rows. The separate image comparison below checks buildings, lights and textures.

Run `blood test --release --guard -k Summerlin -k "Western radiance"` to repeat the exposure checks. No satellite images or raw service responses are included.

## Preparing adjacent sheets

Use a new directory and the same sorted Nevada extract for the [west valley](WEST.md) and Summerlin. See the [Geofabrik download](https://download.geofabrik.de/north-america/us/nevada.html) and [OpenStreetMap attribution](https://www.openstreetmap.org/copyright). © OpenStreetMap contributors, ODbL 1.0.

```sh
./projector --sun-prepare
./projector --west-prepare
./projector --summerlin-prepare
```

The [district edition](NEVADAROOFS.md) replaces the first two commands with `./projector --district-prepare` using its matching roof supplement. Run `./projector --summerlin-prepare` last for either edition. The extra outlines stop well east of this sheet. Both editions use the same Summerlin file. The two West Valley files differ, and the loader checks the roof alignment at the preceding join before allowing travel across either new sheet.

The two 84,983,844-byte files have different origins in their MWLW headers. Version 2 reads 1,280 samples across the common boundary to retain long paths and banks. The outer margin stays at 480 samples, with 128 samples of working space per side for lighting, buildings and trees. Both files use the original west texture coordinates, including negative values. Regenerate both together. The earlier version 1 west file still works alone.

The December 26, 2026 Nevada extract yielded 135,842 Summerlin ways and 1,285,233 points including the margin and relation members. The reader requires distributed coverage in every district and roads crossing each section of the join. It does not require a runway here.

### Repeating the edge comparison

Build an independent reference cut centred on x −3555 instead of either survey centre. Use the same signed texture origin, the expanded radiance grid, the same vertical cuts and node bounds covering the reference. Compare 128 columns on either side of the boundary for the full 4,864 rows, excluding headers. The original 480-sample margin omitted long paths and turf crossing the boundary. With the enlarged margin all 1,245,184 packed day samples, 1,245,184 night samples and 622,592 solar tile bytes matched that continuous cut. Use the [renderer’s integer luma](../src/screen.blood) to average absolute changes between neighbouring columns over all rows. The boundary measured 15.47 by day and 15.73 at night on a 255-point scale. Across the 127 other column pairs on either side the medians were 16.37 and 16.20 respectively. These comparisons concern the static map before dynamic shadows or vehicles.

Keep the survey, cached layers, screenshots and observations outside version control. After a map update, repeat the join comparison and check the ballpark entrance and both shores before enabling activity on changed geometry.

## Light and growing season

The [valley calendar](GROWING.md) now reaches both sides of the join. For the December 26 survey the fifth vegetation index contains 398,310 open ground samples, using 1,612,700 bytes for the entries and row offsets. The index includes lawn, fairway, putting green, rough, scrub, park ground and mixed crowns. It uses the existing valley-wide observations as estimates for these materials. The [ballpark](AVIATORS.md) keeps its own measured turf palette. Its survey supplies no monthly grass observations.

To compare the fairways and ponds at `-9966 1140`, try January 15 and July 15, 2026 at local noon (`1768507200000` and `1784142000000`). At `-8390 802` the join runs through the middle of the view. Shadows can cross it from either direction. The renderer applies the seasonal shift once, before casting those shadows. A night-only exposure skips the shift.

## Manual travel

With matching maps, continue left past Lake Sahara, or choose **West valley → Las Vegas Ballpark** or **Desert Shores** in the Mac menu. The Mac and Linux cameras extend to x −12486. Loading a map does not move the camera. Returning to the centre keeps all destinations available. A Linux checkpoint stores the actual position as well as clipped positions usable by earlier readers. The Mac launcher can use the existing held-view handoff without a preference change.

For an offline comparison use the same prepared directory, including the earlier map, sunlight and local plate files. The first command writes nine full-size sample frames. The other two each write `view-proof.ppm`.

```sh
./projector --summerlin-check
./projector --view-proof 1798401600000 -9728 3780
./projector --view-proof 1798437600000 -10080 -700
```

The original macOS and ARM64 Debian builds produced identical version 2 surveys. The current `--summerlin-check` compares 102 crops with a scalar reader and forces 132 redraws, including 12 at the seasonal join across winter, summer, leap day, midnight and rewind. A registered [Aviators](AVIATORS.md) field adds 40 game and arrival comparisons. Run `./projector --ascii-check` for the finished cells at both camera alignments, in motion and at rest.

A missing, swapped, mismatched or corrupt Summerlin file keeps the West Valley limit. With the v1 district West file, final frames at North Las Vegas Airport, Springs Preserve, Spanish Trail, Desert Breeze and the Spring Valley dog run matched the v2 district frames at both local noons above and at 10 p.m. on December 27, 2026.
