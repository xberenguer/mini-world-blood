# A slow morning on the Foothill Freeway

<a href="https://xberenguer.github.io/mini-world-blood/la/#view=1707235200000,17730000,10324000,12500,wx"><picture><source media="(prefers-reduced-motion: reduce)" srcset="../gallery/weather-la-arcadia.webp"><img src="../gallery/weather-la-arcadia.gif" alt="Brake lights bunch on eastbound I-210 as westbound traffic passes through rain" width="100%"></picture></a>

Watch [eastbound I-210 near Baldwin Avenue](https://xberenguer.github.io/mini-world-blood/la/#view=1707235200000,17730000,10324000,12500,wx)
at 08:00 PST on Tuesday, February 6, 2024. Cars crawl from lower left to
upper right. Across the median the westbound stream keeps its usual pace.
Follow the brake lamps on the approach or [zoom in](https://xberenguer.github.io/mini-world-blood/la/#view=1707235200000,17730000,10324000,18000,wx)
to see less spray beneath the slow cars.

## The report and the weather

[CBS Los Angeles](https://www.cbsnews.com/losangeles/news/multi-vehicle-crash-causing-backups-on-210-freeway-in-monrovia/)
reported eastbound traffic moving at **3 mph at 08:00** between Rosemead
Boulevard and Huntington Drive. Its separate 58-minute estimate for four
miles implies about 4 mph over the journey. The report places the crash
near Huntington Drive at about 02:45 and the reopening of all eastbound
lanes around 08:30. [KTLA’s earlier account](https://www.yahoo.com/news/overturned-big-rig-blocks-210-143539393.html)
described three blocked lanes and debris still present at 06:30. Neither
report establishes the exact lanes available at Baldwin Avenue at 08:00.
The scene illustrates slow traffic only.

The [NOAA MRMS precipitation rate](https://noaa-mrms-pds.s3.amazonaws.com/CONUS/PrecipRate_00.00/20240206/MRMS_PrecipRate_00.00_20240206-160000.grib2.gz)
at 16:00 UTC gave 1.8 mm/h at this camera. The [GOES-18 mask](https://noaa-goes18.s3.amazonaws.com/ABI-L2-ACMC/2024/037/15/OR_ABI-L2-ACMC-M6_G18_s20240371556171_e20240371558544_c20240371559470.nc)
ended at 15:58:54 UTC and gave 100% cloud cover. Check column 83, row
252 of the [historical grid](../world/WEATHERARCHIVE.md) at Unix time
`1707235200000` ms. The radar file entered the archive 163 seconds after
the observation. The nearest station in the replay, El Monte about
7.1 km away, reported mist at 07:45 PST. This scene does not attribute
the crash or congestion to the weather.

## Position and motion

The [regional traffic survey](../../tools/terrain/LA_REGIONAL_TRAFFIC.md)
uses path 6 eastbound and 7 westbound. For a dated cross-check, run the
following query in Overpass and project the resulting ways into EPSG:32611.
Data © [OpenStreetMap contributors](https://www.openstreetmap.org/copyright),
[ODbL 1.0](https://opendatacommons.org/licenses/odbl/1-0/).

```
[out:json][date:"2024-02-06T16:00:00Z"];
(
  way[highway=motorway](34.125,-118.091,34.176,-118.005);
  way[highway][name~"Rosemead Boulevard|Huntington Drive|Baldwin Avenue"](34.125,-118.091,34.176,-118.005);
);
out tags geom;
```

The eastbound centreline crosses Rosemead near metre 46,707 and West
Huntington near 52,182, about 3.4 miles apart on the survey. The camera
is near metre 48,684, 160 m west of North Baldwin Avenue. At one-metre
steps through the central 90 m, the displayed route is within 1.1 m of
eastbound way 71757326 and over 36 m from the displayed westbound route.
This is a representative stretch within the reported backup. The exact
position of the queue was not measured.

The [model](../../src/laarcadia.blood) slows the existing eastbound
stream for the reported minute. The queue grows from 07:55 and clears
by 08:06. Those five-minute transitions, the queue length and the brake
lights are illustrative. Cars regain their ordinary positions within the
two reported cross streets. The timing follows the historical clock even
with weather off. No lane closure or crash scene is added.

At close range the renderer shows one representative line of cars,
sampling every eighth scheduled passage. The slowest stretch retains
13.5% of ordinary spacing. Moving its centre upstream about 1.12 m/s
brings the cars to 3 mph while preserving their order. The same velocity
controls spray. At 08:00, 12 vehicles occupy 150 m around the camera
instead of the ordinary two. These are simulated counts.

## Checks

Run `blood test --engine native --release --guard -k 'LA traffic'`.
With the matching LA survey and historical weather grid, compare the
following views. The final two commands check ordinary traffic a week
before and after at the same local time.

```sh
./projector --la-weather 1707235200000 17730000 10324000 12500
./projector --la-view 1707235200000 17730000 10324000 12500
./projector --la-view 1706630400000 17730000 10324000 12500
./projector --la-view 1707840000000 17730000 10324000 12500
```

A 10 Hz sweep of 328,264 positions across the transitions and the
hour boundary found at least 8.59 m between successive centres and
3.93 m between bumpers along the route. Peak absolute acceleration
was 1.63 m/s². At full compression the core moved at 3.000–3.005 mph.
Recovery briefly increased speed elsewhere, peaking at 54.24 mph.
Both adjacent Tuesdays and control cameras at Rosemead, Huntington,
Pasadena and Sawtelle kept their original frames.
