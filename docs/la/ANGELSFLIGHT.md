# Passing on Bunker Hill

<a href="https://xberenguer.github.io/mini-world-blood/la/#view=1798408869700,-677355,-259460,16000"><picture><source media="(prefers-reduced-motion: reduce)" srcset="../gallery/la-bunker.webp"><img src="../gallery/la-bunker.gif" alt="Two orange rail cars passing halfway up Bunker Hill" width="100%"></picture></a>

Map data © [OpenStreetMap contributors](https://www.openstreetmap.org/copyright) · [ODbL 1.0](https://opendatacommons.org/licenses/odbl/1-0/) · [Survey credits](SOURCES.md)

At Angels Flight, two orange cars climb and descend together. Watch the pale roofs part at the middle of the hill. After dusk seven amber lights mark the path. The car taking the southern branch is Olivet. The northern one is Sinai.

Center the Los Angeles view at **−677.355 m east, −259.460 m north, zoom 16** relative to City Hall. The same camera tuple is `(-677.355, -259.460, 16)`. The integrated viewer's command takes UTC milliseconds, offsets in millimetres and zoom in thousandths.

```sh
./projector --la-view 1798408836217 -677355 -259460 16000
./projector --la-view 1798426884121 -677355 -259460 16000
./projector --la-view 1798444800000 -677355 -259460 16000
```

| Local time in Los Angeles | What to look for |
| --- | --- |
| December 27, 2026 at 2:00:36 PM | Olivet leaves Hill Street. Both cars reach the turnout about 37.5 seconds later. |
| December 27 at 7:01:24 PM | The two rows of lit windows cross under the wider hoops. |
| December 28 at midnight | Both cars rest in the passing loop. |
| December 31 at 2 PM · `1798754400000` | More riders gather at both ends for the [announced five-cent anniversary fare](https://mynewsla.com/life/2026/12/28/angels-flight-to-offer-5-cent-rides-to-mark-125th-anniversary/). |
| January 2, 2027 at 1 PM · `1798923600000` | The [anniversary talk](https://esotouric.com/event/angels-flight-125/) draws a group to the upper terrace between noon and 2 PM. |

[The railway](https://www.angelsflight.org/operations/) lists 6:45 AM to 10 PM daily, including weekends. Its lower entrance is opposite Grand Central Market at 351 South Hill Street. The upper station is at California Plaza, 350 South Grand Avenue. [LAist's Saturday account](https://laist.com/news/los-angeles-activities/angels-flight-railway-bunker-hill-downtown-la-history-william-campbell) describes early boarding. The [operator's booklet, pages 23 and 41](https://www.wildbell.com/wp-content/uploads/2025/01/afbooklet64.pdf#page=41) identifies today's passing sides, window differences and an average trip of 75 seconds.

The [simulation](../../src/laangelsclock.blood) uses that trip time, with gradual acceleration and braking. It estimates two, four or six departures in a quarter-hour depending on the day and time. Boarding groups, the extra anniversary traffic, empty moves and parking routine are modeled. Both public events apply once. The present service pattern starts in the replay on November 22, 2023, after the local lidar observations. Earlier dates show the resting cars. The [state's 2025 report, page 76](https://www.cpuc.ca.gov/-/media/cpuc-website/divisions/rail-safety-division/rtsb/cpuc-ssoa-annual-report-cy2025.pdf#page=76) records maintenance in fall 2024 without exact dates. Unconfirmed service interruptions are omitted.

## Measuring the incline

The [lower end](https://www.openstreetmap.org/way/27254600), [lower approach](https://www.openstreetmap.org/way/460638691), [southern](https://www.openstreetmap.org/way/322957619) and [northern](https://www.openstreetmap.org/way/454612615) branches, [upper approach](https://www.openstreetmap.org/way/460638690) and [121 steps](https://www.openstreetmap.org/way/277420965) come from the December 28, 2026 20:36:08 UTC Overpass snapshot, © [OpenStreetMap contributors](https://www.openstreetmap.org/copyright), [ODbL 1.0](https://opendatacommons.org/licenses/odbl/1-0/). The [upper building](https://www.openstreetmap.org/way/322957600) occupies only part of the plaza.

The [shared camera](../../src/laprojection.blood) uses UTM zone 11N. From the Hill Street track end at (−643.755, −286.067) m, the [route](../../src/laangels.blood) runs 85.72 m horizontally to (−710.955, −232.854) m. [Sener](https://www.group.sener/en/project/angels-flight-funicular/) lists a 298 ft guideway. The [National Register description, section 7](https://npgallery.nps.gov/GetAsset/85e2786a-1240-4b3e-8e84-7c92ea2c4558/#page=6) documents the 30-inch gauge, common middle rail, seven [light hoops](../../src/laangelsstation.blood), stepped windows and open uphill porch. Its historical measurements differ from those of the present route.

The [USGS Los Angeles B23 tile](https://www.sciencebase.gov/catalog/item/684e2580d4be0235a8ae0e17) is available as [point data](https://s3-us-west-2.amazonaws.com/usgs-lidar-public/CA_LosAngeles_1_B23/ept.json). Track returns within 1.8 m of the axis outside the [car roofs](../../src/laangelscars.blood) give an approximate 34.4% grade, close to the commonly quoted 33%. The fitted deck rises from about 88.5 to 118 m. Lamp returns cluster near 9, 20.6, 32.1, 50.7, 58.9, 67.6 and 75.9 m along the horizontal axis. The roof clusters near 39 m and 44 m occur in observations between 11:27 and 11:58 PM PST on November 21, 2023. That single night informs the resting pose.

Run `blood test --release --guard -k 'LA Angels Flight'` for the [five checks](../../src/laangelstests.blood). A focused Mac replay combined the first public building survey and the railway over a plain background. All 362 selections matched repeat and fresh draws and passed the printable ASCII check. Day and night trips changed at every half-second step over 75 seconds. On an otherwise empty frame the median cost of the railway before fitting was 9 µs at zoom 1, 0.31 ms at zoom 16 and below 0.1 µs outside the camera. These checks cover the layer in isolation from the host apps and the road renderer.

The next discovery is Echo Park Lake, northwest of downtown.

For the lake district, follow the [Echo Park swan boats](ECHOPARK.md).

Walk toward City Hall for the [illuminated paths of Gloria Molina Grand Park](GRANDPARK.md).
