# Seasonal grass at Las Vegas playing fields

Four outfields turn from straw to green at Lorenzi Park.

<a href="https://xberenguer.github.io/mini-world-blood/#view=1751659200000,-3934,-2266"><picture><source media="(prefers-reduced-motion: reduce)" srcset="https://xberenguer.github.io/mini-world-blood/gallery/lorenzi-year.webp?v=vegas1"><img src="https://xberenguer.github.io/mini-world-blood/gallery/lorenzi-year.gif?v=vegas1" alt="Four fan-shaped outfields deepen to green around the same patch of pale paving." width="740"></picture></a>

[See the July grass](https://xberenguer.github.io/mini-world-blood/#view=1751659200000,-3934,-2266) · The clip samples the fields every three days through 2025.

Four diamonds fill the middle of the screen at Lorenzi Park. At
`(-3934,-2266)`, compare January 12, 2025 at noon Pacific
(`1736712000000`) with July 3 at noon (`1751569200000`). The winter
outfields are tawny. By July the green is deeper. The 340 × 231
crop beginning at `(1120,709)` covers all four on the 2560 × 1664 display.
Try `(-5440,1172)` for Rainbow Family Park and `(5950,132)` for Sunset.

## Surface check

The [Nevada extract](https://download.geofabrik.de/north-america/us/nevada.html)
from December 26, 2026 contains 910 closed
[playing fields](https://wiki.openstreetmap.org/wiki/Tag:leisure%3Dpitch)
intersecting the full survey. The count excludes 11 point features
and treats tracks separately. Of the 910 polygons, 747 lacked a surface
tag, 25 were artificial turf and 119 recorded other surfaces such as
asphalt, sand, clay and dirt. Only 19 had `surface=grass`.
© [OpenStreetMap contributors](https://www.openstreetmap.org/copyright),
ODbL 1.0. Reviewed December 27, 2026 Pacific.

Three northern grass tags were excluded. Vegetation at way 196944655
declined sharply after May 2025. Ways 721282223 and 469277787 had
weak vegetation signals. The [city field list, pages 2, 4 and 5](https://files.lasvegasnevada.gov/parks-recreation/CLV-All-Field-Listing-Sept-2023.pdf)
identifies Jaycee / Leavitt soccer as synthetic despite that last grass
tag. It describes natural fields at Gary Dexter, Lorenzi and Rainbow
Family parks. The list dates from 2023. Both municipal and volunteer
records can lag conversions.

| Group and OSM ways | Grass areas | Added terrain samples |
| --- | ---: | ---: |
| [Lorenzi](https://www.lasvegasnevada.gov/Residents/Parks-Facilities/Lorenzi-Park) 468563729–468563732 | 4 | 3,032 |
| [Rainbow Family](https://www.lasvegasnevada.gov/Residents/Parks-Facilities/Rainbow-Family-Park) 991821557 and 1103703067–1103703070 | 5 | 2,460 |
| [Gary Dexter](https://www.lasvegasnevada.gov/Residents/Parks-Facilities/Gary-Dexter-Park) 1062820458 | 1 | 347 |
| [West diamond 484155312](https://www.openstreetmap.org/way/484155312) | 1 | 395 |
| [Sunset](SUNSET.md) fields 3, 4, 6 and 9, ways 27737772, 27737766, 27737759 and 238471944 | 4 | 2,427 |
| [Sunset soccer 544930228](https://www.openstreetmap.org/way/544930228) | 1 | 170 |

The standalone west diamond and small soccer area rely on their mapped
surface and satellite checks. The [county field diagram](https://www.clarkcountynv.gov/assets/documents/government/departments/parks___recreation/services/sunset-park.pdf)
and the [Sunset geometry notes](SUNSET.md) identify the diamond numbers.
No activity, field booking, grass species or maintenance schedule follows
from this layer. Bare patches within a uniformly mapped playing surface
can still be approximated as grass.

## Seasonal observations

Contains modified Copernicus Sentinel data 2024–2025. Use the
[Collection 1 panels and reflectance screening](GROWING.md#repeating-the-measurements)
for north, northwest and urban. Intersect each 20 m cell with the
individual pitch polygon in UTM zone 11N. Require at least 99% of
cell area inside one diamond. Only the small soccer field uses 70%.
Its five cells are 72–77% contained, so its modeled tint is reduced.
Take the median NDVI of all accepted cell observations for each group
and month. Use the shared local calendar and sky, with the 15th of
each month as the interpolation anchor.

| Group | Cells | Dated cell samples | January | July | September |
| --- | ---: | ---: | ---: | ---: | ---: |
| West diamonds | 79 | 1,452 | 0.286 | 0.705 | 0.625 |
| Sunset diamonds | 36 | 864 | 0.271 | 0.544 | 0.700 |
| Sunset soccer | 5 | 120 | 0.251 | 0.691 | 0.616 |

The west sample covers January 10, 2024 through December 15, 2025.
Northwest contributes 2025 only. Sunset spans January 30, 2024 through
December 15, 2025. Winter dormancy and overseeding are both possible in
[Southern Nevada](https://extension.unr.edu/publication.aspx?PubID=3546).
The measured cycle informs the relative timing. The palette endpoints
are simulated and repeat annually. Synthetic fields can also produce
a positive NDVI. The model requires the explicit grass tag.

## Keeping neighboring surfaces intact

The map bake uses the same colours for many playing surfaces. A colour
match alone would admit 12,165 ground samples from artificial fields.
At load time the [registration](../src/growingpitches.blood) requires
survey timestamp `1798320081`, matching sheet headers, and matching
daytime colours and solar ground flags throughout each local window.
A mismatched window is disabled. The two explicit fence cuts exclude
the neighboring diamonds 5 and 8 at Sunset. Only whole ground samples
in the expected material palette enter the ordinary sparse growing rows.

Checked each eligible sample center against its source polygon locally.
All 8,831 are inside the selected 16 fields. None enters another field.
The added packed row entries occupy 35,324 bytes before vector capacity.
The reference comparison preserved all older entries. No new map, artwork,
network request or render pass is required.

## Sunset infield stripes

Fields 3, 4, 6 and 9 use the same local survey check and daylight
adjustment as their outfields. The stripes keep their two original
greens. Their shared night colour identifies grass after filtering.
The renderer applies the shift before adding lamp light and blending
edge coverage. Night, a stale date or light level, a changed local
survey or any other field number leaves the original paint in place.

The four field models have 557, 629, 1,579 and 1,688 grass half-samples
respectively. These 4,453 include stripes beyond the base paths and are
separate from the terrain count above. The four camera alignments
(even/even, odd/even, even/odd, odd/odd) yield 1,106, 1,104, 1,097
and 1,096 filtered grass samples. A test reconstructs every 2 × 2
footprint for all eleven fields. Clay, chalk, bases, mixed materials
and the other seven fields retain their original colours.

## Verification

The Mac release run with `--guard -k Growing -k Sunset` passed all
38 selected tests. At `(5950,132)`, disabling only the infield tint
changed 6,602 final pixels at the January noon above, 5,877 at the
July noon and zero at midnight on January 1, 2025.

The isolated Mac release check compared 148 cached and fresh frame pairs,
including clock presses, holds and releases, half steps, clipped edges,
rewind, storms, midnight, New Year and leap day. Restart matched the
summer Lorenzi crop. A control with all three pitch grades disabled had
identical frames at midnight and in a separate northern view. The shared
ASCII check passed 115 frames and 14,013,440 cells on this branch.

Recheck the surface list and satellite coverage at the next map change
or by June 2027. A newer field plan and a sustained vegetation signal
would help resolve the remaining northern sites.
