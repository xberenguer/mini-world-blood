# Airport people movers

<a href="https://xberenguer.github.io/mini-world-blood/#view=1798458342440,3200,672"><picture><source media="(prefers-reduced-motion: reduce)" srcset="https://xberenguer.github.io/mini-world-blood/gallery/c-gates.webp?v=75324cd"><img src="https://xberenguer.github.io/mini-world-blood/gallery/c-gates.gif?v=75324cd" alt="Small lit windows move along the exposed Green Line track between airport buildings" width="720"></picture></a>

[Replay the Green Line crossing](https://xberenguer.github.io/mini-world-blood/#view=1798458342440,3200,672) · Look below the terminal curb for the moving row of warm windows. The train disappears indoors.

The shared Blood renderer follows the [LAS airport trams](https://www.harryreidairport.com/busses-shuttles/airport-trams) from Terminal 1 toward C Gates on Green and D Gates on Blue. The [line inventory](https://www.metrorouteatlas.net/airports/cities/LAS-KLAS.html) describes a third Red shuttle from Terminal 3 to D Gates entirely underground. Red remains hidden. The [RTC RED LINE](TERMINAL.md) visible on the public roads is a separate bus route.

## Survey and visibility

Geometry comes from the December 26, 2026 21:21 UTC [Nevada extract from Geofabrik](https://download.geofabrik.de/north-america/us/nevada.html), © [OpenStreetMap contributors](https://www.openstreetmap.org/copyright) under [ODbL 1.0](https://opendatacommons.org/licenses/odbl/1-0/). Distances use the map’s local east and north axes. The following measurements cover the eligible outdoor spans. The visible length accounts for blocked display columns at deck height.

<details>
<summary>Surveyed track lengths and exposed sections</summary>

| Track from T1 | Elevated way | Open ramp | Outdoor span | Visible deck | Clear columns |
| --- | --- | --- | ---: | ---: | ---: |
| Green A | [331917798](https://www.openstreetmap.org/way/331917798) | — | 349.6 m | 347.1 m | 249 of 251 |
| Green B | [111339188](https://www.openstreetmap.org/way/111339188) | — | 349.6 m | 348.8 m | 251 of 252 |
| Blue A | [179220518](https://www.openstreetmap.org/way/179220518) | [179220516](https://www.openstreetmap.org/way/179220516) | 438.5 m | 430.4 m | 319 of 325 |
| Blue B | [179220519](https://www.openstreetmap.org/way/179220519) | [34009704](https://www.openstreetmap.org/way/34009704) | 446.5 m | 433.1 m | 322 of 332 |

</details>

A and B identify parallel tracks in this simulation. Each train reverses along its own guideway. The [survey](../src/apmmap.blood) checks track identities, layers, bridge tags, ramp joins, lengths and geographic bounds. Indoor, covered and tunnel tags take precedence even on a [positive bridge layer at C](https://www.openstreetmap.org/way/1281976680). Blue stops drawing at the two [D tunnel](https://www.openstreetmap.org/way/179220517) [portals](https://www.openstreetmap.org/way/34009697). No part of the [Red](https://www.openstreetmap.org/way/543168093) [tunnels](https://www.openstreetmap.org/way/543168096) is drawn.

Only a guideway that wins its map column can carry a visible train. The nearest foreground roof cuts through each vertical slice of the deck and cabin. This can leave the top of a car visible above an obstruction while the wheels disappear. For legibility the model raises Green by four display pixels and Blue by 3.25 pixels. Blue descends to grade over the last 88 m of bridge. Heights, piers, portals, coloured trim, lights and liveries are illustrative. An independent interpolation of the six ways found agreement within 0.008 m along the track and 0.016 display pixels vertically.

## Timing and assumptions

The Transportation Research Board’s [ACRP Report 37](https://www.nationalacademies.org/publications/22926) gives historical peak headways and consists in its [Las Vegas system profile](https://inist.org/library/2010.TRB.Guidebook%20for%20Planning%20and%20Implementing%20APM%20Systems%20at%20Airports.FAA-ACRP.pdf#page=182). Those figures set the model’s daytime frequency. Approximate 12.8 m cars use the [APM 100 dimensions](https://en.wikipedia.org/wiki/Innovia_APM_100). [Alstom announced a fleet upgrade](https://www.alstom.com/press-releases-news/2024/9/alstom-upgrade-automated-people-mover-system-harry-reid-international-airport-las-vegas) for Green and Blue in 2024 with completion expected by the end of 2027. The model retains the earlier vehicle profile.

| Line | Cars per train | Daytime departures from T1 | Travel including hidden sections | Dwell at each end |
| --- | ---: | ---: | ---: | ---: |
| Green | 2 | every 78 s | 46 s | 32 s |
| Blue | 3 | every 150 s | 90 s | 60 s |

Travel, dwell and the 0.6 m inter-car gap are estimates. The [motion model](../src/apmmotion.blood) accelerates, cruises below the mapped 34 mph maximum and brakes to a stop inside the station. Each lane alternates outbound and return legs. The second train on each line holds at T1 for round trips starting between midnight and 04:30 Pacific as a low-demand assumption.

The [airport’s planned December 2026 closures](https://www.fox5vegas.com/2026/12/01/las-vegas-airport-plans-overnight-tram-outages-december/) apply on replay. The model uses 02:00–02:30 on December 2 and 3 and treats December 6 through 22 as the start dates of 23:30–04:00 pauses. A train waits if it cannot finish its round trip before a closure. The next eligible departure resumes the sequence. These are simulated services. There is no operating feed, vehicle identifier, stored trip history or passenger data.

## Cache and replay

Use [south preparation](../MAP.md) with the local Nevada extract in a separate working directory. The [optional v1 block](../src/apmcache.blood) occupies 5,900 spare high bytes from daylight sample 98,304. The file checksum covers this block. A matching timestamp and four continuous, plausible tracks are required. Earlier readers still see the same RGB terrain. Earlier caches, absent maps and incomplete surveys omit the new layer. A local comparison with the preceding terminal-road bake found 4,636 changed high bytes and identical RGB in all 10,616,832 day and night samples. Gate, I-15 and RTC metadata were unchanged.

Use the offline camera at (3312, 645) for the following examples, in Las Vegas on December 28, 2026.

| Local time | Unix milliseconds | View |
| --- | ---: | --- |
| 10:40:24 | 1798483224000 | Two Green trains approach one another while Blue passes the bend |
| 22:02:54 | 1798524174000 | Opposite tracks in the same sequence with lit windows and portals |
| 00:10:00 | 1798445400000 | Both secondary shuttles parked inside T1 |

<details>
<summary>Tram checks and cache compatibility</summary>

Run `blood test --release -k "LAS tram"` with Blood 0.0.22. The fixtures cover the survey filters, cache validation, carriage spacing, station dwells, clock changes, service pauses, four-edge clipping, damage masks and redraws during a hold release. The [foreground pass](../src/apmpaint.blood) uses the same motion clock and half-second transition as the other district traffic.

Both the older road cache and the new tram cache passed `--south-check` and `--north-check` headlessly on Apple silicon. The checks include 24 southern views, five stages of an offline flight, 36 northern and junction views and 117 redraw comparisons. Of 24 output frames, 20 matched byte for byte. Differences in the other four stayed inside the airport guideway rectangle. A separate window-renderer replay matched fresh projections across 320 warm redraws, 80 reloads and 60 hold-release frames, including 24 intermediate blends.

A [held camera](../src/apmhold.blood) retains a fixed guideway only where its 40 × 7 display group contains no other foreground. Moving trains, old positions, vehicle overlaps and terrain changes still trigger restoration. In three local runs with 600 paired frames each, the mean number of damaged groups per frame fell from 334 to 305 by day, 325 to 287 at night and 267 to 219 during the December 2 pause. The full window-renderer median improved by 21–46 µs in that run. Timings vary with hardware and concurrent work.

</details>

The next survey should recheck route identifiers after airport construction and compare the new fleet dimensions and observed service intervals with these historical assumptions.
