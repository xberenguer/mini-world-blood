# A gap in the headlights south of Jean

At [01:00 PST on February 22, 2023](https://xberenguer.github.io/mini-world-blood/drive/#trip=1677054566262,1833738,7000,wx),
the orange car passes a permanent counter on I-15. Look across the
median. A [later crossing at 01:03:11](https://xberenguer.github.io/mini-world-blood/drive/#trip=1677054757152,1833738,7000,wx)
shows one northbound car passing through the middle lane. These are
two departures that reach the same place. The individual pass times
are simulated.

The [National Weather Service storm report](https://mesonet.agron.iastate.edu/api/1/nwstext/202302230344-KVEF-NWUS55-LSRVEF)
records the southbound wind closure at Primm at 21:46 the previous
evening. Northbound counts fell sharply about 11 km farther north.
The counter alone cannot say why, which lanes were open or how fast
anyone drove. The [southbound wait](PRIMM.md) keeps its own evidence
and timetable. This counter adds no stop or speed limit.

| 1:00 a.m. · Quiet northbound lanes | 1:03 a.m. · A passing car |
| --- | --- |
| <a href="https://xberenguer.github.io/mini-world-blood/drive/#drive=1677054566262,49763392,7000,wx"><img src="../gallery/weather-drive-ivanpah-lull.webp" alt="A gap in northbound headlights in the same view three minutes earlier" width="100%"></a> | <a href="https://xberenguer.github.io/mini-world-blood/drive/#drive=1677054757152,49763392,7000,wx"><picture><source media="(prefers-reduced-motion: reduce)" srcset="../gallery/weather-drive-ivanpah-count.webp"><img src="../gallery/weather-drive-ivanpah-count.gif" alt="A pair of headlights passes on the opposite carriageway south of Jean" width="100%"></picture></a> |

## Check the observations

Use [NDOT TRINA](https://gis.dot.nv.gov/agsphs/rest/services/TRINA_Stations/FeatureServer/0)
with `Name='0035440'`. NDOT places the counter 4.2 miles south of Jean
Exit 12. Project its published decimal fields 35.720406, −115.363100
to EPSG:32611. The closest points on the two drive lines are 376,739.04 m
[northbound](I15RETURN.md) and 49,763.39 m [southbound](I15ROUTE.md),
2.01 m and 25.34 m from the station point respectively.

In [FHWA TMAS 2023](https://data.transportation.gov/Roadways-and-Bridges/Travel-Monitoring-Analysis-System-TMAS-Traffic-Vol/kv7k-jsg5),
filter state 32, station `035440`, direction 1. Each Wednesday has one
record for each of three lanes in all 24 hours. Use [lane 1 on the right](https://highways.fhwa.dot.gov/sites/fhwa.dot.gov/files/2022_TMG.pdf#page=171)
and [hour starts](https://highways.fhwa.dot.gov/sites/fhwa.dot.gov/files/2022_TMG.pdf#page=181)
in local time. All three dates use PST, UTC−8. The table sums the
northbound lanes. The comparison dates retain ordinary traffic.

| Wednesday in 2023 | 00:00 | 01:00 | 02:00 | 03:00 |
| --- | ---: | ---: | ---: | ---: |
| [February 15](https://xberenguer.github.io/mini-world-blood/drive/#trip=1676449766262,1833738,7000,wx) | 304 | 248 | 218 | 215 |
| [February 22](https://xberenguer.github.io/mini-world-blood/drive/#trip=1677054566262,1833738,7000,wx) | 64 | 27 | 40 | 152 |
| [March 8](https://xberenguer.github.io/mini-world-blood/drive/#trip=1678264166262,1833738,7000,wx) | 376 | 301 | 289 | 275 |

February 22's 01:00 hour had 16, 9 and 2 passages from right to left.
Southbound direction 5 still had 103. The southbound simulation
only has two companion streams alongside the driver, so it retains
its ordinary passing traffic. The 03:00 hour provides context for
the recovery and receives no adjustment.

## Reproduce the selection

Only the early [Primm replay](PRIMM.md) uses this adjustment. Both
the driver and the approaching vehicle must cross the station from
08:00 UTC up to but excluding 11:00 UTC. Each vehicle's arrival
follows from its original lane clock, even on a seek. A crossing
within 60 seconds of the driver's receives the full adjustment.
From 60 to 120 seconds a second stable draw restores ordinary demand
gradually. More distant vehicles keep the ordinary model. These
limits bound the encounter, so a passing car keeps its headlights
and identity even across an hour boundary.

For each of the nine lane-hours, reconstruct the [usual traffic](OPPOSING.md)
in 1.5-second slots. Divide each slot's integer admission sample by
its ordinary vehicle-class probability at the projected crossing.
For a measured count of N, take the integer part of the midpoint
between ranks N and N+1 in ascending order. The nine cutoffs in
`src/tripivanpahflow.blood` retain the first N tickets at the counter.
Vehicle types, lane speeds and spacing still follow the ordinary model.

The guard recomputes the cutoffs and checks all nine totals. The road
probe places the camera at the station for each of the 131 crossings
and checks the body and lights 400 ms before, at and 400 ms after the
pass at 1.5×, 7× and 14×. A single moving driver sees only a fraction
of these vehicles.

At 09:00 UTC the [regional NOAA samples](MOJAVEWEATHER.md) at this
position show 0 mm/h on radar and 100% cloud cover. The adjustment uses
the archived trip and counter clock. Switching off weather restores
the ordinary traffic and timetable. The two comparison dates, those
same February 22 frames with weather off, and the [Primm view](PRIMM.md)
at outbound metre 61,010 should retain their original frames.

```sh
blood test --engine native --release --guard -k 'Trip opposing Ivanpah'
tools/check_i15_opposing.sh "$MAPS/i15-route.bin" "$MAPS/i15-return.bin" "$MAPS/i15-streets.bin"
cd "$MAPS"
./projector --drive-view 1677054757152 1833738 7000 --weather
```
