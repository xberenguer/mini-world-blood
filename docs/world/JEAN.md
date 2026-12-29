# A rainy Saturday north of Jean

Follow the southbound car at [16:22 PDT on September 2, 2023](https://xberenguer.github.io/mini-world-blood/drive/#trip=1693695266798,1653202,14000,wx).
Across the median, two cars and a truck pass through the three
northbound lanes. The [7× view](https://xberenguer.github.io/mini-world-blood/drive/#trip=1693695266798,1653202,7000,wx)
shows more of the approach. The simulation keeps the southbound trip
and arrival time unchanged. This historical scene gives no current
travel information.

| Aug 26 · dry lanes | Sep 2 · 13 mm/h |
| --- | --- |
| <a href="https://xberenguer.github.io/mini-world-blood/drive/#drive=1693090466798,39553500,14000,wx"><picture><source media="(prefers-reduced-motion: reduce)" srcset="../gallery/weather-drive-jean-quiet.webp"><img src="../gallery/weather-drive-jean-quiet.gif" alt="The Jean freeway survey one Saturday earlier under clear skies" width="100%"></picture></a> | <a href="https://xberenguer.github.io/mini-world-blood/drive/#drive=1693695266798,39553500,14000,wx"><picture><source media="(prefers-reduced-motion: reduce)" srcset="../gallery/weather-drive-jean.webp"><img src="../gallery/weather-drive-jean.gif" alt="Wet asphalt and two cars passing a northbound truck in rain" width="100%"></picture></a> |

For the desktop survey boundary, see the [release checks](#release-checks)
and [I-15 geometry and traffic](#i-15-geometry-and-traffic) below.
The guided drive and the connected wallpaper use different traffic checks.

## Wet pavement in the drive

Watch the truck on the right as it passes. White glints travel just
ahead of the cab. A broken red reflection sits below the rear lamps.
At speed, the two rear wheel tracks throw up a short fan that drifts
with the crosswind. Stop and the spray disappears, while the brake
lamps can still reflect in wet asphalt.

The [surface and spray model](../../src/triprain.blood) samples the
local weather at each vehicle and road segment. The 1 km radar grid
gives the rain rate. Recent reports can leave a weaker sheen after
rain ends. The [FHWA pavement spray study](https://www.fhwa.dot.gov/publications/research/infrastructure/pavements/ltpp/15062/index.cfm)
describes the roles of vehicle speed and surface water. Film thickness,
puddle positions, lamp use and plume size are estimates. Snow alone
produces no water spray. Zoom out below 2× and the small effects fade.

## What the detector saw

In [RTC FAST Freeway Flow Sensors](https://bugatti.nvfast.org/Detectors.aspx)
select Las Vegas, I-15 NB, detector `443_1_344` near 35.80191, −115.31241.
Choose Volume Time Series Plot and View Table. Set both dates to September
2, 2023 and start at 16:00. Repeat for August 26 and September 9. For each
quarter from 16:00 through 16:30, lanes 1–3 had positive speed and volume,
all 15 polls and zero failures. [FAST's guide](https://bugatti.nvfast.org/Help/Help_Detectors.htm)
numbers lanes from the median. The table credits © Nevada Department
of Transportation. Only derived motion coefficients enter the viewer.

| Saturday at 16:15 | Northbound vehicles in 15 min | Representative speed | Estimated vehicles per mile |
| --- | ---: | ---: | ---: |
| August 26 | 349 | 80.9 mph | 17.2 |
| September 2 | 407 | 52.1 mph | 31.3 |
| September 9 | 361 | 79.3 mph | 18.2 |

Sum each lane's volume divided by its speed, then multiply by four for
estimated density. Divide total hourly flow by this density to obtain the
representative speed. The same detector gave 68.7 mph at 16:00 and 66.5
at 16:30 on September 2. As at [Russell Road](../RUSSELLFLOW.md), FAST
does not specify a time zone or interval convention on the table. The
replay treats 16:15 as the start in Pacific time and applies this quarter
only, from 23:15 through just before 23:30 UTC.

At 23:22 UTC the [NOAA MRMS rate](https://noaa-mrms-pds.s3.amazonaws.com/CONUS/PrecipRate_00.00/20230902/MRMS_PrecipRate_00.00_20230902-232200.grib2.gz)
sample was 13.0 mm/h. The [GOES-18 mask](https://noaa-goes18.s3.amazonaws.com/ABI-L2-ACMC/2023/245/23/OR_ABI-L2-ACMC-M6_G18_s20232452316170_e20232452318543_c20232452319459.nc)
ending at 23:18:54 UTC gave 100% cloud cover. Use the [historical
reader](WEATHERARCHIVE.md) at each date's 23:22 UTC and check column 332,
row 68 of the kilometre grid. Both neighbouring Saturdays gave 0 mm/h
and 0% cloud there. The September 2 radar observation reached the archive
163 seconds after its measurement time. The [regional flood district](https://gustfront.ccrfcd.org/pdf_arch1/Flood%20Event%20Reports/2023%20Storm%20Reports.pdf#page=47)
also documented storms in the area. Rain and slower traffic coincided.
The comparison cannot separate weather from [Labor Day weekend](https://www.opm.gov/policy-data-oversight/pay-leave/federal-holidays/)
or other influences.

## How the replay moves cars

The detector projects to metre 386,942.3 of the [northbound survey](I15RETURN.md),
opposite southbound metre 39,553.5. Its pin is about 18 m from the
northbound survey, 40 m from southbound and 6.5 m from the drawn northbound
road centre. [OpenStreetMap way 33173910](https://www.openstreetmap.org/way/33173910/history)
had three northbound lanes at 23:22 UTC that day. For a dated check,
query `way(33173910);out tags geom;` in Overpass with
`[date:"2023-09-02T23:22:00Z"];`. Geometry © OpenStreetMap contributors,
[ODbL 1.0](https://www.openstreetmap.org/copyright).

The [speed adjustment](../../src/tripjean.blood) is tied to the clock
even with weather off. Convert each lane's measured mph to m/s with
0.44704, divide by its [ordinary speed](../../src/tripdemand.blood) and
subtract from one. Apply that loss within 210 m of the detector in
the ordinary distance clock. Ease it in and out over 90 seconds at the
quarter boundaries. The approach, brake lamps and recovery are modeled.
Cars briefly run faster outside the slow section and return to their
usual positions within 1,300 m on each side.

Each scheduled vehicle keeps its lane, identity and crossing time.
The simulated admissions sum to 438.8, about 8% above the 407 measured
crossings. This sum includes fractional weights for marginal slots before
rendering. The modeled representative speed is 52.1 mph at full strength
and 53.0 mph including both transitions. During the middle twelve minutes
the average weighted number within 100 m of the detector rose by 19%
against the same simulation with ordinary speeds.

## Checks

Run `blood test --engine native --release --guard -k 'Trip opposing'`
and repeat with `-k 'Trip rain'`.
Use the [drive files](DRIVE.md), including the optional return survey.
For the three sky samples, supply the matching historical MWX1 packets
in chronological order as `regional-skies.bin`. Omit `--weather` for a
traffic-only comparison.

```sh
./projector --drive-at 1693695266798 39553500 7000 --weather
./projector --drive-view 1693695266798 1654702 14000 --weather
./projector --drive-at 1693090466798 39553500 7000 --weather
./projector --drive-at 1694300066798 39553500 7000 --weather
```

A 10 Hz sweep of all candidate slots over the quarter checked 1,723,494
positions. Minimum same-lane centre spacing was 26.98 m. Peak absolute
acceleration was 1.04 m/s². A separate 0.1 m sweep matched the pavement
throughout the affected stretch and 20 m beyond both ends. The September 2
frame changed at 1.5×, 7× and 14×. Both comparison Saturdays kept their
original frames at 7×.

## Jean, Nevada — I-15 and the south survey boundary

The 2026-12-29 report showed a straight line through the desert. At 35.772907° N, 115.332713° W and an equivalent altitude of 4,253.67 m, the south edge of the Las Vegas survey crosses the display near row 526 of 832. I-15 is left of the two runways. Check the area on both sides of map row 10,752 whenever the valley, corridor, traffic or lighting inputs change.

## Release checks

- Run the guarded release tests and `./projector --road-check` with the packaged files. It checks the two registered motorway axes and the Las Vegas schedule, chooses a ticket near 07:11:11 PST on 29 December 2026 for each of the six running lanes and follows it from eight seconds before to eight seconds after the crossing in 100 ms steps. Require a paint contribution at its projected position and a continuous advance in the correct direction at equivalent altitudes of 4,253.67 and 6,014.96 m. That gives 1,932 samples. Repeat the visual test with the camera moving. This tests model continuity. There is no per-vehicle live feed.
- Check sunrise, noon, late afternoon, darkness and a summer date. Compare the cold and settled views. Drag across the join in both directions at street and district scales, then inspect after release. The two divided roads, airport, boulevard and dirt fork should neither end nor duplicate as the field changes. Check for a new horizon across soil, missing shoulders, bright strips and white flashes. Leave open desert dark.
- In future editions verify the footprint, class codes, point order, lane offsets and survey identifiers again. Recompute the physical ties before accepting a changed CRC or road edition. Keep the earlier tests when adding new boundary crossings.

## Regional coverage

At 35.774611° N, 115.337603° W the divided road remains visible after the last individually timed cars become too small to draw. The previous visibility curve left the corridor pavement at about 11% strength at 18,073 m and removed it entirely by 26,200 m. Represent each carriageway by the fraction of a sensor cell covered between its shoulders. Blend lane detail back in as it resolves. Fade the remaining fraction smoothly to zero by about 56 km. The timetable and the threshold for drawing individual cars stay unchanged. The wider southern terrain blend uses the same camera and clock throughout a drag.

The release check uses a blank receiver so that a dark patch of desert cannot pass for a road. For each direction separately, find the position along its mapped path that projects onto each tested row. Check all 38 rows at 18,073.26 m and 25 rows at 26,200 m just south of the edge. Test the final image against the surrounding desert as well. The white receiver measures coverage only. It cannot measure the contrast after lighting and terrain are applied.

## Work hidden by the other survey

At the reported view the valley covers the first 448 corridor rows completely. The corridor can skip the terrain under those rows. The upper part of the clamped valley image also falls above the screen. Skip only whole sample pairs there. Keep both interpolation samples and the full blend across the road and airfield. Use the same camera and time for moving vehicles, signs, page scheduling and shadows throughout the drag.

Run the two coverage tests in `src/planetoverlaytests.blood` on every change to the projection or margins. One fills both skipped regions with bright colors to detect a leak. The other checks the source coordinates as rows return. Also check a round trip across the boundary against a full render. A row coming back into view must be repainted even if the camera origin is still clamped.

## I-15 geometry and traffic

| Direction | Vegas road section 10725 | x at y = 10752 | Vegas route | Corridor station |
|---|---|---:|---:|---:|
| Southbound | 30–31 | 6992.784 | 30939 | I15B 43824.728 m |
| Northbound | 33–34 | 7003.238 | 28775 | OPP1 315237.618 m |

The two directional sections in VRD1 are each 14.60 m across in this edition. The northbound center was about 4.1 m away in the corridor survey. Position and width now follow the mapped chords, with a short transition back to the independent axes. Station distances, lane counts and the separate guided drive stay on their original clocks. The driving model uses a 3.66 m lane pitch. See [the opposing axes](OPPOSITE.md) and [corridor traffic](I15PROFILE.md).

The old corridor cutoffs left about 175 m southbound and 169 m northbound without general traffic, followed by a further fade. The Vegas survey has usable timed points nearly 3 km south of the sheet. Use the same reservation, paint, advance and signed lane in both layers across the edge. The renderer checks matching data at load, keeps world positions throughout the overlap, and groups marks as they shrink. It tests depth before applying the completed foreground. When that pack is absent retain the ordinary corridor behavior.

The **two independent count series** still have different admissions and directions. Between 1.8 and 2.4 km south of the edge the renderer transfers visibility one lane at a time. It checks spacing against the other series before painting a competing body. That transfer is an approximation. It does not establish an observed through trip to Los Angeles. Keep signal delays on the original clock. The two tied sections have no intervening stop controls.

## Ground and airfield

- The survey edge blends over up to 84 ground rows inside the fully supported range x = 6428–7474 with a taper at both ends. Require a valid registered road sheet. The same sun reaches the open dry ground and road surfaces on either side. In the overview an 8 by 8 coverage mask admits dry terrain and selected roadway, verge and scrub cells. The mask excludes water, buildings, other planting and the original urban core. No fixed lights are added. A narrow local mask handles existing paved material in the median and at the airport return. It does not paint a new road.
- The [FAA runway records distributed by US DOT](https://services.arcgis.com/xOi1kZaI0eWDREZv/ArcGIS/rest/services/Runways_View/FeatureServer/0/query?where=ARPT_ID%3D%270L7%27&outFields=*&returnGeometry=false&f=pjson) for Jean 0L7, effective 24 December 2026, give 02L/20R as 4,600 by 75 ft and 02R/20L as 3,700 by 60 ft. [Clark County](https://www.harryreidairport.com/jean-sport-aviation-center) confirms the sizes. At the edge their centers are x = 7218.70 and 7254.83. They extend about 269 and 189 m farther southwest. The native view, regional view and corridor use the same measured endpoints. Old excess runway width is filled by interpolating the adjacent shoulders. That fill is a visual estimate.
- [Nevada's inventory](https://www.nevadaaviationsystem.com/wp-content/uploads/2022/03/2-Inventory-of-Aviation-System-Conditions.pdf#page=31) and [taxiway 197666636](https://www.openstreetmap.org/way/197666636) support the parallel pavement and the southwest return. Its precise width and the actual state of pilot-controlled lights remain unknown. Preserve the mapped material. Do not assume a row of lights is operating.

## Surface tracks

© [OpenStreetMap contributors, ODbL](https://www.openstreetmap.org/copyright), Nevada extract dated 2026-12-26 21:21:21 UTC. Track ways [572414851](https://www.openstreetmap.org/way/572414851), [14283629](https://www.openstreetmap.org/way/14283629), [291782825](https://www.openstreetmap.org/way/291782825) and [866352118](https://www.openstreetmap.org/way/866352118) establish the dirt and gravel alignments. The old fork was about 37 m from node 2694680857. The three legs meet at its projected location (6769.823, 10752.841). The western crossing is x = 6492.66. Leave South Las Vegas Boulevard and its bridge intact.

The correction replaces 49 class-1 records in TRS1, zero-based ranges 189398–403, 189405–418, 189421–422, 189446–457, 189503–508, 189634–641 and 189724. These belong to Census TIGER/Line identifiers 11041724386503, 110686798483 and 110686798484. The southwest Kingston connection returns to unchanged geometry about 26 m from the OSM trace. That short display tie, the 2.05 m half-width and surface colors are estimates. Verify the next stretch independently. The change makes no assumption about access, trip counts or night lighting.

## Exposure beside the runway

At the western margin the 200 m background and the valley samples can differ by several color levels on bare ground. The short edge blend made this a straight band in summer. Spread matching tones across the existing 84-row overlap. Taper this correction to zero outside the adjoining desert. Color differences of up to 24 per channel receive the full transition. A difference of 56 or more on any channel keeps the original narrow blend outside the mapped road. These are rendering choices. They add no survey data, structures, traffic or fixed lights. Check both sides of the road in addition to the centerline, in particular at noon in summer.
