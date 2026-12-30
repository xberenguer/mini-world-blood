# TMB 24 through central Barcelona

<a href="BARCELONA-METRO.md#bcn-transit"><img src="gallery/bcn-transit.webp" alt="A red and white bus at the Plaça de Catalunya platform"></a>

Font: TMB, dades actualitzades el 23/11/2026

Look for the red and white bus leaving Plaça Catalunya towards El Carmel. The
[operator's route](https://www.tmb.cat/en/barcelona/buses/-/lineabus/24)
continues past this scene. The shared Blood pass follows its first 1,374 m to
Diagonal. It has a short lead-in at the first stop and fades after leaving the
fifth. Playback uses the Barcelona civil clock including summer time.

## Reproduce a departure

Use 30 December 2026 in the Barcelona capture with these UTC milliseconds
and camera positions in local metres. The native zoom range includes all of
these shots. At 8× the road alignment is easy to follow. Use 32× for the
three doors, lamps and ventilation unit.

| Scene | UTC ms | East | North | Zoom |
| --- | ---: | ---: | ---: | ---: |
| Catalunya platform at 12:01:56 | 1798628516000 | −96.28 | 60.72 | 32 |
| Passeig de Gràcia–Aragó | 1798628832000 | −377.03 | 533.43 | 32 |
| Dusk departure | 1798646216000 | −96.28 | 60.72 | 32 |
| Origin at 18:57:56 | 1798653476000 | −96.28 | 60.72 | 8 |
| Pull away and turn, 48 frames 400 ms apart | 1798653478300 | −117.20 | 54.00 | 19 |

## Source and limits

The pinned [numeric transit release](https://github.com/jcllobet/volta/tree/d78d07af602aa2295417fef90162f32a3bea2702/public/data/transit)
contains TMB schedules, route shapes and stop coordinates. See its
[timing notes](https://github.com/jcllobet/volta/blob/d78d07af602aa2295417fef90162f32a3bea2702/docs/TIMETABLE.md)
and [TMB Developers](https://developer.tmb.cat). Pass the local
`public/data` directory to `tools/bcn_transit.py`'s `transit` function.
It verifies the exact sizes and SHA-256 pins of `transit/net.json`,
`transit/bus.json` and `transit/buspath.json` before extracting the
950-byte BC24 section of the Barcelona pack. Keep inputs, generated data and
any credentials outside Git. The importer needs no key or network access.

* The table covers 23 November 2026 through 20 July 2027. Patterns 25 and 27
  use these five stops. Pattern 29 takes a different path via Llúria on
  23–26 November. Skip those four days and every date outside the table.
* There are 160 days of 134 departures, 32 of 106 and 44 of 99. The service
  calendar decides which pattern runs on holidays. The resulting 29,188
  departures describe scheduled service. No vehicle identity, live position
  or delay is available.
* The timetable specifies Catalunya and Diagonal departure times 5–15
  minutes apart. Gran Via, Aragó and Mallorca lack published intermediate
  times. The motion model apportions time by shape distance, allows for
  the initial turns, and uses illustrative nine-second dwells, traffic
  light holds, acceleration and braking. Vehicle length is 12 m in the
  release. Width, livery details, door animation and illumination are
  representative.
* Survey coordinates use east and north from 41.3870° N, 2.1700° E. A
  rounded path keeps the body in the right-hand lanes instead of following
  a centerline through a curb. The maximum displacement from the route
  shape was 4.80 m. A 12 × 2.55 m oriented rectangle swept at 0.1 m steps
  over 1,419.5 m cleared the mapped curbs by at least 0.31 m, point
  fixtures by 0.80 m, tree centers by 0.89 m and building footprints
  intersecting bus height by 7.06 m. These are map checks. The survey
  does not specify point-object radii, mirrors or measured driver paths.

## Checks on 30 December 2026

`blood test --release --guard -k "Barcelona route"` covers the calendar,
overlapping departures, all nine timed spans, continuity, stationary doors,
turn tangents, five platforms, occlusion, zoom and reverse-time ASCII
projection. An extra replay of the local BC24 bytes checked all 240 dates
and 339 distinct departure records. Adjacent buses stayed more than 30 m
apart along the route at 0.1-second samples while both were visible.

At the origin, compare a 760 × 532 native-cell crop of the same buildings
and streets with and without the bus. At 32× the mean luma changes were
−0.17 by day, +1.66 at dusk and +0.74 at night on a 0–255 scale. The
largest change in standard deviation was 1.49. The red body raised the
fraction of pixels with channel spread over 128 by at most 0.16 percentage
points. At 2× all three luma changes were under 0.01. Reversing to the same
instant reproduced the same image. The 48-frame departure passed native
glyph checks on all 1,036,800 cells after decoding the animation.
