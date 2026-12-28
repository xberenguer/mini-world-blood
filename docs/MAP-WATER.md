# Night water on the surveyed map

[OpenStreetMap](https://www.openstreetmap.org/copyright) distinguishes water from swimming pools and fountains. The [map reader](../src/mapdata.blood) already recognizes those categories. The [night renderer](../src/mapwater.blood) now keeps them separate through projection. Light levels are illustrative. The map has no live measurements of individual pool lamps.

* Open water stays dark. Nearby lamps on land can produce a small reflection at the bank. Water cannot seed a street lamp.
* Pools and fountains retain a faint blue tint and a lighter rim. The bank test looks two and five half-samples away along the map axes. The border of the survey alone never creates a rim.
* The four visible subpixels must all be water to bypass the ordinary building and street boost. A temporary bit in the night channel records this through both averages. The renderer clears it before bloom and file packing. Buildings and bridges can cover the water.

The change applies to newly prepared public maps. Run `--sun-prepare` in a fresh directory with the [Nevada extract](../MAP.md) to produce matching south, north, valley and solar files. Existing caches remain readable. The desktop's private plate and its lighting do not change.

## Bellagio reflections

At the far edge of the [Bellagio fountain](https://www.openstreetmap.org/way/22971030), the [south bake](../src/lakereflection.blood) looks up to eight source samples above each visible water run for a warm light. A bright reflection tapers over at most six samples toward the camera. Land, other pools and occluding buildings break the run. It uses the finished night colors after bloom, so it cannot light nearby streets or spread across the lake.

A [night view from the Strip](https://commons.wikimedia.org/wiki/File:Night_mode_2_Bellagio.jpg) and [photographs from the far end](https://www.dblanchard.net/blog/2012/04/night-lights-in-las-vegas/) give visual context. The reflections are a simulation. Their lengths, ripple and brightness are illustrative, and the light sources come from the rendered city. The pass adds no artwork or measured fixture locations.

## Checks

The December 26, 2026 Nevada extract produced identical day exposures across all 28,016,640 samples, the same traffic metadata and the same 595,785 solar corrections. Only night exposure, checksums and the solar file's binding to those checksums changed. West Hall and the Golden Nugget now accept both the earlier and the new night registration. The daytime geometry at both sites is identical.

Before the Bellagio reflection pass, mean night luma in the cache, on a 0–255 scale, fell from 190.2 to 31.6 over 3,013 Bellagio pool samples and from 158.6 to 13.6 over 3,797 Sunset Park pond samples. Both measurements use fixed masks from the daytime RGB. At Bellagio the samples are in x 800–889, y 525–599 with red 15–38, green minus red 145–152 and blue minus green 22–26. At Sunset Park they are in x 3638–3787, y 533–596 with red 6, blue 65–85 and green one above blue.

At 20:59 and 21:00:16 Pacific on December 27, 2026, the number of final Bellagio pixels gaining at least 80 luma levels over the same water mask went from 64 to 1,707. In the second frame the jets are active. The daytime crops of both bodies of water were byte-identical.

Compared with `93a88c3` on the same extract, 29 warm lights reached 159 of 3,424 fully visible Bellagio water samples. The other night samples and every day sample stayed identical. Over the smaller daytime RGB mask above, mean luma increased from 31.6 to 32.3 and 1,702 jet pixels still met the 80-level threshold.

Run `blood test --release --guard -k 'Survey water' -k 'West Hall' -k 'Downtown hotel' -k 'Bellagio' -k 'Valley'` to check the masks and site guards. For another extract, inspect both shoreline crops and verify each hotel and hall against the new geometry before accepting any additional registration.
