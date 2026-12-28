# Spanish Trail Country Club

<a href="https://xberenguer.github.io/mini-world-blood/#view=1767297600000,-2880,3984"><picture><source media="(prefers-reduced-motion: reduce)" srcset="https://xberenguer.github.io/mini-world-blood/gallery/spanish-trail-year.webp?v=vegas1"><img src="https://xberenguer.github.io/mini-world-blood/gallery/spanish-trail-year.gif?v=vegas1" alt="Winter fairways warm to summer green, then fade back into winter at Spanish Trail." width="640"></picture></a>

[Follow one growing year](https://xberenguer.github.io/mini-world-blood/#view=1767297600000,-2880,3984) · The camera stays fixed. Each frame advances three days.

The [club's overview](https://www.spanishtrailcc.com/Golf/Guest_Info)
describes a private 27-hole course. The three nines are
[Lakes](https://spanishtrailcc.com/Golf/Course_Tour/The_Lakes_Course),
[Sunrise](https://spanishtrailcc.com/Golf/Course_Tour/The_Sunrise_Course)
and [Canyon](https://spanishtrailcc.com/Golf/Course_Tour/The_Canyon_Course).
Lakes No. 3 plays across water. The eastern side of the
[clubhouse](https://www.openstreetmap.org/way/136537212) faces the
[practice facilities](https://www.spanishtrailcc.com/Experience-Golf/Practice-Facilities).

The [two pools beside the tennis courts](GATEPOOLS.md) have different swimming seasons. Compare them in July and December from the same camera.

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

## People and carts

| [West pool in December](https://xberenguer.github.io/mini-world-blood/#view=1798391228000,-2880,3984) | [East pool in summer](https://xberenguer.github.io/mini-world-blood/#view=1783267628000,-2880,3984) |
| :---: | :---: |
| <a href="https://xberenguer.github.io/mini-world-blood/#view=1798391228000,-2880,3984"><picture><source media="(prefers-reduced-motion: reduce)" srcset="https://xberenguer.github.io/mini-world-blood/gallery/west-laps.webp?v=vegas1"><img src="https://xberenguer.github.io/mini-world-blood/gallery/west-laps.gif?v=vegas1" alt="A single red cap reaches the end of a swimming lane." width="332"></picture></a> | <a href="https://xberenguer.github.io/mini-world-blood/#view=1783267628000,-2880,3984"><picture><source media="(prefers-reduced-motion: reduce)" srcset="https://xberenguer.github.io/mini-world-blood/gallery/east-pair.webp?v=vegas1"><img src="https://xberenguer.github.io/mini-world-blood/gallery/east-pair.gif?v=vegas1" alt="Two caps travel close together in adjacent lanes." width="332"></picture></a> |

The [activity model](../src/spanishplay.blood) is deterministic and
anonymous. It shows small groups on nine representative greens, two
practice greens and the range. Players stay within 3.9 m of the
respective cup on the mapped putting surfaces. The [six cart sections](../src/spanishcarts.blood)
follow [Sunrise 1](https://www.openstreetmap.org/way/136537511),
[the Lakes return](https://www.openstreetmap.org/way/136538116),
[Canyon outbound](https://www.openstreetmap.org/way/136541159),
[Lakes 3](https://www.openstreetmap.org/way/136539331),
[the western turn](https://www.openstreetmap.org/way/136539323) and
[Sunrise 9](https://www.openstreetmap.org/way/136537510).
A 100 ms trace of the six sections placed all 9,006 centers on the
survey's path or curb mask. The largest sampled speed was 3.70 m/s.
The sampled routes remained clear of mapped water, buildings and sand.

The [organizer](https://cessenergy.com/2026-cess-charity-golf-tournament/)
advertised an April 3, 2026 event. Its
[flyer](https://cessenergy.com/wp-content/uploads/2026/03/2026-CESS-CARES-CHARITY-GOLF-FLYER.pdf#page=2)
lists carts, four-person teams, 06:45 registration and an 08:30 shotgun
start. Only this date receives extra staging and a modeled four-hour
window of foursomes. The listing does not establish actual turnout,
specific holes, player locations, or whether anyone attended.

Ordinary groups use staggered 14-minute opportunities with quiet gaps.
The model favors weekends and reduces summer midday activity. Simulated
play starts after the later of 06:00 and 12 minutes after sunrise and
ends eight minutes before sunset. These are simulation choices. There
is no claim of official tee times, operating hours or live tracking.
Wind, rain and storms reduce or suspend outdoor activity. The local date
controls eligibility and the movement clock controls short trips and
putting activity through a dial hold. The [foreground](../src/spanishink.blood)
marks affected glyphs for the final ASCII pass.

## Registration and replay

Prepare the southern Valley and West surveys with the same Nevada
extract. For the matching moving sun, run `--sun-prepare` in a fresh
directory, then `--west-prepare`. The two bakes apply the course before
streetscape and projection, using the same coordinates in the 128-sample
margin on either side. Neither file format changes.

After normal file validation, [the local checks](../src/spanishsurvey.blood)
sample six 2 × 2 day patches per sheet. The measured Valley signature is
`d25f24960c84df23`, and West is `4515a70e2d6b1b2c`. None of these samples
has a fixed shadow correction. An older or unrecognized sheet retains its
own terrain. Only the matching side gets players and carts. Each route
and green remains on a single sheet. If a later survey changes these
samples, check the paths, nearby water and greens before accepting a new
signature.

The guarded checks also cover cart easing, the scheduled start, daylight,
weather, all four camera alignments, damage bits and handoff. A local
public-survey replay at pan (−2880, 3984) checked six full frames through
`ascii_repaint` and `ascii_frame`. Five daytime examples changed 265–630
final pixels. The 22:00 control changed none. A useful pair for inspection
is December 27, 2026 at 12:10:25 and 12:10:45 Pacific.

A macOS replay using only the public survey compared 91 full frames with
cold redraws at seven cameras. It included the first pixel on either
side of the join, odd offsets, held cameras, clock handoff, storm, night
and event staging. Another 52 pairs covered the previous survey, each
partial upgrade and an absent West sheet. All pairs matched and all
frames passed `ascii_frame`. The shared `--ascii-check` pass covered
80 more frames. The new bake left the South and North files, the eastern
Valley strip and the Valley road records unchanged.
