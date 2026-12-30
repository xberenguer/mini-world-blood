# Regional traffic in the overview

<a href="https://xberenguer.github.io/mini-world-blood/#view=1798479000000,9984,8880"><img src="https://xberenguer.github.io/mini-world-blood/gallery/regional-sloan.webp?v=28r2" alt="Regional roads around Sloan at the southern valley edge." width="690"></a>

Trace the road alignments at Sloan before checking traffic at a wider scale.

The overlay uses the registered [VFO1 traffic](REGIONALTRAFFIC.md) outside
the illustrated city. It has no feed, route generator or new demand table.
One aggregate represents existing simulated tickets in a single direction,
lane and hour. Most hourly profiles are estimates.

## Integration

Keep one instance with the camera, for example a field named
`cars:WideCars=WideCars{}` on RegionView. Use the two `region_origin`
results in ticks. Supply the motion clock, the selected Vegas sky time
and a light level from 0 to 256. On every overview frame, after copying
the base to the 1280 by 832 RGB field, call

```blood
wide_cars(mut city.lens.field,mut old.cars,city.ridges,x,y,n,city.phase,t,level)
```

Call before moving `old` back, before rain and the single ASCII projection.
The native detail panels operate below n=256. Never accumulate the
overlay on a previous frame or write it to the base. For an optional head
start, call `wide_cars_prepare(mut old.cars,city.ridges,x,y,n)` at camera
setup. The same preparation runs lazily on first use. The loader must have
checked VFO1. Missing traffic leaves the field unchanged.

This targets Ohio's six-argument `rim_travel`. When merging the later
signal controller, carry its lane history and shared release order through
the two calls in `wide_lane`. A bake through `ridge_scene` with VFO1 present
can already contain frozen cars. Check the bake inputs before rollout.

## Projection and limits

* Use the exact motion clock. A held frame can reuse the same taps.
  Pan and zoom reproject immediately. Coalesce visible windows by direction
  and composite by route ID so crossing a tile cannot reorder overlaps.
* Use the existing slot, signal, following, lane, bridge and endpoint rules
  on retained tickets. Grouping reduces queue detail. Freeways retain finer
  groups. Below 40 hourly arrivals per lane every ticket stays individual.
  Power-of-two groups crossfade weight to an actual child. The partial
  group at the end of an hour only contributes its remaining tickets.
* Scale the integrated body and directional lamp kernels by (128/n)^2.
  Split the rounded light among four samples. This is an optical estimate.
  Color saturation, occlusion, edge clipping and sampling affect the result.
  Hidden chords stay hidden. Roof cover requires a matching resident tile.
* Only estimated local links recede by projected endpoint separation,
  reaching zero below eight glyphs on both axes once n reaches 352. Keep
  loops, ramps and the 52 counter-associated rank-one directions. The
  exceptions come from the nonempty counter field in the rank-one rows of
  `tools/outer_pack.py --inventory`. Recheck them on any packet revision.
  The overview inherits sparse corrections and gate visits through
  `rim_count` and `rim_booking`.

See [a four-car transfer on a busy primary road](PRIMARYLIGHTS.md).
The same camera and clock show where two simultaneous reductions once
caused a jump in the night lights.

## Freeways with hourly profiles

The checked VFO1 has eight open rank-seven directions without stops or
signals and with lane or paired profiles. They serve I-15 at 0035360 and
0030717, I-11 at 0030230 and I-215 at 0031250. Only 0035360 uses Sloan
lane counts. The other three use hourly shapes from comparable counters.
Keep the existing demand and lanes.

Every ticket keeps its own image through n=320. For busy lanes the
first two blends finish at n=384 and 512 with one representative for
two and four bookings respectively. On the paired routes, advance the
full following queue before grouping the light. The three transitions
are display choices. By n=624 the previous far schedule resumes. The
wider spread can reduce contrast per cell, especially in daylight.

## Replay

At n=320 compare the individual freeway tickets with `rim_stream` using
the same motion time, window and projection. At n=384 and 512 compare
retained IDs, clocks and brake levels, allowing for faint edge rounding.
For a far control repeat at n=624. A closer view of a signalized road
can show a longer queue because its distant pass still groups drivers
before solving following distances.

Run `blood test --release --guard -k WideCars`. With registered traffic,
check Sloan at pan 11837,14084 at 1798437600000 and 1798479000000, and the
busy northern approaches at -768,-6656 at 1798504538000. Compare the base,
then offsets 0, 16, 100, 1000 and 0 ms on a fresh field each time. Try
n=256, 512, 1024, 2048 and 3309. Verify identical held and rewound frames
and compare overlapping samples after 1, 16 and 80 pixel translations.

The earlier 100 ms prototype replay used Ohio's projection and the staged
day and night surveys. All eight tests and 15 translation checks passed.
At full fit the first 100 ms changed 153 night and 174 day glyph cells.
Across 19 cases with 64 updates each, the largest case means were 0.027 ms
warm and 1.279 ms per update in process CPU time. The largest update was
1.467 ms. First draws after a scene change reached 1.597 ms of CPU time.
An unprepared first full draw took 2.249 ms elapsed. Under load 13 of
1,216 elapsed updates exceeded 1.5 ms, peaking at 2.809 ms. These costs
exclude base rendering, ASCII conversion and host presentation.
