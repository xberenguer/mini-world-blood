# Bikes and walkers at Original Muscle Beach

<a href="https://xberenguer.github.io/mini-world-blood/la/#view=1784404712397,-23367710,-4714340,32000"><picture><source media="(prefers-reduced-motion: reduce)" srcset="../gallery/la-beach-path.webp"><img src="../gallery/la-beach-path.gif" alt="A beach walker crosses the path as opposing cyclists brake and wait."></picture></a>

[Watch a crossing near the pier](https://xberenguer.github.io/mini-world-blood/la/#view=1784404715397,-23367710,-4714340,32000)
or [follow the bend toward Bay Street](https://xberenguer.github.io/mini-world-blood/la/#view=1784404395131,-23161190,-4855970,32000).
Run the first view for eight seconds. Riders on opposite sides of the
stripes let a pedestrian cross. Each rests a shoe on the concrete, then
picks up speed again. At the second crossing the pedestrian goes toward
the ocean. Both examples use dry conditions on July 18, 2026.

## Where to look

The city's [trail plans](https://www.santamonica.gov/blog/north-beach-trail-project-moves-to-next-phase-in-early-november)
put a 12 ft walking path on the ocean side of the existing 20 ft bike
path. The [2020 city review](https://www.santamonica.gov/blog/in-a-year-rife-with-challenges-our-santa-monica-community-rallied-to-support-one-another)
reports the separate paths open. Moving traffic here starts in 2021.
The present hardscape remains on earlier dates.

| South from the pier end of this section | Surveyed feature |
| --- | --- |
| 0–494.10 m | [Concrete path](https://www.openstreetmap.org/way/689508227), two directions, marked unlit |
| 109.90 m | [Unsignalized zebra](https://www.openstreetmap.org/node/400817446) with [eight bike places](https://www.openstreetmap.org/node/8822172375) inland |
| 364.71 m | [Zebra crossing](https://www.openstreetmap.org/node/400817480) near two restroom buildings |

The 32 knots use UTM zone 11N relative to LA City Hall. The projected
centerline stays within 0.21 m of the source chords at 10 cm samples.
That measures the fit to this survey only. The [first](https://www.openstreetmap.org/way/1388853534) and
[second](https://www.openstreetmap.org/way/1388853533) footways give
the crossing angles. [Beach boundaries](https://www.openstreetmap.org/relation/6103417)
locate the concrete landings. Geometry is © [OpenStreetMap contributors,
ODbL 1.0](https://www.openstreetmap.org/copyright), December 30, 2026
at 01:50:36 UTC. The two interior crossings have moving pedestrians.
The [junction at the northern edge](https://www.openstreetmap.org/node/400816952)
lies outside the active section.

* The [USDA survey](https://apps.geo.fpac.usda.gov/geo-imagery/rest/services/naip/conus_naip/ImageServer)
  for May 6, 2024, tile `m_3411861_sw_11_060_20240506`, shows separate
  pavement tones. The number of painted bars, slab joints and lane marks
  are illustrative. No lamp was added.
* The [USGS B23 point cloud](https://s3-us-west-2.amazonaws.com/usgs-lidar-public/CA_LosAngeles_1_B23/ept.json)
  includes 14,216 returns on December 4–8, 2023 in the west crossing
  window from east −23384 to −23352 and north −4730 to −4698 m.
  Eight returns on the seaward lip measured 0.31–0.38 m above the median
  of the eight nearest ground returns. The rack layout and parked bikes
  are modeled. The map establishes capacity, without hourly occupancy.

## Traffic and checks

The [city bike counts](https://data.sustainablesm.org/dataset/T10-Bike-Volumes/ceu7-cfp5)
describe other streets. None are assigned to this section. The simulation
uses daylight, [regional seasonal demand](BEACH-VISITORS.md), wind,
surface wetness and the weekend. Rain and storms suspend these trips.
Speeds are illustrative. People walk at 1.29–1.46 m/s along the path and
cross at 1.29–1.52 m/s. Riders cruise at 3.71–4.02 m/s. Each stream
keeps right. The outside lane takes a longer route through a bend.

Every visit uses the same clock for the person crossing and the people
approaching. Both directions brake to a full stop for a conflicting
crossing. The second crossing uses the delayed arrival time from the
first. No signal phase, speed limit, individual identity or real-time
count is inferred.

Run `blood test --release --guard -k "LA Beach path"`. The guards check
four lanes, 328 trips at 200 ms intervals, walking pairs, bicycle
parking clearance, surface depth, weather, ASCII and a reverse seek.
They include trips stopping at both crossings. A separate simulation of
24 consecutive entries per lane near local noon each day in 2026 sampled
35,040 potential trips at one-second intervals. Of these, 574 stopped
at both crossings and the smallest sampled same-lane gap was 9.54 m.
These tests include trips that can be hidden by weather and attendance.

On December 30, 2026 both sites were compared before and after the
change at 1.4×, 8.3× and 32× by day, at dusk and at night. All six zoom
reversals and both time rewinds returned identical full ASCII frames.
With LA detail tile 85 active, the largest full-frame change in mean
luma was 1.64 or less on a 0–255 scale. The first crossing at 32× dusk
averaged 78.0 against 76.3 on the adjacent path. Night means changed
by less than 0.39. The largest change in standard deviation was 2.06.
Pixels with a channel spread of 100 or more rose by at most 0.003
percentage points. In a native release timing sample of 120 pan steps at
each zoom and time, mean work was under 0.08 ms for motion and 0.32 ms
for a pavement redraw. These are layer costs, excluding presentation.
