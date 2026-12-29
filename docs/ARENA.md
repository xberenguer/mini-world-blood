# T-Mobile Arena game days

<a href="https://xberenguer.github.io/mini-world-blood/#view=1798942500000,1740,1408"><picture><source media="(prefers-reduced-motion: reduce)" srcset="https://xberenguer.github.io/mini-world-blood/gallery/arena-pregame.webp?v=vegas1"><img src="https://xberenguer.github.io/mini-world-blood/gallery/arena-pregame.gif?v=vegas1" alt="Cars and small groups move around the red-lit rim of T-Mobile Arena before a hockey game" width="735"></picture></a>

[Open the arena before the game](https://xberenguer.github.io/mini-world-blood/#view=1798942500000,1740,1408) · Watch the approach below the arena bend toward the garage on the right. The clip covers about a minute of simulated arrivals.

The [local calendar](../src/arenagames.blood) covers 31 upcoming hockey games as of December 27, 2026. It uses the arena's [22 Golden Knights dates](https://www.t-mobilearena.com/teams/detail/vegas-golden-knights) and [nine Vanguards dates](https://www.t-mobilearena.com/events/vegas-vanguards) through April 10, 2027. The [December 26 Boston game](https://www.thepwhl.com/en/news/2026/december/26/dec-26-boston-at-vegas-pregame-primer) is also available for replay. All starts are Pacific local time. Entries do not repeat. Unlisted dates add no arena traffic.

Above the garage, [three yellow coaster cars](COASTER.md) round the south end of New York-New York and dive onto the casino roof.

## Published information and estimates

* The [New York Sirens game on December 29](https://www.t-mobilearena.com/events/detail/new-york-sirens-vs-pwhl-las-vegas) starts at 19:00, with doors at 18:00. The [St. Louis Blues game on December 31](https://www.t-mobilearena.com/events/detail/st-louis-blues-vs-vegas-golden-knights) starts at noon, with doors at 10:45. The simulation applies these 60 and 75 minute leads to the other fixtures in each league. Door times can vary.
* The [arena's hockey capacity](https://www.t-mobilearena.com/arena-information) is 17,500. The NHL reported 16,393 spectators on [December 16](https://www.nhl.com/scores/htmlreports/20262027/GS020550.HTM) and 16,731 on [December 18](https://www.nhl.com/scores/htmlreports/20262027/ES020566.HTM). Those games lasted 147 and 158 minutes from actual start to end. The [PWHL home opener](https://www.thepwhl.com/en/news/2026/december/06/vegas-wins-all-expansion-ot-thriller-5-4-over-detroit) drew 8,448. For planning, the simulation uses 16,000 spectators and 160 minutes from the listed NHL start, or 8,000 and 145 minutes for the PWHL. There is no live attendance, overtime or final-horn feed.
* The [arena's game-day directions](https://www.t-mobilearena.com/guest-services/directions-parking) put rideshare drop-off at the New York-New York garage and direct pickups to nearby casino properties. Yellow cab markers illustrate for-hire traffic on that approach. The exact curb position, two-second stop in the animation, vehicle mix and return demand are modeled.
* The [Excalibur garage serving the arena](https://www.cambridgearchitectural.com/project/excalibur-hotel/) has 3,000 spaces. The model allocates up to 1,000 there, 750 at New York-New York and 250 at Park MGM. Each visible car on a deck stands for 25 parked vehicles across its floors. At the smaller games these allocations halve. This is one vehicle per eight attendees across these three garages combined. Other parking, walking, transit and drop-offs are outside that ratio. Neither reserved inventory nor the occupancy of other guests is known.

## Placement and timing

The overlay uses the [south map](../MAP.md) and the same affine registration as its renderer. The checks used the December 26, 2026 21:21 UTC Nevada extract. Geometry © [OpenStreetMap contributors](https://www.openstreetmap.org/copyright), [ODbL 1.0](https://opendatacommons.org/licenses/odbl/1-0/).

<details>
<summary>Mapped garage and arena positions</summary>

| Mapped footprint | Approximate ground center in world samples |
| --- | --- |
| [T-Mobile Arena](https://www.openstreetmap.org/way/364489406) | 1035, 853 |
| [Park MGM garage](https://www.openstreetmap.org/way/133879585) | 971, 823 |
| [New York-New York garage](https://www.openstreetmap.org/way/29709970) | 1099, 842 |
| [Event garage at Excalibur](https://www.openstreetmap.org/way/1238384484) | 1136, 966 |

</details>

[Parking markers](../src/arenadecks.blood) account for the projected height of each deck. All 80 candidate centers were checked against their roof polygons with a two-sample inset. The main plaza lies in the original illustration at y < 832. The overlay leaves that area untouched. The [visible walks and vehicle routes](../src/arenamotion.blood) follow the mapped approaches along Bruno Mars Drive, Arena Drive, the New York-New York service lane and Excalibur Way. They end before the arena wall, tower and garage obscure the paths. Walkers travel in small groups. Only the visible legs of each trip are drawn.

The road pulse peaks 45 minutes before the scheduled start. Pedestrian arrivals peak near door opening and again shortly before play. Each sampled car has a fixed stall, paint, arrival and departure for that game. Walkers head out first. The modeled walks back to the garages take at least six minutes, or fourteen at the south deck. The outbound traffic pulse peaks 15 minutes after the estimated finish, with a small tail up to 124 minutes. A 19:30 game can still affect the map after midnight.

## Renderer and checks

Call `arena_overlay(mut view,pan,now,phase,t.daylight)` on the 1280 × 832 output of `south_view` before aircraft and ASCII projection. `now` is the selected epoch in milliseconds. It governs the game and parking. The motion clock `phase` moves traffic and people during accelerated playback. At normal speed use `now` for both. `arena_pressure(now)` returns relative arrival and departure demand on a 0–256 scale for the arterial traffic layer. No save file or network request is needed.

Run `blood test --release -k Arena` for the [six checks](../src/arenatests.blood). To inspect a game, use the south resorts view and the local times below. For fixed-time testing use the selected epoch and the same motion epoch.

| Las Vegas time | Epoch ms | Expected result |
| --- | ---: | --- |
| Dec 29, 2026 19:00 | 1798599600000 | Vanguards start, up to 40 occupied markers |
| Dec 31, 2026 12:00 | 1798747200000 | Golden Knights matinee |
| Jan 2, 2027 18:15 | 1798942500000 | Strong arrival traffic |
| Jan 2, 2027 20:20 | 1798950000000 | Full modeled parking, quiet approaches |
| Jan 2, 2027 21:50 | 1798955400000 | Returning groups, pickups and departures |
| Jan 3, 2027 19:00 | 1799031600000 | No scheduled game |

On macOS with Blood 0.0.22, six focused debug checks and 246 release tests passed at the feature branch base plus this change. A temporary host comparison at `south_pan(1240,920)` on December 31 changed 223 ASCII cells at noon, four at 16:36 and zero at 22:00. The original show and New Year's proofs matched byte for byte. In an isolated 5,000-frame loop, the median of three runs for overlay plus demand was about 19 µs at arrival, 13 µs during play, 24 µs during departure and under 1 µs on the quiet date. These timings exclude map exposure, the rest of traffic, projection and presentation.

Next, recheck date changes against the venue, verify entrances on the next map extract and compare the estimated departure curve with publicly reported end times. The calendar currently excludes concerts and postseason games.
