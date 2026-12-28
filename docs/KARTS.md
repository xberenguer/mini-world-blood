# Four kart tracks on Rainbow

Pick a color and follow it through the hairpin onto the straight.

<a href="https://xberenguer.github.io/mini-world-blood/#view=1798425065000,-7068,-626"><picture><source media="(prefers-reduced-motion: reduce)" srcset="https://xberenguer.github.io/mini-world-blood/gallery/karts.webp?v=75324cd"><img src="https://xberenguer.github.io/mini-world-blood/gallery/karts.gif?v=75324cd" alt="Bright karts weave through the bends on the lit tracks beside Rainbow Boulevard." width="640"></picture></a>

[Follow the karts](https://xberenguer.github.io/mini-world-blood/#view=1798425065000,-7068,-626) · An evening heat on December 27, 2026.

Use camera **-7068 -626** on the [western survey](WEST.md). Try
Sunday, December 27, 2026 at 6:31 p.m. Las Vegas time. The winding
course on the left has the red kart. The road course sits above and
to the right. Look below them for the shorter sprint and farther right
for a tiny oval with a single magenta kart. The colours turn with the
chassis. On the longer circuit, follow the faster runs down the
straights and the braking into the hairpins.

## Public hours

[Las Vegas Mini Grand Prix](https://www.lvmgp.com/hours) at
1401 N Rainbow Boulevard lists regular public hours of 11 a.m. to
9 p.m. Monday through Thursday. Friday ends an hour later.
Saturday runs from 10 a.m. to 10 p.m. and Sunday closes at 9 p.m.

Checked December 27, 2026, Las Vegas time. The holiday notice gives
weekdays and dates. Saturday, December 19 and Monday, January 4
align with winter 2026–27. The model infers those years and applies
each exception once. Unlisted days keep the regular hours.

| Las Vegas dates | Public access |
| --- | --- |
| Dec 19, 2026 | 3–10 p.m. after a private event |
| Dec 20–23 and 26–30 | 10 a.m.–11 p.m. |
| Dec 24 | 10 a.m.–5 p.m. |
| Dec 25 | Noon–6 p.m. |
| Dec 31 | 11 a.m.–6 p.m. |
| Jan 1–3 and 17, Feb 14, Mar 14–19 and 26, 2027 | 10 a.m.–11 p.m. |
| Jan 4 and 18, Feb 15 | 10 a.m.–9 p.m. |
| Mar 25 | 11 a.m.–11 p.m. |

Only the public sessions are modeled. Review the operator's next
seasonal notice after March 26, 2027. Keep these dates available for
historical replay. The [operator FAQ](https://www.lvmgp.com/faqs)
describes temporary rain suspensions for outdoor attractions.
Local rain and storm reports fade racing out. With no live drying
status, racing returns as the weather clears in the simulation.

## What moves

The track centres follow the December 26, 2026 west survey.
[OpenStreetMap contributors](https://www.openstreetmap.org/copyright)
supply four closed concrete paths. The measurements below are from the
projected lines, rounded to a metre. The times are simulated flying laps.

| Operator description | Surveyed way | Length | Model lap | Karts at most |
| --- | --- | ---: | ---: | ---: |
| [Euro high-speed](https://www.lvmgp.com/high-speed-track) | [1075092049](https://www.openstreetmap.org/way/1075092049) | 503 m | 66.126 s | 4 |
| [Road course](https://www.lvmgp.com/road-course) | [1075092047](https://www.openstreetmap.org/way/1075092047) | 316 m | 39.835 s | 3 |
| [Sprint](https://www.lvmgp.com/sprint-track) | [1075092051](https://www.openstreetmap.org/way/1075092051) | 179 m | 24.985 s | 2 |
| [Kiddie Karts](https://www.lvmgp.com/kiddie-karts) | [1075092052](https://www.openstreetmap.org/way/1075092052) | 52 m | 14.048 s | 1 |

Six daylight patches identify the site before drawing. Each mark also
checks the west ground mask. Some of the Euro and small oval laps pass
behind surveyed cover. The circuits use the existing grade, so the
sprint's slight incline is omitted. The racing direction, grid lines,
timing, colours, lane widths and lighting are illustrative.

The waypoints in [kartlines.blood](../src/kartlines.blood) are east
and north in decimetres from 36.188025 N, 115.243585 W. Longer legs
are split into intervals of at most 6.5 metres before rounding. A
corner's radius comes from three successive points, with a minimum
of 3 metres. In table order, speed limits in the model are 17.8,
10, 10.8 and 3.9 metres per second. Lateral acceleration limits are
5.8, 4.2, 4.3 and 2.2 metres per second squared. These values shape
the motion and do not describe the operator's vehicle specifications.

Each point takes the lower of its speed limit and the square root
of radius times lateral acceleration. Five passes around each loop
limit forward acceleration to 3 and braking to 4.5 metres per second
squared. The same limits apply between points on the longer legs.
The third value is the travel time in milliseconds, accumulated from
leg lengths and average endpoint speeds. Recheck the lines and mask
on a survey update.

The five-minute windows stagger the four starts by 8.9 seconds.
A signal moves from red through amber to green. Drivers roll out
3.2 seconds apart, brake on the last circuit and settle back onto
the grid. A short break lets the next party form. The last heat
always fits inside the public hours.

The clock chooses a repeatable group per track. Weekends, holidays,
extended hours and weekday evenings draw more drivers. Above an
estimated 87 F, summer afternoons gradually lose some heats and
riders. The [Las Vegas monthly normals and daily solar curve](BREEZE.md#what-changes-with-the-season)
supply typical heat. Summer turnout is an estimate. Night lighting
follows daylight and public access.

## Replays and checks

Use clear weather and a 37 by 21 whole-cell crop at column 151, row 109.
Local dates in this table are in 2026.

| Las Vegas | UTC | Unix milliseconds | Look for |
| --- | --- | --- | --- |
| July 18 3:01:05 p.m. | July 18 22:01:05 | 1784412065000 | Two Euro karts and a quiet road course |
| July 18 9:31:05 p.m. | July 19 04:31:05 | 1784435465000 | All four courses active |
| Dec 19 2:59:59 p.m. | Dec 19 22:59:59 | 1797721199000 | Public racing still quiet |
| Dec 19 3:01:05 p.m. | Dec 19 23:01:05 | 1797721265000 | First public heat |
| Dec 27 6:30:08 p.m. | Dec 28 02:30:08 | 1798425008000 | Queue on the left |
| Dec 27 6:31:05 p.m. | Dec 28 02:31:05 | 1798425065000 | Four circuits active |
| Dec 27 6:32:50 p.m. | Dec 28 02:32:50 | 1798425170000 | Red at the left turn |
| Dec 27 6:34:40 p.m. | Dec 28 02:34:40 | 1798425280000 | Empty, still lit |
| Dec 31 5:56:05 p.m. | Jan 1, 2027 01:56:05 | 1798768565000 | Last public heat |
| Dec 31 6 p.m. | Jan 1, 2027 02:00 | 1798768800000 | Tracks dark |

Run `blood test --release --guard -k 'Mini Grand Prix'` to check the
calendar, clock changes, leap day, next winter, heat and rain, lap
continuity, clipping, camera movement and clock release. The prepared
west survey adds a lit heat to `./projector --ascii-check`.
The next candidate for research is an outdoor neighborhood market.
