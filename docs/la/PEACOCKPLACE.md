# Holiday ice at L.A. Live

<a href="https://xberenguer.github.io/mini-world-blood/la/#view=1798428735000,-2136000,-1032000,20000"><picture><source media="(prefers-reduced-motion: reduce)" srcset="../gallery/la-holiday.webp"><img src="../gallery/la-holiday.gif" alt="Skaters circling the holiday tree at L.A. Live" width="100%"></picture></a>

Map data © [OpenStreetMap contributors](https://www.openstreetmap.org/copyright) · [ODbL 1.0](https://opendatacommons.org/licenses/odbl/1-0/) · [Survey credits](SOURCES.md)

On the evening of December 27, watch the inner pair glide around the tree as faster skaters pass outside them. Across the walkway, the holiday market is in its final hours. Revisit the same spot a day later for skating alone, then return in January for the six permanent towers and pedestrian plaza.

The camera is `(-2136, -1032, 20)`, metres east and north of City Hall followed by zoom. These commands use UTC milliseconds, offsets in millimetres and zoom in thousandths.

```sh
./projector --la-view 1798428735000 -2136000 -1032000 20000
./projector --la-view 1798515135000 -2136000 -1032000 28000
./projector --la-view 1799379135000 -2136000 -1032000 28000
```

## Winter 2026–27

The [venue calendar](https://www.lalive.com/events/detail/holiday-ice-26-27) gives Pacific hours. The [ticketing schedule](https://bucketlisters.com/experience/la-kings-holiday-ice-festival-at-la-live) specifies 90-minute sessions and early closing on both holiday eves.

| Dates | Ice | Market |
| --- | --- | --- |
| Nov 27–Dec 18 | 5 PM–12:30 AM | 5 PM–10 PM |
| Dec 19–27 | 3 PM–12:30 AM, ending 10:30 PM on Dec 24 | 3 PM–10 PM |
| Dec 28–Jan 3 | 3 PM–12:30 AM, ending 10:30 PM on Dec 31 | Closed |

[Simulation](../../src/lalive.blood) spaces sessions two hours apart, leaving half-hour breaks. The late session retains the same skaters after midnight. A January 4 replay at 12:29 AM still has ice. At 12:30 the seasonal installation leaves the scene. This one season has no automatic annual repeat. Session spacing, setup, removal, skaters and light sequences are modeled.

## Registration

- The [organizer’s announcement](https://www.lalive.com/news/detail/la-kings-holiday-ice-festival-presented-by-coca-cola-debuts-at-la-live-transforming-downtown-la-into-a-premier-holiday-destination) gives the rink area, 62-foot tree and 21,000-square-foot village. A 24 × 38 m rectangle with 4.1 m rounded corners approximates 9,660 ft². Two rows of stalls suggest the market along the pedestrian court. Their positions are illustrative.
- [Peacock Place](https://www.openstreetmap.org/way/900850437) and [Chick Hearn Court](https://www.openstreetmap.org/way/13304133) are registered to the December 29, 2026 UTC extract, © [OpenStreetMap contributors](https://www.openstreetmap.org/copyright), [ODbL 1.0](https://opendatacommons.org/licenses/odbl/1-0/). The plaza centroid is at local `(-2136.283, -1032.108)`.
- [USGS 3DEP B23](https://s3-us-west-2.amazonaws.com/usgs-lidar-public/CA_LosAngeles_1_B23/ept.json) recorded 2,218 and 3,394 returns in the 46.6 × 48 m sample on October 22 and November 22, 2023 UTC. Both passes locate six towers. November’s level surface near 74.16 m and central peak near 94.1 m inform the ice and tree placement. These historical survey points do not establish this season’s floor plan.
- The [venue](https://www.lalive.com/visitor-center/about-la-live) describes the six 75-foot towers. The [installer](https://snadisplays.com/projects/l-a-live/) specifies curved 7.04 × 3.84 m displays. Original bands of light wash the plaza year round.

Run `blood test --release --guard -k "LA Peacock Place"` for [clock, movement, depth and replay checks](../../src/lalivetests.blood). The South and Civic public grids passed 1,029 ASCII draws over 343 moments. Continue to [the Coliseum](COLISEUM.md) or [Union Station](UNIONSTATION.md).
