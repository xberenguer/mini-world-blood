# A meal by the Pacific

[Visit Back on the Beach](https://xberenguer.github.io/mini-world-blood/la/#view=1784406300000,-24976900,-2999900,32000)
on a Saturday just after lunch. Follow the pale shirt between tables.
A guest can linger for most of a visit. The server makes multiple passes.

<a href="https://xberenguer.github.io/mini-world-blood/la/#view=1784406300000,-24976900,-2999900,32000"><picture><source media="(prefers-reduced-motion: reduce)" srcset="../gallery/la-sand-lunch.webp"><img src="../gallery/la-sand-lunch.gif" alt="A server walks on sand between the Santa Monica cafe and occupied tables with blue parasols."></picture></a>

## Stay out after sunset

In Long Beach, [Gaucho's rooftop](https://xberenguer.github.io/mini-world-blood/la/#view=1784434380000,5176210,-32150620,28000)
opens later than the restaurant below. The canopy stands nearly four
metres above the deck. At the [Venice Whaler](https://xberenguer.github.io/mini-world-blood/la/#view=1784436875000,-20763000,-8023900,25800),
look for a shorter terrace beside the tall room. Try the same view
[after closing](https://xberenguer.github.io/mini-world-blood/la/#view=1784453000000,-20763000,-8023900,25800).
The neighboring buildings keep their own clocks.

<a href="https://xberenguer.github.io/mini-world-blood/la/#view=1784434380000,5176210,-32150620,28000"><picture><source media="(prefers-reduced-motion: reduce)" srcset="../gallery/la-gaucho-terrace.webp"><img src="../gallery/la-gaucho-terrace.gif" alt="A lit open-air dining deck and the taller canopy at Gaucho Beach in Long Beach."></picture></a>

<a href="https://xberenguer.github.io/mini-world-blood/la/#view=1784436875000,-20763000,-8023900,25800"><img src="../gallery/la-whaler-roof.webp" alt="The open section of the Venice Whaler roof beside the taller room."></a>

## Which places are open?

The clock follows Pacific time, including daylight saving. The model
uses regular hours available in December 2026. It can replay the same
pattern on other dates. A holiday, event, private booking or temporary
closure can make an individual shift different in real life.

| Stop | What changes |
| --- | --- |
| [Back on the Beach](https://www.backonthebeachcafe.com/) | Tables on the sand. Weekends start an hour earlier and finish an hour later. |
| [Perry’s](https://www.perrysbeach.com/contact) at 1200, 2400 and 2600 | Seasonal daytime estimates. Limited space at 1200 keeps tables off the path. |
| [Mariasol](https://www.mariasol.com/contact) | Lunch begins at noon on weekdays and an hour earlier on weekends. |
| [The Albright](https://www.thealbright.com/) | Earlier weekend opening on the pier. |
| [Pier Burger](https://pierburger.com/) and [Bubba Gump](https://www.bubbagump.com/location/bubba-gump-santa-monica-ca/) | Separate window lights. Bubba Gump stays open later on Fridays and Saturdays. |
| [Big Dean’s](https://bigdeansoceanfrontcafe.com/) | A shorter Monday, plus a Thanksgiving closure. |
| [The Waterfront](https://www.thewaterfrontvenice.com/) | Thursday through Sunday. The ambiguous weekend start is modeled as noon. |
| [Sidewalk Cafe](https://www.thesidewalkcafe.com/contact) | An earlier weekend breakfast on Ocean Front Walk. |
| [Venice Whaler](https://whalerbeachbar.com/venice-location/) | Friday and Saturday service continues until 1 a.m. the following morning. |
| [The Strand House](https://www.thestrandhousemb.com/location/the-strand-house/) | The street-facing restaurant opens later on Mondays. Upstairs lounge hours are separate. |
| [Gaucho Beach](https://www.gauchobeach.com/hours-location) | Rooftop service starts at 4 p.m. |
| [Saltwater Deck](https://www.saltwaterdeck.com/) | Monday closure at Junipero. |
| [Belmont Brewing](https://www.belmontbrewing.com/) | Tray service stops at kitchen close. The room stays lit through the last shift. |

The [walk and cycle paths](BEACH-PATH.md) and outdoor seating occupy
different ground. Twelve sites have room for modeled seating, including
the two upper decks. A one-to-one match of chairs or human movements
would require operator data. Table turnover, party size, clothes, finishes,
furnishings and service movement here are illustrative. No customer data
is collected. [Beach seasonality](BEACH-VISITORS.md) influences activity
as a proxy. Rain and storms empty the terrace. Increasing winds and wet
ground reduce seating, with shade withdrawn before full closure.

## Survey and checks

[Map data © OpenStreetMap contributors](https://www.openstreetmap.org/copyright)
under [ODbL 1.0](https://opendatacommons.org/licenses/odbl/1-0/).
The December 30, 2026 snapshot supplies footprints and frontage edges.
The [County building packs](BASINBUILDINGS.md) supply fifteen registered
heights, including Pier Burger. Gaucho is missing from those packs.
The Whaler and Gaucho have local corrections from
[USGS CA Los Angeles 1 B23](https://www.fisheries.noaa.gov/inport/item/80274).

| Measured patch | Returns | Height over nearby ground | Split medians |
| --- | ---: | ---: | ---: |
| Gaucho deck | 217 | 4.14 m | 4.16 and 4.14 m |
| Gaucho upper cover | 421 | 8.03 m | 8.03 and 8.03 m |
| Whaler lower terrace | 494 | 3.21 m | 3.21 and 3.21 m |
| Whaler upper roof | 848 | 6.00 m | 6.00 and 6.01 m |

Heights are medians above classified ground outside the footprint.
Alternating returns test repeatability within each patch. This does
not establish centimetre accuracy. Upper roof limits, open sides, terrace
edges and service aisles are approximate. The renderer lowers only the
matching Whaler extrusion and its shadow. Other roofs keep their depth.

Run the [fixed query](../../tools/terrain/shore_food.osmql) with
Overpass and keep the JSON outside Git. With Python 3.10 or newer,
Shapely 2.1+, pyproj, NumPy and laspy with lazrs, compare a fresh
compilation with the checked-in metric outline table. The second check
uses a separate directory for the pinned public point cloud nodes.

```sh
python3 -B tools/terrain/shore_food.py "$SURVEY" "$MAPS" "$OUT/places.blood"
cmp "$OUT/places.blood" src/lacafeplaces.blood
python3 -B tools/terrain/shore_heights.py "$SURVEY" "$CACHE" --fetch
blood test --release --guard -k 'LA Beach'
```

Revisit hours and resurvey any new building before extending a patio.
Keep paths, taller blocks, pier movement and the loading side clear.
