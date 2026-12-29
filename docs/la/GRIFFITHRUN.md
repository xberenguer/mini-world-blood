# The 5K that moved to March

Look just north of the Griffith Park ranger station at 7×. At 10 AM PST
on Sunday, March 3, 2024, a line of runners stretches around the bend
on the west side of the golf course. The front rows pass under the orange
arch first. By 10:32 AM, look for smaller groups coming back past the
picnic area. Four weeks earlier, the trail is clear of race equipment.

Open either date at the same bend. The clock starts 16 seconds past 10 AM.

| February 4 · postponed | March 3 · the start |
| --- | --- |
| <a href="https://xberenguer.github.io/mini-world-blood/la/#view=1707069616000,-3320000,8830000,7000,wx"><img src="../gallery/weather-la-griffith-empty.webp" alt="The path north of the ranger station is empty on the postponed Sunday"></a> | <a href="https://xberenguer.github.io/mini-world-blood/la/#view=1709488816000,-3320000,8830000,7000,wx"><picture><source media="(prefers-reduced-motion: reduce)" srcset="../gallery/weather-la-griffith-start.webp"><img src="../gallery/weather-la-griffith-start.gif" alt="Runners round the bend in waves beneath the orange arch"></picture></a> |

| February 4 · 11:28 AM | March 3 · 10:31:55 AM |
| --- | --- |
| <a href="https://xberenguer.github.io/mini-world-blood/la/#view=1707074880000,-3320000,8830000,7000,wx"><picture><source media="(prefers-reduced-motion: reduce)" srcset="../gallery/weather-la-griffith-rain.webp"><img src="../gallery/weather-la-griffith-rain.gif" alt="Light rain crosses the same trail later on February 4"></picture></a> | <a href="https://xberenguer.github.io/mini-world-blood/la/#view=1709490715000,-3320000,8830000,7000,wx"><picture><source media="(prefers-reduced-motion: reduce)" srcset="../gallery/weather-la-griffith-back.webp"><img src="../gallery/weather-la-griffith-back.gif" alt="Smaller groups return past the picnic area"></picture></a> |

The [radar and cloud archive](../world/OBSERVATION-SOURCES.md) samples
both Sundays every eight minutes from 9:44 through 11:28 AM PST. The
radar cell at the bend read 0.00 mm/h at 10 AM on **both** dates.
By the last scan it read 0.30 mm/h on February 4 and 0.00 mm/h on March 3.
The schedule decides whether the race takes place. The scans determine
the sky and rain over the path.

```sh
./projector --la-weather 1707069616000 -3320000 8830000 7000
./projector --la-weather 1709488816000 -3320000 8830000 7000
./projector --la-weather 1709490715000 -3320000 8830000 7000
```

## The two Sundays

The [Los Angeles Times listing](https://www.latimes.com/delos/story/2024-02-01/los-tigres-del-norte-gloria-trevi-cumbia-rave-first-fridays-los-angeles-latino-events)
announced the February 4 golf perimeter 5K and reported the weather
cancellation. A [February 15 notice, page 6](https://beverlypress.com/wp-content/uploads/2024/02/2.15-issue.pdf#page=6)
moved the race to March 3, with the start and finish at the picnic area
at 4730 Crystal Springs Drive. The [updated schedule](https://beverlypress.com/2024/02/get-set-for-annual-griffith-park-run/)
retained the 10 AM 5K start. The decision applies even with local
weather off. It does not establish rainfall at the gate at 10 AM.

In the [airport archive](https://mesonet.agron.iastate.edu/request/download.phtml),
Burbank reported overcast and 14 knots gusting to 20 at 9:53 AM on
February 4. On March 3 it reported scattered and broken clouds under
a higher overcast and 6 knots of wind. Both reports gave 10 miles of
visibility and no rain. The airport is 10.4 km from the camera.

The [5K results](https://d368g9lw5ileu7.cloudfront.net/races/results_hmeqs22logcx6kbynudkn2v6ewja.pdf#page=19)
record 751 finishers on March 3. The [simulation](../../src/lagpr.blood)
uses only counts in 13 five-minute bands of net times. It assigns
anonymous paces inside each band and adds the time needed to cross
the starting mat. Four people line up abreast. The wave reaches each
successive row 0.245 seconds later.

The 9:45 AM to 11:30 AM window is an estimate for this part of the 5K.
The [previous edition](https://beverlypress.com/2023/01/join-the-griffith-park-run-on-feb-5/)
asked runners to line up at 9:45. The model lets rows approach from
the gravel bend at 1.2 m/s, then allows time for the last walkers to
clear the finish. The exact gun time, mat, direction,
booths and catering truck are modeled. It illustrates the 5K only.

## Following the trail

The [Parks Foundation](https://laparksfoundation.org/laparks_events/griffith-park-half-marathon-5k-2/)
describes the earlier ranger station venue. The [ranger station](https://www.openstreetmap.org/way/422130720)
and [picnic court](https://www.openstreetmap.org/way/1238452663) anchor
the scene. The visible 444 m combines the [gravel](https://www.openstreetmap.org/way/912906123)
and [dirt](https://www.openstreetmap.org/way/780797099) trails. Map data
© [OpenStreetMap contributors](https://www.openstreetmap.org/copyright),
ODbL 1.0. The modeled mat is at (−3318.0, +8839.4) metres in the LA grid.
The rest of the lap is off screen.

The trail width and the crowns near it are estimates from
[USGS 3DEP](https://s3-us-west-2.amazonaws.com/usgs-lidar-public/CA_LosAngeles_1_B23/ept.json)
and the red and near-infrared bands of the
[May 2024 USDA survey](https://apps.geo.fpac.usda.gov/geo-imagery/rest/services/naip/conus_naip/ImageServer/16280).
The western spur, one parking strip and the distant continuation of the
trail would cross two simplified [regional road](../../tools/terrain/LA_REGIONAL_ROADS.md)
segments. The [checks](../../src/lagprtests.blood) keep the visible course
edge over 12 m from those centerlines and verify timing, spacing, clipping,
printable frames and rewind. For the same February storm farther south,
visit [Buena Park](BUENALOOP.md).
