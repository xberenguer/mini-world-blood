# A growing year in Las Vegas

<a href="https://xberenguer.github.io/mini-world-blood/#view=1767297600000,-2880,3984"><picture><source media="(prefers-reduced-motion: reduce)" srcset="https://xberenguer.github.io/mini-world-blood/gallery/spanish-trail-year.webp?v=vegas1"><img src="https://xberenguer.github.io/mini-world-blood/gallery/spanish-trail-year.gif?v=vegas1" alt="The fairways at Spanish Trail change through a full year while the putting greens hold their color." width="640"></picture></a>

[Start at Spanish Trail](https://xberenguer.github.io/mini-world-blood/#view=1767297600000,-2880,3984) · Each frame is three days later. The regular greens keep their shape through winter.

Try Spanish Trail at display pan `-2880 3984`. Compare the broad cut
through the neighborhood in January and July. The fairways lose much
more green than the small putting surfaces. Other courses in the valley
have a different cycle. The desert changes much less.

For individual crowns, visit [Ethel Pearson Park](PEARSONTREES.md).
The trees there follow their species and the local calendar. Compare
the changing shadows under the cottonwoods with the nearby pines.

The same calendar now reaches [natural playing fields](GROWINGPITCHES.md)
and [the illustrated Strip](GARDENS.md). The field checks distinguish
natural grass from synthetic surfaces and protect the bases, chalk and
clay. On the Strip an unrecognized image keeps its original colors.

| Pacific time | Unix milliseconds | Camera |
| --- | --- | --- |
| January 15, 2026 at noon | 1768507200000 | `-2880 3984` |
| July 15, 2026 at 1 p.m. | 1784145600000 | `-2880 3984` |
| January 15, 2026 at 11:59:59 p.m. | 1768550399000 | `-2880 3984` |
| February 29, 2024 at noon | 1709236800000 | `-1735 3037` |

## What drives the change

[UNR Extension](https://extension.unr.edu/publication.aspx?PubID=3546)
describes both winter dormancy in warm-season grasses and the local use
of cool-season grass for overseeding. A single seasonal tint would turn
too many surfaces the same color. In particular, the valley-wide
fairway sample stays green in winter. The samples along the three nines
at [Spanish Trail](SPANISHTRAIL.md) lose much of that green.

The shared Blood model interpolates between monthly observations on
the 15th, using actual local month lengths. It updates the daily state
at Las Vegas midnight. A cached daylight exposure is invalidated on
a date change even if the sun has the same strength. Rewinding uses
the same state. There is no new timer, download or save file.

The measured quantity is NDVI, the normalized difference between
near-infrared and red surface reflectance. It measures a vegetation
signal. It cannot identify a species or the exact color of a leaf. The color
endpoints in [growing.blood](../src/growing.blood) are visual estimates.
They preserve fine texture and local contrast. These are typical cycles
repeated each year. They cannot establish individual watering schedules,
the current condition of a particular tree, or the historical appearance
of an entire block on a given day.

| Calibration sample | 20 m centers | January | July | September |
| --- | ---: | ---: | ---: | ---: |
| Lawn | 2,188 | 0.285 | 0.613 | 0.621 |
| Fairway, whole survey | 1,290 | 0.763 | 0.758 | 0.674 |
| Golf green, whole survey | 88 | 0.668 | 0.738 | 0.734 |
| Rough, whole survey | 4,524 | 0.499 | 0.661 | 0.628 |
| Spanish Trail fairway corridors | 384 | 0.306 | 0.727 | 0.740 |
| Green near Spanish Trail | 6 | 0.652 | 0.767 | 0.774 |
| Scrub and heath | 11,599 | 0.100 | 0.098 | 0.090 |
| Broad park coverage | 17,519 | 0.186 | 0.223 | 0.232 |
| Wood and forest | 95 | 0.284 | 0.343 | 0.319 |
| Roof control | 49,670 | 0.013 | 0.014 | 0.004 |

The six local green samples and the valley's small wooded sample
warrant conservative changes. The broad park cycle applies only to
the planted flecks of mapped park ground. The rough around a modeled
Spanish Trail cut shares the timing of the cut with reduced amplitude.
Unknown sports fields, hardcourts, bunkers, water and structures keep
their existing materials. Mixed tree cover is a mild proxy, with local
inventory work needed for distinct canopies.

## Repeating the measurements

Contains modified Copernicus Sentinel data 2023–2026.
[Earth Search](https://earth-search.aws.element84.com/v1/collections/sentinel-2-c1-l2a)
provided Sentinel-2 Collection 1 Level-2A observations. See the
[Copernicus product notes](https://documentation.dataspace.copernicus.eu/Data/Sentinel2.html)
and [scene classification](https://sentiwiki.copernicus.eu/web/s2-processing).
Land cover and course geometry use
[© OpenStreetMap contributors](https://www.openstreetmap.org/copyright)
from the December 26, 2026 Nevada survey.

* Use 1,024 × 1,024 blocks of 10 m pixels in UTM zone 11N. Column and
  row below are offsets from each tile's upper left at 10 m.
* For each tile and month, sort by scene cloud percentage plus 0.32
  times the absolute distance in days from the 15th, breaking ties by
  item ID. Keep the first usable sample. Require at least 82% class 4
  or 5 at 20 m, then 78% after excluding empty visible and near-infrared
  measurements. Reject the remaining masked cells. The west panel
  omitted February 2024. This yields 155 panel observations on 58
  distinct dates. Several panels use the same overpass.
* Average 2 × 2 samples of B02, B03, B04 and B08, rounding to the
  nearest raw count. Apply each asset's offset and scale. In units of
  0.0001, require red and green above 100, blue above 35 and infrared
  above 150, with red below 8,500 and infrared below 9,400.
* Use closed single ways of at least 300 m². Project to EPSG 32611.
  Sample 25 subpoints on a 4 m grid inside each 20 m footprint.
  Require the center and at least 20 of the 25 to agree. More specific
  features take precedence over parks and golf-course outlines. Treat
  these samples as a calibration panel, with incomplete OSM coverage.
* For the Spanish Trail fairway series, use the 27 numbered lines in
  [spanishnines.blood](../src/spanishnines.blood). Exclude the separate
  short-game practice path. Interpolate each line's radius at the
  closest point on each segment. Keep a center at least 8 m inside
  the smaller of 24 m and 68% of that radius. Count each location
  once. The green series uses mapped greens within 1,300 m of
  36.095271, −115.261717.
* Pool valid cells for each class and calendar month and round the
  median NDVI to thousandths. The west panel has more years and
  therefore more weight. Using only 2023–25 to predict the 2026
  Spanish Trail monthly medians gave a mean absolute difference of
  0.046 over 12 months. The final curve uses all four years.

| Tile | Column | Row | Years |
| --- | ---: | ---: | --- |
| 11SPV | 5120 | 0 | 2023–26 |
| 11SPV | 6144 | 0 | 2024–25 |
| 11SPV | 5120 | 1024 | 2024–25 |
| 11SPA | 6144 | 9216 | 2024–25 |
| 11SPA | 5120 | 9216 | 2025 |
| 11SPV | 7168 | 0 | 2025 |
| 11SPV | 6144 | 1024 | 2025 |

## Applying the model

The decoder indexes samples that match an exact daylight shade from
one of the existing terrain painters and pass all four solar ground
visibility checks. The index is sparse, in world coordinates, and is
computed once per registered sheet. Existing map files and checksums
are unchanged. A missing or mismatched daylight companion keeps the
original survey exposures. The index does not contain satellite pixels.

Only newly exposed spans receive the daylight correction, followed by
the usual building shadows, traffic and final printable ASCII fit.
The same world coordinates span the west and valley edges. Night
exposure receives zero correction. The browser uses the same code
as both desktops, including on the central public survey.

The [illustrated Strip](GARDENS.md) shares the lawn and crown curves.
Its own registration checks the painting against the stable night
colors in the southern survey. This lets the illustration respond to
the calendar before the optional sunlight data arrives. Custom plates
outside that registration retain their original colors.

Run `blood test --release --guard -k 'Growing cover'` and
`./projector --ascii-check` on a prepared map. When adding a material,
check its painter, all relevant survey edges and fixed controls such
as pools, buildings and courts. Repeat the monthly comparison after
the next full year of clear observations, or sooner if turf removal or
a change of maintenance alters a site. Keep imagery and intermediate
measurements outside Git.
