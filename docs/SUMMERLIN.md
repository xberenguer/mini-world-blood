# Summerlin survey

The next western sheet continues the [West valley](WEST.md) projection by 2,688 samples. It covers x −6243 through −3556, y −1664 through 3199. This includes Las Vegas Ballpark and the lakes at Desert Shores. The measurements below describe ground lighting. They do not imply that any field or venue has its lamps on.

See [Desert Shores from the water](SHORES.md) for the lagoon, seasonal park hours and the paddle boat replay.

## Night exposure

The [radiance table](../src/summerlinlight.blood) adds 770 medians at 15 arcsecond spacing to the 2,553 used by the preceding regions. These are [VIIRS nighttime light measurements](https://eogdata.mines.edu/products/vnl/) from the Earth Observation Group at the Colorado School of Mines, via [Esri NighttimeLightsMDNB](https://di-lawimagery1.img.arcgis.com/arcgis/rest/services/NighttimeLightsMDNB/ImageServer). The source data are [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/). The simulation interpolates the rounded medians and sets the local exposure separately from vehicle lights, street lamps and building details.

Use the same January, June, August, October and December 2025 composites as the [previous sheet](WEST.md). For each required integer grid position (i, j), sample the nearest raw monthly value at longitude −115 − 12.5/60 + (i + 0.5)/240 and latitude 36.15 − (j + 0.5)/240. Check that all five readings have positive coverage, then select the median and round to the nearest integer. The 3,850 new observations had coverage from 9 through 21. Repeat sampling the 127 shared locations returned the same medians as the existing table.

The [release checks](../src/summerlinlighttests.blood) compare every one of the previous 41,091,072 interpolated values. All 13,074,432 new samples have four measured neighbours. Across the x −3555 boundary, the interpolated values matched on 4,559 rows and differed by one unit on 305 rows. The separate image comparison below checks buildings, lights and textures.

Run `blood test --release --guard -k Summerlin -k "Western radiance"` to repeat the exposure checks. No satellite images or raw service responses are included.

## Preparing adjacent sheets

Use a new directory and the same sorted Nevada extract for the [west valley](WEST.md) and Summerlin. See the [Geofabrik download](https://download.geofabrik.de/north-america/us/nevada.html) and [OpenStreetMap attribution](https://www.openstreetmap.org/copyright). © OpenStreetMap contributors, ODbL 1.0.

```sh
./projector --west-prepare
./projector --summerlin-prepare
```

The two 84,983,844-byte files have different origins in their MWLW headers. Version 2 reads 1,280 samples across the common boundary to retain long paths and banks. The outer margin stays at 480 samples, with 128 samples of working space per side for lighting, buildings and trees. Both files use the original west texture coordinates, including negative values. Regenerate both together. The earlier version 1 west file still works alone.

The December 26, 2026 Nevada extract yielded 135,842 Summerlin ways and 1,285,233 points including the margin and relation members. The reader requires distributed coverage in every district and roads crossing each section of the join. It does not require a runway here.

### Repeating the edge comparison

Build an independent reference cut centred on x −3555 instead of either survey centre. Use the same signed texture origin, the expanded radiance grid, the same vertical cuts and node bounds covering the reference. Compare 128 columns on either side of the boundary for the full 4,864 rows, excluding headers. The original 480-sample margin omitted long paths and turf crossing the boundary. With the enlarged margin all 1,245,184 packed day samples and all 1,245,184 night samples matched that continuous cut. Mean absolute luma changes across the boundary were 15.77 by day and 15.85 at night on a 255-point scale. The median between nearby columns was 16.67 by day and 16.30 at night. These comparisons concern the static map before dynamic shadows or vehicles.

Keep the survey, cached layers, screenshots and observations outside version control. After a map update, repeat the join comparison and check the ballpark entrance and both shores before enabling activity on changed geometry.

## Manual travel

With matching maps, continue left past Lake Sahara, or choose **West valley → Las Vegas Ballpark** or **Desert Shores** in the Mac menu. The Mac and Linux cameras extend to x −12486. Loading a map does not move the camera. Returning to the centre keeps all destinations available. A Linux checkpoint stores the actual position as well as clipped positions usable by earlier readers. The Mac launcher can use the existing held-view handoff without a preference change.

For an offline comparison use the same prepared directory, including the earlier map, sunlight and local plate files. The first command writes nine full-size sample frames. The other two each write `view-proof.ppm`.

```sh
./projector --summerlin-check
./projector --view-proof 1798401600000 -9728 3780
./projector --view-proof 1798437600000 -10080 -700
```

On macOS and ARM64 Debian, independent builds of both version 2 surveys matched byte for byte. Each host passed 185 targeted release tests with guards, 102 comparisons with a scalar map reader and 120 forced redraws. All 19 offline comparisons matched across the hosts. The checks include alternate half-pixel alignments, movement back across the old limit, night, low sun and midday. A missing, swapped or corrupt layer preserved the previous output. With a v1 west file, the west airport remained available and matched the v2 render.
