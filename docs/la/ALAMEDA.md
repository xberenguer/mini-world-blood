# Water on eastbound I-10 near Alameda Street

Watch [the approach to Alameda](https://xberenguer.github.io/mini-world-blood/la/#view=1707113710000,245000,-3268000,12500,wx)
at 10:15:10 p.m. PST on Sunday, February 4, 2024. The eastbound cars
on the right climb toward the top of the frame. Brake lights appear
on the approach and reflections break across several lanes. Westbound
traffic keeps its ordinary pace.

## Two reports in the rain

<a href="https://xberenguer.github.io/mini-world-blood/la/#view=1707113710000,245000,-3268000,12500,wx"><picture><source media="(prefers-reduced-motion: reduce)" srcset="../gallery/weather-la-alameda.webp"><img src="../gallery/weather-la-alameda.gif" alt="Brake lights and broad reflections on the flooded eastbound side of I-10"></picture></a>

The [National Weather Service in Los Angeles](https://mesonet.agron.iastate.edu/api/1/nwstext/202402121340-KLOX-NWUS56-LSRLOX)
recorded two law enforcement reports as flash floods. At 10:14 p.m.
several eastbound lanes were flooded between Central Avenue and Alameda
Street. The second entry at 10:39 p.m. identified multiple eastbound
lanes near Alameda. The [UTC records](https://mesonet.agron.iastate.edu/cgi-bin/request/gis/lsr.py?wfo=LOX&sts=2024-02-05T06:00Z&ets=2024-02-05T07:00Z&fmt=csv)
place both on February 5. Neither specifies lane numbers, water depth,
speed, a closure or when conditions changed.

At column 65, row 266 of the [weather grid](../world/WEATHERARCHIVE.md),
NOAA MRMS gave **4.0 mm/h** at [06:14 UTC](https://noaa-mrms-pds.s3.amazonaws.com/CONUS/PrecipRate_00.00/20240205/MRMS_PrecipRate_00.00_20240205-061400.grib2.gz)
and **4.3 mm/h** at [06:38 UTC](https://noaa-mrms-pds.s3.amazonaws.com/CONUS/PrecipRate_00.00/20240205/MRMS_PrecipRate_00.00_20240205-063800.grib2.gz),
one minute before the second report. Both GOES-18 cloud masks
([06:13:56](https://noaa-goes18.s3.amazonaws.com/ABI-L2-ACMC/2024/036/06/OR_ABI-L2-ACMC-M6_G18_s20240360611192_e20240360613565_c20240360614557.nc)
and [06:38:56 UTC](https://noaa-goes18.s3.amazonaws.com/ABI-L2-ACMC/2024/036/06/OR_ABI-L2-ACMC-M6_G18_s20240360636192_e20240360638565_c20240360639470.nc))
gave full cloud cover. These measurements describe conditions over the
area. Only the ground reports identify water on the roadway.

## Placement and motion

The reports give coordinates to a hundredth of a degree. Use the named
cross streets to place the scene. In the [regional survey](../../tools/terrain/LA_REGIONAL_TRAFFIC.md),
eastbound path 1 crosses [Central](https://www.openstreetmap.org/way/403593776)
at metre 23,568 and [Alameda](https://www.openstreetmap.org/way/399296468)
at 24,581. The camera is 61 m before Alameda, at 385533 E, 3765546 N
in EPSG:32611. The [one-way bridge](https://www.openstreetmap.org/way/866319101)
had five mapped lanes. To repeat the geometry check, request these
three ways with `out tags geom` at `2024-02-05T06:24:00Z` in Overpass.
Project to the same UTM zone. At 0.1 m steps from metre 24,404 to
24,567, the displayed centreline stays within 2 m of the bridge axis
and at least 18.9 m from the westbound stream. Map comparison
© [OpenStreetMap contributors](https://www.openstreetmap.org/copyright),
ODbL 1.0.

The [scene](../../src/laalameda.blood) interpolates between the two
reported minutes, easing in at 06:14 UTC and out by 06:40. Water appears
only in rain on two eastbound through segments. Its 163 m extent, glints
and the drivers' caution are illustrative. No closures or emergency
response are depicted.

Each existing car gains up to 50 m on its usual schedule after Central,
slows as it reaches the water and returns to its ordinary position before
Alameda. Spacing contracts by at most 23.5%. The same motion sets tire
spray. Timing follows the historical clock even with weather off, so
changing the view or the rain setting cannot move a car.

## Repeat the check

Run `blood test --engine native --release --guard -k 'LA Alameda'`.
The tests follow the existing close-view traffic at 10 Hz through both
transitions and across two hours of admissions. Every car keeps its
place in order. With the LA data and both weather samples installed,
compare the two observations with the view just before and after.

```sh
./projector --la-weather 1707113710000 245000 -3268000 12500
./projector --la-weather 1707115140000 245000 -3268000 12500
./projector --la-weather 1707113639000 245000 -3268000 12500
./projector --la-weather 1707115200000 245000 -3268000 12500
```

Across the two wet views every changed display pixel projected within
6.4 m of the eastbound centreline and at least 13.8 m from westbound.
The two time controls and the wet replays at Sawtelle and Arcadia
matched their previous frames byte for byte.
