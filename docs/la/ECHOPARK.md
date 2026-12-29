# Swans at Echo Park Lake

<a href="https://xberenguer.github.io/mini-world-blood/la/#view=1798408836217,-1585000,2200000,15000"><picture><source media="(prefers-reduced-motion: reduce)" srcset="../gallery/la-swans.webp"><img src="../gallery/la-swans.gif" alt="Boats and fountain spray near the east bank of Echo Park Lake" width="100%"></picture></a>

Map data © [OpenStreetMap contributors](https://www.openstreetmap.org/copyright) · [ODbL 1.0](https://opendatacommons.org/licenses/odbl/1-0/) · [Survey credits](SOURCES.md)

Watch the little V-shaped wakes leave the boathouse on the east bank. The tall spray marks the middle of the lake. By the northwest path, summer flowers fill the narrow inlet. At night the boats trail reflections across the water.

The wide camera is `(-1574, 2160, 4)` in metres east and north of City Hall with zoom last. The integrated viewer takes UTC milliseconds, offsets in millimetres and zoom in thousandths. The first line shows the whole park. The next three move to the pier and the last one visits the lotus bed.

```sh
./projector --la-view 1798408836217 -1574000 2160000 4000
./projector --la-view 1792121400000 -1575000 2204000 26000
./projector --la-view 1792207800000 -1575000 2204000 26000
./projector --la-view 1798426884121 -1575000 2204000 26000
./projector --la-view 1783796400000 -1664000 2355000 28000
```

| Los Angeles time in 2026 | What changes |
| --- | --- |
| July 11 at noon | Pink blooms near the path on the [Lotus Festival weekend](https://lastormwaterblog.org/blog/2026/06/summer-staycations-las-lakes/). Flower positions and the growth curve are estimates. |
| July 31 at 8:30 PM · `1785555000000` | The [new programmable lights](https://wheelfunrentals.com/echo-park-swan-boat-night-rides-get-a-colorful-upgrade-with-all-new-programmable-lights/) run red, white and blue through September 7. |
| October 15 and 16 at 8:30 PM | Blue gives way to green and purple. [Floating lanterns](https://wheelfunrentals.com/ca/los-angeles/echo-park/about/press-releases/echo-park-lake-debuts-an-all-new-halloween-swan-boat-experience-with-ghoulishly-green-and-purple-lights-and-floating-jack-o-lanterns-every) stay near the pier all October. The eight blue evenings follow [the Dodgers' completed postseason games](https://statsapi.mlb.com/api/v1/schedule?sportId=1&teamId=119&startDate=2026-10-01&endDate=2026-10-31&gameTypes=F,D,L,W) on October 3, 4, 6, 7, 11, 12, 14 and 15. |
| December 27 at 7:01 PM | The [red and white display](https://wheelfunrentals.com/echo-park-swan-boats-by-wheel-fun-rentals-transforms-into-candy-cane-lane-for-a-magical-holiday-experience-in-los-angeles/) runs December 5–30. |
| December 28 at midnight · `1798444800000` | Only moored swans remain. |

Each announced lighting program applies once. For the fountain and both piers together use `(-1585, 2200, 15)`. The other downtown ride is [Angels Flight](ANGELSFLIGHT.md).

## Operating calendar

[Wheel Fun Rentals](https://wheelfunrentals.com/ca/los-angeles/echo-park/contact/) lists 9 AM starts, [LED rides](https://wheelfunrentals.com/ca/los-angeles/echo-park/night-rides/) from sunset and a last rental one hour before closing. Its winter calendar runs November 2, 2026 through March 5, 2027 with 10 PM closing. March 6 through September 6 runs to 11 PM. September 7 through October 31 runs to 10 PM Monday through Thursday and 11 PM Friday through Sunday and holidays. The [model](../../src/laechotrips.blood) reuses those seasonal boundaries in other years, treats November 1 as winter and uses the shared US holiday approximation.

The replay starts rentals at the [March 3, 2018 opening](https://wheelfunrentals.com/ca/los-angeles/echo-park/about/press-releases/wheel-fun-rentals-opens-swan-boat-rentals-echo-park-lake-balboa) and estimates sunset closing until June 2019. The operator reported [summer night rides becoming permanent](https://wheelfunrentals.com/press-swan-night-rides/) that September. No launches run during the full days of the [March 2021 park closure](https://cityclerk.lacity.org/onlinedocs/2021/21-0362_misc_08-12-21.pdf#page=86) through May 25, before the [May 26 reopening](https://www.latimes.com/homeless-housing/story/2021-05-19/echo-park-lake). Actual service interruptions during storms remain unknown.

Four-minute booking slots, weekday gaps, passenger groups, paths, lantern placement and the fountain's 6 AM to rental-close run are simulated. A trip makes three circuits in 56 minutes with four minutes left for returning the boat. The [boat bodies](../../src/laechoswans.blood), spray and shadows use the shared projection and local solar clock.

## Optional rain and wind

[Wheel Fun Rentals](https://wheelfunrentals.com/ca/los-angeles/echo-park/echo-faq)
gives a dispatch limit above 15 mph. The simulation uses a nearby gust
when available, otherwise sustained wind. A hold requires observed rain
at both launch and playback, so dry or missing playback restores the
ordinary schedule. This models possible gaps in rentals. The operator
has not confirmed closures for the dates below.

[Downtown USC station CQT](https://mesonet.agron.iastate.edu/cgi-bin/request/asos.py?station=CQT&data=all&sts=2024-02-04T08%3A00Z&ets=2024-02-06T08%3A00Z&tz=Etc%2FUTC&format=onlycomma&latlon=yes&missing=M&report_type=3%2C4)
is about 6.2 km from the pier. The following replays sample the latest
report at each launch on February 4–5, 2024. Example inputs use a rain
fraction and the downwind vector in m/s. The last value marks the held slots.

| UTC ms | CQT report | `echo_weather` inputs |
|---|---|---|
| `1707094560000` | Heavy rain, east 10 kt gusting 17 | `(1.0, -5.1444,0.0,16383)` |
| `1707105360000` | Heavy rain, 120° at 6 kt gusting 15 | `(1.0, -2.6731,1.5433,1023)` |
| `1707170160000` | Rain, 100° at 3 kt | `(0.55, -1.5199,0.2680,0)` |

At 19:56 PST the four oldest slots used the 19:00 report with no gust.
Boats from those departures can still be on the lake. The 19:19 report
brings gusts of 16 kt, pausing the ten later slots.

Replace the existing `la_echo_boats` call in the moving layer with
`la_echo_weather(mut frame.surface,frame.depth,v,frame.light,ms,echo_weather(rain,east,north,holds))`.
Start `holds` at `0u16`. Only during observed rain, for each
`age in 0i32..14`, sample the pier at (−1572.8, 2199.9) and UTC ms
`echo_launch(v,ms,age)`. Skip zero timestamps. Cache by that timestamp
and report edition. Set `holds|=1u16<<age.to_u16()` when
`echo_wind_hold(launch_rain,speed_mps)` is true. Convert knots by
multiplying by 1852/3600. Unknown wind gives no added drift.

The [rain rings](https://doi.org/10.1017/S0022112088003301) represent
clusters of impacts. Their sizes, cadence and fountain mist are illustrative.
At 1.6× and up, 656 eight-metre squares clear shorelines by 2.8 m
and dock or bridge axes by 4.2 m. The lotus bed stays clear in season.
The wind response uses the existing plume height and caps the driving
speed at 4.75 m/s to keep its spray close to the center of the lake.
Try `./projector --la-view 1707094560000 -1585000 2200000 7000`
then advance 200 ms and rewind. Use the same view at `1707105360000`
for the illuminated fleet.

## Registration

[Park](https://www.openstreetmap.org/way/161705352), [lake and island](https://www.openstreetmap.org/relation/3250889), [boathouse](https://www.openstreetmap.org/way/419958791), [fountain](https://www.openstreetmap.org/node/2653179104), paths and docks are © [OpenStreetMap contributors](https://www.openstreetmap.org/copyright), [ODbL 1.0](https://opendatacommons.org/licenses/odbl/1-0/). The [numeric map](../../src/laechomap.blood) retains the source rings, quantized to 1/16 m. The island remains dry and its [bridge](https://www.openstreetmap.org/way/60515849) carries no visitors. The input water area was 56,054.4 m². Rounding changed it by 1.7 m². The December 28, 2026 20:36:08 UTC Overpass response for bounds `34.0680,-118.2660,34.0790,-118.2540` had SHA-256 `503693e6ba792d7f2ce38f365b39ec1083dcb7fda1230e7053f70cccaec4eda5`.

The [USGS B23 point cloud](https://s3-us-west-2.amazonaws.com/usgs-lidar-public/CA_LosAngeles_1_B23/ept.json) supplied 188,735 local returns through level 10 in the rectangle (−1708, 1820) to (−1436, 2497) m. Median water elevation was 117.37 m. Spray reached 141.98 m. Near county footprint 2009969, the arcade, ridge and tower rose about 3.3, 6 and 11.4 m. The [historical society](https://www.historicechopark.org/blog-1-2/echo-park-lake) describes the 1932 Spanish design and lotus bed. The [198 crowns](../../src/laechogrove.blood) are canopy estimates from local height peaks above nearby ground. Palm forms, colors and tile detail are illustrative.

Call `la_echo_park` before roads and `la_echo_boats` after building depth. The [focused tests](../../src/laechotests.blood) cover the calendar, sunset, clearance, shadows, depth, clipped pans, rewind and printable output. Run them with `blood test --release --guard -k "LA Echo Park"`.
