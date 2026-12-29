# Sunlight from Las Vegas to Los Angeles

At 12:30 UTC on June 21, 2026 the model puts the sun **0.26° above**
the geometric horizon at the Las Vegas Spaghetti Bowl and **2.99° below**
it at the Los Angeles Civic Center. On the same day around local noon
the sun climbs higher in Los Angeles. A single Strip light vector
would miss both effects.

## Terrain coordinates

Call [`mojave_sky(ms)`](../../src/valleyseason.blood) once with Unix
milliseconds, then `mojave_sun(sky,east,north)` at grid nodes. Both
result types are copyable. The latter returns a unit vector **toward**
the sun in grid east, grid north and vertical up. It retains negative
`up` at night. Shadows extend in the opposite horizontal direction.
North points toward increasing UTM northings, so a raster whose rows
grow south has the opposite vertical screen sign.

The [Strip clock](../../src/time.blood) supplies the same fractional UTC
declination and solar transit using the
[US Naval Observatory approximation](https://aa.usno.navy.mil/faq/sun_approx).
The model shifts the hour angle from 115.1728° W to 117° W, then
rotates the equatorial vector to the local longitude and latitude.
It avoids local-day boundaries and daylight saving offsets. The
supported timestamp range follows the Strip clock, from Unix zero
through 9999-12-31 UTC. The observatory gives its approximate angular
accuracy within two centuries of 2000. Far-future dates have no
comparable accuracy claim.

The ground model uses WGS 84 UTM zone 11N, EPSG:32611, over eastings
320000–704000 and northings 3712000–4032000 m, including the outer
sampling boundaries. The inverse
[Transverse Mercator series in Snyder, chapter 8](https://pubs.usgs.gov/pp/1395/report.pdf#page=75)
uses a 500 km false easting, a scale factor of 0.9996 and a
6,378,137 m semi-major axis. Differentiating the same polynomials at
fixed northing gives the true direction of increasing grid easting.
Scale the latitude derivative by the meridional radius and the
longitude derivative by the prime vertical radius times cosine of
latitude, then normalize.

The clockwise bearing of grid north from true north is about +1.0893°
in Las Vegas and −0.6958° in Los Angeles. Subtract it from true solar
azimuth to obtain grid azimuth. A local slope normal in these grid
axes can use the returned vector directly. For coarse interpolation,
blend the three components before normalizing. Angle interpolation
across north can swing through south.

## Checks on December 28, 2026 UTC

All comparisons used the native Blood output. The independent tools
were confined to an offline test outside the project.

* Compared inverse coordinates and meridian convergence with
  [PROJ 9.8.1 via pyproj](https://pyproj4.github.io/pyproj/stable/api/proj.html)
  at 31,073 nodes every 2 km, including all four corners. The largest
  differences were below 0.1 mm in location and 0.000000001° in
  convergence. These compare calculations on identical coordinates.
  Real map registration is much less precise.
* Compared geometric solar elevation and grid azimuth with
  [pvlib 0.13.0's NREL Solar Position Algorithm](https://pvlib-python.readthedocs.io/en/v0.13.0/_modules/pvlib/spa.html).
  Use `spa.solar_position` with UTC seconds, sea level, zero pressure,
  15 °C, an assumed 69 s difference between terrestrial and universal
  time, and the geometric elevation output. Subtract PROJ convergence
  from the computed azimuth and take the wrapped angular difference.
  The maximum errors were 0.01184° elevation, 0.03922° grid azimuth
  and 0.01249° separation of the unit vectors, rounded up.
* Samples covered every UTC hour of 2026 and twelve additional
  solstice evaluations per site, including near dawn, transit and
  either side of UTC midnight. The 87,720 evaluations used the four
  corners, the central meridian at northing 3872000, the Strip at
  (664452, 3998161), Las Vegas at (665930, 4004866), Baker at
  (584295, 3902664), Barstow at (499315, 3860527) and Los Angeles
  at (385345, 3769174).
* A 33 × 28 lattice sampled every 12 km has an 8 km final northward
  step. Across 10,368 solstice cell midpoints, the maximum vector
  difference between direct evaluation and bilinear interpolation
  before normalization stayed below 0.00000088. Six batches of 160
  complete sweeps on Apple silicon averaged 0.12–0.21 ms per sweep
  within each batch. This times the sun calculation alone.

Run `blood test --engine native --release --guard -k "Mojave sun"`.
The five checks include leap day, UTC midnight, Pacific clock
transitions, convergence signs, agreement with Strip shadows and
coarse interpolation. Recheck after changes to the Strip reference
longitude, ephemeris, projection or terrain bounds.

This is geometric lighting. Atmospheric refraction, mountains blocking
the horizon, atmospheric attenuation, weather, elevation of the observer
and terrain shadows remain separate from the direction calculation.
The checks establish the math only. They do not verify a rendered frame.
