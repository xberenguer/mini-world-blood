# Water on the surveyed map

| [Lake Jacqueline and the lagoon](https://xberenguer.github.io/mini-world-blood/#view=1784395854000,-10080,-700) | [The pool by the courts](https://xberenguer.github.io/mini-world-blood/#view=1798391228000,-2880,3984) |
| :---: | :---: |
| <a href="https://xberenguer.github.io/mini-world-blood/#view=1784395854000,-10080,-700"><picture><source media="(prefers-reduced-motion: reduce)" srcset="https://xberenguer.github.io/mini-world-blood/gallery/lagoon.webp?v=vegas1"><img src="https://xberenguer.github.io/mini-world-blood/gallery/lagoon.gif?v=vegas1" alt="A paddle boat leaves a narrow wake beside swimmers in the lagoon." width="332"></picture></a> | <a href="https://xberenguer.github.io/mini-world-blood/#view=1798391228000,-2880,3984"><picture><source media="(prefers-reduced-motion: reduce)" srcset="https://xberenguer.github.io/mini-world-blood/gallery/west-laps.webp?v=vegas1"><img src="https://xberenguer.github.io/mini-world-blood/gallery/west-laps.gif?v=vegas1" alt="A red-capped swimmer turns at the pool wall." width="332"></picture></a> |

[OpenStreetMap](https://www.openstreetmap.org/copyright) distinguishes water from swimming pools and fountains. The [map reader](../src/mapdata.blood) already recognizes those categories. The [night renderer](../src/mapwater.blood) now keeps them separate through projection. Light levels are illustrative. The map has no live measurements of individual pool lamps.

* Open water stays dark. Nearby lamps on land can produce a small reflection at the bank. Water cannot seed a street lamp.
* Pools and fountains retain a faint blue tint and a lighter rim. The bank test looks two and five half-samples away along the map axes. The border of the survey alone never creates a rim.
* The four visible subpixels must all be water to bypass the ordinary building and street boost. A temporary bit in the night channel records this through both averages. The renderer clears it before bloom and file packing. Buildings and bridges can cover the water.

The change applies to newly prepared public maps. Run `--sun-prepare` in a fresh directory with the [Nevada extract](../MAP.md) to produce matching south, north, valley and solar files. Existing caches remain readable. The desktop's private plate and its lighting do not change.

At [Mandalay Bay Beach](MANDALAY.md), a summer wave runs from the deep end toward the red shades. [Watch the swimmers rise](https://xberenguer.github.io/mini-world-blood/#view=1786217413000,1664,1364) on August 8.

## Bellagio reflections

At the far edge of the [Bellagio fountain](https://www.openstreetmap.org/way/22971030), the [south bake](../src/lakereflection.blood) looks up to eight source samples above each visible water run for a warm light. A bright reflection tapers over at most six samples toward the camera. Land, other pools and occluding buildings break the run. It uses the finished night colors after bloom, so it cannot light nearby streets or spread across the lake.

A [night view from the Strip](https://commons.wikimedia.org/wiki/File:Night_mode_2_Bellagio.jpg) and [photographs from the far end](https://www.dblanchard.net/blog/2012/04/night-lights-in-las-vegas/) give visual context. The reflections are a simulation. Their lengths, ripple and brightness are illustrative, and the light sources come from the rendered city. The pass adds no artwork or measured fixture locations.

## Checks

The December 26, 2026 Nevada extract produced identical day exposures across all 28,016,640 samples, the same traffic metadata and the same 595,785 solar corrections. Only night exposure, checksums and the solar file's binding to those checksums changed. West Hall and the Golden Nugget now accept both the earlier and the new night registration. The daytime geometry at both sites is identical.

Before the Bellagio reflection pass, mean night luma in the cache, on a 0–255 scale, fell from 190.2 to 31.6 over 3,013 Bellagio pool samples and from 158.6 to 13.6 over 3,797 Sunset Park pond samples. Both measurements use fixed masks from the daytime RGB. At Bellagio the samples are in x 800–889, y 525–599 with red 15–38, green minus red 145–152 and blue minus green 22–26. At Sunset Park they are in x 3638–3787, y 533–596 with red 6, blue 65–85 and green one above blue.

At 20:59 and 21:00:16 Pacific on December 27, 2026, the number of final Bellagio pixels gaining at least 80 luma levels over the same water mask went from 64 to 1,707. In the second frame the jets are active. The daytime crops of both bodies of water were byte-identical.

Compared with `93a88c3` on the same extract, 29 warm lights reached 159 of 3,424 fully visible Bellagio water samples. The other night samples and every day sample stayed identical. Over the smaller daytime RGB mask above, mean luma increased from 31.6 to 32.3 and 1,702 jet pixels still met the 80-level threshold.

Run `blood test --release --guard -k 'Survey water' -k 'West Hall' -k 'Downtown hotel' -k 'Bellagio' -k 'Valley'` to check the masks and site guards. For another extract, inspect both shoreline crops and verify each hotel and hall against the new geometry before accepting any additional registration.

## Daylight color references

[USDA Farm Service Agency NAIP](https://apps.geo.fpac.usda.gov/geo-imagery/rest/services/naip/conus_naip/ImageServer) photographed the sampled areas on May 16, 2024 at 60 cm resolution. [USDA FPAC](https://www.fpacbc.usda.gov/geospatial-services/customer-services) identifies this aerial imagery as public domain. The shorelines and sample masks come from the December 26, 2026 Nevada extract, © [OpenStreetMap contributors](https://www.openstreetmap.org/copyright), [ODbL](https://opendatacommons.org/licenses/odbl/1-0/). Only aggregate display colors enter the [Blood palette](../src/waterday.blood). The survey runs offline.

| Reference | OSM feature | 4 m blocks | Median RGB |
| --- | --- | ---: | --- |
| Bellagio fountain basin | [way 22971030](https://www.openstreetmap.org/way/22971030) | 981 | `#10363b` |
| Venetian outdoor canal | [way 115776193](https://www.openstreetmap.org/way/115776193) | 66 | `#2f7a6e` |
| Sunset Park Pond, excluding the island | [relation 3214896](https://www.openstreetmap.org/relation/3214896) | 1,613 | `#1e3f29` |
| Mandalay Bay Wave Pool | [way 116660356](https://www.openstreetmap.org/way/116660356) | 167 | `#8ee4e3` |

To repeat the measurements, query the USDA service by footprint and acquisition date. Lock each `exportImage` to the matching raster, for example [m_3611563_ne_11_060_20240516](https://apps.geo.fpac.usda.gov/geo-imagery/rest/services/naip/conus_naip/ImageServer/126219?f=pjson) on the Strip and [m_3611564_nw_11_060_20240516](https://apps.geo.fpac.usda.gov/geo-imagery/rest/services/naip/conus_naip/ImageServer/126216?f=pjson) at Sunset Park. Use RGB bands 0, 1, 2 with bilinear sampling in Web Mercator at about 1 m ground spacing. Center a square on the point farthest from each polygon’s edge, 96 m across for pools, 128 m for lakes and 256 m at Sunset. Inset masks 2 m for swimming pools and 3 m elsewhere. Average complete 4 × 4 blocks in linearized sRGB, then take each site's median per display channel.

Seven pool medians give a typical `#76dcde` and five basin medians give `#0f3634`. Sunset Park has its own measurement. Unsampled features use a simulated brightness variation of up to nine levels keyed to OSM ID. These are processed daytime observations from one flight date. Cast shadows, treatments, water levels, renovations and map edits limit their accuracy.

The bake carries the original lamp material and a temporary palette tag through terrain shadows. Only water subpixels visible after roof and bridge projection contribute color. Both exposures use the same shoreline averages. The bake applies sparse daylight changes after deriving the lamp pass and records matching unshaded colors for moving sunlight. No tags enter the files or the frame loop.

### Daylight checks

Compared with `93a88c3`, 52,246 of 28,016,640 daytime samples changed on the December 26 extract. All night RGB, road data, cover masks and 595,785 solar correction positions matched exactly. The 1,616 updated shadow pairs matched their baked colors. The [West Hall](LVCC.md) and [Town Square](TOWNSQUARE.md) guards accept the additional exact site fingerprints and retain their previous checks. The masks above gave median daytime `#0f3439` at Bellagio and `#1e3f29` at Sunset Park. Night crops there were byte-identical, including the Bellagio jets.

The full 20:59 survey-only frame changed one 5 × 7 character outside the Bellagio crop. An [existing backlit panel](../src/observedpanels.blood) reads the day colors at (978, 604) and (979, 604), which overlap a pool on the survey. The fixed artwork and panel placement stay unchanged.

Check the daytime paths with `blood test --release --guard -k 'Survey water' -k 'West Hall' -k 'Town Square' -k 'Solar field' -k 'KLAS taxi'`.
