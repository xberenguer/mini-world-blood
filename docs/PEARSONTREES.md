# Ethel Pearson Park through the year

Watch the canopy fill in, turn gold and open up again.

<a href="https://xberenguer.github.io/mini-world-blood/#view=1764619200000,-1700,-3170"><picture><source media="(prefers-reduced-motion: reduce)" srcset="https://xberenguer.github.io/mini-world-blood/gallery/pearson-year.webp?v=vegas1"><img src="https://xberenguer.github.io/mini-world-blood/gallery/pearson-year.gif?v=vegas1" alt="An overlapping group of tree crowns changes from deep green to yellow while the pines keep their needles." width="650"></picture></a>

[Visit in early December](https://xberenguer.github.io/mini-world-blood/#view=1764619200000,-1700,-3170) · Each frame advances three days through 2025.

At the [city's roller-hockey park](https://www.lasvegasnevada.gov/Residents/Parks-Facilities/Ethel-Pearson-Park)
look for an overlapping group of broad crowns, several smaller yellowing
trees around the edge and green pines that keep their needles. Use northern
camera `(-1700,-3170)` and a 155 × 147 crop from `(600,426)` on the
2560 × 1664 display. Compare these Pacific noons with clear skies.

| Local date | Unix ms | Modeled appearance |
| --- | ---: | --- |
| 2025-01-12 | 1736712000000 | Dark forks show through, pines retain their shape |
| 2025-03-20 | 1742497200000 | Light leaves open at different rates |
| 2025-07-03 | 1751569200000 | Mulberries form a deep green canopy |
| 2025-12-02 | 1764705600000 | Golden cottonwoods and paler yellow mulberries |
| 2025-12-20 | 1766260800000 | Gaps open in the crowns and their shadows |

## Evidence and selection

Reviewed 2026-12-27 Pacific. The [City of Las Vegas tree inventory](https://services1.arcgis.com/F1v0ufATbBQScMtY/ArcGIS/rest/services/CLV_Tree_Sites/FeatureServer/0)
has 43,764 active **sites**, including 33,597 trees and 3,466 palms.
Other, vacant and stump records were excluded. The [public park boundary](https://services1.arcgis.com/F1v0ufATbBQScMtY/ArcGIS/rest/services/CLV_Parks/FeatureServer/113)
and [tree layer](https://www.arcgis.com/home/item.html?id=c4d5a7b766264b03940c6004ea2b6211)
carry last-edit dates of 2024-03-21 and 2025-11-06. Individual visit dates
are unknown. The [city open data guide, p. 4](https://files.lasvegasnevada.gov/open-data/Open_Data_Guide_for_CLV__ODSC_Approved_.pdf#page=4)
supports adapting public data. The city disclaims accuracy guarantees.

The 2.65-acre parcel and [OpenStreetMap way 1365203646](https://www.openstreetmap.org/way/1365203646)
have 94.7% intersection over union in UTM zone 11N. All 25 tree points
fall inside both. No mapped individual tree nodes appeared within four
metres of the parcel in the December 26 Nevada extract.
© [OpenStreetMap contributors](https://www.openstreetmap.org/copyright),
ODbL 1.0. Use active Tree or Palm status, botanical name, size bands and
geometry only. The scene stores rounded metre offsets and modeled sizes.

* [USGS 3DEP Clark County](https://portal.opentopography.org/usgsDataset?dsid=NV_ClarkCo_2_B22),
  July 8–August 1, 2022. Subtract the median of the six nearest classified
  ground returns. Within 2.8 m of the candidate require a 90th percentile
  height above 2.5 m, plus a return at least 2.8 m high within 1 m.
* [USDA NAIP](https://apps.geo.fpac.usda.gov/geo-imagery/rest/services/naip/conus_naip/ImageServer),
  60 cm tile `m_3611555_se_11_060_20240516`, May 16, 2024. Require median
  normalized difference vegetation index (NDVI) above 0.30 in that same
  2.8 m circle. Grass alone can also give a strong signal.
* This conservative screen retains 19 of 25 sites. Four olives and two
  cottonwoods lack clear independent support close to their centers.
  Their absence from this pilot implies no removal. Heights approximate
  the local 90th percentiles. Crown widths use the city size bands as
  relative classes, checked against radial vegetation and height gaps.
  Units of those bands are unspecified. Connected crowns have especially
  uncertain widths. These checks cannot establish species or present health.

## Seasonal assumptions

The Southern Nevada Water Authority describes evergreen
[Afghan pine](https://www.snwa.com/landscapes/plants/?id=15022&lang=en)
and [Swan Hill olive](https://www.snwa.com/landscapes/plants/?id=14978),
and yellow autumn [Fremont cottonwood](https://www.snwa.com/landscapes/plants/?id=15032).
Seven pines darken in tiers and one small olive keeps gray-green leaves.
Four cottonwoods have irregular open crowns. The seven
[white mulberries](https://mortonarb.org/plant-and-protect/trees-and-plants/white-mulberry-males-or-fruitless-cultivars/)
have rounded crowns and more variable fall color.

For seasonal context, six 20 m cells covering the mulberries in the
[Copernicus Sentinel-2 Collection 1 L2A](https://earth-search.aws.element84.com/v1/collections/sentinel-2-c1-l2a)
T11SPA monthly series show median NDVI rising from 0.503 on January 10
to 0.733 on April 9 in 2024, and from 0.425 on January 14 to 0.642 on
April 9 in 2025. December readings varied from 0.411 on December 20,
2024 to 0.685 on December 15, 2025. Those cells mix trees, lawn and
hard surfaces. [UNLV observed early spring flowering](https://www.unlv.edu/news/article/what-allergens-lurk-your-neighborhood)
and [Floyd Lamb Park had mixed color on December 1, 2025](https://nevadafallcolor.com/floyd-lamb-take-2-southern-nevada-autumn-color-continues/).
Neither determines the dates of leaf emergence or drop here.

The repeatable model opens leaves through March into April, changes
color through November and sheds leaves from late November through
December. Small fixed offsets spread the changes over several days.
It uses the Las Vegas calendar and current sun and cloud strength.
There is no historical census, live phenology, frost response or forecast.

## Registration and checks

Only the matching northern daylight survey after solar restoration
activates this layer. Inside the park it reconstructs the original
grass grain beneath 316 green samples including the inferred landscaping
and shade. It leaves night lighting in place. Both the northern cover
and solar ground masks must admit all contributors, even on half steps.
Overlapping crowns use the strongest coverage. Shadows lengthen as
the sun drops and fade with direct light. They share the survey’s
low-angle limit. The temporary drawing area follows the crowns so
the longer casts can reach the ground beyond the original grove. Every changed row goes through normal terrain damage and ASCII.

For the integrated run, each replacement recovers the original planted
sample from the [seasonal survey](GROWING.md) before applying the turf
response. Half steps preserve their original neighbors. Six guards cover
the census, calendar, coverage, ground masks, shade and exposure of a
single planted sample. The release replay matched 102 cached and
fresh frame pairs, including 18 key, hold and release frames, weather,
screen edges, leap day, midnight, New Year and reverse seeks. A new
city and reloaded survey reproduced the summer crop. With identical
light and terrain, the seasonal change alone affected 43–46 ASCII cells
versus July. Returning to July restored all pixels. `--ascii-check`
passed 130 frames and 15,841,280 cells on the integrated map, including
winter and summer visits. All 280 selected checks passed on both macOS
and Linux ARM64. For an isolated drawing benchmark, three 500-call
trials per date on one Mac gave median layer costs of 0.113–0.156 ms
by day and 0.035 ms at midnight. The timings include a range of other
workloads on the same machine and exclude the rest of the city.

Recheck by June 2027 or on a new survey, whichever comes first. Validate
the six uncertain points and repeat the registration, replay and host
checks before expanding to another site. Coleman Park is a candidate
for a pine and ash comparison.
