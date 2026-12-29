# Big Shot above the STRAT

| [Sunday afternoon](https://xberenguer.github.io/mini-world-blood/#view=1798408864800,-730,-1824) | [After dark](https://xberenguer.github.io/mini-world-blood/#view=1798426876800,-730,-1824) |
| :---: | :---: |
| <a href="https://xberenguer.github.io/mini-world-blood/#view=1798408864800,-730,-1824"><picture><source media="(prefers-reduced-motion: reduce)" srcset="https://xberenguer.github.io/mini-world-blood/gallery/strat-shot.webp?v=29bs1"><img src="https://xberenguer.github.io/mini-world-blood/gallery/strat-shot.gif?v=29bs1" alt="The red carriage shoots up the mast, rebounds in smaller arcs and glides back to the deck." width="360"></picture></a> | <a href="https://xberenguer.github.io/mini-world-blood/#view=1798426876800,-730,-1824"><picture><source media="(prefers-reduced-motion: reduce)" srcset="https://xberenguer.github.io/mini-world-blood/gallery/strat-shot-night.webp?v=29bs1"><img src="https://xberenguer.github.io/mini-world-blood/gallery/strat-shot-night.gif?v=29bs1" alt="A red band rises above the cream ring of observation windows between two blue guides." width="360"></picture></a> |
| December 27, 2026 · 2:01:04.8 PM PST · 2.4× | Same evening · 7:01:16.8 PM PST · 2.4× |

Choose **The STRAT**. In the [full view](https://xberenguer.github.io/mini-world-blood/gallery/strat-shot-view.webp?v=29bs1), follow the three concrete legs up to the observation windows. The red band just above them is a single car. Watch it climb about three character rows and rebound. At this scale the people merge into a row of seats. The replays use [−730, −1824](https://xberenguer.github.io/mini-world-blood/#view=1798408871200,-730,-1824), one pixel southeast of the preset.

<a href="https://xberenguer.github.io/mini-world-blood/#view=1798581680000,-730,-1824"><img src="https://xberenguer.github.io/mini-world-blood/gallery/strat-shot-quiet.webp?v=29bs1" alt="The empty red car rests on its platform with the guides clear above it." width="360"></a>

[Tuesday at 2:01 PM](https://xberenguer.github.io/mini-world-blood/#view=1798581680000,-730,-1824) is quiet. [The STRAT](https://thestrat.com/attractions/thrill-rides/big-shot) and its [ticket calendar](https://events.thestrat.com/attractions/tower/) give 2–10 PM, weather permitting, with Tuesday and Wednesday closed. The resort lists [X-Scream as closed](https://thestrat.com/Attractions/Thrill-Rides).

## How the ride fits the tower

The resort describes 16 red seats, a 45 mph launch and a 160 ft rise starting at 921 ft. [CPP’s engineering paper, pages 8–10](https://cppwind.com/wp-content/uploads/2019/08/StratosphereTower.pdf#page=8), places the main ride section between 281 and 317 m. Those elevations follow the straight portion of the [existing mast](../src/northstrat.blood). The simulation uses that **36 m** section for the carriage center. The heights disagree, and the actual travel has not been measured here.

[S&S](https://www.s-s.com/towers) describes its pneumatic launch system. [Coasterpedia](https://coasterpedia.net/wiki/Big_Shot_%28The_STRAT_SkyPod%29) describes four outward-facing seats on each side. In the [simulation](../src/bigshot.blood) a short push, coast and deceleration take 3.17 seconds to reach the first peak. Rebound heights, boarding, passenger counts, gate lamps and the wider [seat marks](../src/bigshotink.blood) are estimates.

The model applies current hours from 2026. Departures come more often during the advertised 2–3 PM offer and on weekend evenings. Airport rain, storms or strong winds fade the ride back to its empty station. A modeled hold starts with the [December 31, 2026 party](https://events.thestrat.com/event/new-years-eve-party-at-the-top/) at 8 PM. The venue lists the party start only. At midnight the existing [roof fireworks](NEWYEAR.md) take over.

<details>
<summary>Registration and replay checks</summary>

The [tower footprint](https://www.openstreetmap.org/way/135457469) comes from the December 26 Nevada extract, © [OpenStreetMap contributors](https://www.openstreetmap.org/copyright), [ODbL 1.0](https://opendatacommons.org/licenses/odbl/1-0/). The scene checks both exposures over the full 31 × 116 sample tower box when the north survey loads.

```sh
blood test --release --guard -k 'STRAT Big Shot'
./projector --view-proof 1798408871200 -730 -1824
./projector --mountain-sequence 1798408864800 -730 -1824 159 200 1160 615 240 154
./projector --mountain-sequence 1798426876800 -730 -1824 159 200 1160 615 240 154
```

On one Mac, all 147 selections matched repeated and fresh redraws. Each 159-frame clip had distinct frames throughout. The native posters matched the gallery above the credit rows. Changing any of 7,192 tower color samples disabled the ride. Median cost over seven runs before ASCII fitting was about 10 µs in motion, 8 µs when parked and under 0.1 µs off screen.

</details>

Nearby, visit the [Gateway Arches](GATEWAY.md) and [Circus Circus RV Park](CIRCUS-RV.md).
