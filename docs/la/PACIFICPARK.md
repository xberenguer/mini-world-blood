# Pacific Park on Santa Monica Pier

<a href="https://xberenguer.github.io/mini-world-blood/la/#view=1798604033000,-23573000,-4705000,11200"><picture><source media="(prefers-reduced-motion: reduce)" srcset="../gallery/la-pacific-park.webp"><img src="../gallery/la-pacific-park.gif" alt="Colored spokes on the Pacific Wheel rotate beside the amber track of the West Coaster."></picture></a>

[The pier in daylight](https://xberenguer.github.io/mini-world-blood/la/#view=1798582662000,-23566000,-4700000,3550) · [Watch the coaster pass the wheel](https://xberenguer.github.io/mini-world-blood/la/#view=1798604033000,-23601000,-4731000,32000) · [After the rides close](https://xberenguer.github.io/mini-world-blood/la/#view=1798614612000,-23601000,-4731000,32000) · [After midnight](https://xberenguer.github.io/mini-world-blood/la/#view=1798618212000,-23601000,-4731000,32000)

On December 29, 2026 at 8:13:53 p.m. Pacific, look for four gold cars
on the helix just southwest of the wheel. The last car follows the first
over each crest. The red and yellow gondolas hang upright as the
wheel turns. At 11:10 p.m. the spokes still change color while all
the gondolas are parked. The lights fade out by midnight.

The wheel occupies a few character cells at the closest unified Earth
view. At that scale look for a changing point of color near the southern
edge of the pier. The dedicated LA camera can show the whole circuit at
[11.2×](https://xberenguer.github.io/mini-world-blood/la/#view=1798604033000,-23573000,-4705000,11200)
and individual gondolas at 32×.

## Measurements

* [OpenStreetMap contributors](https://www.openstreetmap.org/copyright)
  mapped the wheel and five connected one-way West Coaster sections.
  The [dated query](../../tools/terrain/la_pacific.osmql) uses the
  December 30, 2026 01:50:36 UTC pier edition. Derived geometry is under
  [ODbL 1.0](https://opendatacommons.org/licenses/odbl/1-0/).
* A local crop of [USGS 3DEP CA Los Angeles 1 B23](https://s3-us-west-2.amazonaws.com/usgs-lidar-public/CA_LosAngeles_1_B23/ept.json)
  contains 451,309 returns from December 2023. The median deck elevation
  near the rides is 7.56 m. In the scene that becomes local height zero.
  The crown of the wheel is about 26 m above the deck. The rim bands
  shift the center about 1.1 m east and 0.7 m south of the mapped center.
  The sloping panel array above the station follows returns rising to
  about 11.5 m. The panel divisions and framing are estimates.
* The 400.48 m mapped line becomes 407.24 m along the fitted rail.
  The [operator's ride description](https://pacpark.com/santa-monica-amusement-park/roller-coaster/)
  identifies the two helices and two hills. The elevation profile
  follows 38 open-air reference heights selected along those sections.
  Each has at least three returns within 1.65 m horizontally and 0.60 m
  vertically. The 16.19 m lift crest agrees with the advertised scale.
  Where the helices overlap, the earlier section follows the upper
  return band. Under the station roof the rail height is estimated.

## Operation and limits

The [wheel specification](https://pacpark.com/santa-monica-amusement-park/ferris-wheel/)
gives a running rate of 2.5 rpm with boarding stops.
The [operator's fact sheet](https://pacpark.com/wp-content/uploads/2019/07/Pacific-Wheel-Ferris-Wheel-Fact-Sheet.pdf#page=1)
describes twenty gondolas, forty spokes and solar panels on the station.
Blood models the acceleration and stops. The four-car train takes 61.8 s
to complete a circuit using modeled speeds below 35 mph. Neither ride
starts a trip that would run past closing.

The [December 2026 calendar](https://pacpark.com/hours/) was checked
on December 29 Pacific time. The December 1 weather closure applies only
to 2026. The holiday schedule from December 18 through 31 runs from
11 a.m. to 10 p.m. Other months use an estimate based on the operator's
[seasonal guidance](https://pacpark.com/santa-monica-pier-hours/).
An open date does not establish the actual status of any ride or train.
Wet pavement changes reflected light. The model has no live ride feed.

The [published evening program](https://pacpark.com/valentines-day-2020/)
provides the sunset-to-midnight example. This scene uses that interval
as an estimate and computes sunset at the wheel's latitude and longitude.
The color waves are original. The blue and white
[December 18 replay](https://xberenguer.github.io/mini-world-blood/la/#view=1797646272000,-23601000,-4731000,32000)
uses a modeled snowflake pattern for December 10–25, 2026, inspired by
the [December 10 park notice](https://pacpark.com/pacific-parks-ferris-wheel-lights-up-the-holidays/).
Those dates bound the illustration. Actual nightly cue lists are unknown.

## Reproduction

Use Python with NumPy, SciPy, Shapely 2, pyproj, laspy and lazrs.
Keep the downloaded survey outside the checkout.

```sh
scratch=$(mktemp -d)
curl -fsS -A 'MiniWorldBlood/0.1 (https://github.com/xberenguer/mini-world-blood)' \
  --data-urlencode data@tools/terrain/la_pacific.osmql \
  https://overpass-api.de/api/interpreter -o "$scratch/rides.json"
python3 -B tools/terrain/la_pacific.py "$scratch/rides.json" "$scratch/ept" --download
blood test --release --guard -k 'LA Pacific'
```

The preparer checks the six ways and the inventory of 30 lidar nodes.
Subsequent checks work offline without `--download`. Use `--write` only
after reviewing a change in the measurements. No imagery, raw points
or media files are required at runtime.

## Verification and next checks

Five guarded tests cover the dated closure, last departures, the
rotating wheel, independent light timing, train continuity, height,
building depth and time reversal. The native combined renderer passed
the printable ASCII check on six matched views by day, at dusk and at
night. Each comparison used identical time and coast geometry. At 1×
the night pass changed 0.048% of the display, with mean luma on those
pixels rising from 48.9 to 67.7. At 32× the same view gained a visible
ring of programmable lights. The saturation increase is localized to
the yellow rail, gondolas and lit spokes. A return to the night replay
after four intervening times reproduced the entire frame byte for byte.
Check the merged desktop, Linux and browser builds before release.
The next coastal location is Marina del Rey.

On the development Mac, the isolated ride pass took a median 0.047 ms at
1× and 1.141 ms at 32× over 51 samples at each scale. Four full camera
sweeps covered daylight, dusk, night, reversal and a stationary hold.
The medians during motion varied between 76 and 89 ms on the shared
host. These are renderer timings and exclude screen presentation.
