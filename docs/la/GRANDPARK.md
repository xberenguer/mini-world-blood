# A walk across Gloria Molina Grand Park

<a href="https://xberenguer.github.io/mini-world-blood/la/#view=1798790391000,-206000,157000,4300"><img src="../gallery/la-park.webp" alt="New Year’s Eve lighting across Grand Park at City Hall" width="100%"></a>

Map data © [OpenStreetMap contributors](https://www.openstreetmap.org/copyright) · [ODbL 1.0](https://opendatacommons.org/licenses/odbl/1-0/) · [Survey credits](SOURCES.md)

Between the Music Center and City Hall, follow the warm handrails past the terraced fountain. The paired olive rows mark the former Olive Street alignment. At lunch the line moves past the hatch of a food truck. After sunset the garden lights pick out individual crowns.

The wide camera is `(-244, 188, 5)` in metres east and north of City Hall, then zoom. The integrated viewer takes UTC milliseconds, offsets in millimetres and zoom in thousandths. The first two commands show an ordinary evening and New Year's Eve. The last two move closer to the Event Lawn.

```sh
./projector --la-view 1798426884121 -244000 188000 5000
./projector --la-view 1798788750000 -244000 188000 5000
./projector --la-view 1798788750000 -95000 72000 18000
./projector --la-view 1798790400000 -95000 72000 18000
```

| Time in Los Angeles | Other views |
| --- | --- |
| Tuesday, December 29, 2026 at 12:30 PM | `1798576200000 -340000 265000 24000` visits [EATS](https://grandparkla.org/eats) in Olive Court, Tuesdays through Thursdays from 11 AM to 2 PM. |
| October 24, 2026 at 7 PM | `1792893600000 -244000 188000 5000` follows the [Día de los Muertos exhibition](https://grandparkla.org/diadelosmuertos). Seventeen pools of candlelight stand in for the altars. The program runs October 24 through November 2, 8 AM to 9 PM. |
| December 27, 2026 at 7:01 PM | `1798426884121 -380000 306000 15000` shows the lower play water, benches and steps. |
| February 2, 2020 at 7:10 PM | `1580699400000 -380000 306000 15000` shows a reconstruction of the earlier upper display. |

The park [opens daily](https://grandparkla.org/visit/) from 5:30 AM to 10 PM. The [2026 NYELA announcement](https://pressroom.musiccenter.org/news-releases/gloria-molina-grand-parks-nyela-counts-down-to-2027-and-celebrates-15-years-of-community-culture-and-connection) extends activity from 8 PM on December 31 until 1 AM on January 1. It places stages on blocks two and four, with more than 30 food vendors on block three. The [official set times](https://grandparkla.org/nyela) cue the modeled stage lights. From 11:55 PM to 12:02 AM the stage lights dim and phone screens appear as attention turns to City Hall. Both special programs apply once. Crowd sizes, positions, light patterns and queues are simulated.

## Lighting and water

[Lighting Design Alliance](https://www.lightingdesignalliance.com/portfolio-item/grand-park/) describes pole, plaza and landscape lighting. [Intense Lighting](https://intenselighting.com/solutions/project-spotlight/grand-park) documents the warm handrails, and [RIOS](https://www.rios.com/projects/grand-park/) the pink furniture. The 59 park lamps have estimated placements along paths, at least 12 m from existing road fixtures.

[The fountain contractor](https://www.raymondgroup.com/blog/arthur-j-will-memorial-fountain-2/) describes a 50 ft spray, 6 ft fall and 79 lower jets. The [park FAQ](https://grandparkla.org/faq/) lists the splash pad as open. Its 8 AM to 8 PM pump cycle and nozzle spacing are modeled. [The park's maintenance notice](https://www.sotwe.com/GrandPark_LA) reports an August 31 to September 4 pause in 2026. The notice survives in a public mirror.

The park's older fact sheet reported the upper display out of service. Its original link has since stopped working. The replay models the early display from the [2012 rededication](https://www.prnewswire.com/news-releases/gloria-molina-joins-civic-artistic-and-community-leaders-to-celebrate-grand-park-opening-163898056.html) through the [February 2020 photograph](https://www.flickr.com/photos/58871852%40N08/49488294013/). The cutoff is a simulation choice. An exact closure or reopening date remains unverified.

## Location checks

[Park](https://www.openstreetmap.org/way/161929504), [fountain](https://www.openstreetmap.org/way/262726222), [splash pad](https://www.openstreetmap.org/way/465005429), lawns, flags and paths are © [OpenStreetMap contributors](https://www.openstreetmap.org/copyright) under [ODbL 1.0](https://opendatacommons.org/licenses/odbl/1-0/). The [December 29, 2026 query](https://api.openstreetmap.org/api/0.6/map.json?bbox=-118.2490,34.0530,-118.2422,34.0579) returned SHA-256 `e646c95a6fa4f7e17648d89bb0d4e3d99ddfd733fec967df26404b9d56292c94`. The [numeric map](../../src/lagrandmap.blood) keeps 89 clipped footways, 32 stair segments and 12 walking routes in 1/16 m units.

[USGS 3DEP B23](https://s3-us-west-2.amazonaws.com/usgs-lidar-public/CA_LosAngeles_1_B23/ept.json) supplied 170,392 points inside the park on November 21, 2023. Terrace levels rise about 1.6, 3.2 and 5.2 m above the pad. Of 179 likely crowns outside Olive Court, 169 passed a vegetation check using [USDA NAIP](https://apps.geo.fpac.usda.gov/geo-imagery/rest/services/naip/conus_naip/ImageServer) window 16245 from May 6, 2024. The 90th percentile of NDVI within 4.6 m had to reach 0.12. The court's 16 olives are placed separately.

[Shared rendering](../../src/lagrand.blood) puts the park before roads, caches fixed details after building relief, then animates the remaining foreground. Movement yields to an optional daytime background while it contributes. [Focused checks](../../src/lagrandtests.blood) run with `blood test --release --guard -k "LA Grand Park"`. Continue to [Angels Flight](ANGELSFLIGHT.md), [Echo Park Lake](ECHOPARK.md) or [Union Station](UNIONSTATION.md).
