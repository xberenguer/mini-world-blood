# The Grand LA

<a href="https://xberenguer.github.io/mini-world-blood/la/#view=1798408836217,-590000,155000,5450"><img src="../gallery/la-grand.webp" alt="The Grand across the avenue from the curved concert hall" width="100%"></a>

Map data © [OpenStreetMap contributors](https://www.openstreetmap.org/copyright) · [ODbL 1.0](https://opendatacommons.org/licenses/odbl/1-0/) · [Survey credits](SOURCES.md)

Across the avenue from [Walt Disney Concert Hall](CONCERTHALL.md), a silver hotel and a taller residential tower rise in steps over a pedestrian plaza. Start with the whole district. Compare the pair at noon and on the evening of December 31, then move closer to see clusters of windows go dark overnight.

```sh
./projector --la-view 1798574835000 -590000 155000 1000
./projector --la-view 1798574835000 -590000 155000 2350
./projector --la-view 1798770600000 -590000 155000 2350
./projector --la-view 1798770600000 -590000 155000 5000
./projector --la-view 1798428735000 -540000 112000 7000
./projector --la-view 1798367400000 -540000 112000 7000
```

The two-block overview is `(-590, 155, 2.35)`. The tower camera is `(-540, 112, 7)`. Both use metres east and north of City Hall followed by zoom. Commands take UTC milliseconds, millimetres and zoom in thousandths.

## The block after the county survey

The 2020 building outline grid predates the [2022 residential leasing launch](https://www.related.com/press-releases/2022-06-30/related-launches-leasing-grand-gehry) and [hotel opening](https://stories.hilton.com/releases/conrad-los-angeles-opens-the-grand-la-downtown-luxury-hotel). The [plaza](https://www.thegrandla.com/) links the two sides of the block. The [residential facade supplier](https://www.clarkpacific.com/project/the-grand-la/) describes the sandblasted finish and punched windows of the 45-story tower.

The [site](https://www.openstreetmap.org/way/879127302), [residences](https://www.openstreetmap.org/way/1106947212), [hotel](https://www.openstreetmap.org/way/1106947213), [hotel pool](https://www.openstreetmap.org/way/1106947216) and [residential pool](https://www.openstreetmap.org/way/1106947217) come from the December 29, 2026 UTC extract, © [OpenStreetMap contributors](https://www.openstreetmap.org/copyright), [ODbL 1.0](https://opendatacommons.org/licenses/odbl/1-0/).

Within the site, 81,876 [USGS 3DEP B23](https://s3-us-west-2.amazonaws.com/usgs-lidar-public/CA_LosAngeles_1_B23/ept.json) returns from November 22, 2023 UTC locate the [stepped volumes](../../src/latowers.blood). The local axes match those of the concert hall. Levels use Grand Avenue at 117.8 m as their reference. The highest returns include rooftop equipment.

| Structure | Top above avenue | Pool surface above avenue |
| --- | ---: | ---: |
| Conrad Los Angeles | 91.9 m | 21.0 m |
| The Grand by Gehry | 151.5 m | 19.6 m |

## Clock and light

[Hilton](https://www.hilton.com/en/hotels/laxavci-conrad-los-angeles/dining/airlight/) lists daily pool access from 5 AM to 10 PM and food service from 11 AM to sunset. These Pacific hours drive the hotel’s terrace light and shade colors. The upper residence obscures much of the hotel pool from the fixed viewing direction. Room groups follow simulated local occupancy through the evening.

The [facades](../../src/latowerskin.blood), landings, materials and suite lighting are approximations. The model uses two principal [shadow volumes](../../src/latowersun.blood), clipped against existing structures. Run `blood test --release --guard -k "LA Grand towers"` for [registration, local timing, shadows, panning and replay](../../src/latowerstests.blood).

The public grids passed 480 ASCII draws over 160 moments. In the daylight two-block overview, the towers and shadows changed 313 character cells at 1× and 1,636 at 2.35×.
