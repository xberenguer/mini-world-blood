# Long Beach AquaBus

<a href="https://xberenguer.github.io/mini-world-blood/la/#view=1781893459000,4301200,-32597200,32000"><img src="../gallery/la-aquabus-berth.webp" alt="Passengers walk between a red and yellow AquaBus and the Shoreline Village landing."></a>

[Follow the boat across Queensway Bay](https://xberenguer.github.io/mini-world-blood/la/#view=1781892190000,4301706,-32992493,32000)
or [watch the exchange at Shoreline Village](https://xberenguer.github.io/mini-world-blood/la/#view=1781893459000,4301200,-32597200,32000).
Choose **Play** to run the summer timetable. At night and outside the
supported season, the floats and ramps remain. See the [harbor guide](HARBOR.md)
for larger ships and the separate Catalina service.

## One route and three landings

The [Long Beach Transit timetable](https://ridelbt.com/wp-content/uploads/2026/05/LBT_Watertaxis_Schedule_2026.pdf)
and [static GTFS](https://ridelbt.com/gtfs-feed/) give 11 daily circuits,
starting at Queen Mary at 11 am Pacific and finishing there at 6:45 pm.
The boat visits Aquarium Dock 4 and Shoreline Village Dock 9 in that order.
It pauses at the Aquarium from 3:10 to 3:45 pm. GTFS gives a single
time for Dock 9. The model assigns the preceding minute to boarding.

* The feed dated May 22 through September 7, 2026 has 44 trip records
  for AB-188, with 22 distinct stop sequences and times shared by the
  two daily schedules. The [service alert](https://ridelbt.com/service-alert-aquabus-service/)
  confirms an August 29 return. The interruption's start is unclear,
  so replay covers May 22–July 31 and August 29–September 7 only. This
  omits 28 uncertain days. It makes no claim that all 28 were cancelled.
  Check for a dated opening alert and refresh the schedule before adding
  other dates. The public feed URL can change in place. The static ZIP
  used here had SHA-256
  `f4249c044ce26f3a0e37df840c4ccb7761db2a3bcc3f8f6ba61c66c2b57fb280`.
* The [April 23 board packet, p. 44](https://ridelbt.com/wp-content/uploads/2026/04/04-23-26-Board-Packet_REVISED.pdf#page=44)
  lists two 40-foot vessels, each seating 37. The timetable needs a
  single active 12.192 m boat. The V-hull and red canopy follow the
  [port's AquaBus reference, p. 117](https://lawaterfront.org/kmedia/getmedia/7e16c85f-9e34-4c8b-9e23-7167a57b9d4b/San-Pedro-s-Waterfront-Connectivity-Plan-FINAL#page=117).
  Width (3.75 m), fittings and groups of three to five riders are
  illustrative. Riders retain their colors to the next landing. There
  are no measured occupancy counts, identities or live vessel tracks.
* GTFS shapes AB0004 and AB0003 enter the pier footprints. The model
  places each hull alongside the [Aquarium](https://www.openstreetmap.org/way/200067613),
  [Shoreline Village](https://www.openstreetmap.org/way/200070332) and
  [Queen Mary](https://www.openstreetmap.org/way/439654480) floats.
  Geometry is © [OpenStreetMap contributors, ODbL 1.0](https://www.openstreetmap.org/copyright),
  December 30, 2026 at 01:50:36 UTC. Rounded LA metre offsets fit the
  floating decks. The sloping ramps, fenders, height, backing legs
  and turn times are modeled. At quarter-second intervals the median
  moving path offset from the two shapes was 0.4 and 0.8 m respectively.
  The largest offset was 35.9 m on the return via Dock 9.
* Each float and boat samples sea level at its physical location. The
  shared marine layer checks report age and datum, with the existing
  offline tide model as fallback. A boarding plate extends after arrival
  and folds before departure. The scheduled boat yields to the same
  current and dated observation windows as the public port transfers,
  including gaps within an archived day. No new downloads are required.

## Reproduce the scene

Use the public LA map. Coordinates are millimetres east and north.
The four cameras show the crossing and each stop on June 19, 2026.

```sh
blood test --release --guard -k "Port traffic AquaBus"
./projector --la-view 1781892190000 4301706 -32992493 32000
./projector --la-view 1781892619000 4115500 -32398100 32000
./projector --la-view 1781893459000 4301200 -32597200 32000
./projector --la-view 1781894119000 4299000 -33328400 32000
```

December 30 UTC native checks used the 2 m tiles covering both sides of
the bay. Five focused checks passed with 224 related guarded tests.
The hull cleared the quantized water mask. Sampling every second from
11 am through 6:45 pm on June 19–21 covered Friday, regular Catalina
departures and three phases of the Long Beach carrier. The minimum
center separation was 290 m, with 260.8 m between conservative hull
circles. At 0.25 s intervals, speed peaked at 2.116 m/s and turn rate
at 5.08 degrees/s. This describes the simulated passages only.

All 22 paired native views passed ASCII validation. Six zoom reversals
at 1.4, 8.3 and 32 returned the same frame hashes. Three stationary
holds matched after a 3.2 s seek and return. The nine 120-frame pans
averaged 0.008–0.282 ms per frame for this layer alone. Display and
desktop presentation times require separate measurements.

| Full 32× view | Mean luma before → after | Contrast (SD) before → after | Saturated area after |
| --- | ---: | ---: | ---: |
| Day at Dock 4 | 104.68 → 107.80 | 34.29 → 37.52 | 0.29% |
| Last trip at Dock 9 | 76.64 → 81.16 | 28.88 → 32.77 | 0.32% |
| Night at Queen Mary | 12.53 → 13.54 | 4.09 → 7.17 | 0% |

The pale deck and canopy account for the daylight change next to
dark water. At Dock 4 the centered crop averaged 128 against 105 on
adjacent water. At 1.4× the whole-frame mean changed by less than
0.02 in all three cases. Saturation counts pixels with a channel range
of at least 100. All rendering goes through the shared ASCII pass.
