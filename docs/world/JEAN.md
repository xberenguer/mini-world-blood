# Jean, Nevada — I-15 and the south survey boundary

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
