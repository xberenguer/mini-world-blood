# The car on the Vegas to Los Angeles drive

Look for an orange car with a pale roof and a dark windshield. In
daylight the cast follows the sun. At dusk two low beams appear in
front of the hood. Braking brightens the two rear lamps and the
high central lamp. An amber blink marks a signaled turn.

## Replay the Flamingo Road ramp

Use the shared [car renderer](../../src/tripcar.blood) on a fresh road
surface before the final printable ASCII pass. This scene-level example
works without a desktop or a live feed. The absolute position and the
next chord are from the southbound entrance on the I15B route, 865.26 m
from the start. The September example uses Pacific daylight time at
8:40 pm on September 25, 2026.

```blood
let v=LaView{east:663541.25,north:3998160.49,zoom:7.0}
let p=MapPin{x:v.east,y:v.north}
let l=basin_light(la_date(1790394000000),Conditions{})
trip_car_turn(mut surface,v,p, -1.14, -1.52,l,true, -1,379)
```

The nose points toward lower screen right. For the same entry without a
signal or braking, call `trip_car(mut surface,v,p, -1.14, -1.52,l,false)`.
Compare the last millisecond of the amber pulse above with 380 and 750
on a freshly restored road. Jump to 07:05 that morning
(`1790345100000` UTC ms) to see a long shadow, or 13:00 on June 16
(`1781640000000`) for a short one. The example uses the LA clock to
exercise the lights. In the drive, pass the light at the traveler’s location.

## Drawing and scale

* Both the view centre and the midpoint between the wheels use the
  same projected metre grid, normally EPSG:32611. Only the position
  comes from that point. The east and north tangent points to the next
  route point. The renderer normalizes it and computes the driver's
  right as north, negative east. A zero tangent draws nothing.
* `trip_car_turn` adds two arguments after the brake flag. Turn is
  −1 for left, +1 for right and 0 for straight. Time is simulation
  milliseconds. A 750 ms cycle spends 380 ms on. A bend by itself
  does not switch on a turn signal.
* The modeled body is 4.76 × 1.92 × 1.60 m. Its display scale is
  `zoom + max(0, 16 - zoom)² / 32`. The apparent width on the road
  falls from 10.33 m at 1.5× to 1.94 m at 14×, reaching real scale
  at 16×. This keeps a single driver legible in 5 × 7 cells at wide
  zoom. The midpoint stays fixed. The display size is unsuitable for
  estimating vehicle clearances.
* The body shape, colors, light throw, signal timing and example
  braking are original simulation choices. Four samples per working
  pixel resolve the near faces as the heading turns. Paint the
  1280 × 832 working surface first and use the normal ASCII projection.
  The renderer retains no animation state.

Run `blood test --release --guard -k "Trip car"` to check forward
orientation, left and right signals, solar direction, edge clipping,
pan agreement, replay after a jump and final printable cells.

## Passing freight near Baker

The optional [companion layer](../../src/tripflow.blood) uses the
[427.324 km route](I15ROUTE.md). Load and validate the I15B pack once.
Paint the road, call `trip_companions(mut surface,v,data,s,light,now)`,
draw the featured car and finish the ASCII projection. Here `s` is
distance in metres along the route and `now` is simulated UTC in
milliseconds. The layer draws only on through I-15 and I-10, stages 2
and 4. It leaves the entrance, Ontario connector, downtown spur and
street stages alone.

At **Baker, 13:01:23.500 PDT on June 16, 2026**, a truck starts this
replay 41.91 m ahead in the lane to the right. Use `dt` equal to 0,
8000 and 16000, then go back to zero. The 29.5 m/s camera run is a
controlled illustration of the pass. The normal trip has a separate
speed profile.

```blood
let now=1781640083500i64+dt
let s=142275.81+29.5*dt.to_f64()/1000.0
let d=i15_sample(data,s)
let v=LaView{east:d.east,north:d.north,zoom:7.0}
trip_companions(mut surface,v,data,s,light,now)
trip_car(mut surface,v,MapPin{x:d.east,y:d.north},d.de,d.dn,light,false)
```

At the same start distance, `1790394048500` UTC ms gives a night
pass. For a side view at Cajon Pass, use 325265.30 m and
`1781640058000` UTC ms. Compare with 73337.47 m where the inspection
lane is clear. Daylight casts and night beams land before the vehicles.
Paint order follows screen depth. The tractor and trailer follow
separate chords meeting at their hitch. The truck is about 20 m
long, 2.5 m wide and 4 m tall in this model.

### What controls the traffic

* The [Caltrans 2024 truck workbook](https://dot.ca.gov/-/media/dot-media/programs/traffic-operations/documents/census/2024/2024-truck-aadt-a11y.xlsx)
  reports estimated annual average daily volumes. At I-15 and SR 127
  near Baker, five-axle counts were 5,831 of 38,000 and 5,689 of
  39,000 on the two legs (rows 706–707). At I-10 and SR 57/71 in
  Pomona, they were 8,402 of 210,000 and 9,998 of 258,000 (rows
  534–535). These estimates describe the road over a year. They
  cannot establish a passing time, a lane or the traffic in a single
  direction.
* The simulation takes those rough shares as cues. In a cycle of
  4,096 departures from each modeled lane, 619 right-lane departures
  are semis on I-15, and 237 on I-10. The difference is most visible
  on the two-lane desert road, where the right lane supplies all the
  passing scenery. The left stream, where present, adds only cars.
  This is a sparse selection of traffic. It does not reproduce the
  reported volume or use live tracking.
* Departure intervals average 8 seconds on the right and 11 on the left
  on I-15, and 7 seconds on either side on I-10. Offsets vary by up to
  24% of an interval. Open-road speeds are 24.3 and 31.0 m/s, with
  slower urban and mountain sections. A continuous clock per lane
  preserves the order and separation of the vehicles. Vehicles fade
  near the enlarged driver at wide zoom. A truck in the foreground
  also fades when its projected roof would hide the featured car.
* Adjacent lane centres are 3.66 m apart. The [lane profile](I15PROFILE.md)
  gives two lanes on I-15 at
  88.285–110.700, 140.330–170.230 and 176.425–241.770 km. Those sections
  have no left stream. The transitions use a 150 m fade. At
  [Mountain Pass](I15ROUTE.md#mt-pass-inspection-lanes), the truck
  stream clears 71.580–75.640 km and all companions clear
  73.050–73.600 km. These buffers around the passenger route are
  modeled. Lane tags are from © [OpenStreetMap contributors](https://www.openstreetmap.org/copyright)
  under [ODbL 1.0](https://opendatacommons.org/licenses/odbl/1-0/),
  December 29, 2026, 09:35:05 UTC, sampled at 5 m along southbound I-15.

Run `blood test --release --guard -k "Trip companions"` for the
synthetic straight-road replay, lane and stage limits, driver clearance,
camera jumps and printable-cell tests. Use the I15B pack for the
geographic examples above.
