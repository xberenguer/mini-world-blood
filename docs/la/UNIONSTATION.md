# Two trains at Union Station

<a href="https://xberenguer.github.io/mini-world-blood/la/#view=1798606566000,755000,242000,22000"><picture><source media="(prefers-reduced-motion: reduce)" srcset="../gallery/la-union.webp"><img src="../gallery/la-union.gif" alt="Two A Line trains leaving Union Station in opposite directions" width="100%"></picture></a>

Map data © [OpenStreetMap contributors](https://www.openstreetmap.org/copyright) · [ODbL 1.0](https://opendatacommons.org/licenses/odbl/1-0/) · [Survey credits](SOURCES.md)

At 8:54:42 PM Pacific on December 29, 2026, two light rail trains share the island before their modeled 8:56 departures. Watch for red tail lamps, the amber strip along the platform edge and people changing places by the cab. The second view catches the trains pulling apart.

The close camera is `(755, 242, 25)` in local metres east and north of City Hall, then zoom. The integrated viewer takes UTC milliseconds, offsets in millimetres and zoom in thousandths.

```sh
./projector --la-view 1798606482000 755000 242000 25000
./projector --la-view 1798606573000 755000 242000 15000
./projector --la-view 1798574835000 755000 242000 19000
./projector --la-view 1798798331000 755000 242000 20000
./projector --la-view 1798884731000 755000 242000 20000
```

The third view is the 12:07 PM weekday stop. The last pair compares January 1 and 2 at 2:12 AM. Only the first night has [extra service for the Tournament of Roses](https://thesource.metro.net/go-metro-to-the-tournament-of-roses-and-the-rose-bowl-to-kick-off-2027/).

## How the scene works

- [Metro’s December 13, 2026 passenger timetable](https://cdn.beta.metro.net/wp-content/uploads/2026/12/10164832/801_tt_12-13-26.pdf) gives approximate times and a one to two minute pause for crew changes, checks and cleaning. The [clock](../../src/launionclock.blood) treats the minute as departure and allows 90 seconds. Peak spacing is eight minutes, typical daytime spacing ten and late spacing twenty. Saturdays, Sundays and the six listed holidays have a separate pattern. The overnight extension is specific to 2026–27. Its cadence, transitions and extra trips are estimates.
- The scene uses the current pattern from the [June 2023 opening of the Regional Connector](https://www.metro.net/about/media-relations/l-a-metros-regional-connector-transit-project-set-to-open-june-16/) onward. It is an independent simulation. Real maintenance, assignments and delays vary. No live data, GTFS feed, logos or livery ship here. The [operator’s developer terms](https://developer.metro.net/terms-conditions/) apply separately to its data services.
- The [station map](https://www.unionstationla.com/wp-content/uploads/2026/05/Los-Angeles-Union-Station-Map-5-2026.pdf) distinguishes the A Line from regional rail. Track 1 runs [south](https://www.openstreetmap.org/relation/6585128) and track 2 [north](https://www.openstreetmap.org/relation/2351005) at the [island](https://www.openstreetmap.org/way/104760390). The trains fade at the viaduct approaches. The adjoining tracks carry no assumed regional assignments.
- [High-floor articulated cars](https://www.jorsa.or.jp/en/exports/detail.php?id=71) use [representative dimensions](https://enotrans.org/wp-content/uploads/2023/02/P3010-Kinkisharyio-LACMTA-2.pdf) of 27.13 m by 2.66 m with [two or three cars](https://foothillgoldline.org/wp-content/uploads/2024/10/SanDimasFactSheet-Fall-2024-rev4.pdf) per train. Running speeds, handoffs, passengers, lamps, parking stalls and colors are modeled.

## Registration and checks

[Track geometry](../../src/launion.blood), the [west path](https://www.openstreetmap.org/way/1212955337) and [Lot D](https://www.openstreetmap.org/way/904559062) come from © [OpenStreetMap contributors](https://www.openstreetmap.org/copyright), [ODbL 1.0](https://opendatacommons.org/licenses/odbl/1-0/), December 29, 2026 UTC. The [visitor map](https://www.unionstationla.com/wp-content/uploads/2026/02/Union-Station-Los-Angeles-Parking-Map-2026.pdf) confirms the lot. [USGS 3DEP B23](https://s3-us-west-2.amazonaws.com/usgs-lidar-public/CA_LosAngeles_1_B23/ept.json) supplied 3,829 returns within the 90 × 50 m station sample. The bed near 89.9 m and paving near 91.1 m set the boarding height. Local track centers shift up to 1.62 m to fit the measured platform and car clearance. The public building grid retains both access structures.

Run `blood test --release --guard -k "LA Union Station"` for the [focused checks](../../src/launiontests.blood). The shared renderer passed 1,029 printable public-map draws at 343 moments. At zoom 25, use the first replay above to inspect door and crew movement. Continue to [Grand Park](GRANDPARK.md) or [Peacock Place](PEACOCKPLACE.md).
