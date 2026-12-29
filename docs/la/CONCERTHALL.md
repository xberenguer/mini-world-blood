# Walt Disney Concert Hall

<a href="https://xberenguer.github.io/mini-world-blood/la/#view=1798408836217,-590000,155000,5450"><img src="../gallery/la-grand.webp" alt="Sunlight picks out the folded edges of the concert hall roof" width="100%"></a>

Map data © [OpenStreetMap contributors](https://www.openstreetmap.org/copyright) · [ODbL 1.0](https://opendatacommons.org/licenses/odbl/1-0/) · [Survey credits](SOURCES.md)

Start on Bunker Hill at 1×. Look for the bright saddle roof across Grand Avenue, then move closer to see the raised garden on the left. The last two cameras compare an ordinary evening with the reception on December 31, 2026.

```sh
./projector --la-view 1798574835000 -645000 190000 1000
./projector --la-view 1798574835000 -645000 190000 2350
./projector --la-view 1798574835000 -645000 190000 7000
./projector --la-view 1798428735000 -645000 190000 7000
./projector --la-view 1798770600000 -645000 190000 7000
```

The camera `(-645, 190, 2.35)` uses metres east and north of City Hall followed by zoom. The commands take UTC milliseconds, offsets in millimetres and zoom in thousandths.

## A roof with two high edges

- The [Music Center](https://www.musiccenter.org/visit-explore/visit-explore/campus/walt-disney-concert-hall/) describes the curved stainless steel cladding, glazed lobby and separate theatre. [LA Phil](https://www.laphil.com/about-us/our-venues/about-walt-disney-concert-hall) shows the change in character after sunset.
- The [hall footprint](https://www.openstreetmap.org/relation/6333150), [box office](https://www.openstreetmap.org/node/4253187999) and [Blue Ribbon Garden](https://www.openstreetmap.org/way/319307755) register the block. December 29, 2026 UTC extract, © [OpenStreetMap contributors](https://www.openstreetmap.org/copyright), [ODbL 1.0](https://opendatacommons.org/licenses/odbl/1-0/).
- The public Civic grid supplies building 3333. Within the mapped exterior, 17,319 [USGS 3DEP B23](https://s3-us-west-2.amazonaws.com/usgs-lidar-public/CA_LosAngeles_1_B23/ept.json) returns locate the roof and terrace. The model takes Grand Avenue at 117.8 m and follows the block using local axes `(0.754705, -0.656064)` and `(0.656064, 0.754705)`.
- Seventeen [roof sections](../../src/laconcertroof.blood) cross the hall at roughly five-metre intervals. The trough sits about 31 m above the avenue and the highest edge rises to 43.6 m. The [garden walk](../../src/laconcertgarden.blood) is around 10.5 m above the street. The canopy groups represent [more than 45 flowering trees](https://www.laphil.com/posts/walt-disney-concert-hall-in-numbers). Interpolated folds, tree clusters, glazing and reflections are illustrative.

[LA Phil’s New Year’s Eve listing](https://www.laphil.com/events/instances/a7cmq0ay/2026-12-31/a-yacht-rock-nye-with-christopher-cross) gives a 6 PM reception in BP Hall and a 7 PM concert, Pacific time. The [model](../../src/laconcert.blood) warms the lobby and its reflections during that hour, with estimated three-minute transitions. This lighting is simulated. The event has no annual repeat.

Run `blood test --release --guard -k "LA Concert Hall"` for [registration, timing, clipping and replay](../../src/laconcerttests.blood). The public map passed 480 ASCII draws over 160 moments. Against the original building, the new surfaces changed 189 character cells at 1× and 930 at 2.35×. Continue to [The Grand LA](GRANDLA.md), [tree cover through the year](CANOPY.md) or [the Coliseum](COLISEUM.md).
