# The Venetian outdoor lagoon

Follow the pale tip of the bow around the wide end of the lagoon.

<a href="https://xberenguer.github.io/mini-world-blood/#view=1798440600000,0,0"><picture><source media="(prefers-reduced-motion: reduce)" srcset="https://xberenguer.github.io/mini-world-blood/gallery/gondola.webp?v=75324cd"><img src="https://xberenguer.github.io/mini-world-blood/gallery/gondola.gif?v=75324cd" alt="A tiny warm light moves with the dark gondola on the Venetian outdoor lagoon." width="720"></picture></a>

[Catch the last ride](https://xberenguer.github.io/mini-world-blood/#view=1798440600000,0,0) · The boat is turning at 10:50 p.m. on December 27.

Look just north of the Venetian entrance in the original Strip view. At 10:05 Pacific on December 26, 2026 the first simulated boat is turning into the wide end of the lagoon. At 22:50 the last one is in the same part of the basin. A small warm mark moves past the darker hull and a pale tip follows the bow. At this scale a boat spans about one or two letters.

## Place and service

[The Venetian’s outdoor ride FAQ](https://www.venetianlasvegas.com/resort/attractions/gondola-rides.html) lists daily hours of 10:00 to 23:00, subject to season and weather. The final departure is 15 minutes before closing. Trips take about 10–13 minutes and a shared boat carries up to four passengers. The [resort map](https://www.venetianlasvegas.com/content/dam/vlvweb/resort/map.pdf) distinguishes the outdoor ride from the upstairs canal. [An account of the outdoor trip](https://www.tripsavvy.com/romantic-gondola-ride-bellagio-las-vegas-1679164) describes passing under a bridge.

The December 26, 2026 Nevada extract gives the [lagoon](https://www.openstreetmap.org/way/115776193) and [footbridge](https://www.openstreetmap.org/way/543638187) outlines. The lagoon measures about 2,471 m² in the local coordinates used by [strip_xy](../src/mapdata.blood). The bridge spans about 18 m in the direction of travel. Map data © [OpenStreetMap contributors](https://www.openstreetmap.org/copyright), [ODbL 1.0](https://opendatacommons.org/licenses/odbl/1-0/).

## What the simulation adds

* [Shared Blood code](../src/gondolas.blood) fits a curved course inside those outlines. The boat emerges on the east side of the channel, turns in the northern basin and returns on the west side. Its 115.4 m track begins and ends under the bridge. About 97.5 m are clear of the deck. The estimated 9 m hull projects to roughly five to seven display pixels.
* The model allows one departure every five minutes, from 10:00 through 22:45. Demand varies by date, season, hour and weekend. Unfilled slots leave the water quiet. During an eleven-minute trip the first and last three minutes stay hidden. A boat moves at about 0.385 m/s during the middle five minutes. Exact paths, trip counts, passenger groups and pace are estimates.
* The existing [KLAS weather](OBSERVATIONS.md#weather-across-the-map) transition fades outdoor rides in rain or thunder and between 10 and 16 knots of wind. These thresholds illustrate a response to airport conditions. The resort does not provide an operating feed or dated seasonal calendar here. Offline exploration assumes fair weather.
* The visible reach contains 113 connected water samples in the original 1280 × 832 plate, within x 629–641 and y 293–307. The renderer checks the bridge line and clips each stroke to open water before applying the camera offset. Smaller patches past the bridge stay untouched. Standard foreground damage and printable ASCII conversion handle the hull, passengers, oar and wake. The source images and map files stay unchanged.

## Verification and next steps

Run `blood test --release --guard -k Gondola` for the [focused tests](../src/gondolatests.blood). They check both Pacific clock changes, operating limits, raw and interpolated weather, 3,000 route steps, deck occlusion, clipped viewport edges, the outgoing motion clock and printable output.

On the registered local map, 900 frames from 20 camera positions and 1,008 more during accelerated time and release matched full redraws pixel for pixel. Both fixed proofs remained unchanged. A seven-run macOS release measurement put the median active foreground pass at 2.8 µs by day and 2.9 µs by night. These timings cover the gondolas alone.

The next evidence to seek is a dated outdoor operations calendar and a measured dock-to-dock route. A clearer view of the southern water would also be needed to show the hidden leg without drawing through the existing facade.

Across the Strip, find [two friends on the Treasure Island bridge](COVE.md).
