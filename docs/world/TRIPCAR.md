# The car on the Vegas to Los Angeles drive

Look for an orange car with a pale roof and a dark windshield. In
daylight the cast follows the sun. At dusk two low beams appear in
front of the hood. Braking brightens the two rear lamps and the
high central lamp. An amber blink marks a signaled turn.

## Replay the Flamingo Road ramp

Use the shared [car renderer](../../src/tripcar.blood) on a fresh road
surface before the final printable ASCII pass. This scene-level example
works without a desktop or a live feed. The absolute position and the
next chord are from the southbound entrance on the I15A route, 865.26 m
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
