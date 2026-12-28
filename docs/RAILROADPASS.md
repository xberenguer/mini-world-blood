# Across I-11 at Railroad Pass

<a href="https://xberenguer.github.io/mini-world-blood/#view=1791047822000,21068,-2586"><picture><source media="(prefers-reduced-motion: reduce)" srcset="https://xberenguer.github.io/mini-world-blood/gallery/regional-railroad-pass.webp?v=28r2"><img src="https://xberenguer.github.io/mini-world-blood/gallery/regional-railroad-pass.gif?v=28r2" alt="An orange engine leads three blue coaches across the freeway bridge at Railroad Pass." width="600"></picture></a>

[Catch the train](https://xberenguer.github.io/mini-world-blood/#view=1791047822000,21068,-2586) · [Full view](https://xberenguer.github.io/mini-world-blood/gallery/regional-railroad-pass-view.webp?v=28r2) · 6× speed · Oct 3, 2026 · 10:17 AM PDT

An orange locomotive pulls three blue coaches over the freeway. Ten
minutes later the coaches lead the way back toward Boulder City.

## Offline regional replay

Use pan `21068 -2586` on the prepared regional survey. Look for the short
rail bridge cutting across both carriageways in the middle of the view.
The outbound train travels from right to left.

```sh
./projector --mountain-proof 1791047850000 21068 -2586
```

That command writes one native ASCII frame to `view-proof.ppm`. Start
the moving example at `1791047822000` with whole-cell crop
`225 108 60 24` and take 113 frames at 500 ms intervals. Start at
`1791048422000` for the return.

| Pacific time | UTC milliseconds | At the bridge |
| --- | --- | --- |
| October 3, 2026 at 10 am | `1791046800000` | Clear at station departure |
| October 3 at 10:17:30 am | `1791047850000` | Outbound toward Henderson |
| October 3 at 10:27:30 am | `1791048450000` | Back toward Boulder City |
| December 27 at 10:17:30 am | `1798395450000` | Annual inspections |
| January 16, 2027 at 10:17:30 am | `1800123450000` | Winter service |
| March 14 at 10:17:30 am | `1805044650000` | Same local time after the clock change |
| July 3 at 10:17:30 am | `1814635050000` | Summer break |

## Station time and simulated crossings

The [Nevada State Railroad Museum](https://www.boulderrailroadmuseum.org/hours-and-location/)
lists regular departures on Saturdays and Sundays at 10 am, 11:30 am
and 1 pm, September through November and January through June.
The [museum FAQ](https://www.boulderrailroadmuseum.org/frequently-asked-questions/)
describes a ten-mile round trip of about 45 minutes to Paradise Hills.
The [2024 extension announcement](https://www.boulderrailroadmuseum.org/nevada-state-railroad-museum-in-boulder-city-first-ride-ceremony/)
connects this route to the railway restoration at Railroad Pass.

The [model](../src/valleyrailroad.blood) takes a sample of regular
weekends after the [new visitor centre opened](https://www.boulderrailroadmuseum.org/visitor-center-grand-opening/).
It covers September 26, 2026 through June 27, 2027. It leaves out
October 10 through November 1 around the [Halloween events](https://www.boulderrailroadmuseum.org/halloween-express/)
and November 26 through January 15 around [holiday trains and winter maintenance](https://www.boulderrailroadmuseum.org/ticketsandfares/).
These omissions make no claim about individual cancellations.
The museum also suspends rides in July and August for heat.

The simulated train reaches the bridge centre 17½ and 27½ minutes
after each departure. Speed across the span is 4.2 m/s. Timing,
the direction of the locomotive, colours and the three-coach consist
are illustrative. An [archival museum presentation](https://nvmuseums.org/wp-content/uploads/2017/02/20151203_supportingdocuments.pdf#page=69)
informed the palette. No live tracking or train artwork is used.

## How the deck meets the highway

[West approach](https://www.openstreetmap.org/way/655662353),
[rail bridge](https://www.openstreetmap.org/way/554972752) and
[east approach](https://www.openstreetmap.org/way/380508998) give
a continuous 327 m section of the BMI Branch. The mapped bridge is
on layer 1 over the [first](https://www.openstreetmap.org/way/511802751)
and [second carriageways](https://www.openstreetmap.org/way/556038479).
Geometry © [OpenStreetMap contributors](https://www.openstreetmap.org/copyright),
[ODbL 1.0](https://opendatacommons.org/licenses/odbl/1-0/).

Measured along the model line from the west, the bridge runs from
105.15 to 216.70 m. The sampled highway footprints cross at about
128–149 m and 167–183 m. Both fit within the span. This checks
horizontal overlap only. The overhead view draws the deck over the
asphalt, then the train on the deck. It has no measured vertical
clearance or moving highway traffic at this point.

A changed [road section](MOUNTAINROADS.md) at `11008 -1024` disables
the crossing. The [tests](../src/valleyrailroadtests.blood) check
both directions, the timetable boundaries, track distances, deck
endpoints, carriageway positions and all four camera edges.
