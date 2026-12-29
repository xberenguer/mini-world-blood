# First Friday on the second Friday

Hold the Arts District camera at **−1304, −2454**. Compare September 1 and September 8, 2023 at 5:50 p.m. PDT. On the second evening, find the bright paired rows in Boulder Plaza at lower left. Follow a visitor across South First Street toward the ring of food trucks at upper right. Watch for a pause at the serving window and a bag on the way back into the courtyard.

With the [northern survey](NORTH.md) and corresponding local weather packets, run

```sh
./projector --weather-proof 1693615800000 -1304 -2454
./projector --weather-proof 1694220600000 -1304 -2454
```

For a night comparison, try `./projector --view-proof 1694231400000 -1304 -2454` at 8:50 p.m. The event ends at 11 p.m. (`1694239200000`). The clock works with weather off.

## What moved

| September 1 · postponed | September 8 · replacement event |
| --- | --- |
| <a href="https://xberenguer.github.io/mini-world-blood/?map=survey#view=1693615800000,-1304,-2454,wx"><img src="gallery/weather-vegas-garden-quiet.webp" alt="The bare plaza and parking lot on September 1"></a> | <a href="https://xberenguer.github.io/mini-world-blood/?map=survey#view=1694220600000,-1304,-2454,wx"><picture><source media="(prefers-reduced-motion: reduce)" srcset="gallery/weather-vegas-garden.webp"><img src="gallery/weather-vegas-garden.gif" alt="Visitors cross between the market and the food trucks"></picture></a> |

The city [announced the cancellation](https://www.ktnv.com/vegas-things-to-do/first-friday-announces-do-over-on-sept-8-after-inclement-weather-cancels-event) during the September 1 storm. The [replacement announcement](https://www.fox5vegas.com/2023/09/05/soulful-september-first-friday-event-rescheduled/) placed the art walk on Boulder Avenue and First Street and the food garden in the Art Square lot on September 8, from 5 to 11 p.m. Organizers expected about sixty artists and craftspeople and over twenty food trucks. Only those six hours activate the scene. A cancellation can outlast local rain. In the two 5:50 p.m. samples the model reads overcast and then clear skies, with no falling rain here in either frame.

## What is modeled

[Art Square](https://dtlvarts.com/dtlv-arts-art-square/) is at 1025 S. First St. The [parking operator's pin](https://go.metropolis.io/zone/1025-s-first-st-las-vegas-nv-2) at 36.159415, −115.1520181 falls inside the [2,031 m² parking area](https://www.openstreetmap.org/way/204670740). The [layout](../src/artsquare.blood) uses projected metres parallel to Boulder and First. Eleven representative trucks fit there, each 8 m by 2.5 m with at least 3.2 m between them. Ten canopies stand in [Boulder Plaza](https://www.openstreetmap.org/way/208084755). No motor lanes close in the model.

The [crossing](https://www.openstreetmap.org/way/1419618270), [sidewalk](https://www.openstreetmap.org/way/1557210809) and [driveway](https://www.openstreetmap.org/way/1094450912) guide a 164 m walk. The path shifts about 1.5 m toward the curb for building clearance. The footprint uses the December 26, 2026 [Nevada extract](https://download.geofabrik.de/north-america/us/nevada.html), © [OpenStreetMap contributors](https://www.openstreetmap.org/copyright), [ODbL 1.0](https://opendatacommons.org/licenses/odbl/1-0/). Exact vendor positions, turnout, queue motion and [lighting](../src/artsquareink.blood) are estimates. No vendor or artwork is reproduced.

Run `blood test --engine native --release --guard -k "First Friday"` for the [calendar, route and camera checks](../src/artsquaretests.blood). The venue requires both registered exposures and the north building mask. The [Imperial Avenue market](ALLEY.md) uses a different site and calendar.
