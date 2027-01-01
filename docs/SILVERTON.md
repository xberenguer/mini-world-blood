# Silverton Casino Lodge

Look for a small shuttle rounding the bend beside the teal canopy.

<a href="https://xberenguer.github.io/mini-world-blood/#view=1798434909100,4195,3805"><picture><source media="(prefers-reduced-motion: reduce)" srcset="https://xberenguer.github.io/mini-world-blood/gallery/silverton.webp?v=vegas1"><img src="https://xberenguer.github.io/mini-world-blood/gallery/silverton.gif?v=vegas1" alt="The Silverton shuttle turns on the entrance drive beneath the lit hotel windows." width="720"></picture></a>

[Watch the turn](https://xberenguer.github.io/mini-world-blood/#view=1798434909100,4195,3805) · The evening departure on December 27 at 9:15 p.m.

With the valley survey enabled, pan to (4195, 3805). The hotel wraps
around the blue pool. The large low roof to its west belongs to the
casino. The teal entrance canopy faces the two one-way drives to the
south. `--valley-check` includes this camera at three winter exposures.

The [new local survey](SOUTH-DISTRICT.md#silverton-and-the-approach-from-the-north)
separates the Bass Pro gables, lodge, garage, Berkley and Hyatt. Follow
the [short walk](BASSWALK.md) from the store, then compare the entrance
islands and the drive at wider zoom. The linked gallery predates this work.

## What to look for

All local times below are Pacific. The sample timestamps use Unix
milliseconds. The model does not query hotel records or bookings.

| When | Timestamp | Visible activity |
| --- | ---: | --- |
| December 27, 2026 at 12:00 PST | 1798401600000 | Lower casino service roofs, pitched hotel edges, quiet water |
| December 27 at 21:15:09 PST | 1798434909000 | A small shuttle turns on the west side of the canopy |
| December 27 at 21:44:40 PST | 1798436680000 | Last scheduled airport return approaches the front doors |
| July 4, 2026 at 12:15:25 PDT | 1783192525000 | A shuttle departs as swimmers and walking groups use the deck |
| July 4 at 13:25 PDT | 1783196700000 | An active pool, with a gap in the shuttle schedule |
| September 7 at 20:59 PDT | 1788839940000 | The final minute of the announced pool program |

## Registration and dimensions

[The property owner](https://www.majesticrealty.com/projects/silverton-casino-hotel/)
describes the 300-room lodge, casino, neighboring outdoor store and new
pool deck. The [building outline](https://www.openstreetmap.org/way/196508099)
and [valet roof](https://www.openstreetmap.org/way/1420110079) are from
the December 26, 2026 Nevada extract. Geometry ©
[OpenStreetMap contributors](https://www.openstreetmap.org/copyright),
[ODbL 1.0](https://opendatacommons.org/licenses/odbl/1-0/).

* [The plan](../src/silverplan.blood) uses east and north metres from
  36.041424° N, 115.18345° W. The same point is (2728.254, 2270.323)
  in the regional camera. The main outline spans about 245 × 166 m.
* A survey within 186 m of that point found 2.42 million
  returns in [USGS 3DEP, NV Clark County 2 B22](https://s3-us-west-2.amazonaws.com/usgs-lidar-public/NV_ClarkCo_2_B22/ept.json).
  See the [2022 survey report](https://rockyweb.usgs.gov/vdelivery/Datasets/Staged/Elevation/metadata/NV_ClarkCounty_B22/USGS_NV_ClarkCounty_B22_Project_Report.pdf).
  A local plane fit retained 148,774 ground returns after clipping residuals
  over 30 cm. RMS residual was 0.17 m. The lower casino roof sits at
  roughly 7–10 m, the main hotel roofs at 12–15 m, the higher sections at
  16–18 m and the porte-cochère ridge around 8 m. These are approximate
  local heights. The original survey renderer treats the entire hotel
  footprint as an 18 m block.
* The later [USDA NAIP survey of May 16, 2024](https://planetarycomputer.microsoft.com/api/stac/v1/collections/naip/items/nv_m_3611563_se_11_060_20240516)
  informs the pitched metal edges, courtyard, planting and drop-off
  circulation. The [landscape architect](https://www.aoarchitects.com/project/silverton-casino-hotel-pool/)
  describes 2,000 square feet of pool, a spa and 14 cabanas. The visible
  water polygon approximates 175 m², about 1,880 square feet. The adjacent
  spa is too small to place separately. Shade, palms and furniture are representative.
* The [visitor authority's exterior reference](https://www.vegasmeansbusiness.com/listing/silverton-casino-lodge/30409/)
  informs the warm lights and green entrance accent. The pitched roofs,
  service blocks, window lights and canopy are drawn procedurally.
  No signage artwork, image tiles or point clouds ship with the source.

## Timetables and weather

The [hotel airport shuttle](https://silvertoncasino.com/shuttle/) lists
valet pickup, four passenger places, required advance reservations and
13 paired runs from 07:15 to the last return at 21:45. The hours 13 and
17 have no departures in either direction. [The model](../src/silvershuttle.blood)
places departures at :15 and returns at :45, using the selected local
time. Each scheduled opportunity is illustrated. Actual service depends
on reservations.

Only the [inbound](https://www.openstreetmap.org/way/643220991) and
[outbound](https://www.openstreetmap.org/way/1420110074) valet drives carry
that car. The operator gives no route beyond the property. The two
center lines meet at a 119° bend. A 4.5 m circular turn joins both tangents,
slowing from about 3.4 m/s to 1.4 m/s and back. The stop at 117 m lies
beneath the canopy. Speed, stop location and vehicle color are modeled.
Walls and roof surfaces hide the car and its lights.

The [dated summer program](https://silvertoncasino.com/event/swimmin-hole/)
runs May 1 through September 7, 2026, daily from 09:00 to 21:00. The
bar starts at 11:00. Food service runs 11:00–19:00. The scheduled
September 5 and 6 performances increase the modeled crowd from noon
to 17:00. These dates do not repeat automatically. The
[guest pool page](https://silvertoncasino.com/hotel/the-swimmin-hole/)
also lists daily hours without a season. The model leaves the water quiet
outside confirmed summer dates and makes no assumption about a winter
closure.

[Event terms](https://clubzone.com/events/the-swimmin-hole-19/) mention
possible weather closures during thunderstorms. The outdoor model reduces
attendance in wind and rain, clears modeled swimmers and visitors in a
storm, and changes ripple contrast and direction with wind. These are
illustrative reactions. The scene has no verified operating thresholds,
site-specific visibility sensor or live guest counts. It uses only the
city's existing weather input. Offline checks use calm conditions or
explicit synthetic test values.

Compare the [empty-handed walk and the return with a tray](MOMENTS.md#silverton) on July 4, 2026.

## Rendering and verification

The loader checks four interior 5 × 3 daytime roof patches after validating
the valley data. If the local signature differs, the regular map remains.
[The relief builder](../src/silverbuild.blood) caches four half-step
alignments and a small visibility mask in memory. It leaves the original
map bytes and the independent terrain comparison untouched. The hotel
and deck use the normal city glyphs, with small native light and motion
details. Swimmers and walkers follow the motion clock and the existing
release blend. Room lighting and scheduled transfers follow the calendar.

[Geometry and schedule tests](../src/silvertests.blood) include a 0.1 m
loop sweep, turn continuity, the exact calendar dates and storm response.
[Projection tests](../src/silverrenderchecks.blood) cover all four camera
alignments, clipped edges, damage masks and release.

All 120 valley views matched independent terrain samples. Comparing 53
standard frame captures from the same survey and clock, 50 were
byte-identical. All 40,450 changed pixels fell within the 389 character
cells covering the property on the three Silverton views. A paired
camera review also checked the one-way loop, the covered stop and the
return after the turn.

The same property signature and changed-pixel counts held on the revised
valley terrain and with its v2 highway extension. The latter loaded
4,736 road samples alongside 229 potential lights. The three local
sequences covering the shuttle, night and summer pool matched the
original survey byte for byte. Warm redraws agreed with full redraws for
1,066 frames across 26 cameras and another 882 frames during changes to
the time dial. Native macOS release tests passed 674 cases with two
Linux-only cases skipped. The portable check passed 653 cases, including
unchanged reference hashes, and the window simulation passed 56 frames.

On one Apple silicon Mac in a release build, the optional site took
7.5 ms to prepare once. Medians across five runs of 1,250 calls were
0.081 ms at winter noon, 0.083 ms during the final evening departure,
0.095 ms with summer guests and a shuttle, and 0.095 ms during a summer
clock release. These are isolated site measurements, excluding the cost
of full-frame projection and presentation.

Future refinements need confirmed seasonal dates beyond 2026, a current
survey of the patio and measured on-site shuttle travel times. The
airport route beyond the property remains outside this model.
