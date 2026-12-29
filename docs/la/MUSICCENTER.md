# Jerry Moss Plaza and the Music Center

<a href="https://xberenguer.github.io/mini-world-blood/la/#view=1783741200000,-490000,392000,14000"><picture><source media="(prefers-reduced-motion: reduce)" srcset="../gallery/la-music.webp"><img src="../gallery/la-music.gif" alt="Dancers on Jerry Moss Plaza during a July evening" width="100%"></picture></a>

Map data © [OpenStreetMap contributors](https://www.openstreetmap.org/copyright) · [ODbL 1.0](https://opendatacommons.org/licenses/odbl/1-0/) · [Survey credits](SOURCES.md)

Start on July 10, 2026 at 8:40 PM Pacific. Follow the light across the dancers between the circular Mark Taper Forum and the curved roof of the Dorothy Chandler Pavilion. Compare July 3 at the same time to see the illuminated fountain. Revisit after the August 14 finale, then watch the outdoor tree light up on November 30.

```sh
./projector --la-view 1783741200000 -490000 392000 2350
./projector --la-view 1783741200000 -490000 392000 7000
./projector --la-view 1783136400000 -490000 392000 7000
./projector --la-view 1786780800000 -490000 392000 7000
./projector --la-view 1796089679000 -490000 392000 7000
./projector --la-view 1796089680000 -490000 392000 7000
./projector --la-view 1798574835000 -490000 392000 1000
```

The district camera is `(-490, 392, 2.35)` in metres east and north of City Hall followed by zoom. Commands take UTC milliseconds, millimetres and zoom in thousandths.

## The measured block

The public building grid previously joined the Forum to the arcades at roof level. The [shared relief](../../src/lamusicstage.blood) opens the courtyard and restores the reflecting pool, the [140-foot round theater](https://www.musiccenter.org/visit-explore/visit-explore/campus/mark-taper-forum/), the [Ahmanson Theatre](https://www.musiccenter.org/visit-explore/visit-explore/campus/ahmanson-theatre/) behind it and the [Pavilion’s curved roof and glass](https://www.musiccenter.org/visit-explore/visit-explore/campus/dorothy-chandler-pavilion/) across the plaza.

The [USGS 3DEP B23 survey](https://s3-us-west-2.amazonaws.com/usgs-lidar-public/CA_LosAngeles_1_B23/ept.json) gives 14,332 returns inside the three theaters and plaza on November 22 and December 4, 2023 UTC. Relative to the 123.5 m terrace, the Forum reaches 14.8 m, the Ahmanson roof 22.4 m and the two main Pavilion levels 29.3 m and 33.2 m. Materials, glazing and column spacing are approximations.

The [Forum](https://www.openstreetmap.org/way/24907830), [pool](https://www.openstreetmap.org/way/398076996), [Ahmanson](https://www.openstreetmap.org/way/24907835), [Pavilion](https://www.openstreetmap.org/way/425993512), [plaza](https://www.openstreetmap.org/way/205862184), [fountain](https://www.openstreetmap.org/way/1074067462) and [steps](https://www.openstreetmap.org/way/386521853) correspond to the December 29, 2026 UTC extract, © [OpenStreetMap contributors](https://www.openstreetmap.org/copyright), [ODbL 1.0](https://opendatacommons.org/licenses/odbl/1-0/).

## After dusk

The Music Center describes [20 Australian willows, restored globe fixtures and two plaza screens](https://www.musiccenter.org/visit-explore/visit-explore/campus/jerry-moss-plaza/). The [garden](../../src/lamusicplaza.blood) uses the four mapped rows of five. The foreground roof hides the southern rows from this angle. Five moving banks represent the [fountain’s 280 jets and 140 colored lights](https://larchmontchronicle.com/14680-2/). The model assumes a daily 10 AM to 9 PM cycle after the August 2019 renovation, interrupted by plaza events and the winter tree. Pump hours and colors are illustrative.

The [2026 Dance DTLA announcement](https://pressroom.musiccenter.org/news-releases/the-music-centers-dance-dtla-returns-as-the-ultimate-free-friday-night-dance-party-under-the-stars-in-downtown-l-a) lists June 26, July 10, 17, 24 and 31, and August 7 and 14 from 7 to 11 PM. June 26 starts with a 5 PM screening. The [dance floor](../../src/lamusiclife.blood) models an opening half-hour lesson followed by pairs turning under moving lights. Crowd size, staging and abstract colors are invented.

The [county tree ceremony](https://www.musiccenter.org/tickets-free-events/tmc-arts/l-a-county-holiday-tree-lighting) was scheduled for November 30, 2026 from 5 to 7 PM. A [weather update](https://www.funwithkidsinla.com/event-details/l-a-county-tree-lighting-ceremony) moved the market and ceremony indoors and gave an approximate 5:48 PM outdoor lighting for the 50-foot tree. The simulation uses that minute, an estimated plaza position and evening lights through December 31. Neither event repeats in another year.

Run `blood test --release --guard -k "LA Music Center"` for the [calendar, depth, replay and movement checks](../../src/lamusictests.blood). Public-map checks passed 585 ASCII draws over 195 views and times. In the daylight overview the campus changed 314 character cells at 1× and 1,610 at 2.35×. Continue east across Grand Avenue to [Gloria Molina Grand Park](GRANDPARK.md).
