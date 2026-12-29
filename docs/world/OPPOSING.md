# Oncoming traffic during the Las Vegas to Los Angeles drive

The other carriageway uses the [return survey](I15RETURN.md) and the
freeways already in the [outbound road grid](I15ROUTE.md). I-15 north
is visible in outbound stage 2 and I-10 east in stage 4. Connectors,
inspection lanes and city streets do not generate oncoming vehicles.
This layer simulates traffic. It does not track individual trips.
On February 22, 2023, compare [the sparse traffic south of Jean](IVANPAHFLOW.md)
with [the queue at Primm](PRIMM.md).
At [El Monte](ELMONTE.md), follow the inside eastbound stream across
the shared Rio Hondo deck and see the westbound ExpressLanes diverge.

## Load and draw

Supply the optional 25,588-byte `i15-return.bin` separately. Validate
`i15_return_valid(north)` once on load and use an empty slice if absent.
Keep the existing `trip_map_valid` check for the outbound files. After
`trip_station_ground` and immediately before `trip_companions`, call

```blood
trip_opposing(mut frame.field,v,north,map.streets,car.pin,light,now)
```

The result counts vehicles submitted before foreground occlusion.
The [shared car and truck painters](TRIPCAR.md) project shadows and
headlamps first, then draw vehicles from back to front. The main car,
its neighbours, bridge decks and buildings still draw in their original
order. An empty return draws nothing. There is no extra image or clock.

## Which road carries the traffic

