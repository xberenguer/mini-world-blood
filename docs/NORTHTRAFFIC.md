# Las Vegas Boulevard at the northern seam

<a href="https://xberenguer.github.io/mini-world-blood/#view=1798682422000,-580,-1530"><picture><source media="(prefers-reduced-motion: reduce)" srcset="https://xberenguer.github.io/mini-world-blood/gallery/sahara-green.webp?v=vegas1"><img src="https://xberenguer.github.io/mini-world-blood/gallery/sahara-green.gif?v=vegas1" alt="Northbound brake lights form a diagonal line below the Sahara crossing and clear as the signal changes." width="700"></picture></a>

[Wait for green at Sahara](https://xberenguer.github.io/mini-world-blood/#view=1798682422000,-580,-1530) · [Full view](https://xberenguer.github.io/mini-world-blood/gallery/sahara-green-view.webp?v=vegas1) · Dec 30, 2026 · 6:00:22 PM

Follow the line of red tail lamps up to the crosswalk. Northbound traffic waits while people cross. The small curb light turns green about 14 seconds into this replay.

The traffic layer runs when [the northern cache](NORTH.md) is present. Its geometry uses the same Nevada extract.

## Placement and ownership

The route follows the two primary one-way carriageways in the local [Geofabrik Nevada extract](https://download.geofabrik.de/north-america/us/nevada.html), projected with `strip_xy`. The validated north map carries source timestamp 2026-12-26 21:21:21 UTC. Sample the east-west position at each 20-row interval and round to the nearest tenth of a source sample. Geometry © [OpenStreetMap contributors](https://www.openstreetmap.org/copyright), available under ODbL. Keep the existing attribution and data notices.

| Sample | Southbound way | Northbound way |
| --- | --- | --- |
| Old plate, y 0 | [651269286](https://www.openstreetmap.org/way/651269286) | [651269284](https://www.openstreetmap.org/way/651269284) |
| Convention Center, y −20 | [1077672936](https://www.openstreetmap.org/way/1077672936) | [1035927561](https://www.openstreetmap.org/way/1035927561) |
| Resorts World, y −80 | [1037094415](https://www.openstreetmap.org/way/1037094415) | [1035927563](https://www.openstreetmap.org/way/1035927563) |
| Elvis Presley, y −140 | [1000475773](https://www.openstreetmap.org/way/1000475773) | [766272707](https://www.openstreetmap.org/way/766272707) |
| Near Sahara, y −360 | [1032828525](https://www.openstreetmap.org/way/1032828525) | [421268435](https://www.openstreetmap.org/way/421268435) |
| Beyond Sahara, y −420 | — | [421274963](https://www.openstreetmap.org/way/421274963) |

The original paired lane centers are closer together than these carriageways. Southbound must adjust just above y 0 to stay on the west side of a raised median. Its approach follows the map at y −9. The northbound taper ends at y −37. The opaque western high-rise projects onto the lanes from about y −206 to −263. Its conservative per-pixel silhouette masks headlights as well as roofs. Check again after changing the baker, building heights, scale or source. The route never touches rows at or below the original plate. The odd seam sample blends the effect at half strength.

## Motion

The original traffic schedule supplies vehicle identity, equipment, braking, closures and the replay clock. At each cold batch an optional northern preview adds 13 future southbound slots after the native 146, within the same 192-slot lane. Those tickets do not join native traffic early. The preview runs once per batch when the northern roads are in view. A fully northern camera can regenerate just the two Strip batches. The current and outgoing passes keep separate caches. Existing traffic history retains the original city limits.

The [Sahara crosswalk](https://www.openstreetmap.org/way/396443742) uses the illustrative cycle in [NORTHWALK.md](NORTHWALK.md). Walkers occupy seconds 0–31 and clear for five seconds. Northbound cars can enter from 36–83, followed by four seconds of yellow and nine of red. The last car is already through before the next walking interval. The 1.8-second discharge headway, curb light and line near (347,−372) are estimates. This is a simulated through stream. Other northern crossings have no added timing plans. Southbound enters downstream of the Sahara crosswalk. Northbound fades beyond it before the Bob Stupak crossing. No new buses or turning streams.

## Verification

<details>
<summary>Lane alignment, signal timing and replay checks</summary>

An independent local calculation recovered the original lane durations of 275659 and 255565 ms. At 100 ms intervals beyond y −37, the largest horizontal difference from the extracted carriageway was 0.235 southbound and 0.126 northbound samples, rounded up. Four integer and half-sample camera combinations kept the center of the incoming line clear of bright median samples over rows −1 to −21. The first 17 ms motion steps through that taper range from 0.068 to 0.086 samples. A sweep of 96,000 millisecond offsets checked first entry and one following reservation. Only walk route 0 crosses the traces. The nearest sampled path center for route 5 stays about 2.5 source samples away.

The Blood checks cover forward playback, rewinding, a cold draw, a cached draw, the walking interval, closure and recovery. With the two maps present, run `--north-check` for 36 geographic checks and 81 redraws, including the transition to a fully northern camera.

</details>
