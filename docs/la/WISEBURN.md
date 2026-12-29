# Two Mondays at the El Segundo Wiseburn Aquatics Center

Look between the gym and the east bleachers at 2240 E. Grand Avenue.
At 11:56 AM Pacific on February 5, 2024, rain darkens the deck and the
lanes are empty. A week later, follow a bright cap toward the center
partition. Its wake narrows as the swimmer turns, then opens out again.

| Monday | Replay at 7× |
| --- | --- |
| February 5 | [City closure](https://xberenguer.github.io/mini-world-blood/la/#view=1707162960000,-13271000,-14659000,7000,wx) |
| February 12 | [Modeled weekday laps](https://xberenguer.github.io/mini-world-blood/la/#view=1707767760000,-13271000,-14659000,7000,wx) |

```sh
./projector --la-weather 1707162960000 -13271000 -14659000 7000
./projector --la-weather 1707767760000 -13271000 -14659000 7000
```

## What changed

| February 5 · closed | February 12 · simulated laps |
| --- | --- |
| <a href="https://xberenguer.github.io/mini-world-blood/la/#view=1707162960000,-13271000,-14659000,7000,wx"><img src="../gallery/weather-la-wiseburn-rain.webp" alt="Empty swimming lanes at Wiseburn on the closure date"></a> | <a href="https://xberenguer.github.io/mini-world-blood/la/#view=1707767760000,-13271000,-14659000,7000,wx"><picture><source media="(prefers-reduced-motion: reduce)" srcset="../gallery/weather-la-wiseburn.webp"><img src="../gallery/weather-la-wiseburn.gif" alt="Swimmers turn at the ends of both short courses"></picture></a> |

At 10:52 PM on February 4, [El Segundo announced](https://content.govdelivery.com/accounts/CAELSEGUNDO/bulletins/388b5e1)
a full closure for Monday because of heavy rain and possible flooding.
The notice names the aquatics center and anticipates normal hours on
Tuesday unless the city issues another notice. It gives no pool water
level. Nearby [Los Angeles World Airports](https://lawa.granicus.com/MetaViewer.php?clip_id=1050&meta_id=66858&view_id=4#page=3)
reported limited disruption to operations during the storm.

The nearest [archived station](WEATHERPLAYBACK.md) is LAX, 2.02 km away.
At 11:53 AM it reported light rain and mist on February 5 and a few
clouds on February 12. The closure follows the city's date even with
weather off. Rain elsewhere cannot cancel a session here.

The model covers just February 5–13, 2024, weekdays from 9 AM to 1 PM.
These hours overlap the [winter guide](https://www.destinationelsegundo.com/home/showpublisheddocument/4544/637740354644300000#page=18)
and [fall schedule](https://www.elsegundorecparks.gov/parks-facilities/aquatics-facilities).
The [March 2024 activity report](https://www.elsegundo.gov/home/showpublisheddocument/8584/638485282151270000#page=11)
records lap swimming. Attendance on February 12 remains unconfirmed.
The eleven swimmers, lanes, cap colors, strokes and 17–26 second
lengths are illustrative. Other dates show the site without a claim
about its use.

## Where the lanes sit

The [builder](https://www.myrthapools.com/eu-en/projects/wiseburn-unified-school-district/)
describes a 53.2 × 25 m competition pool with two movable bulkheads.
The text gives 25 yards for the four-lane trainer while its table gives
20.7 m. The model uses 22.86 m, close to the mapped 23.1 m side.
[Main pool](https://www.openstreetmap.org/way/1079146854),
[trainer](https://www.openstreetmap.org/way/1079146855) and
[bleachers](https://www.openstreetmap.org/way/1079146857) follow the
July 2022 outlines by [OpenStreetMap contributors](https://www.openstreetmap.org/copyright)
under [ODbL 1.0](https://opendatacommons.org/licenses/odbl/1-0/).

The [USGS 3DEP survey](https://s3-us-west-2.amazonaws.com/usgs-lidar-public/CA_LosAngeles_1_B23/ept.json)
from December 3–4, 2023 resolves two raised strips across the water,
the east bleachers rising about 1.9 m, and four lines above the lanes.
Moving the main pool 0.57 m south along its axis puts those line
medians within 0.17 m of [five-yard backstroke markers](https://www.usms.org/fitness-and-training/articles-and-videos/articles/how-to-use-backstroke-flags-in-swimming)
on two short courses. The resulting southwest corner is at
−13272.29, −14682.04 m relative to the LA origin. The model keeps this
winter layout. The earlier guide lists long-course Mondays, so the
exact February setup remains uncertain.

## Checks

The Wiseburn tests cover local hours, turns, building depth, clipped
pans, printable cells and rewind. In the public survey replay the pools
remain distinct at 2.35×. At 7×, 72 successive frames spaced 400 ms
apart showed motion at every step. Returning from the storm, a pan
and a time jump restored the original crop byte for byte.
For another nearby storm replay, follow the [LAX arrivals](../../tools/terrain/LAX.md#february-4-2024-storm).
