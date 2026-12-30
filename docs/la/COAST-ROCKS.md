# The detached breakwater at Marina del Rey

<a href="https://xberenguer.github.io/mini-world-blood/la/#view=1798582662000,-20460000,-10030000,6000"><picture><source media="(prefers-reduced-motion: reduce)" srcset="../gallery/la-marina-rough.webp"><img src="../gallery/la-marina-rough.gif" alt="Foam crosses the wet edge of the stone breakwater at Marina del Rey."></picture></a>

[See both openings at 1×](https://xberenguer.github.io/mini-world-blood/la/#view=1798582662000,-20460000,-10030000,1000) ·
[Follow the wet rocks at 6×](https://xberenguer.github.io/mini-world-blood/la/#view=1798582662000,-20460000,-10030000,6000) ·
[North light](https://xberenguer.github.io/mini-world-blood/la/#view=1798603962200,-20585053,-9735799,14000) ·
[South light](https://xberenguer.github.io/mini-world-blood/la/#view=1798603965100,-20233384,-10314761,15000)

The crescent across the entrance has a higher northern arm and a lower
southern arm. The pale crown gives way to dark wet rock. Watch for the
moving white edge on the ocean side. On a calm report, the foam subsides.
The red north and green south lights flash once every six seconds.

## What was measured

* [USACE National Coastal Mapping Program](https://www.fisheries.noaa.gov/inport/item/49416),
  Joint Airborne Lidar Bathymetry Technical Center of Expertise (JALBTCX),
  September 8–October 5, 2014. [NOAA tile CA 47](https://noaa-nos-coastal-lidar-pds.s3.us-east-1.amazonaws.com/dem/USACE_California_Topobathy_DEM_2014_5189/2014_NCMP_CA_47_BareEarth_1mGrid.tif)
  supplies the nominal one-metre bare earth and seabed elevations. A
  565 × 728 window begins at column 1886, row 3182. The source uses
  NAD83(2011) with NAVD88 elevations in metres. We treat its geographic
  coordinates as coincident with WGS84 at this scale. Datum, sampling
  and later repairs can all shift individual stones.
* The [fitter](../../tools/terrain/la_coast_rocks.py) takes 177 sections
  at four-metre intervals along the horizontal camera axis. It measures
  both faces at 25%, 54% and 83% of the local peak above NAVD88. The
  outer two sections close the tips. The centre of the northern arm
  reaches about 6 m and the southern arm about 4.6 m. Only the fitted
  contours and crest heights ship, rounded to decimetres.
* At 176 half-steps in the same lidar, the 90th percentile absolute
  interpolation difference was 0.27 m vertically. Horizontal differences
  on the six contours were 1.47, 1.23, 1.05, 0.81, 0.72 and 2.23 m
  from ocean to harbor. These measure how much the fit smooths the source.
* [USDA NAIP](https://apps.geo.fpac.usda.gov/geo-imagery/rest/services/naip/conus_naip/ImageServer)
  on May 6, 2024 independently checks the registration at 60 cm. All
  175 exposed crest centres have near-infrared values of at least 80
  in the eight-bit export. At 24 m on either side only 3 ocean samples
  and 0 harbor samples reach that value. Crest median RGB is 224, 221,
  213. The render leaves room for highlight contrast during ASCII fitting.
  The threshold is a cross-check. Foam can also return near infrared.
* The [coast survey](../../tools/terrain/LA-COAST.md) includes
  [way 157654236](https://www.openstreetmap.org/way/157654236) from
  [OpenStreetMap contributors](https://www.openstreetmap.org/copyright),
  ODbL 1.0. The island was a hole in the water polygon, exposing the
  coarse land material. Both ends of each edge must fall within the
  surveyed envelope to hand off generic breaking waves. This covers
  12 exposed edges split across two tiles. Eight already sheltered edges,
  the chart distance and adjacent Ballona jetties keep their geometry.
  The existing motor, sail and holiday centre lines clear the fitted
  envelope by at least 74, 23 and 798 m respectively, including a
  4.8 m extension on both sides. These are simulation checks only.

## Tide, surf and aids

The [Santa Monica gauge](https://tidesandcurrents.noaa.gov/benchmarks/9410840.html)
puts mean sea level 0.792 m above NAVD88. The renderer transfers that
relationship to the breakwater. It clips the measured profile against
the shared tide, including a bounded continuation below the lowest
contour. The retained background follows the same ten-second ground clock
as the rest of LA. The [marine observations](../PORTMET.md) and the
offline tide follow the existing station selection and expiry rules.

Where available the [Santa Monica Bay buoy](https://www.ndbc.noaa.gov/station_page.php?station=46221)
supplies significant wave height, dominant period and direction. The
model projects the incoming swell against each face and limits foam to
the exposed lower slope. In the absence of a report it uses an illustrative
11.8 s swell. Individual crests, run-up, cracks and angular rock facets
are modeled. The buoy does not measure waves at the structure itself.

The [2025 USCG Light List VI, entries 3445 and 3450](https://www.navcen.uscg.gov/sites/default/files/pdf/lightLists/LightList_V6_2025.pdf#page=23)
gives both positions, daymark shapes, colors and periods. [Los Angeles
County](https://beaches.lacounty.gov/marina-del-rey-navigation-and-regulations/)
also lists the colors and periods. Post dimensions, flash duration and
relative timing are approximate. This scene is unsuitable for navigation.

## Reproduce

Use an external cache. The survey tool needs NumPy, SciPy, pyproj,
rasterio and Pillow. The route test also needs Shapely. Omit
`--fetch` on later runs. Add `--write` only to regenerate the constants.
The first run validates the DEM window and optional imagery by SHA-256.

```sh
python3 -B tools/terrain/la_coast_rocks.py "$scratch/breakwater" --fetch --photo
python3 -B -m unittest tools.terrain.test_la_coast_rocks
blood test --release --guard -k 'LA coast' -k 'LA Marina' -k 'LA tidal' -k 'LA swell' -k 'LA Ballona'
```

For a measured replay use December 21, 2026 at 20:26 UTC
(`1797884760000`), local E −20471.6 m, N −10042 m, 19×. The buoy
reported 3.0 m, 7 s, from 274°. An offline replay without the report
still shows the rock section and modeled breakers.

The December 30, 2026 Mac check used 18 public LA grids. The same zoom
path from 0.12× to 48× and back ran at six times including dusk, night,
a buoy replay and two gauge levels. All 78 camera frames and 78 follow-up
frames passed the printable check. The 32× pan returned to identical
cell keys at all six times. Both complete 640 × 476 animation crops
round-tripped exactly, 70 frames of surf and 60 of the north light.

| Centre crop | Mean luma before → after | Standard deviation before → after | Any channel at 255 after |
|---|---:|---:|---:|
| 1× day | 90.28 → 91.06 | 30.53 → 31.37 | 0.01% |
| 6× day | 106.15 → 107.54 | 37.57 → 38.03 | 0.05% |
| 32× day | 138.26 → 129.93 | 51.87 → 52.23 | 0.35% |
| 6× dusk | 45.20 → 47.41 | 13.36 → 15.38 | 0% |
| 26× north tip at night, lamp between flashes | 8.77 → 13.37 | 4.10 → 3.38 | 0% |

The close daylight crop fills with stone. The pale crest accounts for
most of its bright cells. The dark water on either side remains visible
at 6×. At the buoy camera the isolated pass took a median 11.89 ms for a
background refresh and 0.50 ms for the moving effects over 16 samples.
At 48× the corresponding values were 23.06 and 0.89 ms. A retained
frame reuses the background. The generic pass previously prepared
691,520 wave packets at this 48× camera and now prepares zero. These
timings exclude display presentation. Check Linux and browser builds at
the same poses with the same observations before claiming platform parity.
