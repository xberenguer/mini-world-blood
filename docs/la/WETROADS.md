# Wet streets and moving lights

<a href="https://xberenguer.github.io/mini-world-blood/la/#view=1707109920000,-18252000,-1316000,4800,wx"><picture><source media="(prefers-reduced-motion: reduce)" srcset="../gallery/weather-la-sawtelle.webp"><img src="../gallery/weather-la-sawtelle.gif" alt="Reflections and spray on I-405 by Olympic Boulevard" width="100%"></picture></a>

[Still frame](../gallery/weather-la-sawtelle.webp) · [Where the water was reported](SAWTELLE.md)

A wet evening at North Spring Street brings out the color of each lamp
and a pair of short wakes behind faster vehicles on US 101. On Broadway
the wakes shrink in a queue. A stopped car can still reflect its brake lights.

## Connect the optional layer

Use `let wet=la_wetness(surface,falling)` with two fractions from 0 to 1.
`surface` is retained road moisture. `falling` is current rain intensity.
Pass zero for an unavailable component. A dry surface produces the original
scene even in fresh rain. Values are clamped and nonfinite input becomes
zero. Below 0.3× leave the effect to the host's regional weather layer.

In `la_backdrop` replace the three detailed road calls in place, after
regional roads and before the buildings. Retain the existing order.

```blood
let streets=la_wet_roads(mut frame.base,map.roads,v,day,wet)
let more=la_wet_echo_roads(mut frame.base,map.echo,v,day,wet)
let south=la_wet_south_roads(mut frame.base,map.southroads,v,day,wet)
```

In `la_render` replace only the detailed traffic call. Use the same
moisture sample for cached roads and moving vehicles. Refresh the backdrop
when either fraction changes, including when a new station record arrives
inside the same ten-second clock bucket. Continue passing the exact UTC
milliseconds for movement.

```blood
let cars=la_wet_traffic(mut frame.surface,frame.depth,map.roads,v,ms,(frame.light.level+128)/256,wet)
```

Existing dry callers, packs and the 5×7 printable ASCII conversion stay
unchanged. This helper reads no weather files. The host controls location,
observation age, accumulation and drying.

## Evidence and modeling

The [FHWA Lighting Handbook](https://highways.dot.gov/sites/fhwa.dot.gov/files/2023-05/FHWA-Lighting-Handbook_0.pdf#page=43)
describes concentrated streaks and lower diffuse pavement brightness in rain.
Water can also [reduce the contrast of ordinary markings](https://www.fhwa.dot.gov/publications/research/safety/15065/002.cfm).
The renderer darkens exposed asphalt more than concrete, softens stripes
and keeps curb and shadow positions. It projects a broken reflection below
each mapped streetlight, clipped to the existing night pavement mask.
The [City streetlight inventory](https://maps.lacity.org/lahub/rest/services/Bureau_of_Street_Lighting/MapServer/0)
guides location, family and nominal power. The 6.4–9.9 m source heights,
hues, intensities and streak widths are visual estimates.

[FHWA's splash and spray study](https://www.fhwa.dot.gov/publications/research/infrastructure/pavements/ltpp/15062/index.cfm)
identifies water film, speed and vehicle characteristics as contributing factors.
Here the paired tire tracks, mist and extra truck spray are illustrative.
US 101 uses the derivative of the existing lane distance curve. Broadway
uses the last 100 ms of motion through the same signal and queue constraints.
Building depth and overpass masks apply before the chassis is drawn.
The [road and traffic guide](../../tools/terrain/LA_ROADS.md) documents
the OpenStreetMap geometry, count sources and simulated admissions.
Individual cars and surface water depths have no live measurements here.

## Replay and checks

With the optional calls wired and all public LA packs available, compare
`(1.0,1.0)`, `(0.48,0.0)` and `(0.0,1.0)` at the same clock. These are
demonstration settings for a [February 2024 storm](https://www.wpc.ncep.noaa.gov/storm_summaries/event_reviews.php?YYYYMMDD=20240204&product=h2).
The first three cameras show the Four Level interchange, North Spring
Street and Broadway at First. The fourth repeats North Spring in daylight.
Advance 500 ms, then rewind to compare the identical frame.

```sh
./projector --la-view 1707105360000 -532000 992000 2350
./projector --la-view 1707105360000 150000 278000 7000
./projector --la-view 1707105360000 -242000 -11000 7000
./projector --la-view 1707170160000 150000 278000 7000
blood test --release --guard -k 'LA wet'
blood test --release --guard -k 'LA traffic'
blood test --release --guard -k 'LA roads'
```

On a Mac release build, median extra nighttime traffic time was about
0.09 ms per frame at Four Level 2.35× and 0.19 ms at North Spring 7×.
Night road caching added about 0.21 and 0.09 ms respectively. These are
local call timings from three alternating dry and wet batches of 24 traffic
frames or six road refreshes, excluding the rest of the scene.
