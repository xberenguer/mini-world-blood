# A pickup at Hermosa Beach’s 10th Street tower

<a href="https://xberenguer.github.io/mini-world-blood/la/#view=1784418423500,-14992000,-21281000,32000"><picture><source media="(prefers-reduced-motion: reduce)" srcset="../gallery/la-tenth-tower.webp"><img src="../gallery/la-tenth-tower.gif" alt="A red rescue pickup slows between the cones at the blue 10th Street tower."></picture></a>

[Watch the turn](https://xberenguer.github.io/mini-world-blood/la/#view=1784418423500,-14992000,-21281000,32000) ·
[Walk to the ramp](https://xberenguer.github.io/mini-world-blood/la/#view=1784418435100,-14992000,-21281000,32000) ·
[Follow the loop out](https://xberenguer.github.io/mini-world-blood/la/#view=1784418475500,-14995000,-21288000,18300) ·
[Winter shutters](https://xberenguer.github.io/mini-world-blood/la/#view=1768685100000,-14992000,-21281000,32000)

South of Hermosa Beach Pier, a red pickup turns toward the Pacific and
brakes between four cones. The driver walks around the front toward
the ramp, checks in and returns before the truck moves. The rear wheels
leave two curved tracks. An unlit light bar distinguishes a routine visit.
Try [the larger pickup](https://xberenguer.github.io/mini-world-blood/la/#view=1784494148000,-14992000,-21281000,32000)
on Sunday.

## Finding the cabin

The [May 2025 Coastal Commission exhibits, page 6](https://documents.coastal.ca.gov/reports/2025/5/F16b/F16b-5-2025-exhibits.pdf#page=6)
label 10th Street in Hermosa’s Area 15. The [county tower inventory, layer
140](https://public.gis.lacounty.gov/public/rest/services/LACounty_Dynamic/LMS_Data_Public/MapServer/140)
locates record 16048 about 25.6 m from the roof measured in 2023. The
inventory point dates to July 2020. The offset alone cannot establish
when or whether a cabin moved.

* [USGS 3DEP CA_LosAngeles_1_B23](https://s3-us-west-2.amazonaws.com/usgs-lidar-public/CA_LosAngeles_1_B23/ept.json)
  recorded the site December 8, 2023, between 08:30 and 08:58 UTC.
  Use EPSG:32611 metres relative to (385288, 3768814). The retained
  window spans E −15066 to −14912, N −21343 to −21163 and Z 0 to 11 m.
* Use the [Hermosa tide section](TIDAL-PROFILES.md) axes centered at
  (−15064, −21120). Between 167 and 178 m south and 20 to 34 m inland,
  exclude class 7. A minimum rotated rectangle around 234 returns at
  7.65 to 8.35 m gives a 4.08 by 4.15 m roof at (−14991.61, −21278.52).
  Median roof elevation is 7.97 m. A 2,595-return class 2 sample from
  164 to 180 m south and 22 to 35 m inland has a median of 4.13 m.
* The high cluster extends down a ramp on its south side. Two mast
  returns stand 1.54 and 1.76 m south of the center. The
  [County cabin](BEACH-LOOKOUTS.md) is mirrored here to put both on
  that side. Porch details and colors are approximate. The sand marks
  the broad low spot behind the cabin and higher shoulder near the ramp.

## A modeled visit

The [County agreement, section 4.1.7](https://file.lacounty.gov/SDSInter/bos/supdocs/193619.pdf#page=13)
lists equipment for 51 Tacomas and 15 Tundras. A
[County motion](https://file.lacounty.gov/SDSInter/bos/supdocs/667d8a5c-f287-4869-81a3-a304ce383f90.pdf)
documents red trucks working on the beach. The simulation reuses the
[beach patrol vehicles](BEACH-PATROL.md). Visits are simulated checks
during the staffed summer window. The dates, route, crew, stop duration
and vehicle choice are illustrative. There are no dispatch logs or live
vehicle locations. Rain, storms, high winds and heavy surf can suppress
a visit. The cabin remains in place.

The path uses tangent 7 m turns and a 9 m seaward turn. The wider turn
avoids two isolated returns roughly a metre above sand. At 2.5 cm
intervals over 143 m, sweep the full body rectangle for both vehicles.
The wider hull clears the ramp by 1.21 m, the nearest cone center by
0.72 m and the [mapped coastline](https://www.openstreetmap.org/copyright)
by 14.8 m in the [pinned survey](../../tools/terrain/la_coast.osmql).
A 20 cm buffer around the swept Tundra contains 5,770 returns, 5,559
classified as ground, with elevations of 3.73–4.52 m. These checks apply
to the simulation only.

## Replay checks

The `LA Beach 10th Street` guards exercise both trucks, the continuous
turns and stop, the walk, closures, depth, zoom, rewind and final ASCII
conversion. At 32× a 1.237-second step on Saturday afternoon changed
3,278 display samples within a 120 by 60 character crop. Rewinding
restored the original frame. At this zoom mean brightness of the
affected samples fell from 180 to 165 on a 0–255 scale. The tower and
pickup cast shadows across pale sand. The canopy projects 3.85 m above
sand, with a separate check for each sun direction and darkness.
About 2.25% of affected samples
have a channel spread over 85, mostly the County red paint.
