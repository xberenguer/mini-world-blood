# Two departures from McMullan's

<a href="https://xberenguer.github.io/mini-world-blood/#view=1797470998000,-150,1408"><picture><source media="(prefers-reduced-motion: reduce)" srcset="https://xberenguer.github.io/mini-world-blood/gallery/mcmullans.webp?v=75324cd"><img src="https://xberenguer.github.io/mini-world-blood/gallery/mcmullans.gif?v=75324cd" alt="The green shuttle with a cream roof pulls away from the lit pub door and turns down the parking aisle." width="720"></picture></a>

[Follow the first hockey shuttle](https://xberenguer.github.io/mini-world-blood/#view=1797470998000,-150,1408) · [Full view](https://xberenguer.github.io/mini-world-blood/gallery/mcmullans-view.webp?v=75324cd) · Dec 16, 2026 · 5:29:58 PM

Watch the last coats disappear into the doorway. [Start during boarding](https://xberenguer.github.io/mini-world-blood/#view=1797470960000,-150,1408) or [see the same turn in daylight on December 31](https://xberenguer.github.io/mini-world-blood/#view=1798741798000,-150,1408).

At pan `-150 1408` look in the front lot of McMullan's Irish Pub,
4650 West Tropicana Avenue, west of The Orleans. Use the South map
with matching sunlight data. A whole-cell crop of `182 168 34 18`
puts the shuttle near the middle. Small coats converge on a glowing
door. Watch the cream roof and green sides turn down the aisle as
the rear lights dim. The bus clears the lot before the next pickup.

| Las Vegas local time | UTC milliseconds | What to look for |
| --- | --- | --- |
| Dec 16, 2026 at 5:24 PM | 1797470640000 | Before boarding |
| Dec 16 at 5:29:20 PM | 1797470960000 | Open door and boarding |
| Dec 16 at 5:30:12 PM | 1797471012000 | Evening run down the aisle |
| Dec 16 at 5:30:30 PM | 1797471030000 | Empty bay |
| Dec 21 at 6:00:10 PM | 1797904810000 | The second shuttle |
| Dec 31 at 10:30:12 AM | 1798741812000 | First run for a noon game |
| Dec 31 at 11:00:12 AM | 1798743612000 | Second daylight departure |
| Jan 2, 2027 at 5:30 PM | 1798939800000 | FAQ-derived first departure |

For the turn, start at `1797470998000` or `1798741798000` and step
through 58 frames at 500 ms. For a longer view include the last
two minutes before either departure.

## What the pub listed

The [pub calendar](https://mcmullansirishpub.com/) checked December 28,
2026 lists six departures. Times below are Las Vegas local time.

| Date in 2026 | Home opponent | Scheduled start | Listed bus times |
| --- | --- | --- | --- |
| [December 16](https://www.nhl.com/scores/htmlreports/20262027/GS020550.HTM) | San Jose | 7 PM | 5:30 and 6 PM |
| [December 21](https://www.nhl.com/scores/htmlreports/20262027/GS020589.HTM) | Carolina | 7 PM | 5:30 and 6 PM |
| [December 31](https://www.nhl.com/gamecenter/stl-vs-vgk/2026/12/31/2026020646) | St. Louis | Noon | 10:30 and 11 AM |

## FAQ-derived times on 39 other dates

[McMullan's FAQ](https://www.mcmullansirishpub.com/faq) describes a
28-seat shuttle for pub customers at every Golden Knights home game.
It places the first departure 90 minutes before the game and the
second 60 minutes before. The model uses the published game start.
Actual faceoffs can be later. All six listings match the rule.

The [2026–27 NHL schedule](https://api-web.nhle.com/v1/club-schedule-season/VGK/20262027)
checked December 28 has 42 Vegas regular-season home games at T-Mobile
Arena, September 29 through April 10. Filter by game type 2, home
team VGK and venue. Check the schedule status and convert the UTC
start to Las Vegas time. All 42 had normal schedule status. The last
22 starts match the existing [arena calendar](ARENA.md). The earlier
20 starts only affect the pub scene.

The other **78 departures are inferred from the FAQ**. This includes
December 18, when the listed whiskey event starts after the departures,
and March 17, 2027. The pub's St. Patrick's Day listing was for 2026.
The December 22 and 29 quiz cancellations and December 25 late opening
fall on dates without a qualifying game. December 31 celebrations start
after the two listed morning runs. No separate shuttle exclusion was
found. Neither group confirms that a particular bus actually ran.

Recheck the pub and league for exceptions or rescheduling before
extending coverage. There is no automatic annual repeat, postseason,
preseason, other league, return trip or estimated arrival at the arena.

## What moves

The December 26, 2026 [OpenStreetMap contributors](https://www.openstreetmap.org/copyright)
extract places the [pub](https://www.openstreetmap.org/node/13965957201)
in a [building](https://www.openstreetmap.org/way/156465491) just
north of a [parking aisle](https://www.openstreetmap.org/way/156466410).
The [USDA NAIP imagery](https://apps.geo.fpac.usda.gov/geo-imagery/rest/services/naip/conus_naip/ImageServer)
in `m_3611563_nw_11_060_20240516`, nominally 60 cm per sample, also
shows the lot. The loading position, roughly eight-metre bus, paint
and route are estimates. The 62 m path ends inside the lot.

Each bus appears five minutes before departure. Five to eight small
parties approach in staggered steps. Their number repeats for the same
date and run. The door goes dark, then the driver takes 25 seconds
to turn through the lot. Daylight changes the lamp contrast. Rain
adds headlamp glow and softens the boarding marks. These are simulated
choices. No rider records, live weather feed or vehicle positions are
required for replay.

## Checks

<details>
<summary>Timetable and turning checks</summary>

Run `blood test --release --guard -k McMullans`. The four tests
cover every home start against UTC, both departures, other events,
daylight saving, a year boundary, leap days, rain, boarding, path,
edge and odd-pixel camera positions, a rewind and hidden ground.
The local release probe sampled the route every 100 ms. All 250
center positions lay over visible pavement. Each painted sample
also checks the sunlight mask. The active foreground took about
13 to 20 microseconds per draw in local release probes, excluding
the rest of the district and the glyph fit. The public comparison
matched 120 cached and fresh frame pairs.

Run `./projector --survey-check` with the public maps and
`./projector --ascii-check` with the matching illustrated plates.
Each includes boarding, a daylight run and the cleared lot.
The local macOS release passed 1,564 guards and 336 frames per
ASCII check. Two Linux-specific tests were skipped on macOS.

</details>
