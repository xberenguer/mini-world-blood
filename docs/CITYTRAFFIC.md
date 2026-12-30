# Count-supported old-city through traffic

<a href="https://xberenguer.github.io/mini-world-blood/#view=1798942500000,1740,1408"><img src="https://xberenguer.github.io/mini-world-blood/gallery/traffic.webp?v=vegas1" alt="Traffic on the approach to the stadium before a game." width="690"></a>

The stadium approach gives a point of comparison for local and through traffic. The counter locations are listed below.

At field 128, centre (3759,-1009) means signed pan (2479,-1841).
The old-city map owns this entire field. Its local Strip, northern and
southern streams miss these streets. Regional VFO1 both rejects the
old-city footprint at extraction and clips it at paint time. Opening the
clip alone would leave the same empty roads.

VUC1 fills only verified gaps. The approved file has 110 directions on
40 named roads, 611.2 directional km, 85 paired 2025 NDOT counters,
899 signal approaches, 20 stops and 32 yield controls. These are the
retained parts of a network. Many other streets remain empty.

## Evidence and exclusions

* Use the private 2026-12-26 Nevada OSM ledger (OpenStreetMap
  contributors, ODbL), NDOT station export and FHWA TMAS profiles.
  The builder checks all five input digests before reading them.
  Retain named public primary, secondary and tertiary roads with
  compatible opposing fits and tagged lane totals at the cuts.
* A continuation needs a shared node, allowed direction and movement,
  same name, no gate or rail break, and compatible tangents. Reject
  ambiguous lane arrays, reserved slots, turn-only positions and paths
  without a retained cut in both directions. Existing traffic owners,
  the Washington turn exit, the central illustration and the 42-sample
  city perimeter stay clear. No link, turn or destination is generated.
* NDOT AADT controls the scale. The existing matched 2025 TMAS analogue
  supplies the modeled local week and direction split. Model one
  through position per direction. Divide by all tagged directional
  lanes including turn pockets. For multiple stations use the lowest
  hourly share, round over the whole week and book once on the most
  restrictive weekly cut. The timing anchor is free flow. Signals,
  queues and speed variation shift real crossings. The 950/h admission
  ceiling rejects a route rather than clipping its profile. The highest
  retained hour has 927 bookings. No live counts or observed turns,
  directional shares, signal phases or queue lengths are implied.
* Use eligible through offsets and existing pavement widths. Ordinary
  untagged intermediate pieces use the shared class-width convention.
  Average only lateral displacement over 40 m. Keep both sides of a
  join on the pavement with about a metre of clearance. Pace along the
  resulting Q64 route. Speeds are model bounds. Use the lower 15 mph
  limit on six directional school-zone sections throughout the day.
* Reuse mapped controls and the regional 95 s illustrative signal model.
  Group duplicate heads only along continuous paths within 52 m.
  Keep 6.4 m of queue space through bends and behind deck masks. Use
  the existing four ground openings, finite overpass masks, vehicle
  lamps and solar car shadows. No streetlights or fixed casts are added.

## Use the published numerical layer

The [optional public road pair](world/PUBLIC-ROADS.md) provides the approved
VUC1 file and OPP2 for another desktop. Use the offline verifier to check
both hashes. The original extracts and signed-way audit remain local.

## Build and integrate

Run with Python 3.11+ and private paths. Outputs must be new files.

```
python3 -BS tools/terrain/city_traffic.py "$LEDGER" "$NDOT" "$DEMAND" "$OUT/city-traffic.bin" "$OUT/city-traffic.tsv"
python3 -BS tools/terrain/test_city_traffic.py "$OUT/city-traffic.bin" "$OUT/city-traffic.tsv"
```

The little-endian VUC1 file has a 96-byte header, 48-byte route
records, Q64 points with millisecond clocks, controls, 168 hourly u16
bookings per route and a deck trailer. Require 395348 bytes, CRC32C
3967389971 of the payload and SHA-256
`ef65531bd7ab5f3e82076a0c96ebc55434e39dc20eafebf6581b79c519eef6af`.
Keep the binary, signed-way audit and source data out of git.

The owner's separate hook loads `city_traffic_load(map.survey_time)`
only on the matching solar and north registration. Pass its validated
bytes to `city_traffic` before district composition on both join clocks.
Use a separate CityBook for each and one for the wide UrbanPass.
Keep cached backdrops clear. Missing, stale or corrupt input stays off.
Four-second ticket caches never quantize the frame clock.

## Focused regression

Run the four Blood tests matching VUC1. Replay 1798527826000 ms
(2026-12-28 23:03:46 PST), field 128, at the signed pan above with
the same motion and selected clocks. On the registered night crop,
the isolated overlay paints 38 vehicles and changes 179 ASCII cells.
34 centres fall in the 2475 by 1408 screenshot at offset (79,126).
Check 61 one-second samples (37 to 41 in the whole field), rewind to
the first frame, then repeat at field 256. Keep old-city and regional
ownership disjoint. Compare marked and fresh redraws after integration.
These probes isolate the traffic pass and exclude unrelated overlays.
