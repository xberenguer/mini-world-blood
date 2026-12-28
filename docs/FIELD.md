# The field at Allegiant Stadium

<a href="https://xberenguer.github.io/mini-world-blood/#view=1798428140000,1280,1344"><picture><source media="(prefers-reduced-motion: reduce)" srcset="https://xberenguer.github.io/mini-world-blood/gallery/field-tray.webp?v=vegas1"><img src="https://xberenguer.github.io/mini-world-blood/gallery/field-tray.gif?v=vegas1" alt="The green field emerges from one end of Allegiant Stadium." width="680"></picture></a>

[Watch from the stadium](https://xberenguer.github.io/mini-world-blood/#view=1798428140000,1280,1344) · [Full view](https://xberenguer.github.io/mini-world-blood/gallery/field-tray-view.webp?v=vegas1) · The clip compresses nearly 25 minutes of travel.

Watch the garden south of Allegiant in the South Strip view. On the selected Las Vegas clock the grass rolls into the stadium before eight [Raiders home games](LANDMARKS.md#stadium-calendar), exposing a concrete bed with thirteen rails. On the return trip the leading edge appears after part of the journey is already complete. The same Blood code handles both platforms, rewinding, jumps and restart.

## A changeover to inspect

| Las Vegas time in 2026 | Visible state |
| --- | --- |
| December 25, 13:05 | Lamps on and grass just starting inward |
| December 25, 13:23:40 | Partly exposed tracks |
| December 25, 14:10 | Field inside |
| December 27, 13:05 | Scheduled kickoff, exposed tracks |
| December 27, 19:00 | Model starts the return under the stadium |
| December 27, 20:05 | Grass back in the growing position |

These **move times are estimates**. No operations feed is used. [Uni-Systems](https://www.uni-engineer.com/portfolio/allegiant-stadium-las-vegas-nevada/) describes the drive and the 65-minute transfer. A [description of game-week preparations](https://www.reviewjournal.com/business/stadium/everything-you-need-to-know-about-allegiant-stadium-2125733/) and [Friday planning](https://www.reviewjournal.com/business/stadium/work-beginning-for-installation-of-allegiant-stadium-roof-1960769/) motivate starting 48 hours before kickoff on September 13, October 18 and 25, November 15, and December 20 and 27. The model waits three hours after play ends. The [December 27 gamebook](https://static.www.nfl.com/image/upload/v1798416435/gamecenter/ac9e442c-4feb-11f1-abca-2c54536568a9.pdf#page=1) gives a 13:05 start and 175 minutes of play. This places the finish at 16:00. The actual transfer time is unknown.

Two bookings change the lead time.

- For October 4, move in at 21:30 on October 3, after [UNLV vs Cal](https://unlvrebels.com/sports/football/schedule/2026). See also the [earlier overnight conversion](https://lvsportsbiz.com/2022/09/18/allegiant-stadium-wastes-no-time-changing-from-unlv-home-field-to-raiders-home-venue/).
- For December 13, move in at 10:00 on December 12, after the [December 11 concert](https://www.allegiantstadium.com/events/detail/double-down-tour-26).

Other events and years make no claim on this tray. [UNLV describes the two playing surfaces](https://www.unlv.edu/news/article/inside-allegiant-stadium). Verify new fixtures and intervening bookings individually before expanding the calendar.

## Survey and rendering

The exterior pitch, retaining walls and trench correspond to OpenStreetMap ways [816371013](https://www.openstreetmap.org/way/816371013), [1246422168](https://www.openstreetmap.org/way/1246422168) and [1246422167](https://www.openstreetmap.org/way/1246422167). © [OpenStreetMap contributors](https://www.openstreetmap.org/copyright), ODbL, [Geofabrik Nevada](https://download.geofabrik.de/north-america/us/nevada.html), December 26 extract. Only a local survey is needed to reproduce the measurement. The renderer reuses the [south cache](../MAP.md).

The Clark County [USGS 3DEP project report](https://rockyweb.usgs.gov/vdelivery/Datasets/Staged/Elevation/metadata/NV_ClarkCounty_B22/USGS_NV_ClarkCounty_B22_Project_Report.pdf) covers the [2022 returns](https://s3-us-west-2.amazonaws.com/usgs-lidar-public/NV_ClarkCo_2_B22/ept.json). A local sample of 629,368 returns around the exterior field, near 36.088735° N, 115.184475° W, gave median heights of 658.70 m on the tray and 657.40 m on the bed. The raised area extends about 67.7 × 122.5 m. The long axis points 25.2° east of north. In [field coordinates](../src/fieldtray.blood) the outdoor centre sits 246.5 m behind the stadium centre at map sample (1266.054, 1199.0395). The outside walls in the map survey span about −307.59 to −185.28 m on that axis.

The model translates the field in 1/32 m steps with a 30-second acceleration and deceleration. [The south opening](https://www.reviewjournal.com/business/stadium/raiders-natural-grass-field-moves-inside-ahead-of-game-day-2106572/) and [walkway](https://www.openstreetmap.org/way/1246156445) hide the leading edge. The exact cut at −155 m, rounding, rail spacing, acceleration, mowing pattern and service lights are approximations. [Field dimensions](https://operations.nfl.com/rules-officiating/2026-nfl-rulebook) guide the white strokes. Their opacity is softened at map scale. No logos or source imagery are used.

The [painter](../src/traypaint.blood) holds a 54 × 52 sample pad and a 108 × 104 detail plane only after this part of the map is visited. Changing the light, work lamps or position rebuilds them. The map is never modified. Geometry in the covered corridor crosses private service pavement. It avoids public roads and roofs in the December extract. A check of 20 fixed lawn samples in both exposures disables the effect on an unrecognised surface. Review those points and the corridor whenever updating the underlying survey.

## Checks

Run `blood test --release --guard -k 'Allegiant field'` and `./projector --event-check` with the south map available. Compare the quiet and kickoff pictures. The tests cover the eight fixtures, adjacent bookings, the whole 65-minute movement at 100 ms intervals, the thirteen rails, edge coverage, cache invalidation, marked cells and clipped camera damage. A separate two-renderer study compared 544 stationary and clipped views plus 372 frames through time changes and live reset. All 916 matched. Three successive versions of the December south bake matched the same registration points. All 857 green-dominant samples of the original lawn fell under the field replacement.
