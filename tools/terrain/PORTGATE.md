# Pier 400 · truck gates

[Join the queue](https://xberenguer.github.io/mini-world-blood/la/#view=1798477192200,-282300,-36072600,6700) ·
[Watch the lift](https://xberenguer.github.io/mini-world-blood/la/#view=1798478280000,-639429,-36177531,6700) ·
[Follow the exit](https://xberenguer.github.io/mini-world-blood/la/#view=1798479532200,-1174400,-36872500,6700) ·
[Reverse the cargo flow](https://xberenguer.github.io/mini-world-blood/la/#view=1798489200000,-639429,-36177531,6700)

[On Navy Way](PORTDRAY.md), the same trucks join traffic before
reaching the terminal and continue north after clearing the exit.

One public simulation links the LA402 crane, a stack, a straddle lift and
a road tractor. On December 28, 2026 the first truck arrives empty. At
the marked bay, watch the spreader rise above the adjacent boxes, turn
and set down a 40 ft container. The seven-second pause allows the locks
to release. The tractor and trailer steer separately on the way out.

| Los Angeles time | Camera in the public simulation |
| --- | --- |
| 08:59:52 | The driver is stopped before the entrance booth. |
| 09:03:10 | The driver backs into the diagonal bay. |
| 09:18:00 | The carrier takes the import from the stack. |
| 09:20:00 | The truck takes ownership of the box. |
| 09:22:40 | The driver pulls out onto the spine road. |
| 09:39:00 | The truck clears the outbound queue. |
| 12:20:00 | A different tractor hands its export to the carrier. |

The same cargo ID selects the paint throughout a transfer. Seeking
backward recomputes the same handoff. The day, gate, selected
appointment and stack pocket come from the shared job clock. The two
daily transactions use a modeled stay of about a day. The
[rail movements](PORTRAIL.md) have their own appointments. A booked
truck leaves time to clear both rail transfer lanes. If either route
is occupied, the clock chooses an adjacent half-hour slot.

The [quay carrier](PORTBOX.md) and the gate lift share a narrow aisle
at the stack. Truck handoffs stay at 20 or 50 minutes past the hour.
The simulated ship transfer targets the preceding day for an import
and the following day for an export. Its stack handoff starts 14 minutes
later than the corresponding truck time in UTC, rounded forward to
the next 126-second crane cycle. That separates the two lifts by more
than 13 minutes and 54 seconds even when Pacific time changes. The
selected cycle determines the cargo paint from the vessel to Navy Way.

For an import the apron carrier releases the box to the stack 360
seconds after the quay cycle starts. For an export it takes ownership
234 seconds before the cycle starts, then hands the load to the quay
at second 27. These are simulated movements in both directions.

## What is measured

* [APM's driver information](https://www2.apmterminals.com/en/los-angeles/practical-information/driver-information)
  and [north gate notice](https://akamai.apmterminals.com/en/los-angeles/practical-information/news-and-alerts/2023/230930-traffic)
  identify the entrance. The [2025 annual impact report](https://www2.apmterminals.com/en/los-angeles/focus/2025-annual-impact-report)
  gives a 39-minute average turn. The two illustrated trips take that
  long between gates. The same duration for both is a modeling choice.
* [Operator hours](https://akamai.apmterminals.com/en/los-angeles/practical-information/hours-of-operations)
  cover December 21, 2026 through January 3, 2027 in this snapshot.
  The day and evening shifts run 08:00–16:30 and 17:00–02:30.
  The overnight shift starts at 03:00 and ends at 07:30 or 08:00
  according to the posted week. On December 24 and 31 admission
  closes at 14:30. Service can continue until 16:30. December 25 and
  January 1 have no shifts. The [appointment guide](https://akamai.apmterminals.com/en/los-angeles/online-services/truck-appointment-system)
  explains how overnight visits relate to the previous business day.
  Outside the dated table we illustrate two weekday shifts, one
  Saturday shift and the major closures on the operator's calendar.
  These examples cannot establish a real appointment or current hours.
* The survey uses 153 ways by
  [OpenStreetMap contributors](https://www.openstreetmap.org/copyright)
  under [ODbL 1.0](https://opendatacommons.org/licenses/odbl/1-0/)
  at 02:14:05 UTC on December 30, 2026. It resolves 24 covered
  entrance lanes and 20 covered exit lanes. The connecting road and
  approaches measure 4,784 m, including 2,989 m between gates. The
  packed points use 5 cm steps. The real centerlines can differ.
* Five diagonal groups recur at roughly 9.9 m along the apron in the
  2024 [USDA NAIP sample](https://apps.geo.fpac.usda.gov/geo-imagery/rest/services/naip/conus_naip/ImageServer).
  The rendering approximates the stalls, clear aisles, vehicle
  dimensions, turning radii, lighting, markings and occupancy. The
  covered lane count need not equal the number in operation.
* Only the two selected jobs per open day track one container through
  the gate and yard. Background tractors show local stop-and-go
  behavior. Their routes end under the inspection roofs. The public
  model makes no claim about a particular driver, manifest, traffic
  count or vessel call. The host omits the moving gate layer when a
  live receiver or a dated vessel replay supplies port activity.

## Verify the layout and motion

Use the [terrain dependencies](PORTYARDS.md), an external scratch
directory `LAB` and the published LA building packs in `MAPS`.
The optional photo check uses the same pinned USDA window as the
[rail survey](PORTRAIL.md).

```sh
curl -fsS --data-urlencode data@tools/terrain/port_gate.osmql \
  https://overpass-api.de/api/interpreter -o "$LAB/gate.json"
curl -fsS --data-urlencode data@tools/terrain/harbor.osmql \
  https://overpass-api.de/api/interpreter -o "$LAB/harbor.json"
python3 -B tools/terrain/port_gate.py "$LAB/gate.json" \
  --harbor "$LAB/harbor.json" --maps "$MAPS" --photo "$LAB/pier400.png"
blood test --release --guard -k "LA Harbor"
```

With a 2.5 m buffer the route clears water by at least 15.07 m and
buildings by 3.74 m, excluding three verified drive-through roofs.
The other approach roads clear water by 15.19 m and buildings by 6.45 m.
The 1.5 m queue buffers have a 53.16 m water margin and a 3.30 m
building margin. Use `--write` only to regenerate `src/portgatemap.blood`.

Guards walk the drive in tenths of a second, check both handoffs in
each of the three pockets, verify the queues against the roof mask
and compare the same frame after moving through time and zoom.
The gate clock regression covers the March 2020 overlap, the two 2026
Pacific clock changes and the posted winter schedule. It checks adjacent
appointments, the signed quay cycle, the correct berth and a single
owner for the box at the stack.

On December 30, 2026 we compared the three cameras above at zoom 6.7
and 1.48 with the same cargo palette and the gate passes disabled.
The 18 public ASCII frame pairs at UTC milliseconds `1798477192200`,
`1798506960000` and `1798514508000` cover daylight, dusk and night.
The largest change in mean 8-bit luminance was −1.83 at the entrance
in daylight. The largest change in standard deviation was under 0.41.
The largest rise in pixels with a channel spread of 100 or more was
0.074 percentage points at the exit. Color comes from the waiting
containers and vehicle lights. The isolated truck and carrier rendered
identically one millisecond before and at each handoff. In the full
scene the sun and other activity can change at the same clock tick.
