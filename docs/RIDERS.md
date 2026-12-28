# Waiting for the Deuce

Watch the little figures at the curb move toward the front door as the Deuce stops.

<a href="https://xberenguer.github.io/mini-world-blood/#view=1798358337500,0,0"><picture><source media="(prefers-reduced-motion: reduce)" srcset="https://xberenguer.github.io/mini-world-blood/gallery/deuce-paris.webp?v=vegas1"><img src="https://xberenguer.github.io/mini-world-blood/gallery/deuce-paris.gif?v=vegas1" alt="Passengers board a double-decker beside the Paris stop on Las Vegas Boulevard." width="650"></picture></a>

[Open the Paris stop](https://xberenguer.github.io/mini-world-blood/#view=1798358337500,0,0) · The bus reaches the curb at 11:59 p.m. on December 26.

The shared window renderer adds a few riders at two visible stops when a [compatible local timetable](../DATA.md#transit) is present. Look along Las Vegas Boulevard on the Paris side of the Bellagio lake or southbound at Park MGM. The fixed artwork proofs keep their original layer order. Passengers are part of the moving foreground.

## Stops and evidence

The [August 2026 RTC Deuce guide, page 2](https://rtcws.rtcsnv.com/routepdf/deuce.pdf#page=2) specifies front-door boarding in both directions. The [RTC riding guide, page 11](https://assets.rtcsnv.com/wp-content/uploads/sites/2/2022/08/03092658/RideOn-Information-Packet2022_FINAL.pdf#page=11) advises arriving a few minutes early and leaving by the rear door when possible. The [manufacturer](https://www.alexander-dennis.com/alexander-dennis-opens-las-vegas-manufacturing-facility-and-delivers-local-enviro500-double-deckers-to-rtc/) gives 12.9 m as the length of its recent RTC Enviro500 buses.

| Boarding stop | RTC latitude, longitude | Coach center on City 1 | Pedestrian access |
| --- | --- | --- | --- |
| Northbound Paris, 1332 | 36.112511, −115.172729 | 856.27, 529.01 | [East sidewalk](https://www.openstreetmap.org/way/160589657) |
| Southbound Park MGM, 1378 | 36.104699, −115.173275 | 1085.73, 710.08 | [Platform](https://www.openstreetmap.org/way/1437033259), [steps](https://www.openstreetmap.org/way/1421481086) and [west sidewalk](https://www.openstreetmap.org/way/297129751) |

Stop IDs, locations and service times come from [RTC GTFS](https://www.rtcsnv.com/ways-to-travel/transit-services/for-developers/), release `August 2026_20261103`, route 4778, shapes 15247 and 15249. Sidewalk checks use the December 26, 2026 [Nevada survey](https://download.geofabrik.de/north-america/us/nevada.html), © [OpenStreetMap contributors](https://www.openstreetmap.org/copyright) under [ODbL](https://opendatacommons.org/licenses/odbl/1-0/). The [Paris stop marker](https://www.openstreetmap.org/node/1688891876) lies roughly 57 m from RTC's location. The mapped sidewalk passes within 3 m of RTC's point. At Park MGM the platform passes within 4 m.

On this illustrated plate the coach stations already follow `coach_stop_y`. The wider map's affine projection would put those two stop points about 33 and 24 source samples from the drawn buses. The pedestrians therefore follow each bus's existing lane tangent on its right-hand curb. The schematic nine-sample vehicle is enlarged. Estimated door positions are 3.2 samples ahead of center and 1.6 behind. The walk extends a short distance along the surveyed sidewalk direction and fades before the next building. At other stops the art can hide a coach, including at Polo Towers and Bellagio. This pass leaves those areas alone.

## Behavior

The bus supplies the current stop, actual planned dwell, next served stop and arrival time. A skipped stop gets no queue from that trip. An approaching coach can attract riders during its preceding leg. The first arrival aims for 145–175 seconds before boarding, limited by the length of that leg. Later arrivals follow at intervals. When coaches bunch, one queue serves the first arrival. Riders wait through red lights and stand clear of the exit.

Only a stationary coach at the registered berth admits riders. If a prediction moves ahead of the visible bus, boarding begins when the coach reaches the curb. The departure stays fixed. A rider who cannot finish before a short hold ends waits briefly and walks away. People leaving at the rear continue along the sidewalk after departure. Time searches use the bus clock, and the two sets of walkers blend with their respective coaches as a hold ends.

Party size, walking speed, the queue and fare pauses are modeled. The visible sample ranges from zero to three boarding and zero to two exiting, with higher demand from 17:00 through 00:59 Pacific. These are illustrative silhouettes. There are no passenger counts, identities or saved rider state. Follow-up work could use published stop-level counts to tune these weights.

## Replay

Run `blood test --release`, then `--rtc-check`, `--ride-check` and `--pan-check` from a private working directory with the optional inputs. [The tests](../src/ridertests.blood) exercise delay, skipped stops, late-night service, line spacing, short stops, a repeated estimate, time release and foreground restoration. Two examples on the Saturday, December 26, 2026 service day are useful for visual review.

| Local arrival | Trip | Stop | Modeled dwell |
| --- | ---: | --- | ---: |
| Saturday 23:59:00 | 358044751 | Paris | 12.724 s |
| Sunday 00:07:41 | 358044880 | Park MGM | 13.992 s |

Compare 10 seconds before arrival, 2.4 seconds and 8 seconds into the stop, then 19 seconds after arrival. At the last instant departing visitors are walking away and the bus has pulled out.

## Verification on December 27

On the branch including main through `2137a20`, the release suites passed 504 macOS, 501 Linux and 484 portable tests. The native builds agreed on all 26 fixed scenes. With the private RTC schedule, both replayed 92,955 trips and 1,022,562 crossing scenarios. Of these, 1,021,286 initiated a trace and 1,276 fell within a closure or fade. The crossing checks found no lost coaches, reverse motion, departures from the expected path or entries on red.

A separate stop-level replay covered 906 frames and compared 102 against fresh redraws. Among 768 alternating pairs the median extra work was about 2.4 microseconds per frame. This measures the two small foreground groups on the development machine, without network or presentation cost.

## New Year’s Eve detour

The [RTC notice](https://www.rtcsnv.com/ways-to-travel/new-years-eve-transit-detours/) schedules the Strip detour from 17:00 Pacific on December 31, 2026 to 02:00 on January 1. The model uses the advertised end. Actual reopening depends on street conditions. The selected calendar time gates the usual Strip coaches and platform riders even while accelerating the clock or blending out the previous frame. No replacement stops or diversions are drawn without route geometry.
