# Las Vegas data

The [neighborhood route preparation](tools/neighborhood/README.md) and
[housing estimates](tools/neighborhood/HOUSING.md) cover the optional
desktop residential trips. Road geometry and restrictions are © OpenStreetMap
contributors, [ODbL 1.0](https://www.openstreetmap.org/copyright). No personal
addresses, license plates, phone tracks or observed household trips are
included. The [night survey](docs/CITYNIGHT.md) also covers the four
overlaps at the original Strip boundary.

<a href="https://xberenguer.github.io/mini-world-blood/#view=1798315267000,4000,500"><img src="https://xberenguer.github.io/mini-world-blood/gallery/airfield.webp?v=vegas1" alt="Airside aprons and taxiways around the terminal buildings." width="612"></a>

[Inspect the airport](https://xberenguer.github.io/mini-world-blood/#view=1798315267000,4000,500) · This fixed view uses the illustrated airport survey and the local flight model.

## What is real

This is a stylized view of Las Vegas. The time, geometry and schedules come from different sources and dates. A simulated detail can appear beside an observation.

| What you see | Basis | Limit |
| --- | --- | --- |
| Local time and daylight | Pacific calendar, solar calculation and [weather observations](docs/world/WEATHER.md) | Colors, shadows and effects are visual approximations |
| City blocks and pavement | [Las Vegas City 1](https://themini.world/wallpapers/#las_vegas) by Marcelo Eduardo Oliveira, map data © Google, and a [dated OpenStreetMap survey](MAP.md) | The artwork and current construction can differ |
| Air traffic | [adsb.fi](https://adsb.fi/) in live mode | 18-second delay, subject to coverage. [Amber aircraft](docs/AIRPORT.md) follow simulated gate turns and runway assignments |
| Deuce buses | RTC schedule and optional trip predictions | Interpolated positions between stops |
| Venetian gondolas | [Outdoor ride hours, lagoon and footbridge](docs/GONDOLAS.md) | The route, departures, passengers and weather response are simulated |
| Show and game times | [Rio listings](docs/VENUE.md) and [arena calendar](docs/ARENA.md) | Dates expire. End times, groups, parking and routes are modeled |
| New Year 2026–27 | [Nine announced Strip rooftops and a separate Plaza launch](docs/NEWYEAR.md) | Effects, spectators and the downtown duration are illustrated |
| Southern traffic | [Road geometry, NDOT counts and hourly profiles](docs/SOUTHROADS.md) | Individual cars, queues and signal colors are simulated |
| North Strip and Fremont | [OpenStreetMap and VIIRS](docs/NORTH.md), [venue hours and paths](docs/NORTHWALK.md) | Crowd sizes, light patterns and crossing phases are simulated |
| Downtown traffic | [Nevada DOT counts and the Fremont closure notice](docs/NORTHROADS.md) | Cars, queues, signal phases, turns and the extra Plaza hold are simulated |
| Digital signs | [Lighting and display references](docs/STRIP-LIGHTS.md) | Sampled color, estimated brightness and local order. No live ad feed |

No attendance, individual movement, private address or parking account is needed. The [weather archive](docs/world/WEATHER.md) and a few [traffic counts](docs/RUSSELLFLOW.md) cover selected historical intervals. An event time may be recorded even when individual movements are simulated.

## Transit

[Pedestrians at Paris and Park MGM](docs/RIDERS.md) follow the coach's stopping time. RTC supplies the stop location and schedule. The program generates individual riders and their paths. It does not collect passenger counts or device locations.

The Deuce uses [RTC Southern Nevada](https://www.rtcsnv.com/ways-to-travel/transit-services/for-developers/) stop times and route geometry. The optional timetable importer uses Python 3 and the standard library. It expects the **August 2026_20261103** release of [google_transit.zip](https://developer.rtcsnv.com/transitData/google_transit.zip).

```sh
python3 tools/make_deuce.py google_transit.zip
./projector --rtc-check
./projector --ride-check
```

The importer verifies the archive and the generated `deuce.json` against known hashes. RTC replaces the ZIP periodically. If it changes, the city still runs without a timetable. Check the new route, shape and stop IDs before updating the importer.

## Live inputs

On macOS and Linux, `--city-weather` can fetch [NOAA airport weather](https://aviationweather.gov/data/api/) for KLAS, KHND, KVGT, KLSV and KBVU, [RTC trip updates](https://hub-rtcsnv.opendata.arcgis.com/pages/gtfs) and aircraft near Las Vegas from [adsb.fi](https://adsb.fi/). Flight data is for personal, noncommercial use under [adsb.fi’s terms](https://github.com/adsbfi/opendata#terms). Bus locations between stops are estimates. Shifted time omits current observations. [Airport movements](docs/AIRPORT.md) use an 18-second buffer. Reports can be late, partial or absent.

The live desktop modes also [read regional rain and cloud observations](docs/VEGASWEATHER.md#compare-live-and-historical-noaa-readings) from NOAA when the local archive has no matching grid. The archive host receives the requested time and IP address. Moving the camera does not send coordinates. Use `--noaa-check now` to test this source alone.

On macOS, `--desktop-live` starts live feeds with a stationary camera. The tour is opt-in. `--city`, `--desktop` and `--desktop-tour` start offline. Use **LV** in desktop mode to switch sources. Requests use fixed Las Vegas locations. The [Mac transport notes](docs/OBSERVATIONS.md) describe limits, storage and source credits. The platform hosts handle HTTPS. Shared Blood code parses and renders the observations.

Aircraft shape uses the reported [type](docs/jettypes.md) or a size estimate. One session may reuse confirmed dimensions for up to 30 minutes. The operator and a small set of dated commercial registrations can indicate [paint colors](docs/airpaint.md). Received registration strings and callsigns never enter playback or persistent storage. The feed does not report the current paint. The Mac **LV** menu and both hosts’ `--data-check` show aggregate regional coverage. Scheduled aircraft separately use compatible [stand and fleet estimates](docs/airpaint.md#simulated-arrivals-and-stays). They cannot receive a special paint assignment.

Run `./projector --data-check` once with an internet connection and a current timetable to check the three inputs without a display. Stop other live copies first to avoid duplicate requests. Compare aggregate freshness and matching trip counts. A zero in-view count can be accurate between flights or buses.

## Local simulation

* [NDOT TRINA](https://gis.dot.nv.gov/agsphs/rest/services/TRINA_Stations/FeatureServer/0) hourly counts inform traffic demand. [RTC FAST](https://challenger.nvfast.org/SPM/) observations inform representative signal cycles. Neither reports the current traffic light color.
* [Bellagio’s schedule](https://bellagio.mgmresorts.com/en/entertainment/fountains-of-bellagio.html) sets show times. Jet patterns and building displays are local animations.
* [District lighting](src/districts.blood) uses [VIIRS Nighttime Lights](https://eogdata.mines.edu/products/vnl/) data produced by the Earth Observation Group, Payne Institute for Public Policy, Colorado School of Mines. The grid combines five monthly composites from 2025 via [Esri](https://di-lawimagery1.img.arcgis.com/arcgis/rest/services/NighttimeLightsMDNB/ImageServer), taking rounded, capped medians. [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/) · [Elvidge et al., 2017](https://doi.org/10.1080/01431161.2017.1342050).

## Event checks

With the extended map, `--event-check` writes eleven 2560 × 1664 frames and prints the number of local cars with and without the arena demand at the same instant. The counts exclude I-15 so they are comparable with or without the optional freeway survey. All times are Pacific. No timetable, saved history, input feed or active display is required.

| File | Date and time | What to inspect |
| --- | --- | --- |
| `event-rio.ppm` | January 2, 2027 at 18:55 | Theatre arrivals in the Rio lot |
| `event-lounge.ppm` | January 1 at 01:09 | Departures from the previous night's party |
| `event-arrival.ppm` | January 2 at 18:15 | Arena access, road buildup and cab arrivals |
| `event-exit.ppm` | January 2 at 21:55 | Return walks, pickup traffic and exit queues |
| `event-quiet.ppm` | January 3 at 18:15 | No extra demand from either venue |
| `stadium-arrival.ppm` | December 27, 2026 at 12:03 | Inbound traffic, pregame stands and growing crowds |
| `stadium-kickoff.ppm` | December 27 at 13:05 | Full rows, bright roof and gates |
| `stadium-exit.ppm` | December 27 at 16:32 | Return walks and peak outbound pressure |
| `stadium-cleared.ppm` | December 27 at 17:10 | Empty event markers with lingering road demand |
| `stadium-concert.ppm` | October 9, 2027 at 21:10 | Concert wash over the roof, evening beam and parked cars |
| `stadium-quiet.ppm` | October 10 at 21:10 | Same clock without concert lights or arrivals |

The stadium log reports the number of terrain samples touched by [parking, pickups, coaches and pedestrians](docs/STADIUMLOTS.md). One marker can represent many visitors. Arrival and departure pressure run from zero to 256. The [calendar](docs/LANDMARKS.md) distinguishes actual game durations and attendance from estimates.

## Offline checks

After preparing the map, `--city-check` exercises the scene, `--motion-check` checks animation seams and `--pan-check` measures camera updates. These modes run without a desktop layer.

A normal checkout keeps history in memory. For persistent history on Linux, [history.blood](src/history.blood) expects a dedicated release directory with a matching marker in `../../State`. Only one process can hold the write lock.
