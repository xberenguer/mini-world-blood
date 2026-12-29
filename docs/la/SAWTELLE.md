# A flooded stretch of I-405

<a href="https://xberenguer.github.io/mini-world-blood/la/#view=1707109920000,-18252000,-1316000,4800,wx"><picture><source media="(prefers-reduced-motion: reduce)" srcset="../gallery/weather-la-sawtelle.webp"><img src="../gallery/weather-la-sawtelle.gif" alt="Reflections and spray on I-405 by Olympic Boulevard" width="100%"></picture></a>

[Still frame](../gallery/weather-la-sawtelle.webp) · [Replay guide](../world/WEATHER.md)

At 9:12 p.m. PST on February 4, 2024, look along both carriageways by
Olympic Boulevard in West Los Angeles. Move the clock ahead by half a
second to see the taillights and tire spray move through reflected light.

## What was reported

The National Weather Service in Los Angeles [relayed a 9:02 p.m. law
enforcement report](https://mesonet.agron.iastate.edu/api/1/nwstext/202402050507-KLOX-NWUS56-LSRLOX)
of a foot of water across I-405 near Sawtelle Boulevard. Its [event
summary](https://mesonet.agron.iastate.edu/api/1/nwstext/202402121340-KLOX-NWUS56-LSRLOX)
also records widespread flooding on I-405 near Olympic at 9:20 p.m.
Both reports give 34.04° N, 118.44° W, rounded to hundredths of a degree.
The [Santa Monica Airport observations](https://mesonet.agron.iastate.edu/cgi-bin/request/asos.py?station=SMO&data=wxcodes&data=vsby&data=skyc1&data=skyl1&year1=2024&month1=02&day1=05&hour1=05&minute1=00&year2=2024&month2=02&day2=05&hour2=05&minute2=21&tz=UTC&format=onlycomma&report_type=3&report_type=4)
at 9:03 and 9:20 p.m. show heavy rain, mist, 300 ft overcast and visibility
of 1¾ and 2½ miles. This station is 2.17 km from the close camera.

## What the model adds

The reported point falls between 36 and 63 m from the two through
centerlines. The [National Bridge Inventory](https://services.arcgis.com/xOi1kZaI0eWDREZv/ArcGIS/rest/services/NTAD_National_Bridge_Inventory/FeatureServer/0)
identifies structure 53 0706 carrying I-405 over Olympic just southeast of
the camera. Six verified segments in tile 427 of LRS1 follow LRT1 paths
2 and 3. Only those segments can show the extra pool. Its reflected sky
fades over the last 110 m of a modeled 190 m reach on either side.
The effect requires local rain and wet pavement. It fades in and out in
ten-second steps within the two reported minutes and the interval between
them. Exact water extent, direction, depth profile and duration are unknown.

Across the region the host supplies the same camera moisture used for
[detailed roads](WETROADS.md). Exposed pavement darkens, lane lines
soften and the modeled lamps cast broken reflections. Vehicles use the
current lane speed for tire spray, including those admitted in the previous
hour. Building and bridge masks still apply. The [Caltrans reference
counts and simulated movements](../../tools/terrain/LA_REGIONAL_TRAFFIC.md)
are unchanged. The reports establish neither closures nor observed speeds.

## Replay and checks

Use the public LA surveys and the regional weather replay. The first two
cameras show the pooling. The third shows wet pavement on the I-10 stack
in daylight. The fourth uses dry weather one week later. The last disables
observations at the original instant.

```sh
./projector --la-weather 1707109920000 -18252000 -1316000 4800
./projector --la-weather 1707109920000 -18252000 -1316000 2350
./projector --la-weather 1707170160000 -17634000 -2260000 4800
./projector --la-weather 1707774960000 -17634000 -2260000 4800
./projector --la-view 1707109920000 -18252000 -1316000 4800
blood test --release --guard -k 'LA wet'
```

With the first camera, compare 1707109319999 and 1707110460000.
Ordinary rain remains visible on both sides of the pooling interval.
The roads and vehicles share the selected local weather. The wider map
keeps the same district boundaries, so crossing a bridge or zooming out
does not paint tire spray over buildings or through an overpass.
