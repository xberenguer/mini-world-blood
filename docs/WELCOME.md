# A visit to the Welcome sign

A camera flashes on the lawn and the next group takes its turn.

<a href="https://xberenguer.github.io/mini-world-blood/#view=1798401600000,2350,1408"><picture><source media="(prefers-reduced-motion: reduce)" srcset="https://xberenguer.github.io/mini-world-blood/gallery/welcome-photo.webp?v=vegas1"><img src="https://xberenguer.github.io/mini-world-blood/gallery/welcome-photo.gif?v=vegas1" alt="A brief light appears beside the Welcome sign as visitors step forward from the diagonal parking lot." width="700"></picture></a>

[Join the photo line](https://xberenguer.github.io/mini-world-blood/#view=1798401600000,2350,1408) · Watch the green island about four seconds after noon.

With the southern map loaded, use a pan of (2350, 1408). The sign is near
(1224, 1013) on the 2560 × 1664 display. The small diagonal parking lot
extends down and to the right. On December 27, 2026, try these Pacific times
with offline observations.

| Local time | Unix milliseconds | Modeled scene |
| --- | ---: | --- |
| 03:17 | 1798370220000 | One car in the lot, nobody posing |
| 12:00 | 1798401600000 | 21 cars, four waiting parties and a pair on the lawn |
| 12:00:03.985 | 1798401603985 | A companion takes a photo |
| 12:00:14 | 1798401614000 | The group starts back |
| 12:00:34.5 | 1798401634500 | The next party at the sign |
| 19:40 | 1798429200000 | A warm moving border, white cabinet and parking lights |

## The site

[Clark County](https://www.clarkcountynv.gov/news/060625-welcomesignpride)
describes a 25-foot 1959 sign and 89 normally yellow lights. The
[National Register nomination, section 7](https://npgallery.nps.gov/NRHP/GetAsset/d1ea9d1d-f504-427b-bbee-99a76b6ba6ff#page=3)
describes its two supports, long white diamond, red and blue lettering,
chasing lamps and offset star. The [three solar trees](https://19january2017snapshot.epa.gov/sites/production/files/2015-12/documents/clarkupdate.pdf#page=18)
stand along the approach. The [visitor bureau](https://www.visitlasvegas.com/experience/post/a-brief-history-of-the-welcome-to-fabulous-las-vegas-sign/)
documents the grass and drive.

* The [sign](https://www.openstreetmap.org/node/1485974042) is at
  36.0820593° N, 115.1727735° W, or (1786.754, 1210.211) in source samples.
  Its map entry identifies wheelchair access. A paved approach connects to
  the [inside sidewalk](https://www.openstreetmap.org/way/160594036) and
  [east continuation](https://www.openstreetmap.org/way/821209756).
  Coordinates in [the paths](../src/welcomepaths.blood) are metres east
  and south of 36.08229° N, 115.1728° W. The outer paths are inset up to
  about 1.6 m for clearance at this scale. This model cannot establish ramp
  grades, curb details or current accessibility.
* The [first 12 spaces](https://lasvegassun.com/news/2008/dec/08/famous-las-vegas-sign-now-safer-tourists/)
  included two accessible spaces. The [2015 expansion](https://www.reviewjournal.com/?p=208986)
  added 21 and signalized crossings. These totals agree with the
  [parking area](https://www.openstreetmap.org/way/821209754). All 33 bay
  centers fall inside it. The angled rows of 12, 11 and 10 use estimated
  pitches of 3.79–3.94 m from USDA NAIP surveys on
  [June 11, 2022](https://planetarycomputer.microsoft.com/api/stac/v1/collections/naip/items/nv_m_3611563_ne_11_060_20220611)
  and [May 16, 2024](https://planetarycomputer.microsoft.com/api/stac/v1/collections/naip/items/nv_m_3611563_ne_11_060_20240516).
  The two short approaches shown in blue remain open. Exact striping and
  accessible bay assignments are estimates.
* The [USGS Clark County survey](https://rockyweb.usgs.gov/vdelivery/Datasets/Staged/Elevation/metadata/NV_ClarkCounty_B22/USGS_NV_ClarkCounty_B22_Project_Report.pdf)
  and [3DEP point cloud](https://s3-us-west-2.amazonaws.com/usgs-lidar-public/NV_ClarkCo_2_B22/ept.json)
  provide a second scale check. A local ground plane fit to 73,607
  class-2 returns had a 0.12 m RMS residual. A cluster of 51 returns
  near the mapped sign spans about 6.1 m and peaks 8.2 m above ground.
  The center differs from the map by roughly a metre. The model keeps
  the map pin, with panels around 6 m high and palms near 12 m.
* The projected sign spans only about four pixels. A seven-pixel cluster
  suggests the shape and color, with twelve light groups on a modeled
  4.8-second chase. The drawing uses Blood primitives and no lettering,
  logos, source images or special campaign colors. The narrow traffic mask
  clips the eastern palm.

Geometry © [OpenStreetMap contributors](https://www.openstreetmap.org/copyright),
December 26, 2026 Nevada extract, [ODbL 1.0](https://opendatacommons.org/licenses/odbl/1-0/).
The public surveys and field data are unnecessary at runtime.

## How a visit works

The [local visitor guide](https://www.vegas4locals.com/free-things-to-do-in-las-vegas/welcome-to-las-vegas-sign/)
describes a line that grows in the afternoon, evening and on weekends.
[Local reporting](https://www.fox5vegas.com/2026/10/10/viewer-complains-about-tipping-practices-las-vegas-welcome-sign/)
also describes informal photo help. The figures above are deterministic
examples. No observed attendance, parking records or personal data feed the
simulation.

Each minute offers one car a space. Local Pacific time at the start of the
visit sets its admission probability. The car uses the middle of the
[one-way aisle](https://www.openstreetmap.org/way/135295758), drives at up to
about 3.6 m/s and turns into an angled stall. It backs out after 12, 20
or 28 minutes and continues south. Cycling through the 31 ordinary spaces
prevents reuse during a stay. Stay lengths are multiples of four minutes
selected by entry minute modulo four. This gives each departing car its own
minute even at maximum demand.

Parties from the east rows walk at 1.19–1.42 m/s. Other visitors start at
the island end of the crossing. They advance as earlier groups leave the
line, spend eight seconds moving onto the grass, pose for 14 seconds and
take eight seconds to clear the lawn. A companion steps back with the
camera. The 30-second photo slots, gaps, pace, flashes, parking durations
and demand curve are illustrative. The selected time drives demand and
sunlight. The motion clock drives people, cars and moving lights. Both
phases blend on release. Rewinding rebuilds visits from at most 29 tickets.

The existing boulevard lights and through lanes remain independent.
Visitors stay on the island and parking movements stop short of both
merges. The west aisle crossing is drawn, with no simulated pedestrians
crossing active lanes. The next useful evidence would be verified turning
and pedestrian phases, curb cuts and the exact accessible spaces.

## Checks

The foreground call in [farview](../src/farview.blood) runs before aircraft
details. It checks the existing south map's local RGB fingerprint on both
exposures and skips an unfamiliar map. It writes neither the map nor the
terrain buffer. A camera outside the area skips registration and animation.

The registration covers 4,002 samples, including part of KLAS northeast
of the island. Rebuilding the December 26 extract before and after the
taxiway update (`51e369c` and `28ac03b`) reproduces the two accepted
fingerprints. The update changed 235 day and 416 night samples inside
the rectangle. All 499 possible backing samples under the island mask
across the four camera parities match on both exposures. The closest
change is more than 14 source samples away from that mask. Keep the
full two-exposure check when reviewing future map updates.

* [Geometry and drawing checks](../src/welcometests.blood) cover the slot
  between the four lanes, camera parities, edge clipping, foreground
  replacement, damage tracking, night exposure and clock release.
* [Motion checks](../src/welcomemotiontests.blood) cover ticket continuity
  over Pacific midnight and both 2027 clock changes, all 31
  ordinary spaces, four stay residues, approach and departure overlap,
  both turns beside parked cars, footpath clearance and photo timing.
  A local 4.2 × 1.8 m compact-car check found at least 0.31 m separation
  on sampled turns and 0.58 m from the sidewalk centerline.
* With matched private inputs, 26 of 41 native event, north, south and
  New Year frames matched byte for byte. All 14,901 changed pixels across
  the remaining 15 frames were inside the 1,490-pixel permitted mask.
  All five sampled source crops matched. The closest backing sample on any
  camera parity was 1.34 source samples from a lane center. Checking 26,121
  quantized positions from the adjacent four road lanes found no overlap
  with the vehicle bodies. Light halos remain partially visible.
* Warm versus fresh rendering matched 1,066 complete frames across 26
  cameras, plus 882 under a time hold, reversal or release. Twelve
  interleaved runs of 500 calls on one Apple silicon Mac took a median
  0.136 ms per visible frame after reusing already marked glyphs
  (0.258 ms before). Timing includes the registration check. Pixel,
  glyph and tile outputs matched for all twelve runs.
* On the development revision, Blood 0.0.22 passed 671 native macOS
  release tests and 650 portable release tests. The 56-frame offline
  simulation and four existing proof hashes also passed. The two
  Linux-only presentation tests require a Linux host.
