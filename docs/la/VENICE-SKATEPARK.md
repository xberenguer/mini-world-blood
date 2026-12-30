# Venice Skatepark

<a href="https://xberenguer.github.io/mini-world-blood/la/#view=1784402075000,-21571000,-7092000,32000"><picture><source media="(prefers-reduced-motion: reduce)" srcset="../gallery/la-venice-deep.webp"><img src="../gallery/la-venice-deep.gif" alt="A skater carves through the deep end while the next group watches beside the coping."></picture></a>

<a href="https://xberenguer.github.io/mini-world-blood/la/#view=1784402059000,-21564000,-7111000,32000"><img src="../gallery/la-venice-snake.webp" alt="Sunlit concrete transitions in the snake run at Venice."></a>

[Whole park](https://xberenguer.github.io/mini-world-blood/la/#view=1784402059000,-21571000,-7109000,15600) ·
[Deep bowl](https://xberenguer.github.io/mini-world-blood/la/#view=1784402059000,-21571000,-7092000,32000) ·
[Snake run](https://xberenguer.github.io/mini-world-blood/la/#view=1784402059000,-21564000,-7111000,32000) ·
[Path lights](https://xberenguer.github.io/mini-world-blood/la/#view=1784437800000,-21571000,-7109000,15600)

The [city project report](https://www.laparks.org/sites/default/files/pdf/commissioner/2008/jun18/08-170.pdf#page=2)
describes a 16,000 square foot in-ground concrete park. The
[designer](https://www.skateparks.com/portfolio-collections/our-projects/venice-beach-skatepark)
identifies the bowls, street terrain and snake run. The deep end
sits about 2.7 m below its coping in the model. In afternoon light
the shadow moves across the floor. The front lip hides parts of the
lower slope in the shared LA projection.

## How the surfaces were measured

* [OpenStreetMap relation 10311632](https://www.openstreetmap.org/relation/10311632)
  includes the deck and four interior rings. Ways
  [640607373](https://www.openstreetmap.org/way/640607373),
  [640607374](https://www.openstreetmap.org/way/640607374),
  [640607372](https://www.openstreetmap.org/way/640607372) and
  [641575476](https://www.openstreetmap.org/way/641575476) correspond
  to the deep and lower bowls, snake run and street area. The outside
  envelope also covers the perimeter walks and an island. Its roughly
  2,160 m² includes considerably more than the quoted riding area.
* The [USGS 3DEP B23 survey](https://s3-us-west-2.amazonaws.com/usgs-lidar-public/CA_LosAngeles_1_B23/ept.json)
  includes returns dated December 4–8, 2023 UTC. Use the same
  [LA frame](BEACH-RELIEF.md) with local park origin (−21571, −7109) m.
  Compare half-metre inner and outer samples on the ring boundaries
  against the raised deck. Best east offsets across the four features
  range from 1.1 to 1.4 m. Apply a common 1.3 m east,
  0.1 m south correction. The clipped outer envelope contains 25,254
  class 1 or 2 returns below 6.32 m NAVD88.
* In the LA ground plane take the two projection rows from
  [la_xy](../../src/laprojection.blood), divide by 0.3854 and 0.27
  respectively, then sample at 0.8 m intervals. Clip to the corrected
  outline with 0.3 m clearance. Use the median of the nearest seven
  filtered elevations, level the 5.63–5.81 m deck band at 5.73 m,
  subtract 5.20 m and quantize to 25 mm. The 3,469 retained heights
  are a simplified surface. The mesh cannot resolve every vertical
  face. Blood calculates normals, sunward obstructions, wet concrete
  and the visible profile. The street rail and four short treads
  approximate a measured rise by the ledge.
* [East fence](https://www.openstreetmap.org/way/640590208), [south
  fence](https://www.openstreetmap.org/way/749620872) and
  [island fence](https://www.openstreetmap.org/way/749620873) follow
  the same registration. Nine waste baskets use nodes 6920050046–53
  and 6987230723. Three 7.5 m path lights use nodes 6920050054–56
  with centers adjusted to nearby returns above 11 m NAVD88. The
  placement of portable bins can change. Bin dimensions, paint,
  finish and light distribution are illustrative. The lights serve
  the perimeter after dark.
* All mapped outlines and fixture references are © [OpenStreetMap
  contributors, ODbL](https://www.openstreetmap.org/copyright) at
  2026-12-30 01:50:36 UTC. The source query used elements with
  geometry inside (33.98593, −118.4793, 33.98982, −118.47425).
  No source cloud, map dump or image ships with this detail.

## Watch a session

[All three lines](https://xberenguer.github.io/mini-world-blood/la/#view=1784402075000,-21571000,-7106000,19200) ·
[Turn at the deep end](https://xberenguer.github.io/mini-world-blood/la/#view=1784402075000,-21571000,-7092000,32000) ·
[Lower bowl](https://xberenguer.github.io/mini-world-blood/la/#view=1784402075000,-21571000,-7112000,32000)

At 12:14 p.m. Pacific on July 18, 2026, the dry replay has a skater
in each of three separate runs. Each starts and finishes on the deck.
The upper body leans with lateral acceleration. The deck pitches with
the two wheel contacts. At 32× a standing person occupies roughly
four character rows, so a helmet and pads read as short contrasting
strokes. Spectators gather along the east fence.

The [visitor guide](https://www.visitveniceca.com/2015/06/17/venice-skate-park/)
lists a daily 9 a.m. start. The model uses
[Los Angeles Municipal Code §63.44 N.1](https://codelibrary.amlegal.com/codes/los_angeles/latest/lamc/0-0-0-159459)
instead. Sessions open at noon on weekdays and at 9 a.m. on weekends
and holidays, and end at local sunset. Wet conditions cancel riding.
Holiday dates use the project's federal approximation. High wind
suppression, seasonal attendance and turnover are modeled. Activity
starts with replay year 2021. Coverage omits the [2020
closure](https://www.laparks.org/sites/default/files/pdf/SAFERLAORDER2020.03.19%28REV2020.06.01%29.pdf#page=4)
and the temporary sand fill.

The paths and speeds are illustrative. Longer distances between
equal-time knots model speed on the flats. The line slows on tighter
turns. An independent 1 ms sweep of each complete lap checked the
center and both ends of an 82 cm board against each simplified rim.
The entry and exit deliberately cross the rim. No measured person,
recorded run or live attendance enters the scene.

| Feature | Lap | Minimum board clearance from its rim |
|---|---:|---:|
| Deep bowl | 8.595 s | 0.53 m |
| Lower bowl | 7.759 s | 0.62 m |
| Snake run | 19.353 s | 1.16 m |

## At playable zoom

The July 18, 2026 concrete and trim comparison uses UTC milliseconds 1784402059000,
1784430900000 and 1784437800000 at the origin. Final-frame mean
luma over changed pixels at 32× moves from 195 to 170 at midday,
40 to 49 at dusk and 13 to 17 at night. Adjacent unchanged pixels
average 177, 47 and 15. More contrast follows the bowl walls and
three lamps. Less than 0.03% of affected pixels have a channel
spread above 85 in these three frames.

The grounded pass measured 0.055, 0.251 and 1.116 ms in isolation
at 1×, 11.2× and 32× on a local release run. These are medians of
20 warm samples. They exclude the rest of the city, the final ASCII
conversion and desktop presentation. A separate 48-frame sweep
through daylight, dusk, night, zoom reversal and a hold checked the
final glyphs. Use the `LA Skate` guard filter to check survey limits,
depth, projected alignment and an integer-pixel pan.

The separate rider and spectator pass measured about 0.021 ms at
32× in one release sweep. At 1784402075000, a 120 by 60 character
crop centered on the deep bowl changed at 3,303 final pixels after
860 ms, then returned exactly to the first frame on a seek back.
At 1× the session adds no pixels. At dusk and night frames with and
without the riders matched at 1×, 11.2× and 32×. Fixed-camera replay
checks also cover wet surfaces, strong gusts, depth and handoff gaps.
