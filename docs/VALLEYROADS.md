# I-15 from Town Square to South Point

<a href="https://xberenguer.github.io/mini-world-blood/#view=1798682400000,4195,3805"><picture><source media="(prefers-reduced-motion: reduce)" srcset="https://xberenguer.github.io/mini-world-blood/gallery/silverton-flow.webp?v=vegas1"><img src="https://xberenguer.github.io/mini-world-blood/gallery/silverton-flow.gif?v=vegas1" alt="White headlights and red taillights move in opposite directions on the diagonal freeway beside Silverton." width="760"></picture></a>

[Follow I-15 past Silverton](https://xberenguer.github.io/mini-world-blood/#view=1798682400000,4195,3805) · [Full view](https://xberenguer.github.io/mini-world-blood/gallery/silverton-flow-view.webp?v=vegas1) · Dec 30, 2026 · 6:00 PM

Find the lit grounds of [Silverton](SILVERTON.md) to the left of the freeway. Pick a pair of headlights and follow it past the hotel.

The [original freeway](../MAP.md#i-15-south-of-the-original-view) now continues another 8.5 km along each carriageway when the valley survey is present. Follow the mainline through the I-215 interchange, past Silverton and on to South Point. The four original illustrated streams retain their drivers and timing. One [count-supported through stream](I15FLOW.md) per direction follows the space between each pair. The mainline has traffic in both directions. The [beltway and two Exit 10 ramps](BELTWAY.md) carry their own traffic. The I-15 ramps and other cross streets remain static.

See [simulated incidents](INCIDENTS.md) for two-car stops and a calibrated clearance clock. See [idle cameras and I-15 redraws](QUIETVIEWS.md) for CPU measurements, simulated flights and weather, and road visibility tests.

## What is measured

The map reads the same private [Geofabrik Nevada extract](https://download.geofabrik.de/north-america/us/nevada.html) as the other districts. Geometry and lane counts are derived from © [OpenStreetMap contributors](https://www.openstreetmap.org/copyright) under the [Open Database License](https://opendatacommons.org/licenses/odbl/1-0/). The December 26, 2026 extract at 21:21 UTC supplied 42 mainline ways, including three viaducts in each direction. Projected lengths are approximate. The map uses a fixed local registration.

Southbound drops to three tagged lanes for about 1.9 km in two spans near South Point. Northbound has five or six tagged lanes throughout. The lane totals include auxiliary lanes. They affect the spacing of the illustrated streams. They do not add drivers at interchanges.

The existing [driver roster](../src/drivers.blood) uses [hourly profiles](../src/counters.blood) from NDOT TRINA stations [0030067](https://gis.dot.nv.gov/TrafficInformation/Hourlys/HourlyTrina/2023/0030067.pdf) on May 1–8, 2023 and [0030061](https://gis.dot.nv.gov/TrafficInformation/Hourlys/HourlyTrina/2023/0030061.pdf) on April 20–27, 2022 for the two freeway pairs. These historical inputs shape dispatch farther north. The extension has no separate measurement of downstream volume, speed or turning fractions. It assumes continuing through trips. Speeds, lane offsets and traffic remain simulated. There is no live location input.

## Prepare and check

Use the same extract as an I-15-enabled `south.bin` and a prepared `north.bin`. Keep all maps, artwork and proofs outside the checkout. In a fresh local directory with those inputs, the registered day and margin plates, the extract named `nevada-latest.osm.pbf` and the executable, run `./projector --valley-prepare`. Preparation never replaces a different map. The result reports `v2` when both directions pass the survey checks.

- A v1 `valley.bin` still opens with its original terrain. A missing or unsuitable I-15 survey leaves traffic on the earlier route. The loader requires matching extract timestamps, compatible endpoints and two complete, separated road traces before joining the routes.
- The [v2 cache](../src/valley.blood) appends 13,312 bytes immediately before the checksum. The CRC covers both RGB exposures and the traffic section. There is one little-endian word per new row and direction, southbound first. The lower 12 bits store x in sixteenths relative to `872 + 1.375 × j`, biased by 128 samples. The index `j` starts at zero on map row 832, so the first new row has `j = 704`. The next four bits hold the mapped lane count. Each upper bit authorizes one of 16 samples around the centre.
- The [bake](../src/valleyi15bake.blood) checks all four subpixels of every sample against the winning road surface, roofs and walls, then restores the original material labels before lighting. At half steps the renderer requires all sampled neighbours to be exposed on the same carriageway. The shadow of a bridge fades along the still-visible approach.
- The six I-215 viaducts used to put a narrow strip of curb across the freeway at each end. The [road painter](../src/maproads.blood) now keeps the ground fill where the bridge endpoint and the covered part of the cap both belong to I-15 in the same direction. The sides, ramps, opposing road and real crossing decks stay separate.
- The [joined route](../src/valleyi15.blood) uses the original row 1535 and the new row 1536 together. Lane spacing eases over 25 rows as the survey changes from six lanes to as few as three. Two original streams per direction bracket a smaller through position. The camera uses the joined trace on both sides of the old boundary so the leading lamps keep the same tangent. The [renderer](../src/i15route.blood) estimates the range of driver tickets from the visible end rows. It still evaluates each accepted car on the original motion clock, including during accelerated previews and release.

## Verification

<details>
<summary>Route checks and redraw timings</summary>

Run `blood test --release --guard -k 'Valley I-15'` without private maps. The synthetic routes exercise both formats, CRC and timestamp checks, invalid connections, sixteenth-sample positions past x=4095, lane changes, deck edges, four pan parities, repaint marks and motion release. The viaduct test checks both ends, both directions, a detached approach, an opposing lane, another freeway and a crossing deck.

With local maps run `./projector --valley-check`. Compare the Town Square, Silverton and South Point proofs at noon, sunset and night. The [proof script](../src/valleycheck.blood) also samples the original seams and the last valid row and column. A local Apple silicon run with Blood 0.0.22 checked both versions.

- A separate survey matched all 3,328 new centre and lane-count pairs and all 53,248 visibility bits. A 76-row overlap on each carriageway agreed with the previous south map.
- Correcting the 12 bridge ends restored 185 deck samples. Each one coincided with the curb of a viaduct attached to the same carriageway. No other visibility bits changed. With the updated parks and ramps, 234 daytime and 1,098 night samples changed around those ends, including nearby light.
- Both versions passed 120 ground views. All 12 original v1 pictures matched the earlier renderer byte for byte. A v1 control with the corrected terrain isolated the traffic change. The v2 pictures differed in 127,149 output pixels, all in cells touching the visible carriageways.
- A private 60 Hz sweep of 64 pace samples per stream checked 6,304,060 steps, including 1,845,798 identical upstream poses. It found no reversals. Sampling centre paths every sixteenth of a row gave a minimum gap of 3.02 source samples between neighbouring streams.
- An unbounded replay and the visible-ticket calculation agreed on 832 road frames. A further 5,504 frames throughout the upstream approach matched the legacy route, including half-step pans. Separately, 840 full-scene comparisons matched cold redraws through holds, clock jumps and releases. These checks included the half-step Silverton camera.
- The renderer can skip the bridge search if the whole search band is open. In 3,024 paired road frames after warm-up this reduced mean road CPU cost by 16–28% across nine views. At Silverton it fell from 599 to 432 µs. The test timed only I-15. The rendered pixels and redraw marks matched the full search.

Future work can connect the I-15 ramps after measuring their local traffic and reserving merges. Keep the mainline driver identity across every split and join.

</details>
