# North Strip and Downtown

<a href="https://xberenguer.github.io/mini-world-blood/#view=1798848077680,0,-1344"><picture><source media="(prefers-reduced-motion: reduce)" srcset="https://xberenguer.github.io/mini-world-blood/gallery/westgate.webp?v=vegas1"><img src="https://xberenguer.github.io/mini-world-blood/gallery/westgate.gif?v=vegas1" alt="Two monorail trains pass beside Westgate." width="528"></picture></a>

[Meet the two trains](https://xberenguer.github.io/mini-world-blood/#view=1798848077680,0,-1344) · [Full view](https://xberenguer.github.io/mini-world-blood/gallery/westgate-view.webp?v=vegas1) · Follow the line in both directions as the cars pass.

The optional `north.bin` adds Fremont Street, the north Strip and a western flank to the existing South Strip and airport. It uses the same `strip_xy` calibration as [the southern map](../MAP.md). The camera moves across a single rectangle at fixed scale. The original origin stays at `(0,0)`.

The [Sahara approach](NORTHTRAFFIC.md) carries traffic in both directions above the original map edge.

At the north end of Downtown, the [Neon Boneyard](BONEYARD.md) has a summer evening schedule, a year-round display and small groups stopping for photos.

## Prepare locally

Use the release executable in a private working directory with a registered `strip.png` and `margins.png`. Use the sorted [Geofabrik Nevada extract](https://download.geofabrik.de/north-america/us/nevada.html) named `nevada-latest.osm.pbf`. Keep the extract, map caches and proof files outside Git.

```sh
./projector --south-prepare
./projector --north-prepare
./projector --north-check
./projector --south-check
```

Skip the first command if you already have a validated `south.bin`. Use the same extract for both preparations where possible. Each command that prepares a map accepts a byte-identical repeat and refuses to replace different content. To try another extract, prepare and check it in a fresh directory.

The simulator reads the optional map only with usable margins and a valid v1 southern map. A missing, unreadable or invalid northern map keeps the previous southern limits. Without the southern map, only the original camera is available. Neither platform downloads a map at runtime.

## Coordinates and storage

| Region | World x inclusive | World y inclusive |
| --- | --- | --- |
| Original image plus wings | −99 to 1379 | 0 to 831 |
| Southern v1 map | −99 to 3356 | 0 to 1535 |
| New northern band | −867 to 3356 | −1664 to −1 |
| New western band | −867 to −100 | 0 to 1535 |

Each camera unit is half a source sample. Full travel spans x −1734 to 4154 and y −3328 to 1408. Try `north_pan(-1540,-3212)` for Fremont and `north_pan(-731,-1825)` for the STRAT. The sampler floors negative offsets, then blends horizontal neighbours before vertical ones. A visible portion of the original city comes from the moving plate every frame. Only a completely exterior camera may skip that work.

Linux history keeps its existing version. A position outside the southern bounds saves an optional `north_pan` and a clipped fallback for older hosts. Sampling without the extension preserves the wider view until a deliberate move. Mac window input uses the same geometry without writing a checkpoint.

The new cache stores two RGB exposures of 8,208,384 samples each in 65,667,108 bytes. The 32-byte little-endian header contains `MWLN`, version 1 or 2, the dimensions of both bands and the source timestamp. A trailing CRC32C covers both the header and samples. Loading rejects unsupported sizes, timestamps, checksums and colour encodings before allocating the decoded pair. The airport gate metadata remains exclusively in `south.bin`. Both maps share the existing 1281 × 833 crop buffer.

Version 2 adds [traffic near Fremont](NORTHROADS.md) without changing the dimensions. Four bits of the spare high byte of each daytime sample in the northern band record which of its four subpixels are obscured. All other spare bits stay zero. The loader separates coverage from RGB. Version 1 keeps the original map, boulevard traffic and pedestrians. Prepare a new file in a separate directory to enable downtown cars. If the open lane centres miss the new street survey the preparer writes version 1 with a diagnostic. The western extension, southern file and history format stay unchanged.

## Fremont Street coordinates

The [mapped roof footprint](https://www.openstreetmap.org/way/1428180251) gives the axis from Main Street to 4th Street. The [operator](https://fremontstreetexperience.com/the-canopy/) lists a 1,375-foot canopy. Its [published dimensions](https://fremontstreetexperience.com/vivatest/) put the screen 90 feet above Fremont Street. The model places the crown 7.55 samples above ground, with estimated curvature and [eight pairs of supports](https://fremontstreetexperience.com/doing-business/sponsor-advertising-opportunities/).

Use `fremont_ground(u,v)` and `fremont_roof(u,v)` with u from 0 at the west end to 1 at the east end and v from −0.5 to 0.5 across the roof. `fremont_uv(x,y)` reverses the roof projection for a world coordinate. Some of the roof is hidden behind buildings in this perspective.

## STRAT and canopy rendering

The [STRAT footprint](https://www.openstreetmap.org/way/135457469) supplies the tower center and a height of 350 m. The [tower description](https://www.firehouse.com/home/news/10544018/the-stratosphere-tower) places the observation pod above roughly 236 m of concrete supports. The [engineers’ account](https://cppwind.com/wp-content/uploads/2019/08/StratosphereTower.pdf) places the lattice mast between elevations of 280 m and 350 m. The model estimates the radial profile, tripod angles and window bands from those constraints. Its 0.275-sample vertical scale matches nearby roofs.

The baker checks both mapped footprints and retains ordinary buildings if a future survey moves or removes either landmark. It samples the canopy and tower at four points per source pixel, testing the height of buildings in front of each surface. This keeps the two hotels in front of parts of the canopy and preserves visible pavement below the supports. Painted skylight, column lighting, shadows and simulated spill use local geometry. No screen content, photographs or logos are included.

## Hourly shows and visitors

The [operator](https://fremontstreetexperience.com/the-canopy/) lists shows on the hour from 18:00 through 02:00 Pacific. The model allows seven minutes, including 6.5-second fades. The exact show length varies. The selected hour determines attendance and whether the show is on. The motion clock drives a repeating 32-second color field. Local clock changes skip the missing spring hour and use only the first 01:00 in autumn.

The LEDs face the people below, so this view shows [original reflected light](../src/fremontshow.blood) along the edge and supports, with faint spill at the spine. See [Watchfire’s account of the panel installation](https://www.watchfire.com/our-work/fremont-street-experience-las-vegas-nv). No venue content is replayed. At load time each candidate lamp must match the four visible daylight samples. Buildings can obscure entire sections. Outgoing and incoming colors blend when a held preview settles.

[Forty walking routes](NORTHWALK.md) follow the Strip and Downtown. Their 6.56 km include hidden and overlapping sections. The model adds curb queues, walking pairs, photo stops, viewers at the hourly canopy shows and a dated year-end gathering. Individual travelers and the 96-second crossing cycle are simulated.

With both extensions available the Mac tour starts in the southern resorts, visits the airport, returns through the southern resorts and center, then travels to the STRAT and Fremont. It comes back through the STRAT and center. Forty seconds at each stop and eight seconds of travel give a 384-second loop. The earlier southern tour remains available when only the southern data is installed.

## Mapped materials

The optional bake uses OSM `building:colour` and `roof:colour` independently. It accepts six-digit hexadecimal colours and a small set of names. Unknown values keep the existing material estimates. A tag supplies a starting pigment. Simulated skylight, shaded faces and window bands then modify it. For example, [Fontainebleau’s mapped hotel tower](https://www.openstreetmap.org/way/134068318) uses a blue glass tag and [the Resorts World building part](https://www.openstreetmap.org/way/316303708) supplies separate wall and roof colours. These are interpretations of the extract, which can differ from current appearances.

## Night lighting

<a href="https://xberenguer.github.io/mini-world-blood/#view=1798437724000,-1700,-3170"><img src="https://xberenguer.github.io/mini-world-blood/gallery/horizon.webp?v=vegas1" alt="Downtown roads and parking areas outline the dark open blocks around Symphony Park." width="639"></a>

[Compare streets and open ground at night](https://xberenguer.github.io/mini-world-blood/#view=1798437724000,-1700,-3170)

This product was made utilizing [VIIRS Nighttime Lights](https://eogdata.mines.edu/products/vnl/) data produced by the Earth Observation Group, Payne Institute for Public Policy, Colorado School of Mines. See the [EOG data notice](https://eogdata.mines.edu/files/EOG_products_CC_License.pdf), [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/) and [Elvidge et al., 2017](https://doi.org/10.1080/01431161.2017.1342050).

The [new table](../src/northradiance.blood) adds 500 area medians to the [240 existing measurements](../src/districts.blood). All 240 original values reproduced exactly in a separate comparison. Each 15-arcsecond cell covers about 375 × 462.5 m. These satellite composites describe broad patterns of brightness over several blocks. The program still simulates individual lamps, signs, window activity and time-of-day changes.

To reproduce the measurements, use the [Esri NighttimeLightsMDNB service](https://di-lawimagery1.img.arcgis.com/arcgis/rest/services/NighttimeLightsMDNB/ImageServer) numeric samples for the January, June, August, October and December 2025 V1 monthly cloud-free composites, `vcmslcfg` with stray-light correction.

1. For table column i and row j, sample longitude `−115 − 12.5/60 + (i+0.5)/240` and latitude `36.15 − (j+0.5)/240`. Use nearest-neighbour raw values.
2. Check for a positive cloud-free observation count in every month. Take the median of the five radiance values in nW/cm²/sr. Round to the nearest integer with ties to even and cap at 1,400.
3. Invert `strip_xy` to interpolate the four nearest cells at each world position. The [full valley grid](VALLEY.md#night-light) includes these measurements. All sheets use the same lookup on either side of a join.

Only the derived numeric medians are embedded in Blood. No service connection, source raster, account or private position is needed to prepare or run the map.

## Data, limits and checks

Map data © [OpenStreetMap contributors](https://www.openstreetmap.org/copyright), available under the Open Database License. The reader retains complete ways for mapped streets, paths, waterways, building footprints and land uses. It checks occupancy in 38 districts, arterial crossings at both joins and buildings at the two destinations. The renderer infers missing heights, materials, parked vehicles and lamps. The stylized perspective, inferred details, omitted relations and small registration differences at the artwork boundary limit geographic accuracy.

The 26 December 2026 Nevada extract yielded 109,414 ways and 820,690 retained point references for the extension. The Blood preparation renders two guarded sheets in sequence. A local native release run used about 501 MiB peak resident memory. The southern preparation remained byte-identical to the gate-aware v1 build, including 57 surveyed positions and four runways.

`--north-check` compares all 1,064,960 source samples in 36 views against independent geographic lookups at noon, sunset and night. It writes nine local PPMs covering Fremont, the STRAT and the join, then two more for the show and the street after it ends. It compares 81 warm frames with fresh projections around 22:00 and another 36 across the Fremont closures and Plaza viewing period. These include fades, rewinds and half-step offsets. `--south-check` still verifies 24 views and five offline aircraft stages. Tests also exercise signed half steps, reciprocal drags and taps, interrupted input, corrupt caches and history fallbacks.

With both caches present, `--tour-check` adds six timed sections to the original eight. These cover the northern Strip, downtown, the show, the join, camera movement between the STRAT and Fremont and a return to the central Strip. Next, check mapped traffic against the protected crossings and overhead structures.

## Monorail

Look between SAHARA, Westgate and the Convention Center. The [northbound](https://www.openstreetmap.org/relation/5936155) and [southbound](https://www.openstreetmap.org/relation/5936157) paths use separate guideways from the December 2026 Nevada extract, © OpenStreetMap contributors under the [ODbL](https://www.openstreetmap.org/copyright). [beamroute.blood](../src/beamroute.blood) stores cumulative distance in metres and local projected samples. The southern portion of the system is outside this animation.

The [regular operating hours](https://www.lvmonorail.com/getting-monorail/) determine the first and last service periods. The previous evening determines service after midnight. Simulated headways of 4, 5, 6 or 7½ minutes fall within the [operator’s usual range](https://www.lvmonorail.com/frequently-asked-questions/). Train positions, wrap colours, 24-second Westgate stop and 46-second turnaround are illustrative. Special hours and service disruptions are not tracked.

For [New Year’s Eve 2026](https://press.lvcva.com/news-releases/countdown-to-2027-las-vegas-delivers-skyline-fireworks-and-star-studded-stages-this-new-years-eve/s/7b810432-c3b2-41dd-8f7c-ef05846533ad), trains run for 43 hours straight from 7 AM on December 31 to 2 AM on January 2, Las Vegas time. This keeps service open early on January 1 and ends it an hour earlier than usual on January 2. The time dial selects service hours. The moving cars keep their normal animation speed.

The four cars span about 41.6 metres, based on the [Las Vegas vehicle description in §4.2.2](https://mytdot.tn.gov/wp-content/uploads/2026/12/SE_Corridor_Monorail_Revised_Final_Report_020215.pdf#page=38). Each car follows the bends individually. The tower and station roofs conceal passing cars one section at a time. The guideways are shaded once in memory when the northern map loads. Existing maps work without a new bake.

## West edge of the northern cache

At x = −867 the original baker treated the west half-sample of a cut roof as open sky. It also rejected foliage, small ground shadows and lamps near the edge. Replaying the same extract with only a roof neighbor restored reduced the daytime step by less than one luma unit. Most of the bright line came from missing streetscape coverage.

At preparation time a narrow strip projects the actual adjacent ways with 24 samples of support on either side. It supplies the neighboring wall height and restores street furniture on the first 16 columns. The first four samples share the [western map](WEST.md) placement seeds so a tree can cast a short shadow across the join. The remaining street seeds and the entire original material grid retain their coordinates. No image filter or runtime seam pass is involved.

For a local comparison, keep before and after builds in separate private directories with the same Nevada extract. Run `--sun-prepare` then `--west-prepare` in each. A changed northern checksum requires a fresh `sun.bin`. For each packed exposure, compare the last western column with the first northern column, ignoring the cover byte. Use luma (54R + 183G + 19B) / 256 and average the absolute difference down the join. For a reference, take the median of the 87 adjacent-column means spanning 44 columns on each side.

| December 26, 2026 extract | Day before → after | Local median | Night before → after | Local median |
| --- | ---: | ---: | ---: | ---: |
| Downtown, 1,664 rows | 19.78 → 17.61 | 17.59 | 20.43 → 18.67 | 17.99 |
| West flank, 1,536 rows | 24.89 → 22.43 | 21.75 | 24.84 → 23.10 | 23.02 |

The signed daytime step fell from +5.04 to −0.48 downtown and from +7.72 to −0.95 on the flank. Day RGB changed at 2,851 samples within nine columns and night RGB at 8,081 within twelve. The header, street cover, solar height and ground visibility pairs and all 259,053 northern shadow restore positions stayed identical. The new ground colors changed 238 restoration entries. Run `blood test --engine native --release --guard -k 'North edge'` to check the placement seeds, a continuous roof and light from a road just beyond the boundary.