[OpenStreetMap contributors](https://www.openstreetmap.org/copyright),
ODbL 1.0, supply the dated I15N route including its turns and distances.
The U.S. Census Bureau's [2026 TIGER/Line All Roads](https://www.census.gov/geographies/mapping-files/time-series/geo/tiger-line-file.html)
supplies TRS1 pavement. These independent axes disagree in places.
At each vehicle, [the matcher](../../src/tripmatch.blood) casts a normal
to a 30 m I15N chord and searches local 512 m tiles. It accepts only a
freeway axis within 16 m whose tangent agrees within about 10 degrees.
Two distinct candidates more than 1.1 m apart suppress the vehicle.
The car centre and both ends must match, plus the trailer midpoint and
hitch for an articulated truck. A failed match leaves a gap. The camera
does not move the highway or assign traffic to the nearest ramp.

TRS1 shows up to three streams with 3.66 m spacing. The left stream
tapers out before each mapped two-lane run. A metre-by-metre comparison
against the outbound centre and displayed shoulder also identified
short clearance conflicts near return metres 56,850, 64,390 and
135,080. The left stream stays closed across those intervals. At each
of the [86 selected overhead crossings](I15RETURN.md) a signed distance
test excludes intersecting roofs. Shadows and headlights have an extra
23 m margin. Crossings beyond this inventory can still look flat.

## What sets the hour, volume and truck mix

* [FHWA TMAS 2023](https://data.transportation.gov/Roadways-and-Bridges/Travel-Monitoring-Analysis-System-TMAS-Traffic-Vol/kv7k-jsg5)
  provides Nevada northbound lane totals. Direction 1 is north and
  lane 1 is the outside lane in the [Traffic Monitoring Guide](https://highways.fhwa.dot.gov/sites/fhwa.dot.gov/files/2022_TMG.pdf#page=171).
  At Primm, station 031110 has 310 complete two-lane days. Near Jean,
  035440 has 332 complete three-lane days. The model averages each
  weekday and hour separately, interpolates between local half-hours
  and normalizes by a seven-day week. The desert uses the matching
  lane profile, including the shift to the outside lane overnight.
* The [Caltrans 2024 truck census](https://dot.ca.gov/-/media/dot-media/programs/traffic-operations/documents/census/2024/2024-truck-aadt-a11y.xlsx)
  gives two-way annual daily traffic and five-axle counts. Divide by
  48 for an approximate directional hourly mean. Examples include
  I-10 at I-605 and Pomona (rows 531–535), I-15 near I-10, US 395 and
  Barstow (689–701), and Baker to Nipton (706–708). At Baker SR 127
  the two sides give 38,000 and 39,000 vehicles a day and 5,831 and
  5,689 five-axle trucks. The model uses 805 and 120 per hour.
  The Primm profile is a proxy for Baker.
* [NDOT's 2025 counts](https://gis.dot.nv.gov/agsphs/rest/services/TRINA_Stations/FeatureServer/0)
  anchor the approach through Primm (0031110), Jean (0035440), Sloan
  (0035360), St Rose (0030842, 0030728) and the Strip (0037246,
  0035340, 0030052). The [0030052 northbound report](https://gis.dot.nv.gov/TrafficInformation/Hourlys/HourlyTrina/2023/0030052.pdf)
  covers April 18–25, 2022. Sum its seven N readings at each hour
  for the 702,285-observation metropolitan profile. Its annual directional
  share, 93,501 of 179,715, scaled to 178,000 vehicles in 2025, gives
  about 3,859 per northbound hour. The model attenuates this daily
  pattern outside the Strip. This is an approximation in the LA basin.
* [NDOT's 2025 class report for Jean](https://gis.dot.nv.gov/TrafficInformation/Annual_Class/2025/Annual%20Class_00354402025.pdf)
  estimates 3,435 northbound five-axle semitrailers in 22,925 vehicles
  per day from 334 days. Right, middle and left means are 2,665, 732
  and 38. To estimate the hourly truck curve, weight each lane's
  normalized hourly volume by those annual counts. Display the rigs in
  the right and middle streams in proportion to 2,665 and 732, or
  91% outside on two-lane roads. These hour-by-class estimates and
  the transitions between count sites are modeled.

[Departure times](../../src/tripdemand.blood) use independent lanes with
1.5 s opportunities, a smooth 32-slot displacement and fine jitter.
Each 65,536-slot cycle lasts 27 h 18 min 24 s. The shortest possible
gap exceeds 1.135 s. Across a cycle, 6.63–6.68% of adjacent lane
opportunities align within 50 ms modulo 1.5 s. Class-specific thinning
opens longer gaps. Speed is assumed at 20.8–30.6 m/s depending on
section and lane. A continuous distance clock preserves vehicle order
through speed changes. The [Barstow crossing](BARSTOW.md) keeps its
two lane centres even with weather off. Only the archived closure minute
adds a northbound merge. [North of Jean](JEAN.md), a measured September
2023 slowdown changes speeds and spacing for one quarter-hour. The model
has no live congestion input.

## Reproduce the checks

From the project root, use an empty scratch directory as `$TMPDIR`.
The two public queries select 39,072 lane-hour rows in total. The
[generator](../../tools/terrain/check_i15_hours.py) checks sorted digests,
rejects duplicate lane-hours and uses only complete 24-hour days.

```sh
for station in 031110 035440; do
  curl -fsSLG 'https://data.transportation.gov/resource/kv7k-jsg5.json' \
    --data-urlencode '$limit=36000' \
    --data-urlencode "\$where=state_cd=32 AND fsystem_cd=1 AND station_id='$station' AND direction=1" \
    --data-urlencode '$select=month,day,day_of_week,lane,hours,veh_count' \
    -o "$TMPDIR/$station.json"
done
python3 tools/terrain/check_i15_hours.py "$TMPDIR/031110.json" "$TMPDIR/035440.json" | cmp - src/tripcounts.blood
blood test --engine native --release --guard -k 'Trip opposing' -k 'Trip companions' -k 'I-15 return' -k 'I-15 drive'
tools/check_i15_opposing.sh "$MAPS/i15-route.bin" "$MAPS/i15-return.bin" "$MAPS/i15-streets.bin"
```

The standalone proof checks 4,274 poses at 100 m intervals, same-lane
separation, headings, lane counts, deck masks, empty inputs, printable
output and 336 timed draws per zoom. The following fixed-camera counts
average 120 samples in the stated local hour, counting vehicles at
least half opaque before foreground occlusion. Passages use a stationary
northbound counter before geometry masks. The observed column gives
the historical hourly mean at the named source station. The simulation
uses annual scaling and interpolation, so these values can differ.

| Outbound metre | Local start, June 2026 | Source | Observed / h | Model / h (rigs) | Mean km/h | 1.5× | 7× | 14× |
| ---: | --- | --- | ---: | ---: | ---: | ---: | ---: | ---: |
| 3,368.5 | Tue 16, 01:00 | Strip | 858 | 826 (94) | 91 | 24.8 | 5.1 | 2.5 |
| 3,368.5 | Tue 16, 13:00 | Strip | 6,218 | 5,687 (166) | 91 | 170.2 | 35.0 | 15.4 |
| 49,763.4 | Sun 21, 04:00 | Jean | 180 | 167 (38) | 97 | 4.0 | 0.9 | 0.5 |
| 49,763.4 | Fri 19, 15:00 | Jean | 2,484 | 2,377 (319) | 101 | 55.8 | 12.5 | 6.4 |
| 62,600.8 | Sun 21, 04:00 | Primm | 175 | 163 (27) | 92 | 4.1 | 0.9 | 0.5 |
| 62,600.8 | Fri 19, 15:00 | Primm | 2,363 | 2,202 (261) | 94 | 54.1 | 12.2 | 6.4 |
| 142,275.81 | Sun 21, 04:00 | Primm proxy | 175 | 174 (35) | 92 | 3.9 | 0.8 | 0.4 |
| 142,275.81 | Fri 19, 15:00 | Primm proxy | 2,363 | 2,145 (228) | 94 | 47.7 | 10.2 | 5.1 |
