# The rise and hollow at Thornton Avenue

<a href="https://xberenguer.github.io/mini-world-blood/la/#view=1784402059000,-21965000,-6600000,11200"><img src="../gallery/la-venice-hollow.webp" alt="Uneven sand on the seaward side of the Venice Beach trail."></a>

[See the beach from the waterline to the promenade](https://xberenguer.github.io/mini-world-blood/la/#view=1784402059000,-21965000,-6600000,11200) ·
[Watch the ATV pass](https://xberenguer.github.io/mini-world-blood/la/#view=1784402059000,-21938126,-6610694,32000) ·
[Look down into the hollow](https://xberenguer.github.io/mini-world-blood/la/#view=1784402059000,-21943000,-6685000,32000)

Follow the high sand behind the surf. A dark depression cuts into the
crest south of the [patrol](BEACH-PATROL.md), then stops short of the
Pacific. Switch between morning and afternoon for the changing slope
light. Tide affects the seaward edge. Rain darkens the hollow and
softens the smaller surface marks.

## What was measured

* The [USGS 3DEP B23 cloud](https://s3-us-west-2.amazonaws.com/usgs-lidar-public/CA_LosAngeles_1_B23/ept.json)
  gives December 4–8, 2023 elevations. Use the [patrol axes](BEACH-PATROL.md)
  at (−21965, −6600) m, relative to (385288, 3768814) in EPSG:32611.
  The 272 × 144 m patch runs from −136 to +136 m alongshore and
  −76 to +68 m inland. It stays at least 5.9 m inside the
  [Venice Beach polygon](https://www.openstreetmap.org/relation/6114948)
  at the [pinned coast date](../../tools/terrain/la_coast.osmql).
  © [OpenStreetMap contributors, ODbL](https://www.openstreetmap.org/copyright).
* Take medians of class 2 ground elevations in 8 × 6 m bins on those
  axes, including a half-bin margin at the outer sample centers.
  There are 525,157 ground returns in 871 bins, with at least 118 per
  bin. Skip the remaining four consecutive bins at +80 m alongshore
  with just 29 returns between them. Bridge those linearly across
  the hollow. The section medians span 2.72–4.99 m NAVD88.
* For the finer dry sand, use 8 × 0.5 m median bins centered on
  −120 to +120 m alongshore and −16 to +64 m across. Subtract the
  cross-shore Gaussian smooth at 4 m from the one at 0.7 m. Store only
  0–48 m across at 1.5 m intervals, clip at ±14 mm and taper the
  edges to zero. One unsupported outer value has zero weight. The
  units preserve relative differences, with no claim of millimetric
  vertical accuracy. Splitting the returns by median GPS time and
  repeating this procedure gave 1,021 paired estimates with correlation
  0.88. Unfiltered sub-metre variations were too inconsistent to use.
* The [USDA NAIP](https://apps.geo.fpac.usda.gov/geo-imagery/rest/services/naip/conus_naip/ImageServer/)
  survey `m_3311805_nw_11_060_20240506` on May 6, 2024 shows a dark
  lens in the same hollow. In the region 50–106 m alongshore, use
  4 m cross-shore bands centered −58 to −10 m. The 3rd and 97th
  percentiles of alongshore positions with RGB luma under 128
  approximate the two sides. [The 2016 South Coast AQMD agenda,
  page 35](https://www.aqmd.gov/docs/default-source/Agendas/Mobile-Source/msc-june2016-agendapackage.pdf#page=35)
  identifies the Thornton Avenue drain repair. Neither survey
  establishes continuous flow, current outlet position or water depth.

## What the viewer adds

The fine relief has exaggerated shading to survive the printable cells.
The worn wheel marks and two walking paths are illustrative. They
suggest travel beside the [animated patrol route](BEACH-PATROL.md)
and towards the shoreline. They do not record particular visitors or
vehicles. Wind and foot traffic can redistribute the sand. The model
uses fixed shapes and has no time series of beach grading or wind
transport.

The patch reuses the [Playa del Rey sand renderer](BEACH-VISITORS.md)
and fades at its physical limits and at distant zoom. At the 32× ATV
camera, the central 120 × 60 characters used the same O/0 shape in
95.7% of cells before this pass and 74.6% afterwards. Mean pixel
brightness there changed from 178.7 to 177.1 out of 255. Across all
changed pixels at the nearby whole-metre camera the mean and standard
deviation went from 176.6 ± 38.3 to 175.3 ± 39.5. Night frames and the
Playa pickup view matched the previous output. On this Mac the extra
ground pass measured 0.17 ms at 1× and 2.9 ms at 32× in a release
build. It runs with the backdrop, outside the held animation pass.
