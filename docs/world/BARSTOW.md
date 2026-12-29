# A northbound merge in Barstow

<a href="https://xberenguer.github.io/mini-world-blood/drive/#trip=1707245610000,8520000,14000,wx"><picture><source media="(prefers-reduced-motion: reduce)" srcset="../gallery/weather-drive-barstow.webp"><img src="../gallery/weather-drive-barstow.gif" alt="A northbound truck moves toward the median while traffic passes on the opposite side" width="100%"></picture></a>

[Still](../gallery/weather-drive-barstow.webp)

Follow the southbound car at [13:15:30 PST on February 6, 2024](https://xberenguer.github.io/mini-world-blood/drive/#trip=1707245610000,8520000,14000,wx).
Across the median, watch the northbound truck steer left. Its trailer
follows the same bend. At [7×](https://xberenguer.github.io/mini-world-blood/drive/#trip=1707245610000,8520000,7000,wx)
the I-40 overpass and the approaching queue fit in the same frame.
This historical scene provides no current travel information.

## What was reported

[NWS Las Vegas, LSRVEF issued February 7 at 04:12 UTC](https://mesonet.agron.iastate.edu/api/1/nwstext/202402070412-KVEF-NWUS55-LSRVEF)
relays a CHP observation of flooding closing northbound I-15 lane 2
between I-40 and East Main Street. The [Iowa State archive](https://mesonet.agron.iastate.edu/cgi-bin/request/gis/lsr.py?wfo=VEF&sts=2024-02-06T21:00Z&ets=2024-02-06T22:00Z&fmt=csv)
places the **observation** at 21:15 UTC, near 34.89° N, 117.01° W.
Neither closure onset nor reopening was reported. The effect is limited
to that single minute, UTC milliseconds [1707254100000, 1707254160000).
Ordinary traffic outside this window says nothing about actual road status.

[California DMV](https://www.dmv.ca.gov/portal/handbook/california-driver-handbook/navigating-the-roads/)
numbers lanes from the left. [OSM way 119371581](https://www.openstreetmap.org/way/119371581)
had two lanes, with the right lane serving both through traffic and
the East Main exit (way 8014379). Repeat the historical check at
[Overpass](https://overpass-api.de/api/interpreter) with this query.

```overpassql
[out:json][timeout:20][date:"2024-02-06T21:15:00Z"];
way[highway~"^motorway"](34.8864,-117.0083,34.8922,-116.9995);out geom;
```

The return survey at `2026-12-29T09:35:05Z` also records two northbound
lanes. Repeat the query with that date and inspect ways 119371581,
674653754 and 674653753. The two surveys agree on each side of the ramp.
Southbound way 119371541 has three lanes at the crossing.

The [northbound survey](I15RETURN.md) crosses under I-40 westbound
at 184,340.74 m and East Main at 185,115.34 m. National Bridge Inventory
IDs are 54 1175L and 54 0545. The off-ramp branches at 184,756.71 m.
The rounded report coordinate alone projects before I-40. The model
uses 184,540 m, inside the named stretch at 34.88829° N, 117.00512° W.
This is a representative position. The exact flood limits are unknown.
Map data © [OpenStreetMap contributors](https://www.openstreetmap.org/copyright)
under the [Open Database License](https://opendatacommons.org/licenses/odbl/1-0/).

## How the replay estimates movement

The northbound carriageway keeps one broken divider on every trip.
The six TRS1 segments between I-40 and the exit (161584, 161586, 161587,
161589, 161594 and 161596) project to 184,339.73–184,764.77 m on the
return survey. The model places the two streams 1.83 m either side of
the divider and eases into these positions over 90 m and out over 100 m.
The ramps and southbound pavement keep their separate markings.

* Only the bundled weather replay with the return road survey enables
  [the merge](../../src/tripbarstow.blood). Local reports and ordinary
  driving leave it off. [Local MRMS and GOES-18 observations](INCIDENTSKY.md)
  supply estimated precipitation and sky conditions for that minute.
  No water depth or emergency response is reconstructed.
* During the report minute lane 2 vehicles move left over 69 m, leave space
  for the complete rig and return over 98 m before the ramp. Truck
  axles and hitch follow the merge individually on matched pavement.
* Both [existing departure streams](OPPOSING.md) feed one moving queue.
  Each vehicle keeps its identity. Its front-to-back length and arrival
  time determine its slot. The assumed gap includes 2.5 m plus 0.86 s.
  Vehicles start braking farther back when necessary, slow to 8 m/s,
  then accelerate at 1.35 m/s². The normal decrease in through demand
  is deferred to the ramp. The simulation warms up with earlier departures
  to make any seek repeatable.
* The model places 27 vehicles through the narrow section during this
  minute, including 16 from lane 2 and six trucks. These counts, timing,
  speeds, merge shape and queue length are illustrative. CHP supplied
  no movement measurements. Southbound travel time stays unchanged.

## Repeat the checks

Use the same released files as [Halloran](HALLORAN.md), including
`i15-return.bin` and `regional-replay.csv`. Remove `--weather` for the
ordinary view. Each native capture verifies the 2560 × 1664 ASCII frame.

```sh
./projector --drive-view 1707245610000 8489999 1500 --weather
./projector --drive-view 1707245610000 8520000 14000 --weather
./projector --drive-view 1707245610000 8550000 1500 --weather
./projector --drive-at 1798389000000 242036258 7000
blood test --engine native --release --guard -k Barstow
```

At 8,520,000 ms the southbound driver is at 242,036.258 m and 25.053 m/s
in either mode. Total trip time is 15,817,861 ms. The outside frames
match the ordinary view byte for byte. The first and last milliseconds
inside the minute show the restriction. Switching to local weather
or omitting the return road file also restores the ordinary traffic.
The [worker tests](../../tests/drive.cjs) hold this camera within 3 cm
of its target at both time boundaries by shifting the departure time.
They compare the pavement and vehicles with native frames at 14×.

A native 10 Hz camera sweep across the minute at 1.5×, 7× and 14×
found peak northbound vehicle counts of 56, 26 and 15. The smallest
longitudinal gap for bodies within 2.65 m laterally was 9.38 m. On this
Mac the northbound pass averaged 0.30, 0.26 and 0.31 ms respectively,
including slot reconstruction. These timings exclude the rest of the frame.
