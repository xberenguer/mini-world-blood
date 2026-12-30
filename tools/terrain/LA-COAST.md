# The Los Angeles shoreline

[Santa Monica Pier](https://xberenguer.github.io/mini-world-blood/la/#view=1798488000000,-23601000,-4674000,5500) · [Manhattan Beach](https://xberenguer.github.io/mini-world-blood/la/#view=1798488000000,-16005000,-18646000,7000) · [Berth 404](https://xberenguer.github.io/mini-world-blood/la/#view=1798478546000,-1599000,-35920000,6000)

These cameras need the coastal build. The Pages viewer updates independently.

Follow [a ship into San Pedro Bay](PORTTRAFFIC.md) and [a box from a vessel to a chassis](PORTYARDS.md). The default scene uses simulated ships. The native geographic desktop accepts opt-in local observations. A vessel schedule cannot supply a position. Raw tracks, receiver snapshots and identifiers stay outside Git.

<a href="https://xberenguer.github.io/mini-world-blood/la/#view=1798604033000,-23573000,-4705000,11200"><picture><source media="(prefers-reduced-motion: reduce)" srcset="../../docs/gallery/la-pacific-park.webp"><img src="../../docs/gallery/la-pacific-park.gif" alt="Colored spokes on the Pacific Wheel rotate beside the amber track of the West Coaster."></picture></a>

[Pacific Park](../../docs/la/PACIFICPARK.md) shares Santa Monica Pier's mapped deck. The wheel and coaster keep time while the surf moves beneath.

## From sand to sheltered water

The [dated query](la_coast.osmql) samples the coast west of the harbor survey. Source geometry © [OpenStreetMap contributors](https://www.openstreetmap.org/copyright) under [ODbL 1.0](https://opendatacommons.org/licenses/odbl/1-0/), 30 December 2026 at 01:50:36 UTC. The 112.99 km figure includes inlets, structures and islands. The renderer projects this geography in UTM zone 11N, retaining openings in pier decks and actual water in the Marina del Rey basin. It identifies sandy, rocky, sheltered and artificial edges independently. A data boundary cannot generate breaking waves.

Beach colours, offline wave periods, runup, deck finishes and widths for structures drawn as lines are illustrative. A matching [native marine report](../../docs/PORTMET.md#santa-monica-bay-beyond-the-breakers) can drive swell and wind chop beyond the breakers in Santa Monica Bay. Projected geometry uses eighths of a metre for storage. Survey accuracy is lower and varies by feature.

### Breaking surf

[Playa del Rey at Ballona Creek](https://xberenguer.github.io/mini-world-blood/la/#view=1798582662000,-19732000,-10096000,7000) · [Santa Monica waterline](https://xberenguer.github.io/mini-world-blood/la/#view=1798582662000,-23520000,-4820000,11200)

At Playa del Rey the 37 surveyed sections guide the moving edge and wet sand. [Another 118 profiles](../../docs/la/TIDAL-PROFILES.md) cover sections of Santa Monica, Venice, Manhattan Beach, Hermosa and Rosie’s Dog Beach. Five bits of each eight-byte surf sample encode the run on surveyed open shores. At other surf sites they bend the crest. Rosie’s uses the separate Belmont shore pass. The model varies the length and width of white water as a crest breaks and then leaves a weaker trail. It follows the distinction between [wave runup and the swash zone](https://www.usgs.gov/centers/spcmsc/science/swash-regime). The phases and texture are simulated. Project 513, the rock jetties, enclosed channel and pier decks are excluded from this effect.

## Point Fermin to Cabrillo

[Point Fermin cliffs](https://xberenguer.github.io/mini-world-blood/la/#view=1798582662000,-5730000,-37860000,3550) · [Outer Cabrillo](https://xberenguer.github.io/mini-world-blood/la/#view=1798582662000,-4163000,-38190000,16000) · [Harbor approach](https://xberenguer.github.io/mini-world-blood/la/#view=1798582662000,-4560000,-38030000,1000)

The open coast and the harbor chart now overlap through the entire 1.3 km transition. The seaward beach face continues across the chart edge. The sheltered basin, shipping channels and navigational masks keep their own geometry. The four layers have 224 sea polygons, 150 exposed surfaces, 244 small pier groups and 114 public decks and lifeguard posts after combining, clipping and splitting shapes.

The [USGS 3DEP Los Angeles B23 survey](https://s3-us-west-2.amazonaws.com/usgs-lidar-public/CA_LosAngeles_1_B23/ept.json) yielded 695,422 ground returns in the sampling window from 3 October 2023 UTC. The extractor pins 101 point-cloud nodes through depth 10. At Point Fermin it samples cross sections every 10 m along the mapped cliff. Of 421 sections, 409 have support at the rim and a steep drop toward the toe. The middle half of these drops span 28.4–33.4 m. The visible faces interpolate between adjacent sections and receive directional daylight. Ledging, weathering and fine cracks are illustrative. Road and park heights still use the regional terrain.

For the open side of Cabrillo Beach, 25 cross sections spaced 15 m apart estimate the waterline at 1.386 m NAVD88, the [Los Angeles 9410660 mean high water](https://tidesandcurrents.noaa.gov/inundationanalysis/analysisParams.html?station=9410660). Each fit uses at least 25 ground returns between 0.78 and 2.15 m and has under 3 m residual scatter in the horizontal direction. Storms, nourishment and survey dates limit how closely this models the present beach.

A daylight colour check used [USDA NAIP](https://apps.geo.fpac.usda.gov/geo-imagery/rest/services/naip/conus_naip/ImageServer) coverage dated 6 May 2024. Median dry sand RGB was 193/180/150 at Santa Monica, 213/202/177 at Playa del Rey and 227/217/190 at Cabrillo. The comparison used one metre samples inside mapped beach polygons, excluding the first 25 m from shore and a 6 m margin. A tan filter removed dark shadows and most vegetation. Mixed rock and reef pixels around Point Fermin averaged darker, with median RGB 120/113/104. Scene lighting still controls exposure and the appearance of wet sand. No imagery or raw point clouds ship with the scene.

## Water levels

A short archived [Playa del Rey gauge fit](../../docs/la/BALLONA.md) covers 3–6 February 2024. In 2026 and 2027 the scene uses a compact approximation of [NOAA Santa Monica 9410840 predictions](https://tidesandcurrents.noaa.gov/harcon.html?id=9410840) about local mean sea level. The model uses the major constituents with at least 1 mm amplitude. It withholds every fourth hourly prediction. The resulting 4,380 checks have a mean absolute difference of 0.0072 m and a maximum of 0.0280 m. This compares two predictions. Weather, setup and the actual beach slope still affect the real edge.

The mapped line is treated as approximate mean high water. The station difference between mean high water and mean sea level is 0.579 m. The first pass uses 12 m of horizontal travel per metre of rise except for the measured sections at Playa del Rey. Outside the supported intervals the scene returns to mean water. When available the [native marine sampler](../../docs/PORTMET.md) supplies observed wave height, direction and period, local wind and water levels. Individual breakers are modeled. The browser and gallery use the offline predictions.

## Rebuild and check

Run from the project root with Python, numpy, pyproj, Shapely 2, scipy, laspy and lazrs. Keep the inputs in a private directory outside the checkout.

```sh
curl -fsS -A 'MiniWorldBlood/1.0 (https://github.com/xberenguer/mini-world-blood)' \
  --data-urlencode data@tools/terrain/la_coast.osmql https://overpass-api.de/api/interpreter -o "$work/coast.json"
curl -fsS 'https://api.tidesandcurrents.noaa.gov/mdapi/prod/webapi/stations/9410840/harcon.json?units=metric' -o "$work/station.raw"
for year in 2026 2027
do
  curl -fsS "https://api.tidesandcurrents.noaa.gov/api/prod/datagetter?product=predictions&application=MiniWorld&begin_date=${year}0101&end_date=${year}1231&datum=MSL&station=9410840&time_zone=gmt&units=metric&interval=h&format=json" -o "$work/tides$year.json"
done
python3 tools/terrain/la_coast.py "$work/coast.json" "$work/shore.blood"
python3 tools/terrain/la_strands.py "$work/coast.json" "$work/fermin" --fetch
python3 tools/terrain/la_tide.py "$work" "$work/tide.blood"
cmp "$work/shore.blood" src/lacoastdata.blood
cmp "$work/tide.blood" src/latidedata.blood
blood test --release --guard -k 'LA coast' -k 'LA Ballona' -k 'Port traffic' -k 'LA Harbor'
```

This simulation is unsuitable for navigation.
