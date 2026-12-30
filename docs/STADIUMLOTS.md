# Allegiant Stadium arrivals

| [Game day](https://xberenguer.github.io/mini-world-blood/#view=1798405500000,1360,1060) | [Concert](https://xberenguer.github.io/mini-world-blood/#view=1823141400000,1360,1060) |
| :---: | :---: |
| <a href="https://xberenguer.github.io/mini-world-blood/#view=1798405500000,1360,1060"><img src="https://xberenguer.github.io/mini-world-blood/gallery/gameday.webp?v=vegas1" alt="Stadium lots and the active plaza before a game." width="332"></a> | <a href="https://xberenguer.github.io/mini-world-blood/#view=1823141400000,1360,1060"><img src="https://xberenguer.github.io/mini-world-blood/gallery/concert.webp?v=vegas1" alt="The same parking areas during the concert replay." width="332"></a> |

At the South stop, look on both sides of the bowl and south of the field. The early rows of parked cars fill gradually. Groups on the walkways turn back after the event. In the southeast corner, longer blue and silver marks show the coach arrivals. All activity is a deterministic illustration of a [dated local fixture](LANDMARKS.md#stadium-calendar). There are no occupancy sensors, passenger records or live vehicle traces in this layer.

## What to look for

These readings count simulated **general parking markers** on December 27, 2026. Each marker stands for a small cluster. The table excludes the guest drop-off areas, coaches, pregame stands and background vehicles in the map bake. Times are Pacific and use the [NFL gamebook](https://static.www.nfl.com/image/upload/v1798416435/gamecenter/ac9e442c-4feb-11f1-abca-2c54536568a9.pdf#page=1) for the 175-minute duration and 62,235 paid attendance. Occupancy is modeled.

| Time | Scene | Occupied markers |
| --- | --- | ---: |
| 09:00 | Lots open | 0 |
| 11:05 | Doors open | 94 |
| 12:05 | Peak inbound demand | 225 |
| 13:05 | Kickoff | 316 |
| 14:35 | During play | 316 |
| 16:22 | Peak outbound demand | 233 |
| 16:55 | Last few cars | 4 |
| 17:00 | Event parking cleared | 0 |

[Allegiant’s parking guidance](https://www.allegiantstadium.com/planyourvisit/directions-parking) calls for clearing the lots within an hour of the end. The overlay fades out by then. [Regional demand](LANDMARKS.md#stadium-calendar) can persist longer. On quiet dates the underlying terrain is untouched, including any parked cars baked into it.

## Location and scale

The [2026 venue map](https://www.allegiantstadium.com/official-parking-map-pdf) identifies lots and gates. The [55 short rows](../src/stadiumlotrows.blood) use the [same ground registration](../src/mapdata.blood) as the terrain and follow aisle directions within 12 polygons. Geometry comes from the December 26, 2026 [Nevada extract](https://download.geofabrik.de/north-america/us/nevada.html), © [OpenStreetMap contributors](https://www.openstreetmap.org/copyright), [ODbL 1.0](https://opendatacommons.org/licenses/odbl/1-0/). The individual visible spaces are approximations.

| Area | OpenStreetMap ways |
| --- | --- |
| A, B, C | [894175488](https://www.openstreetmap.org/way/894175488), [894175483](https://www.openstreetmap.org/way/894175483), [894175484](https://www.openstreetmap.org/way/894175484) |
| E, F, G, H, J | [894175491](https://www.openstreetmap.org/way/894175491), [894175495](https://www.openstreetmap.org/way/894175495), [894175497](https://www.openstreetmap.org/way/894175497), [894175496](https://www.openstreetmap.org/way/894175496), [894175498](https://www.openstreetmap.org/way/894175498) |
| N west and east | [894175485](https://www.openstreetmap.org/way/894175485), [1245756804](https://www.openstreetmap.org/way/1245756804) |
| S, W | [894175499](https://www.openstreetmap.org/way/894175499), [894175482](https://www.openstreetmap.org/way/894175482) |

The roof obscures part of [D](https://www.openstreetmap.org/way/894175487), which the overlay leaves alone. The [walking traces](../src/stadiumlotwalk.blood) list the source way for each of 12 visible stretches. These are short, simplified sections of pedestrian paths, including the [Gate 11 approach](https://www.openstreetmap.org/way/1246760792) and the [median between the rows](https://www.openstreetmap.org/way/1215845771). They end before the road crossings, screens and Hacienda bridge. Transit times use approximately 1.4 metres per second after inverting the ground registration.

## Model assumptions

- A date and position give each group its own arrival, paint and departure. About 24% of expected cars arrive between lot opening and doors, reduced to 7% at concerts. Most other arrivals cluster around the last hour before the start. The peak fill target is 96%, scaled by the paid share of 65,000 seats on historical game replays. About 7% of groups leave around the finish. The remainder depart across the next hour. These distributions, light levels and group sizes are estimates.
- Six positions near Gate 2 in B represent accessible drop-offs. Twenty-seven on the Dean Martin side of N represent rideshare. Short waits turn over within three- to six-minute cycles as demand changes. The [team’s pregame map](https://static.clubs.nfl.com/image/upload/v1664233795/raiders/cfnrf3ujdv6pultareju.pdf) puts the [pregame area](https://www.raiders.com/promotions/modelo-tailgate-zone) at the west end of N. Fifteen positions there show small stands for Raiders games. The model applies the 09:05–12:20 example to other kickoffs as a four-hour lead and a 45-minute cutoff.
- [RTC Game Day Express](https://www.rtcsnv.com/transit/services/game-day-express/las-vegas-raiders/) serves the regular-season Raiders dates at Dean Martin Drive by Gate 11. The model groups its six routes into three coach marks just inside H to keep traffic visible. The [venue schedule](https://www.allegiantstadium.com/planyourvisit/directions-parking) starts departures 30 minutes before gates, usually at half-hour intervals and hourly for Aliante and Sam’s Town. Each origin has a final departure an hour before kickoff. Returns begin around 30 minutes after the game. Simulated trips take 21, 25 or 29 minutes and pause nine minutes at arrival. No coach service is inferred for other fixtures.

## January 25, 2027

The [College Football Playoff](https://collegefootballplayoff.com/sports/2019/9/28/champ-tailgate) lists a ticketed tailgate with concessions in A, B and C from 10:00 Pacific. Its [campus schedule](https://collegefootballplayoff.com/sports/2019/9/28/championship-campus) agrees. The [tourism guide](https://www.visitlasvegas.com/cfp2027/) instead says four hours before kickoff. This model follows the organizer. [Allegiant](https://www.allegiantstadium.com/events/detail/2027-college-football-playoff-national-championship) lists lots at 10:00, doors at 13:30 and kickoff at 16:30.

The existing stand marks replace 13 illustrative parking clusters for this fixture only. Their positions, number and ten-minute fades after opening and before kickoff are estimates. No closing time or booth plan is published in those listings. The model keeps all six accessible drop-off positions and adds no attendance, road restrictions or second game. Compare `1800912600000` with `1800923400000` at South pan `1360 1060`.

## Integration and checks

Call `stadium_lots(mut view,pan,clock.now,clock.phase,t,mut marks)` after the clean terrain and before the landmarks, screens, roads and aircraft. The selected epoch determines every occupancy and intensity. The motion clock moves only the walkers. There is no per-frame allocation, persistent state, network access or host dependency in [the layer](../src/stadiumlots.blood).

Run `blood test --release --guard -k 'Stadium lot'` for [eight focused tests](../src/stadiumlottests.blood). They cover opening times, late shows, gradual fill and clearance, short stays, coaches, restart, phase changes, clipping, geometry and cleanup at the far-camera boundary. A private macOS integration check used Blood 0.0.22, `84db602`, a local map and an empty timetable. Updating the two independent I-15 reference draws to include the layer gave 438 passing tests. The isolated branch had 432 passing native tests, 415 portable tests and both matching proof hashes via `python3 tools/vegas_check.py`.

A local survey bake checked all four terrain subsamples under each marker. At whole steps, all 1,587 possible vehicle, stand and coach samples cleared the visible road mask, including parking aisles. Half steps blend neighboring samples even at internal aisle edges. All four pan parities cleared public roads, buildings, screens and the bridge for both vehicles and pedestrians. The route check sampled 1,001 positions along each walking segment and replayed 1,201 animation phases per parity. The checks used local survey masks, which stay outside Git.

Two additional 4,096-frame sweeps covered eight fixtures with 128 instants and four camera parities each. Both the older map and a fresh map with the registered I-15 continuation showed zero overlap between the 6,230,011 changing lot samples and the combined landmark, marquee, arena and moving road layers.

An earlier benchmark used the pregame estimate of 185 minutes and full demand. At pan (1360, 1060), comparing the same scene with the call enabled and disabled changed 625 ASCII cells during arrivals at 12:03, 609 at kickoff and 605 at 16:32. Every changed cell covered a changed source sample. A quiet-day frame and a cleared late concert frame were byte-identical. Isolated process CPU over 1,000 calls per case averaged roughly 13–19 µs for those three active scenes, 31–36 µs at the half-step camera (1361, 1061) and under 1 µs on the quiet day. These figures measure the lot pass only.

When updating the venue calendar, check Raiders service dates and lot assignments again. Recheck the road, roof and sign masks whenever the map registration or visible geometry changes.
