# Long Beach AquaLink

<a href="https://xberenguer.github.io/mini-world-blood/la/#view=1781906431000,4300000,-33314000,14600"><picture><source media="(prefers-reduced-motion: reduce)" srcset="../gallery/la-queensway-duo.webp"><img src="../gallery/la-queensway-duo.gif" alt="AquaLink and AquaBus leave opposite faces of the float at Queen Mary."></picture></a>

[Watch the two departures at Queen Mary](https://xberenguer.github.io/mini-world-blood/la/#view=1781906431000,4300000,-33314000,14600).
The small red [AquaBus](AQUABUS.md) is already moving north while the
larger yellow catamaran eases off the far side of the float. Both are
scheduled to leave at 3 pm Pacific on Friday, June 19, 2026.

* [Watch the morning departure at Alamitos Bay](https://xberenguer.github.io/mini-world-blood/la/#view=1781893782000,11370600,-34036600,14600).
  The passengers finish crossing and the plate comes in before the boat moves.
* [See the twin wakes in open water](https://xberenguer.github.io/mini-world-blood/la/#view=1781897832000,6292720,-33703487,14600).
* [Board at Aquarium Dock 4 at dusk](https://xberenguer.github.io/mini-world-blood/la/#view=1781926184000,4096130,-32394220,14600)
  or [catch the last trip home](https://xberenguer.github.io/mini-world-blood/la/#view=1781927623000,7192284,-33972429,14600).

Select **Play**. The regular service is a dated offline simulation. If a
local AIS window covers that time, both scheduled services yield to it.
The mapped floats persist between seasons.

## Timetable and limits

The [Long Beach Transit summer schedule](https://ridelbt.com/wp-content/uploads/2026/05/LBT_Watertaxis_Schedule_2026.pdf)
and [public static GTFS](https://ridelbt.com/gtfs-feed/) cover May 22 through
September 7, 2026. AL-188 has nine trips in the weekday table and seventeen
in the weekend table. The feed used here has SHA-256
`f4249c044ce26f3a0e37df840c4ccb7761db2a3bcc3f8f6ba61c66c2b57fb280`.

* The daily boat leaves Alamitos Bay Landing, Berth 3, at 11:30 am.
  Its final westbound arrival at Aquarium Dock 4 uses 7:40 pm from both
  GTFS blocks. The printed timetable gives 7:30 pm. Recheck this
  discrepancy with the next dated release.
* A second boat runs from 2 pm to 9:15 pm on Fridays through Sundays,
  Memorial Day and Labor Day. June 6, July 3 and August 14–15 use the
  weekday substitution recorded in `calendar_dates.txt`. Only the regular
  route is modeled. This leaves out extras such as the
  [June 6 concert service](https://ridelbt.com/long-beach-transit-to-provide-special-aqualink-service-for-fm-bank-amphitheater-grand-opening-on-june-6/).
* Queen Mary has an advertised departure. This model allows 114 seconds
  alongside first. The 15 minutes before the initial departure and three
  minutes after the final arrival represent boarding and unloading. Small
  groups wear the same colours at both ends of each leg. Their numbers,
  fittings, exact movements, turns and pause lengths are illustrative.
  No individual records or observations are stored here.
* The [builder](https://www.vigormarine.com/projects/75-passenger-aluminum-ferry)
  gives an overall length of 19.78 m and a beam of 7.32 m. Each vessel
  uses that envelope. The upper helm, windows, yellow canopy, red stems
  and deck fittings interpret historical photographs. Paint is an
  approximation and the duty blocks have no assigned vessel identities.
  The cabin and doorway stay visible after sunset. Navigation lights
  follow the viewing sectors of the shared harbor renderer. Propeller
  wash fades out before the slow reversing maneuvers.

## Survey and clearance

© [OpenStreetMap contributors, ODbL 1.0](https://www.openstreetmap.org/copyright).
The [mapped circuit](https://www.openstreetmap.org/way/1286645479),
[Aquarium](https://www.openstreetmap.org/way/200067613) and
[Queen Mary](https://www.openstreetmap.org/way/439654480) floats were
checked at December 30, 2026, 01:50:36 UTC. The [Alamitos float](https://www.openstreetmap.org/way/251526925)
and harbor water use the [port survey](../../tools/terrain/harbor.osmql)
at 02:14:05 UTC that day. Tide is sampled independently at each hull
and landing, using the same observation checks and fallback as AquaBus.

The two GTFS lines share a broad offshore arc and cut across about
112–119 m of mapped obstacles near the stops. The simulation follows the
separate outward and return lanes of the mapped circuit offshore, with
local turns fitted to the fairways and berth faces. In open water this
places the boat up to 881 m from the GTFS line. Quarter-second samples
of the modeled westbound and eastbound legs had median offsets of 7.8
and 5.5 m from the OSM circuit. The largest offset, 94.3 m, was on
departure from Queen Mary. The full modeled circuit is about 18.53 km.

The last 280 m east of the main harbor mask use existing LA water.
The test-only inner water ring there comes from the same harbor mask
builder with the east clip extended to E 11650 m. Intersect the water
with E 11050–11400, N −35000 to −34014, select the component at
(11350, −34100), inset 0.75 m, simplify at 1 m and snap to 0.5 m.
The resulting polygon stays entirely inside the surveyed water.
Shared Blood draws the ramp and boat before the printable ASCII pass.

## Verification on December 30, 2026

With AquaBus present, run
`blood test --release --guard -k "Port traffic AquaLink"` for four checks. All 238
selected harbor, traffic, coast, airport, weather and LA rendering checks
passed together, followed by 242/242 on the integrated e4ac3f9d source.

* Schedule checks include the substitutions, a millisecond on either
  side of every handoff, occupancy windows and both vessel duty blocks.
  Water checks use the quantized harbor and landing rings. Independent
  quarter-second samples also placed each entire hull inside the original
  survey. The fastest sample was 10.73 m/s.
* Half-second samples of a full Friday gave at least 7.9 m between
  the oriented hull rectangles of AquaLink and AquaBus and 21.6 m
  between the two AquaLinks. A separate one-second comparison against
  the modeled public fleet over Friday, Saturday and Sunday found at
  least 81.4 m between the bounding circles. Those are simulation checks,
  with no navigational use.
* The native paired renders used the same public survey with 2 m ground
  detail. The table compares whole ASCII frames at zoom 32. Bright is
  the share of pixels at luma 220 or higher. Saturated means channel span
  at least 100. Both columns show the new frame. The control omits AquaLink.

| June 19 scene | Mean luma before → after | Standard deviation | Bright | Saturated |
| --- | --- | --- | --- | --- |
| First boarding | 99.89 → 101.41 | 40.94 → 42.68 | 3.69% | 0.83% |
| Open water by day | 81.81 → 84.21 | 24.11 → 28.09 | 0.32% | 0.82% |
| Shared float at 3 pm | 105.78 → 106.48 | 37.09 → 37.92 | 1.74% | 1.08% |
| Dock 4 at dusk | 24.95 → 25.57 | 10.04 → 11.50 | 0.002% | 0.002% |
| Open water at night | 11.99 → 13.42 | 2.07 → 8.06 | 0.003% | 0% |

The daytime open-water crop centered on the vessel averaged 99.1 versus
84.8 to the west. The painted canopy accounts for the saturated area.
At night the two means were 25.4 and 13.6. The unlit roof was darkened
after inspection, leaving warm glazing and small running lights.
The open-water mean changed by 0.17 or less at zoom 8.3 and 0.01 or
less at 1.4. Six zoom reversals through 1.4, 8.3 and 32 matched the
initial frames exactly. Three held frames repeated, changed in motion
and matched again after a rewind. The Long Beach, Catalina, Pier E and
Belmont Wings gallery cameras retained their reference pixels.

Over 120 moving-camera samples per case, the new layer alone averaged
0.40–0.66 ms at zoom 32, 0.06–0.11 ms at 8.3 and 0.008–0.016 ms at 1.4
on the test Mac. These are render costs. Live presentation and different
hardware require separate measurement.

Next, recheck the timetable discrepancy and replace the summer dates
only when the operator publishes the next calendar. Keep any measured
passenger counts or future AIS inputs local and anonymous.
