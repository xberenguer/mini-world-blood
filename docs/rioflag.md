# Rio Masquerade Tower rooftop survey

<a href="https://xberenguer.github.io/mini-world-blood/#view=1782068400000,0,0"><img src="https://xberenguer.github.io/mini-world-blood/gallery/rio-roof-day.webp?v=vegas1" alt="The upper roof and blue and red face of the Rio Masquerade Tower in daylight" width="742"></a>

[Inspect the roof at noon](https://xberenguer.github.io/mini-world-blood/#view=1782068400000,0,0) · The candidate position is near the middle of the crop. The scene leaves out the unconfirmed mast and flag.

**Hold the flag.** The [southwest photograph by Jim Schwartz](https://www.skydb.net/file/558350852/masquerade-tower-las-vegas/),
[Rio's VooDoo Lounge gallery](https://www.riolasvegas.com/bars-lounges/voodoo-lounge)
and [April 2025 night view](https://commons.wikimedia.org/wiki/File:Rio_Hotel_%26_Casino_Las_Vegas_at_Night.jpg)
support a US flag above Masquerade. The available evidence does not identify
the mast foot among the rooftop equipment, locate the upper clip or establish
the cloth dimensions. The survey tests have no runtime hook.

## A candidate near the middle of the upper roof

The [Clark County project report](https://rockyweb.usgs.gov/vdelivery/Datasets/Staged/Elevation/metadata/NV_ClarkCounty_B22/USGS_NV_ClarkCounty_B22_Project_Report.pdf)
covers the 2022 [USGS 3DEP point survey](https://s3-us-west-2.amazonaws.com/usgs-lidar-public/NV_ClarkCo_2_B22/ept.json).
Three returns cluster near 36.11618901° N, 115.18655390° W. The coordinates
below preserve precision for reproducing the projection.

<details>
<summary>Three candidate returns in the elevation survey</summary>

| EPT node | Latitude N | Longitude W | Elevation in metres |
| --- | ---: | ---: | ---: |
| [5-16-23-15](https://s3-us-west-2.amazonaws.com/usgs-lidar-public/NV_ClarkCo_2_B22/ept-data/5-16-23-15.laz) | 36.11619062 | 115.18655433 | 807.743 |
| [6-32-47-31](https://s3-us-west-2.amazonaws.com/usgs-lidar-public/NV_ClarkCo_2_B22/ept-data/6-32-47-31.laz) | 36.11618814 | 115.18655135 | 807.772 |
| [7-65-95-63](https://s3-us-west-2.amazonaws.com/usgs-lidar-public/NV_ClarkCo_2_B22/ept-data/7-65-95-63.laz) | 36.11618826 | 115.18655603 | 807.715 |

</details>

All three are [class 18, high noise](https://www.usgs.gov/ngp-standards-and-specifications/lidar-base-specification-tables),
with the withheld bit set (point format 1, classification byte 146). They
come from one flight line within four milliseconds. Splitting them across
octree levels gives no independent confirmation. The older [Las Vegas QL1
survey](https://s3-us-west-2.amazonaws.com/usgs-lidar-public/USGS_LPC_NV_LasVegas_QL1_2016_LAS_2018/ept.json)
also resolves the roof but gave no corresponding tip in the sampled nodes.

The [FAA obstacle layer](https://services5.arcgis.com/62o2qANhRqripAuB/ArcGIS/rest/services/Obstacles_FAA/FeatureServer/0/query?where=ST%3D%27NV%27%20AND%20OBS_ID%20IN%20%28293%2C23490%29&outFields=%2A&outSR=4326&f=pjson)
lists building 32-00293 at 36.11619167° N, 115.18655830° W, 2,645 ft
above mean sea level. Its horizontal position falls within 0.5 m of the
cluster. The [FAA includes rooftop equipment](https://www.faa.gov/air_traffic/flight_info/aeronav/obst_data/odtfaqs/)
in building height. The record does not specify which fitting was measured.
Catenary 32-23490 projects almost 12 half-samples farther right.

## Projection and sightline

<a href="https://xberenguer.github.io/mini-world-blood/#view=1798437930000,0,0"><picture><source media="(prefers-reduced-motion: reduce)" srcset="https://xberenguer.github.io/mini-world-blood/gallery/rio.webp?v=75324cd"><img src="https://xberenguer.github.io/mini-world-blood/gallery/rio.gif?v=75324cd" alt="Blue and red lighting moves across the Rio towers at night" width="736"></picture></a>

[Open the illuminated Rio](https://xberenguer.github.io/mini-world-blood/#view=1798437930000,0,0) · The Masquerade Tower is on the right. The lights follow the building, with no rooftop flag added.

<details>
<summary>Reproduce the roof and sightline measurements</summary>

Use nodes 8-131-191-126, 9-262-383-253 and the four level-10 combinations
of x 524–525, y 767, z 505–506. Convert EPSG:3857 to latitude and longitude,
then use the metre scales in `strip_xy`. Within 15 m of the candidate the
488 class 2 samples give a provisional median grade of 658.747 m.
The 819 class 1 returns in the 3–5 m ring give a median roof elevation
of 786.581 m. The candidate rises 21.162 m above that plane.

| Control | Base samples | World half-samples |
| --- | --- | --- |
| Roof plane | (428.73, 666.23) | (857.95, 1332.96) |
| Possible tip | (428.73, 660.41) | (857.95, 1321.32) |

For each class 1 return above 760 m within 90 m, project the horizontal
offset with `site_point` at zero height. Keep the southwest side with
positive screen y offset and absolute x offset at most 0.5 half-samples.
Subtract the y offset divided by 0.55 from the elevation. The highest
intercept among 311 samples is 789.38 m, about 10.1 half-samples below
the possible tip. This tests one column. It cannot establish the visibility
of a flying flag or justify drawing a pole through equipment at its base.

</details>

## Checks before drawing

Run the two tests beginning with `Rio rooftop` and `Rio southwest`.
A scaled roof view or installation drawing could tie the flag to the
candidate and establish its height and length. Then check the cloth's swept
area against the roof on both map sources. Inspect the final 5 × 7
printable cells around (858, 1321) at all four pan parities in daylight
and at night, with calm air, opposing winds and an edge-on view.
Compare fresh and reused frames after panning and releasing the clock.
