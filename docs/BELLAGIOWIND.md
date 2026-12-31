# A windy night at Bellagio

| Dec 31, 2021 · 8 p.m. PST | 8:15 p.m. · simulated return |
| --- | --- |
| <a href="https://xberenguer.github.io/mini-world-blood/#view=1641009613500,384,302,wx">Replay the wind hold</a> | <a href="https://xberenguer.github.io/mini-world-blood/#view=1641010513500,384,302,wx">Watch the modeled restart</a> |

<a href="https://xberenguer.github.io/mini-world-blood/#view=1798437795200,0,0"><picture><source media="(prefers-reduced-motion: reduce)" srcset="https://xberenguer.github.io/mini-world-blood/gallery/bellagio.webp?v=two-expressions-1"><img src="https://xberenguer.github.io/mini-world-blood/gallery/bellagio.gif?v=two-expressions-1" alt="White jets sweep across Bellagio Lake during a modeled show" width="340"></picture></a>

For comparison, the illustrated fountains above are running on December 27, 2026, at 10:03 p.m. PST. [Other weather replays](world/WEATHER.md)

The [resort schedule](https://bellagio.mgmresorts.com/en/entertainment/fountains-of-bellagio.html)
allows weather cancellations. The [Las Vegas Review-Journal](https://neon.reviewjournal.com/new-years-eve-in-vegas/winds-threaten-but-dont-stop-las-vegas-new-years-eve-fireworks-2505476/)
reported that the **8 p.m. show on December 31, 2021** was cancelled.
Its [2011 account of the fountain crew](https://neon.reviewjournal.com/?p=659374)
reported a 25 mph wind threshold. MGM does not specify a current numeric limit.

The central ring lies about 4.65 km from the LAS reporting site. The
[IEM observations](https://mesonet.agron.iastate.edu/cgi-bin/request/asos.py?station=LAS&data=sknt,drct,gust&sts=2022-01-01T02:30Z&ets=2022-01-01T05:30Z&tz=Etc%2FUTC&format=onlycomma&latlon=no&missing=M&trace=T&report_type=3,4)
and [NOAA Global Hourly](https://www.ncei.noaa.gov/access/services/data/v1?dataset=global-hourly&stations=72386023169&startDate=2022-01-01&endDate=2022-01-01&format=csv)
agree on the 19:56 PST wind from 320° at 18 knots, gusting to 29.
The paper reported the cancellation at 19:45. The later airport
reading anchors playback and only approximates conditions on the lake.

## Watch the water

Use the [regional archive](VEGASWEATHER.md) with both pan coordinates
at zero, or centre the ring at `384, 302`. In a fixed UTC test clock
pass `vegas_select` to `window_selected`. All rows concern the same evening.

| UTC ms | PST | Expected scene |
|---|---|---|
| `1641007813500` | 19:30:13.5 | Modeled hold with 26 knots sustained. |
| `1641009508500` | 19:58:28.5 | Broken reflections drift across the lake between shows. |
| `1641009613500` | 20:00:13.5 | Recorded cancellation. Both the jets and their fine spray stay off. |
| `1641010513500` | 20:15:13.5 | Simulated return of the opening curtain. |
| `1641013213500` | 21:00:13.5 | The 14-knot wind still bends the spray. |

Other holds use **sustained wind of at least 22 knots** as a modeled
approximation of 25 mph. A gust alone cannot trigger them. The simulation
looks up the latest LAS report at the scheduled start in `regional-weather.csv`.
The wind direction must be known, the report no older than an hour,
and LAS the nearest station with full confidence within 8 km of the camera.
The signal stays fixed through that slot. Wind moves the modeled crests
over the existing [fountain footprint](https://www.openstreetmap.org/way/22971030).
Ordinary spray, the timetable and other scheduled activity stay intact.
Offline or missing data leaves the original show unchanged.
Run `blood test --release --guard -k 'Bellagio wind'` for the replay checks.
