# Harry Reid International Airport

## What moves

The extended map shows KLAS at its registered scale. **Amber tails** mark the offline model. Four aircraft take turns landing on 26R, taxiing to the D gates, holding at the stand, pushing back and leaving again. The model also places parked planes at selected stands. It schedules fewer turns early in the morning. Flight assignments, speeds, taxi choices, occupancy and timing are simulated.

**Cyan tails** mark reported aircraft on the airport view. Live mode uses a short playback buffer to interpolate positions. No simulated plane fills a feed gap. On startup the runway can be empty until two usable observations bracket the display time. Stale tracks fade out. No callsigns, registrations or raw reports go into city history.

This is an illustrative desktop scene. It cannot establish current runway use, air traffic clearances or flight status.

## Sources

- Airport ground geometry and the simplified coordinates in the model come from [© OpenStreetMap contributors](https://www.openstreetmap.org/copyright), via the [Geofabrik Nevada extract](https://download.geofabrik.de/north-america/us/nevada.html) dated December 26, 2026. The derived coordinates are available under [ODbL 1.0](https://opendatacommons.org/licenses/odbl/1-0/). The extract, raster and rendered frames stay local.
- A linear slope between the 08L and 26R threshold elevations in the [FAA Nevada AIP, KLAS AD 2.12](https://www.faa.gov/air_traffic/publications/atpubs/aip_html/part3_ad_2.0_nevada.html) approximates ground elevation for display. The drawing compresses altitude.
- [adsb.fi](https://adsb.fi/) provides optional live positions for personal, noncommercial use under its [terms](https://github.com/adsbfi/opendata#terms). The [readsb field definitions](https://github.com/wiedehopf/readsb/blob/dev/README-json.md) distinguish surface reports, true heading, track and the age of a position.

## Verification

Run `blood test --release -k KLAS` without artwork or a network connection. The suite checks six location anchors, 88,356 samples across four gate turns, separation of simultaneous turns, mixed airborne and ground reports, stale data, camera clipping and removal of old pixels.

For a repeatable visual inspection, use the offline airport camera at screen offset (4000, 720). The first turn starts at noon in Las Vegas on December 26, 2026, Unix time `1798315200000` ms.

| Seconds after noon | Expected action |
| --- | --- |
| 3 | Approach from the right |
| 11 | Touchdown |
| 67 | Turn off the runway |
| 156 | Enter the apron |
| 220 | At D41 |
| 1,690 | Pushback |
| 2,140 | Takeoff roll |
| 2,180 | Climb |

## Progress and next steps

The offline path, gate clearance and stale-frame restoration passed on Apple silicon. A separate four-packet check against adsb.fi reached 12 interpolated tracks, including seven surface aircraft. Counts vary with receiver coverage. The demonstration covers one runway and four stands. The next extension should add a second runway flow and check crossing movements against the first one.
