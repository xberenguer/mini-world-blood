# Fontainebleau’s rooftop Oasis

Choose **North Strip & The STRAT** with the northern map installed.
In the 2560 × 1664 view, look just below the curved blue tower near
(1643, 1414). Two winter ice sheets lie west of the three pools. Skaters
circle at different speeds, people walk between the eastern pool and its
cabanas, and spectators gather for the opening and New Year’s Eve.

## Times to try

These are selected Las Vegas times with offline conditions. The last
column describes the model. The clock column is in Unix milliseconds.

| Pacific time | Clock | Visible detail |
| --- | ---: | --- |
| Nov 18, 2026 at 18:59:56 PST | 1795057196000 | Four lamps remaining in the opening countdown |
| Nov 18 at 19:00 PST | 1795057200000 | Tree lights switch on |
| Dec 27 at 12:00 PST | 1798401600000 | Empty ice in daylight |
| Dec 27 at 19:30 PST | 1798428600000 | Two illuminated sheets, skaters and firepits |
| Dec 29 at 20:30 PST | 1798605000000 | Cool reflected light during a Tuesday screening |
| Dec 31 at 23:30 PST | 1798788600000 | Ice clears and its wash dims |
| Jan 1, 2027 at 00:00:02 PST | 1798790402000 | Guests watch the existing [fireworks](NEWYEAR.md) |
| Jan 1 at 01:00 PST | 1798794000000 | Viewing party ends |
| Jan 4 at 23:00 PST | 1799132400000 | Last public session closes |
| Jan 5 at 00:00 PST | 1799136000000 | Ordinary terrace returns |

The [opening announcement](https://vegaspublicity.com/oasis-ice-rink-kicks-off-holidays-with-jack-eichel-swaggy-p-on-nov-18/)
sets the early dates. [Fontainebleau’s venue page](https://www.fontainebleaulasvegas.com/experiences/oasis-ice-rink/)
confirms the November 18 through January 4 run, final holiday hours,
December 31 stop at 23:30, and two screenings at 17:00 and 20:00 on
each Tuesday from November 24 to December 29. The venue closes tower
access to the third floor on New Year’s Eve. People here move only
on the deck. Their paths make no assumption about the indoor approach.

| Opening dates | Hours in Las Vegas |
| --- | --- |
| Nov 18 | 17:00–22:00 |
| Nov 19–22 and Nov 29 | 14:00–23:00 |
| Nov 23–24 | 17:00–23:00 |
| Nov 25–28 | 14:00–02:00 |
| Nov 30–Dec 18 | Weekdays 17:00–23:00, weekends 14:00–23:00 |
| Dec 19–30 and Jan 1–2 | 14:00–02:00 |
| Dec 31 | 19:00–01:00, including the last 90 minutes for viewing |
| Jan 3–4 | 14:00–23:00 |

[Opening coverage](https://vegas-report.com/newswire/jack-eichel-lights-38-foot-tree-at-fontainebleau-las-vegas-122933/)
records a countdown and a 38-foot tree. The [calendar](../src/oasishours.blood)
uses the scheduled 19:00 switch. Ten lamps over ten seconds are a visual
interpretation. The two 90-minute washes on each movie night are
illustrative. No footage, music, logos, celebrity likenesses or drone
choreography are used. Off-hours lighting, the build and removal at
calendar boundaries, spectator movement and occupancy are estimates.
The 48 scheduled sessions total 428 open hours, including the portion of
each late session on the next civil day. No event repeats in another year.

## Registration and drawing

* The [hotel podium](https://www.openstreetmap.org/way/134068317) and
  [blue tower](https://www.openstreetmap.org/way/134068318) are distinct.
  Geometry © [OpenStreetMap contributors](https://www.openstreetmap.org/copyright),
  [ODbL 1.0](https://opendatacommons.org/licenses/odbl/1-0/) from the
  December 26, 2026 [Nevada extract](https://download.geofabrik.de/north-america/us/nevada.html).
  The [local plan](../src/oasisplan.blood) uses metres east and north
  of 36.13782° N, 115.15928° W and a deck 22.4 m above local grade.
* [USGS 3DEP](https://s3-us-west-2.amazonaws.com/usgs-lidar-public/NV_ClarkCo_2_B22/ept.json)
  supplied 2,880,558 returns around the site from July 27, 2022, during
  construction. A slope fit retained 438,465 class 2 returns and gave a
  0.155 m RMS residual. Paved areas cluster near 22.3–22.7 m and
  depressed basins near 20.1–20.4 m.
  [USDA NAIP on May 16, 2024](https://planetarycomputer.microsoft.com/api/stac/v1/collections/naip/items/nv_m_3611555_se_11_060_20240516)
  resolves the finished pool outlines, central shade and adjacent aisle.
  The [resort’s pool guide](https://www.fontainebleaulasvegas.com/experiences/pools/)
  identifies the three bodies of water and Bleau Isle.
* The [LVCVA listing](https://www.vegasmeansbusiness.com/listing/oasis-ice-rink/38046/)
  describes two ice sheets together approaching 8,000 ft².
  Rounded rectangles of 14.6 × 31.4 m and 15.8 × 16.3 m with
  2.8 m corners give about 702 m² (7,560 ft²) of ice. Their placement
  on the west terrace, alignment, tree location, palms and seating are
  estimates. A verified temporary floor plan would improve this fit.
* A two-exposure signature spans x 428–485, y −228 to −187 in
  survey samples. A different or missing site leaves the original
  survey intact. Installation never rewrites the map. Each affected
  5 × 7 character stays within the measured terrace for any camera
  alignment. [Native details](../src/oasislight.blood) use the same mask.
  No survey files, photographs or local state are included.
* [Skaters](../src/oasis.blood) move at about 2.5 and 2.0 m/s around
  tangent loops. Visitors use a 36 m aisle at 1.125 m/s. The existing
  motion clock controls the loops and the half-second release. The
  selected clock always controls opening, lighting, attendance and the
  skating stop. The existing optional airport conditions reduce attendance
  in rain or high wind and suppress visitors in a thunderstorm. Those
  responses are model choices. There is no live attendance feed or
  additional network request.

## Verification

`blood test --release -k Oasis` checks every operating interval, the
countdown, all 12 winter screenings, the skating cutoff, the following
morning, weather, route clearance, negative and wrapped phases, camera
parities, partial crops and damage. The [tests](../src/oasistests.blood)
use no survey or images.

On a private registered survey against `995a033`, both v1 and v2 matched
the site. Flipping a local exposure bit rejected the decoration.
The standard valley, event, south, north and New Year checks produced
53 captures. Only the three `north-strat`, three `north-join` and one
`newyear-north` views changed. All 14,058 changed pixels were on the
podium, at x 877–956 and y −436 to −386 in world half-samples. The
original tower, launch, roads and City 1 reference captures stayed clear.

An offline replay compared 1,536 warm frames against full redraws across
32 cameras, including the edges, phase jumps and seasonal boundaries.
Another 1,008 comparisons covered fast travel in both directions and the
release. All matched. On one Apple silicon host, the median of five
450-frame runs of both deck passes at 19:30 PST on December 27 measured
about 77 µs per frame. This measures drawing cost in isolation, excluding
the rest of the scene and presentation.
