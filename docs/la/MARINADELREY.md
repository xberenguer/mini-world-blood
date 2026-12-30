# Marina del Rey

[Two passing sailboats](https://xberenguer.github.io/mini-world-blood/la/#view=1798582744750,-19060000,-8734000,13000) · [Slips and masts](https://xberenguer.github.io/mini-world-blood/la/#view=1798582662000,-19760000,-7920000,32000) · [Breakwater approaches](https://xberenguer.github.io/mini-world-blood/la/#view=1798582662000,-20150000,-9885000,4500) · [Holiday parade](https://xberenguer.github.io/mini-world-blood/la/#view=1797130800000,-19085000,-8230000,3550)

<a href="https://xberenguer.github.io/mini-world-blood/la/#view=1798582744750,-19060000,-8734000,13000"><picture><source media="(prefers-reduced-motion: reduce)" srcset="../gallery/la-marina.webp"><img src="../gallery/la-marina.gif" alt="Two sailboats pass in opposing directions between moored vessels at Marina del Rey"></picture></a>

At the [1× Earth camera scale](https://xberenguer.github.io/mini-world-blood/la/#view=1798582662000,-19370000,-8275000,1000)
look for the combs of pale hulls and dark gaps beside the docks. At 13×
two sailboats pass in opposite directions. At 32× the moorings resolve
into individual bows, cabins, canvas, masts and stays.

The [detached breakwater](COAST-ROCKS.md) has a pale crest, a wet ocean
face and two flashing entrance lights. Compare both openings at 1× and
watch the breaking waves at 6×.

## Survey coverage

The model fits **2,382** distinct boat-like shapes. [Los Angeles County](https://beaches.lacounty.gov/anchorages-and-boat-slips/)
lists more than 4,600 slips in 23 marinas. The detection count cannot
measure vacancy. Dark decks, closely packed hulls, unmapped floats and
changes between surveys can produce misses or false matches.

* The [coast query](../../tools/terrain/la_coast.osmql) is dated December 30, 2026
  at 01:50:36 UTC. [OpenStreetMap contributors](https://www.openstreetmap.org/copyright)
  supplied water polygon 27624580, dock and breakwater geometry under
  [ODbL 1.0](https://opendatacommons.org/licenses/odbl/1-0/).
* The [USDA NAIP mosaic](https://apps.geo.fpac.usda.gov/geo-imagery/rest/services/naip/conus_naip/ImageServer)
  covers 1,800 × 1,980 m on May 6, 2024. At 60 cm per sample, eight
  brightness thresholds produced 8,428 candidate fits including repeats.
  The preparer uses principal axes, the narrower end for the likely bow,
  four canvas color groups and an adjustment of up to half a metre before
  rounding. It rejects overlap with dock timber and adjacent detections.
  The median fitted length and beam are 9.0 and 2.8 m.
* [USGS 3DEP](https://s3-us-west-2.amazonaws.com/usgs-lidar-public/CA_LosAngeles_1_B23/ept.json)
  sampled this basin in December 2023. Two or more elevated returns near
  the center, with a plausible peak relative to hull length, support
  **1,058** modeled rigs. Elevation is a height proxy. Both the rigging
  and cabins use approximate geometry. No vessel identities are stored.

## On the water

[NOAA Coast Pilot 7, chapter 4, paragraph 400](https://nauticalcharts.noaa.gov/publications/coast-pilot/files/cp7/CPB7_WEB.pdf#page=236)
describes the sail lane between two power lanes. The
[Corps of Engineers assessment](https://erdc-library.erdc.dren.mil/server/api/core/bitstreams/f0a4bcd0-60be-4866-9d32-c2713f85a976/content#page=47)
informs the early fishing trips and busier weekend afternoons. Vessel
counts, wakes, timings and circuits are simulated. No live tracks or slip
assignments are available here.

| Course | Length | Speed | Minimum centerline clearance |
| --- | ---: | ---: | ---: |
| Power | 11.72 km | 3.96 knots | 28.42 m |
| Sail | 9.61 km | 3.11 knots | 36.48 m |
| Holiday parade | 4.31 km | 4.00 knots | 27.55 m |

The two ordinary courses stay at least 26.79 m apart. Each exits north
of the detached breakwater and returns south of it. Clearance includes
the fitted moorings, docks, jetties, breakwater and mapped dry land.

The [county schedule](https://beaches.lacounty.gov/holidayboatparade/)
places the parade on December 12, 2026 from 6 to 8 p.m. Pacific.
[Route notes](https://mdrboatparade.org/skipper-entry/parade-route/)
and [skipper instructions](https://mdrboatparade.org/skipper-entry/skippers-meeting/)
guide the circuit and pace. Regular traffic clears the route before
36 modeled boats arrive under power. Their decorations are illustrative.
The event stays on this date until another edition has evidence.

## Check locally

Use the coast response from [LA-COAST.md](../../tools/terrain/LA-COAST.md)
and an external cache. The preparer uses NumPy, SciPy, Pillow, Shapely 2,
pyproj and laspy with lazrs. Omit `--fetch` for offline verification.
Only the generated geometry is needed at runtime.

```sh
python3 -B tools/terrain/la_marina.py "$scratch/coast.json" "$scratch/marina" --fetch
blood test --release --guard -k 'LA Marina'
```

Five guarded tests cover packed geometry, route joins, speed and spacing,
scheduled activity, lighting, depth, zoom and replay. The native renderer
passed 192 zoom frames and 50 matched frames before and after retaining
the moorings in the backdrop. All 50 pairs were byte-identical. At 1×
the isolated median activity pass fell from 0.763 to 0.010 ms across
51 samples. The retained layer updates when the view, weather or ground
clock changes. These timings exclude presentation. The 72-frame gallery
crop passed the decoded ASCII check across 518,400 cells.

The next check is a newer paired aerial and elevation survey to resolve
the more tightly packed slips. Verify the same cameras on Linux and the
web with the integrated release.
