# Walking from SAHARA to East Fremont

<a href="https://xberenguer.github.io/mini-world-blood/#view=1798437611652,-1540,-3212"><img src="https://xberenguer.github.io/mini-world-blood/gallery/downtown.webp?v=vegas1" alt="The Fremont canopy and surrounding blocks in the northern survey." width="664"></a>

[Find the Fremont crossings](https://xberenguer.github.io/mini-world-blood/#view=1798437611652,-1540,-3212) · Use the long band of color to orient yourself at the downtown end of the walk.

Prepare [the north map](NORTH.md) first. Try `north_pan(-731,-1825)` for the STRAT and `north_pan(-1540,-3212)` for Fremont Street. Compare Sunday 27 December 2026 at 04:00, sunset, 21:56, 22:03 and 22:09 Las Vegas time. Watch for pairs waiting at the curb, people stopping for photos and small groups forming between the canopy supports.

On the [Market in the Alley dates](ALLEY.md), try camera **-1128 -2188** for shoppers and stalls in the Arts District. Return at 5 p.m. on April 18, 2027 for the chalk drawing left after packout.

## Routes and crossings

The [route table](../src/northwalkroutes.blood) follows 40 selected stretches of paths and sidewalks, 6,559.3 m in total. Their lengths include connecting legs and hidden parts. A separate [137 m branch](GATEWAY.md#the-west-sidewalk) follows the west sidewalk from the Bob Stupak crossing toward the Gateway Arches. The paths are separate samples of street life. A single visitor does not walk the entire distance. The [SAHARA site plan](https://cdn.saharalasvegas.com/wp-content/uploads/2025/08/20250813-Property-Map.pdf) helps distinguish its boulevard frontage from the indoor route to the monorail. Downtown paths pass the Arts Factory, Circa, Golden Gate, Four Queens, El Cortez and Container Park.

Map data © [OpenStreetMap contributors](https://www.openstreetmap.org/copyright), [ODbL 1.0](https://opendatacommons.org/licenses/odbl/1-0/), [Nevada extract](https://download.geofabrik.de/north-america/us/nevada.html) of 26 December 2026. The way IDs beside each path identify the source geometry. Each triple holds cumulative horizontal travel in decimeters and projected x and y in tenths of a source sample. This preserves ground speed through foreshortening. Short paths use simplified bends. Two sidewalk traces have a 0.2 sample registration adjustment near walls. A building hides part of the southwest approach at Fremont.

The [city's 2008 Scenic Byway Plan, page 38](https://files.lasvegasnevada.gov/planning/Scenic-Byway-Plan.pdf#page=38) recorded 780 crossings at Sahara and 680 at Fremont in a peak evening hour, counting all legs. Those historical totals informed the choice of active intersections. The [RTC describes the pedestrian scramble](https://www.rtcsnv.com/news/revitalizing-las-vegas-boulevard-a-transformation-funded-by-fuel-revenue-indexing/) at Fremont and Las Vegas Boulevard. The simulation alternates its two diagonals.

| Signal ID on Las Vegas Blvd | Mapped crossing | Length | Clock offset |
| --- | --- | ---: | ---: |
| 0 | [Sahara](https://www.openstreetmap.org/way/396443742) | 32.1 m | 0 s |
| 1 | [Bob Stupak](https://www.openstreetmap.org/way/1433952352) | 27.6 m | 31 s |
| 2 | [Fremont SW–NE](https://www.openstreetmap.org/way/1415667522) | 27.4 m | 64 s |
| 2 | [Fremont NW–SE](https://www.openstreetmap.org/way/1415667523) | 27.9 m | 64 s |

`north_walk_phase(id,phase)` returns elapsed milliseconds in a modeled 96-second cycle. Reserve the first 31 seconds for people and the next five for clearance. Vehicle through movement can start at 36 s, amber at 83 s and all-red at 87 s. These are invented settings for the shared motion clock. People walk at 1.13–1.46 m/s on sidewalks and 1.28–1.50 m/s on crossings. The [FHWA walking speed study](https://safety.fhwa.dot.gov/ped_bike/docs/00674.pdf#page=6) gives context for these choices. This limited sample omits some slower walkers. Pairs queue 3.1 m apart, start within 1.45 seconds of the walk signal and clear the broadest leg by 30 seconds.

Photographers occasionally hold for 6.8–16 seconds on the [hotel approach](https://www.openstreetmap.org/way/1517444867) near the [Gateway Arches](https://www.reviewjournal.com/?p=2740931) or opposite [the Mantis](https://www.openstreetmap.org/node/4728579498) on [East Fremont](https://www.openstreetmap.org/way/1486511274). Both positions are estimated sidewalk viewpoints. Companions stop and resume together.

## Cycling by Westgate

[Joe W. Brown Drive](https://www.openstreetmap.org/way/1450447755) has an asphalt bike lane on a lit two-way road east of the hotel. The [bike model](../src/browncycles.blood) uses 166 m of its surveyed centerline between the service access points. The two tire tracks are offset to the right within the painted street. Lane width, travel speed and rider counts are estimates. Geometry © [OpenStreetMap contributors](https://www.openstreetmap.org/copyright).

A rider returns on the other side of the street with the same jersey. Each trip is clocked independently of refresh rate. Look at camera (−731,−1825) near 1798387416128 ms UTC in daylight, or 1798423227206 ms after sunset. The latter return passes at 1798424758246 ms.

## Local time and attendance

The selected Pacific time drives attendance. The motion clock drives gait and signals, allowing fast time changes without racing across the street. Group counts, walking speeds, fades, pauses, arrival times and weekend demand are simulated. The system uses no visitor tracking or live crowd reports.

* [The Canopy](https://fremontstreetexperience.com/the-canopy/) lists hourly shows from 18:00 through 02:00. `canopy_age(ms,t)` uses seven minutes as a representative duration. It returns 0 through 419,999 ms during a show and −1 otherwise. The spring clock change skips 02:00. The model uses only the first 01:00 in autumn. Eleven visible viewing positions fill and empty in stages between mapped supports and hotels, leaving Casino Center clear.
* [The December 31, 2026 program](https://fremontstreetexperience.com/calendar/event/free-live-entertainment-12-31-26/) lists four stages. [Gates open at 19:00](https://fremontstreetexperience.com/countdown-under-the-canopy/). Model continuous spectators until an estimated 01:00 on January 1, then resume ordinary viewing for the 02:00 show. The stage gathering is a one-time attendance override. The hourly light cue is independent.
* [Downtown Container Park](https://downtowncontainerpark.com/) lists retail hours from 11:30 to 20:00 Monday–Thursday, 11:00 to 21:00 Friday–Saturday and 11:00 to 20:00 Sunday. The weather-dependent Mantis program usually runs from sunset to 22:00 Wednesday, Thursday and Sunday and to 01:00 Friday and Saturday. Visitors taper before and after those hours. Weather cancellations are unknown.
* Watch the [Mantis and its fire display](MANTIS.md) at the 7th Street photo stop. The display and the crowd share a calendar. The bursts are simulated.
* Apply the published [17:00 Christmas Eve closure](https://downtowncontainerpark.com/events/closing-early-christmas-eve-2026) and [Christmas Day closure](https://downtowncontainerpark.com/events/closed-christmas-day-2026) only in 2026. On December 27 and 30, 2026 the [dated Mantis listing](https://downtowncontainerpark.com/events/community-sunset-drum-circle) showed 16:30–23:00. That rolling page may show another date on a later visit. Only these two evenings use the longer window.

## Replaying and extending the checks

Run `blood test --release` and the [map checks](NORTH.md). Tests cover the four curb pairs in both directions, a quiet morning, two daylight-saving transitions, holiday exceptions, photo stops, signed half-pixel panning and restoring clean pavement after motion. Call `northwalk_overlay` after projection in both the mixed and fully northern views. A stationary outer view must include `foreground_rows` from the previous frame before deciding there is nothing to repaint.

At the 26 December survey, visible path centers sampled every 2.5 cm missed the baked roofs and walls. Only the four signal-controlled traces approached within 3 m of mapped vehicle centerlines on Main, Casino Center, 4th, Carson, Fremont or Las Vegas Boulevard. Repeat that registration check after changing the baked footprints or road lanes. A follow-up could use fresh intersection counts to adjust demand by hour and widen the sampled speed range with appropriate clearance.
