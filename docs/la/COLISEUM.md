# Los Angeles Memorial Coliseum

<a href="https://xberenguer.github.io/mini-world-blood/la/#view=1793501280000,-4207000,-4353000,7000"><img src="../gallery/la-coliseum.webp" alt="The Coliseum field illuminated during the October 31 home game" width="100%"></a>

Map data © [OpenStreetMap contributors](https://www.openstreetmap.org/copyright) · [ODbL 1.0](https://opendatacommons.org/licenses/odbl/1-0/) · [Survey credits](SOURCES.md)

Return to October 31, 2026 at 7:48 PM Pacific. The rim lights are on, the squads break from huddles on the sunken field and a flame rises above the central arch. Compare the same seats in December sunshine and on a quiet evening.

The overview is `(-4207, -4353, 7)`, metres east and north of City Hall followed by zoom. These commands use UTC milliseconds, offsets in millimetres and zoom in thousandths. The first camera frames Exposition Park. The last two look across midfield and up to the cauldron.

```sh
./projector --la-view 1793501280000 -4207000 -4353000 2350
./projector --la-view 1793501280000 -4207000 -4353000 7000
./projector --la-view 1798574835000 -4207000 -4353000 6000
./projector --la-view 1798428735000 -4207000 -4353000 7000
./projector --la-view 1793501280000 -4221000 -4353000 23000
./projector --la-view 1793501280000 -4034000 -4328000 40000
```

## Seven home dates

[USC Athletics](https://usctrojans.com/sports/football/schedule/2026) reports these games at the Coliseum. Each linked box score supplies the Pacific kickoff, elapsed duration and attendance used by the [stadium clock](../../src/lacoliseum.blood).

| 2026 date | Visitor | Kickoff | Minutes | Attendance |
| --- | --- | --- | ---: | ---: |
| Aug 29 | [San José State](https://usctrojans.com/sports/football/stats/2026/san-jos-state/boxscore/35264) | 12:01 PM | 190 | 51,144 |
| Sep 4 | [Fresno State](https://usctrojans.com/sports/football/stats/2026/fresno-state/boxscore/35209) | 6:05 PM | 183 | 53,014 |
| Sep 12 | [Louisiana](https://usctrojans.com/sports/football/stats/2026/louisiana/boxscore/35210) | 8:01 PM | 189 | 60,019 |
| Sep 26 | [Oregon](https://usctrojans.com/sports/football/stats/2026/oregon/boxscore/35253) | 4:35 PM | 218 | 75,500 |
| Oct 3 | [Washington](https://usctrojans.com/sports/football/stats/2026/washington/boxscore/35254) | 4:35 PM | 212 | 59,136 |
| Oct 31 | [Ohio State](https://usctrojans.com/sports/football/stats/2026/ohio-state/boxscore/35255) | 4:32 PM | 216 | 70,810 |
| Nov 21 | [Maryland](https://usctrojans.com/sports/football/stats/2026/maryland/boxscore/35256) | 3:25 PM | 190 | 53,694 |

[USC’s game day guide](https://viterbiadmission.usc.edu/2026/gameday-a-viterbi-students-guide-to-usc-football/) describes the fourth-quarter torch. The [simulation](../../src/lacoliseumlife.blood) estimates that interval as the last quarter of elapsed time, roughly 7:14–8:08 PM for the October 31 game. Halftime occupies 45–54% of elapsed time. Spectators begin arriving 105 minutes before kickoff and leave over the half hour after play. These times, lighting cues, crowd distribution and anonymous 39-second plays are illustrative. These games do not repeat automatically.

## A Saturday race before the February 2024 storm

| Saturday, race in progress | Sunday, the same time |
| --- | --- |
| <a href="https://xberenguer.github.io/mini-world-blood/la/#view=1707012960000,-4207000,-4353000,7000,wx"><picture><source media="(prefers-reduced-motion: reduce)" srcset="../gallery/weather-la-clash.webp"><img alt="Stock cars circling the temporary oval under lights on Saturday" src="../gallery/weather-la-clash.gif"></picture></a> | [![The dark oval in the rain on Sunday](../gallery/weather-la-rainout.webp)](https://xberenguer.github.io/mini-world-blood/la/#view=1707099360000,-4207000,-4353000,7000,wx) |

Select either view, then press **Play**. [Weather sources](../world/OBSERVATION-SOURCES.md) · [Still frame](../gallery/weather-la-clash.webp)

Compare 6:16 PM PST on February 3 and 4. The [Coliseum](https://www.lacoliseum.com/events/nascarclash-2024/) and [race organizer](https://www.nascar.com/news-media/2024/02/03/cup-series-2024-la-coliseum-clash-schedule/) moved both Sunday races to Saturday night because of the severe weather forecast. The qualifying heats and last-chance race were canceled. The temporary oval is quiet on Sunday. The [nearby CQT station](https://mesonet.agron.iastate.edu/cgi-bin/request/asos.py?station=CQT&data=wxcodes&data=vsby&data=p01i&year1=2024&month1=02&day1=04&hour1=01&minute1=44&year2=2024&month2=02&day2=05&hour2=02&minute2=18&tz=UTC&format=onlycomma&report_type=3&report_type=4) reported dry conditions at 5:47 PM Saturday and heavy rain with mist at 5:50 PM Sunday.

With the public LA surveys and regional reports, use the first two views for that comparison. Next try the Saturday break at 5:47 PM, the second race at 7:46 PM and the wider district.

```sh
./projector --la-weather 1707012960000 -4207000 -4353000 7000
./projector --la-weather 1707099360000 -4207000 -4353000 7000
./projector --la-weather 1707011220000 -4207000 -4353000 7000
./projector --la-weather 1707018381000 -4207000 -4353000 7600
./projector --la-weather 1707012960000 -4207000 -4353000 2350
```

- [Revised practice](https://www.hendrickmotorsports.com/news/2024/2/3/clash-at-the-coliseum-moves-to-saturday-night) began at 2:35 PM. The [race log](https://www.jayski.com/nascar-cup-series/2024-nascar-cup-series-clash-at-the-coliseum-race-page/) records the first green flag at 5:09 PM, a break at 5:39 and cars rolling again at 5:54. The [Cup scoring sheet](https://www.jayski.com/wp-content/uploads/sites/31/2024/2/3/124S1_UNOFFRES.pdf) lists 23 starters and 151 laps after overtime. The [clock](../../src/laclashclock.blood) uses elapsed wall time including the break.
- The [Mexico Series timing sheet](https://fast-mag.com/mag/wp-content/uploads/2024/02/NASCARMxKingTacoBatallaenelColiseo.pdf) lists 21 runners, a 7:25:34 PM start and 51 minutes 53.558 seconds for the winner. Both sheets retain the original Sunday headings. Their Saturday print times and the [race report](https://www.nascar.com/news-media/2024/02/03/mexico-series-2024-la-coliseum-clash/) confirm the change. The last restart came with seven laps remaining.
- The [modeled quarter mile](../../src/laclash.blood) fits two 29 m radius bends and two 110.06 m straights inside the surveyed bowl. The bank follows the [2.5° estimate](https://www.hendrickmotorsports.com/news/2025/1/26/bowman-gray-stadium-los-angeles-coliseum-nascar-clash-2025-track-compairson). Accounts of the [small infield](https://www.hotrod.com/news/nascar-la-coliseum-quarter-mile) and [marked service spaces](https://www.thedrive.com/accelerator/44194/nascars-clash-at-the-la-coliseum-threw-out-all-tradition-it-worked) inform the layout. A [Sunday report](https://www.reddit.com/r/NASCAR/comments/1aj33e9/) describes the inner walls coming down.
- Only these two local dates use the oval. This window, the timing of removal, car positions, practice rotations, pace laps, signals, lamps and sparse crowd are illustrative. The model keeps the existing survey and shows anonymous cars. The calendar works offline. The optional weather replay supplies local sky and rain.

## Field and stands

- The [field](https://www.openstreetmap.org/way/119353446) gives the local center `(-4221.286, -4352.819)` and long axis `(0.999940, -0.010999)`. The [cauldron](https://www.openstreetmap.org/node/12103189300) marks the east end. December 29, 2026 UTC extract, © [OpenStreetMap contributors](https://www.openstreetmap.org/copyright), [ODbL 1.0](https://opendatacommons.org/licenses/odbl/1-0/).
- The South building grid’s body 1548 supplies the bowl outline. Each five-degree sample records the inner and outer edges to a sixteenth of a metre. The model keeps the existing high club roof. [USGS 3DEP B23](https://s3-us-west-2.amazonaws.com/usgs-lidar-public/CA_LosAngeles_1_B23/ept.json) gives a median field elevation of 42.53 m against nearby streets around 55 m and informs the slope between edges, low east terrace, lamp towers and board positions.
- The [venue guide](https://www.lacoliseum.com/wp-content/uploads/2024/12/Coliseum_Technical_Guide_Draft2024.pdf#page=8) places the field 40 ft 9 in below street level, the last row 115 ft 8 in above the field and the cauldron 123 ft 6 in above street level. The [plain football layout](../../src/lacoliseumfield.blood) uses the 360 × 160 ft playing surface and [college markings](https://ncaaorg.s3.amazonaws.com/championships/sports/football/rules/PRMFB_RulesBook.pdf) outside the racing weekend. The [seating chart](https://usctrojans.com/documents/download/2025/2/19/usc-trojans-football-seating-chart-map.pdf) informs 27 wedges with illustrative rows, aisles and portals.
- The [peristyle restoration account](https://www.lacoliseum.com/watch-the-coliseum-peristyle-restoration-in-real-time/) describes the central arch and six bays on either side. The [west display](https://usctrojans.com/news/2025/8/27/features-new-videoboard-expanded-concessions-offerings-highlight-enhanced-game-day-experience-at-the-coliseum-for-2025-usc-football-season) presents its rear support frame to this camera. All [structures and lights](../../src/laperistyle.blood) are original geometry.

Run `blood test --release --guard -k "LA Coliseum"` for the [football](../../src/lacoliseumtests.blood) and [race weekend](../../src/laclashtests.blood) checks. South and Civic public grids passed 1,029 ASCII draws over 343 moments. Continue to [holiday ice at L.A. Live](PEACOCKPLACE.md) or [Walt Disney Concert Hall](CONCERTHALL.md).
