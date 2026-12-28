# Late pickup at Decatur and Tropicana

<a href="https://xberenguer.github.io/mini-world-blood/#view=1798441976000,-150,1408"><picture><source media="(prefers-reduced-motion: reduce)" srcset="https://xberenguer.github.io/mini-world-blood/gallery/decatur.webp?v=75324cd"><img src="https://xberenguer.github.io/mini-world-blood/gallery/decatur.gif?v=75324cd" alt="The first car rounds the dark restaurant as the next pair of brake lights reaches the window." width="720"></picture></a>

[Watch the pickup lane](https://xberenguer.github.io/mini-world-blood/#view=1798441976000,-150,1408) · [Full view](https://xberenguer.github.io/mini-world-blood/gallery/decatur-view.webp?v=75324cd) · Dec 27, 2026 · 11:12:56 PM

The lobby has closed. Look for a small patch of gold at the window. [See the lobby before 10 PM](https://xberenguer.github.io/mini-world-blood/#view=1798435739000,-150,1408) or [come back after both cars leave](https://xberenguer.github.io/mini-world-blood/#view=1798442099000,-150,1408).

<details>
<summary>Camera and timing for the one-minute replay</summary>

Start at pan `-150 1408` with the South map and matching sunlight
survey. Stay on the same view as [The Orleans](ORLEANS.md) and look
down and left, just east of South Decatur Boulevard. Use whole cells
`149 182 34 16` for the restaurant. Look for paired brake lights and
a small patch of gold at the pickup window.

Start a one-minute replay at `1798441976000` and advance one second
per frame. The first car leaves the window, rounds the corner and
clears the lane. A second car rolls up and stops. For a closer look
at the turn, use 48 frames at 500 ms starting at `1798441980000`.

</details>

| Las Vegas time on December 27, 2026 | UTC milliseconds | What to look for |
| --- | --- | --- |
| 9:28:59 PM | 1798435739000 | Lobby and pickup lights, two cars |
| 10 PM | 1798437600000 | Lobby goes dark while the service window stays lit |
| 11:12:59 PM | 1798441979000 | Two cars with the lobby dark |
| 11:13:15 PM | 1798441995000 | The first car rounds the west side as the second moves up |
| 11:14:59 PM | 1798442099000 | A quiet lane |

## Location and hours

[Jack in the Box at 4860 South Decatur Boulevard](https://locations.jackinthebox.com/us/nv/las-vegas/4860-s-decatur-blvd)
lists drive-through service from 4 AM to 4 AM and lobby hours from
6 AM to 10 PM. A [local late-night directory](https://latenightfoodspots.com/las-vegas/place/jack-in-the-box-s-decatur-blvd-4860)
also lists 24-hour drive-through service at this location. These are
the weekly hours checked on December 28, 2026. The model uses the
same hours all year. Recheck the operator for changes or holiday hours.

The December 26, 2026 [OpenStreetMap contributors](https://www.openstreetmap.org/copyright)
survey has a [one-way lane](https://www.openstreetmap.org/way/775390808)
around the [restaurant](https://www.openstreetmap.org/way/1117022442).
The [USDA NAIP](https://apps.geo.fpac.usda.gov/geo-imagery/rest/services/naip/conus_naip/ImageServer)
view in tile `m_3611563_nw_11_060_20240516` shows the building, the
front lot and the lane along the south wall at 60 cm nominal resolution.

## Simulated stops

The ten mapped points give an 84.3 m route. The cars enter on the
east, move west along the south wall and turn north toward the lot.
The building obscures part of the approach in this view. The shared
sunlight mask clips each vehicle and headlamp to visible ground.
The two window lights stay on the building. Their placement and the
order and pickup stops are estimates. No individual orders, guests
or live queues are tracked.

Each two-minute slot can be empty or have one or two cars. A second
car waits behind the first before moving up for its own pickup.
The slot choices repeat when the clock is rewound. Lunch and dinner
are busiest. The [seasonal heat estimate](BREEZE.md) adds a small
preference for pickup in hot weather. Nightfall and wet pavement
change how clearly the lights show. These are simulated effects.

## Checks

<details>
<summary>Registration, hours and repeatability</summary>

Run `blood test --release --guard -k Decatur`, then
`./projector --survey-check` on the public maps and
`./projector --ascii-check` with the matching illustrated plates.
The tests include the 4 AM service boundary, both clock changes,
a leap day, the year change, weather, the full route, odd camera
positions, edge crops and a rewind. Sampling the paired cars at
100 ms intervals gave a minimum center separation of 9.8 m.
The local release matched 120 cached and fresh public frame pairs.
Each ASCII check covered 321 frames. The two-car foreground draw took
about 6 microseconds in one release probe, excluding the rest of the
district and glyph fitting.

The next candidate is a game-night shuttle outside McMullan's.

</details>
