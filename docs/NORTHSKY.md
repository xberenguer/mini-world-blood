# North Strip and the central view

<a href="https://xberenguer.github.io/mini-world-blood/#view=1798848097000,0,-1344"><img src="https://xberenguer.github.io/mini-world-blood/gallery/westgate-view.webp?v=two-expressions-1" alt="Westgate and the north Strip skyline near the convention campus"></a>

Start at Westgate and follow the skyline toward the four matching towers of Turnberry Place.

Start with the [daylight skyline](../src/striprisefields.blood) at camera (−107, −1192), field 128. Pan home for the [west side](HOMEARCHITECTURE.md), [east side](EASTARCHITECTURE.md), [freeway islands](STRIPGROUND.md) and [central displays](STRIP-LIGHTS.md). The local artwork uses the registered 26 December 2026 survey. Ground and roof materials are optional local data. They do not travel with the source.

## What the skyline measures

The [39 sections](../src/striprisefields.blood) use ground outlines from [OpenStreetMap contributors](https://www.openstreetmap.org/copyright), ODbL 1.0. The [USGS Clark County 3DEP survey](https://s3-us-west-2.amazonaws.com/usgs-lidar-public/NV_ClarkCo_2_B22/ept.json) provides independent 2022 height sections. For gaps such as the two Hilton wings and the Paradise return, subtract interpolated class 2 grade from surface returns. Ignore noise classes 7 and 18. The 2022 survey cannot establish the current state of later work. Roof heights use the existing nominal 0.55 half-samples per metre. Where the survey and map differ, the established silhouette takes priority unless a missing upper volume has independent support.

| Look for | Evidence and limits |
| --- | --- |
| Blue glass, silver parapet and the recess across the Fontainebleau roof | [Operator photography](https://www.fontainebleaulasvegas.com/press-room/) and [height](https://www.skyscrapercenter.com/building/fontainebleau-las-vegas/1199). Keep the separate Oasis and the registered fireworks anchor. |
| Four equal Turnberry Place towers and the separate splayed pair | [Turnberry Place](https://www.fourturnberryplace.com/), [complex register](https://www.skyscrapercenter.com/complex/621) and [Turnberry Towers architect](https://swedroe.com/projects/turnberry-towers/). Balcony lines and window groups stand in for several units each. |
| Sky, The Boulevard, Westgate and the convention campus | [Sky engineer](https://www.lochsa.com/projects/sky-las-vegas), [Hilton project](https://pentabldggroup.com/projects/hilton-grand-vacations-club-las-vegas/), [Westgate gallery](https://www.visitlasvegas.com/listing/westgate-las-vegas-resort-%26-casino/34553/), [West Hall](LVCC.md) and [east halls](CONVENTIONFRONT.md). |
| Two tall Circus Circus wings, two lower wings, a pink glass dome and a separate striped entrance | [Property plan](https://www.vegasunzipped.com/wp-content/uploads/2023/04/circus-circus-map.pdf#page=2), [Adventuredome](https://www.circuscircus.com/attractions/adventuredome/) and [March 2026 roof report](https://www.professionalroofing.net/Articles/Roofing-the-big-top--03-01-2026/5709). The front tent follows [way 135448025](https://www.openstreetmap.org/way/135448025). The model groups the pink and white folds around the oval well to keep the rays readable in ASCII. |
| Las Vegas Marriott | [Hotel exterior](https://www.marriott.com/en-us/hotels/lasst-las-vegas-marriott/photos/) and [way 313762432](https://www.openstreetmap.org/way/313762432). Five nested sections follow the 2022 Clark surface at roughly 44, 47–48 and 52 m. The original 18 m extrusion missed the high centre. The entrance, low annex and parking structure still need finer separation. |
| Streets around SAHARA, Allure, Regency and the smaller towers | Projected map outlines and local height sections. The model estimates glazing, masonry tones and window spacing. The colors of individual apartments and occupied rooms are unknown. |

The [projection](../src/striprise.blood) tests depth independently for each quarter of a sample. It updates the receiver and caster grids for added sections, preserves unaffected neighboring quarters and invalidates the sun cache. The night exposure uses window groups and architectural trim. Nothing about room occupancy is live. The geometry pass changes 36,449 projected samples on this edition.

## Bare lots and grass

The [north ground tool](../tools/terrain/north_lots.py) uses the seven checked USDA RGB and near-infrared observations in [the roof survey](STRIPROOFS.md). The source date is 16 May 2024. Use the same Python environment with SciPy. After preparing the pinned windows, run the following outside the runtime.

```sh
python3 -B -m tools.terrain.north_lots "$pbf" "$city" "$work/naip" "$work"
```

Install the private north-lots.bin next to the matched survey. The NLG1 records use the same header, sorted address and CRC32C convention as SRF1. The ground version requires four exposed taps. Full roof coverage is required for the pigment version. Both reject malformed packets before writing. The ground pass leaves restored surfaces and West Hall alone. 200,479 of 224,844 candidate locations received a material on the reviewed edition.

The [Las Vegas Country Club course tour](https://www.lasvegascc.com/Golf/coursetour) supports contiguous turf, mature trees, lakes and sand. Preserve the earlier fairways, add the measured vegetated patches and use mapped bunkers. Keep Wynn Golf Club out of this pass. The [Festival Grounds](https://www.circuscircus.com/festival-grounds/) are a separate event site. Replace the default grass with the measured paved surface and retire the old lawn tint. Temporary equipment, parked vehicles and shadows in the imagery do not establish permanent objects.

The illustrated home screen and the north survey have different sampling and ownership. Check each on the fully rendered frame at noon, dusk and night at fields 128 and 224. The two neutral regional exposures also need the changed fine samples and their coarser parents when generating an installation. Compare the same time, pan and scale on both builds, then check motion through the transition. A footprint match alone cannot establish that a detail reads in the final cells.

## Central roofs and garages

The [home roof tool](../tools/terrain/home_roofs.py) checks the original
paint, sun and receiver registration, the Nevada extract and the same
May 2024 aerial observations as the northern view. Rebuild with

```sh
python3 -B -m tools.terrain.home_roofs prepare "$PBF" "$CITY" "$WINDOWS" "$CITY/home-roofs.bin" --audit "$PRIVATE/home.csv"
python3 -B -m tools.terrain.home_roofs check "$PBF" "$CITY" "$WINDOWS" "$CITY/home-roofs.bin" --audit "$PRIVATE/home.csv"
```

On the registered source this gives 16,411 sample colors from 304 outlines.
Most of their heights are estimates. An eroded interior, four small shifts
of the aerial sample, limits on color spread and an edge check eliminate
unstable matches. A roof color describes the 2024 observation. It cannot
identify the current roofing material, tenant, or wall color. The optional
HRF1 file uses CRC32C, the survey date and ordered unique indices. It stays
local with all imagery and review files. Missing inputs leave the map usable.

The [central strip details](../src/westfield.blood) and [decks](../src/westdecks.blood)
register 15 separate regions of 14 mapped structures, including the two Rio
towers, LINQ, Versailles and garage roofs around Gold Coast, Treasure Island,
Caesars Palace, Harrah’s and Aria. Each local source must match. Facade
samples must come from the tower and deck samples require four matching
roof heights. Deck heights often use type estimates. Colors, window groups
and deck markings interpret the source at display scale. The independent
observed roof file takes precedence over the small local treatments.

## Remaining uncertainty

The northern inventory contains 1,654 intersecting map ways including parking and building parts. The central view contains 1,409, with two additional edge controls. Rows are not distinct building counts. Overlapping parts, the unmeasured sides and rear walls, mixed small footprints and changed sites still need individual evidence. Only supported surfaces receive new colors. Keep the full per-way diagnostics and all imagery outside Git.
