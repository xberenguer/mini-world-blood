# Red Rock Resort in Summerlin

<a href="https://xberenguer.github.io/mini-world-blood/#view=1798677660000,-10040,3768"><img src="https://xberenguer.github.io/mini-world-blood/gallery/red-rock-resort.webp?v=vegas1" alt="The curved Red Rock hotel and pool court in Summerlin at sunset" width="600"></a>

[Open the sunset view](https://xberenguer.github.io/mini-world-blood/#view=1798677660000,-10040,3768) · Look for the curved tower beside the pool court.

Reviewed 30 December 2026. Select **Red Rock Resort Spa – Summerlin** in
the Vegas place list. The stop is at the hotel and pool on West Charleston.
Calico Hills and the downtown Fremont hotels have separate destinations.

<a href="https://xberenguer.github.io/mini-world-blood/#view=1798498800000,-10040,3768"><img src="gallery/red-rock-afternoon.webp" alt="The curved Red Rock hotel tower rises just to the right of the pool court in Summerlin."></a>

[Open the same view](https://xberenguer.github.io/mini-world-blood/#view=1798498800000,-10040,3768)
at 3 pm on 28 December 2026. Follow the bend of the pale roof above the
pool. This capture uses the public survey without the optional illustration.

## What the viewer sees

In the older western survey the podium and pool were visible, with very
little separation between the upper hotel and the low roofs. The curved
tower now follows the measured upper surface across 29 columns. The pool
side has warm horizontal trim and cooler glass. The light on that face
changes with the sun. The lower resort, garages and existing pool court
remain in the Summerlin survey.

* [The builder](https://www.tutorperini.com/projects/hospitality-gaming/red-rock-resort-spa/)
  and [the second tower architect](https://kga.design/red-rock-resort-tower-ii.html)
  identify the phases. [The resort case study, page 4](https://www.crestron.com/getmedia/cdb2d6e8-09ec-4c11-8a4c-dda760ddaae0/cs_Red_Rock_Resort_1#page=4)
  shows the bend on the pool side. The colours, bay spacing and lit
  fraction are estimates at this scale. There is no room occupancy feed.
* [The pool operator](https://redrockresort.com/see-and-do/pool/) listed a
  seasonal closure on review. A subdued reflection on the established
  main pool surface is independent of guest activity. The tower adds no
  guests, submerged fixtures, new display program or opening time.

## Survey registration

Use upper returns from [USGS 3DEP Clark County B22](https://s3-us-west-2.amazonaws.com/usgs-lidar-public/NV_ClarkCo_2_B22/ept.json)
with local ground elevation removed. [OpenStreetMap](https://www.openstreetmap.org/copyright)
ways [316302058](https://www.openstreetmap.org/way/316302058) and
[316302064](https://www.openstreetmap.org/way/316302064) give context. The
highest group extends beyond the two outlines and only covers part of the
resort. Applying one height to the parcel would cover the court.

The supported upper band has a median of 62.71 m. The [crest](../src/redrockeaves.blood)
retains 168 clean and 195 mixed cells with matching evidence for the top.
Mixed cells establish the upper outline only. Reject 33 weak ground
matches and keep gaps in the upper returns. The 29 columns start at
x −4391 and contain y bits from 2293 through 2338. The second and third
bitfields encode the two low bits of the rise above 33. The four rise
codes 33 to 36 occur 21, 164, 150 and 28 times respectively. Apply that
vertical displacement once. The visible face ends at the estimated
18.7 m lower mass.

[Registration](../src/redrocksolar.blood) checks the western survey edition,
time, dimensions and 720 bytes of existing receiver data. The checked
rise grid has a CRC32C of `94cf9086`. On mismatch neither the cap nor the
extra shadow caster is active. The original survey remains usable. The
native solar horizon includes offscreen sources. The wider grid uses
area-weighted spans from the same cells. Both obey the ordinary ground
mask, sunlight and night cutoff. No shadow is painted into the roof
material. The face and roof use the same coverage filter when the camera
crosses the native detail boundary.

## How to check it

At pan `-10040 3768`, compare fields 64, 128, 129, 170, 253, 254,
256 and 360. Check the glass and shadow at `1798477200000`,
`1798488000000`, `1798498800000`, `1784142000000` and
`1798437930000`. Pan past the west edge in daylight. The ground shadow
should still reach the visible surface. The evening pass uses
`1798677660000` for sunset. Inspect the final 5 by 7 cells at rest and
during a zoom. Recheck ground registration and height agreement after
any new western survey before refreshing the fingerprints.
