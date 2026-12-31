# Southern Strip and airport map

<a href="https://xberenguer.github.io/mini-world-blood/#view=1798435882000,1000,600"><img src="https://xberenguer.github.io/mini-world-blood/gallery/south-strip.webp?v=vegas1" alt="The South Strip and its neighboring interchanges in the city renderer." width="612"></a>

[Open the southern map](https://xberenguer.github.io/mini-world-blood/#view=1798435882000,1000,600) · Use the same camera to follow the landmarks below.

## Build a local map

The [illustrated browser map](docs/BROWSER.md) and desktop share [Las Vegas City 1](https://themini.world/wallpapers/#las_vegas) by Marcelo Eduardo Oliveira, map data © Google. It covers the original 1479 × 832 area. Keep the original source image and its two prepared PNGs local. The surrounding area uses [OpenStreetMap data](https://www.openstreetmap.org/copyright) © OpenStreetMap contributors, available under the [Open Database License 1.0](https://opendatacommons.org/licenses/odbl/1-0/). The [Geofabrik Nevada download](https://download.geofabrik.de/north-america/us/nevada.html) supplies geometry. The Blood program draws its own roads, structures and lighting. It does not fetch map tiles or copy other wallpapers.

Prepare the original Strip as described in [the README](README.md), then run these commands in the same directory.

```sh
curl -fLO https://download.geofabrik.de/north-america/us/nevada-latest.osm.pbf
./projector --south-prepare
./projector --south-check
./projector --city
```

The first command downloads the public extract. Preparation is offline. [The reader](src/osm.blood) expects the sorted, zlib-compressed DenseNodes and Ways in the standard Geofabrik extract. It keeps only a local spatial index and the tags needed for drawing. For the south and north caches the relation section confirms the end of the way stream. Those caches omit relations, underground roads and incomplete ways. The optional valley pass also reads a subset of water and land relations. The input limit is 256 MiB. The output is a local, versioned `south.bin` with two exposures and a checksum. The viewer reads this cache and the two original PNGs. It does not need the PBF at runtime. Without a valid cache, the original pan range applies.

The importer checks for roads across the east and south joins, southern buildings, a road near Mandalay Bay, runway and taxiway geometry, and points distributed across all twelve map regions. It requires at least 25,000 retained ways and 180,000 point references. These are coverage checks. A PBF lacks a final file manifest, so they cannot verify the exact download. Repeating a byte-identical preparation succeeds. A different `south.bin` stays untouched. For an updated extract, prepare in a separate directory with the same original PNGs and compare both sets of proofs before switching.

## Extend north and west

The [optional northern map](docs/NORTH.md) uses the same calibration as the south map. It adds 8,208,384 terrain samples without changing the `south.bin` format. With both caches in place the camera spans a 4,224 × 3,200 map. At the original scale, the total area is about 2.55 times that of the south extension and central Strip together.

A valid `north.bin` enables negative camera coordinates beyond the western margin and the top of the original image. Removing it restores the previous bounds. Linux records a clipped fallback position with checkpoints for older versions.

## Extend east and south

The [valley extension](docs/VALLEY.md) uses the same extract to add 14,499,840 samples beyond the north and south maps. Prepare it with `./projector --valley-prepare`. Then run `./projector --valley-check` beside the three caches and the original PNGs. Both hosts support the new bounds. The east side reaches Sunset Park and the southern edge reaches South Point. Older caches remain usable without this extension.

## What moves

- Hold either half of a border to travel diagonally toward its nearest corner. The view accelerates to 1,280 display pixels per second. Release to stop. To grab the map directly, drag from the border. Drag up and left to look southeast. The center remains at the original scale. A tap moves 320 display pixels horizontally and 215 or 233 vertically, depending on the street direction, subject to the map limits. On the north and valley extensions a diagonal tap crosses the center. Home still returns to the original framing. The south-only extension retains its stop at zero.
- Both systems use a 1280 × 832 viewport. Odd offsets interpolate halfway between adjacent samples. Changing the host window size only changes how the raster fits the window.
- On macOS, `--desktop` starts at the original center. The **LV** menu selects the center, southern resorts, airport or tour and can step or reset the simulated clock. `--desktop-tour` starts the offline tour directly. `--desktop-live` adds current observations from [adsb.fi](https://adsb.fi/), RTC and NOAA. The tour adapts to installed caches. Every move takes eight seconds. A repeated stop on the return journey counts as a separate visit. Quit from the same menu.

| Installed maps | World samples | Horizontal offset, px | Vertical offset, px | Visits × hold | Whole tour |
| --- | ---: | ---: | ---: | ---: | ---: |
| South | 3456 × 1536 | −198 to 4154 | 0 to 1408 | 4 × 88 s | 384 s |
| South and north | 4224 × 3200 | −1734 to 4154 | −3328 to 1408 | 8 × 40 s | 384 s |
| South, north and valley | 5760 × 4864 | −1734 to 7226 | −3328 to 4736 | 20 × 24 s | 640 s |

The optional [West valley layer](docs/WEST.md) adds 2688 × 4864 samples. The combined width reaches 8448 and the western camera stop extends to −7110. The [Summerlin layer](docs/SUMMERLIN.md) adds a further 2688 × 4864 samples for a total of 11136 × 4864 and a western camera stop at −12486. Both extensions are available by hand.

The southern districts include [ballpark construction](docs/BALLPARK.md), [the UNLV arenas](docs/MACK.md), [arena approaches](docs/ARENA.md), [surveyed road routes](docs/SOUTHROADS.md) and [digital signs](docs/MARQUEES.md). These layers run on both hosts. Use [the event comparison](DATA.md#event-checks) to see the same area before and after a game and on a quiet date.

## Registration and visual checks

[The ground transform](src/mapdata.blood) fits an affine projection to the Strip and adjacent road network. The origin is the upper left of the original center. The west margin begins at x = −99. The original scene keeps its framing. [The renderer](src/joinmap.blood) finds a low-contrast path through the overlapping survey on the east and south edges. When the northern survey is available, it also blends the west margin and the top edge. The western transition stays inside the margin. The northern transition is at most 17 source rows deep to preserve the Strip skyline. Day and night share the same paths. The transition is prepared in memory once, before moving traffic, people and aircraft are drawn.

| Intersection on Las Vegas Boulevard | Approximate source x | Approximate source y |
| --- | ---: | ---: |
| Flamingo Road | 815 | 505 |
| Harmon Avenue | 988 | 634 |
| Tropicana Avenue | 1223 | 806 |
| Mandalay Bay Road | 1440 | 962 |

`--south-check` compares every source sample in eight views at noon, sunset and night on 27 December 2026 with an independent lookup. It writes twelve district PPMs and `airport.ppm` (about 159 MiB in total). The airport check renders five stages of a [turn at D41](docs/AIRPORT.md) with the same simulated plane and saves the runway exit at 67 seconds. The ground check samples terrain before overlays. For each time, inspect the composite join (`south-noon.ppm`), the east join (`south-east-noon.ppm`), the lower join (`south-bottom-noon.ppm`) and the airport (`south-klas-noon.ppm`). Repeat with the `sunset` and `night` suffixes. Check continuity of boulevards, freeway lanes and ramps at the center of the relevant join frames. Compare on both platforms with the same extract, PNGs and timetable. Use `--show-proof` and `--nye-proof` without a timetable to check the center separately. [Camera tests](src/southtests.blood) exercise both joins, every corner, clipping, interpolation and saved limits.

The extension is an interpretation of mapped geometry. The original artwork and the extract reflect different dates. Unmapped heights are estimated from storeys and building type. Trees, parked cars, exterior finishes, window occupancy and lamp placement are illustrative. The map alone supplies no current traffic, construction status or aircraft positions. The airport depiction is for the simulation only. A fresh cache stores [surveyed stands](docs/AIRPORT.md) in unused upper bytes of the daytime colors. The renderer validates the geometry and survey date, then masks the upper bytes before drawing. Older caches retain the previous offline fleet.

## I-15 south of the original view

A new preparation follows both one-way I-15 carriageways through the 704 rows below the painted city. It samples the highway from the same Nevada extract and records a narrow visibility mask. Four representative traffic streams continue with the same drivers and travel clocks as the central view. Bridges and occluded lanes hide cars. These are simulated drivers. Their positions do not represent a live traffic feed.

The first 5,644 reserved high bytes of the daytime cache hold a version, survey timestamp and the two routes. The [reader](src/i15map.blood) checks both routes before using either. Older files lack this optional section and still display the map. To add the traffic, prepare a separate copy from the extract and check for the I-15 message. No generated map or route coordinates need to be committed.
