# Spanish Trail Country Club

The [club's overview](https://www.spanishtrailcc.com/Golf/Guest_Info)
describes a private 27-hole course. The three nines are
[Lakes](https://spanishtrailcc.com/Golf/Course_Tour/The_Lakes_Course),
[Sunrise](https://spanishtrailcc.com/Golf/Course_Tour/The_Sunrise_Course)
and [Canyon](https://spanishtrailcc.com/Golf/Course_Tour/The_Canyon_Course).
Lakes No. 3 plays across water. The eastern side of the
[clubhouse](https://www.openstreetmap.org/way/136537212) faces the
[practice facilities](https://www.spanishtrailcc.com/Experience-Golf/Practice-Facilities).

## Survey and model

Geometry © [OpenStreetMap contributors](https://www.openstreetmap.org/copyright),
ODbL 1.0. The [Geofabrik Nevada extract](https://download.geofabrik.de/north-america/us/nevada.html)
at timestamp 1798320081 contains 27 numbered routings, 101 tee polygons,
29 greens, 119 bunkers and a driving range here. The club describes 120
bunkers. The scene follows the mapped footprints. Eight fairway polygons
are present. The Lakes and Sunrise boundaries each require joining two
open exterior members, beyond the single closed exterior handled by the
survey reader.

The [three nines](../src/spanishnines.blood) use local metres east and
north of 36.095271, −115.261717. Sparse cross-sections along each route
approximate the missing turf. Their widths follow observed grass limits,
narrowed near paths, water and houses. The central mowing cut, stripes
and tree placement are illustrative. The [bake](../src/spanishcourse.blood)
keeps the mapped buildings, tee and green footprints, dry rough, sand,
paths, courts, parking and water boundaries. The two sheets use the same
world-coordinate texture. A sheet must include the clubhouse or
[Canyon's mapped boundary](https://www.openstreetmap.org/way/1009707490).

### Daylight reference

[USDA NAIP](https://apps.geo.fpac.usda.gov/geo-imagery/rest/services/naip/conus_naip/ImageServer)
tiles `m_3611562_ne_11_060_20240516` and `m_3611563_nw_11_060_20240516`
cover the site at 60 cm nominal resolution. The survey measured median
RGB on a 1 m grid, excluding 1.4 m at the edges of the mapped polygons.
These are color references for a single spring overflight. Lighting,
texture and the final character grid change the displayed values.

| Surface | Sample count | Median RGB |
| --- | ---: | --- |
| Fairway | 34,513 | 78, 96, 59 |
| Green | 11,953 | 71, 99, 63 |
| Range | 29,940 | 77, 90, 57 |
| Rough | 105,709 | 137, 119, 91 |
| Sand | 10,702 | 199, 187, 157 |

The [USGS Clark County 3DEP survey](https://portal.opentopography.org/usgsDataset?dsid=NV_ClarkCo_2_B22)
provided 52,842 returns inside the clubhouse footprint inset by 1.5 m.
Subtracting the median of six nearest ground returns gave a median height
of 6.1 m and a 95th percentile of 10.1 m. The model rises from 5.1 m to
11 m. The [covered entrance](https://www.openstreetmap.org/way/136537263)
uses its own measured 6.5 m median. Clay and pale roof areas use approximate
planes on the two actual footprints. Existing projection and sunlight
passes read their quantized heights. No photographs or point clouds ship.

## Checks

Run `blood test --release --guard -k 'Spanish Trail'`. A clipped synthetic
sheet exercises both sides of x = −867, including the residential gap at
y = 2450. An independent crop replay with the West and Valley OSM readers
compared changed ground colors and zone values over the 256 × 720 sample
overlap beginning at (−995, 2060). The two passes modified the same
80,159 half-samples and agreed on every value. The original road,
parking, path and water samples stayed untouched before streetscape.
