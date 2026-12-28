# Summerlin survey

The next western sheet continues the [West valley](WEST.md) projection by 2,688 samples. Its planned coverage is x −6243 through −3556, y −1664 through 3199. This includes Las Vegas Ballpark and the lakes at Desert Shores. The measurements below describe ground lighting. They do not imply that any field or venue has its lamps on.

## Night exposure

The [radiance table](../src/summerlinlight.blood) adds 770 medians at 15 arcsecond spacing to the 2,553 used by the preceding regions. These are [VIIRS nighttime light measurements](https://eogdata.mines.edu/products/vnl/) from the Earth Observation Group at the Colorado School of Mines, via [Esri NighttimeLightsMDNB](https://di-lawimagery1.img.arcgis.com/arcgis/rest/services/NighttimeLightsMDNB/ImageServer). The source data are [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/). The simulation interpolates the rounded medians and sets the local exposure separately from vehicle lights, street lamps and building details.

Use the same January, June, August, October and December 2025 composites as the [previous sheet](WEST.md). For each required integer grid position (i, j), sample the nearest raw monthly value at longitude −115 − 12.5/60 + (i + 0.5)/240 and latitude 36.15 − (j + 0.5)/240. Check that all five readings have positive coverage, then select the median and round to the nearest integer. The 3,850 new observations had coverage from 9 through 21. Repeat sampling the 127 shared locations returned the same medians as the existing table.

The [release checks](../src/summerlinlighttests.blood) compare every one of the previous 41,091,072 interpolated values. All 13,074,432 new samples have four measured neighbours. Across the x −3555 boundary, the interpolated values matched on 4,559 rows and differed by one unit on 305 rows. Rendered day and night images still need their own checks for misplaced buildings, lights and textures.

Run `blood test --release --guard -k Summerlin -k "Western radiance"` to repeat the exposure checks. No satellite images or raw service responses are included.
